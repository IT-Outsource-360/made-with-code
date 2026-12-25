"""Puts every frame together and writes the video.

    python new_year.py            the whole film with music
    python film.py 3 7.5 16       only these seconds, as pictures
"""
import subprocess
import sys

import cv2
import numpy as np

import captions
import finale
import music
import scene
from camera import camera
from config import FPS, FRAMES, HEIGHT, HERE, WIDTH
from renderer import Canvas
from rhythm import story_time

OUTPUT = HERE / "output"


def draw(frame):
    bar = frame / FPS                       # music: one bar is one second
    t = float(story_time(bar))              # story: slows down and speeds up with it
    canvas, count = Canvas(), 0

    if t < 13.6:
        count += scene.draw_world(canvas, t, bar, camera(t))
    finale.draw_snow(canvas, t)
    count += finale.draw_logo(canvas, t)
    count += finale.draw_digits(canvas, t, bar, scene.fire_color)

    picture = canvas.develop()
    finale.sharpen_logo(picture, t)
    captions.draw_services(picture, t, bar)
    captions.draw_code(picture, t, count)
    captions.draw_greeting(picture, t, bar, frame)
    return (np.clip(picture, 0, 1) * 255 + .5).astype(np.uint8)


def render(frames=FRAMES, fps=FPS):
    OUTPUT.mkdir(exist_ok=True)
    song, video = OUTPUT / "music.wav", OUTPUT / "happy-new-year-2027.mp4"
    print("Writing the music")
    music.compose(song)

    ffmpeg = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{WIDTH}x{HEIGHT}", "-r", str(fps), "-i", "-",
         "-i", str(song),
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-af", "loudnorm=I=-14:TP=-1.2", "-ar", "48000", "-c:a", "aac", "-b:a", "256k",
         "-t", str(frames / fps), "-movflags", "+faststart", str(video)],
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
