import ctypes
import queue
import sys
import time
import tkinter as tk
import winreg
from datetime import date

import pystray
from PIL import Image

import config
from busy import BusyDetector
from overlay import ASSETS, Card, Peek, Saver
from power import go_to_sleep
from timer import get_idle_seconds

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"


def today_cheer():
    return config.CHEERS[date.today().toordinal() % len(config.CHEERS)]


def autostart_enabled():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
            winreg.QueryValueEx(key, "Timac")
        return True
    except OSError:
        return False


def toggle_autostart():
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        if autostart_enabled():
            winreg.DeleteValue(key, "Timac")
        else:
            winreg.SetValueEx(key, "Timac", 0, winreg.REG_SZ, f'"{sys.executable}"')


class App:
    #watching(감시) -> peeking(기웃) -> saving(화면보호기) -> confirming(확인) -> sleeping(절전)
    def __init__(self, root):
        self.root = root
        self.busy_detector = BusyDetector()
        self.peek = Peek(root)
        self.saver = Saver(root)
        self.confirm = Card(root, "TIMAC_.png",
                            [("계속 쓸게요", self.reset), ("지금 절전", self.sleep)])
        self.cheer = Card(root, "TIMAC_BYE.png")
        self.busy = False
        self.last_sample = 0
        self.last_tick = time.time()
        self.quiet_since = time.time()
        self.enter("watching")

    def last_input(self):
        #마지막으로 키보드/마우스를 쓴 시각
        return time.time() - get_idle_seconds()

    def enter(self, state):
        self.state = state
        self.since = time.time()
        self.answered = False

    def used_since_entering(self):
        return self.last_input() > self.since + 0.3

    def reset(self):
        self.peek.hide()
        self.saver.hide()
        self.confirm.hide()
        self.quiet_since = time.time()
        self.enter("watching")

    def sleep(self):
        self.reset()
        self.enter("sleeping")
        go_to_sleep()

    def step(self):
        now = time.time()
        if now - self.last_tick > 30:   #시간이 건너뛰었으면 절전에서 깨어난 것
            self.reset()
            self.enter("sleeping")
        self.last_tick = now
        elapsed = now - self.since

        if self.state == "sleeping":
            #깨어난 뒤 첫 입력에 응원 (절전 버튼 누른 직후 3초는 제외)
            if self.last_input() > self.since + 3:
                self.reset()
                self.cheer.show(today_cheer(), corner=True, seconds=12)
            return

        if now - self.last_sample >= 5:
            self.last_sample = now
            self.busy = self.busy_detector.is_busy()
        if self.busy:
            if self.state != "watching":
                self.reset()
            self.quiet_since = now
            return

        if self.state == "watching":
            if min(get_idle_seconds(), now - self.quiet_since) >= config.PEEK_AFTER:
                self.peek.show()
                self.enter("peeking")
        elif self.state == "peeking":
            if self.used_since_entering():
                self.reset()
            elif elapsed >= config.SAVER_AFTER:
                self.peek.hide()
                self.saver.show()
                self.enter("saving")
        elif self.state == "saving":
            if self.used_since_entering():
                self.reset()
            elif elapsed >= config.CONFIRM_AFTER:
                self.confirm.set_face("TIMAC_.png")
                self.confirm.show("절전해도 될까요?")
                self.enter("confirming")
        elif self.state == "confirming":
            if not self.answered and self.used_since_entering():
                self.saver.hide()
                self.confirm.set_face("TIMAC_BYE.png")
                self.confirm.text.configure(text="거기 있었네요!\n절전하지 않을게요.")
                self.answered = True
                self.since = now
            elif self.answered:
                if elapsed >= 10:
                    self.reset()
            elif elapsed >= config.WARNING_LIMIT:
                self.sleep()
            else:
                left = int(config.WARNING_LIMIT - elapsed) + 1
                self.confirm.text.configure(text=f"절전해도 될까요?\n{left}초 뒤에 절전할게요.")


def main():
    ctypes.windll.kernel32.CreateMutexW(None, False, "TimacSingleInstance")
    if ctypes.windll.kernel32.GetLastError() == 183:   #이미 실행 중
        return
    ctypes.windll.user32.SetProcessDPIAware()

    root = tk.Tk()
    root.withdraw()
    app = App(root)

    #트레이 아이콘은 다른 스레드에서 돌기 때문에 큐로 명령을 전달
    commands = queue.Queue()
    icon = pystray.Icon(
        "Timac", Image.open(ASSETS / "TIMAC_.png").crop((440, 20, 1480, 1060)).resize((64, 64)), "Timac",
        pystray.Menu(
            pystray.MenuItem("오늘의 응원 보기", lambda: commands.put(
                lambda: app.cheer.show(today_cheer(), corner=True, seconds=12))),
            pystray.MenuItem("Windows 시작 시 자동 실행", lambda: toggle_autostart(),
                             checked=lambda item: autostart_enabled(),
                             visible=getattr(sys, "frozen", False)),
            pystray.MenuItem("종료", lambda: commands.put(root.quit)),
        ))
    icon.run_detached()

    def loop():
        while not commands.empty():
            commands.get()()
        try:
            app.step()
        finally:
            root.after(500, loop)

    loop()
    root.mainloop()
    icon.stop()


if __name__ == "__main__":
    main()
