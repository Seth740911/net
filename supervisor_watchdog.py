#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Supervisor 计划任务兜底
Windows 计划任务每5分钟运行一次，检查 supervisor 是否在跑。
如果不在就重新启动。防止 supervisor 自身崩溃后无人看门。

注册方法（管理员运行）:
  python supervisor_watchdog.py --install

卸载方法:
  python supervisor_watchdog.py --uninstall
"""

import subprocess
import sys
import os

SERVER_DIR = r"G:\AI\SERVER"
TASK_NAME = "ShangWeiWatchdog"
PYTHON = sys.executable
PYTHONW = PYTHON.replace("python.exe", "pythonw.exe")


def process_exists(name_substring):
    """纯Python进程检测"""
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        TH32CS_SNAPPROCESS = 0x00000002
        class PROCESSENTRY32(ctypes.Structure):
            _fields_ = [
                ('dwSize', ctypes.c_ulong),
                ('cntUsage', ctypes.c_ulong),
                ('th32ProcessID', ctypes.c_ulong),
                ('th32DefaultHeapID', ctypes.c_void_p),
                ('th32ModuleID', ctypes.c_ulong),
                ('cntThreads', ctypes.c_ulong),
                ('th32ParentProcessID', ctypes.c_ulong),
                ('pcPriClassBase', ctypes.c_long),
                ('dwFlags', ctypes.c_ulong),
                ('szExeFile', ctypes.c_char * 260),
            ]
        snap = kernel32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
        if snap == -1:
            return False
        entry = PROCESSENTRY32()
        entry.dwSize = ctypes.sizeof(PROCESSENTRY32)
        if kernel32.Process32First(snap, ctypes.byref(entry)):
            while True:
                exe_name = entry.szExeFile.decode('mbcs', errors='replace').lower()
                if name_substring.lower() in exe_name:
                    kernel32.CloseHandle(snap)
                    return True
                if not kernel32.Process32Next(snap, ctypes.byref(entry)):
                    break
        kernel32.CloseHandle(snap)
        return False
    except Exception:
        return False


def check_and_restart():
    """检查 supervisor 是否运行，不在则启动"""
    # 检查 python/pythonw 进程中是否有 supervisor.py
    import subprocess as sp
    try:
        result = sp.run(
            ['wmic', 'process', 'where', "commandline like '%supervisor.py%'", 'get', 'processid'],
            capture_output=True, text=True, timeout=5,
            creationflags=sp.CREATE_NO_WINDOW
        )
        if result.stdout.strip() and result.stdout.strip() != 'ProcessId':
            return  # supervisor 在运行
    except Exception:
        pass

    # 没找到，启动
    ts = time.strftime('%Y-%m-%d %H:%M:%S') if 'time' in dir() else 'unknown'
    try:
        import time
        ts = time.strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        pass

    try:
        proc = sp.Popen(
            [PYTHONW, os.path.join(SERVER_DIR, 'supervisor.py')],
            cwd=SERVER_DIR,
            stdout=sp.DEVNULL,
            stderr=sp.DEVNULL,
            creationflags=sp.CREATE_NO_WINDOW
        )
        with open(os.path.join(SERVER_DIR, 'logs', 'watchdog.log'), 'a', encoding='utf-8') as f:
            f.write(f'{ts}  supervisor 不在运行，已重启 (PID={proc.pid})\n')
    except Exception as e:
        try:
            with open(os.path.join(SERVER_DIR, 'logs', 'watchdog.log'), 'a', encoding='utf-8') as f:
                f.write(f'{ts}  supervisor 重启失败: {e}\n')
        except Exception:
            pass


def install_task():
    """注册 Windows 计划任务"""
    script = os.path.join(SERVER_DIR, 'supervisor_watchdog.py')
    cmd = [
        'schtasks', '/Create',
        '/TN', TASK_NAME,
        '/TR', f'"{PYTHON}" "{script}"',
        '/SC', 'MINUTE',
        '/MO', '5',           # 每5分钟
        '/RU', os.environ.get('USERNAME', ''),
        '/RL', 'HIGHEST',     # 最高权限
        '/F',                 # 强制覆盖
        '/DISABLE',           # 默认禁用，割接后启用
    ]
    subprocess.run(cmd, creationflags=subprocess.CREATE_NO_WINDOW)
    print(f"计划任务 '{TASK_NAME}' 已创建（默认禁用）")
    print(f"启用: schtasks /Change /TN {TASK_NAME} /ENABLE")


def uninstall_task():
    """删除 Windows 计划任务"""
    subprocess.run(
        ['schtasks', '/Delete', '/TN', TASK_NAME, '/F'],
        creationflags=subprocess.CREATE_NO_WINDOW
    )
    print(f"计划任务 '{TASK_NAME}' 已删除")


if __name__ == '__main__':
    import time
    if len(sys.argv) > 1:
        if sys.argv[1] == '--install':
            install_task()
        elif sys.argv[1] == '--uninstall':
            uninstall_task()
        else:
            print(f"用法: python {sys.argv[0]} [--install|--uninstall]")
    else:
        # 正常模式：被计划任务调用，检查并重启
        check_and_restart()
