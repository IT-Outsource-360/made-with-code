"""The world: two cities, a sea, stars, and 118,826 letters to build them."""
import numpy as np

import new_year as shapes
from camera import FLIGHT, LAUNCH, LENS, link_point, project
from config import FPS, HEIGHT, WIDTH, color, ease_out, rng, smooth
from renderer import INDEX, RANDOM, TEST_ONLY, WRITE_AND_TEST
from rhythm import TOWER_NOTES, bell, downbeat

BUILDING, FLAME, SPHERE, SHAFT, LINK, SEA, STAR, STREAM = range(8)
BERLIN_Z = -150.
#          x     z    height lean
TOWERS = ((-8.6, 3.0, 31., 4.2), (8.8, 1.5, 28., -4.6), (.2, -9.5, 37., 2.6))
FLOORS, SIDES = 66, 48            # letters per flame tower

_parts = []


def add(points, rgb, size, born, kind=BUILDING, extra=None, solid=True, mirror=True):
    """Adds letters. `born` is the moment each one flies into place."""
    points = np.asarray(points, np.float32).reshape(-1, 3)
    n = len(points)

    def fill(value, dtype=np.float32):
        return np.broadcast_to(np.ravel(np.asarray(value, dtype)), (n,)).copy()

    _parts.append(dict(
        points=points,
        rgb=np.broadcast_to(np.asarray(rgb, np.float32).reshape(-1, 3), (n, 3)).copy(),
        size=fill(size), born=fill(born), kind=fill(kind, np.int32),
        extra=np.zeros((n, 2), np.float32) if extra is None else np.float32(extra).reshape(n, 2),
        solid=fill(solid, np.int32), mirror=fill(mirror, bool)))


# ------------------------------------------------------------------ building

def add_city(center_z, blocks, r0, r1, blocked, born):
    """Small houses with lit windows around the landmark."""
    for _ in range(blocks):
        for _ in range(60):
            a = rng.random() * 6.283
            r = r0 + (r1 - r0) * rng.random() ** .8
            x, z = r * np.cos(a), center_z + r * np.sin(a)
            if not blocked(x, z):
                break
        else:
            continue
        w, d, h = 2 + 3 * rng.random(), 2 + 3 * rng.random(), 1.8 + 5.5 * rng.random() ** 2.2
        wall = []
        for y in np.arange(.4, h, .62):
            for u in np.arange(-w / 2, w / 2 + .01, .52):
                wall += [(x + u, y, z - d / 2), (x + u, y, z + d / 2)]
            for v in np.arange(-d / 2, d / 2 + .01, .52):
                wall += [(x - w / 2, y, z + v), (x + w / 2, y, z + v)]
        wall = np.float32(wall)
        lit = rng.random(len(wall)) < .24
        warm = color(1.15, .74, .32) * (.6 + .8 * rng.random((len(wall), 1)))
        add(wall, np.where(lit[:, None], warm, color(.10, .17, .28)), .50,
            born + .5 * rng.random() + wall[:, 1] * .05)


def add_flame_towers():
    for i, (x, z, height, lean) in enumerate(TOWERS):
        points, h, a = shapes.flame_tower(x, z, height, lean)
        add(points, (.22, .42, .72), .66, -.75 + 1.9 * h + .10 * i, FLAME, np.stack([h, a], -1))


def add_tv_tower():
    points = shapes.tv_tower(0, BERLIN_Z)
    y = points[..., 1]
    a = np.broadcast_to(np.arange(40) * 2 * np.pi / 40, y.shape)
    rgb = np.zeros(points.shape, np.float32) + color(.26, .32, .40)
    antenna = y > 38
    red = np.floor((y[antenna] - 38) / 1.15) % 2 == 0
    rgb[antenna] = np.where(red[:, None], (1.0, .10, .08), (.55, .55, .6))
    add(points, rgb, np.where(antenna, .34, .56), 7.25 + y / 47 * 2.0,
        np.where((y > 25) & (y < 33), SPHERE, SHAFT), np.stack([y, a], -1))


def add_brandenburg_gate():
    x, z, p = -13., BERLIN_Z + 13, []
    for i in range(6):                                          # columns
        for side in (-1.6, 1.6):
            for y in np.arange(.3, 6.4, .34):
                for a in np.arange(8) * np.pi / 4:
                    p.append((x - 6.5 + i * 2.6 + .52 * np.cos(a), y, z + side + .52 * np.sin(a)))
    for y in np.arange(6.4, 8.9, .36):                          # roof
        for u in np.arange(-7.5, 7.51, .38):
            p += [(x + u, y, z - 2.2), (x + u, y, z + 2.2)]
        for v in np.arange(-2.2, 2.21, .38):
            p += [(x - 7.5, y, z + v), (x + 7.5, y, z + v)]
    for u in np.arange(-1.7, 1.71, .3):                         # quadriga
        for y in np.arange(8.9, 10.6 - .5 * abs(u) + .35 * np.cos(u * 5), .3):
            p += [(x + u, y, z - .3), (x + u, y, z + .4)]
    p = np.float32(p)
    fade = .55 + .45 * np.clip(1.3 - p[:, 1:2] / 9, 0, 1)
    add(p, color(1.12, .78, .40) * fade, .42, 8.3 + p[:, 1] * .09)


def add_data_link():
    path, s, _ = shapes.data_link(color(.8, 33.6, -8.5), color(0, 29, BERLIN_Z), 0)
    a = rng.random(len(s)) * 6.283
    ring = np.stack([np.cos(a), np.sin(a), 0 * a], -1)
    path = path + ring * (.22 + .75 * rng.random(len(s))[:, None] ** 2)
    add(path, (.30, .70, 1.5), .50, LAUNCH + s * FLIGHT, LINK, np.stack([s, a], -1), solid=False)


def add_stream(n=9000):
    """Three spirals of letters that travel around the link."""
    s = rng.random(n) ** .9
    r = 2.2 + 9 * rng.random(n) ** 1.4
    a = s * 46 + rng.integers(0, 3, n) * 2.094 + rng.normal(size=n) * .22
    points = link_point(s).T + np.stack([np.cos(a) * r, np.sin(a) * r * .8, 0 * a], -1)
    add(points, (.16, .42, .95), .46, 3.45 + s * FLIGHT, STREAM, np.stack([s, a], -1), False, False)


def add_sea(n=60000):
    x, z = rng.uniform(-95, 95, n), rng.uniform(-205, 75, n)
    add(np.stack([x, 0 * x, z], -1), (.05, .15, .26), .62, -1, SEA, solid=False, mirror=False)


def add_stars(n=2600):
    v = rng.normal(size=(n, 3))
    v[:, 1] = abs(v[:, 1]) * .8 + .12
    v /= np.linalg.norm(v, axis=1)[:, None]
    add(v * 420 + color(0, 0, -75), color(.8, .9, 1.2) * rng.random((n, 1)) ** 3 * 1.6,
        2.6, -1, STAR, solid=False, mirror=False)


def _in_front_of_baku(x, z):
    return (z > 14 and -30 < x < 22 and z > abs(x) * .2) or (abs(x) < 9 and z < -12)


def _in_front_of_berlin(x, z):
    return ((z > BERLIN_Z + 13 and -40 < x < 14)
            or (abs(x + 13) < 11 and abs(z - BERLIN_Z - 13) < 8))


add_flame_towers()
add_city(0, 46, 16, 46, _in_front_of_baku, -.6)
add_city(BERLIN_Z, 46, 17, 46, _in_front_of_berlin, 7.3)
add_tv_tower()
add_brandenburg_gate()
add_data_link()
add_stream()
add_sea()
add_stars()

POINTS, RGB, SIZE, BORN, KIND, EXTRA, SOLID, MIRROR = (
    np.concatenate([part[k] for part in _parts])
    for k in ("points", "rgb", "size", "born", "kind", "extra", "solid", "mirror"))
COUNT = len(POINTS)
LETTER = rng.integers(0, RANDOM, COUNT).astype(np.int32)
for _kind, _set in ((SEA, "~-=_."), (STAR, ".*+")):
    LETTER[KIND == _kind] = rng.choice([INDEX[c] for c in _set], (KIND == _kind).sum())
CHANCE = rng.random(COUNT).astype(np.float32)
DRIFT = rng.normal(size=(COUNT, 3)).astype(np.float32)
REFLECTED = np.nonzero(MIRROR & (CHANCE < .62))[0]


# ----------------------------------------------------------------- animation

def fire_color(heat):
    """Dark red, orange, yellow, almost white."""
    p = np.clip(heat, 0, 1)[..., None]
    ember, red = color(.16, .02, .03), color(1.45, .14, .03)
    orange, white = color(1.7, .62, .06), color(1.75, 1.35, .62)
    return np.where(p < .35, ember + (red - ember) * p / .35,
                    np.where(p < .7, red + (orange - red) * (p - .35) / .35,
                             orange + (white - orange) * (p - .7) / .3)).astype(np.float32)


def _flames(rgb, t, bar):
    m = KIND == FLAME
    h, a = EXTRA[m, 0], EXTRA[m, 1]
    lit = smooth(0, .55, t - 1.55 - h * 1.1)                    # catches fire bottom up
    side = .45 + .55 * np.clip(np.cos(a - 2.1), 0, 1)
    rib = np.where(np.arange(m.sum()) % SIDES % 8 == 0, .45, 1.)
    glass = rgb[m] * (side * (1 - .72 * lit) * rib)[:, None]
    flame = fire_color(shapes.fire(h, a, t)) * (lit * (.62 + .5 * side) * rib)[:, None]
    tower = np.arange(m.sum()) // (FLOORS * SIDES)
    ring = np.array([bell(bar, i, TOWER_NOTES) for i in range(3)])[tower]
    rgb[m] = (glass + flame) * (.86 + .62 * ring)[:, None]


def _tv_tower(rgb, t, bar):
    m = KIND == SHAFT
    rgb[m] *= (.35 + .75 * np.clip(np.cos(EXTRA[m, 1] - 2.5), 0, 1))[:, None] * 1.1
    m = KIND == SPHERE
    y, a = EXTRA[m, 0], EXTRA[m, 1]
    facets = .62 + .38 * np.sign(np.sin(a * 8) * np.sin(y * 3.6))
    windows = np.exp(-((y - 28.2) / .42) ** 2) + .8 * np.exp(-((y - 29.6) / .3) ** 2)
    beam = np.exp(-((((a - t * 1.7) % (2 * np.pi)) - 1.) / .35) ** 2)
    steel = rgb[m] * (facets * (.5 + .9 * np.clip(np.cos(a - 2.5), 0, 1)))[:, None] * 1.25
    rgb[m] = (steel
              + color(1.7, .95, .35) * (windows * (.7 + 1.1 * downbeat(bar)))[:, None] * smooth(9, 9.7, t)
              + color(.6, .9, 1.4) * (beam * .8 * smooth(9.2, 10, t))[:, None])


def _link(rgb, t):
    front = (t - LAUNCH) / FLIGHT
    m = KIND == LINK
    _, _, packet = shapes.data_link(color(0, 0, 0), color(0, 0, 1), t)
    head = np.exp(-np.abs(EXTRA[m, 0] - front) * 42)
    rgb[m] = (rgb[m] * (.16 + .85 * packet + 1.5 * head)[:, None]
              + color(1.2, 1.2, 1.0) * (head * .55)[:, None])
    m = KIND == STREAM
    s = EXTRA[m, 0]
    rgb[m] *= (np.exp(-((s - front + .10) / .22) ** 2) * 1.5 * (1 - smooth(7.2, 8.2, t)))[:, None]
    spark = (CHANCE[m] < .12) * np.exp(-((s - front) / .10) ** 2) * (1 - smooth(7.0, 7.8, t))
    rgb[m] += color(.9, .5, .15) * spark[:, None]


def _sea(points, rgb, t):
    m = KIND == SEA
    x, z = points[m, 0], points[m, 2]
    wave = .5 * np.sin(x * .55 + t * 1.3) + .5 * np.sin(z * .42 - t * 1.1 + x * .2)
    points[m, 1] = wave * .16
    rgb[m] *= (.55 + .9 * np.clip(wave, 0, 1) ** 2)[:, None]
    path = (np.exp(-(x / 7) ** 2) * np.exp(-((z + (t - LAUNCH) / FLIGHT * 158) / 16) ** 2)
            * smooth(3.6, 4.2, t) * (1 - smooth(7, 7.6, t)))    # light of the link on the water
    rgb[m] += color(.25, .6, 1.2) * (path * 1.2)[:, None]


def world(t, bar):
    """Positions, colors and letters of everything at this moment."""
    points, rgb, letter = POINTS.copy(), RGB.copy(), LETTER.copy()
    age = (t - BORN) / .75
    settled = ease_out(age)

    flying = (settled < 1) & (KIND < LINK)                      # letters arrive from all sides
    away = (1 - settled[flying])[:, None]
    points[flying] += DRIFT[flying] * away * color(11, 7, 11) + color(0, 9, 0) * away
    alpha = np.clip(age * 2.2, 0, 1) * (1 + 1.1 * np.exp(-np.clip(age - 1, 0, 9) * 5) * (age > .5))

    _flames(rgb, t, bar)
    rgb[KIND == BUILDING] *= 1 + .35 * downbeat(bar)
    _tv_tower(rgb, t, bar)
    _link(rgb, t)
    _sea(points, rgb, t)
    m = KIND == STAR
    rgb[m] *= (.7 + .3 * np.sin(t * 3 + CHANCE[m] * 40))[:, None]

    frame = int(t * FPS)                                        # new letters search their shape
    change = (((age < 1.15) & (age > 0) & (KIND < LINK))
              | (((CHANCE + frame * .0137) % 1) < .012))
    letter[change] = (letter[change] * 7 + frame // 2 * 31 + np.nonzero(change)[0]) % RANDOM

    if t > 11.6:                                                # both cities fall apart
        gone = smooth(11.9, 13.4, t + CHANCE * .35)
        m = KIND != STAR
        m &= KIND != STREAM
        lift = DRIFT[m] * color(9, 5, 9) + color(0, 34, 0) * (CHANCE[m] + .3)[:, None]
        points[m] += lift * (gone[m] ** 2)[:, None]
        alpha = alpha * np.where(m, 1 - gone, 1)
    rgb *= alpha[:, None]
    return points, rgb, letter


def _put(canvas, screen, size, rgb, letter, solid, mode):
    x, y, distance = screen
    v = (distance > .8) & (x > -60) & (x < WIDTH + 60) & (y > -60) & (y < HEIGHT + 60)
    pixels = LENS * size[v] / distance[v]
    fog = np.clip(np.exp(-(distance[v] - 30) / 150), 0, 1)
    near = np.clip(30 / np.maximum(pixels, 30), 0, 1) ** 1.6
    rgb = rgb[v] * fog[:, None] * near[:, None]
    canvas.letters(x[v], y[v], distance[v], pixels, rgb, letter[v], solid[v], mode)


def draw_world(canvas, t, bar, cam):
    """Draws the cities and their reflection. Returns the number of visible letters."""
    points, rgb, letter = world(t, bar)
    x, y, distance = project(points, cam)
    solid = SOLID.copy()
    solid[(t - BORN) < .5] = 0
    m = KIND == LINK
    rgb[m] *= np.clip(distance[m] / 58, .14, 1)[:, None]
    _put(canvas, (x, y, distance), SIZE, rgb, letter, solid, WRITE_AND_TEST)
    visible = ((distance > 1) & (x > 0) & (x < WIDTH) & (y > 0) & (y < HEIGHT) & (rgb.sum(1) > .02))

    if t < 12.6:
        r = REFLECTED
        q = points[r].copy()
        q[:, 1] = -q[:, 1] - .15
        q[:, 0] += np.sin(q[:, 1] * 1.7 + t * 2.4) * .16 + DRIFT[r, 0] * .10
        dim = rgb[r] * color(.26, .28, .34) * np.exp(q[:, 1:2] / 26)
        _put(canvas, project(q, cam), SIZE[r], dim, letter[r], solid[r], TEST_ONLY)
    return int(visible.sum())
