"""Instruments made from sine waves, saws and noise. No samples."""
import numpy as np
from scipy.signal import butter, sosfilt

RATE = 48000
SECONDS = 15.5
LENGTH = int(SECONDS * RATE)
TAU = 2 * np.pi

rng = np.random.default_rng(7)
dry = np.zeros((LENGTH + RATE * 3, 2))
wet = np.zeros_like(dry)                    # everything here goes to the reverb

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


def boom_low(at, gain=1.):
    t = seconds(2.4)
    play(np.sin(TAU * (34 * t + 3.4 * (1 - np.exp(-8 * t)))) * np.exp(-2.2 * t) * gain, at, 1, 0, .25)
    play(low(noise(len(t)), 900) * np.exp(-5 * t) * .5 * gain, at, 1, 0, .6)
