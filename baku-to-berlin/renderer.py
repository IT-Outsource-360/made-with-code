"""Letters in, light out: the glyph atlas, the C renderer and the glow."""
import ctypes
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from config import HEIGHT, HERE, MONO_BOLD, WIDTH, color

LETTERS = ("01{}[]()<>=+*/;:#$%&@!?abcdefghijklmnopqrstuvwxyz"
           "ABCDEFGHIKLMNOPRSTUXYZ23456789.~-_|^əğş")
INDEX = {c: i for i, c in enumerate(LETTERS)}
RANDOM = len(LETTERS) - 8         # the last ones are only used on purpose
MIN_SIZE, MAX_SIZE = 6, 44        # letter height in pixels
CELL = 3                          # one depth cell covers 3 x 3 pixels
NO_DEPTH, WRITE_AND_TEST, TEST_ONLY = 0, 1, 2


def f32(a):
    return np.ascontiguousarray(a, np.float32)


def i32(a):
    return np.ascontiguousarray(a, np.int32)


def _build_atlas():
    """Every letter, drawn once in every size."""
    data, offsets, widths, heights, total = [], [], [], [], 0
    for h in range(MIN_SIZE, MAX_SIZE + 1):
        font = ImageFont.truetype(MONO_BOLD, h * 4)
        w = max(4, round(h * .62))
        for c in LETTERS:
            big = Image.new("L", (w * 4, h * 4))
            ImageDraw.Draw(big).text((w * 2, h * 2), c, 255, font=font, anchor="mm")
            small = big.resize((w, h), Image.BOX)
            data.append((np.asarray(small, np.float32) / 255).ravel())
        offsets.append(total)
        widths.append(w)
        heights.append(h)
        total += w * h * len(LETTERS)
    return f32(np.concatenate(data)), i32(offsets), i32(widths), i32(heights)


def _load_library():
    """Compiles glyphs.c on the first run."""
    source, library = HERE / "glyphs.c", HERE / "glyphs.so"
    if not library.exists() or library.stat().st_mtime < source.stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", "-shared",
                        "-fPIC", str(source), "-o", str(library), "-lm"], check=True)
    lib = ctypes.CDLL(str(library))
    floats = np.ctypeslib.ndpointer(np.float32, flags="C")
    ints = np.ctypeslib.ndpointer(np.int32, flags="C")
    number = ctypes.c_int
    lib.draw_letters.argtypes = ([floats] * 2 + [number] * 4 + [floats] * 5 + [ints] * 2
                                 + [floats] + [ints] * 3 + [number] * 3)
    lib.draw_letters.restype = None
    return lib


ATLAS = _build_atlas()
LIB = _load_library()


class Canvas:
    """A floating point picture that can become brighter than white."""

    def __init__(self):
        self.image = np.zeros((HEIGHT, WIDTH, 3), np.float32)
        self.depth = np.full((WIDTH // CELL + 1) * (HEIGHT // CELL + 1), 1e9, np.float32)

    def letters(self, x, y, distance, size, rgb, letter, solid=None, mode=NO_DEPTH):
        n = len(x)
        solid = np.zeros(n, np.int32) if solid is None else solid
        LIB.draw_letters(self.image, self.depth, WIDTH, HEIGHT, CELL, n,
                         f32(x), f32(y), f32(distance), f32(size), f32(rgb),
                         i32(letter), i32(solid), *ATLAS, MIN_SIZE, MAX_SIZE, mode)

    def develop(self):
        """Adds the glow and the night sky, then maps light to screen colors."""
        small = cv2.resize(self.image, (WIDTH // 4, HEIGHT // 4), interpolation=cv2.INTER_AREA)
        small = np.minimum(small, 1.6)
        glow = (cv2.GaussianBlur(small, (0, 0), 2.5) * .34
                + cv2.GaussianBlur(small, (0, 0), 10) * .30
                + cv2.GaussianBlur(small, (0, 0), 34) * .30)
        light = self.image + cv2.resize(glow, (WIDTH, HEIGHT), interpolation=cv2.INTER_LINEAR)
        f = (NIGHT + light) * VIGNETTE
        f = (f * (2.2 * f + .05)) / (f * (2.05 * f + .6) + .12)
        return np.clip(f, 0, 1) ** (1 / 1.32)


_v = np.linspace(0, 1, HEIGHT, dtype=np.float32)[:, None]
NIGHT = np.zeros((HEIGHT, WIDTH, 3), np.float32)
NIGHT[:] = (color(.010, .018, .040) * (1 - _v) + color(.022, .050, .100) * _v)[:, None]
_x = np.linspace(-1, 1, WIDTH, dtype=np.float32)[None]
_y = np.linspace(-1, 1, HEIGHT, dtype=np.float32)[:, None]
VIGNETTE = (1 - .38 * np.clip(_x ** 2 * .55 + _y ** 2 * .6, 0, 1))[..., None]
