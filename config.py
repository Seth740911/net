#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
尚唯�?�?全局统一配置
所有基础设施脚本（supervisor / tunnel-watcher / ddns-updater / gateway）的唯一配置源�?
改端口、加服务、换路径，只改这一个文件�?
"""

import os

# ====== 域名 ======
DOMAIN = "sethshi.xyz"           # 主域名（Cloudflare 管理�?
DOMAIN_LEGACY = "sethshi.dynv6.net"  # 旧域名（IPv6 直连备用�?

# ====== SERVER 根目�?======
SERVER_DIR = r"G:\AI\SERVER"
LOG_DIR = os.path.join(SERVER_DIR, "logs")
TEMP_DIR = os.path.join(SERVER_DIR, ".temp")

# ====== 网关 ======
GATEWAY_PORT = 8051
GATEWAY_HOST = "127.0.0.1"       # �?IPv4，避�?localhost 解析�?IPv6

# ====== 后端服务定义 ======
# key: 短标�? name: 中文�? port: 端口, dir: 项目目录, script: 启动脚本, mode: always/ondemand
SERVICES = {
    "gl":   {"name": "云色", "port": 8081, "dir": r"G:\AI\GL",   "script": "server.py", "mode": "ondemand"},
    "mv":   {"name": "云影", "port": 8082, "dir": r"G:\AI\MV",   "script": "server.py", "mode": "always"},
    "yy":   {"name": "云音", "port": 8083, "dir": r"G:\AI\YY",   "script": "server.py", "mode": "always"},
    "pz":   {"name": "云册", "port": 8084, "dir": r"G:\AI\PZ",   "script": "server.py", "mode": "always"},
    "qy":   {"name": "云听", "port": 8085, "dir": r"G:\AI\QY",   "script": "server.py", "mode": "always"},
    "fifa": {"name": "FIFA", "port": 8086, "dir": r"G:\AI\FIFA", "script": "server.py", "mode": "always"},
}

# ====== 未来扩展（取消注释即可启用） ======
# SERVICES["yl"] = {"name": "云旅", "port": 8087, "dir": r"G:\AI\YL", "script": "server.py", "mode": "always"}
# SERVICES["yg"] = {"name": "云管", "port": 8088, "dir": r"G:\AI\YG", "script": "server.py", "mode": "always"}

# ====== 云色认证 ======
AUTH_USER = "seth"
AUTH_PASS = "${AUTH_PASS}"
GL_IDLE_TIMEOUT = 300             # 云色闲置休眠秒数

# ====== Cloudflared ======
CLOUDFLARED_EXE = os.path.join(SERVER_DIR, "cloudflared", "cloudflared.exe")
TUNNEL_URL_FILE = os.path.join(SERVER_DIR, "tunnel_url.txt")
TUNNEL_NAME = "shangwei"          # 命名隧道名称（配隧道时创建）

# ====== dynv6 DNS ======
DYNV6_TOKEN = "${DYNV6_TOKEN}"
DYNV6_ZONE_ID = "5481943"
DYNV6_TXT_RECORD_ID = "81071273"  # tunnel.sethshi.dynv6.net
DYNV6_AAAA_RECORD_ID = "80763369"  # sethshi.dynv6.net AAAA

# ====== 网关路由�?======
# (路径前缀, 后端端口, 备注)
# 顺序敏感：更具体的前缀放在前面，先匹配先生�?
ROUTES = [
    # --- 云影 (8082) ---
    ("/tv/simple",     8082, "云影TV简易列�?),
    ("/tv/vlcgo",      8082, "云影VLC跳转"),
    ("/tv/vlctest",    8082, "云影VLC测试"),
    ("/tv/data/",      8082, "云影系列数据"),
    ("/tv",            8082, "云影TV入口"),
    ("/app",           8082, "云影APP"),
    ("/vlc",           8082, "云影VLC导航"),
    ("/m3u/",          8082, "云影M3U播放列表"),
    ("/playlist",      8082, "云影播放列表"),
    ("/localplay",     8082, "云影本机播放"),
    ("/media/H/",      8082, "云影H盘媒�?),
    ("/media/I/",      8082, "云影I盘媒�?),
    ("/media/J/",      8082, "云影J盘媒�?),
    ("/api/update",    8082, "云影更新扫描"),
    ("/api/kodi",      8082, "云影KODI控制"),
    ("/engine/",       8082, "云影引擎资源"),
    ("/data/",         8082, "云影数据"),
    ("/posters/",      8082, "云影海报"),
    ("/fanart/",       8082, "云影背景"),
    ("/actors/",       8082, "云影演员"),
    ("/config.js",     8082, "云影配置"),
    ("/tv2.js",        8082, "云影TV端JS"),
    ("/access.log",    8082, "云影访问日志"),

    # --- 云听 (8085) ---
    ("/tv.html",       8085, "云听TV页面"),
    ("/qy/",           8085, "云听前缀路由"),
    ("/qy.js",         8085, "云听TV端JS"),

    # --- 云音 (8083) ---
    ("/media/F/",      8083, "云音F盘媒�?),
    ("/media/G/",      8083, "云音G盘媒�?音源)"),
    ("/yy/",           8083, "云音前缀路由"),

    # --- 云册 (8084) ---
    ("/thumb/",        8084, "云册缩略�?),
    ("/pz/",           8084, "云册前缀路由"),

    # --- FIFA (8086) ---
    ("/wc-photos/",    8086, "FIFA球员�?),
    ("/wc-flags/",     8086, "FIFA国旗"),
    ("/api/stats",     8086, "FIFA统计"),
    ("/api/all-stats", 8086, "FIFA全站统计"),
    ("/api/sync",      8086, "FIFA分数同步"),
    ("/api/lineup",    8086, "FIFA阵容"),
    ("/api/video",     8086, "FIFA视频"),
    ("/api/videos",    8086, "FIFA视频映射"),
    ("/api/heartbeat", 8086, "FIFA心跳"),
    ("/api/diag",      8086, "FIFA诊断"),
    ("/dl/",           8086, "FIFA下载�?),
    ("/fifa",          8086, "FIFA页面"),
    ("/stats/",        8086, "FIFA统计�?),
    ("/all-stats/",    8086, "FIFA全站统计�?),
    ("/proxy/",        8086, "FIFA HLS代理"),
    ("/apk/",          8086, "APK下载"),
    ("/video/",        8086, "FIFA视频播放"),
    ("/fetch_scores",  8086, "FIFA抓分"),
    ("/wc-scores.json", 8086, "FIFA分数数据"),
]

# ====== 守护进程参数 ======
SUPERVISOR_CHECK_INTERVAL = 30    # supervisor 心跳间隔（秒�?
TUNNEL_CHECK_INTERVAL = 15        # tunnel-watcher 检测间隔（秒）
TUNNEL_RESTART_COOLDOWN = 20      # 隧道重启冷却（秒�?
TUNNEL_GATEWAY_WAIT = 120         # 等待网关就绪超时（秒�?
DDNS_CHECK_INTERVAL = 60          # DDNS 检测间隔（秒）

# ====== 退避策略（网络故障时防死循环） ======
MAX_BACKOFF = 900                 # 最大退避间�?15 分钟
BACKOFF_MULTIPLIER = 2            # 每次翻�?
INITIAL_RETRY_DELAY = 60          # 初始重试间隔 1 分钟

# ====== 日志轮转 ======
LOG_MAX_SIZE = 5 * 1024 * 1024    # 单个日志文件最�?5MB
LOG_TRIM_KEEP = 0.5               # 超过上限时截断，保留最�?50%
