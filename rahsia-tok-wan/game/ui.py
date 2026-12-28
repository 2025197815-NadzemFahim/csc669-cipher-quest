"""
The drawing tools every screen uses: colours, text, panels, buttons, text boxes and pictures.
Owner: Member 2. Anyone may add a helper; tell the group when you do.

Every position and size is written for a window of 1000 x 680. The Board multiplies them
by one scale, so the game looks the same on a small laptop and on a big monitor.
"""

import ctypes
import math
import time
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont

WIDTH, HEIGHT = 1000, 680
SCALES = [85, 100, 125, 150, 200]  # percent. assets/ has one folder of pictures for each.
ASSETS = Path(__file__).resolve().parent.parent / "assets"

# Basic colours. The story adds its own: see COLOURS in game/story.py.
INK = "#1d1613"
PAPER = "#fffdf9"
GREY = "#5a504a"
LINE = "#ddd6cf"
SAND = "#fbe3b4"
GOOD = "#d9efcf"
BAD = "#fbd9d2"
ALERT = "#b3261e"  # mistakes, crosses and the last seconds on the clock
METHOD = {"RSA": "#1f55e0", "DES": "#c9430b", "MD5": "#7a2bb8"}

# Button styles: (fill, text, fill while the mouse is over it).
# Two more, "main" and "picked", come from the colours of the story.
STYLES = {
    "plain": (PAPER, INK, "#fdeac6"),
    "right": ("#7cc36a", INK, "#7cc36a"),
    "wrong": ("#e9ded6", "#9a8c83", "#e9ded6"),
    "off": ("#dcd6cf", "#988d85", "#dcd6cf"),
    "RSA": (METHOD["RSA"], "#ffffff", "#416fe8"),
    "DES": (METHOD["DES"], "#ffffff", "#df5f2a"),
    "MD5": (METHOD["MD5"], "#ffffff", "#9145cf"),
}


def use_real_pixels() -> None:
    """Windows stretches and blurs programs on high-resolution screens. Ask it not to."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass  # not Windows, or a very old version


def best_scale(root: tk.Tk) -> int:
    """The biggest size (in percent) that still fits on this screen."""
    room_wide = root.winfo_screenwidth() - 20
    room_high = root.winfo_screenheight() - 90  # leave space for the title bar and taskbar
    for percent in reversed(SCALES):
        if WIDTH * percent / 100 <= room_wide and HEIGHT * percent / 100 <= room_high:
            return percent
    return SCALES[0]


def signed(points: int) -> str:
    """+10 or −5, with a proper minus sign."""
    return f"{points:+d}".replace("-", "\u2212")


def rounded_corners(x1: float, y1: float, x2: float, y2: float, radius: float) -> list[float]:
    """The outline of a rectangle with round corners, as a list of x, y, x, y, ..."""
    points = []
    corners = [
        (x2 - radius, y1 + radius, 270),  # top right
        (x2 - radius, y2 - radius, 0),    # bottom right
        (x1 + radius, y2 - radius, 90),   # bottom left
        (x1 + radius, y1 + radius, 180),  # top left
    ]
    for centre_x, centre_y, start in corners:
        for turn in range(0, 91, 10):
            angle = math.radians(start + turn)
            points += [centre_x + radius * math.cos(angle), centre_y + radius * math.sin(angle)]
    return points


class Board:
    """The drawing area that fills the window."""

    def __init__(self, root: tk.Tk, colours: dict, percent: int | None = None):
        self.percent = percent or best_scale(root)
        self.scale = self.percent / 100
        self.root = root
        self.colours = colours  # from the story
        self.main = colours["main"]
        self.accent = colours["accent"]
        self.styles = {
            **STYLES,
            "main": (self.main, "#ffffff", colours["main_light"]),
            "picked": (self.accent, INK, colours["accent_light"]),
        }
        self.canvas = tk.Canvas(root, width=self.px(WIDTH), height=self.px(HEIGHT),
                                bg=colours["back"], highlightthickness=0)
        self.canvas.pack()
        self.families = {
            "body": self._first_font("Segoe UI", "Helvetica Neue", "DejaVu Sans"),
            "head": self._first_font("Trebuchet MS", "Verdana", "DejaVu Sans"),
            "mono": self._first_font("Consolas", "Menlo", "DejaVu Sans Mono", "Courier New"),
        }
        self.fonts = {}
        self.pictures = {}  # Tkinter forgets a picture unless we keep it somewhere
        self.boxes = []     # text boxes on the board, removed by clear()
        self.cleared_at = 0.0

    def _first_font(self, *names: str) -> str:
        installed = set(tkfont.families(self.root))
        return next((name for name in names if name in installed), "TkDefaultFont")

    def px(self, units: float) -> int:
        """Turn a size on our 1000 x 680 plan into real pixels."""
        return round(units * self.scale)

    def font(self, family: str = "body", size: int = 15, bold: bool = False) -> tkfont.Font:
        key = (family, size, bold)
        if key not in self.fonts:
            self.fonts[key] = tkfont.Font(root=self.root, family=self.families[family], size=-self.px(size),
                                          weight="bold" if bold else "normal")
        return self.fonts[key]

    # -------------------------------------------------------------- drawing

    def clear(self) -> None:
        """Remove everything, ready for the next screen."""
        for box in self.boxes:
            box.destroy()
        self.boxes = []
        self.canvas.delete("all")
        self.canvas.config(cursor="")
        self.cleared_at = time.monotonic()

    def ready(self) -> bool:
        """False for a moment after a new screen opens, so a double-click cannot press a button on it."""
        return time.monotonic() - self.cleared_at > 0.35

    def erase(self, *items) -> None:
        """Remove some drawings, by number or by tag."""
        for item in items:
            self.canvas.delete(item)

    def picture(self, x: float, y: float, name: str, tag: str = "") -> int:
        """Show assets/<size>/<name>.png with its top left corner at (x, y)."""
        if name not in self.pictures:
            file = ASSETS / str(self.percent) / f"{name}.png"
            self.pictures[name] = tk.PhotoImage(master=self.root, file=str(file))
        return self.canvas.create_image(self.px(x), self.px(y), image=self.pictures[name], anchor="nw", tags=tag)

    def box(self, x: float, y: float, w: float, h: float, fill: str = PAPER, outline: str = INK,
            radius: float = 10, line: float = 2, tag: str = "") -> int:
        """A rectangle with round corners."""
        points = rounded_corners(self.px(x), self.px(y), self.px(x + w), self.px(y + h), self.px(radius))
        return self.canvas.create_polygon(points, fill=fill, outline=outline,
                                          width=self.px(line) if outline else 0, tags=tag)

    def panel(self, x: float, y: float, w: float, h: float, title: str = "", method: str = "") -> None:
        """A white card with a title. `method` adds a coloured RSA, DES or MD5 tag."""
        self.box(x, y, w, h)
        left = x + 14
        if method:
            left += self.tag(left, y + 11, method) + 8
        if title:
            self.text(left, y + 10, title, size=16, bold=True)

    def tag(self, x: float, y: float, method: str, words: str = "") -> float:
        """A small coloured label such as RSA. Returns its width."""
        words = words or method
        width = self.font("body", 13, True).measure(words) / self.scale + 14
        self.box(x, y, width, 21, fill=METHOD[method], outline="", radius=5)
        self.text(x + width / 2, y + 10, words, size=13, bold=True, colour="#ffffff", anchor="center")
        return width

    def text(self, x: float, y: float, words: str, size: int = 15, bold: bool = False, colour: str = INK,
             family: str = "body", width: float = 0, anchor: str = "nw", tag: str = "") -> int:
        """Write some words. `width` wraps long text onto more lines."""
        align = "center" if anchor in ("n", "center", "s") else "left"
        return self.canvas.create_text(self.px(x), self.px(y), text=words, font=self.font(family, size, bold),
                                       fill=colour, width=self.px(width), anchor=anchor, justify=align, tags=tag)

    def compare(self, x: float, y: float, words: str, other: str, size: int = 18, bold: bool = False,
                tag: str = "") -> None:
        """Write words in even-width letters, with a coloured mark behind every letter that differs from `other`."""
        font = self.font("mono", size, bold)
        step, height = font.measure("0"), font.metrics("linespace")
        left, top = self.px(x), self.px(y)
        for place, letter in enumerate(words):
            if place >= len(other) or letter != other[place]:
                self.canvas.create_rectangle(left + place * step, top, left + (place + 1) * step, top + height,
                                             fill=self.accent, outline="", tags=tag)
        self.canvas.create_text(left, top, text=words, font=font, fill=INK, anchor="nw", tags=tag)

    def change(self, item: int, words: str | None = None, colour: str | None = None) -> None:
        """Change the words or the colour of something already drawn."""
        if words is not None:
            self.canvas.itemconfigure(item, text=words)
        if colour is not None:
            self.canvas.itemconfigure(item, fill=colour)

    # ------------------------------------------------------------- controls

    def button(self, x, y, w, h, label, command, style="main", size=16, enabled=True, family="body") -> "Button":
        return Button(self, x, y, w, h, label, command, style, size, enabled, family)

    def entry(self, x, y, w, h, words="", limit=100, digits_only=False, on_change=None, on_enter=None,
              size=17, family="body") -> "TextBox":
        return TextBox(self, x, y, w, h, words, limit, digits_only, on_change, on_enter, size, family)


class Button:
    """A round-cornered button. Change its look later with set()."""

    made = 0  # gives every button its own tag on the canvas

    def __init__(self, board, x, y, w, h, label, command, style, size, enabled, family):
        Button.made += 1
        tag = f"button{Button.made}"
        self.board = board
        self.command = command
        self.style = style
        self.enabled = enabled
        self.label = label
        self.shape = board.box(x, y, w, h, radius=9, tag=tag)
        self.words = board.text(x + w / 2, y + h / 2, label, size=size, bold=True, family=family,
                                width=w - 10, anchor="center", tag=tag)
        board.canvas.tag_bind(tag, "<Enter>", lambda event: self._paint(mouse_over=True))
        board.canvas.tag_bind(tag, "<Leave>", lambda event: self._paint())
        board.canvas.tag_bind(tag, "<Button-1>", lambda event: board.ready() and self.press())
        self.tag = tag
        self._paint()

    def set(self, label: str | None = None, style: str | None = None, enabled: bool | None = None) -> None:
        if label is not None:
            self.label = label
            self.board.change(self.words, words=label)
        if style is not None:
            self.style = style
        if enabled is not None:
            self.enabled = enabled
        self._paint()

    def press(self) -> None:
        """What happens on a click. Nothing, if the button is switched off."""
        if self.enabled:
            self.command()

    def remove(self) -> None:
        self.board.erase(self.tag)

    def _paint(self, mouse_over: bool = False) -> None:
        # A switched-off button turns grey, unless its colour already means picked, right or wrong.
        faded = not self.enabled and self.style in ("main", "plain", "RSA", "DES", "MD5")
        fill, words, bright = self.board.styles["off" if faded else self.style]
        canvas = self.board.canvas
        canvas.itemconfigure(self.shape, fill=bright if mouse_over and self.enabled else fill)
        canvas.itemconfigure(self.words, fill=words)
        canvas.config(cursor="hand2" if mouse_over and self.enabled else "")


class TextBox:
    """A box the player can type in. It only accepts plain keyboard characters, up to a limit."""

    def __init__(self, board, x, y, w, h, words, limit, digits_only, on_change, on_enter, size, family):
        self.value = tk.StringVar(board.root, value=words)
        self.limit = limit
        self.digits_only = digits_only
        self.frame = board.box(x, y, w, h, fill="#ffffff", radius=8)
        self.canvas = board.canvas
        self.box = tk.Entry(
            board.canvas, textvariable=self.value, font=board.font(family, size), bg="#ffffff", fg=INK,
            relief="flat", borderwidth=0, highlightthickness=0, insertbackground=INK, insertwidth=board.px(2),
            disabledbackground="#ffffff", disabledforeground=INK,
        )
        self.box.config(validate="key", validatecommand=(board.root.register(self._allowed), "%P"))
        self.window = board.canvas.create_window(board.px(x + 10), board.px(y + 5), window=self.box, anchor="nw",
                                                 width=board.px(w - 20), height=board.px(h - 10))
        board.boxes.append(self.box)
        # A coloured edge shows which box the player is typing in.
        self.box.bind("<FocusIn>", lambda event: self.canvas.itemconfigure(self.frame, outline=board.main))
        self.box.bind("<FocusOut>", lambda event: self.canvas.itemconfigure(self.frame, outline=INK))
        if on_change:
            self.value.trace_add("write", lambda *_: on_change())
        if on_enter:
            self.box.bind("<Return>", lambda event: on_enter())

    def _allowed(self, words: str) -> bool:
        """Tkinter asks this before every change. Saying False keeps the old text."""
        if len(words) > self.limit:
            return False
        if self.digits_only:
            return words == "" or (words.isascii() and words.isdigit())
        return all(" " <= letter <= "~" for letter in words)  # one letter = one byte

    def get(self) -> str:
        return self.value.get()

    def set(self, words: str) -> None:
        self.value.set(words)

    def focus(self) -> None:
        self.box.focus_set()
        self.box.icursor("end")

    def lock(self) -> None:
        """Stop the player from typing in it any more."""
        self.box.config(state="disabled")

    def remove(self) -> None:
        self.box.destroy()
        self.canvas.delete(self.frame, self.window)


class StepsPage:
    """The "All steps" page: a scrolling list of every value the algorithms worked out."""

    def __init__(self, board: Board, chapters: list, on_close):
        px = board.px
        self.frame = tk.Frame(board.canvas, bg=PAPER, highlightbackground=INK, highlightthickness=px(3))
        self.frame.place(x=px(40), y=px(58), width=px(920), height=px(534))

        top = tk.Frame(self.frame, bg=PAPER)
        top.pack(fill="x", padx=px(14), pady=px(8))
        tk.Label(top, text="All steps so far (scroll up for earlier stages)", font=board.font("head", 20, True),
                 bg=PAPER, fg=INK).pack(side="left")
        tk.Button(top, text="Close", font=board.font("body", 15, True), bg=board.main, fg="#ffffff",
                  activebackground=board.colours["main_light"], activeforeground="#ffffff", relief="flat", cursor="hand2",
                  padx=px(16), pady=px(2), command=on_close).pack(side="right")

        bar = tk.Scrollbar(self.frame)
        bar.pack(side="right", fill="y")
        page = tk.Text(self.frame, font=board.font("mono", 14), bg=PAPER, fg=INK, relief="flat", wrap="word",
                       padx=px(16), pady=px(6), spacing1=px(3), yscrollcommand=bar.set, cursor="arrow")
        page.pack(side="left", fill="both", expand=True)
        bar.config(command=page.yview)

        column = board.font("mono", 14).measure("0" * 27)
        page.tag_configure("chapter", font=board.font("head", 17, True), foreground=board.main, spacing1=px(16), spacing3=px(4))
        page.tag_configure("line", lmargin2=column, tabs=(column,))
        page.tag_configure("label", foreground=GREY)
        for title, steps in chapters:
            page.mark_set("newest", "end-1c")
            page.mark_gravity("newest", "left")
            page.insert("end", title + "\n", "chapter")
            for label, value in steps:
                page.insert("end", label, ("label", "line"))
                page.insert("end", f"\t{value}\n", "line")
        if chapters:
            page.yview("newest")  # start at the newest chapter; the older ones are above it
        else:
            page.insert("end", "Nothing to show yet. Play a little first.")
        page.config(state="disabled")

    def close(self) -> None:
        self.frame.destroy()
