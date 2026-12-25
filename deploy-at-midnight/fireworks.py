"""The deploy leaves the monitor, crosses the window and becomes fireworks."""
import numpy as np

from config import color, rng, smooth
from deploy import MIDNIGHT
from renderer import RANDOM
from world import MONITOR

_colors = [color(1.9, .75, .20), color(.45, 1.10, 2.0), color(1.9, .30, .32), color(.45, 1.7, .85),
           color(1.5, .65, 1.9), color(1.9, 1.5, .85)]

#          time   x    y   z   size
CITY_SHOW = [(12.95, 0, 40, 52, 21), (13.12, -16, 46, 60, 20), (13.22, 17, 44, 58, 20), (13.36, 2, 62, 66, 24)]
STREET_SHOW = [(13.62, 1, 30, -10, 12), (13.9, -9, 26, -8, 10), (14.2, 9, 27, -12, 11), (14.7, -4, 35, -14, 13),
          (15.1, 7, 33, -10, 11), (15.5, -10, 32, -12, 12), (16.0, 0, 28, -10, 14), (16.25, 10, 34, -14, 11),
          (16.6, -8, 38, -16, 13), (17.0, 5, 36, -14, 12), (17.5, -11, 28, -10, 11), (17.9, 9, 29, -10, 12),
          (18.3, -2, 38, -16, 14), (18.8, 11, 37, -14, 11), (19.1, -7, 31, -12, 12)]


class Shell:
    def __init__(self, number, time, x, y, z, radius):
        n = 620
        v = rng.normal(size=(n, 3))
        v /= np.linalg.norm(v, axis=1)[:, None]
        self.speed = v * radius * rng.uniform(.80, 1.05, n)[:, None]
        if number % 3 == 1:                                     # a second, smaller ball inside
            self.speed[: n // 3] *= .5
        self.time, self.center = time, np.array([x, y, z], float)
        self.rgb = np.tile(_colors[number % 6], (n, 1))
        if number % 3 == 1:
            self.rgb[: n // 3] = _colors[(number + 3) % 6]
        self.color = _colors[number % 6]
        self.letter = rng.integers(0, RANDOM, n).astype(np.int32)
        self.chance = rng.random(n)
        self.size = radius * .050

    def at(self, age):
        spread = 1 - np.exp(-3.0 * age)
        return self.center + self.speed * spread + np.array([0, -1, 0]) * (1.3 * age ** 2)

    def draw(self, t):
        """Letters of this shell with a short trail."""
        out = []
        age = t - self.time
        if not 0 < age < 2.6:
            if -.7 < age <= 0:                                  # the climbing spark
                u = 1 + age / .7
                k = np.arange(14)
                y = self.center[1] * (.35 + .65 * (1 - (1 - u) ** 2)) - k * .5
                out.append((np.stack([0 * k + self.center[0], y, 0 * k + self.center[2]], -1),
                            color(1.6, 1.1, .5) * (.9 ** k * .8)[:, None], self.letter[:14], np.full(14, .45)))
            return out
        for ghost in range(5):
            a = age - ghost * .055
            if a <= 0:
                continue
            power = np.exp(-1.35 * a) * (1 - smooth(1.7, 2.6, a)) * .62 ** ghost
            sparkle = .55 + .45 * np.sin(t * 24 + self.chance * 60) if a > .8 else 1.
            hot = np.exp(-5 * a)
            rgb = (self.rgb * (1 - hot) + color(1.5, 1.3, 1.1) * hot) * (power * sparkle * 1.25)[..., None] \
                if np.ndim(sparkle) else (self.rgb * (1 - hot) + color(1.5, 1.3, 1.1) * hot) * power * 1.25
            letter = (self.letter + int(t * 12) * 7) % RANDOM
            out.append((self.at(a), rgb, letter, np.full(len(self.speed), self.size * (1 - .08 * ghost))))
        return out


over_city = [Shell(i, *s) for i, s in enumerate(CITY_SHOW)]
over_street = [Shell(i + 1, *s) for i, s in enumerate(STREET_SHOW)]

_n = 5200                                                       # the letters that leave the monitor
_start = np.stack([MONITOR["x"] + rng.uniform(-.5, .5, _n) * MONITOR["w"], MONITOR["y"] + rng.uniform(-.5, .5, _n) * MONITOR["h"],
                   np.full(_n, MONITOR["z"] - .02)], -1)
_gate = np.stack([rng.uniform(-1.4, 1.4, _n), MONITOR["y"] + rng.uniform(.5, 1.35, _n), rng.uniform(.3, 1.6, _n)], -1)
_shell = rng.integers(0, len(CITY_SHOW), _n)
_goal = np.float64([s[1:4] for s in CITY_SHOW])[_shell]
_leave = MIDNIGHT + .02 + rng.random(_n) ** 1.3 * .55
_arrive = np.maximum(np.float64([s[0] for s in CITY_SHOW])[_shell], _leave + .5)
_twist = rng.random(_n) * 6.283
_letters = rng.integers(0, RANDOM, _n).astype(np.int32)


def launch(t):
    """The stream of letters between the monitor and the sky."""
    p = np.clip((t - _leave) / (_arrive - _leave), 0, 1)
    out = []
    for ghost in range(3):
        q = np.clip(p - ghost * .018, 0, 1)
        first, second = smooth(0, .30, q), np.clip((q - .22) / .78, 0, 1) ** 1.8
        near = _start * (1 - first)[:, None] + _gate * first[:, None]
        point = near * (1 - second)[:, None] + _goal * second[:, None]
        swirl = np.sin(np.pi * np.clip(q, 0, 1)) * (.10 + 1.6 * second)
        point = point + np.stack([np.cos(_twist + q * 9), np.sin(_twist + q * 9), 0 * q], -1) * swirl[:, None]
        on = (p > 0) & (p < 1)
        rgb = (color(.45, 1.05, 1.9) * (1 - second)[:, None] + color(1.9, 1.35, .6) * second[:, None]) * .55 ** ghost
        size = .026 + .30 * second
        out.append((point[on], rgb[on] * (.62 * (1 - .9 * second[on]))[:, None], (_letters[on] + int(t * 15)) % RANDOM, size[on]))
    return out


def light(shells, t):
    """Color of the light that the fireworks throw on everything."""
    total = np.zeros(3, np.float32)
    for s in shells:
        a = t - s.time
        if 0 < a < 2:
            total = total + s.color * np.exp(-2.6 * a)
    return total
