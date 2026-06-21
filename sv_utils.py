#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
尚唯基础设施共享工具库
- process_exists(): 进程检测（ctypes，不弹CMD窗口）
- port_alive(): 端口存活性检测
"""

import ctypes
import socket


# ==================== 进程检测 ====================

_TH32CS_SNAPPROCESS = 0x00000002


class _PROCESSENTRY32(ctypes.Structure):
    _fields_ = [
        ('dwSize', ctypes.c_ulong),
        ('cntUsage', ctypes.c_ulong),
        ('th32ProcessID', ctypes.c_ulong),
        ('thDefaultHeapID', ctypes.c_void_p),
        ('thModuleID', ctypes.c_ulong),
        ('cntThreads', ctypes.c_ulong),
        ('th32ParentProcessID', ctypes.c_ulong),
        ('pcPriClassBase', ctypes.c_long),
        ('dwFlags', ctypes.c_ulong),
        ('szExeFile', ctypes.c_char * 260),
    ]


def process_exists(name_substring):
    """检查是否有包含指定字符串的进程（纯Python ctypes，不弹CMD窗口）"""
    try:
        kernel32 = ctypes.windll.kernel32
        snap = kernel32.CreateToolhelp32Snapshot(_TH32CS_SNAPPROCESS, 0)
        if snap == -1:
            return False
        entry = _PROCESSENTRY32()
        entry.dwSize = ctypes.sizeof(_PROCESSENTRY32)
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


# ==================== 端口检测 ====================

def port_alive(host, port, timeout=2):
    """检查指定 host:port 是否在监听"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((host, port))
        s.close()
        return result == 0
    except Exception:
        return False
