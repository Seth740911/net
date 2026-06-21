#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
一键割接脚本 — 从旧架构切换到 G:\AI\SERVER\
使用方法: python cutover.py

执行步骤:
1. 停止旧进程（supervisor、tunnel-watcher、ddns-updater、gateway）
2. 删除废弃文件（已在 legacy_backup 备份）
3. 创建开机自启快捷方式
4. 启动新 supervisor

注意：执行前确保 G:\AI\SERVER\ 下所有文件已就绪！
"""

import subprocess
import time
import os
import sys

SERVER_DIR = r"G:\AI\SERVER"
LEGACY_FILES = [
    # G:\AI 根目录废弃文件
    r"G:\AI\gateway.py",
    r"G:\AI\watchdog.py",
    r"G:\AI\startup.py",
    r"G:\AI\start_tunnel.vbs",
    r"G:\AI\supervisor.py",
    r"G:\AI\tunnel-watcher.py",
    r"G:\AI\ddns-updater.py",
    r"G:\AI\tunnel_url.txt",
    r"G:\AI\supervisor.log",
    r"G:\AI\tunnel-watcher.log",
    r"G:\AI\watchdog.log",
    # 各项目废弃文件
    r"G:\AI\MV\gateway.py",
    r"G:\AI\MV\gateway.log",
    r"G:\AI\MV\启动.bat",
    r"G:\AI\MV\quick_start.bat",
    r"G:\AI\YY\gateway.py",
    r"G:\AI\YY\gateway.log",
    r"G:\AI\YY\启动.bat",
    r"G:\AI\PZ\gateway.py",
    r"G:\AI\PZ\启动.bat",
    r"G:\AI\PZ\quick_start.bat",
    r"G:\AI\QY\gateway.py",
    r"G:\AI\QY\启动.bat",
    r"G:\AI\GL\启动.bat",
    r"G:\AI\GL\seth-autostart.bat",
    r"G:\AI\GL\seth-stop-autostart.bat",
    r"G:\AI\GL\gateway.py",    # 旧网关（已迁移到 SERVER）
    r"G:\AI\GL\gateway.log",   # 旧日志
    r"G:\AI\ddns\dynv6_update_silent.vbs",
]

PROCESSES_TO_KILL = [
    "cloudflared",
]


def log(msg):
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    print(f'{ts}  {msg}', flush=True)


def kill_process_by_name(name):
    """用 taskkill 杀进程（仅用于 cloudflared 等独立进程）"""
    try:
        result = subprocess.run(
            ['taskkill', '/F', '/IM', f'{name}.exe'],
            capture_output=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        return True
    except Exception:
        return False


def kill_python_script_safe(script_name):
    """精确杀掉运行指定脚本的 python/pythonw 进程（不误杀其他Python程序）"""
    try:
        result = subprocess.run(
            ['wmic', 'process', 'where',
             f"commandline like '%{script_name}%' and name like '%python%'",
             'get', 'processid'],
            capture_output=True, text=True, timeout=10,
            encoding='gbk', errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        pids = []
        for line in result.stdout.strip().split('\n'):
            line = line.strip()
            if line and line.isdigit():
                pids.append(line)
        for pid in pids:
            log(f'    杀进程 PID={pid} ({script_name})')
            subprocess.run(
                ['taskkill', '/F', '/PID', pid],
                capture_output=True, timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
    except Exception as e:
        log(f'    精确杀进程失败 ({script_name}): {e}')


def kill_python_script(script_name):
    """兼容旧调用"""
    kill_python_script_safe(script_name)


def kill_python_script(script_name):
    """杀掉运行指定脚本的 python/pythonw 进程"""
    try:
        result = subprocess.run(
            ['wmic', 'process', 'where',
             f"commandline like '%{script_name}%'",
             'call', 'terminate'],
            capture_output=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
    except Exception:
        pass
    # 也用 taskkill 杀 pythonw 进程（更彻底）
    try:
        subprocess.run(
            ['taskkill', '/F', '/IM', 'pythonw.exe'],
            capture_output=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
    except Exception:
        pass


def create_startup_lnk():
    """创建开机自启快捷方式"""
    startup_dir = os.path.join(
        os.environ.get('APPDATA', ''),
        r'Microsoft\Windows\Start Menu\Programs\Startup'
    )
    lnk_path = os.path.join(startup_dir, 'ShangWeiSupervisor.lnk')
    pythonw = sys.executable.replace('python.exe', 'pythonw.exe')
    target_script = os.path.join(SERVER_DIR, 'supervisor.py')

    # 使用 PowerShell 创建快捷方式
    ps_script = f'''
$ws = New-Object -ComObject WScript.Shell
$sc = $ws.CreateShortcut("{lnk_path}")
$sc.TargetPath = "{pythonw}"
$sc.Arguments = '"{target_script}"'
$sc.WorkingDirectory = "{SERVER_DIR}"
$sc.Description = "ShangWei Supervisor v3"
$sc.Save()
'''
    try:
        result = subprocess.run(
            ['powershell', '-NoProfile', '-Command', ps_script],
            capture_output=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0:
            log(f'  开机自启: {lnk_path}')
            return True
        else:
            log(f'  创建快捷方式失败: {result.stderr.decode("gbk", errors="replace")}')
            return False
    except Exception as e:
        log(f'  创建快捷方式异常: {e}')
        return False


def main():
    log('=' * 50)
    log('  尚唯架构割接 开始')
    log('=' * 50)

    # 1. 验证新文件存在
    log('\n--- 第1步: 验证新架构文件 ---')
    required = [
        os.path.join(SERVER_DIR, 'config.py'),
        os.path.join(SERVER_DIR, 'supervisor.py'),
        os.path.join(SERVER_DIR, 'tunnel-watcher.py'),
        os.path.join(SERVER_DIR, 'ddns-updater.py'),
        os.path.join(SERVER_DIR, 'gateway.py'),
        os.path.join(SERVER_DIR, 'cloudflared', 'cloudflared.exe'),
    ]
    all_ok = True
    for f in required:
        if os.path.exists(f):
            log(f'  OK {os.path.relpath(f, SERVER_DIR)}')
        else:
            log(f'  XX 缺失: {f}')
            all_ok = False

    if not all_ok:
        log('\n!! 文件不齐，终止割接！')
        return

    # 2. 停止旧进程
    log('\n--- 第2步: 停止旧进程 ---')

    # 先停 supervisor（它管理其他进程）
    log('  停止 supervisor...')
    kill_python_script_safe('supervisor.py')
    time.sleep(3)

    # 停 gateway (可能在 GL 目录运行)
    log('  停止 gateway...')
    kill_python_script_safe('gateway.py')
    time.sleep(2)

    # 停 tunnel-watcher
    log('  停止 tunnel-watcher...')
    kill_python_script_safe('tunnel-watcher.py')
    time.sleep(2)

    # 停 ddns-updater
    log('  停止 ddns-updater...')
    kill_python_script_safe('ddns-updater.py')
    time.sleep(2)

    # 停 cloudflared
    log('  停止 cloudflared...')
    kill_process_by_name('cloudflared')
    time.sleep(2)

    log('  旧进程已停止')

    # 3. 删除废弃文件
    log('\n--- 第3步: 清理废弃文件 ---')
    deleted = 0
    for f in LEGACY_FILES:
        if os.path.exists(f):
            try:
                os.remove(f)
                deleted += 1
            except Exception as e:
                log(f'  删除失败: {f} ({e})')
    log(f'  已删除 {deleted} 个废弃文件')

    # 清理旧 .temp 中的锁文件（防止干扰新进程）
    for lock in ['supervisor.lock', 'tunnel-watcher.lock', 'ddns.lock']:
        old_lock = os.path.join(r'G:\AI\.temp', lock)
        if os.path.exists(old_lock):
            os.remove(old_lock)
            log(f'  清理旧锁: {lock}')

    # 4. 创建开机自启
    log('\n--- 第4步: 创建开机自启 ---')
    create_startup_lnk()

    # 4.5 注册计划任务兜底（supervisor 自身崩溃时5分钟恢复）
    log('  注册计划任务兜底...')
    try:
        subprocess.run(
            [sys.executable, os.path.join(SERVER_DIR, 'supervisor_watchdog.py'), '--install'],
            capture_output=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        # 启用计划任务
        subprocess.run(
            ['schtasks', '/Change', '/TN', 'ShangWeiWatchdog', '/ENABLE'],
            capture_output=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log('  OK 计划任务 ShangWeiWatchdog 已启用（每5分钟检查）')
    except Exception as e:
        log(f'  !! 计划任务注册失败: {e}（需手动注册）')

    # 5. 启动新 supervisor
    log('\n--- 第5步: 启动新架构 ---')
    pythonw = sys.executable.replace('python.exe', 'pythonw.exe')
    try:
        proc = subprocess.Popen(
            [pythonw, os.path.join(SERVER_DIR, 'supervisor.py')],
            cwd=SERVER_DIR,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log(f'  新 supervisor 已启动 (PID={proc.pid})')
    except Exception as e:
        log(f'  启动失败: {e}')

    # 6. 等待验证
    log('\n--- 第6步: 验证 ---')
    time.sleep(10)

    import socket
    ports_to_check = {
        8051: '网关',
        8082: '云影',
        8083: '云音',
        8084: '云册',
        8085: '云听',
        8086: 'FIFA',
    }

    for port, name in ports_to_check.items():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(2)
            alive = s.connect_ex(('127.0.0.1', port)) == 0
            s.close()
            status = 'OK' if alive else 'XX'
            log(f'  {status} {name} (端口{port}) {"就绪" if alive else "未就绪"}')
        except Exception:
            log(f'  XX {name} (端口{port}) 检测失败')

    log('\n' + '=' * 50)
    log('  割接完成！')
    log('  新架构目录: G:\\AI\\SERVER\\')
    log('  日志目录:   G:\\AI\\SERVER\\logs\\')
    log('  备份目录:   G:\\AI\\SERVER\\.temp\\legacy_backup\\')
    log('')
    log('  后续待办:')
    log('  1. 域名 sethshi.xyz 审核通过后配置命名隧道')
    log('  2. 以管理员运行: python G:\\AI\\SERVER\\firewall_setup.py')
    log('  3. 笔记本电源设置: 合盖不睡眠（推荐）')
    log('  4. 域名隧道配好后，APP全部走隧道可关闭8081-8086端口')
    log('=' * 50)


if __name__ == '__main__':
    main()
