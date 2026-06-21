#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
防火墙规则配置 — 一次性运行
开放网关端口 8051 和各服务端口 8081-8086。
运行后端口规则持久化，不需要再跑。

使用方法（管理员 PowerShell）:
  python firewall_setup.py
"""

import subprocess
import sys

# 需要开放的端口
PORTS = {
    8051: "ShangWei-Gateway",
    8081: "ShangWei-GL",
    8082: "ShangWei-MV",
    8083: "ShangWei-YY",
    8084: "ShangWei-PZ",
    8085: "ShangWei-QY",
    8086: "ShangWei-FIFA",
}


def add_rule(port, name):
    """添加防火墙入站规则"""
    # 先删旧的（如果存在），避免重复
    subprocess.run(
        ['netsh', 'advfirewall', 'firewall', 'delete', 'rule', f'name={name}'],
        capture_output=True, creationflags=subprocess.CREATE_NO_WINDOW
    )
    # 添加
    result = subprocess.run(
        ['netsh', 'advfirewall', 'firewall', 'add', 'rule',
         f'name={name}', 'dir=in', 'action=allow',
         'protocol=TCP', f'localport={port}'],
        capture_output=True, text=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    if 'OK' in result.stdout or '确定' in result.stdout:
        print(f'  OK 端口 {port} ({name}) 已开放')
    else:
        print(f'  XX 端口 {port} ({name}) 失败: {result.stdout.strip()}')


def main():
    # 检查管理员权限
    try:
        import ctypes
        if not ctypes.windll.shell32.IsUserAnAdmin():
            print("!! 需要管理员权限运行！")
            print("   右键 PowerShell → 以管理员身份运行 → 再执行此脚本")
            return
    except Exception:
        pass

    print("配置防火墙规则...")
    for port, name in PORTS.items():
        add_rule(port, name)

    # 验证
    print("\n当前规则:")
    result = subprocess.run(
        ['netsh', 'advfirewall', 'firewall', 'show', 'rule', 'name=all'],
        capture_output=True, text=True, encoding='gbk', errors='replace',
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    for line in result.stdout.split('\n'):
        if 'ShangWei' in line:
            print(f'  {line.strip()}')

    print("\n配置完成。这些规则持久化，不需要重复运行。")
    print("注意：域名通过后APP全部走隧道，届时可以关闭 8081-8086 端口，只留 8051 给网关。")


if __name__ == '__main__':
    main()
