// Films the live page frame by frame and writes output/living-login.mp4.
//   node make.mjs            the whole video
//   node make.mjs 3 12 42.6  only these seconds, as pictures
//   MUSIC=piano node make.mjs   the version without a beat
import { chromium } from 'playwright';
import { createServer } from 'http';
import { spawnSync } from 'child_process';
import fs from 'fs';
import os from 'os';
import path from 'path';

const FPS = 30, HERE = import.meta.dirname, OUT = path.join(HERE, 'output'), FRAMES = path.join(OUT, 'frames');
const stills = process.argv.slice(2).map(t => Math.round(t * FPS));
const workers = stills.length ? 1 : Math.max(1, Math.min(6, os.cpus().length));
fs.mkdirSync(FRAMES, { recursive: true });

// A tiny web server, so that the stage can reach into the page it films
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.svg': 'image/svg+xml' };
const server = createServer((req, res) => {
  const file = path.join(HERE, path.normalize(new URL(req.url, 'http://x').pathname));
  if (!file.startsWith(HERE + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
  res.writeHead(200, { 'content-type': TYPES[path.extname(file)] || 'application/octet-stream' }).end(fs.readFileSync(file));
}).listen(0, '127.0.0.1');
await new Promise(r => server.once('listening', r));
const url = `http://127.0.0.1:${server.address().port}/film/film.html`;

// Runs inside the page before its own code: time only moves when we say so.
// Timers, animation frames, CSS transitions and animations all follow this one clock.
function ownClock() {
  let now = 0, id = 1, timers = [], frames = [];
  const real = setTimeout, seen = new WeakSet();
  self.FILM = 2.6; // sharper canvas for close-ups
  performance.now = () => now;
  Object.defineProperty(self.crypto, 'subtle', { value: undefined }); // the demo code is enough here
  self.setTimeout = (f, d = 0, ...a) => { timers.push({ id, at: now + (+d || 0), f: () => f(...a) }); return id++; };
  self.clearTimeout = self.clearInterval = i => { timers = timers.filter(t => t.id !== i); };
  self.setInterval = (f, d) => { const me = id++, go = () => { timers.push({ id: me, at: now + d, f: go }); f(); }; timers.push({ id: me, at: now + d, f: go }); return me; };
  self.requestAnimationFrame = f => { frames.push(f); return id++; };
  self.step = dt => {
    now += dt;
    for (;;) { timers.sort((a, b) => a.at - b.at); if (!timers.length || timers[0].at > now) break; timers.shift().f(); }
    const due = frames; frames = []; due.forEach(f => f(now));
    document.getAnimations().forEach(a => {
      if (!seen.has(a)) { seen.add(a); a.pause(); a.currentTime = 0; return; }
      const t = (a.currentTime || 0) + dt;
      if (t >= a.effect.getComputedTiming().endTime) a.finish(); else a.currentTime = t;
    });
    return new Promise(r => real(r, 0));
  };
}

// Every worker plays the film from the start and takes pictures only in its own part
async function film(k) {
  const browser = await chromium.launch();
  const context = await browser.newContext({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2, ignoreHTTPSErrors: true,
    userAgent: 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/143 Safari/537.36' });
  const stage = await context.newPage();
  stage.on('pageerror', e => console.error('Page error:', e.message));
  await stage.addInitScript(ownClock);
  await stage.goto(url, { waitUntil: 'networkidle' });
  const page = stage.frames()[1], step = () => page.evaluate(ms => step(ms), 1000 / FPS);
  await stage.evaluate(() => { start(); return document.fonts.load('600 41px "Space Grotesk"').then(() => 1); });
  await page.evaluate(() => document.fonts.ready.then(() => 1));
  for (let i = 0; i < 8; i++) await step();
  const all = Math.round(await stage.evaluate('DUR') * FPS);
  const from = Math.floor(k * all / workers), to = stills.length ? Math.max(...stills) + 1 : Math.floor((k + 1) * all / workers);
  for (let i = 0; i < to; i++) {
    await stage.evaluate(t => seek(t), i / FPS); await step();
    if (stills.length ? stills.includes(i) : i >= from) await stage.screenshot({ type: 'jpeg', quality: 94,
      path: stills.length ? path.join(OUT, `still-${(i / FPS).toFixed(1)}.jpg`) : path.join(FRAMES, String(i).padStart(4, '0') + '.jpg') });
  }
  await browser.close();
}
const run = (cmd, ...args) => { const r = spawnSync(cmd, args, { cwd: HERE, stdio: 'inherit' }); if (r.status) throw new Error(`${cmd} stopped with an error`); };

console.log(stills.length ? 'Taking pictures' : `Filming with ${workers} browsers, this takes a few minutes`);
await Promise.all([...Array(workers).keys()].map(film));
server.close();
if (!stills.length) {
  run(process.env.PYTHON || 'python3', 'music.py', process.env.MUSIC || 'beat');
  run('ffmpeg', '-v', 'error', '-y', '-framerate', String(FPS), '-i', 'output/frames/%04d.jpg', '-i', 'output/music.wav',
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '18',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-af', 'loudnorm=I=-16:TP=-2', '-ar', '48000',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', 'output/living-login.mp4');
  console.log('Done: output/living-login.mp4');
}
