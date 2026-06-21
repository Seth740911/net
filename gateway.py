#!/usr/bin/env python3
"""
尚唯全站反向代理网关 v2
- 监听 8051 端口
- 按路径分发到6个后端服�?8081-8086)
- 云色(8081)需Basic Auth
- 支持视频/音频�?Range 请求透传
- 健康检查端�? /_health
- 服务导航�? /_hub
"""

import http.server
import socketserver

import urllib.request
import urllib.error

import time
import sys
import os
import socket
import base64
import json

GATEWAY_PORT = 8051
GL_DIR = os.path.dirname(os.path.abspath(__file__))
DEBUG = os.environ.get('GATEWAY_DEBUG', '').lower() in ('1', 'true', 'yes')

# ====== 路由表：路径前缀 �?(后端端口, 备注, 是否剥离前缀) ======
# 顺序敏感：更具体的前缀放在前面，先匹配先生�?
# strip_prefix=True 时，/mv/mob.html �?后端收到 /mob.html
ROUTES = [
    # --- 云色 (8081) ---
    ('/gl/',            8081, '云色统一前缀', True),
    ('/login',          8081, '云色登录', False),
    ('/logout',         8081, '云色登出', False),

    # --- 云影 (8082) ---
    ('/mv/',            8082, '云影统一前缀', True),
    ('/tv/simple',     8082, '云影TV简易列�?, False),
    ('/tv/vlcgo',      8082, '云影VLC跳转', False),
    ('/tv/vlctest',    8082, '云影VLC测试', False),
    ('/tv/data/',      8082, '云影系列数据', False),
    ('/tv',            8082, '云影TV入口', False),
    ('/app',           8082, '云影APP', False),
    ('/vlc',           8082, '云影VLC导航', False),
    ('/m3u/',          8082, '云影M3U播放列表', False),
    ('/playlist',      8082, '云影播放列表', False),
    ('/localplay',     8082, '云影本机播放', False),
    ('/media/H/',      8082, '云影H盘媒�?, False),
    ('/media/I/',      8082, '云影I盘媒�?, False),
    ('/media/J/',      8082, '云影J盘媒�?, False),
    ('/api/update',    8082, '云影更新扫描', False),
    ('/api/kodi',      8082, '云影KODI控制', False),
    ('/engine/',       8082, '云影引擎资源', False),
    ('/data/',         8082, '云影数据', False),
    ('/posters/',      8082, '云影海报', False),
    ('/fanart/',       8082, '云影背景', False),
    ('/actors/',       8082, '云影演员', False),
    ('/config.js',     8082, '云影配置', False),
    ('/tv2.js',        8082, '云影TV端JS', False),
    ('/access.log',    8082, '云影访问日志', False),

    # --- 云听 (8085) ---
    ('/qy/',           8085, '云听统一前缀', True),
    ('/tv.html',       8085, '云听TV页面', False),
    ('/qy.js',         8085, '云听TV端JS', False),

    # --- 云音 (8083) ---
    ('/yy/',           8083, '云音统一前缀', True),
    ('/media/F/',      8083, '云音F盘媒�?, False),
    ('/media/G/',      8083, '云音G盘媒�?音源)', False),

    # --- 云册 (8084) ---
    ('/pz/',           8084, '云册统一前缀', True),
    ('/thumb/',        8084, '云册缩略�?, False),

    # --- FIFA (8086) ---
    ('/fifa/',         8086, 'FIFA统一前缀', True),
    ('/wc-photos/',    8086, 'FIFA球员�?, False),
    ('/wc-flags/',     8086, 'FIFA国旗', False),
    ('/api/stats',     8086, 'FIFA统计', False),
    ('/api/all-stats', 8086, 'FIFA全站统计', False),
    ('/api/sync',      8086, 'FIFA分数同步', False),
    ('/api/lineup',    8086, 'FIFA阵容', False),
    ('/api/video',     8086, 'FIFA视频', False),
    ('/api/videos',    8086, 'FIFA视频映射', False),
    ('/api/heartbeat', 8086, 'FIFA心跳', False),
    ('/api/diag',      8086, 'FIFA诊断', False),
    ('/dl/',           8086, 'FIFA下载�?, False),
    ('/fifa',          8086, 'FIFA页面', False),
    ('/install/',      8086, '安装�?, False),
    ('/stats/',        8086, 'FIFA统计�?, False),
    ('/all-stats/',    8086, 'FIFA全站统计�?, False),
    ('/proxy/',        8086, 'FIFAHLS代理', False),
    ('/apk/',          8086, 'APK下载', False),
    ('/video/',        8086, 'FIFA视频播放', False),
    ('/fetch_scores',  8086, 'FIFA抓分', False),
    ('/wc-scores.json', 8086, 'FIFA分数数据', False),

    # --- 预留服务（暂路由到自身，返回"即将上线"占位页）---
    ('/md/',           8051, '云剧统一前缀(预留)', True),
    ('/lb/',           8051, '云旅统一前缀(预留)', True),
    ('/td/',           8051, '云管统一前缀(预留)', True),
]

# 服务映射（健康检查和导航页用�?
SERVICES = {
    'gl':   {'port': 8081, 'name': '云色', 'dir': r'G:\AI\GL'},
    'mv':   {'port': 8082, 'name': '云影', 'dir': r'G:\AI\MV'},
    'yy':   {'port': 8083, 'name': '云音', 'dir': r'G:\AI\YY'},
    'pz':   {'port': 8084, 'name': '云册', 'dir': r'G:\AI\PZ'},
    'qy':   {'port': 8085, 'name': '云听', 'dir': r'G:\AI\QY'},
    'fifa': {'port': 8086, 'name': 'FIFA', 'dir': r'G:\AI\FIFA'},
    'md':   {'port': 8087, 'name': '云剧', 'dir': r'G:\AI\MD'},
    'lb':   {'port': 8088, 'name': '云旅', 'dir': r'G:\AI\LB'},
    'td':   {'port': 8089, 'name': '云管', 'dir': r'G:\AI\TD'},
}

# APK 下载目录
DL_DIR = os.path.join(GL_DIR, 'install')

# 云色认证配置
AUTH_USER = 'seth'
AUTH_PASS = '${AUTH_PASS}'


class GatewayHandler(http.server.BaseHTTPRequestHandler):

    def _route(self):
        """根据路径判断转发到哪个后端端口，返回 (端口, 是否剥离前缀, 匹配到的前缀)"""
        path = self.path.split('?')[0].lower()  # 去掉query string，统一小写匹配

        # 网关自身端点
        if path in ('/_health', '/_hub', '/_tunnel_url', '/'):
            return (0, False, '')  # 特殊标记：网关自身处�?

        # /_go/ 智能跳转端点
        if path.startswith('/_go/'):
            return (0, False, '')  # 网关自身处理

        # APK 下载（网关直接服务文件，不走后端�?
        if path.startswith('/dl/'):
            return (-1, False, '')  # -1 标记：网关文件服�?

        # 路由表前缀匹配（按顺序，先匹配先生效）
        # 支持无尾部斜杠：/mv 也能匹配 /mv/ 规则
        # 注意：path 已小写，prefix 也要小写后比较，保留原始 prefix 用于前缀剥离
        for prefix, port, desc, strip_prefix in ROUTES:
            pl = prefix.lower()
            if path == pl:
                return (port, strip_prefix, prefix)
            if path.startswith(pl) and (pl.endswith('/') or path[len(pl):].startswith('/')):
                return (port, strip_prefix, prefix)
            # 无尾部斜杠匹配：/mv 匹配 /mv/ 规则
            if pl.endswith('/') and path == pl.rstrip('/'):
                return (port, strip_prefix, prefix)

        # 云色特殊路径（认证页面等�?
        if path in ('/login', '/logout'):
            return (8081, False, '')

        # 云色API（未被路由表匹配�?api/路径�?
        if path.startswith('/api/'):
            return (8081, False, '')

        # 静态资�?- 云影特征文件
        mv_statics = ['/favicon', '/scrape_overlay.json', '/movie-data.js', '/movie-index.js']
        for s in mv_statics:
            if path.startswith(s):
                return (8082, False, '')

        # --- Referer 感知路由 ---
        # 当子资源请求（如 /styles/main.css, /wc-events.json）缺少服务前缀时，
        # 根据 Referer 头判断来源服务，自动路由到正确的后端
        # 注意：不剥离前缀（因为路径本身就没有前缀，只是借用Referer判断目标服务�?
        referer = self.headers.get('Referer', '')
        if referer:
            try:
                from urllib.parse import urlparse as _up
                rpath = _up(referer).path.lower()
                # �?ROUTES 顺序匹配 Referer 路径前缀（长的优先匹配）
                best_match = None
                for prefix, port, desc, strip_prefix in ROUTES:
                    pl = prefix.lower()
                    if rpath.startswith(pl):
                        if best_match is None or len(pl) > len(best_match[0]):
                            best_match = (pl, port, prefix)
                if best_match:
                    # 返回 (port, False不剥离前缀, 空串表示无匹配前缀)
                    return (best_match[1], False, '')
            except Exception:
                pass

        # 默认：网关落地页（不再默认路由到云色，避免弹认证�?
        return (0, False, '')

    def _check_auth(self):
        """验证Basic Auth"""
        auth = self.headers.get('Authorization', '')
        if auth.startswith('Basic '):
            try:
                decoded = base64.b64decode(auth[6:]).decode('utf-8')
                user, passwd = decoded.split(':', 1)
                if user == AUTH_USER and passwd == AUTH_PASS:
                    return True
            except Exception:
                pass
        return False

    def _handle_health(self):
        """健康检查端�?- 返回各服务端口状�?""
        status = {'gateway': 'ok', 'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S'), 'services': {}}
        for key, svc in SERVICES.items():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                alive = s.connect_ex(('127.0.0.1', svc['port'])) == 0
                s.close()
                status['services'][key] = {
                    'name': svc['name'],
                    'port': svc['port'],
                    'status': 'up' if alive else 'down',
                }
            except Exception:
                status['services'][key] = {
                    'name': svc['name'],
                    'port': svc['port'],
                    'status': 'error',
                }
        body = json.dumps(status, ensure_ascii=False, indent=2).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_hub(self):
        """服务导航�?""
        rows = ''
        for key, svc in SERVICES.items():
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(1)
                alive = s.connect_ex(('127.0.0.1', svc['port'])) == 0
                s.close()
                status_icon = '\u2705' if alive else '\u274c'
                status_text = 'running' if alive else 'stopped'
            except Exception:
                status_icon = '\u26a0'
                status_text = 'error'
            rows += f'<tr><td>{status_icon}</td><td>{svc["name"]}</td><td>{svc["port"]}</td><td>{status_text}</td><td><a href="http://127.0.0.1:{svc["port"]}/">Direct</a></td></tr>\n'

        html = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ShangWei Hub</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:600px;margin:40px auto;padding:0 20px;background:#1a1a2e;color:#eee}}
h1{{color:#e94560;border-bottom:2px solid #e94560;padding-bottom:8px}}
table{{width:100%;border-collapse:collapse;margin-top:20px}}
th,td{{padding:8px 12px;text-align:left;border-bottom:1px solid #333}}
th{{background:#16213e;color:#0f3460}}
a{{color:#e94560}}a:hover{{color:#ff6b6b}}
.foot{{margin-top:30px;font-size:12px;color:#666}}
</style></head><body>
<h1>ShangWei Service Hub</h1>
<table><tr><th></th><th>Service</th><th>Port</th><th>Status</th><th>Link</th></tr>
{rows}</table>
<div class="foot">Gateway v2 on port {GATEWAY_PORT} | Health: <a href="/_health">/_health</a></div>
</body></html>'''
        body = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_tunnel_url(self):
        """返回当前隧道URL（纯文本），供安装页动态生成QR�?""
        tunnel_file = os.path.join(GL_DIR, 'tunnel_url.txt')
        try:
            with open(tunnel_file, 'r', encoding='utf-8') as f:
                url = f.read().strip()
        except FileNotFoundError:
            url = ''
        body = url.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Cache-Control', 'no-cache, no-store')
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self):
        """直接服务本地文件（APK下载等）"""
        path = self.path.split('?')[0]
        # 安全：只允许 /dl/ 前缀，禁止路径遍�?
        rel = path[4:]  # 去掉 /dl/
        if '..' in rel or rel.startswith('/') or rel.startswith('\\'):
            self.send_error(403)
            return
        file_path = os.path.normpath(os.path.join(DL_DIR, rel))
        # 确保文件�?DL_DIR �?
        if not file_path.startswith(os.path.normpath(DL_DIR)):
            self.send_error(403)
            return
        if not os.path.isfile(file_path):
            self.send_error(404)
            return

        # 确定 MIME 类型
        ext = os.path.splitext(file_path)[1].lower()
        mime_map = {
            '.apk': 'application/vnd.android.package-archive',
            '.html': 'text/html; charset=utf-8',
            '.json': 'application/json',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
        }
        content_type = mime_map.get(ext, 'application/octet-stream')
        file_size = os.path.getsize(file_path)

        # 支持 Range 请求（大文件断点续传�?
        range_header = self.headers.get('Range', '')
        if range_header.startswith('bytes='):
            try:
                parts = range_header[6:].split('-')
                start = int(parts[0]) if parts[0] else 0
                end = int(parts[1]) if parts[1] else file_size - 1
                end = min(end, file_size - 1)
                length = end - start + 1

                self.send_response(206)
                self.send_header('Content-Type', content_type)
                self.send_header('Content-Range', f'bytes {start}-{end}/{file_size}')
                self.send_header('Content-Length', str(length))
                self.send_header('Accept-Ranges', 'bytes')
                self.end_headers()

                with open(file_path, 'rb') as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = f.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
                return
            except Exception:
                pass

        # 正常响应
        self.send_response(200)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(file_size))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Content-Disposition', f'attachment; filename="{os.path.basename(file_path)}"')
        self.end_headers()

        with open(file_path, 'rb') as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)

    def _handle_coming_soon(self):
        """预留服务占位�?""
        path = self.path.split('?')[0]
        reserved_map = {'/md/': '尚唯云剧', '/lb/': '尚唯云旅', '/td/': '尚唯云管'}
        svc_name = '服务'
        for pfx, name in reserved_map.items():
            if path.startswith(pfx):
                svc_name = name
                break
        html = f'''<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{svc_name} · 即将上线</title>
<style>
body{{font-family:system-ui,sans-serif;background:#08080f;color:#e0e0e0;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}}
.card{{text-align:center;padding:40px}}
.icon{{font-size:4em;margin-bottom:16px}}
h1{{font-size:1.6em;font-weight:700;margin-bottom:8px}}
p{{color:#888;font-size:.9em}}
.back{{display:inline-block;margin-top:24px;color:#d4a04a;text-decoration:none;font-size:.85em}}
.back:hover{{text-decoration:underline}}
</style></head><body>
<div class="card">
<div class="icon">&#128640;</div>
<h1>{svc_name} 即将上线</h1>
<p>我们正在紧锣密鼓地开发中，敬请期待！</p>
<a class="back" href="/">返回首页</a>
</div>
</body></html>'''
        body = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(body)

    def _is_lan(self):
        """判断客户端是否为真正的局域网直连用户
        
        关键区分�?
        - 真内网用户：client_address = 192.168.x.x，直连网�?051
        - 隧道请求：client_address = 127.0.0.1（cloudflared转发），但带Cf-�?
        - 本机浏览器：client_address = ::1 �?127.0.0.1，无Cf-�?�?算内�?
        """
        raw_ip = self.client_address[0]
        # 脱掉 IPv6-mapped IPv4 前缀�?:ffff:192.168.0.10 �?192.168.0.10�?
        ip = raw_ip.replace('::ffff:', '') if raw_ip.startswith('::ffff:') else raw_ip
        
        # �?Cloudflare 特征�?�?隧道请求，不是真内网
        if self.headers.get('Cf-Connecting-Ip') or self.headers.get('Cf-Ray'):
            return False
        # �?X-Forwarded-For 且来源不是内网IP �?代理请求
        xff = self.headers.get('X-Forwarded-For', '')
        if xff:
            # XFF 第一个IP是原始客户端
            first_ip = xff.split(',')[0].strip()
            fi = first_ip.replace('::ffff:', '') if first_ip.startswith('::ffff:') else first_ip
            if not (fi.startswith('192.168.') or fi.startswith('10.') or fi == '::1'):
                return False
        
        # 真内网用户判�?
        if ip.startswith('192.168.') or ip.startswith('10.'):
            return True
        # 本机访问（浏览器在本机打开�?
        if ip in ('::1', '127.0.0.1'):
            return True
        # 172.16-31
        if ip.startswith('172.'):
            parts = ip.split('.')
            if len(parts) >= 2 and 16 <= int(parts[1]) <= 31:
                return True
        return False

    def _handle_go(self):
        """智能跳转端点 /_go/{prefix}/
        根据客户端网络类�?02重定�?(IPv6直连优先):
        - LAN �?http://192.168.0.10:{port}/
        - 有IPv6 �?http://direct.sethshi.xyz:8051{prefix}
        - 纯IPv4 �?/{prefix} (隧道)
        """
        path = self.path.split('?')[0].lower()
        # �?/_go/mv/ 提取 /mv/
        go_prefix = path[4:]  # 去掉 /_go
        if not go_prefix or go_prefix == '/':
            self.send_response(302)
            self.send_header('Location', '/')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return

        # 查找对应后端端口
        target_port = None
        for prefix, port, desc, strip_prefix in ROUTES:
            if go_prefix.startswith(prefix) or go_prefix == prefix.rstrip('/'):
                target_port = port
                break

        if not target_port:
            self.send_response(302)
            self.send_header('Location', '/')
            self.send_header('Content-Length', '0')
            self.end_headers()
            return

        # 根据客户端类型决定跳转目�?(IPv6直连优先)
        is_lan = self._is_lan()
        if is_lan:
            redirect = f'http://192.168.0.10:{target_port}/'
        else:
            client_ip = self.client_address[0]
            has_cf = self.headers.get('Cf-Connecting-Ip') or self.headers.get('Cf-Ray')
            # IPv6直连 (client_address�?且无Cf�?
            if ':' in client_ip and not has_cf:
                redirect = f'http://direct.sethshi.xyz:8051{go_prefix}'
            # 隧道用户但真实IP是IPv6 (Cf-Connecting-Ip�?)
            elif has_cf and ':' in self.headers.get('Cf-Connecting-Ip', ''):
                redirect = f'http://direct.sethshi.xyz:8051{go_prefix}'
            else:
                # 纯IPv4隧道用户
                redirect = go_prefix

        self.send_response(302)
        self.send_header('Location', redirect)
        self.send_header('Content-Length', '0')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()

    def _handle_landing(self):
        """落地�?- www.sethshi.xyz 根路�?
        智能连接路由 (IPv6直连优先，隧道兜�?:
        - LAN �?http://192.168.0.10:{port}/
        - IPv6直连/隧道用户有IPv6(Cf-Connecting-Ip) �?http://direct.sethshi.xyz:8051/mv/
        - 纯IPv4隧道用户 �?/_go/{prefix} (走隧�?
        """
        is_lan = self._is_lan()
        lan_ip = '192.168.0.10'

        # 调试日志(需GATEWAY_DEBUG=1才输�?
        if DEBUG:
            client_ip = self.client_address[0]
            cf_ip = self.headers.get('Cf-Connecting-Ip', '')
            cf_ray = self.headers.get('Cf-Ray', '')
            print(f'  [LANDING] client={client_ip} cf_ip={cf_ip} cf_ray={cf_ray} is_lan={is_lan}', flush=True)

        # IPv6能力检�?
        # 1. 直连网关的IPv6用户 (client_address�?，无Cf�?
        # 2. 隧道用户但真实IP是IPv6 (Cf-Connecting-Ip�?)
        has_ipv6 = False
        if not is_lan:
            client_ip = self.client_address[0]
            has_cf = self.headers.get('Cf-Connecting-Ip') or self.headers.get('Cf-Ray')
            if ':' in client_ip and not has_cf:
                # IPv6直连网关
                has_ipv6 = True
            elif has_cf:
                # 隧道用户，检查真实客户端IP
                cf_ip = self.headers.get('Cf-Connecting-Ip', '')
                if ':' in cf_ip:
                    has_ipv6 = True

        # 服务定义: (前缀路径, 后端端口, 中文�? 描述, 图标emoji, 图标渐变, APK�?
        svc_list = [
            ('/mv/', 8082, '尚唯云影', '电影 · 电视�?· 动漫', '&#127916;', '#e84393,#fd79a8', 'sv-mv.apk'),
            ('/yy/', 8083, '尚唯云音', '佛教知识', '&#127925;', '#6c5ce7,#a29bfe', 'sv-yy.apk'),
            ('/qy/', 8085, '尚唯云听', '评书 · 相声 · 歌曲', '&#127911;', '#fdcb6e,#f39c12', 'sv-qy.apk'),
            ('/fifa/', 8086, 'FIFA 2026', '世界杯观赛指�?, '&#9917;', '#0984e3,#74b9ff', 'sv-fifa.apk'),
        ]
        coming_list = [
            ('尚唯云册', '照片�?, '&#128247;', '#00b894,#55efc4'),
            ('尚唯云剧', '网剧 · 短剧', '&#127917;', '#d63031,#ff7675'),
            ('尚唯云旅', '旅游伴侣', '&#9992;', '#00cec9,#81ecec'),
            ('尚唯云管', '项目管理 · 投标', '&#128295;', '#636e72,#b2bec3'),
        ]

        # 生成服务卡片
        cards = ''
        for prefix, port, name, desc, icon, gradient, apk in svc_list:
            if is_lan:
                href = f'http://{lan_ip}:{port}/'
                dl_href = f'http://{lan_ip}:8051/dl/{apk}'
            elif has_ipv6:
                href = f'http://direct.sethshi.xyz:8051{prefix}'
                dl_href = f'http://direct.sethshi.xyz:8051/dl/{apk}'
            else:
                href = f'/_go{prefix}'
                dl_href = f'/dl/{apk}'
            cards += f'''
  <a class="svc" href="{href}" data-prefix="{prefix}">
    <div class="svc-icon" style="background:linear-gradient(135deg,{gradient})">{icon}</div>
    <div class="svc-info">
      <div class="svc-name">{name}</div>
      <div class="svc-desc">{desc}</div>
    </div>
    <span class="svc-dl" onclick="event.preventDefault();event.stopPropagation();location.href='{dl_href}'">安装</span>
  </a>'''

        for name, desc, icon, gradient in coming_list:
            cards += f'''
  <a class="svc coming" href="#">
    <div class="svc-icon" style="background:linear-gradient(135deg,{gradient})">{icon}</div>
    <div class="svc-info">
      <div class="svc-name">{name}</div>
      <div class="svc-desc">{desc}</div>
    </div>
    <span class="svc-dl">敬请期待</span>
  </a>'''

        # 网络标识
        if is_lan:
            net_badge_style = 'background:#00b894;color:#000'
            net_badge_text = 'LAN'
        elif has_ipv6:
            net_badge_style = 'background:#0984e3;color:#fff'
            net_badge_text = 'IPv6'
        else:
            net_badge_style = 'background:#6c5ce7;color:#fff'
            net_badge_text = 'Tunnel'
        net_badge = f'<span id="net-badge" style="display:inline-block;{net_badge_style};border-radius:4px;padding:1px 8px;font-size:.55em;font-weight:700;vertical-align:middle;margin-left:8px;transition:all .3s">{net_badge_text}</span>'

        html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no">
<title>尚唯 · ShangWei</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',sans-serif;background:#08080f;color:#e0e0e0;min-height:100vh;display:flex;flex-direction:column;align-items:center}}
.hero{{width:92%;max-width:480px;margin:32px auto 0;text-align:center}}
.hero h1{{font-size:2.2em;font-weight:800;background:linear-gradient(135deg,#e84393,#6c5ce7,#00b894);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;letter-spacing:2px}}
.hero .sub{{font-size:.78em;color:#555;letter-spacing:6px;margin-top:6px}}
.services{{width:92%;max-width:480px;margin:24px auto 0}}
.svc{{background:rgba(255,255,255,.04);border:1px solid rgba(255,255,255,.07);border-radius:14px;padding:14px 16px;margin-bottom:10px;display:flex;align-items:center;gap:12px;text-decoration:none;color:inherit;transition:all .2s}}
.svc:hover{{background:rgba(255,255,255,.08);border-color:rgba(255,255,255,.15)}}
.svc:active{{transform:scale(.98)}}
.svc-icon{{width:44px;height:44px;border-radius:12px;display:flex;align-items:center;justify-content:center;flex-shrink:0;font-size:1.4em}}
.svc-info{{flex:1;min-width:0}}
.svc-name{{font-size:.92em;font-weight:700;color:#fff}}
.svc-desc{{font-size:.68em;color:#888;margin-top:2px;line-height:1.4}}
.svc-dl{{display:inline-block;background:#d4a04a;color:#000;border-radius:6px;padding:5px 12px;font-size:.68em;font-weight:600;text-decoration:none;flex-shrink:0;white-space:nowrap}}
.svc-dl:hover{{opacity:.85}}
.coming{{opacity:.45;pointer-events:none}}
.coming .svc-dl{{background:#444;color:#888}}
.ft{{text-align:center;padding:20px;font-size:.58em;color:#2a2a3a;margin-top:auto}}
</style>
</head>
<body>

<div class="hero">
  <h1>尚唯{net_badge}</h1>
  <div class="sub">SHANGWEI</div>
</div>

<div class="services">
{cards}
</div>

<div class="ft">ShangWei &copy; 2026</div>

</body>
</html>'''
        body = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.wfile.write(body)

    def _proxy_request(self, method='GET'):
        """反向代理请求到后�?""
        port, strip_prefix, matched_prefix = self._route()

        # 网关自身端点
        if port == 0:
            path = self.path.split('?')[0].lower()
            if path == '/_health':
                return self._handle_health()
            elif path == '/_hub':
                return self._handle_hub()
            elif path == '/_tunnel_url':
                return self._handle_tunnel_url()
            elif path.startswith('/_go/'):
                return self._handle_go()
            else:
                # 其他未匹配路径统一返回落地�?
                return self._handle_landing()

        # APK 下载（网关直接服务文件）
        if port == -1:
            return self._serve_file()

        # 预留服务（路由到自身8051）→ 返回"即将上线"占位�?
        if port == GATEWAY_PORT:
            return self._handle_coming_soon()

        # 云色需要认证：通过网关代理�?081的请求，网关自动注入认证
        # 安全性由网关本身保护（局域网/隧道才能到达网关�?
        # 直接访问8081端口的请求仍由云色server.py自己的认证逻辑处理
        if port == 8081:
            if not self._check_auth():
                # 客户端未带认证信息，网关自动注入（后续转发时带上�?
                pass

        # 读取请求�?
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else None

        # 构建转发路径（strip_prefix=True 时去掉前缀再转发给后端�?
        forward_path = self.path
        if strip_prefix and matched_prefix:
            path_no_query = self.path.split('?')[0]
            query = self.path.split('?', 1)[1] if '?' in self.path else ''
            forward_path = path_no_query[len(matched_prefix.rstrip('/')):] or '/'
            if query:
                forward_path += '?' + query

        # 内网智能重定向：内网用户访问HTML页面时，302到后端直�?
        if self._is_lan() and port != 8081:  # 云色有认证，不走直连
            path = self.path.split('?')[0].lower()
            accept = self.headers.get('Accept', '')
            # 只对浏览器导航请求重定向（Accept含text/html），API/AJAX不重定向
            is_browser_nav = 'text/html' in accept
            # 只对路径式的页面请求重定向（/mv/, /tv, /fifa/），带文件后缀的不重定�?
            is_path_page = (
                path.endswith('/') or
                ('.' not in path.split('/')[-1] and not path.startswith('/api'))
            )
            
            if is_browser_nav and is_path_page:
                lan_ip = '192.168.0.10'
                redirect_url = f'http://{lan_ip}:{port}{forward_path}'
                self.send_response(302)
                self.send_header('Location', redirect_url)
                self.send_header('Content-Length', '0')
                self.end_headers()
                return

        # 视频/音频大文件：/media/ 请求统一302到后端直�?
        # 原因：网关代理大文件流式传输性能差，直连后端体验最�?
        path_lower = self.path.split('?')[0].lower()
        if path_lower.startswith('/media/') and port in (8082, 8083):
            # 保留 query string
            qs = '?' + self.path.split('?', 1)[1] if '?' in self.path else ''
            redirect_path = forward_path + qs if forward_path.startswith('/media/') else self.path.split('?')[0] + qs
            if self._is_lan():
                redirect_url = f'http://192.168.0.10:{port}{redirect_path}'
            else:
                # 外网用户：统一�?direct.sethshi.xyz 直连后端
                redirect_url = f'http://direct.sethshi.xyz:{port}{redirect_path}'
            self.send_response(302)
            self.send_header('Location', redirect_url)
            self.send_header('Content-Length', '0')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            return

        # 调试日志(需GATEWAY_DEBUG=1才输�?
        if DEBUG:
            cf_ip = self.headers.get('Cf-Connecting-Ip', '')
            cf_ray = self.headers.get('Cf-Ray', '')
            if cf_ip or cf_ray:
                print(f'  [PROXY] path={self.path} client={self.client_address[0]} cf_ip={cf_ip} cf_ray={cf_ray[:20]}', flush=True)

        # IPv6直连优先：隧道用户有IPv6真实IP时，HTML页面302到直�?
        # ?tunnel=1 参数可强制走隧道(直连不通时的兜�?
        if not self._is_lan() and port != 8081 and 'tunnel=1' not in self.path:
            cf_ip = self.headers.get('Cf-Connecting-Ip', '')
            if ':' in cf_ip:
                # 隧道用户真实IP是IPv6�?02到直�?
                path = self.path.split('?')[0].lower()
                accept = self.headers.get('Accept', '')
                is_browser_nav = 'text/html' in accept
                is_path_page = (
                    path.endswith('/') or
                    ('.' not in path.split('/')[-1] and not path.startswith('/api'))
                )
                if DEBUG:
                    print(f'  [IPv6-CHECK] path={path} accept_has_html={is_browser_nav} is_page={is_path_page} accept={accept[:60]}', flush=True)
                if is_browser_nav and is_path_page:
                    # 用原始路�?含前缀)构建直连URL
                    direct_url = f'http://direct.sethshi.xyz:8051{self.path.split("?")[0]}'
                    self.send_response(302)
                    self.send_header('Location', direct_url)
                    self.send_header('Content-Length', '0')
                    self.send_header('Cache-Control', 'no-store')
                    self.end_headers()
                    return

        # 构建转发请求
        target_url = f'http://127.0.0.1:{port}{forward_path}'
        headers = {}
        for key in self.headers:
            if key.lower() not in ('host', 'connection', 'keep-alive',
                                    'proxy-authenticate', 'proxy-authorization',
                                    'te', 'trailers', 'transfer-encoding', 'upgrade'):
                headers[key] = self.headers[key]

        # 添加X-Forwarded�?
        headers['X-Forwarded-For'] = self.client_address[0]
        headers['X-Forwarded-Proto'] = 'https'  # 通过隧道来的都是HTTPS
        headers['X-Forwarded-Host'] = self.headers.get('Host', '')

        # 云色路由：网关自动注入Basic Auth（APK和浏览器访问网关时免感知�?
        # 安全性由网关本身保障（必须能到达网关8051才能访问），直接访问8081仍需认证
        if port == 8081 and not headers.get('Authorization'):
            auth_str = base64.b64encode(f'{AUTH_USER}:{AUTH_PASS}'.encode()).decode()
            headers['Authorization'] = f'Basic {auth_str}'

        try:
            req = urllib.request.Request(target_url, data=body, headers=headers, method=method)
            resp = urllib.request.urlopen(req, timeout=60)

            self.send_response(resp.status)
            for key, val in resp.getheaders():
                if key.lower() not in ('connection', 'transfer-encoding', 'keep-alive'):
                    self.send_header(key, val)
            self.end_headers()

            # 流式转发（支持大文件/视频/音频�?
            while True:
                chunk = resp.read(65536)
                if not chunk:
                    break
                self.wfile.write(chunk)

        except urllib.error.HTTPError as e:
            self.send_response(e.code)
            for key, val in e.headers.items():
                if key.lower() not in ('connection', 'transfer-encoding', 'keep-alive'):
                    self.send_header(key, val)
            self.end_headers()
            e_body = e.read()
            if e_body:
                self.wfile.write(e_body)

        except (ConnectionRefusedError, urllib.error.URLError) as e:
            srv_name = '未知'
            for key, svc in SERVICES.items():
                if svc['port'] == port:
                    srv_name = svc['name']
                    break
            self.send_response(502)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            html = f'<html><body><h2>502 Service Unavailable</h2><p>{srv_name} (端口 {port}) 服务未响�?/p></body></html>'
            self.send_header('Content-Length', str(len(html.encode())))
            self.end_headers()
            self.wfile.write(html.encode())

        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def do_GET(self):
        self._proxy_request('GET')

    def do_POST(self):
        self._proxy_request('POST')

    def do_HEAD(self):
        self._proxy_request('HEAD')

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS, HEAD')
        self.send_header('Access-Control-Allow-Headers', 'Range, Content-Type, Authorization')
        self.send_header('Access-Control-Max-Age', '86400')
        self.send_header('Content-Length', '0')
        self.end_headers()

    def log_message(self, format, *args):
        sys.stdout.write(f"{self.log_date_time_string()}  {args[0]}\n")
        sys.stdout.flush()


if __name__ == '__main__':
    # pythonw 后台运行时日志写入文�?
    if sys.executable.endswith('pythonw.exe'):
        log_path = os.path.join(GL_DIR, 'gateway.log')
        sys.stdout = open(log_path, 'a', encoding='utf-8')
        sys.stderr = sys.stdout

    # 允许端口复用（重启时不用等TIME_WAIT�?
    socketserver.TCPServer.allow_reuse_address = True

    # 创建双栈服务器（IPv6 + IPv4�?
    import socket as _socket
    class DualStackTCPServer(socketserver.ThreadingTCPServer):
        """同时监听 IPv4 �?IPv6 �?TCP 服务�?""
        address_family = _socket.AF_INET6
        
        def server_bind(self):
            # 允许 IPv6 socket 同时接受 IPv4 连接（dual-stack�?
            # Windows 默认 IPV6_V6ONLY=0，但显式设置更保�?
            try:
                self.socket.setsockopt(_socket.IPPROTO_IPV6, _socket.IPV6_V6ONLY, 0)
            except (AttributeError, OSError):
                pass
            super().server_bind()

    server = DualStackTCPServer(('::', GATEWAY_PORT), GatewayHandler)
    server.daemon_threads = True

    # 获取本机IP
    _local_ip = '127.0.0.1'
    try:
        _s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        _s.connect(('8.8.8.8', 80))
        _local_ip = _s.getsockname()[0]
        _s.close()
    except Exception:
        pass

    now = time.strftime('%Y-%m-%d %H:%M:%S')
    print('=' * 50)
    print(f'  尚唯全站反向代理网关 v2  [{now}]')
    print(f'  网关端口: {GATEWAY_PORT}')
    print(f'  局域网:   http://{_local_ip}:{GATEWAY_PORT}/')
    print(f'  后端服务:')
    for key, svc in SERVICES.items():
        print(f'    {svc["name"]:4s} -> {svc["port"]}  ({key})')
    print(f'  路由条目: {len(ROUTES)}')
    print(f'  健康检�? /_health')
    print(f'  服务导航: /_hub')
    print('=' * 50)
    print()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\n  网关已停�?)
        server.server_close()
