"""The street, the houses and the room. Things that do not move by themselves."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from camera import FLOOR
from config import SANS_BOLD, color, rng
from renderer import INDEX, RANDOM

ROOM_WINDOW = (-1.75, 1.75, FLOOR + .80, FLOOR + 2.75)      # left, right, bottom, top
DESK = FLOOR + .73
MONITOR = dict(x=.40, y=FLOOR + 1.09, z=-.72, w=1.12, h=.60)
SCREEN = dict(x=7.4, y=6.6, w=46, h=34, step=.165)          # the countdown on the wall


class Set:
    """A named group of letters: points, colors, sizes."""

    def __init__(self):
        self.parts = []

    def add(self, points, rgb, size, solid=True, extra=0.):
        points = np.asarray(points, np.float32).reshape(-1, 3)
        n = len(points)
        self.parts.append((points, np.broadcast_to(np.asarray(rgb, np.float32).reshape(-1, 3), (n, 3)),
                           np.broadcast_to(np.float32(size), (n,)), np.full(n, solid, np.int32),
                           np.broadcast_to(np.float32(extra), (n,))))

    def finish(self):
        self.points, self.rgb, self.size, self.solid, self.extra = (
            np.concatenate([p[i] for p in self.parts]) for i in range(5))
        n = len(self.points)
        self.letter = rng.integers(0, RANDOM, n).astype(np.int32)
        self.chance = rng.random(n).astype(np.float32)
        return self


def plane(a, b, step_a, step_b):
    """A grid between two ranges."""
    u, v = np.meshgrid(np.arange(a[0], a[1] + 1e-6, step_a), np.arange(b[0], b[1] + 1e-6, step_b))
    return u.ravel(), v.ravel()


def raster(text, columns, rows, size):
    """Text as a grid of dots, for the big screens."""
    im = Image.new("L", (columns * 4, rows * 4))
    ImageDraw.Draw(im).text((columns * 2, rows * 2), text, 255,
                            font=ImageFont.truetype(SANS_BOLD, size * 4), anchor="mm")
    return np.asarray(im.resize((columns, rows), Image.BOX), np.float32) / 255


# -------------------------------------------------------------------- street

def _wall(to_world, width, height, lit_share, skip=None, hole=None, floor=2.9, cell=2.1):
    """A house front with windows. to_world(u, y) gives 3D points."""
    for y in np.arange(floor, height, floor):
        u = np.arange(-width / 2, width / 2, .24)
        u = u[~hole(u, y)] if hole else u
        street.add(to_world(u, 0 * u + y), color(.10, .15, .25), .22)
    for x in np.arange(-width / 2, width / 2 + .01, cell):
        y = np.arange(0, height, .28)
        y = y[~hole(x, y)] if hole else y
        street.add(to_world(0 * y + x, y), color(.08, .12, .21), .22)
    for y in np.arange(floor, height - 1, floor):
        for x in np.arange(-width / 2, width / 2 - .1, cell):
            if skip and skip(x + cell / 2, y + floor / 2):
                continue
            u, v = plane((x + .45, x + cell - .40), (y + .75, y + 2.35), .20, .23)
            warm = color(1.25, .78, .34) * rng.uniform(.45, 1.) if rng.random() < lit_share else color(.045, .075, .14)
            street.add(to_world(u, v), warm, .22)


street = Set()
_wall(lambda u, y: np.stack([u, y, 0 * u], -1), 17, 17.4, .0,
      lambda x, y: (abs(x) < 4.4 and 2.9 < y < 10) or (abs(x) < 2.3 and 10 < y < 13.6),
      lambda x, y: (np.abs(x) < 1.9) & (np.abs(y - 12.4) < 1.15) | (np.abs(x) < 3.9) & (np.abs(y - 6.6) < 2.9))
for _side in (-1, 1):
    _wall(lambda u, y: np.stack([0 * u + 8.5 * _side, y, u + 17], -1), 34, 14.5 + 2.9 * (_side > 0), .42)
_x, _z = rng.uniform(-8.5, 8.5, 52000), rng.uniform(0, 28, 52000)
street.add(np.stack([_x, .03 * np.sin(_x * 3) * np.cos(_z * 2), _z], -1), color(.062, .085, .145), .085, False, 1)
for _x0 in (-8.4, 8.4):                                       # snow on the ledges
    _z = np.arange(0, 34, .15)
    street.add(np.stack([0 * _z + _x0 * .985, 0 * _z + 3.05, _z], -1), color(.4, .48, .6), .16)
street.finish()

bulbs = Set()                                                 # strings of lights over the street
for _z0 in (12.0, 17.0):
    _u = np.linspace(-1, 1, 60)
    for _k in range(5):
        bulbs.add(np.stack([_u * 8.4, 9.2 - 1.1 * (1 - _u ** 2) + rng.normal(size=60) * .05,
                            _z0 + rng.normal(size=60) * .05], -1),
                  color(1.5, .95, .42) if _k else color(2.2, 1.5, .7), .17, False, np.arange(60))
bulbs.finish()

screen = Set()                                                # the countdown on the wall
_c, _r = np.meshgrid(np.arange(SCREEN["w"]), np.arange(SCREEN["h"]))
_px = (_c - SCREEN["w"] / 2 + .5) * SCREEN["step"]
_py = SCREEN["y"] - (_r - SCREEN["h"] / 2 + .5) * SCREEN["step"]
screen.add(np.stack([_px, _py, 0 * _px + .15], -1), color(1, 1, 1), .20)
screen.finish()

facade_window = Set()                                         # frame of the only busy window
_l, _r2, _b, _t = ROOM_WINDOW
for _y in (_b, _t):
    _u = np.arange(_l, _r2, .055)
    facade_window.add(np.stack([_u, 0 * _u + _y, 0 * _u], -1), color(.45, .55, .72), .075)
for _xx in (_l, _r2, -.6, .6):
    _v = np.arange(_b, _t, .055)
    if abs(_xx) > 1:
        facade_window.add(np.stack([0 * _v + _xx, _v, 0 * _v], -1), color(.45, .55, .72), .075)
_u, _k = np.meshgrid(np.arange(_l - .1, _r2 + .1, .05), np.arange(3))
facade_window.add(np.stack([_u, 0 * _u + _b + .03, .05 + _k * .06], -1), color(.55, .65, .8), .07)
facade_window.finish()

# ---------------------------------------------------- the city behind the window

skyline = Set()
for _i in range(34):
    _x0, _z0 = rng.uniform(-85, 85), rng.uniform(62, 140)
    if abs(_x0 + 13) < 13 and _z0 < 90:
        continue
    _w, _h = rng.uniform(8, 15), rng.uniform(12, 34) + (_z0 - 62) * .12
    _u, _v = plane((-_w / 2, _w / 2), (0, _h), .95, 1.15)
    _lit = rng.random(len(_u)) < .20
    skyline.add(np.stack([_x0 + _u, _v, 0 * _u + _z0], -1),
                np.where(_lit[:, None], color(1.0, .66, .32) * rng.uniform(.5, 1.2, (len(_u), 1)), color(.05, .08, .15)), .85)
_u, _v = plane((-9, 9), (0, 41), .75, .9)
skyline.add(np.stack([-13 + _u, _v, 0 * _u + 76], -1), color(.06, .10, .19), .8)
skyline.finish()

TOWER = dict(x=-13., y=32., z=75.4, w=26, h=22, step=.62)     # a second countdown, seen from the room
tower = Set()
_c, _r = np.meshgrid(np.arange(TOWER["w"]), np.arange(TOWER["h"]))
tower.add(np.stack([TOWER["x"] - (_c - TOWER["w"] / 2 + .5) * TOWER["step"],
                    TOWER["y"] - (_r - TOWER["h"] / 2 + .5) * TOWER["step"], 0 * _c + TOWER["z"]], -1),
          color(1, 1, 1), .72)
tower.finish()

# ---------------------------------------------------------------------- room

room = Set()                                                  # extra: how much monitor light it gets
_wood = color(.34, .22, .14)
_u, _v = plane((-1.25, 1.25), (-1.56, -.42), .042, .042)
room.add(np.stack([_u, 0 * _u + DESK, _v], -1), _wood, .062, True, np.exp(-((_v + 1.0) / .35) ** 2 - (_u / .7) ** 2))
_u, _v = plane((-1.25, 1.25), (DESK - .05, DESK), .042, .042)
room.add(np.stack([_u, _v, 0 * _u - 1.56], -1), _wood * 1.3, .055)
for _xx in (-1.15, 1.15):
    for _zz in (-1.5, -.5):
        _y = np.arange(FLOOR, DESK, .04)
        room.add(np.stack([0 * _y + _xx, _y, 0 * _y + _zz], -1), color(.2, .25, .33), .055)
_u, _v = plane((-2.7, 2.7), (-5.5, 0), .13, .13)              # floor, ceiling and walls
room.add(np.stack([_u, 0 * _u + FLOOR + 3.0, _v], -1), color(.035, .045, .07), .12)
room.add(np.stack([_u, 0 * _u + FLOOR, _v], -1), color(.10, .09, .10), .10)
for _xx in (-2.7, 2.7):
    _u, _v = plane((-5.5, 0), (FLOOR, FLOOR + 3.0), .13, .13)
    room.add(np.stack([0 * _u + _xx, _v, _u], -1), color(.055, .07, .11), .10)
_u, _v = plane((-2.7, 2.7), (FLOOR, FLOOR + 3.0), .085, .085)
_out = (_u < _l) | (_u > _r2) | (_v < _b) | (_v > _t)
room.add(np.stack([_u, _v, 0 * _u - .06], -1)[_out], color(.055, .07, .11), .085)
for _yy, _zz in ((_b, -.10), (_t, -.10)):
    _u = np.arange(_l, _r2, .04)
    room.add(np.stack([_u, 0 * _u + _yy, 0 * _u + _zz], -1), color(.40, .48, .62), .058)
for _xx in (_l, _r2):
    _v = np.arange(_b, _t, .04)
    room.add(np.stack([0 * _v + _xx, _v, 0 * _v - .10], -1), color(.40, .48, .62), .058)

_m = MONITOR                                                  # frame, stand and back of the monitor
for _sy in (-1, 1):
    _u = np.arange(-_m["w"] / 2 - .02, _m["w"] / 2 + .02, .016)
    room.add(np.stack([_u + _m["x"], 0 * _u + _m["y"] + _sy * (_m["h"] / 2 + .02), 0 * _u + _m["z"]], -1), color(.3, .36, .46), .026)
for _sx in (-1, 1):
    _v = np.arange(_m["y"] - _m["h"] / 2, _m["y"] + _m["h"] / 2, .016)
    room.add(np.stack([0 * _v + _m["x"] + _sx * (_m["w"] / 2 + .02), _v, 0 * _v + _m["z"]], -1), color(.3, .36, .46), .026)
_u, _v = plane((-.05, .05), (DESK, _m["y"] - _m["h"] / 2), .02, .02)
room.add(np.stack([_u + _m["x"], _v, 0 * _u + _m["z"] + .04], -1), color(.22, .27, .35), .032)
_u, _v = plane((-_m["w"] / 2, _m["w"] / 2), (_m["y"] - _m["h"] / 2, _m["y"] + _m["h"] / 2), .036, .036)
room.add(np.stack([_u + _m["x"], _v, 0 * _u + _m["z"] + .05], -1), color(.030, .042, .065), .052)

_a = np.arange(26) * 2 * np.pi / 26                           # mug
for _y in np.arange(0, .10, .013):
    room.add(np.stack([.62 + .042 * np.cos(_a), 0 * _a + DESK + .01 + _y, -1.12 + .042 * np.sin(_a)], -1),
             color(.75, .30, .22), .021)
for _s, _c0 in ((-1, 0), (1, 0)):                             # chair
    _y = np.arange(FLOOR + .42, FLOOR + .80, .035)
    room.add(np.stack([0 * _y + _s * .23 - .20, _y, 0 * _y - 2.22 - (_y - FLOOR) * .06], -1), color(.22, .27, .36), .05)
_u, _v = plane((-.43, .03), (FLOOR + .60, FLOOR + .80), .036, .036)
room.add(np.stack([_u, _v, 0 * _u - 2.26], -1), color(.13, .16, .23), .052)
_y = np.arange(FLOOR + .08, FLOOR + .42, .03)
room.add(np.stack([0 * _y - .20, _y, 0 * _y - 1.98], -1), color(.3, .35, .45), .05)
for _k in range(5):
    _r3 = np.arange(0, .30, .03)
    room.add(np.stack([_r3 * np.cos(_k * 1.2566) - .20, 0 * _r3 + FLOOR + .07, -1.98 + _r3 * np.sin(_k * 1.2566)], -1),
             color(.3, .35, .45), .045)
_u, _v = plane((-2.7, 2.7), (FLOOR, FLOOR + 3.0), .10, .10)     # back wall with a bookshelf
_warm = np.exp(-((_u + 1.5) ** 2 + (_v - FLOOR - 2.1) ** 2) / 4.5)[:, None]
_shelf = (abs(_u - 1.0) < 1.1) & (((_v - FLOOR) % .5) > .12) & (_v < FLOOR + 2.4)
_books = np.float32([[.9, .3, .25], [.3, .5, .9], [.9, .7, .3], [.35, .7, .5]])[(np.floor(_u * 9.7) % 4).astype(int)]
room.add(np.stack([_u, _v, 0 * _u - 5.5], -1),
         np.where(_shelf[:, None], _books * .32, color(.62, .38, .19) * (.25 + .9 * _warm)), .10)
for _k in range(3):                                           # desk lamp
    _y = np.linspace(0, .42, 30)
    room.add(np.stack([.98 + 0 * _y + _k * .008, DESK + _y, 0 * _y - .80], -1), color(.35, .4, .5), .02)
_a, _y = plane((0, 6.2), (0, .12), .22, .018)
room.add(np.stack([.98 + (.035 + .4 * (.12 - _y)) * np.cos(_a), DESK + .42 + _y, -.80 + (.035 + .4 * (.12 - _y)) * np.sin(_a)], -1),
         color(1.7, 1.05, .48), .026)
room.finish()

tree = Set()                                                  # a very small tree on the desk
_n = 1100
_h = 1 - np.sqrt(rng.random(_n))
_a = rng.random(_n) * 6.283
_rad = .10 * (1 - _h) * (1 - .3 * ((_h * 5) % 1))
tree.add(np.stack([-.86 + _rad * np.cos(_a), DESK + .03 + .30 * _h, -.86 + _rad * np.sin(_a)], -1),
         color(.06, .30, .19), .017, True, -1)
_h = np.linspace(.03, .95, 34)
_a = _h * 30
_rad = .105 * (1 - _h)
tree.add(np.stack([-.86 + _rad * np.cos(_a), DESK + .03 + .30 * _h, -.86 + _rad * np.sin(_a)], -1),
         np.float32([[2, .4, .25], [2, 1.4, .4], [.5, 1.3, 2.2]])[np.arange(34) % 3], .024, False, np.arange(34) % 3)
tree.finish()

KEYS = dict(columns=15, rows=5, step=.0215, x=-.37, z=-1.45)
keyboard = Set()                                              # extra: number of the key
_c, _r = np.meshgrid(np.arange(KEYS["columns"]), np.arange(KEYS["rows"]))
keyboard.add(np.stack([KEYS["x"] + .32 - _c * KEYS["step"], 0 * _c + DESK + .022, KEYS["z"] + .043 - _r * KEYS["step"]], -1),
             color(.30, .62, 1.0), .020, True, (_r * KEYS["columns"] + _c).ravel())
keyboard.finish()


# --------------------------------------------------------------- the terminal

ROWS, COLUMNS = 15, 38
_line = MONITOR["h"] / (ROWS + 1)
_step = MONITOR["w"] / (COLUMNS + 2)


def terminal(lines):
    """Turns text into letters that sit on the monitor. lines: (text, color)"""
    points, rgb, letter = [], [], []
    for row, (text, code) in enumerate(lines[-ROWS:]):
        for column, c in enumerate(text[:COLUMNS]):
            if c in INDEX:
                points.append((MONITOR["x"] + MONITOR["w"] / 2 - (column + 1.2) * _step,
                               MONITOR["y"] + MONITOR["h"] / 2 - (row + 1) * _line, MONITOR["z"] - .012))
                rgb.append(code)
                letter.append(INDEX[c])
    return (np.float32(points).reshape(-1, 3), np.float32(rgb).reshape(-1, 3), np.int32(letter),
            np.full(len(points), _line * 1.0, np.float32))
