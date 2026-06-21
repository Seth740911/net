#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""隧道守护进程 + IPv6 DDNS
功能�?
1. 守护 cloudflared named tunnel (sv-tunnel)
2. 检测本�?IPv6 变更，自动更�?Cloudflare AAAA 记录
3. 网关不可达时等待，不盲启

架构�?
- 主力：Cloudflare Proxied（www.sethshi.xyz �?CNAME，Proxied�? IPv6 直连（direct.sethshi.xyz �?AAAA，DNS only�?
- 备用：Cloudflare 隧道（tunnel.sethshi.xyz �?CNAME，Proxied�?
"""

import subprocess
import time
import os
import sys
import re
import urllib.request
import json

from sv_utils import process_exists, port_alive

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CLOUDFLARED = r"D:\AI\cloudflared\cloudflared.exe"
TUNNEL_URL_FILE = os.path.join(BASE_DIR, "tunnel_url.txt")
LOG_FILE = os.path.join(BASE_DIR, "tunnel-watcher.log")
IPV6_FILE = os.path.join(BASE_DIR, ".temp", "current_ipv6.txt")

# 命名隧道配置
TUNNEL_NAME = "sv-tunnel"
TUNNEL_CONFIG = r"C:\Users\seth\.cloudflared\config.yml"
TUNNEL_URL = "https://tunnel.sethshi.xyz"  # 隧道备用URL

# 网关配置
GATEWAY_PORT = 8051
GATEWAY_HOST = "127.0.0.1"

# Cloudflare DDNS 配置
CF_TOKEN = "${CF_TOKEN}"
CF_ZONE_ID = "${CF_ZONE_ID}"
CF_API_BASE = f"https://api.cloudflare.com/client/v4/zones/{CF_ZONE_ID}"
# 需�?DDNS 更新�?AAAA 记录主机�?
DDNS_HOSTS = ["direct.sethshi.xyz"]

# 检测间�?
CHECK_INTERVAL = 30       # cloudflared 存活检测间隔（秒）
IPV6_CHECK_INTERVAL = 30  # IPv6 变更检测间隔（秒），与cloudflared同步
RESTART_COOLDOWN = 20     # 两次重启最少间�?
GATEWAY_WAIT_TIMEOUT = 120


def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"{ts}  {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


# ==================== 网关检�?====================

def check_gateway():
    """检查网�?8051)是否可达"""
    return port_alive(GATEWAY_HOST, GATEWAY_PORT)


def wait_for_gateway():
    """等待网关就绪，返回True/False"""
    start = time.time()
    while time.time() - start < GATEWAY_WAIT_TIMEOUT:
        if check_gateway():
            log(f"网关 {GATEWAY_HOST}:{GATEWAY_PORT} 已就�?)
            return True
        time.sleep(2)
    log(f"等待网关 {GATEWAY_HOST}:{GATEWAY_PORT} 超时 ({GATEWAY_WAIT_TIMEOUT}s)")
    return False


# ==================== cloudflared 管理 ====================

def kill_cloudflared():
    """杀掉所有cloudflared进程"""
    try:
        subprocess.run(["taskkill", "/F", "/IM", "cloudflared.exe"],
                       capture_output=True, timeout=5,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        time.sleep(2)
    except Exception:
        pass


def start_cloudflared():
    """启动命名隧道 cloudflared tunnel run"""
    if not check_gateway():
        log(f"网关 {GATEWAY_HOST}:{GATEWAY_PORT} 未运行，等待�?..")
        if not wait_for_gateway():
            log("网关不可达，放弃启动隧道")
            return False

    kill_cloudflared()

    log(f"启动命名隧道 {TUNNEL_NAME} �?{GATEWAY_HOST}:{GATEWAY_PORT}")
    try:
        proc = subprocess.Popen(
            [CLOUDFLARED, "tunnel", "--config", TUNNEL_CONFIG, "run", TUNNEL_NAME],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log(f"cloudflared PID={proc.pid}")
    except Exception as e:
        log(f"启动 cloudflared 失败: {e}")
        return False

    # 等待隧道连接建立（最�?0秒）
    for i in range(15):
        time.sleep(2)
        if not is_cloudflared_alive():
            log("cloudflared 启动后立即退出，可能是配置错�?)
            return False
        # 多等几秒让edge连接建立
        if i >= 5:
            break

    # 更新 tunnel_url.txt
    try:
        with open(TUNNEL_URL_FILE, "w", encoding="utf-8") as f:
            f.write(TUNNEL_URL)
        log(f"隧道URL: {TUNNEL_URL}")
    except Exception:
        pass

    return True



def is_cloudflared_alive():
    """检查cloudflared是否还在运行"""
    return process_exists('cloudflared')


# ==================== IPv6 DDNS ====================

def get_local_ipv6():
    """获取本机公网IPv6地址�?40e开头，RA分配的）"""
    try:
        result = subprocess.run(
            ["powershell", "-Command",
             "(Get-NetIPAddress -AddressFamily IPv6 | Where-Object"
             " { $_.IPAddress -like '240e*' -and $_.PrefixOrigin -eq 'RouterAdvertisement' }"
             ").IPAddress | Select-Object -First 1"],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        ip = result.stdout.strip()
        if ip and ':' in ip:
            return ip.lower()
    except Exception:
        pass
    return None


def cf_api_call(path, method='GET', data=None):
    """调用 Cloudflare API"""
    url = f'{CF_API_BASE}{path}'
    headers = {
        'Authorization': f'Bearer {CF_TOKEN}',
        'Content-Type': 'application/json'
    }
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        resp = urllib.request.urlopen(req, timeout=15)
        return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        err_body = e.read().decode()
        log(f"CF API HTTP {e.code}: {err_body[:200]}")
        return None
    except Exception as e:
        log(f"CF API 请求失败: {e}")
        return None


def get_aaaa_records():
    """获取 Cloudflare 上所�?AAAA 记录"""
    result = cf_api_call('/dns_records?type=AAAA')
    if not result or not result.get('success'):
        log("获取 CF AAAA 记录失败")
        return []
    return [r for r in result.get('result', []) if r['type'] == 'AAAA']


def update_cf_ddns(new_ipv6):
    """更新 Cloudflare AAAA 记录（DDNS�?""
    log(f"IPv6 变更，更�?Cloudflare DDNS: {new_ipv6}")
    
    records = get_aaaa_records()
    if not records:
        log("未找到任�?AAAA 记录，跳�?DDNS 更新")
        return False
    
    updated = 0
    for r in records:
        if r['name'] not in [h + '.' for h in DDNS_HOSTS] and r['name'] not in DDNS_HOSTS:
            # 跳过不在 DDNS_HOSTS 列表中的记录（如 tunnel.sethshi.xyz�?
            continue
        if r['content'].lower() == new_ipv6:
            log(f"  {r['name']} 已是最�?({new_ipv6})")
            updated += 1
            continue
        
        # 更新记录：PATCH �?�?�?更安�?
        log(f"  更新 {r['name']}: {r['content']} �?{new_ipv6}")
        result = cf_api_call(f"/dns_records/{r['id']}", method='PATCH',
                           data={'content': new_ipv6})
        if result and result.get('success'):
            log(f"  {r['name']} 更新成功")
            updated += 1
        else:
            log(f"  {r['name']} 更新失败")
    
    # 保存当前 IPv6
    try:
        os.makedirs(os.path.dirname(IPV6_FILE), exist_ok=True)
        with open(IPV6_FILE, 'w') as f:
            f.write(new_ipv6)
    except Exception:
        pass
    
    return updated > 0


def check_ipv6_change():
    """检�?IPv6 是否变更，变更则更新 DDNS"""
    current_ipv6 = get_local_ipv6()
    if not current_ipv6:
        return
    
    # 读取上次记录�?IPv6
    last_ipv6 = None
    try:
        with open(IPV6_FILE, 'r') as f:
            last_ipv6 = f.read().strip().lower()
    except Exception:
        pass
    
    if current_ipv6 == last_ipv6:
        return  # 没变
    
    if last_ipv6 is None:
        log(f"首次检�?IPv6: {current_ipv6}")
        try:
            os.makedirs(os.path.dirname(IPV6_FILE), exist_ok=True)
            with open(IPV6_FILE, 'w') as f:
                f.write(current_ipv6)
        except Exception:
            pass
        return
    
    # IPv6 变了！更�?DDNS
    log(f"IPv6 变更检�? {last_ipv6} �?{current_ipv6}")
    update_cf_ddns(current_ipv6)


# ==================== 主循�?====================

def main():
    log("=== 隧道守护 + IPv6 DDNS 启动 ===")
    log(f"隧道: {TUNNEL_NAME}, 备用URL: {TUNNEL_URL}")
    log(f"网关: {GATEWAY_HOST}:{GATEWAY_PORT}")
    log(f"DDNS 主机: {', '.join(DDNS_HOSTS)}")
    log(f"检�? cloudflared {CHECK_INTERVAL}s, IPv6 {IPV6_CHECK_INTERVAL}s")
    last_restart_time = 0
    last_ipv6_check = 0

    # 确保cloudflared在跑
    if not is_cloudflared_alive():
        log("cloudflared 未运行，启动�?..")
        start_cloudflared()
        last_restart_time = time.time()
    else:
        log("cloudflared 已在运行")
        try:
            with open(TUNNEL_URL_FILE, "w", encoding="utf-8") as f:
                f.write(TUNNEL_URL)
        except Exception:
            pass

    # 首次 IPv6 检�?
    check_ipv6_change()

    while True:
        now = time.time()
        
        # 1. cloudflared 存活检�?
        try:
            if not is_cloudflared_alive():
                elapsed = now - last_restart_time
                if elapsed < RESTART_COOLDOWN:
                    log(f"cloudflared 已停止，冷却�?({elapsed:.0f}s)")
                else:
                    log("cloudflared 已停止，重启�?..")
                    start_cloudflared()
                    last_restart_time = now
        except Exception as e:
            log(f"检测异�? {e}")

        # 2. IPv6 变更检�?
        if now - last_ipv6_check >= IPV6_CHECK_INTERVAL:
            try:
                check_ipv6_change()
            except Exception as e:
                log(f"IPv6 检测异�? {e}")
            last_ipv6_check = now

        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    import msvcrt
    os.makedirs(os.path.join(BASE_DIR, ".temp"), exist_ok=True)
    PID_FILE = os.path.join(BASE_DIR, ".temp", "tunnel-watcher.pid")
    LOCK_FILE = os.path.join(BASE_DIR, ".temp", "tunnel-watcher.lock")
    try:
        lock_file = open(LOCK_FILE, "w")
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except IOError:
        print("tunnel-watcher 已在运行，退�?)
        sys.exit(0)

    # Write PID file for supervisor detection
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    try:
        main()
    except KeyboardInterrupt:
        log("守护进程停止")
    finally:
        try:
            os.remove(PID_FILE)
        except Exception:
            pass
