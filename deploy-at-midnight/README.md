<div align="center">

# Deploy at Midnight

**Everyone counts down to the new year. So do we.**

<img src="preview.gif" width="270" alt="Preview of the video">

20 seconds · 1080 x 1920 · 30 fps · 0 photos

</div>

## What you see

Snow, lights and a crowd that counts down the last seconds of the year. High above them only one window is lit. Behind it a programmer runs the tests, saves a backup and waits for zero.

Then one key. The code leaves the monitor, flies out of the window and becomes the fireworks.

![Four scenes from the video](scenes.jpg)

Everything is made of letters: the people, the houses, the snow and the sky.

## Run it

You need Python 3.10 or newer, `gcc` and `ffmpeg`. On Ubuntu: `sudo apt install gcc ffmpeg libcairo2`

```bash
git clone https://github.com/IT-Outsource-360/made-with-code.git
cd made-with-code/deploy-at-midnight
pip install -r requirements.txt
python deploy.py
```

The finished video is saved as `output/deploy-at-midnight.mp4`. It takes about five minutes on two CPU cores. No graphics card is needed.

Only want to see a few moments? This saves them as pictures:

```bash
python film.py 2 7 12 15
```

## How it works

| File | What it does |
| :--- | :--- |
| [`deploy.py`](deploy.py) | Start here. The story: every shot, every line of text and its time |
| [`people.py`](people.py) | Builds bodies out of letters and moves them |
| [`cast.py`](cast.py) | Who is in the film and what everybody does |
| [`world.py`](world.py) | The street, the city, the room and the terminal |
| [`camera.py`](camera.py) | Seven shots |
| [`fireworks.py`](fireworks.py) | The code that leaves the monitor, and the fireworks |
| [`captions.py`](captions.py) | Titles, the countdown and the logo |
| [`renderer.py`](renderer.py), [`glyphs.c`](glyphs.c) | Draw the letters as light and add the glow |
| [`music.py`](music.py) | Composes the soundtrack |
| [`film.py`](film.py) | Light, snow, and putting the frames together |
| [`config.py`](config.py) | Size, fonts and colors |
| `motion.npz` | Recorded human movement |

**A body is one soft shape.** Arms, legs, a jacket and a head are simple forms that melt into each other. Letters spread evenly over the surface and follow the bones. Near an elbow a letter listens to two bones, so the sleeve bends softly.

**The movement is real.** Typing, laughing, drinking and jumping were recorded with real people in a motion capture studio. The code only blends the recordings: for example, the legs of a jump with the arms of a cheer.

**Light tells the story.** Every letter on a person knows which way it looks. The monitor, the desk lamp, the countdown screen and each firework light it from their own place.

**One second is one bar.** The melody is "Shchedryk" by Mykola Leontovych (1916), known as Carol of the Bells, in our own arrangement. Before zero the music stops, so you can hear the key. There are no samples: bells, choir, keyboard and cheering are sine waves, saws and noise.

## Make it yours

- Change the texts and their times in `deploy.py`.
- Change the lines of the terminal in `film.py`, in `screen_text`.
- Invite more guests in `cast.py`: a place, a recording and a jacket.
- Replace `logo.svg` with your own logo, and the name next to it in `captions.py`.

## Thanks

The data used in this project was obtained from [mocap.cs.cmu.edu](http://mocap.cs.cmu.edu). The database was created with funding from NSF EIA-0196217. We used the [BVH version](https://github.com/una-dinosauria/cmu-mocap) by Bruce Hahne.

---

Built by [IT Outsource 360](https://itoutsource360.com) · [More videos](../README.md) · Fonts: [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) and [Space Grotesk](https://github.com/floriankarsten/space-grotesk)

If you like it, give the repository a star ⭐
