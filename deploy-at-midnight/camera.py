"""Seven shots. Every key is a time, a position and a point to look at."""
import numpy as np
from scipy.interpolate import PchipInterpolator

from config import WIDTH
from deploy import SHOTS

FLOOR = 10.6                      # height of the room above the street


class View:
    def __init__(self, position, target, lens, center):
        self.lens, self.center, self.position = lens, center, position
        self.forward = target - position
        self.forward /= np.linalg.norm(self.forward)
        self.right = np.cross(self.forward, (0, 1, 0))
        self.right /= np.linalg.norm(self.right)
        self.up = np.cross(self.right, self.forward)

    def project(self, points):
        """3D points to screen x, y and distance."""
        q = points - np.float32(self.position)
        distance = q @ np.float32(self.forward)
        safe = np.maximum(distance, .01)
        return (WIDTH / 2 + self.lens * (q @ np.float32(self.right)) / safe,
                self.center - self.lens * (q @ np.float32(self.up)) / safe, distance)


def _room(x, y, z):
    return (x, FLOOR + y, z)


#       lens, middle of the picture, keys
_shots = dict(
    street=(1300, 1040, [
        (-.5, (1.5, 1.62, 24.4), (.3, 3.7, 0)),
        (2.6, (.2, 1.85, 21.2), (0, 4.3, 0)),
        (3.8, (-.6, 6.2, 18.0), (0, 8.4, 0)),
        (4.8, _room(-1.1, 2.0, 6.6), _room(0, 1.55, -.6)),
        (6.0, _room(-.95, 1.55, 1.3), _room(-.05, 1.22, -1.5))]),
    shoulder=(1250, 1060, [
        (5.0, _room(.75, 1.72, -4.2), _room(.05, 1.30, -.7)),
        (8.5, _room(.50, 1.62, -3.6), _room(.08, 1.28, -.7))]),
    side=(1700, 1080, [
        (7.5, _room(1.50, 1.45, -.80), _room(-.16, 1.06, -1.50)),
        (10.5, _room(1.30, 1.36, -.66), _room(-.16, 1.08, -1.48))]),
    enter=(1300, 1080, [
        (9.5, _room(.50, 1.70, -3.3), _room(.10, 1.12, -.7)),
        (11.7, _room(.42, 1.60, -2.75), _room(.14, 1.10, -.7))]),
    press=(1500, 1100, [
        (11.0, _room(-.95, 1.24, -.98), _room(-.24, .84, -1.44)),
        (12.4, _room(-.80, 1.16, -1.00), _room(-.24, .84, -1.44))]),
    launch=(1100, 1040, [
        (11.8, _room(.30, 1.72, -3.9), _room(.08, 1.35, -.7)),
        (12.45, _room(.24, 1.86, -3.5), _room(.08, 1.70, 0)),
        (12.98, _room(.12, 2.05, -.5), _room(0, 7.5, 12)),
        (13.8, _room(0, 3.2, 5), _room(0, 26, 38))]),
    party=(1100, 1220, [
        (13.0, (1.1, 1.75, 23.6), (0, 9.6, 0)),
        (16.0, (.4, 1.80, 22.6), (0, 10.6, 0)),
        (20.5, (0, 1.85, 21.8), (0, 11.4, 0))]))


def _path(keys):
    times = [k[0] for k in keys]
    return (times[0], times[-1], PchipInterpolator(times, [k[1] for k in keys]),
            PchipInterpolator(times, [k[2] for k in keys]))


_paths = {name: (lens, center, _path(keys)) for name, (lens, center, keys) in _shots.items()}
_window = np.linspace(-.3, .3, 21)
_weight = np.exp(-(_window / .15) ** 2 / 2)
_weight /= _weight.sum()


def shot(t):
    return [name for start, name in SHOTS if t >= start][-1]


def view(t):
    lens, center, (first, last, position, target) = _paths[shot(t)]
    times = np.clip(t + _window, first, last)
    hand = np.array([np.sin(t * 1.9), np.sin(t * 2.7 + 1), 0]) * .006 * (1 if first > 4.9 else 2)
    return View(_weight @ position(times) + hand, _weight @ target(times), lens, center)
