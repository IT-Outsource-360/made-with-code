<div align="center">

# Living Login

**Login pages are boring. So we fixed it.**

<img src="preview.gif" width="270" alt="Preview of the video">

54 seconds · 1080 x 1920 · 30 fps · 1 real web page · 0 photos

</div>

## What you see

A light runs around the login window. Every key moves it forward and sends a wave through the background. While you type a password, the background turns away. When you are in, the light has made one full turn.

Then the same happens for everything around a login: two-step sign-in, a new account, the email code, the QR code, recovery codes, a new password and the portal behind it.

![Four scenes from the video](scenes.jpg)

This is not an animation of a login page. It is the page itself, and the video is filmed from it.

## Try the page

You only need a browser. Open [`page/index.html`](page/index.html), or start a small server:

```bash
git clone https://github.com/IT-Outsource-360/made-with-code.git
cd made-with-code/living-login
python3 -m http.server 8000
```

Then go to `http://localhost:8000/page/`. The code is `360360`, and "Fill this in for me" types everything for you. You can also scan the QR code with a real authenticator app: its codes work too.

The page is a design. It has no server, checks no real password and stores no account. The key behind the QR code is public, so never use it for anything real.

## Make the video

You need Node.js 22 or newer, Python 3.10 or newer and `ffmpeg`.

```bash
npm install
npx playwright install chromium
pip install -r requirements.txt
node make.mjs
```

The finished video is saved as `output/living-login.mp4`. It takes about three minutes on four CPU cores. No graphics card is needed, but the fonts load from Google Fonts, so stay online.

Only want to see a few moments? This saves them as pictures:

```bash
node make.mjs 3.8 12 14.8 42.9
```

## How it works

| File | What it does |
| :--- | :--- |
| [`page/index.html`](page/index.html) | All screens and the whole look |
| [`page/app.js`](page/app.js) | The light, the background, the checks and the way from screen to screen |
| [`film/plan.js`](film/plan.js) | Start here for the video: every key press, caption and camera move with its time |
| [`film/film.html`](film/film.html) | The stage: camera, captions and the ending |
| [`make.mjs`](make.mjs) | Films the page frame by frame and builds the video |
| [`music.py`](music.py) | Composes the soundtrack |

**The arrow comes from our logo.** It travels along an SVG path around the form. How far it goes depends on how much you have filled in.

**The background is made of hundreds of small bars.** Each one turns to the field you are using. For a password it turns a quarter further, and the bars form rings that look away. Light spreads from the arrow as a ring that every bar can feel.

**Time belongs to the film.** The page gets its own clock, so timers and animations move exactly one frame at a time. That is why the video is smooth on any computer.

**Picture and music share one plan.** The typing sounds are read from `plan.js`, and both full turns fall on the first beat of a bar. There are no samples: every sound is a sine wave or filtered noise. `MUSIC=piano node make.mjs` makes a version without a beat.

## Make it yours

- Change the captions, the typing and the camera in `film/plan.js`.
- Change the colors at the top of `page/index.html`, and the colors of the bars in `ramp` in `page/app.js`.
- Replace our logo in `page/index.html` and `film/logo.svg`, and the last lines in `film/film.html`.
- To use the page for real, connect the forms in `page/app.js` to your own server. All checks must happen there.

---

Built by [IT Outsource 360](https://itoutsource360.com) · [All videos](../README.md) · Fonts: [Space Grotesk](https://github.com/floriankarsten/space-grotesk) and [Inter](https://github.com/rsms/inter) · Google and Microsoft logos belong to their owners

If you like it, give the repository a star ⭐
