"""The soundtrack, made from sine waves, saws and noise. No samples.

Melody: "Shchedryk" by Mykola Leontovych (1916), known as Carol of the Bells.
Our own arrangement. One bar of 3/4 lasts exactly one second.
"""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

RATE = 48000
SECONDS = 20
LENGTH = SECONDS * RATE
TAU = 2 * np.pi

rng = np.random.default_rng(7)
dry = np.zeros((LENGTH + RATE * 3, 2))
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


def clap():
    t = seconds(.22)
    return band(noise(len(t)), 900, 4200) * (np.exp(-26 * t) + .6 * np.exp(-160 * np.abs(t - .012)))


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


def keystroke(at, gain):
    t = seconds(.028)
    click = band(noise(len(t)), 1800, 6500) * np.exp(-190 * t)
    click = click + .4 * np.sin(TAU * (1900 + 500 * rng.random()) * t) * np.exp(-240 * t)
    play(click, at, gain * (.6 + .6 * rng.random()), rng.uniform(-.5, .5), .12)


def motif(bar, gain, instrument, transpose=0, reverb=.5, width=.25, hold=None):
    for j, (beat, note, length) in enumerate(MOTIF):
        note += transpose
        sound = instrument(note) if hold is None else instrument(note, length * hold)
        play(sound, bar + beat, gain * (1.12 if j == 0 else 1), (-1) ** j * width, reverb)


def hats(bar, strong, weak):
    for j in range(6):
        play(hat(), bar + j / 6, strong if j % 2 == 0 else weak, (-1) ** j * .45)


# --------------------------------------------------------------- arrangement

def typing():
    """Bars 0 to 3, Baku: a music box and a keyboard."""
    for b in range(4):
        motif(b, .15, celesta, 12, .7)
        if b >= 1:
            motif(b, .06, celesta, 24, .9, .6)
        if b >= 2:
            play(strings(BASS[b] + 12, .95, 900), b, .07, 0, .5)
            play(sub(BASS[b], .9), b, .10)
    t = .02
    while t < 3.7:
        keystroke(t, .085)
        t += rng.choice([1/12, 1/6, 1/6, .25], p=[.35, .3, .2, .15])
    boom(0, .28)
    play(riser(1.7, 350, 9500), 2.3, .32, 0, .4)
    x = noise(int(2.4 * RATE))
    u = np.linspace(0, 1, len(x))
    play(low(x, 480) * u ** 1.3 * np.minimum(1, (1 - u) * 8), 1.6, .26, 0, .3)


def orchestra():
    """Bars 4 to 11, the flight and Berlin: everyone plays."""
    for b in range(4, 12):
        k, big = (b - 4) % 4, b >= 8
        if k == 0:
            boom(b, .95 if b == 4 else .8)
        motif(b, .105, church_bell, 12, .55, .35)
        motif(b, .085, celesta, 24, .6, .6)
        motif(b, .13, strings, 0, .35, .3, .95)
        motif(b, .07, strings, 12, .4, .5, .95)
        if big:
            motif(b, .055, celesta, 36, .8, .8)
        for note in CHORDS[k]:
            play(choir(note + (12 if big else 0), 1.0), b, .075 if big else .055,
                 rng.uniform(-.5, .5), .7)
        for j in range(3):
            play(strings(BASS[k], .29, 1100), b + j / 3, .17, 0, .15)
            play(sub(BASS[k] - 12, .27), b + j / 3, .13)
        for j in range(6):
            play(strings(BASS[k] + 12 + (12 if j % 2 else 0), .13, 1700), b + j / 6, .075,
                 (-1) ** j * .5, .2)
        play(taiko(1, 34), b, .50, 0, .25)
        play(taiko(.6, 41), b + 2/3, .42, .25, .3)
        play(taiko(.45, 43), b + 5/6, .40, -.25, .3)
        if big:
            play(taiko(.5, 38), b + 1/3, .4, -.2, .3)
            play(clap(), b + 2/3, .10, 0, .45)
        hats(b, .05, .03)
    for b, note in ((8, 74), (9, 72), (10, 70), (11, 69)):      # second voice
        play(strings(note, .97, 3400), b, .085, .2, .6)
        play(choir(note, 1.), b, .07, -.2, .8)
    for j, note in enumerate((62, 64, 66, 67, 69, 70)):         # the way up
        play(church_bell(note + 12, 1.4), 11 + j / 6, .07, -.5 + j * .2, .7)
        play(strings(note + 12, .16, 4200), 11 + j / 6, .06, .3, .4)


def letters_fly():
    """Bars 12 and 13: the letters travel to the logo."""
    for b in (12, 13):
        motif(b, .13, celesta, 12, .9)
        motif(b, .08, celesta, 24, 1, .6)
    for note in (50, 57, 62, 69):
        play(choir(note, 1.75, .5), 12, .06, rng.uniform(-.5, .5), .9)
    play(riser(1.95, 260, 11000), 12, .44, 0, .45)
    for j, note in enumerate((62, 64, 66, 67, 69, 70, 72, 74, 76, 78, 79, 81)):
        play(celesta(note + 12, .8), 13 + j / 12, .075, -.6 + j * .1, .8)
    for j in range(12):
        play(taiko(.25 + .06 * j, 38), 13 + j / 12, .28, 0, .3)


def happy_new_year():
    """Bars 14 to 19: four bells, four digits."""
    boom(14, 1.15)
    chords = ((55, 58, 62, 67), (51, 55, 58, 63), (48, 55, 60, 63), (50, 55, 58, 62))
    for b, chord, bass in zip(range(14, 18), chords, (31, 27, 36, 38)):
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
    typing()
    orchestra()
    letters_fly()
    happy_new_year()
    wavfile.write(str(path), RATE, master())


if __name__ == "__main__":
    compose("music.wav")
    print("music.wav")
