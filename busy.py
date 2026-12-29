#입력이 없어도 작업 중인지 확인 (영상/음악, 전체화면, 무거운 작업)

import ctypes
import os
import time
from ctypes import wintypes

import psutil
from pycaw.pycaw import AudioUtilities, IAudioMeterInformation

import config

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.MonitorFromWindow.restype = wintypes.HANDLE


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", wintypes.RECT),
                ("rcWork", wintypes.RECT), ("dwFlags", wintypes.DWORD)]


user32.GetMonitorInfoW.argtypes = [wintypes.HANDLE, ctypes.POINTER(MONITORINFO)]


def keeps_awake():
    #미디어들이 실행중인지
    flags = wintypes.ULONG()
    result = ctypes.windll.powrprof.CallNtPowerInformation(
        16, None, 0, ctypes.byref(flags), ctypes.sizeof(flags))
    return result == 0 and bool(flags.value & 3)


def audio_playing():
    try:
        for session in AudioUtilities.GetAllSessions():
            meter = session._ctl.QueryInterface(IAudioMeterInformation)
            if meter.GetPeakValue() > 0.001:
                return True
    except Exception:
        pass   #소리 장치가 없는 경우
    return False


def fullscreen():
    state = ctypes.c_int()
    if ctypes.windll.shell32.SHQueryUserNotificationState(ctypes.byref(state)) == 0:
        if state.value in (3, 4):   #전체화면 게임이 돌아가거나, 발표 모드 중
            return True
    hwnd = user32.GetForegroundWindow()
    if not hwnd:
        return False
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if pid.value == os.getpid():   #TIMAC 자신의 창은 제외
        return False
    name = ctypes.create_unicode_buffer(256)
    user32.GetClassNameW(hwnd, name, 256)
    if name.value in ("Progman", "WorkerW", "Shell_TrayWnd", "Windows.UI.Core.CoreWindow"):
        return False   #바탕화면, 작업표시줄
    rect = wintypes.RECT()
    info = MONITORINFO()
    info.cbSize = ctypes.sizeof(info)
    if not user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return False
    if not user32.GetMonitorInfoW(user32.MonitorFromWindow(hwnd, 2), ctypes.byref(info)):
        return False
    m = info.rcMonitor
    return (rect.left <= m.left and rect.top <= m.top
            and rect.right >= m.right and rect.bottom >= m.bottom)


class BusyDetector:
    def __init__(self):
        self.previous = None
        self.streak = 0
        psutil.cpu_percent()

    def heavy(self):
        net = psutil.net_io_counters()
        disk = psutil.disk_io_counters()
        now = (time.time(),
               net.bytes_sent + net.bytes_recv,
               disk.read_bytes + disk.write_bytes if disk else 0)
        cpu = psutil.cpu_percent()
        previous, self.previous = self.previous, now
        if previous is None or not 0 < now[0] - previous[0] < 60:
            return False
        sec = now[0] - previous[0]
        return (cpu > config.CPU_PERCENT
                or (now[1] - previous[1]) / sec > config.NET_KB_PER_SEC * 1024
                or (now[2] - previous[2]) / sec > config.DISK_MB_PER_SEC * 1024 * 1024)

    def is_busy(self):
        #5초마다 호출
        self.streak = self.streak + 1 if self.heavy() else 0
        return keeps_awake() or audio_playing() or fullscreen() or self.streak >= 3
