"""Snow, the logo and 2027. All of it is letters as well."""
import io
from functools import lru_cache

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import new_year as shapes
import scene
from camera import camera, project
from config import FPS, HEIGHT, HERE, SANS_BOLD, WIDTH, color, ease_out, rng, smooth
from renderer import INDEX, RANDOM
from rhythm import DIGIT_NOTES, bell

LOGO_TOP, LOGO_HEIGHT, LOGO_LETTERS = 235, 420, 15000
DIGITS_TOP = 808


def _logo_picture():
    """Symbol and name side by side, as a transparent picture."""
    picture = Image.new("RGBA", (WIDTH, LOGO_HEIGHT))
    symbol = Image.open(io.BytesIO(
        cairosvg.svg2png(url=str(HERE / "logo.svg"), output_width=200))).convert("RGBA")
    font, pen = ImageFont.truetype(SANS_BOLD, 92), ImageDraw.Draw(picture)
    first, second = pen.textlength("Outsource ", font=font), pen.textlength("360", font=font)
    left = int((WIDTH - (200 + 30 + first + second)) / 2)
    picture.alpha_composite(symbol, (left, 95))
    pen.text((left + 230, 204), "Outsource ", (244, 247, 250, 255), font=font, anchor="lm")
    pen.text((left + 230 + first, 204), "360", (140, 181, 225, 255), font=font, anchor="lm")
    return np.asarray(picture).astype(np.float32) / 255


LOGO = _logo_picture()

# Where every letter of the logo has to end up.
_n = LOGO_LETTERS
_target = shapes.logo((LOGO[..., 3] * 255).astype(np.uint8), _n, rng).astype(np.float32)
_logo_rgb = LOGO[_target[:, 1].astype(int), _target[:, 0].astype(int), :3] ** 2.0
_target += rng.random((_n, 2)).astype(np.float32) + color(0, LOGO_TOP)
_logo_chance = rng.random(_n).astype(np.float32)
_logo_letter = rng.integers(0, RANDOM, _n).astype(np.int32)

# 2027 is a grid of letters inside the outline of the digits.
_mask = Image.new("L", (WIDTH, 420))
ImageDraw.Draw(_mask).text((WIDTH / 2, 200), "2027", 255,
                           font=ImageFont.truetype(SANS_BOLD, 370), anchor="mm")
_gy, _gx = np.mgrid[6:420:11, 3:WIDTH:8]
_inside = np.asarray(_mask)[_gy, _gx] > 120
_dx, _dy = _gx[_inside].astype(np.float32), _gy[_inside].astype(np.float32)
_digit = np.clip(((_dx - _dx.min()) / (_dx.max() - _dx.min() + 1) * 4).astype(int), 0, 3)
_digit_letter = rng.integers(0, RANDOM, len(_dx)).astype(np.int32)
_digit_chance = rng.random(len(_dx)).astype(np.float32)

_snow = [rng.random(620).astype(np.float32) for _ in range(5)]


def draw_snow(canvas, t):
    x, y, depth, phase, kind = _snow
    z = 6 + 60 * depth
    sx = ((x * 1.6 + .03 * np.sin(t + phase * 9) + t * .006) % 1.6 - .3) * WIDTH
    sy = ((y + t * (.10 + .55 / z * 6)) % 1.15 - .07) * HEIGHT
    size = 150 * (1 / z) + 5
    rgb = (color(.75, .85, 1.) * (.30 + .45 * phase)[:, None]
           * np.clip(16 / size, 0, 1)[:, None] * (.75 + .25 * smooth(13, 14, t)))
    letter = np.where(kind < .5, INDEX["*"], np.where(kind < .8, INDEX["."], INDEX["+"]))
    canvas.letters(sx, sy, z, size, rgb, letter)


@lru_cache(maxsize=1)
def _logo_start():
    """The logo is built from letters that were on screen in Berlin."""
    n = LOGO_LETTERS
    points, rgb, _ = scene.world(12., 363 / FPS)            # frame 363: the letters let go
    x, y, distance = project(points, camera(12.))
    pool = np.nonzero((distance > 1) & (x > 0) & (x < WIDTH) & (y > 0) & (y < 1500)
                      & (scene.KIND < scene.SEA) & (rgb.sum(1) > .05))[0]
    pool = rng.choice(pool, n, len(pool) < n)
    pool = pool[np.argsort(x[pool] + rng.normal(size=n) * 150)]     # left stays left
    order = np.argsort(np.argsort(_target[:, 0] + rng.normal(size=n) * 150))
    return (np.stack([x[pool], y[pool]], -1)[order].astype(np.float32),
            np.clip(rgb[pool][order], 0, 1.3))


def draw_logo(canvas, t):
    """Letters fly from the city to the logo on curved paths."""
    if t <= 12:
        return 0
    start, start_rgb = _logo_start()
    c = _logo_chance
    p = np.clip((t - 12. - c * .55 - _target[:, 0] / WIDTH * .35) / 1.05, 0, 1)
    q = (p * p * (3 - 2 * p))[:, None]
    bend = start * .5 + _target * .5 + np.stack([np.sin(c * 6.3) * 260, -240 - 200 * c], -1)
    at = (1 - q) ** 2 * start + 2 * q * (1 - q) * bend + q * q * _target
    flash = 1 + 2.2 * np.exp(-((p - .97) / .06) ** 2)[:, None]
    rgb = ((start_rgb * (1 - q) + _logo_rgb * q) * flash * (p > 0)[:, None]
           * (1 - .97 * smooth(13.75, 14.35, t)) * (.46 - .24 * q))
    searching = (p < 1) | (((c * 7 + t * 2) % 1) < .05)
    letter = np.where(searching, (_logo_letter + int(t * 15) * 13) % RANDOM, _logo_letter)
    canvas.letters(at[:, 0], at[:, 1], c + 1, 13 - 3.5 * q[:, 0], rgb, letter)
    return int((p > 0).sum())


def draw_digits(canvas, t, bar, fire_color):
    """2027 burns with the same fire as the towers. Each digit has its own bell."""
    if t <= 14.2:
        return 0
    c = _digit_chance
    age = (t - 14.2 - (_dx / WIDTH) * .55 - c * .25) / .55
    p = ease_out(age)
    height = 1 - (_dy - 70) / 270
    heat = shapes.fire(np.clip(height, 0, 1) * .62, _dx / WIDTH * 5.4, t)
    ring = np.array([bell(bar, j, DIGIT_NOTES, 5.) for j in range(4)])[_digit] * (bar < 18.3)
    flash = 1 + 1.5 * np.exp(-np.clip(age - .9, 0, 9) * 5) * (age > .5)
    rgb = (fire_color(heat) * (.80 + .95 * ring)[:, None]
           * np.clip(age * 3, 0, 1)[:, None] * flash[:, None] * .95)
    searching = (age < 1.1) | ((c * 9 + t * 1.5) % 1 < .05)
    letter = np.where(searching, (_digit_letter + int(t * 15) * 17) % RANDOM, _digit_letter)
    canvas.letters(_dx + (1 - p) * (c - .5) * 420, _dy + DIGITS_TOP + (1 - p) * (260 + 200 * c),
                   c + 1, 0 * _dx + 14.5, rgb, letter)
    return len(_dx)


def sharpen_logo(picture, t):
    """Fades the clean logo in over the letters."""
    if t > 13.6:
        alpha = LOGO[..., 3:] * smooth(13.75, 14.35, t)
        area = picture[LOGO_TOP:LOGO_TOP + LOGO_HEIGHT]
        area[:] = area * (1 - alpha) + LOGO[..., :3] * alpha
