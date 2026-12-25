"""Shared settings and small math helpers."""
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"

WIDTH, HEIGHT = 1080, 1920
FPS = 30
FRAMES = 600                      # 20 seconds

MONO = str(FONTS / "JetBrainsMono-Regular.ttf")
MONO_BOLD = str(FONTS / "JetBrainsMono-Bold.ttf")
SANS = str(FONTS / "SpaceGrotesk-Medium.ttf")
SANS_BOLD = str(FONTS / "SpaceGrotesk-Bold.ttf")

WHITE, BLUE = "#F4F7FA", "#8CB5E1"

# One generator for the whole film: the same seed always gives the same video.
rng = np.random.default_rng(24)


def smooth(a, b, x):
    """0 before a, 1 after b, a smooth curve in between."""
    p = np.clip((x - a) / (b - a), 0, 1)
    return p * p * (3 - 2 * p)


def ease_out(p):
    return 1 - (1 - np.clip(p, 0, 1)) ** 3


def color(*values):
    return np.float32(values)


def hex_color(code):
    return np.float32([int(code[i:i + 2], 16) for i in (1, 3, 5)]) / 255
