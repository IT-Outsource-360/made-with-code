"""Titles, the steps of the deploy, the greeting and the logo."""
import io
from functools import lru_cache

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config import (BLUE, FPS, GREEN, HEIGHT, HERE, MONO_BOLD, SANS_BOLD, WHITE, WIDTH, hex_color, smooth)
from deploy import ENDING, GREETING, MIDNIGHT, STEPS, TITLES, WEBSITE
from renderer import LETTERS, RANDOM


@lru_cache(maxsize=4000)
def _stamp(text, font, size, code):
    f = ImageFont.truetype(font, size)
    base = int(size * 1.08)
    im = Image.new("L", (max(1, int(f.getlength(text))) + 8, int(size * 1.5)))
    ImageDraw.Draw(im).text((4, base), text, 255, font=f, anchor="ls")
    return np.asarray(im, np.float32) / 255, hex_color(code), base


def write(picture, text, font, size, code, x, y, alpha=1, align="center"):
    if alpha <= .004 or not text:
        return
    mask, rgb, base = _stamp(text, font, size, code)
    h, w = mask.shape
    x = int(round(x - {"left": 4, "center": w / 2, "right": w}[align]))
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


_rows = np.arange(HEIGHT, dtype=np.float32)


def shade(picture, top, bottom, alpha, soft=160):
    """Darkens a band so that text on top of it is easy to read."""
    m = np.clip((_rows - top + soft) / soft, 0, 1) * np.clip((bottom + soft - _rows) / soft, 0, 1)
    picture *= 1 - (m * m * (3 - 2 * m) * alpha)[:, None, None]


def draw_titles(picture, t):
    for start, end, first, second in TITLES:
        if not start < t < end + .3:
            continue
        alpha = 1 - smooth(end - .05, end + .2, t)
        shade(picture, 170, 430 if second else 310, .55 * alpha * smooth(start, start + .3, t))
        for i, line in enumerate((first, second)):
            p = np.clip((t - start - i * .25) / .5, 0, 1)
            write(picture, decode(line, p, int(t * FPS) // 2), SANS_BOLD, 104, WHITE, WIDTH / 2, 290 + i * 122, alpha)


def draw_steps(picture, t):
    """The seconds, and what the programmer does with them."""
    if not STEPS[0][0] - .2 < t < MIDNIGHT + .25:
        return
    alpha = smooth(STEPS[0][0] - .2, STEPS[0][0], t) * (1 - smooth(MIDNIGHT + .05, MIDNIGHT + .25, t))
    shade(picture, 120, 470, .62 * alpha)
    left = max(0, int(np.ceil(MIDNIGHT - t)))
    write(picture, str(left), SANS_BOLD, 250 + 2 * int(12 * (np.exp(-7 * (t % 1)) if t < MIDNIGHT else 1)), WHITE,
          WIDTH / 2, 370, alpha)
    start, text, result, done = [s for s in STEPS if t >= s[0] - .2][-1]
    tick = int(t * FPS) // 2
    letter = ImageFont.truetype(MONO_BOLD, 54).getlength("0")
    full = text + (" → " + result if result and t > done else "")
    x = WIDTH / 2 - len(full) * letter / 2
    write(picture, decode(text, np.clip((t - start) / .35, 0, 1), tick), MONO_BOLD, 54, BLUE if result else WHITE,
          x, 480, alpha, "left")
    if result and t > done:
        write(picture, decode("→ " + result, np.clip((t - done) / .25, 0, 1), tick), MONO_BOLD, 54, GREEN,
              x + (len(text) + 1) * letter, 480, alpha, "left")


def _logo_picture():
    """Symbol and name side by side, as a transparent picture."""
    picture = Image.new("RGBA", (WIDTH, 300))
    symbol = Image.open(io.BytesIO(
        cairosvg.svg2png(url=str(HERE / "logo.svg"), output_width=216))).convert("RGBA")
    font, pen = ImageFont.truetype(SANS_BOLD, 98), ImageDraw.Draw(picture)
    first, second = pen.textlength("Outsource ", font=font), pen.textlength("360", font=font)
    left = int((WIDTH - (216 + 30 + first + second)) / 2)
    picture.alpha_composite(symbol, (left, 30))
    pen.text((left + 246, 150), "Outsource ", (244, 247, 250, 255), font=font, anchor="lm")
    pen.text((left + 246 + first, 150), "360", (140, 181, 225, 255), font=font, anchor="lm")
    return np.asarray(picture).astype(np.float32) / 255


_logo = _logo_picture()


def draw_ending(picture, t):
    if t < ENDING:
        return
    shade(picture, 0, 760, .60 * smooth(ENDING, ENDING + .6, t), 260)
    write(picture, decode(GREETING, np.clip((t - ENDING) / .7, 0, 1), int(t * FPS) // 2), SANS_BOLD, 118, WHITE,
          WIDTH / 2, 330)
    alpha = _logo[..., 3:] * smooth(ENDING + .8, ENDING + 1.3, t)
    area = picture[400:700]
    area[:] = area * (1 - alpha) + _logo[..., :3] * alpha
    write(picture, WEBSITE, SANS_BOLD, 46, BLUE, WIDTH / 2, 745, smooth(ENDING + 1.2, ENDING + 1.6, t))
