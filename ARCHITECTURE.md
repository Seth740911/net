---
AIGC:
  ContentProducer: '001191110102MAD55U9H0F10002'
  ContentPropagator: '001191110102MAD55U9H0F10002'
  Label: '1'
  ProduceID: '5e8a22b9-fbc9-47c5-870a-9a08e64967ac'
  PropagateID: '5e8a22b9-fbc9-47c5-870a-9a08e64967ac'
  ReservedCode1: '3125c8ac-8fc3-49ca-a070-06e28c772c56'
  ReservedCode2: '3125c8ac-8fc3-49ca-a070-06e28c772c56'
---

# 尚唯云网络架构文�?

> 更新时间�?026-06-21
> 位置：G:\AI\SERVER\ARCHITECTURE.md

---

## 1. 架构总览

尚唯云是一套运行在 Windows 笔记本上的家�?个人云服务平台，通过反向代理网关统一入口，对外提�?Web 访问。核心设计原则：**零感知自动路�?* �?客户端无论在局域网、运营商 IPv6 还是�?IPv4 环境，都能自动选择最快路径访问服务�?

```
                    ┌──────────────────────────────────────────────────────�?
                    �?              Internet / 局域网                      �?
                    └──────┬──────────────┬──────────────┬─────────────────�?
                           �?             �?             �?
                    局域网直连       IPv6 直连      Cloudflare 隧道
                 192.168.0.10     direct.sethshi.xyz   tunnel.sethshi.xyz
                           �?             �?             �?
                           └──────────────┼──────────────�?
                                          �?
                                   ┌──────▼──────�?
                                   �?  网关 8051  �? gateway.py
                                   �? 反向代理     �? IPv6+IPv4 双栈
                                   └──────┬──────�?
                                          �?路由分发
                    ┌─────┬─────┬─────┬─────┼─────┬─────�?
                    �?    �?    �?    �?    �?    �?    �?
                   8081  8082  8083  8084  8085  8086  (端口)
                   云色  云影  云音  云册  云听  FIFA   (服务)
```

---

## 2. 三通道访问架构

| 通道 | 域名/IP | DNS 记录 | 协议 | 延迟参�?| 适用场景 |
|------|---------|----------|------|---------|---------|
| **1. 局域网直连** | `192.168.0.10:PORT` | 无需 DNS | HTTP | <5ms | 家中 WiFi |
| **2. IPv6 直连** | `direct.sethshi.xyz` �?`240e:...` | AAAA, DNS only, TTL=60 | HTTP | ~73ms | 运营�?IPv6 |
| **3. 隧道兜底** | `tunnel.sethshi.xyz` | CNAME �?cloudflared, Proxied | HTTPS | ~1291ms | �?IPv4 |

### DNS 配置（Cloudflare 管理，域�?sethshi.xyz�?

| 域名 | 类型 | �?| 代理状�?| 用�?|
|------|------|-----|---------|------|
| `www.sethshi.xyz` | CNAME | `tunnel.sethshi.xyz` | Proxied (橙色�? | 主站入口，走隧道 |
| `tunnel.sethshi.xyz` | CNAME | `tunnel.sethshi.xyz` | Proxied (橙色�? | APK 隧道回退、Cloudflare 隧道 |
| `direct.sethshi.xyz` | AAAA | 本机 IPv6 | DNS only (灰色�? | IPv6 直连快速通道 |
| `sethshi.xyz` | CNAME | `tunnel.sethshi.xyz` | Proxied | 根域�?|

### dynv6 备用域名

| 域名 | 用�?|
|------|------|
| `sethshi.dynv6.net` | IPv6 DDNS（AAA 动态更新）|
| `tunnel.sethshi.dynv6.net` | 旧隧�?TXT 记录（已弃用�?|

---

## 3. 端口与服务映�?

| 端口 | 服务 | 项目目录 | 模式 | 说明 |
|------|------|---------|------|------|
| **8051** | 网关 | G:\AI\SERVER | always | 统一入口，反向代�?|
| 8081 | 云色 | G:\AI\GL | ondemand | 5分钟闲置自动休眠，有请求唤醒 |
| 8082 | 云影 | G:\AI\MV | always | 视频流播放，支持 Range |
| 8083 | 云音 | G:\AI\YY | always | 音乐播放 |
| 8084 | 云册 | G:\AI\PZ | always | 图片相册 |
| 8085 | 云听 | G:\AI\QY | always | 在线电台/播客 |
| 8086 | FIFA | G:\AI\FIFA | always | 世界杯数据站 |

### 保留端口（未启用�?

| 端口 | 服务 | 项目目录 | 状�?|
|------|------|---------|------|
| 8087 | 云剧 | G:\AI\MD | coming soon |
| 8088 | 云旅 | G:\AI\LB | coming soon |
| 8089 | 云管 | G:\AI\SV | coming soon |

---

## 4. 网关路由规则

网关（gateway.py）监�?8051 端口，按 URL 路径前缀分发到后端�?*顺序敏感，具体前缀优先匹配**�?

### 云影 (8082)

| 路径前缀 | 说明 |
|---------|------|
| `/tv/simple`, `/tv/vlcgo`, `/tv/vlctest` | TV 端页�?|
| `/tv/data/`, `/tv` | TV 数据与入�?|
| `/app`, `/vlc` | APP �?VLC 导航 |
| `/m3u/`, `/playlist`, `/localplay` | 播放列表 |
| `/media/H/`, `/media/I/`, `/media/J/` | 外挂磁盘媒体 |
| `/api/update`, `/api/kodi` | 扫描�?KODI 控制 |
| `/engine/`, `/data/` | 引擎资源 |
| `/posters/`, `/fanart/`, `/actors/` | 海报/背景/演员 |
| `/config.js`, `/tv2.js` | 配置�?TV �?JS |
| `/mv/` | 云色前缀路由（strip�?|

### 云听 (8085)

| 路径前缀 | 说明 |
|---------|------|
| `/tv.html` | TV 端页�?|
| `/qy/` | 前缀路由（strip�?|
| `/qy.js` | TV �?JS |

### 云音 (8083)

| 路径前缀 | 说明 |
|---------|------|
| `/media/F/`, `/media/G/` | 磁盘媒体（音源） |
| `/yy/` | 前缀路由（strip�?|

### 云册 (8084)

| 路径前缀 | 说明 |
|---------|------|
| `/thumb/` | 缩略�?|
| `/pz/` | 前缀路由（strip�?|

### FIFA (8086)

| 路径前缀 | 说明 |
|---------|------|
| `/wc-photos/`, `/wc-flags/` | 球员�?国旗 |
| `/api/stats`, `/api/all-stats`, `/api/sync` | 数据接口 |
| `/api/lineup`, `/api/video`, `/api/videos` | 阵容/视频 |
| `/api/heartbeat`, `/api/diag` | 心跳/诊断 |
| `/dl/`, `/fifa`, `/apk/`, `/stats/`, `/video/` | 页面 |
| `/fetch_scores`, `/wc-scores.json` | 抓分/分数数据 |

### 网关自身端点

| 路径 | 说明 |
|------|------|
| `/_health` | 健康检查（JSON，含所有服务状态） |
| `/_hub` | 服务导航�?|
| `/_tunnel_url` | 当前隧道 URL（纯文本�?|
| `/_go/{prefix}/` | 智能跳转（根据客户端网络类型 302�?|
| `/dl/*` | APK 本地下载（serve �?install 目录�?|
| `/` | 落地页（服务卡片 + 网络标识 + APK 下载�?|

### 网关特殊功能

- **Basic Auth**�?081（云色）需要认证，用户 `seth`，密�?`REDACTED_AUTH_PASS`
- **LAN 自动跳转**：局域网浏览器访�?HTML 页面�?302 跳转到直�?LAN URL
- **IPv6 直连优化**：隧道用�?IPv6 真实 IP �?302 �?`direct.sethshi.xyz`
- **Range 请求透传**：视�?音频 seek 支持
- **前缀剥离**：`/mv/` 类路由转发到后端时去掉前缀（`/mv/mob.html` �?后端收到 `/mob.html`�?
- **502 自定义页�?*：后端挂了显示中文服务名

---

## 5. APK 智能路由（三探针�?

每个 APK 内置三探针连接策略，启动时自动选择最快路径，用户无需手动切换�?

```
启动 APK
  �?
  �?
Probe 1: LAN HTTP HEAD
  URL: http://192.168.0.10:{PORT}/
  超时: 500ms
  �?
  ├─ 成功 �?http://192.168.0.10:{PORT}{PREFIX}/  (最�?
  �?
  └─ 失败 �?
Probe 2: IPv6 DoH 解析
  请求: https://dns.alidns.com/resolve?name=sethshi.dynv6.net&type=AAAA
  解析 JSON �?"data" 字段，提取含 ":" 且长�?10 �?IPv6 地址
  �?
  ├─ 成功 �?http://[{IPv6}]:{PORT}{PREFIX}/  (快�?
  �?
  └─ 失败 �?
Probe 3: 隧道兜底
  URL: https://tunnel.sethshi.xyz{PREFIX}/  (可用)
```

### 为什么用 DoH 而不是系�?DNS�?

运营�?DNS �?AAAA-only 域名返回 NXDOMAIN。通过 DoH（dns.alidns.com）直接查询，规避运营�?DNS 兼容性问题�?

### APK 运行�?URL 重写

`SVWVC`（WebViewClient）在页面导航时也会做智能路由�?
- `shouldOverrideUrlLoading()`：拦截所�?URL，对 `tunnel.sethshi.xyz` 的请求做 LAN→IPv6→隧�?优先级选择
- `onReceivedError()`：IPv6 连接失败时清除缓存并回退到隧�?
- 自定义协议：`launch://`（首页）、`orientation://`（旋转）、`localplay://`（本机播放）

---

## 6. 守护与自动化

### 进程架构

```
Windows 启动
  �?
  �?
ShangWeiSupervisor.lnk  �? pythonw supervisor.py  (后台)
  �?
  ├── 监控: 云色 8081 (ondemand, 网关唤醒)
  ├── 监控: 云影 8082 (always, 30s 心跳)
  ├── 监控: 云音 8083 (always, 30s 心跳)
  ├── 监控: 云册 8084 (always, 30s 心跳)
  ├── 监控: 云听 8085 (always, 30s 心跳)
  ├── 监控: FIFA  8086 (always, 30s 心跳)
  ├── 监控: 网关  8051 (always, 30s 心跳)
  └── 管理: tunnel-watcher.py (进程检�? 异常则重�?
```

### supervisor.py �?服务守护

| 参数 | �?|
|------|-----|
| 心跳间隔 | 30 �?|
| 启动等待 | 每服务最�?15 �?|
| 残留清理 | `netstat -ano` �?PID �?`taskkill /F` |
| 单实例锁 | `.temp/supervisor.lock` |
| 日志 | `supervisor.log`（pythonw 自动写文件） |

云色�?081）是 `ondemand` 模式：supervisor 不管理它的生命周期，由网关按需唤醒�? 分钟闲置后自动休眠�?

### tunnel-watcher.py �?隧道 + DDNS 守护

| 参数 | �?|
|------|-----|
| 隧道名称 | `sv-tunnel`（Cloudflare 命名隧道�?|
| 隧道 ID | `REDACTED_TUNNEL_ID` |
| cloudflared 路径 | `G:\AI\SERVER\cloudflared\cloudflared.exe` |
| 检测间�?| 30 �?|
| 重启冷却 | 20 �?|
| 网关等待 | 120 秒（隧道依赖网关存活�?|
| DNS DDNS 主机 | `direct.sethshi.xyz` |
| IPv6 检�?| `Get-NetIPAddress` 过滤 `240e*` + `RouterAdvertisement` |
| 单实例锁 | `.temp/tunnel-watcher.lock` |
| PID 文件 | `.temp/tunnel-watcher.pid` |
| 日志 | `tunnel-watcher.log` |

Cloudflare API�?
- Zone ID: `REDACTED_CF_ZONE_ID`
- Token: `REDACTED_CF_TOKEN`
- 方法: PATCH AAAA 记录

### ddns-updater.py �?dynv6 DDNS

| 参数 | �?|
|------|-----|
| 检测间�?| 60 �?|
| 目标 | `sethshi.dynv6.net` AAAA 记录 |
| dynv6 Zone ID | `5481943` |
| AAAA 记录 ID | `80763369` |
| 单实例锁 | `.temp/ddns.lock` |
| 日志 | `logs/ddns.log` |

### supervisor_watchdog.py �?看门�?

Windows 计划任务 `ShangWeiWatchdog`，每 5 分钟检�?supervisor 是否存活，不存活则重启。防�?supervisor 自身崩溃后无人恢复�?

---

## 7. 文件清单

### G:\AI\SERVER\ �?基础设施根目�?

| 文件 | 大小 | 用�?|
|------|------|------|
| `config.py` | 5.8 KB | **全局统一配置** �?端口、域名、路由表、守护参数，改配置只改此文件 |
| `gateway.py` | 35.2 KB | **反代网关** �?8051 端口，路由分发，LAN/IPv6/隧道智能跳转 |
| `supervisor.py` | 9.5 KB | **服务守护** �?30s 心跳，自动重启崩溃服�?|
| `tunnel-watcher.py` | 10.5 KB | **隧道守护** �?cloudflared 监控 + IPv6 DDNS |
| `ddns-updater.py` | 5.2 KB | **dynv6 DDNS** �?更新 sethshi.dynv6.net AAAA |
| `sv_utils.py` | 2.0 KB | **共享工具** �?`process_exists()` (ctypes) + `port_alive()` (socket) |
| `build_service_apks.py` | 14 KB | **APK 批量构建** �?基于 apk-template 生成 7 个服�?APK |
| `cutover.py` | 9.9 KB | **割接脚本** �?从旧架构切换到新架构（一次性运行） |
| `firewall_setup.py` | 2.3 KB | **防火墙配�?* �?开�?8051/8081-8086 端口（一次性运行） |
| `supervisor_watchdog.py` | 4.7 KB | **看门�?* �?计划任务�? 分钟检�?supervisor |
| `restore_template.py` | 1.0 KB | 模板恢复辅助 |
| `restore_v2.py` | 1.3 KB | 模板恢复辅助 v2 |
| `build_mv_test.py` | 3.9 KB | MV 单独构建测试 |
| `HANDOVER.md` | 6.3 KB | 项目交接文档 |
| `tunnel_url.txt` | 0 | 当前隧道 URL（由 tunnel-watcher 写入�?|

### G:\AI\SERVER\apk-template\ �?APK 构建模板

| 文件 | 用�?|
|------|------|
| `AndroidManifest.xml` | 清单：INTERNET + ACCESS_NETWORK_STATE 权限，usesCleartextTraffic=true，minSdk=19，targetSdk=28 |
| `apktool.yml` | apktool 构建配置 |
| `res/mipmap-xxxhdpi/ic_launcher.png` | 应用图标（构建时替换�?|
| `res/values/strings.xml` | 应用名（默认"尚唯"，构建时替换�?|
| `res/values/styles.xml` | AppTheme: NoTitleBar.Fullscreen |
| **`smali/com/seth/shangwei/MainActivity.smali`** | **核心�?* WebView 宿主 + 三探�?`_pickStartUrl()` + 双击退�?+ 启动�?|
| **`smali/com/seth/shangwei/SVWVC.smali`** | **核心�?* 智能 WebViewClient �?运行�?URL 重写、LAN 检测、IPv6 解析、错误回退、Basic Auth 自动填充 |
| `smali/com/seth/shangwei/SVWCC.smali` | WebChromeClient �?全屏视频播放 |
| `smali/com/seth/shangwei/R*.smali` | 资源类（mipmap, string, style�?|
| `smali/android/**/*.smali` | Android 框架 stub（Activity, WebView, WebViewClient 等） |

模板包名�?`com.seth.shangwei`，构建时�?`build_service_apks.py` 重命名为各服务包名（�?`com.seth.mv`）�?

### G:\AI\SERVER\apk-template.BAK\ �?模板备份

修改模板前的完整备份，结构与 `apk-template` 相同�?

### G:\AI\SERVER\install\ �?APK 部署目录

网关 `/dl/*` 端点从此目录提供 APK 下载。当前部署的 7 个正�?APK�?

| 文件 | 大小 | 服务 |
|------|------|------|
| `sv-mv.apk` | 82 KB | 尚唯云影 |
| `sv-yy.apk` | 86 KB | 尚唯云音 |
| `sv-pz.apk` | 79 KB | 尚唯云册 |
| `sv-qy.apk` | 77 KB | 尚唯云听 |
| `sv-fifa.apk` | 83 KB | FIFA 2026 |
| `sv-mv-tv.apk` | 82 KB | 尚唯云影 TV |
| `sv-qy-tv.apk` | 77 KB | 尚唯云听 TV |

其余为旧版本 APK 保留文件（sv4/sv5/SVTV 系列），可按需清理�?

### G:\AI\SERVER\cloudflared\ �?Cloudflare 隧道客户�?

| 文件 | 大小 |
|------|------|
| `cloudflared.exe` | 51.6 MB |

配置文件：`C:\Users\seth\.cloudflared\config.yml`

```yaml
tunnel: REDACTED_TUNNEL_ID
credentials-file: C:\Users\seth\.cloudflared\REDACTED_TUNNEL_ID.json
ingress:
  - hostname: www.sethshi.xyz
    service: http://127.0.0.1:8051
  - hostname: sethshi.xyz
    service: http://127.0.0.1:8051
  - hostname: tunnel.sethshi.xyz
    service: http://127.0.0.1:8051
  - service: http_status:404
```

### G:\AI\APK\ �?APK 构建输出目录

| 文件 | 大小 | 用�?|
|------|------|------|
| `apktool.jar` | 22.7 MB | APK 反编�?编译工具 (v2.9.3) |
| `debug.keystore` | 2.6 KB | APK 签名密钥 (password: android, alias: debugkey) |
| `sv-mv.apk` | 82 KB | 云影 APK（构建输出，部署时复制到 install�?|
| `sv-yy.apk` ~ `sv-qy-tv.apk` | 77-86 KB | 其余 6 �?APK 构建输出 |

### G:\AI\APK\icons\ �?应用图标

| 文件 | 对应服务 |
|------|---------|
| `mv-yunying.jpg` | 云影 |
| `yy-yunyin.jpg` | 云音 |
| `pz-yunce.jpg` | 云册 |
| `qy-yunting.jpg` | 云听 |
| `fifa.jpg` | FIFA |
| `gl-yunse.jpg` | 云色 |
| `lb-yunlv.jpg` | 云旅 |
| `md-yunju.jpg` | 云剧 |
| `td-yunguan.jpg` | 云管 |

---

## 8. APK 构建流水�?

```
apk-template/              build_service_apks.py              G:\AI\APK\             G:\AI\SERVER\install\
(模板 com.seth.shangwei)    ─────────────────────�?          (构建输出)              (部署目录)
                               �?
                               ├── 1. 复制模板�?.temp/build-{id}/
                               ├── 2. 替换图标 (icons/ �?mipmap)
                               ├── 3. 替换 AndroidManifest (包名、屏幕方�?
                               ├── 4. 替换 strings.xml (应用�?
                               ├── 5. 重命�?smali 包目�?(com/seth/shangwei �?com/seth/mv)
                               ├── 6. 替换 smali 包名引用
                               ├── 7. Patch SVWVC: LAN_PORT + SERVICE_PREFIX
                               ├── 8. apktool b �?unsigned.apk
                               ├── 9. jarsigner �?signed.apk
                               └── 10. zipalign �?final.apk
```

### APK 配置矩阵

| 服务 | 包名 | LAN_PORT | SERVICE_PREFIX | 图标 | 屏幕方向 |
|------|------|----------|---------------|------|---------|
| 云影 | com.seth.mv | 8082 | /mv | mv-yunying.jpg | unspecified |
| 云音 | com.seth.yy | 8083 | /yy | yy-yunyin.jpg | portrait |
| 云册 | com.seth.pz | 8084 | /pz | pz-yunce.jpg | portrait |
| 云听 | com.seth.qy | 8085 | /qy | qy-yunting.jpg | portrait |
| FIFA | com.seth.fifa | 8086 | /fifa | fifa.jpg | portrait |
| 云影TV | com.seth.mv.tv | 8082 | /mv | mv-yunying.jpg | landscape |
| 云听TV | com.seth.qy.tv | 8085 | /qy | qy-yunting.jpg | landscape |

### 构建命令

```powershell
cd G:\AI\SERVER; python build_service_apks.py
```

### 签名信息

- 密钥库：`G:\AI\APK\debug.keystore`
- 密码：`android`
- 别名：`debugkey`

---

## 9. 凭证与密�?

| 凭证 | �?| 用�?|
|------|-----|------|
| 云色 Basic Auth | seth / REDACTED_AUTH_PASS | 云色(8081)访问认证 |
| APK 签名密钥 | debug.keystore / android / debugkey | APK 签名 |
| Cloudflare API Token | `REDACTED_CF_TOKEN` | DNS 记录管理 |
| Cloudflare Zone ID | `REDACTED_CF_ZONE_ID` | sethshi.xyz |
| Cloudflare Tunnel ID | `REDACTED_TUNNEL_ID` | sv-tunnel |
| dynv6 Token | `REDACTED_DYNV6_TOKEN` | dynv6 DDNS |
| dynv6 Zone ID | `5481943` | dynv6 区域 |
| dynv6 AAAA Record ID | `80763369` | sethshi.dynv6.net |

---

## 10. 网络环境信息

| 项目 | �?|
|------|-----|
| 局域网 IP | 192.168.0.10 |
| 公网 IPv4 | 182.200.246.86（动态） |
| 公网 IPv6 | 240e:30d:17f:bc00:7cb2:248f:8fe3:901（动态，前缀可能变） |
| 代理 | Clash Verge, 端口 7897（需同时启用系统代理+TUN�?|
| FIFA API | 直连可用，不需代理 |
| 测试手机 | Honor RNA-AN00 (Android 14) |

---

## 11. 开机自启链

```
Windows 启动
  └─ Startup\ShangWeiSupervisor.lnk
       └─ pythonw G:\AI\SERVER\supervisor.py (后台)
            ├─ 顺序启动 8082-8086 后端服务
            ├─ 启动 gateway.py (8051)
            ├─ 启动 tunnel-watcher.py
            └─ 30s 心跳循环

计划任务兜底:
  ShangWeiWatchdog �?�?分钟检�?supervisor 是否存活
```

### 防火墙规则（需管理员一次性运行）

```powershell
python G:\AI\SERVER\firewall_setup.py
```

开放端口：8051, 8081-8086，规则名称前缀 `ShangWei-`�?

---

## 12. 临时文件与锁

| 路径 | 用�?|
|------|------|
| `.temp/supervisor.lock` | supervisor 单实例锁 |
| `.temp/supervisor.pid` | supervisor PID（未使用，保留） |
| `.temp/tunnel-watcher.lock` | tunnel-watcher 单实例锁 |
| `.temp/tunnel-watcher.pid` | tunnel-watcher PID |
| `.temp/ddns.lock` | ddns-updater 单实例锁 |
| `.temp/current_ipv6.txt` | 上次检测到�?IPv6 地址缓存 |
| `.temp/build-{id}/` | APK 构建临时目录 |

---

## 13. 已知问题与注意事�?

1. **IPv6 前缀可能�?* �?运营商可能更�?IPv6 前缀，tunnel-watcher 30s 检�?+ Cloudflare API 更新
2. **隧道延迟�?* �?快速隧�?~1.3s，IPv6 直连 ~73ms，差�?15 倍；优先使用 IPv6 直连
3. **APK `_pickStartUrl()` 在主线程** �?探测期间（最�?~6s）UI 无响应，可考虑异步
4. **云色 ondemand** �?首次访问需等唤醒（冷启�?~3s），之后 5 分钟内热访问无延�?
5. **APK 版本号未自增** �?覆盖安装需先卸载旧�?
6. **install 目录有旧�?APK** �?sv4/sv5/SVTV 系列可按需清理

> AI生成