"""One uncut camera move from Baku to Berlin."""
import numpy as np
from scipy.interpolate import PchipInterpolator

LENS = 1950.
CENTER_X, CENTER_Y = 540., 690.
LAUNCH, FLIGHT = 3.55, 3.7        # when the data link starts and how long it flies


def link_point(s):
    """A point on the data link, s = 0 in Baku and 1 in Berlin."""
    return np.array([.8 - .8 * s, 33.6 - 4.6 * s + 24 * np.sin(np.pi * s), -8.5 - 141.5 * s])


def _keys():
    """(time, camera position, point it looks at)"""
    keys = [
        (-.3, (-40, 7, 74), (0, 14.5, 0)),          # Baku from the water
        (2.2, (-17, 8.5, 80), (0, 16, -1)),
        (3.9, (10, 14, 68), (1, 19.5, -6)),
        (4.7, (15, 33, 34), (1, 37, -30)),          # up and over the towers
    ]
    for t, s in ((5.4, .15), (6.1, .255), (6.75, .33)):   # follow the link
        ahead = min(.97, (t - LAUNCH) / FLIGHT + .04)
        keys.append((t, tuple(link_point(s) + [6 - 3 * (t - 5.4), 6, 0]),
                     tuple(link_point(ahead) + [1.5, -5, 0])))
    return keys + [
        (7.6, (-5, 36, -64), (-1, 24, -150)),       # Berlin appears
        (8.7, (-17, 13.5, -69), (-3, 19.5, -150)),
        (9.7, (-28, 9.5, -78), (-3, 20.5, -150)),
        (10.9, (-38, 16, -108), (-1, 26, -150)),    # around the TV Tower
        (12.2, (-33, 31, -104), (0, 33, -150)),
        (13.6, (-26, 52, -92), (0, 70, -150)),      # into the sky
        (18.2, (-23, 57, -88), (0, 76, -150)),
    ]


_K = _keys()
_times = [k[0] for k in _K]
_position = PchipInterpolator(_times, [k[1] for k in _K])
_target = PchipInterpolator(_times, [k[2] for k in _K])
_window = np.linspace(-1, 1, 21)
_weight = np.exp(-(_window / .42) ** 2 / 2)
_weight /= _weight.sum()


def camera(t):
    """Position and axes, averaged over a second so that no key is felt."""
    times = np.clip(t + _window, _times[0], _times[-1])
    position = _weight @ _position(times)
    forward = _weight @ _target(times) - position
    forward /= np.linalg.norm(forward)
    right = np.cross(forward, (0, 1, 0))
    right /= np.linalg.norm(right)
    return position, right, np.cross(right, forward), forward


def project(points, cam):
    """3D points to screen x, y and distance."""
    position, right, up, forward = cam
    q = points - np.float32(position)
    distance = q @ np.float32(forward)
    safe = np.maximum(distance, .01)
    return (CENTER_X + LENS * (q @ np.float32(right)) / safe,
            CENTER_Y - LENS * (q @ np.float32(up)) / safe, distance)
