"""Who is in the film and what everybody does."""
import numpy as np

import people
from camera import FLOOR
from config import rng, smooth
from deploy import MIDNIGHT
from people import ARMS, BONE, UPPER, Body, blend, motion, palette, seated

_warm = [(.80, .55, .42), (.62, .40, .28), (.88, .64, .50), (.45, .29, .21)]
_looks = [
    dict(head="hat", scarf=True, colors=palette(_warm[0], (.16, .30, .62), (.13, .16, .26), (.2, .13, .08), (.85, .20, .18))),
    dict(head="long", scarf=True, colors=palette(_warm[2], (.62, .16, .20), (.12, .13, .20), (.38, .20, .09), (.85, .75, .55))),
    dict(head="hat", build=1.08, colors=palette(_warm[1], (.52, .38, .16), (.15, .19, .30), (.1, .08, .07), (.20, .55, .50))),
    dict(head="long", build=.95, colors=palette(_warm[3], (.18, .46, .42), (.17, .15, .24), (.07, .06, .07), (.9, .5, .2))),
    dict(head="hair", hood=True, colors=palette(_warm[0], (.36, .39, .48), (.10, .13, .22), (.30, .20, .11), (.4, .4, .5)))]
crowd_bodies = [Body(look, .33, 11 + i) for i, look in enumerate(_looks)]
programmer = Body(dict(head="hair", hood=True, headphones=True,
                       colors=palette((.80, .56, .43), (.17, .29, .56), (.12, .15, .25), (.16, .10, .06),
                                      (.16, .18, .24), light=(.5, 1.5, 2.3))), .165, 1)


# --------------------------------------------------------------------- crowd

class Guest:
    def __init__(self, body, clip, begin, x, z, yaw, scale):
        self.body, self.clip, self.begin = crowd_bodies[body], clip, begin
        self.place, self.yaw, self.scale = (x, 0, z), yaw, scale
        root = people.CLIPS[clip][1]
        self.middle = root[int(begin * 30):int(begin * 30) + 150, [0, 2]].mean(0)
        self.jump = ("jump_a", 1.0) if rng.random() < .5 else ("jump_b", 1.2)
        self.late, self.beat = rng.uniform(0, .5), rng.uniform(0, 1.2)

    def pose(self, t):
        rotation, root = motion(self.clip, self.begin + t)
        root = root - np.array([self.middle[0], 0, self.middle[1]])
        party = float(smooth(0, .45, t - MIDNIGHT - self.late * .6))
        if party > 0:                                           # midnight: jump with the arms up
            clip, begin = self.jump
            u = (t - MIDNIGHT + self.beat) % 5.4
            u = u if u < 2.7 else 5.4 - u                       # there and back, no cut
            jump, jump_root = motion(clip, begin + u)
            cheer, _ = motion("laugh_b", 7.4 + .5 * (1 + np.sin(t * 7 + self.beat * 5)))
            jump = blend(jump, cheer, 1, ARMS)
            rotation = blend(rotation, jump, party)
            root = root * (1 - party) + np.array([0, jump_root[1], 0]) * party
        return self.body.pose(rotation, root, self.place, self.yaw, self.scale)


def _invite():
    """Nobody plays the same moment of a recording at the same time."""
    ways = (("laugh_b", 0, 7), ("laugh_a", 8, 7), ("very_happy", .4, 1), ("happy", .5, 2), ("drink", .3, 1),
            ("wave", 0, 11), ("laugh_c", .3, 1), ("laugh_b", 3, 8), ("wave", 6, 12), ("laugh_a", 0, 6))
    spots = [(-2.6, 20.6), (2.5, 20.0), (-.9, 18.4), (-4.4, 18.6), (4.6, 18.0), (1.0, 16.6), (-2.7, 16.2),
             (3.1, 15.6), (-5.6, 15.4), (5.9, 14.6), (-.8, 14.2), (1.9, 13.0), (-3.6, 13.2), (4.3, 12.2),
             (-1.8, 11.4), (.4, 10.6), (-5.0, 10.8), (2.9, 9.6), (-3.2, 8.6), (.9, 7.8), (5.4, 8.8), (-1.2, 6.6)]
    guests = []
    for i, (x, z) in enumerate(spots):
        clip, first, spread = ways[i % len(ways)]
        yaw = np.pi + rng.normal() * .35 + (1.5 * np.sign(rng.normal()) if i % 4 == 1 else 0)
        guests.append(Guest(i % 5, clip, first + rng.random() * spread * .3, x + rng.normal() * .15, z, yaw,
                            rng.uniform(.93, 1.06)))
    return guests


crowd = _invite()


# ---------------------------------------------------------------- programmer

SEAT = np.array([0, 11.0, 0])
PLACE = (-.20, FLOOR, -1.80)


def at_work(t):
    """Types, looks up, lifts the hand, hits Enter and is very happy about it."""
    clip = 2.2 + abs((t * .9 + 1.4) % 7.2 - 3.6)                # forward and back inside the typing part
    rotation, _ = motion("typing", clip)
    for k, side in enumerate(("Left", "Right")):                # fingers and wrists
        tap = max(0, np.sin(t * (17 + 4 * k) + k * 2)) * (t < MIDNIGHT - 1.3)
        rotation[BONE[side + "FingerBase"]] = rotation[BONE[side + "FingerBase"]] @ _turn(2, (-1) ** k * -.35 * tap)
    look = smooth(6.4, 6.8, t) * (1 - smooth(7.3, 7.7, t))      # a short look at the clock outside
    rotation[BONE["Head"]] = rotation[BONE["Head"]] @ _turn(1, -.45 * look) @ _turn(0, -.25 * look)
    rotation[BONE["Neck"]] = rotation[BONE["Neck"]] @ _turn(1, -.25 * look)

    lift = smooth(MIDNIGHT - 1.1, MIDNIGHT - .35, t) * (1 - smooth(MIDNIGHT - .14, MIDNIGHT, t))
    right = BONE["RightArm"]
    rotation[right] = rotation[right] @ _turn(1, .25 * lift) @ _turn(2, -.55 * lift)
    joy = float(smooth(MIDNIGHT + .15, MIDNIGHT + .75, t))
    if joy > 0:
        u = (t - MIDNIGHT) % 6
        happy, _ = motion("very_happy", 1.1 + (u if u < 3 else 6 - u))
        rotation = blend(rotation, happy, joy, UPPER)
    return programmer.pose(seated(rotation), SEAT, PLACE, .20)


def _turn(axis, angle):
    c, s = np.cos(angle), np.sin(angle)
    a, b = (axis + 1) % 3, (axis + 2) % 3
    m = np.eye(3)
    m[a, a], m[b, b], m[a, b], m[b, a] = c, c, -s, s
    return m
