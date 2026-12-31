<div align="center">

# Berlin Countdown

**Happy New Year 2027 from the IT Outsource 360 team**

<img src="preview.gif" width="270" alt="Preview of the video">

15.5 seconds · 1080 x 1920 · 60 fps · 0 photos · 0 samples

</div>

## What you see

A light climbs the Berlin TV Tower with 3, 2, 1. At midnight the tip of the tower explodes into fireworks, and the sparks fly together into "Happy New Year 2027". Below stand the Brandenburg Gate, the Victory Column, the Berlin Cathedral and the Reichstag, and the Spree mirrors all of it.

![Four scenes from the video](scenes.jpg)

The code in the lower half is real. It is [`new_year_berlin.py`](new_year_berlin.py), the file that you run to make the video.

## Run it

You need Python 3.10 or newer and `ffmpeg`. On Ubuntu: `sudo apt install ffmpeg libcairo2`

```bash
git clone https://github.com/IT-Outsource-360/made-with-code.git
cd made-with-code/berlin-countdown
pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python new_year_berlin.py
```

The finished video is saved as `output/berlin_2027.mp4`. It takes about nine minutes on four CPU cores. No graphics card is needed.

Only want to see a few moments? This saves them as pictures:

```bash
python new_year_berlin.py 1.5 3.4 7.4 9.6
```

## How it works

| File | What it does |
| :--- | :--- |
| [`new_year_berlin.py`](new_year_berlin.py) | Start here. The whole night in 16 lines |
| [`berlin.py`](berlin.py) | Fireworks, sparks, letters, the river, the code window and the video file |
| [`skyline.py`](skyline.py) | Draws every building as a dark shape and a list of small lights |
| [`ode.py`](ode.py) | Arranges the music and the sound of the fireworks |
| [`synth.py`](synth.py) | The instruments: bells, strings, choir, drums |

**One firework is one formula.** Every star starts as a point on a sphere. Air slows it down, gravity pulls it, and its trail is the same star a few moments earlier.

**Sparks know where to go.** Each spark has a place inside a letter. It hangs in the air for a moment, then flies there on a curve.

**The river is a real mirror.** The finished sky and city are flipped, squeezed and bent by waves, so every firework also appears in the water.

**The music has no samples.** Bells, strings, choir, drums and fireworks are sine waves, saws and noise. The melody is "Ode to Joy" by Ludwig van Beethoven (1824), in our own arrangement. The letters are complete exactly when the second phrase begins.

## Make it yours

- Change the greeting and the year in `new_year_berlin.py`.
- Replace `logo.svg` with your own logo, and the website address in `berlin.py`.
- Add a building in `skyline.py`: draw its shape, then its lines of light.
- Change the place, size and color of each firework in `Shell.midnight` in `berlin.py`.

---

Built by [IT Outsource 360](https://itoutsource360.com) · [All videos](../README.md) · Fonts: [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono), [Space Grotesk](https://github.com/floriankarsten/space-grotesk), [Lobster Two](https://fonts.google.com/specimen/Lobster+Two) and [Oleo Script](https://fonts.google.com/specimen/Oleo+Script)

If you like it, give the repository a star ⭐
