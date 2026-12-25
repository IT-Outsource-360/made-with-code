"""The soundtrack, made from sine waves, saws and noise. No samples.

Melody: "Shchedryk" by Mykola Leontovych (1916), known as Carol of the Bells.
Our own arrangement. One bar of 3/4 lasts exactly one second, so every number
of the countdown is one bar. Before zero there is silence, one key, and the sky.
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

from deploy import MIDNIGHT, SECONDS, STEPS
from fireworks import CITY_SHOW, STREET_SHOW

RATE = 48000
LENGTH = SECONDS * RATE
TAU = 2 * np.pi

rng = np.random.default_rng(7)
dry = np.zeros((LENGTH + RATE * 4, 2))
wet = np.zeros_like(dry)                    # everything here goes to the reverb

#         (beat, note, length): B flat, A, B flat, G
MOTIF = ((0, 70, 1/3), (1/3, 69, 1/6), (1/2, 70, 1/6), (2/3, 67, 1/3))
BASS = (43, 41, 39, 38)                     # G, F, E flat, D
CHORDS = ((55, 58, 62), (53, 58, 62), (51, 55, 58), (50, 55, 58))


# --------------------------------------------------------------------- tools

def seconds(d):
    return np.arange(int(d * RATE)) / RATE


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def noise(n):
    return rng.standard_normal(n)


def low(x, cut, order=2):
    return sosfilt(butter(order, cut, "low", fs=RATE, output="sos"), x, axis=0)


def high(x, cut, order=2):
    return sosfilt(butter(order, cut, "high", fs=RATE, output="sos"), x, axis=0)


def band(x, a, b, order=2):
    return sosfilt(butter(order, [a, b], "band", fs=RATE, output="sos"), x, axis=0)


def envelope(n, attack, release):
    e = np.ones(n)
    a, r = max(1, int(attack * RATE)), max(1, int(release * RATE))
    e[:a] *= np.linspace(0, 1, a)
    e[-r:] *= np.linspace(1, 0, r) ** 1.5
    return e


def play(sound, at, gain=1., pan=0., reverb=.2):
    i = int(at * RATE)
    sound = sound[:len(dry) - i]
    stereo = sound[:, None] * gain * np.array([np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)])
    dry[i:i + len(sound)] += stereo
    wet[i:i + len(sound)] += stereo * reverb


# --------------------------------------------------------------- instruments

def celesta(note, d=1.1):
    t, f = seconds(d), pitch(note)
    return (np.sin(TAU * f * t) * np.exp(-4.2 * t)
            + .42 * np.sin(TAU * f * 4 * t) * np.exp(-11 * t)
            + .12 * np.sin(TAU * f * 10.1 * t) * np.exp(-30 * t)) * np.minimum(1, t * 900)


def church_bell(note, d=2.8):
    t, f = seconds(d), pitch(note)
    partials = ((.5, .35, 1.2), (1, 1, 1.7), (1.19, .32, 2.6), (2, .5, 2.8),
                (2.74, .26, 4), (3.76, .16, 6), (5.4, .08, 9))
    return sum(a * np.sin(TAU * f * q * t) * np.exp(-k * t)
               for q, a, k in partials) * np.minimum(1, t * 500)


def _saws(note, t, detune, vibrato):
    """A few slightly different players on the same note."""
    return sum(2 * ((pitch(note + k) * vibrato(k) * t + rng.random()) % 1) - 1
               for k in detune) / len(detune)


def strings(note, d, cut=2600):
    t = seconds(d + .06)
    x = _saws(note, t, (-.06, 0, .07), lambda k: 1 + .0009 * np.sin(TAU * 5.4 * t + k * 50))
    return low(x, cut) * envelope(len(t), .012, .07)


def choir(note, d, attack=.12):
    """Saws through the resonances of an open "ah"."""
    t = seconds(d + .35)
    x = _saws(note, t, (-.10, -.03, .04, .11), lambda k: 1 + .002 * np.sin(TAU * (4.8 + k) * t))
    voice = (band(x, 500, 1000) * 1.2 + band(x, 1050, 1450) * .7
             + band(x, 2400, 3100) * .28 + low(x, 420) * .5)
    return voice * envelope(len(t), attack, .35)


def sub(note, d):
    t, f = seconds(d), pitch(note)
    return np.tanh(1.4 * (np.sin(TAU * f * t) + .25 * np.sin(2 * TAU * f * t))) \
        * envelope(len(t), .01, .08)


def taiko(gain=1, note=34):
    t = seconds(.8)
    return (np.sin(TAU * (pitch(note) * t + 3.2 * (1 - np.exp(-22 * t)))) * np.exp(-5.5 * t)
            + .3 * low(noise(len(t)), 1400) * np.exp(-26 * t)) * gain


def hat():
    t = seconds(.045)
    return high(noise(len(t)), 7500) * np.exp(-70 * t)


def riser(d, a, b, steps=16):
    """Noise that climbs from a to b."""
    n = int(d * RATE)
    x, u, out = noise(n), np.linspace(0, 1, n), np.zeros(n)
    for i in range(steps):
        center = a * (b / a) ** ((i + .5) / steps)
        weight = np.exp(-((u - (i + .5) / steps) * steps / 1.3) ** 2)
        out += band(x, center * .7, min(center * 1.4, 20000)) * weight
    return out * u ** 1.8


# ------------------------------------------------------------------- phrases

def boom(at, gain=1):
    t = seconds(2.4)
    play(np.sin(TAU * (34 * t + 3.4 * (1 - np.exp(-8 * t)))) * np.exp(-2.2 * t) * gain, at, 1, 0, .25)
    play(low(noise(len(t)), 900) * np.exp(-5 * t) * .35 * gain, at, 1, 0, .6)


def motif(bar, gain, instrument, transpose=0, reverb=.5, width=.25, hold=None):
    for j, (beat, note, length) in enumerate(MOTIF):
        note += transpose
        sound = instrument(note) if hold is None else instrument(note, length * hold)
        play(sound, bar + beat, gain * (1.12 if j == 0 else 1), (-1) ** j * width, reverb)


def hats(bar, strong, weak):
    for j in range(6):
        play(hat(), bar + j / 6, strong if j % 2 == 0 else weak, (-1) ** j * .45)


# ------------------------------------------------------------ sounds of the film

def heart(gain=1.):
    """Two soft beats."""
    t = seconds(.5)
    one = np.sin(TAU * (42 * t + 2.2 * (1 - np.exp(-26 * t)))) * np.exp(-10 * t)
    out = one.copy()
    k = int(.17 * RATE)
    out[k:] += .6 * one[:-k]
    return out * gain


def key(at, gain):
    """One key of the keyboard: down and up."""
    for shift, g, f in ((0, 1., 1900), (.07, .35, 2700)):
        t = seconds(.03)
        x = band(noise(len(t)), 1600, 6500) * np.exp(-200 * t) + .4 * np.sin(TAU * f * (1 + .2 * rng.random()) * t) * np.exp(-260 * t)
        play(x, at + shift, gain * g * rng.uniform(.6, 1.1), rng.uniform(-.3, .3), .12)


def crowd(d, joy):
    """Many voices far away. joy = 0 is talking, 1 is cheering."""
    t = seconds(d)
    out = np.zeros(len(t))
    for _ in range(26):
        base = rng.uniform(120, 260) * (1 + .75 * joy)
        glide = np.cumsum(1 + (.10 + .16 * joy) * np.sin(TAU * rng.uniform(.3, 1.3) * t + rng.random() * 6)) / RATE
        voice = 2 * ((base * glide + rng.random()) % 1) - 1
        talk = np.clip(np.sin(TAU * rng.uniform(1.2, 3.2) * t + rng.random() * 6) + joy * 1.4, 0, 1)
        out += voice * talk
    a = band(out, 550, 1150) + .6 * band(out, 1200, 1900) + .22 * band(out, 2400, 3300)
    return (a + (.5 + joy) * 2.2 * band(noise(len(t)), 700, 2600)) / 14


def clap_many(d):
    out = np.zeros(int(d * RATE))
    t = seconds(.03)
    for _ in range(int(d * 95)):
        i = rng.integers(0, len(out) - len(t))
        out[i:i + len(t)] += band(noise(len(t)), 900, 3800) * np.exp(-150 * t) * rng.uniform(.3, 1)
    return out


def burst(at, gain, pan):
    """A firework: thump, crack and falling sparks."""
    t = seconds(1.6)
    play(np.sin(TAU * (38 * t + 5 * (1 - np.exp(-22 * t)))) * np.exp(-5 * t), at, .50 * gain, pan * .4, .3)
    play(low(noise(len(t)), 1500) * np.exp(-9 * t), at, .30 * gain, pan, .7)
    sparks = noise(len(t)) * (rng.random(len(t)) > .996) * 5
    play(high(sparks, 3000) * np.exp(-2.2 * t) * np.minimum(1, t * 6), at + .1, .10 * gain, pan, .5)


# --------------------------------------------------------------- arrangement

def voices():
    """People on the street before midnight."""
    talk = crowd(5.6, .15)
    play(talk * envelope(len(talk), .05, 1.2), 0, .13, -.2, .5)
    play(np.roll(talk, 9000) * envelope(len(talk), .05, 1.2), 0, .10, .4, .5)


def countdown():
    """Bars 0 to 10. A music box, then strings, then almost everyone."""
    for b in range(0, 11):
        k, push = b % 4, b / 11
        motif(b, .15 - .03 * push, celesta, 12, .7)
        if b >= 2:
            motif(b, .06, celesta, 24, .8, .6)
            play(strings(BASS[k] + 12, .95, 900), b, .07, 0, .5)
        if b >= 4:
            motif(b, .05 + .07 * push, strings, 0, .35, .3, .95)
            play(sub(BASS[k], .9), b, .10 + .06 * push)
        if b >= 6:
            for j in range(3):
                play(strings(BASS[k], .29, 1100), b + j / 3, .15, 0, .15)
            for note in CHORDS[k]:
                play(choir(note, 1.0), b, .05, rng.uniform(-.5, .5), .7)
        if b >= 8:
            motif(b, .09, church_bell, 12, .55, .35)
            motif(b, .06, strings, 12, .4, .5, .95)
            for j in range(6):
                play(taiko(.3 + .1 * (b - 8), 38), b + j / 6, .24, (-1) ** j * .3, .25)
            hats(b, .045, .025)
        if b >= 2:
            play(heart(), b, .30 + .40 * push, 0, .08)
    play(riser(2.2, 300, 9000), 9.0, .32, 0, .4)
    play(celesta(79, 1.2), 11, .16, 0, 1)                       # one last note, alone
    play(heart(), 11, .55, 0, .1)


def at_the_desk():
    """The keyboard, and a small bell for every finished step."""
    t = 5.6
    while t < MIDNIGHT - 1.35:
        key(t, .13)
        t += rng.choice([.07, .1, .14, .24], p=[.3, .35, .25, .1])
    for _, _, result, done in STEPS:
        if result:
            for k, note in enumerate((82, 86)):
                play(celesta(note + 12, 1.), done + k * .08, .10, .2, .7)


def launch():
    """One key. The letters climb."""
    key(MIDNIGHT, .95)
    t = seconds(.35)
    play(np.sin(TAU * 58 * t) * np.exp(-14 * t), MIDNIGHT, .5, 0, .3)
    play(riser(.95, 400, 11000), MIDNIGHT + .02, .42, 0, .4)
    for j, note in enumerate((62, 64, 66, 67, 69, 70, 72, 74, 76, 78, 79, 81)):
        play(celesta(note + 12, .8), MIDNIGHT + .1 + j * .073, .085, -.6 + j * .1, .8)
    for i, (at, x, *_) in enumerate(CITY_SHOW + STREET_SHOW):
        burst(at, 1.0 if i < 4 else .45, np.clip(x / 16, -.8, .8))


def new_year():
    """Bars 13 to 19: the whole orchestra, every bell, and the people."""
    boom(13, 1.1)
    chords = ((55, 58, 62, 67), (51, 55, 58, 63), (48, 55, 60, 63), (50, 55, 58, 62), (55, 58, 62, 67))
    for b, chord, bass in zip(range(13, 18), chords, (31, 27, 36, 38, 31)):
        motif(b, .125, church_bell, 12, .7, .35)
        motif(b, .09, celesta, 24, .8, .6)
        motif(b, .12, strings, 0, .45, .3, .95)
        motif(b, .075, strings, 12, .5, .5, .95)
        motif(b, .05, celesta, 36, .9, .8)
        for note in chord:
            play(choir(note + 12, 1.02), b, .075, rng.uniform(-.5, .5), .8)
            play(strings(note, 1.0, 2200), b, .05, rng.uniform(-.4, .4), .5)
        play(sub(bass, .95), b, .20)
        play(strings(bass + 12, .98, 900), b, .13, 0, .2)
        play(taiko(1, 34), b, .52, 0, .3)
        play(taiko(.55, 41), b + 2/3, .40, .2, .3)
        hats(b, .045, .025)
    boom(18, .75)
    for note in (43, 55, 62, 67, 70, 74):
        play(strings(note, 1.25, 2300), 18, .07, rng.uniform(-.4, .4), .8)
        play(choir(max(note, 55), 1.2), 18, .05, rng.uniform(-.4, .4), .9)
    play(sub(31, 1.3), 18, .20)
    for at, note in ((18, 82), (18 + 1/3, 81), (18.5, 82), (18 + 2/3, 79)):
        play(celesta(note + 12, 1.6), at, .13, 0, 1)
        play(church_bell(note, 1.8), at, .09, .2, .9)
    play(church_bell(67, 2.), 19, .10, 0, 1)
    play(celesta(91, 1.4), 19, .10, 0, 1)

    far = low(crowd(1.3, 1.), 900)                              # cheering, first behind the glass
    play(far * envelope(len(far), .3, .1), MIDNIGHT + .3, .14, 0, .6)
    near, hands = crowd(6.2, 1.), clap_many(6.2)
    fade = envelope(len(near), .08, 3.8)
    play(near * fade, 13.6, .13, -.3, .5)
    play(np.roll(near, 15000) * fade, 13.6, .10, .4, .5)
    play(hands * fade, 13.6, .07, 0, .4)


def master():
    """Reverb, balance and a soft limit."""
    t = seconds(2.2)
    room = np.stack([noise(len(t)) * np.exp(-2.9 * t) for _ in range(2)], 1)
    room = band(room, 220, 7500, 1)
    room /= np.sqrt((room ** 2).sum(0))
    echo = np.stack([fftconvolve(wet[:, c], room[:, c])[:len(dry)] for c in (0, 1)], 1)
    x = (dry + .9 * echo)[:LENGTH]
    x = x - .55 * low(x, 115)
    x = x + .5 * band(x, 1200, 6000, 1)
    x *= np.clip((LENGTH - np.arange(LENGTH)) / (.9 * RATE), 0, 1)[:, None]
    x = np.tanh(x * 1.9 / np.percentile(np.abs(x), 99.6) * .62)
    return (x / np.abs(x).max() * .92 * 32767).astype(np.int16)


def compose(path):
    dry[:] = wet[:] = 0
    voices()
    countdown()
    at_the_desk()
    launch()
    new_year()
    wavfile.write(str(path), RATE, master())


if __name__ == "__main__":
    compose("music.wav")
    print("music.wav")
