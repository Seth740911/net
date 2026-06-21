# 尚唯 APK 项目交接文档

**日期**: 2026-06-20  
**状态**: 未完成，WiFi LAN访问问题未解决

---

## 一、项目概述

为"尚唯云影/云音/云听"等服务的Android端提供APK，核心功能是在WebView中加载Web服务，并根据网络环境自动选择最佳访问路径（LAN → IPv6 → 隧道）。

---

## 二、文件位置

| 用途 | 路径 |
|------|------|
| 项目交接文档 | `G:\AI\SERVER\HANDOVER.md`（本文件） |
| APK构建模板 | `G:\AI\SERVER\apk-template\` |
| 构建脚本 | `G:\AI\SERVER\build_service_apks.py` |
| 构建产物输出 | `G:\AI\APK\` |
| 模板smali源码 | `G:\AI\SERVER\apk-template\smali\com\seth\shangwei\` |

---

## 三、核心架构：三探针路由

### 设计目标
WiFi环境下优先走局域网（`192.168.0.10:{PORT}`），无WiFi或LAN不可达时走隧道。

### 三探针逻辑（`MainActivity._pickStartUrl()`）

```
探针1: LAN探测
  - HTTP HEAD http://192.168.0.10:{PORT}/  超时500ms
  - 成功 → 返回 http://192.168.0.10:{PORT}{PREFIX}/

探针2: IPv6解析（DoH）
  - 通过 https://dns.alidns.com/resolve?name=sethshi.dynv6.net&type=AAAA 解析AAAA记录
  - 成功 → 返回 http://[{IPv6}]:{PORT}{PREFIX}/

探针3: 隧道兜底
  - 返回 https://tunnel.sethshi.xyz{PREFIX}/
```

### 当前状态（⚠️ 有问题）

**模板中 `_pickStartUrl()` 已被禁用**。目前 `MainActivity.smali` 的 `onCreate` 直接硬编码加载 `http://192.168.0.10:{PORT}/`，跳过了三探针逻辑。

原因：smali实现的 `_pickStartUrl()` 和 `_resolveIPv6()` 在 Android 14 ART 下触发 `VerifyError`，导致APP闪退，多次修复未果。

---

## 四、已知问题清单

### 🔴 严重 — 未解决

#### 1. Android 14 ART VerifyError（闪退）
- **现象**: APP启动即闪退，logcat显示 `VerifyError` in `SVWVC` 或 `MainActivity`
- **根因**: ART验证器严格检查寄存器类型，smali手写代码极易引入类型冲突
- **已尝试的修复**:
  - 删除 `SVWVC.<init>` 中的 `iput-object v0, v0=const/4 0x0`（把int当对象引用）
  - 将 `LAN_PORT`/`SERVICE_PREFIX` 从 `private static` 改为 package-private
  - 删除 `_resolveIPv6()` 中的缓存逻辑（long类型v1与String类型v1冲突）
  - 参考 sv-qy.apk（云听，正常工作）的smali重新实现
- **结果**: 均失败，构建出的APK仍闪退
- **建议解法**: 用Java重写三探针逻辑，编译为aar，重新打包；或放弃三探针，只保留隧道URL

#### 2. WiFi环境下不走LAN（当前表现）
- **现象**: 即使手机连着家里WiFi，也是走隧道URL
- **原因**: 当前模板已硬编码为直连 `192.168.0.10`，但三探针逻辑被禁用，实际上没有探测LAN是否可达
- **注意**: 需要恢复三探针逻辑才能根本性解决

### 🟡 中等 — 已解决但需留意

#### 3. Android 14 WifiManager API 全部返回0
- **现象**: `wifiInfo.networkId`、`wifiInfo.rssi` 等均返回0或-1
- **结论**: Android 14已废弃这些API，不能用WifiManager判断是否连着特定WiFi
- **解法**: 用 `ConnectivityManager` + `LinkProperties` 获取IP地址，或做HTTP HEAD探针（当前方案）

---

## 五、各APK配置

| 服务名 | 包名 | LAN端口 | URL前缀 | 屏幕方向 |
|--------|------|---------|---------|----------|
| 云影(mv) | com.seth.shangwei.mv | 8082 | /mv | 竖屏 |
| 云音(yy) | com.seth.shangwei.yy | 8083 | /yy | 竖屏 |
| 云听(qy) | com.seth.shangwei.qy | 8085 | /qy | 竖屏 |
| 云盘(pz) | com.seth.shangwei.pz | 8084 | /pz | 竖屏 |
| FIFA | com.seth.shangwei.fifa | 8086 | /fifa | 竖屏 |
| 云影TV | com.seth.shangwei.mv | 8082 | /mv | 横屏 |
| 云听TV | com.seth.shangwei.qy | 8085 | /qy | 横屏 |

> 注：TV版横屏在 `build_service_apks.py` 中通过替换 `android:screenOrientation="portrait"` 为 `"landscape"` 实现。

---

## 六、构建流程

```bash
cd G:\AI\SERVER
python build_service_apks.py
```

脚本工作流：
1. 清空并复制 `apk-template` → 临时目录
2. 批量替换包名（如 `com/seth/shangwei` → `com/seth/shangwei/mv`）
3. 根据配置patch smali文件中的端口和URL前缀
4. 用 `apktool b` 重新打包
5. 用 `apksigner` 签名
6. 输出到 `G:\AI\APK\`

---

## 七、关键smali文件说明

### `MainActivity.smali`
- `onCreate()` — 入口，当前直接加载LAN URL（应恢复三探针调用）
- `_pickStartUrl()` — 三探针路由（当前被跳过）
- `_resolveIPv6()` — DoH解析AAAA记录

### `SVWVC.smali`（WebViewClient）
- `shouldInterceptRequest()` — 拦截资源请求，实现URL替换
- `onPageFinished()` — 页面加载完成后的处理
- `LAN_PORT` / `SERVICE_PREFIX` — 静态字段，供URL拼装使用

### `SVWCC.smali`（WebChromeClient）
- 处理JS对话框、全屏等

---

## 八、参考：sv-qy.apk（云听，正常工作）

云听APK可以正常访问，但它的实现更简单：
- `_resolveIPv6()` **没有缓存逻辑**，每次调用都重新DoH解析（纯函数）
- 没有 `_pickStartUrl()` 中的复杂探测，直接走隧道

这说明：**简单的smali实现能在Android 14上跑通，复杂的有状态逻辑容易触发VerifyError**。

---

## 九、建议的下一步

### 方案A：放弃三探针，统一走隧道（最快）
- 修改模板，将所有服务的起始URL固定为隧道地址
- 优点：立即可用，无兼容性问题
- 缺点：局域网环境下也走外网，速度慢

### 方案B：用Java重写，重新打包（最彻底）
1. 搭建Android Studio项目，用Java实现三探针逻辑
2. 编译为AAR，用apktool注入到模板
3. 优点：一劳永逸，不踩smali坑
4. 缺点：工作量大，需要完整的构建链

### 方案C：只做HTTP HEAD探测（折中）
- 保留 `_pickStartUrl()` 的LAN探测逻辑（纯Java URLConnection，不碰smali）
- 如果成功，加载LAN URL；失败则加载隧道URL
- 优点：不需要DoH IPv6解析，实现简单
- 缺点：IPv6环境（外网+IPv6）下无法访问

---

## 十、重要提醒

1. **Write工具会截断超长行**（如 `makeLauncherHtml` 的HTML字符串），必须用Python脚本写入
2. **构建脚本编码问题**：Windows上 `text=True` 会乱码，需用 `text=False` + `.decode('gbk', errors='replace')`
3. **测试必须用真机**：模拟器没有真实的WiFi/局域网环境
4. **云听(sv-qy.apk)是可以参考的工作版本**，它的smali更简单，不容易触发VerifyError

---

*文档结束*
