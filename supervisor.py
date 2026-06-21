#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
尚唯服务守护进程 v2 (supervisor.py)
- 管理6个后端服务(8081-8086) + 网关(8051) + tunnel-watcher
- 每30秒心跳检测，挂了自动重启
- 启动顺序：后端服务 → 网关 → tunnel-watcher
- 云色(8081)由网关按需唤醒，supervisor仅在启动时检测
- 配合Windows计划任务实现开机自启
"""

import subprocess
import time
import sys
import os

from sv_utils import process_exists, port_alive

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PYTHON = sys.executable
LOG_FILE = os.path.join(BASE_DIR, 'supervisor.log')
CHECK_INTERVAL = 30

# ====== 服务定义 ======
# (名称, 端口, 工作目录, 启动命令, 管理模式)
# 管理模式: 'always' = 始终保持运行, 'ondemand' = 仅启动时确认, 网关按需唤醒
SERVICES = [
    ('云色',   8081, r'G:\AI\GL',   [PYTHON, 'server.py'],                  'ondemand'),
    ('云影',   8082, r'G:\AI\MV',   [PYTHON, 'server.py'],                  'always'),
    ('云音',   8083, r'G:\AI\YY',   [PYTHON, 'server.py'],                  'always'),
    ('云册',   8084, r'G:\AI\PZ',   [PYTHON, 'server.py'],                  'always'),
    ('云听',   8085, r'G:\AI\QY',   [PYTHON, 'server.py'],                  'always'),
    ('FIFA',   8086, r'G:\AI\FIFA', [PYTHON, 'server.py'],                  'always'),
]

# 网关通过端口检测，tunnel-watcher通过进程名检测
GATEWAY = ('网关', 8051, BASE_DIR, [PYTHON, 'gateway.py'])
TUNNEL_WATCHER = ('隧道守护', BASE_DIR, [PYTHON, '-u', 'tunnel-watcher.py'])


def log(msg):
    ts = time.strftime('%Y-%m-%d %H:%M:%S')
    line = f'{ts}  {msg}'
    print(line, flush=True)
    try:
        with open(LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(line + '\n')
    except Exception:
        pass


def find_pid_on_port(port):
    """找到占用端口的进程PID"""
    try:
        result = subprocess.run(
            ['netstat', '-ano'],
            capture_output=True, text=True, timeout=5,
            encoding='gbk', errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        for line in result.stdout.split('\n'):
            parts = line.split()
            if len(parts) >= 5 and f':{port}' in parts[1] and 'LISTENING' in line:
                return int(parts[-1])
    except Exception:
        pass
    return None


def kill_pid(pid):
    """杀掉指定PID"""
    try:
        subprocess.run(['taskkill', '/F', '/PID', str(pid)],
                       capture_output=True, timeout=5,
                       creationflags=subprocess.CREATE_NO_WINDOW)
        time.sleep(1)
    except Exception:
        pass




def process_cmdline_exists(script_name):
    """检测指定脚本的进程是否在运行（直接查进程命令行，不依赖 PID 文件）"""
    try:
        result = subprocess.run(
            ['powershell', '-NoProfile', '-NonInteractive', '-Command',
             f"Get-CimInstance Win32_Process | Where-Object {{ $_.CommandLine -like '*{script_name}*' -and $_.Name -eq 'pythonw.exe' }} | Select-Object -First 1 -ExpandProperty ProcessId"],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        pid_str = result.stdout.strip()
        if pid_str and pid_str.isdigit():
            return True
    except Exception:
        pass
    # 回退：检查 PID 文件
    pid_file = os.path.join(BASE_DIR, '.temp', 'tunnel-watcher.pid')
    try:
        with open(pid_file, 'r') as f:
            pid = int(f.read().strip())
        result = subprocess.run(
            ['tasklist', '/FI', f'PID eq {pid}', '/NH'],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if 'pythonw' in result.stdout.lower() and str(pid) in result.stdout:
            return True
    except Exception:
        pass
    try:
        os.remove(pid_file)
    except Exception:
        pass
    return False


def _kill_by_cmdline(script_name):
    """杀掉命令行包含指定脚本名的进程"""
    try:
        import subprocess
        result = subprocess.run(
            ['powershell', '-NoProfile', '-NonInteractive', '-Command',
             "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*" + script_name + "*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
    except Exception:
        pass


def start_process(name, workdir, cmd):
    """启动一个进程"""
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=workdir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        log(f'  启动 {name} (PID={proc.pid})')
        return True
    except Exception as e:
        log(f'  启动 {name} 失败: {e}')
        return False


def ensure_port_service(name, port, workdir, cmd, mode='always'):
    """确保端口服务运行"""
    if port_alive('127.0.0.1', port):
        return True

    # ondemand模式：不在心跳监控中重启
    if mode == 'ondemand':
        return False  # 交给网关按需唤醒

    # 端口不通，清理残留进程后重启
    pid = find_pid_on_port(port)
    if pid:
        kill_pid(pid)
        log(f'  清理 {name} 残留进程 PID={pid}')

    log(f'  !! {name} (端口{port}) 已停止，重启中...')
    if start_process(name, workdir, cmd):
        # 等待端口就绪
        for _ in range(15):
            if port_alive('127.0.0.1', port):
                log(f'  OK {name} 已恢复 (端口{port})')
                return True
            time.sleep(1)
        log(f'  XX {name} 启动超时 (端口{port}未就绪)')
        return False
    return False


def startup_all():
    """启动所有服务"""
    log('=' * 50)
    log('  尚唯服务守护 v2 启动')
    log('=' * 50)

    # 1. 先启动有端口的后端服务
    for name, port, workdir, cmd, mode in SERVICES:
        if port_alive('127.0.0.1', port):
            log(f'  {name} (端口{port}) 已在运行')
            continue

        if mode == 'ondemand':
            log(f'  {name} (端口{port}) 将由网关按需唤醒')
            continue

        start_process(name, workdir, cmd)
        # 等端口就绪
        for _ in range(15):
            if port_alive('127.0.0.1', port):
                log(f'  OK {name} (端口{port}) 就绪')
                break
            time.sleep(1)
        else:
            log(f'  !! {name} 启动超时')

    # 2. 启动网关（依赖后端服务端口）
    time.sleep(2)
    name, port, workdir, cmd = GATEWAY
    if port_alive('127.0.0.1', port):
        log(f'  {name} (端口{port}) 已在运行')
    else:
        start_process(name, workdir, cmd)
        for _ in range(15):
            if port_alive('127.0.0.1', port):
                log(f'  OK {name} (端口{port}) 就绪')
                break
            time.sleep(1)
        else:
            log(f'  !! {name} 启动超时')

    # 3. 启动tunnel-watcher
    name, workdir, cmd = TUNNEL_WATCHER
    script_name = cmd[-1]
    if process_cmdline_exists(script_name):
        log(f'  {name} 已在运行')
    else:
        start_process(name, workdir, cmd)

    log('  全部启动完成，进入心跳监控')


def health_check():
    """定期健康检查"""
    # 后端服务（端口检测）
    for name, port, workdir, cmd, mode in SERVICES:
        if mode == 'ondemand':
            continue  # 云色由网关按需管理
        if not port_alive('127.0.0.1', port):
            log(f'  !! {name} (端口{port}) 无响应')
            ensure_port_service(name, port, workdir, cmd, mode)

    # 网关
    name, port, workdir, cmd = GATEWAY
    if not port_alive('127.0.0.1', port):
        log(f'  !! {name} (端口{port}) 无响应，重启中...')
        start_process(name, workdir, cmd)
        for _ in range(10):
            if port_alive('127.0.0.1', port):
                log(f'  OK {name} 已恢复')
                break
            time.sleep(1)

    # tunnel-watcher：仅检测是否运行，不做重启
    # tunnel-watcher 自身已有 cloudflared 守护逻辑，不需要 supervisor 重复管理
    # 避免双重守护导致的每小时120次杀重启循环
    name, workdir, cmd = TUNNEL_WATCHER
    script_name = cmd[-1]
    if not process_cmdline_exists(script_name):
        # 仅在初次检测到不存在时启动，不杀旧进程不清理lock
        log(f'  !! {name} 未运行，启动中...')
        start_process(name, workdir, cmd)


def main():
    startup_all()

    while True:
        try:
            time.sleep(CHECK_INTERVAL)
            health_check()
        except KeyboardInterrupt:
            log('  收到停止信号，退出监控')
            break
        except Exception as e:
            log(f'  健康检查异常: {e}')
            time.sleep(10)


if __name__ == '__main__':
    # 单实例保护
    import msvcrt
    os.makedirs(os.path.join(BASE_DIR, '.temp'), exist_ok=True)
    lock_path = os.path.join(BASE_DIR, '.temp', 'supervisor.lock')
    try:
        lock_file = open(lock_path, 'w')
        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
    except IOError:
        print('supervisor 已在运行，退出')
        sys.exit(0)

    # pythonw后台运行时日志写入文件
    if sys.executable.endswith('pythonw.exe'):
        sys.stdout = open(LOG_FILE, 'a', encoding='utf-8')
        sys.stderr = sys.stdout

    try:
        main()
    except KeyboardInterrupt:
        pass
