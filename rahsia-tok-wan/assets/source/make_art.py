"""
Turns the drawings in art.html into the PNG files the game loads.

You only need this after changing a drawing. The game itself never runs it.
It needs Google Chrome or Microsoft Edge, and Pillow (pip install pillow).

    python assets/source/make_art.py          every size
    python assets/source/make_art.py 125      one size only, for a quick look

Tkinter cannot resize pictures smoothly, so every drawing is saved once for each
window size the game supports: assets/85, assets/100, assets/125, assets/150, assets/200.
"""

import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent
SCALES = [85, 100, 125, 150, 200]  # percent, the same list as SCALES in game/ui.py

# file name: (drawing in art.html, width, height) at 100%
SPRITES = {
    "title": ("title", 1000, 680),
    "back": ("back", 1000, 680),
    "ending_good": ("ending_good", 330, 250),
    "ending_bad": ("ending_bad", 330, 250),
    "tool_back": ("tool_back", 250, 250),      # the DES tool has three layers,
    "tool_move": ("tool_move", 250, 250),      # so the middle one can move
    "tool_front": ("tool_front", 250, 250),
    "hero_big": ("hero", 236, 236),
    "villain_big": ("villain", 236, 236),
    "pack_big": ("pack", 196, 196),
    "lock_open": ("lock_open", 128, 128),
    "lock_closed": ("lock_closed", 128, 128),
    "villain_mid": ("villain", 118, 118),
    "villain_caught": ("villain_caught", 118, 118),
    "pack_mid": ("pack", 112, 112),
    "seal": ("seal", 84, 84),
    "hero_small": ("hero", 76, 76),
    "pack_small": ("pack", 56, 56),
    "level": ("level", 44, 44),
    "icon": ("icon", 64, 64),
}
SHEET_WIDTH = 1020
GAP = 20

BROWSERS = [
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
    "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
]


def round_up(size: int) -> int:
    """Next multiple of 20, so every picture starts on a whole pixel at every scale."""
    return -(-size // 20) * 20


def lay_out() -> tuple[list[dict], int]:
    """Place every drawing on one big sheet, row by row. Return the places and the sheet height."""
    placed, x, y, row_height = [], 0, 0, 0
    for name, (art, width, height) in SPRITES.items():
        if x + width > SHEET_WIDTH:
            x, y, row_height = 0, y + round_up(row_height) + GAP, 0
        placed.append({"name": name, "art": art, "x": x, "y": y, "w": width, "h": height})
        x += round_up(width) + GAP
        row_height = max(row_height, height)
    return placed, y + row_height


def draw(browser: str, folder: Path, sprites: list[dict], height: int, percent: int) -> str:
    """Photograph the whole sheet at one size, then cut out every drawing."""
    scale = percent / 100
    picture = folder / f"sheet{percent}.png"
    subprocess.run([
        browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
        f"--user-data-dir={folder / f'profile{percent}'}",
        "--default-background-color=00000000",
        f"--force-device-scale-factor={scale}",
        f"--window-size={SHEET_WIDTH},{height}",
        "--virtual-time-budget=5000",
        f"--screenshot={picture}", (folder / "sheet.html").as_uri(),
    ], check=True, capture_output=True)

    out = ASSETS / str(percent)
    out.mkdir(exist_ok=True)
    with Image.open(picture) as sheet:
        for s in sprites:
            left, top = round(s["x"] * scale), round(s["y"] * scale)
            box = (left, top, left + round(s["w"] * scale), top + round(s["h"] * scale))
            piece = sheet.crop(box)
            if s["name"] in ("title", "back", "ending_good", "ending_bad"):
                piece = piece.convert("RGB")  # full pictures need no transparency
            piece.save(out / f"{s['name']}.png", optimize=True)
    return f"{percent}%: {len(sprites)} pictures saved in {out}"


def main() -> None:
    browser = next((path for path in BROWSERS if Path(path).exists()), None)
    if browser is None:
        raise SystemExit("Google Chrome or Microsoft Edge is needed to draw the pictures")

    scales = [int(text) for text in sys.argv[1:]] or SCALES
    sprites, height = lay_out()
    page = (HERE / "art.html").read_text(encoding="utf-8")
    page = page.replace("/*SPRITES*/[]", json.dumps(sprites))

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as name:
        folder = Path(name)
        (folder / "sheet.html").write_text(page, encoding="utf-8")
        with ThreadPoolExecutor() as pool:  # every size is drawn at the same time
            for line in pool.map(lambda percent: draw(browser, folder, sprites, height, percent), scales):
                print(line)


if __name__ == "__main__":
    main()
