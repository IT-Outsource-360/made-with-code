"""People made of letters. The bodies are formulas, the movement is real.

A body is a soft shape around a skeleton: arms, legs, a jacket, a head. Letters
cover its surface and follow the bones. The bones follow motion.npz, recordings
of real people from the CMU Graphics Lab Motion Capture Database.
"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation, Slerp

from config import HERE, color

METER = .066                      # one unit of the skeleton in meters
FPS_MOTION = 30

_file = np.load(HERE / "motion.npz")
NAMES = [str(n) for n in _file["names"]]
PARENT = _file["parent"]
OFFSET = _file["offset"].astype(float)
BONE = {n: i for i, n in enumerate(NAMES)}
CLIPS = {k[:-2]: (_file[k].astype(float) / 32767, _file[k[:-2] + "_r"].astype(float))
         for k in _file.files if k.endswith("_q")}

REST = np.zeros((len(NAMES), 3))
for _i, _p in enumerate(PARENT):
    if _p >= 0:
        REST[_i] = REST[_p] + OFFSET[_i]

SKIN, JACKET, TROUSERS, SHOES, HAIR, EXTRA, LIGHT = range(7)


# --------------------------------------------------------------- body shapes

def _capsule(p, a, b, ra, rb, depth=1.):
    """Distance to a rounded limb from a to b."""
    a, b = np.float64(a), np.float64(b)
    s = np.array([1, 1, 1 / depth])
    q, d = (p - a) * s, (b - a) * s
    h = np.clip(q @ d / max(d @ d, 1e-9), 0, 1)
    return np.linalg.norm(q - h[:, None] * d, axis=1) - (ra + (rb - ra) * h)


def _egg(p, center, radii):
    q = (p - np.float64(center)) / radii
    n = np.linalg.norm(q, axis=1)
    return (n - 1) * min(radii) * 1.1


def _ring(p, center, radius, thick, tilt=0.):
    """A torus around the neck or over the head."""
    q = p - np.float64(center)
    c, s = np.cos(tilt), np.sin(tilt)
    y, z = c * q[:, 1] - s * q[:, 2], s * q[:, 1] + c * q[:, 2]
    return np.hypot(np.hypot(q[:, 0], z) - radius, y) - thick


def _shapes(p, look):
    """All parts of one body: (material, bone, distance)."""
    r, out = REST, []

    def add(material, bone, d):
        out.append((material, BONE[bone], d))

    w = look.get("build", 1.)
    add(TROUSERS, "Hips", _capsule(p, (-1.25, -1.2, 0), (1.25, -1.2, 0), 1.7 * w, 1.7 * w, .92))
    add(JACKET, "LowerBack", _capsule(p, (-1.05, .9, 0), (1.05, .9, 0), 1.75 * w, 1.75 * w, .92))
    add(JACKET, "Spine", _capsule(p, (-1.25, 2.6, 0), (1.25, 2.6, 0), 1.85 * w, 1.85 * w, .90))
    add(JACKET, "Spine1", _capsule(p, (-1.6, 4.2, 0), (1.6, 4.2, 0), 1.75 * w, 1.75 * w, .92))
    add(JACKET, "Spine1", _capsule(p, (-3.0, 5.15, 0), (3.0, 5.15, 0), 1.05, 1.05))
    add(SKIN, "Neck", _capsule(p, (0, 5.4, 0), (0, 7.6, .1), .85, .78))
    add(SKIN, "Head", _egg(p, (0, 8.75, .30), (1.12, 1.55, 1.34)))
    add(SKIN, "Head", _egg(p, (0, 7.80, .72), (.82, .78, .92)))
    add(SKIN, "Head", _egg(p, (0, 8.45, 1.72), (.22, .42, .30)))
    for side, x in (("Left", 1), ("Right", -1)):
        arm, elbow, hand = r[BONE[side + "Arm"]], r[BONE[side + "ForeArm"]], r[BONE[side + "Hand"]]
        add(JACKET, side + "Arm", _capsule(p, arm, elbow, 1.10 * w, .84 * w))
        add(JACKET, side + "ForeArm", _capsule(p, elbow, hand, .84 * w, .62))
        add(SKIN, side + "Hand", _capsule(p, hand + [.35 * x, 0, 0], hand + [1.05 * x, 0, 0], .50, .52, 1.15))
        for k in range(4):
            z = -.48 + k * .32
            add(SKIN, side + "FingerBase", _capsule(p, hand + [1.2 * x, 0, z],
                                                    hand + [(2.15 - .12 * abs(k - 1.6)) * x, -.12, z * 1.1], .19, .15))
        add(SKIN, side[0] + "Thumb", _capsule(p, hand + [.5 * x, 0, .35], hand + [1.25 * x, -.1, 1.0], .21, .17))
        hip, knee, foot = r[BONE[side + "UpLeg"]], r[BONE[side + "Leg"]], r[BONE[side + "Foot"]]
        toe = r[BONE[side + "ToeBase"]]
        add(TROUSERS, side + "UpLeg", _capsule(p, hip, knee, 1.42 * w, 1.02))
        add(TROUSERS, side + "Leg", _capsule(p, knee, foot, 1.00, .72))
        add(SHOES, side + "Foot", _capsule(p, foot + [0, -.35, -.5], toe + [0, .05, .9], .66, .58))
        if look.get("head") != "hat":
            add(SKIN, "Head", _egg(p, (1.16 * x, 8.45, .12), (.18, .42, .30)))
    head = look.get("head", "hair")
    if head == "hat":
        d = _egg(p, (0, 9.25, .10), (1.36, 1.42, 1.52))
        add(EXTRA, "Head", np.maximum(d, 8.95 - p[:, 1]))
        add(EXTRA, "Head", _egg(p, (0, 10.85, .05), (.50, .50, .50)))
    else:
        d = _egg(p, (0, 9.0, .02), (1.34, 1.52, 1.52))
        face = np.minimum(p[:, 2] - .75, 9.55 - p[:, 1])
        add(HAIR, "Head", np.maximum(d, face))
        if head == "long":
            add(HAIR, "Head", _capsule(p, (0, 8.6, -.75), (0, 6.2, -.95), 1.15, .95, .62))
    if look.get("scarf"):
        add(EXTRA, "Neck", _ring(p, (0, 6.35, .05), 1.02, .48, .12))
    if look.get("hood"):
        add(JACKET, "Spine1", _egg(p, (0, 5.95, -1.25), (1.75, .95, 1.05)))
        add(JACKET, "Neck", _ring(p, (0, 6.05, -.05), 1.10, .42, .25))
    if look.get("headphones"):
        q = p - [0, 8.75, .10]
        band = np.hypot(np.hypot(q[:, 0], q[:, 1]) - 1.78, q[:, 2]) - .20
        add(EXTRA, "Head", np.maximum(band, -q[:, 1]))
        for x in (-1, 1):
            add(EXTRA, "Head", _egg(p, (1.42 * x, 8.55, .10), (.42, .78, .72)))
            add(LIGHT, "Head", _egg(p, (1.76 * x, 8.55, .10), (.14, .36, .34)))
    return out


def _distance(p, look):
    """Smooth union of all parts, and which part is the nearest."""
    parts = _shapes(p, look)
    d = np.stack([q[2] for q in parts], 1)
    k = .28
    nearest = d.argmin(1)
    low = d.min(1)
    union = low - k * np.log(np.exp(-np.minimum((d - low[:, None]) / k, 40)).sum(1))
    return union, np.array([q[0] for q in parts])[nearest], np.array([q[1] for q in parts])[nearest]


def _surface(look, spacing, seed):
    """Evenly spread points on the skin of the body, with normals."""
    rng = np.random.default_rng(seed)
    keep = []
    for _ in range(12):
        p = rng.uniform((-14.2, -18, -3.4), (14.2, 11.6, 4.4), (260000, 3))
        d = _distance(p, look)[0]
        keep.append(p[np.abs(d) < .45])
    p = np.concatenate(keep)
    for _ in range(4):
        e = .02
        d = _distance(p, look)[0]
        g = np.stack([_distance(p + e * np.eye(3)[i], look)[0] - d for i in range(3)], 1)
        g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        p = p - g * d[:, None]
    tree, alive = cKDTree(p), np.ones(len(p), bool)            # keep letters apart
    chosen = []
    for i, near in enumerate(tree.query_ball_point(p, spacing)):
        if alive[i]:
            chosen.append(i)
            alive[near] = False
    p, g = p[chosen], g[chosen]
    _, material, bone = _distance(p, look)
    return p, g, material, bone


def _weights(p, bone):
    """Near a joint a letter follows two bones, so that sleeves bend softly."""
    ends = {}
    for i, q in enumerate(PARENT):
        if q >= 0 and np.linalg.norm(OFFSET[i]) > .01:
            ends.setdefault(q, i)
    second, share = bone.copy(), np.zeros(len(p))
    for side in ("Left", "Right"):
        for a, b, joint, soft in ((side + "Arm", side + "ForeArm", side + "ForeArm", 1.0),
                                  ("Spine1", side + "Arm", side + "Arm", 1.4),
                                  (side + "ForeArm", side + "Hand", side + "Hand", .5),
                                  (side + "UpLeg", side + "Leg", side + "Leg", 1.2),
                                  (side + "Leg", side + "Foot", side + "Foot", .7)):
            along = REST[BONE[joint]] - REST[BONE[a if a != "Spine1" else "Neck1"]]
            along = np.array([np.sign(along[0]), 0, 0]) if "Arm" in b or "Hand" in b else along / np.linalg.norm(along)
            s = (p - REST[BONE[joint]]) @ along
            for me, other, sign in ((a, b, 1), (b, a, -1)):
                m = bone == BONE[me]
                w = np.clip(.5 + .5 * sign * s / soft, 0, .5)
                m &= w > share
                second[m], share[m] = BONE[other], w[m]
    for a, b, y, soft in (("Hips", "LowerBack", -.2, 1.0), ("LowerBack", "Spine", 1.9, 1.0),
                          ("Spine", "Spine1", 3.6, 1.0), ("Neck", "Head", 7.4, .5)):
        for me, other, sign in ((a, b, 1), (b, a, -1)):
            m = bone == BONE[me]
            w = np.clip(.5 + .5 * sign * (p[:, 1] - y) / soft, 0, .5)
            m &= w > share
            second[m], share[m] = BONE[other], w[m]
    for side in ("Left", "Right"):                             # hips
        m = bone == BONE[side + "UpLeg"]
        w = np.clip(.5 + .5 * (p[:, 1] + 2.6) / 1.6, 0, .5)
        m &= w > share
        second[m], share[m] = BONE["Hips"], w[m]
    return second, share


class Body:
    def __init__(self, look, spacing=.36, seed=1):
        self.look = look
        store = HERE / "output" / f"body-{seed}.npz"             # shapes take a while, so keep them
        if store.exists():
            p, self.normal, self.material, self.bone = (np.load(store)[k] for k in "pnmb")
        else:
            p, self.normal, self.material, self.bone = _surface(look, spacing, seed)
            store.parent.mkdir(exist_ok=True)
            np.savez(store, p=p, n=self.normal, m=self.material, b=self.bone)
        self.second, self.share = _weights(p, self.bone)
        self.local_a, self.local_b = p - REST[self.bone], p - REST[self.second]
        self.size = spacing * METER * 1.55
        self.count = len(p)
        self.rgb = np.float32([look["colors"][m] for m in range(7)])[self.material]

    def pose(self, rotation, root, place, yaw, scale=1.):
        """World positions and normals of all letters. `place` is where the feet stand."""
        joints, turn = skeleton(rotation, root)
        a, b, w = self.bone, self.second, self.share[:, None]
        p = ((joints[a] + np.einsum("nij,nj->ni", turn[a], self.local_a)) * (1 - w)
             + (joints[b] + np.einsum("nij,nj->ni", turn[b], self.local_b)) * w)
        n = np.einsum("nij,nj->ni", turn[a], self.normal)
        c, s = np.cos(yaw), np.sin(yaw)
        spin = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        return (np.float32(p @ spin.T * METER * scale + place), np.float32(n @ spin.T))


# -------------------------------------------------------------------- motion

def skeleton(rotation, root):
    """Joint positions and bone directions from local rotations."""
    position, turn = np.zeros((len(NAMES), 3)), np.zeros((len(NAMES), 3, 3))
    for i, p in enumerate(PARENT):
        if p < 0:
            position[i], turn[i] = root, rotation[i]
        else:
            position[i], turn[i] = position[p] + turn[p] @ OFFSET[i], turn[p] @ rotation[i]
    return position, turn


def motion(clip, seconds):
    """The pose of a recording at any time, smoothly between two frames."""
    q, r = CLIPS[clip]
    f = np.clip(seconds * FPS_MOTION, 0, len(q) - 1.001)
    i, u = int(f), f % 1
    a, b = q[i], q[i + 1]
    b = np.where((a * b).sum(1, keepdims=True) < 0, -b, b)
    return (Rotation.from_quat(a * (1 - u) + b * u).as_matrix(), r[i] * (1 - u) + r[i + 1] * u)


def blend(first, second, share, bones=None):
    """Moves softly from one pose to another. `bones` limits it to a part of the body."""
    out = first.copy()
    for i in range(len(NAMES)) if bones is None else bones:
        pair = Rotation.from_matrix(np.stack([first[i], second[i]]))
        out[i] = Slerp([0, 1], pair)(np.clip(share, 0, 1)).as_matrix()
    return out


def _below(name):
    found = {BONE[name]}
    for i, p in enumerate(PARENT):
        if p in found:
            found.add(i)
    return sorted(found)


UPPER = _below("LowerBack")
ARMS = _below("LeftShoulder") + _below("RightShoulder")


def seated(rotation):
    """Sits down: hips stay level, knees bend, feet rest on the floor."""
    out = rotation.copy()
    out[0] = np.eye(3)
    for side, x in (("Left", 1), ("Right", -1)):
        hip, knee, foot = BONE[side + "UpLeg"], BONE[side + "Leg"], BONE[side + "Foot"]
        thigh = _aim(OFFSET[knee], (.22 * x, -.10, 1.))
        shin = _aim(OFFSET[foot], (.05 * x, -1., .12))
        out[BONE[side[0] + "HipJoint"]] = np.eye(3)
        out[hip], out[knee], out[foot] = thigh, thigh.T @ shin, shin.T
        out[BONE[side + "ToeBase"]] = np.eye(3)
    return out


def _aim(v, w):
    v, w = v / np.linalg.norm(v), np.float64(w) / np.linalg.norm(w)
    axis = np.cross(v, w)
    s = np.linalg.norm(axis)
    return Rotation.from_rotvec(axis / max(s, 1e-9) * np.arctan2(s, v @ w)).as_matrix()


def palette(skin, jacket, trousers, hair, extra, shoes=(.10, .11, .14), light=(.4, 1.3, 2.)):
    return [color(*c) for c in (skin, jacket, trousers, shoes, hair, extra, light)]
