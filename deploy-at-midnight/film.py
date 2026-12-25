"""Puts every frame together and writes the video.

    python deploy.py              the whole film with music
    python film.py 2 7 13 17      only these seconds, as pictures
"""
import subprocess
import sys

import cv2
import numpy as np

import captions
import cast
import fireworks
import music
import world
from camera import FLOOR, shot, view
from config import FPS, HEIGHT, HERE, WIDTH, color, rng
from deploy import MIDNIGHT, STEPS
from renderer import INDEX, RANDOM, WRITE_AND_TEST, Canvas

OUTPUT = HERE / "output"
GREEN, CYAN, GRAY, WHITE = color(.35, 1.7, .8), color(.45, 1.1, 1.9), color(.42, .50, .62), color(1.3, 1.4, 1.5)


class Scene:
    """Collects letters from everywhere and draws them in one go."""

    def __init__(self, cam):
        self.cam, self.parts = cam, []

    def add(self, points, rgb, letter, size, solid=1, normal=None):
        x, y, d = self.cam.project(np.float32(points))
        v = (d > .25) & (x > -50) & (x < WIDTH + 50) & (y > -50) & (y < HEIGHT + 50)
        if normal is not None:                                  # skip what looks away from us
            v &= ((points - np.float32(self.cam.position)) * normal).sum(1) < 0
        n = int(v.sum())
        if n:
            self.parts.append((x[v], y[v], d[v], np.broadcast_to(np.float32(size), (len(x),))[v],
                               np.float32(rgb)[v], np.int32(letter)[v],
                               np.broadcast_to(np.int32(solid), (len(x),))[v]))

    def draw(self, canvas, fog):
        x, y, d, size, rgb, letter, solid = (np.concatenate(p) for p in zip(*self.parts))
        pixels = self.cam.lens * size / d
        near = np.clip(38 / np.maximum(pixels, 38), 0, 1) ** 1.5
        far = np.exp(-np.maximum(d - 15, 0) / fog)
        canvas.letters(x, y, d, pixels, rgb * (near * far)[:, None], letter, solid, WRITE_AND_TEST, .05)


def flicker(group, frame, share=.012):
    letter = group.letter.copy()
    m = np.nonzero((group.chance + frame * .0137) % 1 < share)[0]
    letter[m] = (letter[m] * 7 + frame // 2 * 31 + m) % RANDOM
    return letter


def shine(points, normal, rgb, lamps, ambient, cam):
    """Light on a person: lamps are (position, color, reach)."""
    light = np.zeros_like(points) + np.float32(ambient)
    for position, glow, reach in lamps:
        to = np.float32(position) - points
        d = np.linalg.norm(to, axis=1)
        facing = np.clip((normal * to).sum(1) / d * .85 + .15, 0, 1)
        light += np.float32(glow) * (facing / (1 + (d / reach) ** 2))[:, None]
    to = np.float32(cam.position) - points
    edge = 1 - np.abs((normal * to).sum(1) / np.linalg.norm(to, axis=1))
    return rgb * light * (1 + .9 * edge ** 3)[:, None]


# -------------------------------------------------------------------- parts

def countdown(group, box, t, scene, size):
    left = int(np.ceil(MIDNIGHT - t))
    text = str(left) if left > 0 else ("0" if t < MIDNIGHT + .6 else "2027")
    mask = _digits(text, box["w"], box["h"], size if len(text) < 3 else int(size * .55))
    beat = np.exp(-5 * (t % 1))
    base = color(.55, 1.15, 1.9) if t < MIDNIGHT else color(1.9, 1.25, .5)
    rgb = color(.025, .045, .085) + base * (mask.ravel() * (.75 + .6 * beat))[:, None]
    scene.add(group.points, rgb, flicker(group, int(t * FPS)), group.size, group.solid)
    return base * (.75 + .6 * beat)


_seen = {}


def _digits(text, w, h, size):
    if (text, w) not in _seen:
        _seen[text, w] = world.raster(text, w, h, size)
    return _seen[text, w]


def outside(scene, t, screen_light, flash):
    """The street with all its guests."""
    frame = int(t * FPS)
    s = world.street
    rgb = s.rgb * (1 + .25 * flash.mean())
    ground = s.extra > 0
    z = s.points[:, 2]
    rgb[ground] += (np.float32(screen_light) * .16 * np.exp(-z[ground, None] / 9) + color(.10, .06, .02)
                    + flash * .07)
    away = np.linalg.norm(s.points[ground] - np.float32(scene.cam.position), axis=1)
    rgb[ground] *= np.clip((away - 1) / 11, .12, 1)[:, None]
    rgb[~ground] += flash * .035
    scene.add(s.points, rgb, flicker(s, frame), s.size, s.solid)
    b = world.bulbs
    scene.add(b.points, b.rgb * (.75 + .25 * np.sin(t * 3 + b.extra))[:, None], b.letter, b.size, 0)

    sky = flash * .75
    for guest in cast.crowd:
        points, normal = guest.pose(t)
        x, z = guest.place[0], guest.place[2]
        lamps = [((0, 6.5, 0), screen_light * 1.15, 9.), ((x * .6, 7., z + 1.5), color(1.25, .80, .40), 5.),
                 ((x * .5, 30, z - 14), sky * 2.2, 40.)]
        scene.add(points, shine(points, normal, guest.body.rgb, lamps, (.13, .15, .22), scene.cam),
                  (guest.body_letter + (frame // 3) * (guest.body_chance < .03)) % RANDOM,
                  guest.body.size * guest.scale, 1, normal)


for _g in cast.crowd:
    _g.body_letter = rng.integers(0, RANDOM, _g.body.count)
    _g.body_chance = rng.random(_g.body.count)
_hero_letter = rng.integers(0, RANDOM, cast.programmer.count)
_hero_chance = rng.random(cast.programmer.count)


def screen_text(t):
    """What the terminal shows. The same steps as in deploy.py."""
    lines = [("~/new-year $ ./deploy.sh", WHITE)]
    fill = ("api", "web", "login", "orders", "payments", "email")
    start, _, _, done = STEPS[0]
    lines.append(("running tests", CYAN))
    for i, name in enumerate(fill):
        if t > start - .6 + i * (done - start + .4) / 6:
            lines.append((f"  ok  {name}", GREEN))
    for (start, name, result, done), text in zip(STEPS[1:3], ("saving backup", "building")):
        if t > start:
            p = np.clip((t - start) / (done - start), 0, 1)
            bar = "#" * int(p * 14) + "." * (14 - int(p * 14))
            lines.append((f"{text:<14}[{bar}]", GREEN if p >= 1 else CYAN))
    if t > STEPS[3][0]:
        lines.append(("", CYAN))
        lines.append(("deploy to production? [enter]" + ("_" if int(t * 4) % 2 else ""), WHITE))
    if t > MIDNIGHT:
        lines.append(("deployed. 0 errors.", GREEN))
    return lines


def inside(scene, t, flash):
    """The room and the programmer."""
    frame = int(t * FPS)
    cam_inside = scene.cam.position[2] < -.7
    glow = color(.74, .98, 1.28) * (1 + .15 * np.sin(t * 7)) * (1 + 1.8 * np.exp(-3 * max(0, t - MIDNIGHT)) * (t >= MIDNIGHT))
    m = world.MONITOR
    lamps = [((m["x"], m["y"], m["z"] - .10), glow * 1.75, .75), ((-1.6, FLOOR + 2.2, -4.4), color(1.1, .66, .36) * 1.0, 2.8),
             ((.90, FLOOR + 1.22, -.95), color(1.5, .95, .50) * .85, .8),
             ((-1.0, FLOOR + 3.2, 1.2), color(.30, .42, .75) * .55 + flash * 1.1, 3.2)]

    r = world.room
    d = np.linalg.norm(r.points - np.float32([m["x"], m["y"], m["z"] - .15]), axis=1)
    lit = np.float32(glow) * (.55 / (1 + (d / .55) ** 2))[:, None] * (r.points[:, 2] < m["z"] + .02)[:, None]
    rgb = r.rgb * (1 + lit * 2.2) + lit * .10 + flash * .05 * np.exp(r.points[:, 2:3] / 1.2)
    scene.add(r.points, rgb, r.letter, r.size, r.solid)

    points, normal = cast.at_work(t)
    letter = (_hero_letter + (frame // 3) * (_hero_chance < .02)) % RANDOM
    skin = shine(points, normal, cast.programmer.rgb, lamps, (.10, .12, .18), scene.cam)
    scene.add(points, skin, letter, cast.programmer.size, 1, normal)

    g = world.tree
    blink = np.where(g.extra < 0, .55, .35 + 1.1 * (g.extra == int(t * 2) % 3))
    scene.add(g.points, g.rgb * blink[:, None], g.letter, g.size, g.solid)
    k = world.keyboard
    typing = t < MIDNIGHT - 1.3
    press = ((k.extra * 7 + frame // 3 * 11) % 23 < 1.5) & typing
    enter = np.isin(k.extra, (43, 44, 29, 28)) & (t > STEPS[3][0])
    pulse = 1.4 + 1.2 * np.sin(t * 9) + 6 * np.exp(-4 * abs(t - MIDNIGHT))
    scene.add(k.points, k.rgb * (.42 + 2.2 * press)[:, None] + (GREEN * pulse) * enter[:, None], k.letter, k.size, 1)

    if cam_inside:
        points, rgb, letter, size = world.terminal(screen_text(t))
        scene.add(points, rgb * (1 + 2 * np.exp(-3 * max(0, t - MIDNIGHT)) * (t >= MIDNIGHT)), letter, size, 0)
        a = np.arange(26)                                       # steam over the mug
        rise = (a / 26 + t * .35) % 1
        steam = np.stack([.62 + .015 * np.sin(rise * 9 + t * 2 + a), world.DESK + .12 + rise * .22,
                          -1.12 + .012 * np.cos(rise * 7 + a)], -1)
        scene.add(steam, color(.5, .6, .75) * (.5 * np.sin(np.pi * rise))[:, None], 0 * a + INDEX["~"], .018, 0)


_flake = rng.random((2600, 5))


def snow(scene, t):
    """Snow in a box that travels with the camera, only outside the house."""
    box = np.array([22, 16, 22])
    fall = np.stack([.35 * np.sin(t + _flake[:, 3] * 9), -t * (1.0 + _flake[:, 4]), .2 * t + 0 * _flake[:, 0]], -1)
    p = (_flake[:, :3] * box + fall - scene.cam.position) % box - box / 2 + scene.cam.position
    m = (p[:, 2] > .3) & (np.linalg.norm(p - scene.cam.position, axis=1) > 1.2)
    letter = np.where(_flake[:, 4] < .5, INDEX["*"], INDEX["."])
    scene.add(p[m], (color(.62, .72, .9) * (.4 + .6 * _flake[:, 3:4]))[m], letter[m], .055, 0)


_h, _w = HEIGHT // 4, WIDTH // 4
_v = np.linspace(0, 1, _h, dtype=np.float32)[:, None, None]
_night = color(.010, .016, .040) * (1 - _v) + color(.024, .040, .088) * _v


# -------------------------------------------------------------------- frames

def draw(frame):
    t = frame / FPS
    cam, now = view(t), shot(t)
    canvas, scene = Canvas(), Scene(cam)
    party = now == "party"
    shells = fireworks.over_street if party else fireworks.over_city
    flash = np.minimum(fireworks.light(shells, t), 2.2) if t > MIDNIGHT else np.zeros(3, np.float32)

    if now in ("street", "party"):
        light = countdown(world.screen, world.SCREEN, t, scene, 34)
        outside(scene, t, light, flash)
        f = world.facade_window
        scene.add(f.points, f.rgb * (1 + flash * .3), f.letter, f.size)
        inside(scene, t, flash)
        snow(scene, t)
    else:
        s = world.skyline
        scene.add(s.points, s.rgb + flash * .05, flicker(s, frame), s.size)
        countdown(world.tower, world.TOWER, t, scene, 21)
        inside(scene, t, flash)
        snow(scene, t)
    if t > MIDNIGHT:
        if not party:
            for points, rgb, letter, size in fireworks.launch(t):
                scene.add(points, rgb, letter, size, 0)
        for shell in shells:
            for points, rgb, letter, size in shell.draw(t):
                scene.add(points, rgb, letter, size, 0)

    scene.draw(canvas, 60. if party or now == "street" else 160.)
    picture = canvas.develop(np.broadcast_to(_night + flash * .020, (_h, _w, 3)).astype(np.float32))
    captions.draw_titles(picture, t)
    captions.draw_steps(picture, t)
    captions.draw_ending(picture, t)
    return (np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)


def render(seconds, fps=FPS):
    OUTPUT.mkdir(exist_ok=True)
    song, video, frames = OUTPUT / "music.wav", OUTPUT / "deploy-at-midnight.mp4", seconds * fps
    print("Writing the music")
    music.compose(song)

    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(fps), "-i", "-",
         "-i", str(song),
         "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-af", "loudnorm=I=-14:TP=-1.2", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
         "-t", str(seconds), "-movflags", "+faststart", str(video)],
        stdin=subprocess.PIPE)
    for i in range(frames):
        ffmpeg.stdin.write(draw(i).tobytes())
        print(f"\rFrame {i + 1} of {frames}", end="", flush=True)
    ffmpeg.stdin.close()
    print()
    if ffmpeg.wait():
        raise SystemExit("ffmpeg could not write the video")
    print(video)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    OUTPUT.mkdir(exist_ok=True)
    for second in sys.argv[1:]:
        path = OUTPUT / f"frame-{second}.jpg"
        cv2.imwrite(str(path), draw(int(float(second) * FPS))[..., ::-1])
        print(path)
