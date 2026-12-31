"""Berlin at night: every building is a dark shape and a list of small lights."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

W, H = 1080, 1180          # the picture above the code window
SHORE = 1000               # where the Spree begins
TIP, SPHERE, MAST = 400, 652, 540     # the TV Tower: antenna tip, sphere, x

WARM, WHITE, ICE = (1., .72, .36), (1., .93, .8), (.55, .74, 1.)
RED, GOLD, GREEN = (1., .16, .10), (1., .78, .34), (.45, .85, .68)
SS = 2


def splat(img, x, y, rgb):
    """Adds points of light with sub-pixel positions."""
    h, w = img.shape[:2]
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    ok = (x >= 0) & (x < w - 1.01) & (y >= 0) & (y < h - 1.01)
    x, y, rgb = x[ok], y[ok], np.broadcast_to(rgb, (len(ok), 3))[ok]
    if not len(x):
        return
    ix, iy = x.astype(np.int64), y.astype(np.int64)
    fx, fy = x - ix, y - iy
    at = np.concatenate([iy * w + ix, iy * w + ix + 1, (iy + 1) * w + ix, (iy + 1) * w + ix + 1])
    k = np.concatenate([(1 - fx) * (1 - fy), fx * (1 - fy), (1 - fx) * fy, fx * fy])
    for c in range(3):
        img[..., c] += np.bincount(at, k * np.tile(rgb[:, c], 4), w * h).reshape(h, w)


class City:
    def __init__(self):
        self.rng = np.random.default_rng(30)
        self.pic = Image.new("L", (W * SS, H * SS))
        self.pen = ImageDraw.Draw(self.pic)
        self.lights = []            # x, y, r, g, b, how much it blinks
        self.names = []

    # ------------------------------------------------------------- drawing
    def dot(self, x, y, c=WARM, k=1., blink=.15):
        self.lights.append((x, y, c[0] * k, c[1] * k, c[2] * k, blink))

    def line(self, a, b, c=WARM, k=.6, gap=5.):
        n = max(2, int(math.dist(a, b) / gap) + 1)
        for s in np.linspace(0, 1, n):
            self.dot(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, c, k)

    def path(self, pts, **kw):
        for a, b in zip(pts, pts[1:]):
            self.line(a, b, **kw)

    def arc(self, cx, cy, rx, ry, a, b, c=WARM, k=.6, gap=5.):
        n = max(4, int(abs(b - a) / 57.3 * (rx + ry) / 2 / gap))
        for s in np.radians(np.linspace(a, b, n)):
            self.dot(cx + rx * math.cos(s), cy - ry * math.sin(s), c, k)

    def shape(self, pts, tone=255):
        self.pen.polygon([(x * SS, y * SS) for x, y in pts], fill=tone)

    def box(self, x0, y0, x1, y1, tone=255):
        self.pen.rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], fill=tone)

    def oval(self, cx, cy, rx, ry, tone=255):
        self.pen.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=tone)

    # --------------------------------------------------------------- places
    def houses(self):
        """The flat old roofs of Berlin and a few towers of Potsdamer Platz."""
        x = -10
        while x < W:
            w = int(self.rng.integers(34, 74))
            h = int(self.rng.integers(44, 84))
            top = SHORE - h
            self.box(x, top, x + w, SHORE, 235)
            if self.rng.random() < .5:
                self.shape([(x, top), (x + 8, top - 13), (x + w - 8, top - 13), (x + w, top)], 235)
            for wy in np.arange(top + 10, SHORE - 10, 11):
                for wx in np.arange(x + 7, x + w - 4, 9):
                    if self.rng.random() < .36:
                        c = WARM if self.rng.random() < .8 else ICE
                        self.dot(wx, wy, c, self.rng.uniform(.16, .6), 1.)
            x += w + int(self.rng.integers(-3, 5))
        for x, w, h in ((417, 36, 152), (456, 26, 118), (806, 32, 140), (842, 24, 172)):
            top = SHORE - h
            self.box(x, top, x + w, SHORE, 240)
            self.path([(x, SHORE - 60), (x, top), (x + w, top), (x + w, SHORE - 60)], c=ICE, k=.24, gap=6)
            for wy in np.arange(top + 9, SHORE - 60, 9):
                for wx in np.arange(x + 6, x + w - 3, 7):
                    if self.rng.random() < .42:
                        self.dot(wx, wy, WARM if self.rng.random() < .6 else ICE, self.rng.uniform(.2, .7), 1.)

    def tv_tower(self):
        x, c = MAST, WHITE
        self.shape([(x - 17, SHORE), (x - 9, 940), (x - 7, SPHERE), (x + 7, SPHERE), (x + 9, 940), (x + 17, SHORE)])
        self.oval(x, SPHERE, 37, 36)
        self.box(x - 7, SPHERE - 64, x + 7, SPHERE - 30)
        self.box(x - 3.5, 480, x + 3.5, SPHERE - 60)
        self.box(x - 1.6, TIP, x + 1.6, 482)
        for s in (-1, 1):
            self.path([(x + s * 17, SHORE), (x + s * 9, 940), (x + s * 7, SPHERE + 38)], c=ICE, k=.42, gap=5)
        for y, k in ((SPHERE - 3, 1.2), (SPHERE + 7, 1.), (SPHERE + 16, .5)):   # the two floors of the sphere
            r = 37 * math.sqrt(max(0, 1 - ((y - SPHERE) / 37) ** 2))
            for q in np.linspace(-math.pi / 2 + .15, math.pi / 2 - .15, 15):
                self.dot(x + r * math.sin(q), y, WARM, k, .3)
        for lat in (-58, -38, -20, 35, 55):                                     # its steel tiles
            r, y = 37 * math.cos(math.radians(lat)), SPHERE + 37 * math.sin(math.radians(lat))
            for q in np.linspace(-1.4, 1.4, 11):
                self.dot(x + r * math.sin(q), y, ICE, .36, .6)
        self.arc(x, SPHERE, 37, 36, 0, 360, ICE, .4, 5)
        for y in (SPHERE - 40, SPHERE - 50, SPHERE - 60):
            self.line((x - 7, y), (x + 7, y), c=c, k=.4, gap=4)
        for i, y in enumerate(range(TIP + 4, SPHERE - 64, 6)):                  # red and white antenna
            col = RED if (i // 5) % 2 == 0 else c
            half = 1.2 if y < 482 else 3.4
            self.dot(x - half, y, col, .5)
            self.dot(x + half, y, col, .5)
        for y in (TIP, 482, SPHERE - 66, SPHERE + 40):
            for dx in (-6, 0, 6) if y != TIP else (0,):
                self.dot(x + dx, y, RED, 1.7)

    def brandenburg_gate(self):
        x0, x1, base, top = 58, 318, SHORE - 4, 876
        gap = (x1 - x0 - 24) / 5
        self.box(x0 - 6, top, x1 + 6, top + 34)                      # entablature
        self.box(x0 + 26, top - 18, x1 - 26, top)                    # attic
        self.box(x0 - 10, base - 6, x1 + 10, SHORE)
        for y, a, b, k in ((top, x0 - 6, x1 + 6, .8), (top + 13, x0 - 6, x1 + 6, .45),
                           (top + 34, x0 - 6, x1 + 6, .9), (top - 18, x0 + 26, x1 - 26, .75),
                           (base - 4, x0 - 10, x1 + 10, .6)):
            self.line((a, y), (b, y), c=GOLD, k=k, gap=5)
        for i in range(6):                                           # six columns, five passages
            cx = x0 + 12 + i * gap
            self.box(cx - 8, top + 34, cx + 8, base)
            for dx, k in ((-7, .8), (0, .42), (7, .8)):
                self.line((cx + dx, top + 40), (cx + dx, base - 8), c=GOLD, k=k, gap=5)
            self.line((cx - 10, top + 38), (cx + 10, top + 38), c=WHITE, k=.7, gap=4)
        for i in range(5):
            cx = x0 + 12 + (i + .5) * gap
            for y in range(top + 44, base - 6, 9):                   # warm light inside
                self.dot(cx + self.rng.uniform(-8, 8), y, WARM, .22, .4)
        m = (x0 + x1) / 2                                            # Quadriga
        self.box(m - 38, top - 27, m + 38, top - 18)
        for i in range(4):
            hx = m - 30 + i * 17
            self.shape([(hx - 6, top - 27), (hx - 5, top - 42), (hx + 1, top - 45), (hx + 4, top - 56),
                        (hx + 9, top - 52), (hx + 6, top - 40), (hx + 6, top - 27)])
            self.path([(hx - 5, top - 28), (hx - 4, top - 41), (hx + 2, top - 45), (hx + 5, top - 55), (hx + 9, top - 51)],
                      c=GREEN, k=.75, gap=3.6)
            self.line((hx + 5, top - 40), (hx + 6, top - 28), c=GREEN, k=.6, gap=4)
        self.shape([(m - 5, top - 27), (m - 4, top - 66), (m + 4, top - 66), (m + 6, top - 27)])
        self.path([(m - 5, top - 30), (m - 4, top - 62), (m, top - 70), (m + 4, top - 62), (m + 6, top - 30)], c=GREEN, k=.7, gap=4)
        self.line((m + 9, top - 34), (m + 9, top - 88), c=GOLD, k=.8, gap=4)
        self.arc(m + 9, top - 94, 6, 6, 0, 360, GOLD, .9, 3.4)
        self.line((m - 7, top - 60), (m - 20, top - 72), c=GREEN, k=.6, gap=4)
        self.line((m + 14, top - 60), (m + 24, top - 72), c=GREEN, k=.5, gap=4)

    def victory_column(self):
        x, top = 372, 846
        self.box(x - 20, 976, x + 20, SHORE)
        self.box(x - 14, 958, x + 14, 976)
        self.box(x - 6, top, x + 6, 960)
        for s in (-1, 1):
            self.line((x + s * 6, top), (x + s * 6, 958), c=WARM, k=.6)
            self.line((x + s * 14, 958), (x + s * 14, 976), c=WARM, k=.6)
        for y in (top, 884, 922, 958, 976):
            self.line((x - (9 if y < 950 else 16), y), (x + (9 if y < 950 else 16), y), c=GOLD, k=.8, gap=4)
        self.path([(x - 3, top - 4), (x - 1, top - 24), (x + 3, top - 30)], c=GOLD, k=1.2, gap=3)  # Victoria
        self.path([(x - 2, top - 20), (x - 16, top - 34), (x - 8, top - 14)], c=GOLD, k=1., gap=3)
        self.path([(x + 3, top - 20), (x + 14, top - 34)], c=GOLD, k=1., gap=3)

    def cathedral(self):
        m, roof = 700, 912
        self.box(m - 96, roof, m + 96, SHORE)
        self.line((m - 96, roof), (m + 96, roof), c=WARM, k=.7)
        self.line((m - 96, 950), (m + 96, 950), c=WARM, k=.35, gap=6)
        for s in (-1, 1):
            self.line((m + s * 96, roof), (m + s * 96, SHORE - 4), c=WARM, k=.5)
            x = m + s * 76                                           # side towers
            self.box(x - 17, 868, x + 17, roof)
            self.oval(x, 868, 17, 22)
            self.box(x - 4, 836, x + 4, 850)
            self.path([(x - 17, roof), (x - 17, 868), (x + 17, 868), (x + 17, roof)], c=WARM, k=.55)
            self.arc(x, 868, 17, 22, 0, 180, GREEN, .8, 4)
            self.arc(x, 868, 7, 22, 0, 180, GREEN, .4, 5)
            self.line((x, 844), (x, 828), c=GOLD, k=.9, gap=4)
        self.box(m - 44, 856, m + 44, roof)                          # drum and great dome
        self.oval(m, 856, 46, 56)
        self.box(m - 9, 782, m + 9, 804)
        self.oval(m, 782, 9, 10)
        for y, k in ((856, .9), (864, .5), (roof - 8, .5)):
            self.line((m - 46, y), (m + 46, y), c=WARM, k=k)
        for x in np.linspace(m - 38, m + 38, 9):
            self.line((x, 870), (x, 900), c=WARM, k=.5, gap=6)
        for rx, k in ((46, .95), (31, .55), (14, .5)):
            self.arc(m, 856, rx, 56, 0, 180, GREEN, k, 4.4)
        self.path([(m - 9, 804), (m - 9, 782)], c=WARM, k=.8)
        self.path([(m + 9, 804), (m + 9, 782)], c=WARM, k=.8)
        self.arc(m, 782, 9, 10, 0, 180, GREEN, .8, 3.5)
        self.line((m, 770), (m, 746), c=GOLD, k=1.2, gap=4)
        self.line((m - 6, 760), (m + 6, 760), c=GOLD, k=1.2, gap=4)
        self.arc(m, 966, 19, 28, 0, 180, WHITE, .9, 4)               # portal
        for dx in (-19, 19):
            self.line((m + dx, 966), (m + dx, SHORE - 5), c=WHITE, k=.8)
        for x in (-78, -58, -38, 38, 58, 78):
            self.arc(m + x, 934, 5, 8, 0, 180, WARM, .7, 3.5)
            self.line((m + x, 938), (m + x, 946), c=WARM, k=.7, gap=4)
            self.line((m + x, 962), (m + x, 986), c=WARM, k=.45, gap=6)

    def reichstag(self):
        x0, x1, top = 878, 1066, 916
        m = (x0 + x1) / 2
        self.box(x0, top, x1, SHORE)
        self.line((x0, top), (x1, top), c=WARM, k=.8)
        self.line((x0, top + 12), (x1, top + 12), c=WARM, k=.35, gap=7)
        for x in (x0, x0 + 26, x1 - 26, x1):
            self.line((x, top - (16 if x in (x0, x1) else 16)), (x, SHORE - 5), c=WARM, k=.6)
        for a, b in ((x0, x0 + 26), (x1 - 26, x1)):                  # corner towers
            self.box(a, top - 16, b, top)
            self.line((a, top - 16), (b, top - 16), c=WARM, k=.8)
            fx = (a + b) / 2
            self.line((fx, top - 18), (fx, top - 44), c=WHITE, k=.4, gap=4)
        for x in np.linspace(m - 25, m + 25, 6):                     # portico
            self.line((x, top + 26), (x, SHORE - 6), c=WHITE, k=.75)
        self.path([(m - 32, top + 22), (m, top + 6), (m + 32, top + 22), (m - 32, top + 22)], c=WHITE, k=.85, gap=4)
        for x in (x0 + 38, x0 + 52, x1 - 52, x1 - 38):
            for y in (top + 30, top + 44, top + 62):
                self.line((x, y), (x, y + 8), c=WARM, k=.6, gap=4)
        self.oval(m, top - 2, 35, 45, 150)                           # glass dome
        for rx, k in ((35, 1.), (22, .5), (8, .5)):
            self.arc(m, top - 2, rx, 45, 0, 180, ICE, k, 4)
        for lat in (18, 38, 58):
            r, y = 35 * math.cos(math.radians(lat)), top - 2 - 45 * math.sin(math.radians(lat))
            self.line((m - r, y), (m + r, y), c=ICE, k=.5, gap=5)

    def shore(self):
        self.box(0, SHORE - 5, W, SHORE)
        for x in range(6, W, 24):
            self.dot(x, SHORE - 5, WARM, 1.0, .1)
        for x in range(0, W, 5):
            self.dot(x, SHORE - 1, ICE, .16)

    def finish(self):
        shape = np.asarray(self.pic.resize((W, H), Image.LANCZOS), np.float32) / 255
        data = np.array(self.lights, np.float32)
        still, blink = np.zeros((H, W, 3), np.float32), data[data[:, 5] >= 1]
        rest = data[data[:, 5] < 1]
        splat(still, rest[:, 0], rest[:, 1], rest[:, 2:5] * 1.5)
        still = cv2.GaussianBlur(still, (0, 0), .75) * 2.3
        edge = np.clip(shape - np.roll(shape, 2, 0), 0, 1) + .5 * np.clip(shape - cv2.GaussianBlur(shape, (0, 0), 2.5), 0, 1)
        return shape, still, blink, edge[..., None].astype(np.float32)


PLACES = {"TV Tower": City.tv_tower, "Brandenburg Gate": City.brandenburg_gate,
          "Cathedral": City.cathedral, "Reichstag": City.reichstag}


def build(names):
    city = City()
    city.houses()
    city.victory_column()
    for name in names:
        PLACES[name](city)
    city.shore()
    return city.finish()
