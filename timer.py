#시간관리

import ctypes
import time
from ctypes import wintypes


class LASTINPUTINFO(ctypes.Structure):
    _fields_ = [
        ("cbSize", wintypes.UINT),
        ("dwTime", wintypes.DWORD)
    ]


def get_idle_seconds():
    info = LASTINPUTINFO()
    info.cbSize = ctypes.sizeof(info)

    if not ctypes.windll.user32.GetLastInputInfo(
        ctypes.byref(info)
    ):
        raise OSError("입력 시간 확인 실패")

    get_tick = ctypes.windll.kernel32.GetTickCount
    get_tick.restype = wintypes.DWORD

    elapsed = (get_tick() - info.dwTime) & 0xFFFFFFFF
    return elapsed / 1000


#타이머 테스트
if __name__ == "__main__":
    while True:
        idle_time = get_idle_seconds()
        print(f"미사용 시간: {idle_time:.1f}초")
        time.sleep(1)