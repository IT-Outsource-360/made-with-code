<div align="center">

# Baku to Berlin

**Happy New Year 2027 from the IT Outsource 360 team**

<img src="preview.gif" width="270" alt="Preview of the video">

20 seconds · 1080 x 1920 · 30 fps · 118,826 letters · 0 photos

</div>

## What you see

The Flame Towers of Baku catch fire, a data link takes off, flies over the sea and lands in the Berlin TV Tower. Then both cities fall apart into letters, and the letters become our logo and 2027.

![Four scenes from the video](scenes.jpg)

Everything is made of characters: buildings, water, stars, snow and fire. The code at the bottom of the video is real. It is [`new_year.py`](new_year.py), and it scrolls together with the scene it draws.

## Run it

You need Python 3.10 or newer, `gcc` and `ffmpeg`. On Ubuntu: `sudo apt install gcc ffmpeg libcairo2`

```bash
git clone https://github.com/IT-Outsource-360/made-with-code.git
cd made-with-code/baku-to-berlin
pip install -r requirements.txt
python new_year.py
```

The finished video is saved as `output/happy-new-year-2027.mp4`. It takes about two minutes on two CPU cores. No graphics card is needed.

Only want to see a few moments? This saves them as pictures:

```bash
python film.py 3 7.5 10 17
```

## How it works

| File | What it does |
| :--- | :--- |
| [`new_year.py`](new_year.py) | Start here. The formulas of the towers, the fire, the data link and the logo |
| [`scene.py`](scene.py) | Builds both cities, the sea and the stars, and moves them |
| [`camera.py`](camera.py) | One camera move from Baku to Berlin without a cut |
| [`rhythm.py`](rhythm.py) | Connects the picture to the music |
| [`finale.py`](finale.py) | Snow, the logo and the burning 2027 |
| [`captions.py`](captions.py) | Services, the greeting and the running code |
| [`renderer.py`](renderer.py), [`glyphs.c`](glyphs.c) | Draw the letters as light and add the glow |
| [`music.py`](music.py) | Composes the soundtrack |
| [`film.py`](film.py) | Puts the frames together and writes the video |
| [`config.py`](config.py) | Size, fonts and colors |

**A tower is one formula.** Its width changes with height, and a small push to the side bends the tip like a flame. The fire is two sine waves and a palette from dark red to almost white.

**Letters are light.** Each letter is a point in 3D. The C code adds its brightness to the picture, so many small letters together start to glow. A depth buffer hides what is behind a building.

**The picture listens to the music.** One bar lasts exactly one second. The four notes of the bell melody light up the three towers, and at the end each digit of 2027 has its own bell.

**The music has no samples.** Bells, strings, choir and drums are sine waves, saws and noise. The melody is "Shchedryk" by Mykola Leontovych (1916), known as Carol of the Bells, in our own arrangement.

## Make it yours

- Change the greeting and the services in `captions.py`.
- Replace `logo.svg` with your own logo, and the name next to it in `finale.py`.
- Move the camera in `camera.py`: every line is a time, a position and a point to look at.
- Change the size of a tower in `scene.py`, or its shape in `new_year.py`.

---

Built by [IT Outsource 360](https://itoutsource360.com) · [All videos](../README.md) · Fonts: [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) and [Space Grotesk](https://github.com/floriankarsten/space-grotesk)

If you like it, give the repository a star ⭐
