"""The soundtrack. Melody: "Ode to Joy" by Ludwig van Beethoven (1824), our own arrangement.

Three ticks, midnight, then two phrases of four bars. No samples.
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve

import synth as s
from synth import RATE, LENGTH, TAU, band, boom_low, high, low, noise, play, seconds

MIDNIGHT, BEAT = 3.0, .34
FIRST = ((0, 66, 1), (1, 66, 1), (2, 67, 1), (3, 69, 1), (4, 69, 1), (5, 67, 1), (6, 66, 1), (7, 64, 1),
         (8, 62, 1), (9, 62, 1), (10, 64, 1), (11, 66, 1), (12, 66, 1.5), (13.5, 64, .5), (14, 64, 2))
SECOND = FIRST[:12] + ((12, 64, 1.5), (13.5, 62, .5), (14, 62, 2))
D, A, G, BM = (50, 54, 57, 62), (49, 52, 57, 61), (50, 55, 59, 62), (50, 54, 59, 62)
#          (beat, chord, bass)
HARMONY = ((0, D, 38), (2, A, 33), (4, D, 38), (6, A, 33), (8, BM, 35), (10, A, 33), (12, D, 38), (14, A, 33))
HARMONY2 = ((0, D, 38), (2, A, 33), (4, D, 42), (6, G, 43), (8, BM, 35), (10, G, 43), (12, A, 33), (14, D, 38))


def at(beat):
    return MIDNIGHT + beat * BEAT


def countdown():
    """A tower bell with every digit, a clock between them, the light climbing up."""
    for i, note in enumerate((50, 50, 50)):
        play(s.church_bell(note + 12, 2.4), i, .14, 0, .7)
        play(s.church_bell(note, 2.4), i, .09, 0, .6)
        play(s.taiko(.9, 31), i, .24, 0, .4)
        for j in range(4):
            t = seconds(.05)
            tick = band(noise(len(t)), 2600, 6200) * np.exp(-120 * t) + .5 * np.sin(TAU * (2300 - 500 * (j % 2)) * t) * np.exp(-150 * t)
            play(tick, i + j / 4, .10 if j else .15, (-1) ** j * .3, .35)
    play(s.riser(2.6, 240, 9000), .4, .13, 0, .5)
    for i, note in enumerate((57, 61, 64, 67, 69, 73)):
        play(s.strings(note, 1.0, 2600), 2, .045 * (1 + .1 * i), (-1) ** i * .4, .5)
    for j in range(12):
        play(s.taiko(.2 + .06 * j, 38), 2 + j / 12, .24, 0, .3)


def crackle(start, length, gain, pan=0.):
    n = int(length * RATE)
    x = np.zeros(n)
    for i in s.rng.integers(0, n - 700, int(length * 85)):
        x[i:i + 600] += noise(600) * np.exp(-np.arange(600) / s.rng.uniform(18, 110)) * s.rng.uniform(.2, 1)
    play(high(x, 1400) * np.linspace(0, 1, n) ** .3 * np.linspace(1, 0, n), start, gain, pan, .5)


def fireworks():
    boom_low(MIDNIGHT, 1.25)
    crackle(MIDNIGHT + .25, 2.3, .11)
    shells = ((3, -.6), (4, .6), (5, -.3), (6, .3), (7, -.7), (7.5, .7), (8, 0), (8.5, -.4), (9, .5))
    late = ((16, -.8), (16.5, .8), (19, .8), (20, -.8), (22, .8), (23.5, -.8), (25, -.2), (26, .8),
            (28, -.8), (28.5, .8), (30, -.8), (31, .6), (33, .8), (34, -.8))
    for group, loud in ((shells, .30), (late, .13)):
        for beat, pan in group:
            t = seconds(1.1)
            thump = low(noise(len(t)), 700) * np.exp(-9 * t) + .8 * np.sin(TAU * (48 * t + 2 * (1 - np.exp(-14 * t)))) * np.exp(-6 * t)
            play(thump, at(beat), loud, pan, .7)
            crackle(at(beat) + .3, .9, loud * .16, pan)


def phrase(start, tune, harmony, full):
    for beat, note, length in tune:
        when, d = at(start + beat), length * BEAT
        play(s.church_bell(note + 12, 1.6), when, .10, .1, .5)
        play(s.celesta(note + 24), when, .10, -.25, .6)
        play(s.strings(note, d * .97, 3000), when, .13, .2, .4)
        play(s.strings(note + 12, d * .97, 4200), when, .10 if full else .06, -.2, .5)
        play(s.choir(note, d, .04), when, .11 if full else .06, 0, .8)
        if full:
            play(s.choir(note + 12, d, .04), when, .07, .3, .8)
            play(s.celesta(note + 36), when, .045, .35, .8)
    for beat, chord, bass in harmony:
        when = at(start + beat)
        for i, note in enumerate(chord):
            play(s.choir(note, 2 * BEAT, .05), when, .05, (-1) ** i * .5, .7)
            play(s.strings(note, 2 * BEAT, 1900), when, .05, (-1) ** i * .4, .4)
        for j in range(2):
            play(s.sub(bass, BEAT * .92), when + j * BEAT, .19)
            play(s.strings(bass + 12, BEAT * .9, 1000), when + j * BEAT, .15, 0, .15)
        for j in range(4):
            play(s.strings(chord[(j * 2) % 4] + 12, BEAT * .42, 2200), when + j * BEAT / 2, .05, (-1) ** j * .6, .25)
    for b in range(16):
        play(s.taiko(1 if b % 4 == 0 else .55, 34 if b % 2 == 0 else 41), at(start + b), .46 if b % 2 == 0 else .30, 0, .25)
        if full and b % 2:
            play(s.clap(), at(start + b), .09, 0, .45)
        for j in (0, .5):
            play(s.hat(), at(start + b + j), .05 if j else .03, .4 - j * 1.6, .1)


def sparks():
    """The dust flies into the letters."""
    play(s.riser(1.9, 400, 10000), 6.5, .085, 0, .5)
    for j in range(26):
        play(s.celesta((74, 78, 81, 86, 90, 93)[j % 6] + 12 * (j > 12), .7), 6.4 + 2 * (j / 26) ** .8, .03, s.rng.uniform(-.7, .7), .9)


def ending():
    when = at(32)
    boom_low(when, .8)
    for i, note in enumerate((38, 50, 57, 62, 66, 69, 74)):
        play(s.strings(note, 1.35, 2600), when, .075, (-1) ** i * .4, .7)
        play(s.choir(max(note, 50), 1.3), when, .06, (-1) ** i * .4, .9)
    play(s.sub(38, 1.2), when, .2)
    for j, note in enumerate((74, 78, 81, 86)):
        play(s.church_bell(note, 1.7), when + j * BEAT / 2, .10, -.3 + j * .2, .9)
        play(s.celesta(note + 12, 1.4), when + j * BEAT / 2, .10, .3 - j * .2, .9)


def compose(path):
    s.dry[:] = s.wet[:] = 0
    countdown()
    fireworks()
    phrase(0, FIRST, HARMONY, False)
    phrase(16, SECOND, HARMONY2, True)
    sparks()
    ending()
    t = seconds(2.6)
    room = np.stack([noise(len(t)) * np.exp(-2.6 * t) for _ in range(2)], 1)
    room = band(room, 220, 7500, 1)
    room /= np.sqrt((room ** 2).sum(0))
    echo = np.stack([fftconvolve(s.wet[:, c], room[:, c])[:len(s.dry)] for c in (0, 1)], 1)
    x = (s.dry + .85 * echo)[:LENGTH]
    x = x - .5 * low(x, 110)
    x = x + .45 * band(x, 1200, 6000, 1)
    x *= np.clip((LENGTH - np.arange(LENGTH)) / (.7 * RATE), 0, 1)[:, None]
    x = np.tanh(x * .65 / np.percentile(np.abs(x), 99.6))
    wavfile.write(str(path), RATE, (x / np.abs(x).max() * .89 * 32767).astype(np.int16))


if __name__ == "__main__":
    compose("music.wav")
