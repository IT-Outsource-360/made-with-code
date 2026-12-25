"""Flat text on top of the picture: services, greeting and the running code."""
import keyword
import re
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config import (BLUE, FPS, HEIGHT, HERE, MONO, MONO_BOLD, SANS, SANS_BOLD, WHITE, WIDTH,
                    color, ease_out, hex_color, smooth)
from renderer import LETTERS, RANDOM

SERVICES = ("Software", "AI & Automation", "Cloud & DevOps", "Networks", "Security", "IT Support")


@lru_cache(maxsize=4000)
def _stamp(text, font, size, code):
    f = ImageFont.truetype(font, size)
    base = int(size * 1.08)
    im = Image.new("L", (max(1, int(f.getlength(text))) + 8, int(size * 1.5)))
    ImageDraw.Draw(im).text((4, base), text, 255, font=f, anchor="ls")
    return np.asarray(im, np.float32) / 255, hex_color(code), base


def write(picture, text, font, size, code, x, y, alpha=1, align="left"):
    if alpha <= .004 or not text:
        return
    mask, rgb, base = _stamp(text, font, size, code)
    h, w = mask.shape
    x = int(round(x - {"left": 0, "center": w / 2, "right": w}[align]))
    y = int(round(y - base))
    x0, y0, x1, y1 = max(0, x), max(0, y), min(WIDTH, x + w), min(HEIGHT, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    a = (mask[y0 - y:y1 - y, x0 - x:x1 - x] * alpha)[..., None]
    area = picture[y0:y1, x0:x1]
    area[:] = area * (1 - a) + rgb * a


def decode(text, progress, tick):
    """Types a word in while its last four letters are still searching."""
    n = progress * (len(text) + 4)
    return "".join(c if i < n - 4 or c == " " else
                   LETTERS[(i * 37 + tick * 11) % RANDOM] if i < n else " "
                   for i, c in enumerate(text))


# ------------------------------------------------------------------ services

_rows = np.arange(HEIGHT, dtype=np.float32)
_columns = np.arange(WIDTH, dtype=np.float32)
_right_side = (smooth(420, 760, _columns)[None]
               * (smooth(420, 600, _rows) * (1 - smooth(1080, 1240, _rows)))[:, None]
               )[..., None].astype(np.float32)


def draw_services(picture, t, bar):
    """One service on every beat while the data flies to Berlin."""
    if not 4.2 < t < 7.5:
        return
    alpha = 1 - smooth(7.15, 7.5, t)
    picture *= 1 - .5 * _right_side * smooth(4.5, 5, t) * alpha
    for i, word in enumerate(SERVICES):
        age = bar - 5 - i / 3
        if age < 0:
            continue
        p = np.clip(age / .36, 0, 1)
        newest = age < .33 and i < len(SERVICES) - 1
        write(picture, decode(word, p, int(t * FPS / 2)), SANS_BOLD, 66, BLUE if newest else WHITE,
              930 + 60 * (1 - ease_out(p)), 600 + i * 96, alpha * min(1, age * 8), "right")


# ------------------------------------------------------------------ greeting

def draw_greeting(picture, t, bar, frame):
    if t <= 14.3:
        return
    title = decode("Happy New Year", np.clip((bar - 14.6) / .8, 0, 1), frame // 2)
    write(picture, title, SANS_BOLD, 104, WHITE, WIDTH / 2, 765, 1, "center")
    write(picture, "from the IT Outsource 360 team", SANS, 42, WHITE, WIDTH / 2, 1212,
          smooth(16.0, 16.6, bar), "center")
    write(picture, "itoutsource360.com", SANS, 34, BLUE, WIDTH / 2, 1272,
          smooth(16.4, 17, bar), "center")


# ---------------------------------------------------------------- code panel

SOURCE = (HERE / "new_year.py").read_text().rstrip("\n").split("\n") + [""]
#          from  to   the part of new_year.py that is on screen
CHAPTERS = ((0, 1.9, "def flame_tower"), (1.9, 3.7, "def fire"), (3.7, 7.6, "def data_link"),
            (7.6, 11.9, "def tv_tower"), (11.9, 14.2, "def logo"), (14.2, 18, "if __name__"))
TOKEN = re.compile(r'("""[^"]*"""|"[^"]*"|#.*|\b[A-Za-z_]\w*\b|\d+\.?\d*|\.\d+|\s+|.)')
LINE = 41


def _block(start):
    """First and last line of a function."""
    first = next(i for i, line in enumerate(SOURCE) if line.startswith(start))
    last = first + 1
    while last < len(SOURCE) and (SOURCE[last].startswith(" ") or not SOURCE[last]):
        last += 1
    while not SOURCE[last - 1]:
        last -= 1
    return first, last - 1


def _active_line(t):
    for start, end, name in CHAPTERS:
        if t < end:
            first, last = _block(name)
            return first + (last - first) * min(1, (t - start) / (end - start) / .92)
    return len(SOURCE) - 2


_active = np.array([_active_line(i / FPS) for i in range(660)])
_scroll = cv2.GaussianBlur(_active[None].astype(np.float32), (0, 0), 7,
                           borderType=cv2.BORDER_REPLICATE)[0]
_letter_width = ImageFont.truetype(MONO, 27).getlength("0")
_shade = np.clip((_rows - 1330 + 150) / 150, 0, 1) * np.clip((2100 + 150 - _rows) / 150, 0, 1)
_shade = (_shade * _shade * (3 - 2 * _shade) * .86)[:, None, None]


def _token_color(token, before):
    if token in keyword.kwlist:
        return BLUE
    if token[0] == '"':
        return "#8FD6A6"
    if token[0] == "#":
        return "#66788C"
    if token[0].isdigit() or (token[0] == "." and len(token) > 1):
        return "#F2B36B"
    if before == "def" or token == "print":
        return "#F4D58A"
    return "#DCE6F0"


def draw_code(picture, t, count):
    """new_year.py scrolls in step with the scene it draws."""
    picture *= 1 - _shade
    write(picture, "new_year.py", MONO_BOLD, 26, WHITE, 64, 1352)
    write(picture, "●", MONO_BOLD, 22, "#5BD68A", 264, 1351, .55 + .45 * np.cos(t * 6))
    write(picture, "running", MONO, 24, "#8FA3B8", 292, 1352)
    write(picture, f"{count:,} letters", MONO, 24, BLUE, 920, 1352, 1, "right")
    picture[1372:1374, 64:920] = picture[1372:1374, 64:920] * .65 + color(.55, .71, .88) * .35

    i = min(640, int(t * FPS))
    center, active = _scroll[i], int(round(_active[i]))
    for n in range(max(0, int(center) - 5), min(len(SOURCE), int(center) + 7)):
        y = 1536 + (n - center) * LINE
        alpha = np.clip((y - 1385) / 45, 0, 1) * np.clip((1716 - y) / 60, 0, 1)
        if alpha <= 0:
            continue
        if n == active:
            bar = picture[int(y) - 29:int(y) + 11, 52:932]
            bar[:] = bar * (1 - .22 * alpha) + color(.30, .50, .85) * .22 * alpha
        x, before = 64, ""
        for token in TOKEN.findall(SOURCE[n]):
            if token.strip():
                write(picture, token, MONO, 27, _token_color(token, before), x - 4, y,
                      alpha * (1 if n == active else .62))
                before = token
            x += _letter_width * len(token)
