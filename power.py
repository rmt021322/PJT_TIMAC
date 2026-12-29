#절전 호출

import ctypes
import threading


def _sleep():
    if not ctypes.windll.powrprof.SetSuspendState(0, 0, 0):
        #절전이 거부되면 화면보호기 실행
        ctypes.windll.user32.SendMessageTimeoutW(
            0xFFFF, 0x0112, 0xF170, 2, 2, 1000, None)


def go_to_sleep():
    threading.Thread(target=_sleep, daemon=True).start()
