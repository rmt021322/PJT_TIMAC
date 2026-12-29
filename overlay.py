#TIMAC 화면 관리

import ctypes
import math
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageTk

ASSETS = Path(__file__).parent / "essets"
YELLOW = "#ffc000"
CLEAR = "#ff00ff"   #이 색은 투명하게 표시


def load_face(name, size):
    image = Image.open(ASSETS / name).convert("RGB")
    image = image.point(lambda v: 0 if v < 8 else v)   #옅은 네모 제거
    w, h = image.size
    #좌우 검은 여백을 잘라 정사각형으로
    side = int(h * 0.96)
    image = image.crop(((w - side) // 2, (h - side) // 2, (w + side) // 2, (h + side) // 2))
    return ImageTk.PhotoImage(image.resize((size, size), Image.LANCZOS))


def screen_size(root):
    return root.winfo_screenwidth(), root.winfo_screenheight()


def new_window(root, bg="black"):
    #테두리 없이 항상 위에 뜨고, 가능한 한 포커스를 뺏지 않는 창
    win = tk.Toplevel(root)
    win.withdraw()
    win.overrideredirect(True)
    win.attributes("-topmost", True)
    win.configure(bg=bg)
    win.update_idletasks()
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetParent(win.winfo_id())
        style = user32.GetWindowLongW(hwnd, -20)
        user32.SetWindowLongW(hwnd, -20, style | 0x08000000 | 0x80)
    except AttributeError:
        pass
    return win


class Peek:
    #오른쪽 아래에서 기웃대는 티맥

    def __init__(self, root):
        self.root = root
        image = Image.open(ASSETS / "mac.png").convert("RGBA")
        flat = Image.new("RGB", image.size, CLEAR)
        flat.paste(image, mask=image.getchannel("A").point(lambda a: 255 if a > 127 else 0))
        self.photo = ImageTk.PhotoImage(flat)
        self.width, self.height = image.size
        self.win = new_window(root, CLEAR)
        try:
            self.win.attributes("-transparentcolor", CLEAR)
        except tk.TclError:
            pass
        tk.Label(self.win, image=self.photo, bg=CLEAR, bd=0).pack()
        self.job = None

    def show(self):
        self.tick = 0
        self.win.deiconify()
        self._move()

    def _move(self):
        t = self.tick * 0.05 % 12
        ease = lambda x: x * x * (3 - 2 * x)
        if t < 2:
            shown = 0.55 * ease(t / 2)
        elif t < 4:
            shown = 0.55
        elif t < 5:
            shown = 0.55 + 0.45 * ease(t - 4)
        elif t < 9:
            shown = 1.0
        elif t < 11:
            shown = 1.0 - 0.45 * ease((t - 9) / 2)
        else:
            shown = 0.55 * (1 - ease(t - 11))
        sw, sh = screen_size(self.root)
        x = sw - int(self.width * shown)
        y = sh - self.height - 48   #작업표시줄 위
        self.win.geometry(f"{self.width}x{self.height}+{x}+{y}")
        self.tick += 1
        self.job = self.win.after(50, self._move)

    def hide(self):
        if self.job:
            self.win.after_cancel(self.job)
            self.job = None
        self.win.withdraw()


class Saver:
    #검은 화면 위를 얼굴이 떠다니며 가끔 윙크

    def __init__(self, root):
        self.root = root
        self.size = screen_size(root)[1] // 3
        self.open = load_face("TIMAC_.png", self.size)
        self.wink = load_face("TIMAC_BYE.png", self.size)
        self.win = new_window(root)
        self.win.configure(cursor="none")
        self.canvas = tk.Canvas(self.win, bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.item = self.canvas.create_image(0, 0, anchor="nw")
        self.job = None

    def show(self):
        sw, sh = screen_size(self.root)
        try:   #모든 모니터를 덮는다
            get = ctypes.windll.user32.GetSystemMetrics
            left, top, width, height = get(76), get(77), get(78), get(79)
        except AttributeError:
            left, top, width, height = 0, 0, sw, sh
        self.offset = (-left, -top)
        self.win.geometry(f"{width}x{height}+{left}+{top}")
        self.tick = 0
        self.win.deiconify()
        self.win.lift()
        self._move()

    def _move(self):
        t = self.tick * 0.1
        sw, sh = screen_size(self.root)
        x = self.offset[0] + (sw - self.size) * (0.5 + 0.5 * math.sin(t / 23))
        y = self.offset[1] + (sh - self.size) * (0.5 + 0.5 * math.sin(t / 17))
        self.canvas.coords(self.item, x, y)
        self.canvas.itemconfig(self.item, image=self.wink if t % 8 > 7.4 else self.open)
        self.tick += 1
        self.job = self.win.after(100, self._move)

    def hide(self):
        if self.job:
            self.win.after_cancel(self.job)
            self.job = None
        self.win.withdraw()


class Card:
    #얼굴 + 문구 (절전 확인 팝업, 응원 말풍선)

    def __init__(self, root, face, buttons=()):
        self.root = root
        size = max(130, screen_size(root)[1] // 8)
        self.faces = {n: load_face(n, size) for n in ("TIMAC_.png", "TIMAC_BYE.png")}
        self.win = new_window(root)
        frame = tk.Frame(self.win, bg="black", highlightbackground=YELLOW, highlightthickness=3)
        frame.pack()
        self.face = tk.Label(frame, image=self.faces[face], bg="black", bd=0)
        self.face.grid(row=0, column=0, rowspan=2, padx=8, pady=8)
        self.text = tk.Label(frame, bg="black", fg=YELLOW, font=("맑은 고딕", 12),
                             width=24, wraplength=260, justify="left")
        self.text.grid(row=0, column=1, padx=10, pady=10)
        row = tk.Frame(frame, bg="black")
        row.grid(row=1, column=1, pady=(0, 10))
        for label, command in buttons:
            tk.Button(row, text=label, command=command, bg=YELLOW, fg="black",
                      font=("맑은 고딕", 10), relief="flat", padx=10).pack(side="left", padx=4)
        self.job = None

    def set_face(self, name):
        self.face.configure(image=self.faces[name])

    def show(self, text, corner=False, seconds=None):
        self.hide()
        self.text.configure(text=text)
        self.win.update_idletasks()
        w, h = self.win.winfo_reqwidth(), self.win.winfo_reqheight()
        sw, sh = screen_size(self.root)
        x, y = (sw - w - 16, sh - h - 64) if corner else ((sw - w) // 2, (sh - h) // 2)
        self.win.geometry(f"+{x}+{y}")
        self.win.deiconify()
        self.win.lift()
        if seconds:
            self.job = self.win.after(seconds * 1000, self.hide)

    def hide(self):
        if self.job:
            self.win.after_cancel(self.job)
            self.job = None
        self.win.withdraw()
