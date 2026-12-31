"""The night in Berlin: fireworks, sparks that turn into letters, the river and the code window."""
import io
import math
import os
import re
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import cairosvg
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import skyline
from skyline import GOLD, H, ICE, MAST, SHORE, SPHERE, TIP, W, WHITE, splat

cv2.setNumThreads(1)                   # every frame has its own process
HERE = Path(__file__).parent
OUTPUT = HERE / "output"
HEIGHT, FPS = 1920, 60
MIDNIGHT, BEAT = 3.0, .34
LOCK = MIDNIGHT + 16 * BEAT            # 8.44 s: 2027 stands, the second phrase of the music begins
END = 10.5                             # the code window becomes the logo
FONT = str(HERE / "fonts/OleoScript-Bold.ttf")
WORDS = str(HERE / "fonts/LobsterTwo-BoldItalic.ttf")
MONO, MONO_BOLD = (str(HERE / f"fonts/JetBrainsMono-{k}.ttf") for k in ("Regular", "Bold"))
SANS = str(HERE / "fonts/SpaceGrotesk-Medium.ttf")


def smooth(a, b, x):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


class Shell:
    """One firework. Every star is a point on a sphere, slowed by air and pulled by gravity."""

    def __init__(self, at, x, y, radius, color, stars, life=1.5, tail=.2, power=1., fall=60., tint=None, seed=0):
        self.at, self.x, self.y, self.radius, self.life = at, x, y, radius, life
        self.color, self.tint, self.tail, self.power, self.fall = np.float32(color), np.float32(tint or color), tail, power, fall
        r = np.random.default_rng(seed + int(at * 1000) + int(x))
        z, a = r.uniform(-1, 1, stars), r.uniform(0, 2 * math.pi, stars)
        ring = np.sqrt(1 - z * z)
        self.dir = np.stack([ring * np.cos(a), ring * np.sin(a)], 1).astype(np.float32)
        self.speed = r.uniform(.90, 1.03, stars).astype(np.float32)
        self.chance = r.random(stars).astype(np.float32)

    def place(self, age):
        k = (1 - np.exp(-3.3 * age)) * self.radius * self.speed
        return self.x + self.dir[:, 0] * k, self.y + self.dir[:, 1] * k + self.fall * age ** 2

    def draw(self, img, t):
        age = t - self.at
        if not 0 <= age < self.life:
            return
        n = 40 if age < .7 else 22                              # fast stars need closer points
        fade = (1 - age / self.life) ** 1.0
        flicker = np.where(age > self.life * .5, .35 + 1.3 * ((self.chance * 17 + t * 9 * (1 + self.chance)) % 1 > .55), 1)
        hot = math.exp(-age * 5.5)
        base = (self.color * (1 - hot) + np.float32([1, .95, .85]) * hot * 1.5)
        if age > self.life * .45:
            base = base + (self.tint - self.color) * smooth(self.life * .45, self.life * .8, age)
        for i in range(n):
            back = age - self.tail * i / n
            if back < 0:
                break
            x, y = self.place(back)
            k = self.power * fade * flicker * (1 - i / n) ** 1.3 * (2.4 if i == 0 else .85 * 22 / n)
            splat(img, x, y, base * k[:, None])
            if i < 3:                                               # a round head
                for dx, dy in ((1.2, 0), (0, 1.2), (-1.2, 0), (0, -1.2)):
                    splat(img, x + dx, y + dy, base * k[:, None] * .55)

    @staticmethod
    def midnight(stars=520):
        b = lambda n: MIDNIGHT + n * BEAT
        white, red, green = (1., .86, .62), (1., .20, .16), (.30, 1., .55)
        yield Shell(MIDNIGHT, MAST, TIP, 510, white, stars, 2.5, .26, 1., 62, GOLD)
        yield Shell(MIDNIGHT + .03, MAST, TIP, 330, ICE, stars // 2, 1.9, .16, 1., 60)
        yield Shell(MIDNIGHT + .05, MAST, TIP, 175, red, stars // 3, 1.7, .12, 1., 60)
        for n, x, y, r, c, m in ((3, 215, 330, 190, GOLD, 190), (4, 880, 300, 200, ICE, 200),
                                 (5, 390, 190, 170, red, 170), (6, 720, 480, 180, GOLD, 180),
                                 (7, 170, 560, 170, ICE, 160), (7.5, 930, 580, 170, green, 160),
                                 (8, 560, 270, 330, GOLD, 330), (8.5, 300, 420, 210, white, 200),
                                 (9, 800, 400, 230, white, 220)):
            yield Shell(b(n), x, y, r, c, m, 1.5 if n < 8 else 1.9, .17, .95, 58)
        for n, x, y, r, c in ((16, 105, 170, 130, ICE), (16.5, 975, 170, 130, red), (19, 965, 800, 95, GOLD),
                              (20, 120, 770, 105, ICE), (22, 975, 175, 140, GOLD), (23.5, 110, 175, 135, red),
                              (25, 420, 800, 75, ICE), (26, 940, 790, 100, ICE), (28, 100, 175, 145, GOLD),
                              (28.5, 980, 175, 145, ICE), (30, 130, 770, 105, red), (31, 850, 760, 95, GOLD),
                              (33, 970, 170, 130, ICE), (34, 110, 170, 130, GOLD)):
            yield Shell(b(n), x, y, r, c, 130, 1.6, .15, .62, 34)


def letters(jobs, step, rng, face=FONT):
    """Points spread evenly inside written words. jobs: (text, size, x, y, anchor, fit width)"""
    out = []
    for text, size, x, y, anchor, fit in jobs:
        font = ImageFont.truetype(face, size)
        while fit and font.getlength(text) > fit:
            size -= 2
            font = ImageFont.truetype(face, size)
        mask = Image.new("L", (W, H))
        ImageDraw.Draw(mask).text((x, y), text, 255, font=font, anchor=anchor)
        gy, gx = np.mgrid[0:H:step, 0:W:step]
        gx = gx + (np.arange(gx.shape[0]) % 2)[:, None] * step / 2
        p = np.stack([gx.ravel(), gy.ravel()], 1) + rng.uniform(-.26, .26, (gx.size, 2)) * step
        q = np.clip(p.astype(int), 0, (W - 1, H - 1))
        out.append(p[np.asarray(mask)[q[:, 1], q[:, 0]] > 110])
    return np.concatenate(out).astype(np.float32)


class Night:
    def __init__(self, city, seconds):
        self.city, self.seconds, self.shells = city, seconds, []
        self.rng = np.random.default_rng(2027)
        y = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
        self.sky = np.float32([.007, .013, .030]) * (1 - y) + np.float32([.040, .062, .118]) * y ** 1.5
        s = self.rng.random((170, 3))
        star = np.zeros((H, W, 3), np.float32)
        splat(star, s[:, 0] * W, s[:, 1] * 760, np.float32([.7, .82, 1.]) * (.1 + .5 * s[:, 2:] ** 3))
        self.sky = self.sky + star
        cloud = sum(cv2.resize(self.rng.random((n, n + 2)).astype(np.float32), (W * 2, H), interpolation=cv2.INTER_CUBIC) / n
                    for n in (4, 8, 16, 32))
        self.smoke = np.clip((cloud - cloud.min()) / np.ptp(cloud) * 1.7 - .35, 0, 1)

    def skyline(self, *names):
        self.shape, self.still, self.blink, self.edge = skyline.build(names)

    def countdown(self, digits, fuse):
        self.digits = [letters([(str(d), 330, W / 2, 205, "mm", None)], 6.2, self.rng) for d in digits]
        self.ember = self.rng.random((900, 4)).astype(np.float32)

    def burst(self, shell, glow=True):
        self.shells.append(shell)

    def sparks_become(self, words, year):
        year = str(year)
        a = letters([(words, 190, W / 2, 268, "ms", 960)], 4.5, self.rng, WORDS)
        size = 402
        while max(ImageFont.truetype(FONT, size).getlength(k) for k in (year[:2], year[2:])) > 436:
            size -= 2
        b = letters([(year[:2], size, 494, 622, "rs", None), (year[2:], size, 590, 622, "ls", None)], 5.4, self.rng)
        self.goal = np.concatenate([a, b])
        n = len(self.goal)
        self.gold = np.r_[np.zeros(len(a), bool), np.ones(len(b), bool)]
        r = self.rng
        angle, far = r.uniform(0, 2 * math.pi, n), np.sqrt(r.random(n))
        self.start = np.stack([W / 2 + 500 * far * np.cos(angle), 430 + 370 * far * np.sin(angle)], 1).astype(np.float32)
        self.luck = r.random((n, 3)).astype(np.float32)

    def play(self, song):
        self.song = song

    # ------------------------------------------------------------- one frame
    def fuse_height(self, t):
        """The light climbs one third of the TV Tower with every second."""
        k = min(int(t), 2)
        s = (k + float(smooth(0, 1, (t - k) ** 1.25))) / 3
        return SHORE - 4 - s * (SHORE - 4 - TIP)

    def draw_fuse(self, img, t):
        if t < MIDNIGHT:
            y = self.fuse_height(t)
            for j in range(26):
                splat(img, [MAST + math.cos(j * 2.4) * j * .28], [y + math.sin(j * 2.4) * j * .28],
                      np.float32([[1.6, 1.25, .7]]) * 1.7)
            ys = np.arange(y, SHORE - 4, 2.4)
            heat = np.exp(-(ys - y) / 170) * 1.1 + .16
            for dx in (-2.2, 0, 2.2):
                splat(img, MAST + dx + 0 * ys, ys, np.float32(GOLD) * heat[:, None])
        born = self.ember[:, 0] * MIDNIGHT                      # sparks that fall from it
        age = t - born
        ok = (age > 0) & (age < .75)
        for i in range(6):
            a = age[ok] - i * .012
            y0 = np.array([self.fuse_height(b) for b in born[ok]])
            side = (self.ember[ok, 1] - .5) * 230
            splat(img, MAST + side * a, y0 - 60 * self.ember[ok, 2] * a + 330 * a * a,
                  np.float32(GOLD) * (np.clip(1 - age[ok] / .75, 0, 1) * (1 - i / 6) * 1.0 * (a > 0))[:, None])

    def draw_digits(self, img, t):
        for i, p in enumerate(self.digits):
            age = t - i
            if not 0 <= age < 1.55 or (i == 0 and age < 0):
                continue
            seed = np.random.default_rng(i).random((len(p), 3)).astype(np.float32)
            come = 1 if i == 0 else 1 - (1 - np.clip(age / .24, 0, 1)) ** 3
            go = np.clip((age - .72 - seed[:, 0] * .16) / .55, 0, 1)
            spread = (1 - come) * 90
            x = p[:, 0] + (seed[:, 1] - .5) * (spread + 170 * go ** 1.3)
            y = p[:, 1] + (seed[:, 2] - .5) * spread + 210 * go ** 2
            k = come * (1 - go) ** 1.5 * (.75 + .6 * (np.sin(t * 13 + seed[:, 1] * 40) > .75)) * (1 + 1.2 * math.exp(-age * 9))
            self.star(img, x, y, np.float32(GOLD) * k[:, None], 2.3)

    @staticmethod
    def star(img, x, y, rgb, k):
        splat(img, x, y, rgb * 1.5 * k)
        for dx, dy in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2)):
            splat(img, x + dx, y + dy, rgb * .62 * k)

    def draw_words(self, img, t):
        """Sparks of the last shells hang in the air, then fly to their letter."""
        if t < 5.2:
            return
        r, g = self.luck, self.goal
        born = 5.2 + r[:, 0] * 1.0
        leave = 6.35 + g[:, 0] / W * .75 + r[:, 1] * .32
        p = np.clip((t - leave) / 1.0, 0, 1)
        p = (p * p * (3 - 2 * p))[:, None]
        hang = np.minimum(t, leave) - born
        s = self.start.copy()
        s[:, 0] += np.sin(r[:, 2] * 40 + t * 1.7) * 7
        s[:, 1] += 34 * np.clip(hang, 0, 2) + np.cos(r[:, 0] * 30 + t * 1.3) * 5
        turn = np.stack([(g - s)[:, 1], -(g - s)[:, 0]], 1) * .32
        at = s * (1 - p) + g * p + turn * np.sin(p * math.pi)
        base = np.where(self.gold[:, None], np.float32([1., .74, .30]), np.float32([.80, .90, 1.05]))
        base = base * p + np.float32([1., .78, .42]) * (1 - p)
        spark = .55 + 1.5 * ((r[:, 2] * 23 + t * (1.2 + r[:, 0] * 2)) % 1 > .87)
        loose = .35 + 1.0 * ((r[:, 1] * 31 + t * 7) % 1 > .6)
        k = np.clip((t - born) * 5, 0, 1) * (loose * (1 - p[:, 0]) + spark * p[:, 0])
        if t > LOCK - .1:
            k = k * (1 + 1.1 * math.exp(-max(0, t - LOCK) * 3.2) * smooth(LOCK - .1, LOCK, t))
            glint = ((t - LOCK) / (4 * BEAT)) % 2 * 1500 - 200     # light runs over the letters
            k = k * (1 + 1.3 * np.exp(-((g[:, 0] + g[:, 1] * .35 - glint) / 55) ** 2))
        self.star(img, at[:, 0], at[:, 1], base * k[:, None], 2.1)

    def draw_boat(self, img, t):
        x0, y = -230 + 34 * t + 230, SHORE + 62
        i = np.arange(0, 118, 6.)
        for dy, a, b, c, k in ((0, 0, 118, WHITE, .6), (-11, 10, 100, GOLD, 1.1), (-20, 22, 88, ICE, .5)):
            q = i[(i >= a) & (i <= b)]
            self.star(img, x0 + q, y + dy + 0 * q, np.float32([c]) * np.full((len(q), 1), k, np.float32), .7)
            for j in range(1, 9):
                splat(img, x0 + q + 3 * np.sin(j * 1.9 + t * 4), y + 5 - dy * .6 + j * 4 + 0 * q,
                      np.float32([c]) * np.full((len(q), 1), k * .32 * (1 - j / 9), np.float32))

    def scene(self, t):
        fire = np.zeros((H, W, 3), np.float32)
        for shell in self.shells:
            shell.draw(fire, t)
        dim = 1 - .45 * smooth(6.4, 7.6, t)
        fire *= 2.5 * dim
        front = np.zeros_like(fire)
        self.draw_fuse(front, t)
        self.draw_digits(front, t)
        self.draw_words(front, t)

        small = cv2.resize(fire + front * .5, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        wide = cv2.resize(cv2.GaussianBlur(small, (0, 0), 17), (W, H), interpolation=cv2.INTER_CUBIC)
        near = cv2.resize(cv2.GaussianBlur(small, (0, 0), 5), (W, H), interpolation=cv2.INTER_CUBIC)
        flash = 0
        if t >= MIDNIGHT:
            flash = math.exp(-(t - MIDNIGHT) * 6.5)
            yy, xx = np.ogrid[:H, :W]
            d2 = ((xx - MAST) ** 2 + (yy - TIP) ** 2).astype(np.float32)
            wide = wide + (np.exp(-d2 / 420 ** 2) * flash * .55)[..., None] * np.float32([1., .86, .6])
            front += (np.exp(-d2 / 70 ** 2) * flash * 3)[..., None] * np.float32([1., .9, .7])

        shift = int(t * 16)
        haze = self.smoke[:, shift:shift + W, None] * smooth(3.1, 4.3, t)
        img = self.sky + wide * .8 + near * (.22 + 1.1 * haze) + fire
        shade = self.shape[..., None]
        lit = float(wide[700:SHORE].mean())
        img = img * (1 - shade * .97) + shade * (np.float32([.012, .017, .028]) + wide * .10)
        img += self.edge * (wide * .75 + near * .5)
        lights = self.still.copy()
        b = self.blink
        on = ((b[:, 0] * 3.7 + b[:, 1] * 1.3) % 1 + .035 * t) % 1 > .12
        spots = np.zeros_like(img[800:SHORE])
        splat(spots, b[on, 0], b[on, 1] - 800, b[on, 2:5] * 2.6)
        lights[800:SHORE] += cv2.GaussianBlur(spots, (0, 0), .7) * 1.6
        lights[SPHERE - 60:SPHERE + 60, MAST - 60:MAST + 60] *= 1 + .5 * float(smooth(1.5, 1.8, t))   # the sphere wakes up
        img += lights * (1.35 + min(.5, 2.2 * lit))
        img += front

        # The Spree mirrors everything that is above it.
        rows = H - SHORE
        r = np.arange(rows, dtype=np.float32)[:, None]
        c = np.arange(W, dtype=np.float32)[None]
        wave = np.sin(r * .55 + t * 3.1 + np.sin(c * .021 + t) * 1.6) * (1.5 + r * .075) \
            + np.sin(r * 1.37 - t * 4.3 + c * .013) * (1 + r * .03)
        source = cv2.GaussianBlur(img[:SHORE], (0, 0), sigmaX=1.2, sigmaY=5)
        up = SHORE - 3 - r * (2.2 + r * .016) + np.sin(c * .05 + r * .8 + t * 2.2) * (2 + r * .05)
        water = cv2.remap(source, (c + wave).astype(np.float32), np.broadcast_to(up, wave.shape).astype(np.float32),
                          cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        chop = .55 + .75 * (np.sin(r * 1.15 + np.sin(c * .017 + t * .9) * 3 + t * 2.4) * np.sin(c * .06 + r * .33 - t * 1.6) > .1)
        img[SHORE:] = water * cv2.GaussianBlur(chop.astype(np.float32), (0, 0), 1.)[..., None] * (.95 - .55 * r / rows)[..., None] \
            + np.float32([.006, .011, .022])
        self.draw_boat(img, t)

        half = cv2.resize(np.clip(img - .25, 0, 5), (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        bloom = cv2.GaussianBlur(half, (0, 0), 1.6) * .50 + cv2.GaussianBlur(half, (0, 0), 6) * .42
        img = img + cv2.resize(bloom, (W, H), interpolation=cv2.INTER_LINEAR)
        img += flash * .16
        return 1 - np.exp(-1.45 * np.clip(img, 0, None))

    # ----------------------------------------------------------- code window
    LINES = (HERE / "new_year_berlin.py").read_text().rstrip().split("\n")
    # when every line is typed: (first key, last key)
    TIMES = {0: (-1, -.5), 1: (-.4, .1), 3: (.15, .35), 4: (.4, 1.1), 6: (1.15, 1.7), 7: (1.7, 2.0),
             8: (2.05, 2.95), 10: (3.0, 4.0), 11: (4.1, 5.0), 13: (5.6, 7.2), 14: (7.4, 8.1), 15: (8.44, 9.3)}

    @staticmethod
    def inks(line):
        rule = r'(?P<c>#.*)|(?P<s>"[^"]*")|(?P<k>\b(?:from|import|for|in|True)\b)|(?P<n>\b\d[\d.]*\b)|(?P<f>\w+(?=\())|(?P<o>.)'
        ink = dict(c="#7C8B9C", s="#F0C674", k="#8CB5E1", n="#F2A07B", f="#9FE0D0", o="#F4F7FA")
        out = []
        pos = 0
        while pos < len(line):
            m = re.match(rule, line[pos:]) if pos == 0 or not (line[pos - 1].isalnum() or line[pos - 1] == "_") else None
            m = m or re.match(r"(?P<o>.)", line[pos:])
            out += [ink[m.lastgroup]] * len(m.group())
            pos += len(m.group())
        return out

    def window(self, t):
        bar, step, size, left = 58, 47, 29, 96
        img = Image.new("RGB", (W, HEIGHT - H), "#12171D")
        pen = ImageDraw.Draw(img)
        font, bold = ImageFont.truetype(MONO, size), ImageFont.truetype(MONO_BOLD, size)
        alive = 1 - float(smooth(END, END + .45, t))
        if alive > 0:
            wide = font.getlength("0")
            row, done = 0, 0
            for i, (a, b) in self.TIMES.items():
                if t >= a:
                    row, done = i, min(len(self.LINES[i]), int((t - a) / (b - a) * len(self.LINES[i])) + 1)
            roll = 0.
            for i, (a, _) in self.TIMES.items():               # the page moves up with the cursor
                if i > 7:
                    prev = max(0, [k for k in self.TIMES if k < i][-1] - 7)
                    roll += (i - 7 - prev) * float(smooth(a - .05, a + .25, t))
            for i in range(row + 1):
                y = bar + 20 + (i - roll) * step
                if y < bar - step or y > HEIGHT - H:
                    continue
                if i == row:
                    pen.rectangle([0, y - 4, W, y + step - 6], fill="#1B232C")
                pen.text((62, y), str(i + 1), "#4B5866", font=font, anchor="ra")
                text = self.LINES[i][:done if i == row else None]
                for j, (ch, ink) in enumerate(zip(text, self.inks(self.LINES[i]))):
                    if ch != " ":
                        pen.text((left + j * wide, y), ch, ink, font=bold)
                if i == row and (done < len(self.LINES[i]) or t % .7 < .4):
                    x = left + done * wide + 2
                    pen.rectangle([x, y + 1, x + 13, y + 36], fill="#F0C674")
        pen.rectangle([0, 0, W, bar], fill="#1B2127")
        for i, c in enumerate(("#E5645A", "#E3B341", "#5BB974")):
            pen.ellipse([28 + i * 32, 20, 46 + i * 32, 38], fill=c)
        pen.text((W / 2, bar / 2), "new_year_berlin.py", "#C7D3DF", font=ImageFont.truetype(MONO, 24), anchor="mm")
        pen.rectangle([0, bar, W, bar + 3], fill="#242A31")
        pen.rectangle([0, bar, W * min(1, t / self.seconds), bar + 3], fill="#8CB5E1")
        out = np.asarray(img, np.float32) / 255
        if alive < 1:
            clean = np.float32([18, 23, 29]) / 255
            out = out * alive + clean * (1 - alive)
            a = smooth(END + .3, END + .9, t)
            logo, y = self.logo, 132 + int(round(22 * (1 - a)))
            x = (W - logo.shape[1]) // 2
            area = out[y:y + logo.shape[0], x:x + logo.shape[1]]
            area[:] = area * (1 - logo[..., 3:] * a) + logo[..., :3] * logo[..., 3:] * a
            a = smooth(END + .6, END + 1.2, t)
            line = Image.new("L", (W, 80))
            ImageDraw.Draw(line).text((W / 2, 40), "itoutsource360.com", 255, font=ImageFont.truetype(SANS, 46), anchor="mm")
            m = (np.asarray(line, np.float32) / 255 * a)[..., None]
            out[312:392] = out[312:392] * (1 - m) + np.float32([140, 181, 225]) / 255 * m
        return out

    def frame(self, t):
        out = np.concatenate([self.scene(t), self.window(t)])
        noise = np.random.default_rng(int(t * 1000)).random((HEIGHT, W, 1), np.float32) - .5   # against banding
        return (np.clip(out * 255 + .5 + noise, 0, 255)).astype(np.uint8)

    def ready(self):
        png = cairosvg.svg2png(url=str(HERE / "logo.svg"), output_width=690)
        self.logo = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"), np.float32) / 255
        global _night
        _night = self

    def render(self, name):
        self.ready()
        OUTPUT.mkdir(exist_ok=True)
        if len(sys.argv) > 1:                                   # python new_year_berlin.py 1.5 3.4: only pictures
            for s in sys.argv[1:]:
                cv2.imwrite(str(OUTPUT / f"frame-{s}.jpg"), self.frame(float(s))[..., ::-1])
            return
        import ode
        ode.compose(OUTPUT / "music.wav")
        ff = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{HEIGHT}", "-r", str(FPS),
             "-i", "-", "-i", str(OUTPUT / "music.wav"), "-c:v", "libx264", "-crf", "17", "-preset", "medium",
             "-maxrate", "18M", "-bufsize", "30M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
             "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k",
             "-t", str(self.seconds), "-movflags", "+faststart", str(OUTPUT / name)], stdin=subprocess.PIPE)
        with Pool() as pool:
            for raw in pool.imap(_one, range(int(float(os.environ.get('SECONDS', self.seconds)) * FPS)), 4):
                ff.stdin.write(raw)
        ff.stdin.close()
        if ff.wait():
            raise SystemExit("ffmpeg could not write the video")
        print(OUTPUT / name)


_night = None


def _one(i):
    return _night.frame(i / FPS).tobytes()
