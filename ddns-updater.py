#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ddns-updater.py v3 — 动态更新 dynv6 AAAA 记录
每60秒检测本机公网IPv6，变化时自动更新DNS。
所有配置来自 config.py。
"""

import urllib.request
import json
import time
import os
import sys
import socket

# 将自身目录加入 path，确保能 import config
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

LOG_FILE = os.path.join(LOG_DIR, "ddns.log")


def log(msg):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"{ts}  {msg}"
    print(line, flush=True)
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
        _rotate_log(LOG_FILE)
    except Exception:
        pass


def _rotate_log(path):
    """日志轮转：超过上限时截断保留后半部分"""
    try:
        size = os.path.getsize(path)
        if size > LOG_MAX_SIZE:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                f.seek(0, 2)
                total = f.tell()
                f.seek(int(total * (1 - LOG_TRIM_KEEP)))
                f.readline()
                rest = f.read()
            with open(path, "w", encoding="utf-8") as f:
                f.write(rest)
    except Exception:
        pass


def get_my_ipv6():
    """获取本机稳定公网IPv6（排除临时地址和link-local）"""
    try:
        import subprocess
        import re
        r = subprocess.run(
            ["ipconfig"],
            capture_output=True, timeout=5
        )
        text = r.stdout.decode('gbk', errors='replace')
        lines = text.split('\n')
        for line in lines:
            if '临时' in line or 'Temporary' in line:
                continue
            if 'Link-local' in line or '本地链接' in line:
                continue
            if 'IPv6' in line and ('地址' in line or 'Address' in line):
                m = re.search(
                    r'([0-9a-f]{1,4}:[0-9a-f]{1,4}:[0-9a-f]{1,4}:[0-9a-f]{1,4}:'
                    r'[0-9a-f]{1,4}:[0-9a-f]{1,4}:[0-9a-f]{1,4}:[0-9a-f]{1,4})',
                    line, re.IGNORECASE
                )
                if m:
                    ip = m.group(1)
                    if not ip.startswith('fe80:'):
                        return ip
    except Exception:
        pass
    # Fallback: 通过外部API查询
    try:
        r = urllib.request.urlopen('https://api6.ipify.org', timeout=10)
        ip = r.read().decode().strip()
        if ip and ':' in ip:
            return ip
    except Exception:
        pass
    return None


def update_dynv6_aaaa(ipv6_addr):
    """更新dynv6 AAAA记录"""
    body = json.dumps({
        "type": "AAAA",
        "name": "",
        "data": ipv6_addr
    }).encode('utf-8')
    req = urllib.request.Request(
        f"https://dynv6.com/api/v2/zones/{DYNV6_ZONE_ID}/records/{DYNV6_AAAA_RECORD_ID}",
        data=body,
        headers={
            "Authorization": f"Bearer {DYNV6_TOKEN}",
            "Content-Type": "application/json"
        },
        method="PATCH"
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            if resp.status == 200:
                return True
    except Exception as e:
        log(f"更新失败: {e}")
    return False


def main():
    log(f"DDNS守护 v3 启动 — 每{DDNS_CHECK_INTERVAL}秒检测IPv6变化")
    last_ip = None
    consecutive_failures = 0

    # 启动时立即更新一次
    current_ip = get_my_ipv6()
    if current_ip:
        log(f"当前IPv6: {current_ip}")
        if update_dynv6_aaaa(current_ip):
            log("DNS AAAA 已更新")
            last_ip = current_ip
        else:
            log("DNS AAAA 更新失败")
    else:
        log("无法获取IPv6地址")

    while True:
        try:
            time.sleep(DDNS_CHECK_INTERVAL)
            current_ip = get_my_ipv6()
            if not current_ip:
                consecutive_failures += 1
                if consecutive_failures % 10 == 1:  # 每10次记一次
                    log(f"无法获取IPv6（第{consecutive_failures}次）")
                continue
            consecutive_failures = 0

            if current_ip != last_ip:
                log(f"IPv6变化: {last_ip} -> {current_ip}")
                if update_dynv6_aaaa(current_ip):
                    log("DNS AAAA 已更新")
                    last_ip = current_ip
                else:
                    log("DNS AAAA 更新失败，下次重试")
            # IP没变则静默

        except KeyboardInterrupt:
            log("DDNS守护停止")
            break
        except Exception as e:
            log(f"异常: {e}")


if __name__ == "__main__":
    # 单实例保护
    import msvcrt
    os.makedirs(TEMP_DIR, exist_ok=True)
    try:
        lock_file = open(os.path.join(TEMP_DIR, "ddns.lock"), "w")
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except IOError:
        print("ddns-updater 已在运行")
        sys.exit(0)

    # pythonw后台运行时日志写入文件
    if sys.executable.endswith('pythonw.exe'):
        os.makedirs(LOG_DIR, exist_ok=True)
        sys.stdout = open(LOG_FILE, 'a', encoding='utf-8')
        sys.stderr = sys.stdout

    try:
        main()
    except KeyboardInterrupt:
        pass
