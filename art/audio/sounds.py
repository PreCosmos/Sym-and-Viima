"""Every noise in the valley: footsteps, hoes, frogs, rain, and the light on the water.

    blender -b --factory-startup -P art/audio/sounds.py                    all of them
    blender -b --factory-startup -P art/audio/sounds.py -- bell purr       only these

It runs in Blender because Blender can read and write every kind of sound file. The recordings
are fetched by fetch.py. Whatever has a pitch is played on the same instruments as the music, and
in the same key, so that a bell is never wrong, whatever the orchestra is doing.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import aud
import numpy as np

import band
import mix
from band import RATE, Air, Instrument, midi

FOLEY = os.path.join(band.CACHE, "foley")
OUT = os.path.join(HERE, "..", "..", "assets", "audio", "sfx")


# --- tools -----------------------------------------------------------------------------------------

def rec(path, start=None, end=None):
    """A recording: 'rpg/footstep03', or only a part of it (in seconds)."""
    f = [f for f in glob.glob(os.path.join(FOLEY, *path.split("/")) + "*") if not f.endswith(".npy")]
    if not f:
        raise SystemExit(f"{path} is missing. Run art/audio/fetch.py first.")
    s = aud.Sound.file(sorted(f, key=len)[0])
    if end:
        s = s.limit(start, end)
    rate, ch = s.specs
    x = np.asarray(s.data(), np.float32).reshape(-1, int(ch))
    x = np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2].copy()
    x -= x.mean(0)
    return x if rate == RATE else band.resample(x, rate / RATE)


def trim(x, db=-42.0, lead=0.002):
    """Without the silence before and after it."""
    e, k = band.envelope(x, RATE, 2.0)
    on = np.nonzero(e > e.max() * 10 ** (db / 20))[0]
    a = max(0, on[0] * k - int(lead * RATE))
    return fade(x[a: min(len(x), (on[-1] + 2) * k)].copy(), 0.001, 0.012)


def fade(x, up=0.002, down=0.02):
    x = x.copy()
    a, b = min(len(x), int(up * RATE)), min(len(x), int(down * RATE))
    x[:a] *= band.smooth(a)[:, None]
    x[len(x) - b:] *= (1 - band.smooth(b))[:, None]
    return x


def cut(x, a, b, up=0.004, down=0.04):
    return fade(x[int(a * RATE): int(b * RATE)], up, down)


def pitch(x, semis):
    return band.resample(x, 2 ** (semis / 12))


def level(x, window=0.06):
    """How loud its loudest moment is, to ears."""
    y = mix.ears(np.pad(x, ((0, 256), (0, 0))))
    n = min(len(y), int(window * RATE))
    c = np.concatenate([[0.0], np.cumsum((y.astype(np.float64) ** 2).sum(1))])
    i = np.arange(0, max(1, len(y) - n), 64)
    return float(-0.691 + 10 * np.log10(((c[np.minimum(i + n, len(y))] - c[i]) / n).max() + 1e-12))


def to(x, db):
    return x * 10 ** ((db - level(x)) / 20)


def put(*layers):
    """(sound, when, dB): every layer is first brought to the same loudness."""
    end = max(int(at * RATE) + len(x) for x, at, _ in layers)
    out = np.zeros((end, 2), np.float32)
    for x, at, db in layers:
        i = int(at * RATE)
        out[i: i + len(x)] += to(x, db)
    return out


def wet(x, room, amount, tail=2.0):
    x = np.pad(x, ((0, int(tail * RATE)), (0, 0)))
    return fade(x + mix.reverb(x, room) * amount, 0, 0.4)


def noise(seconds, lo, hi, seed=0):
    rng = np.random.default_rng(seed)
    return mix.tone(rng.normal(size=(int(seconds * RATE), 2)).astype(np.float32), lo, hi)


def env(x, *points):
    """((seconds, loudness), ...)"""
    t = np.arange(len(x)) / RATE
    return x * np.interp(t, [p[0] for p in points], [p[1] for p in points]).astype(np.float32)[:, None]


def crumbs(seconds, count, lo, hi, seed, size=(0.002, 0.007), shape=((0, 0.2), (0.2, 1.0), (1.0, 0.0)), wide=0.25):
    """Many small things falling, breaking or being stepped on."""
    rng = np.random.default_rng(seed)
    n = int(seconds * RATE)
    out = np.zeros((n + 2000, 2), np.float32)
    for _ in range(count):
        at = rng.uniform(0, 1)
        k = int(rng.uniform(*size) * RATE)
        g = rng.normal(size=k) * np.exp(-np.linspace(0, 5, k)) * rng.uniform(0.2, 1) ** 2 * np.interp(at, *zip(*shape))
        i = int(at * n)
        side = 0.5 + rng.uniform(-wide, wide)
        out[i: i + k, 0] += g * np.cos(side * np.pi / 2)
        out[i: i + k, 1] += g * np.sin(side * np.pi / 2)
    return mix.tone(out, lo, hi)


def swoosh(seconds, middle, seed, width=0.16):
    """Air that gets out of the way."""
    n = int(seconds * RATE)
    t = np.arange(n) / RATE
    out = np.zeros((n, 2), np.float32)
    for i, f in enumerate(middle * np.array([0.35, 0.55, 0.8, 1.15, 1.7, 2.5])):
        c = seconds * (0.42 + 0.05 * np.sin(i * 1.3) + 0.02 * i)
        out += noise(seconds, f * 0.8, f * 1.25, seed * 10 + i) * (np.exp(-((t - c) / (width * seconds)) ** 2) * [0.8, 1, 1, 0.8, 0.45, 0.2][i])[:, None].astype(np.float32)
    return out


_players = {}


def tones(inst, notes, vel=0.55, room=None, amount=0.5, tail=1.6, pan=0.0):
    """((when, note, seconds), ...) or with a fourth value for how hard."""
    p = _players.setdefault(inst, Air() if inst == "air" else Instrument(inst))
    end = max(n[0] + n[2] for n in notes) + 3.0
    out = np.zeros((int(end * RATE), 2), np.float32)
    for n in notes:
        y, lead = p.note(midi(n[1]) if isinstance(n[1], str) else n[1], n[2], n[3] if len(n) > 3 else vel)
        i = max(0, int((n[0] - lead) * RATE))
        k = min(len(y), len(out) - i)
        out[i: i + k] += y[:k]
    out = mix.place(trim(out, -55), pan)
    return wet(out, room, amount, tail) if room else out


# --- loops ----------------------------------------------------------------------------------------------

class Ring:
    """A stretch of time that ends where it begins. What hangs over the end comes in at the start."""
    def __init__(s, seconds, seed=0):
        s.n = int(seconds * RATE)
        s.x = np.zeros((s.n, 2), np.float32)
        s.rng = np.random.default_rng(seed)

    def add(s, x, at, db=0.0, pan=0.0, width=1.0):
        y = mix.place(x, pan, width) * 10 ** (db / 20)
        i = (int(at * RATE) + np.arange(len(y))) % s.n
        np.add.at(s.x, i, y)

    def noise(s, lo, hi, db, wander=0.0, slow=5):
        """Noise that has no seam, because it is made of waves that fit exactly."""
        f = np.fft.rfftfreq(s.n, 1 / RATE)
        g = np.where((f > lo * 0.3) & (f < hi * 4), 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) / np.sqrt(1 + (f / hi) ** 4), 0.0)
        y = np.stack([np.fft.irfft(g * np.exp(2j * np.pi * s.rng.random(len(f))), s.n) for _ in range(2)], 1)
        y /= np.sqrt((y ** 2).mean())
        if wander:
            t = np.arange(s.n) / s.n * 2 * np.pi
            w = sum(s.rng.uniform(0.4, 1) * np.sin(k * t + s.rng.uniform(0, 6.28)) for k in range(1, slow))
            y *= np.exp(wander * w / np.abs(w).max())[:, None]
        s.x += (y * 10 ** (db / 20)).astype(np.float32)

    def room(s, name, amount):
        h = mix.room(name)
        s.x += (np.fft.irfft(np.fft.rfft(s.x, axis=0) * np.fft.rfft(h[: s.n], s.n, axis=0), s.n, axis=0) * amount).astype(np.float32)


def seamless(x, seconds=2.0):
    """The end of a recording laid over its beginning."""
    k = int(seconds * RATE)
    y = x[: len(x) - k].copy()
    t = np.linspace(0, np.pi / 2, k, dtype=np.float32)[:, None]
    y[:k] = y[:k] * np.sin(t) + x[len(x) - k:] * np.cos(t)
    return y


# --- the noises --------------------------------------------------------------------------------------------
# Each function gives back one take or a list of takes. The number beside it is how loud its loudest moment is.

MADE = {}


def sound(db, loop=False):
    def keep(f):
        MADE[f.__name__] = (f, db, loop)
        return f
    return keep


# under one's feet

@sound(-15)
def step_grass():
    return [put((mix.tone(trim(rec(f"rpg/footstep0{a}")), 50, 700), 0, -7), (mix.tone(pitch(trim(rec(f"steps/leaves0{b}"), -30), p), 400, 5200), 0, 0)) for a, b, p in ((5, 1, 0), (6, 2, -1), (4, 1, 2), (9, 2, 1), (2, 1, -2))]


@sound(-15)
def step_path():
    g = rec("steps/gravel")
    return [put((mix.tone(trim(rec(f"rpg/footstep0{a}")), 60, 2600), 0, 0), (mix.tone(cut(g, t, t + 0.16), 300, 5000), 0.005, -6)) for a, t in ((0, 0.05), (1, 0.18), (2, 0.30), (3, 0.42), (6, 0.24))]


@sound(-14)
def step_snow():
    return [put((crumbs(0.17, 260, 500, 4200, k, shape=((0, 0.1), (0.25, 1), (0.6, 0.6), (1, 0))), 0, 0), (crumbs(0.10, 40, 1500, 6500, k + 50, size=(0.004, 0.012)), 0.05, -7), (mix.tone(trim(rec("rpg/footstep05")), 50, 420), 0.01, -9)) for k in range(5)]


@sound(-14)
def step_water():
    return [put((mix.tone(trim(rec(f"water/splash_{a}")), 120, 6000), 0, 0), (mix.tone(trim(rec(f"things2/sfx100v2_footstep_wet_0{b}")), 300, 7000), 0.01, -5)) for a, b in (("09", 1), ("10", 2), ("14", 3), ("12", 1))]


@sound(-15)
def step_wood():
    return [mix.tone(put((trim(rec(f"things2/sfx100v2_footstep_wood_0{a}")), 0, 0), (mix.tone(trim(rec(f"rpg/footstep0{b}")), 80, 2500), 0, -5)), 60, 4500) for a, b in ((1, 0), (2, 3), (3, 7), (4, 8))]


@sound(-15)
def step_stone():
    return [wet(mix.tone(put((trim(rec(a)), 0, 0), (mix.tone(trim(rec(f"rpg/footstep0{b}")), 120, 3000), 0, -4)), 90, 5500), "room", 0.12, 0.3) for a, b in (("steps/stone01", 7), ("things2/sfx100v2_footstep_01", 8), ("things2/sfx100v2_footstep_02", 3), ("steps/stone01", 1))]


# work

@sound(-16)
def hoe():
    return [put((mix.tone(pitch(trim(rec("wood/wood_hit_09")), -4 - k), 40, 420), 0, 0), (crumbs(0.24, 170, 350, 3400, 20 + k, size=(0.003, 0.012), shape=((0, 1), (0.25, 0.8), (1, 0))), 0.012, -3), (mix.tone(trim(rec("wood/metal_hit_03")), 900, 5000), 0, -15)) for k in range(3)]


@sound(-20)
def thud():
    return put((mix.tone(trim(rec("wood/wood_hit_05")), 60, 1400), 0, 0), (mix.tone(trim(rec("wood/wood_hit_07")), 200, 2200), 0.005, -7))


@sound(-17)
def swing():
    return [put((swoosh(0.34, 620 + 90 * k, 5 + k), 0, 0), (mix.tone(trim(rec(f"rpg/cloth{k + 1}")), 90, 3000), 0.02, -9)) for k in range(3)]


@sound(-15)
def fill():
    x = cut(np.concatenate([rec("water/loop_water_01")]), 0.4, 2.0, 0.05, 0.25)
    n = len(x)
    out = x * 0.4
    for i, f in enumerate(np.geomspace(320, 1100, 7)):                    # the fuller it is, the higher it sings
        t = np.arange(n) / n
        out += mix.tone(mix.tone(x, f * 0.85, f * 1.18), f * 0.85, f * 1.18) * (3.0 * np.exp(-((t - i / 6) / 0.16) ** 2))[:, None].astype(np.float32)
    return put((out, 0.05, 0), (trim(rec("water/bubble_01")), 0, -6), (trim(rec("water/bubble_02")), 1.2, -7))


@sound(-17)
def water():
    drops = [(pitch(trim(rec("things/plop_01")), 7 + 5 * ((i * 7) % 4)), 0.25 + 0.13 * i, -13 - (i % 3) * 3) for i in range(8)]
    out = []
    for a, b in ((0.2, 1.4), (1.8, 3.0)):
        x = env(mix.tone(rec("water/loop_water_03")[int(a * RATE): int(b * RATE)], 500, 7500), (0, 0), (0.12, 1), (0.7, 0.8), (1.15, 0))
        out.append(put((x, 0, 0), (env(noise(1.2, 2500, 9000, int(a * 10)), (0, 0), (0.15, 1), (0.7, 0.7), (1.15, 0)), 0, -7), *drops))
    return out


@sound(-15)
def cut_():
    return [put((mix.tone(trim(rec(f"adventure/blade_0{k + 1}")), 700, 6500), 0.02, -6), (swoosh(0.26, 900, 30 + k), 0, -5), (mix.tone(pitch(trim(rec(f"steps/leaves0{k % 2 + 1}"), -30), 1 - k), 500, 7000), 0.05, 0)) for k in range(3)]


@sound(-15)
def stone():
    return [put((mix.tone(trim(rec(f"wood/hammer_0{a}")), 500, 7000), 0, -5), (mix.tone(trim(rec(f"adventure/stones_0{b}")), 200, 6500), 0.005, 0), (mix.tone(pitch(trim(rec("wood/wood_hit_08")), -3), 60, 700), 0, -5)) for a, b in ((4, 4), (1, 1), (2, 2))]


@sound(-15)
def chop():
    return [put((mix.tone(trim(rec(a)), 150, 5000), 0, 0), (mix.tone(trim(rec("wood/wood_hit_09")), 50, 500), 0, -4), (crumbs(0.2, 30, 1200, 5000, 40 + k, size=(0.002, 0.010)), 0.03, -13)) for k, a in enumerate(("things2/sfx100v2_wood_01", "things2/sfx100v2_wood_02", "wood/wood_hit_04"))]


@sound(-20)
def sow():
    return [put((crumbs(0.42, 26, 900, 4200, 60 + k, size=(0.002, 0.006), shape=((0, 1), (0.6, 0.8), (1, 0.1)), wide=0.4), 0, 0), (mix.tone(trim(rec("rpg/footstep09")), 60, 500), 0.02, -7)) for k in range(2)]


@sound(-16)
def place():
    return [put((mix.tone(trim(rec(f"rpg/bookPlace{k + 1}")), 70, 2600), 0, 0), (mix.tone(trim(rec("adventure/wood_05")), 100, 3000), 0.004, -7)) for k in range(3)]


@sound(-16)
def pick():
    return [put((pitch(trim(rec("things/plop_01")), p), 0.05, -2), (mix.tone(pitch(trim(rec(f"steps/leaves0{b}"), -30), 2), 500, 6500), 0, -3)) for p, b in ((-2, 1), (1, 2), (3, 1))]


@sound(-15)
def harvest():
    return [put((mix.tone(trim(rec(f"steps/leaves0{b}"), -30), 300, 6000), 0, -4), (pitch(trim(rec("things/plop_02")), -3), 0.11, -2), (tones("kalimba", n, 0.6, "room", 0.3, 0.8), 0.17, -1)) for b, n in ((1, ((0, "D5", 0.6), (0.09, "A5", 0.8))), (2, ((0, "E5", 0.6), (0.09, "B5", 0.8))), (1, ((0, "F#5", 0.6), (0.09, "A5", 0.8))))]


@sound(-16)
def eat():
    out = []
    for k in range(2):
        bites = [(mix.tone(pitch(trim(rec(f"wood/wood_cracking_0{(i + k) % 3 + 2}")), -3 + i), 350, 4200), 0.29 * i, -3 * i) for i in range(3)]
        munch = [(crumbs(0.13, 60, 300, 2600, 80 + 10 * k + i, size=(0.003, 0.010)), 0.29 * i + 0.06, -7 - 2 * i) for i in range(3)]
        out.append(put(*bites, *munch))
    return out


@sound(-15)
def craft():
    return [put((mix.tone(trim(rec("wood/wood_hammer_01")), 150, 4000), 0, -1), (mix.tone(trim(rec("wood/wood_hammer_02")), 120, 4000), 0.22, 0), (mix.tone(trim(rec(f"adventure/wood_0{k + 3}")), 150, 5000), 0.44, -5),
                (tones("glockenspiel", ((0, "D6", 0.8), (0.07, "F#6", 0.8), (0.14, "A6", 1.2)), 0.4, "hall", 0.4), 0.52, -5)) for k in range(2)]


@sound(-16)
def brew():
    return put((mix.tone(cut(rec("water/loop_bubbles_02"), 1.0, 2.6, 0.1, 0.5), 200, 5000), 0, 0), (mix.tone(trim(rec("things/glass_02")), 900, 6000), 0.02, -8),
               (tones("glockenspiel", ((0, "B5", 0.8), (0.1, "E6", 1.2)), 0.35, "hall", 0.5), 1.05, -5), (tones("glasses", ((0, "E5", 1.2),), 0.4, "hall", 0.6), 0.7, -7))


# paper, purses and pockets

@sound(-18)
def page():
    return [mix.tone(trim(rec(a)), 350, 6500) for a in ("rpg/bookFlip2", "rpg/bookFlip3", "adventure/book_02")]


@sound(-16)
def paper():
    return [mix.tone(trim(rec(f"things/paper_0{k}")), 250, 7000) for k in (1, 2, 4)]


@sound(-17)
def tick():
    return mix.tone(fade(trim(Instrument("woodblock").hit("wood_click_pp", 0.5, 3)), 0.001, 0.05), 300, 5000)


@sound(-16)
def choose():
    return put((tones("kalimba", ((0, "A4", 0.4), (0.055, "D5", 0.7)), 0.55, "room", 0.25, 0.5), 0, 0), (tick(), 0, -8))


@sound(-17)
def no():
    return tones("marimba", ((0, "A3", 0.18), (0.13, "F#3", 0.35)), 0.5, "room", 0.2, 0.4)


@sound(-15)
def coins():
    return [mix.tone(trim(rec(a)), 500, 9000) for a in ("rpg/handleCoins", "rpg/handleCoins2")]


@sound(-15)
def shutter():
    return put((mix.tone(trim(rec("things/switch_02")), 200, 5000), 0, 0), (mix.tone(trim(rec("rpg/bookFlip1")), 500, 6000), 0.10, -6))


# good things

@sound(-15)
def gift():
    return put((tones("kalimba", ((0, "A4", 0.5), (0.10, "D5", 0.5), (0.20, "F#5", 0.9)), 0.6, "room", 0.4, 0.8), 0, 0), (tones("harp", ((0, "D4", 1.2), (0.10, "A4", 1.2), (0.20, "D5", 1.5), (0.30, "A5", 1.8)), 0.45, "hall", 0.5), 0.0, -3),
               (tones("glockenspiel", ((0, "A6", 1.4),), 0.32, "hall", 0.6), 0.31, -8))


@sound(-15)
def learn():
    run = ["D4", "F#4", "A4", "B4", "D5", "F#5", "A5", "D6"]
    return put((tones("harp", [(0.085 * i, n, 1.6, 0.42 + 0.02 * i) for i, n in enumerate(run)], room="hall", amount=0.6, tail=2.2), 0, 0),
               (tones("glockenspiel", ((0, "D6", 1.4), (0.12, "A6", 1.8)), 0.4, "hall", 0.6, 2.2), 0.66, -4), (tones("flute", ((0, "D5", 0.14), (0.14, "F#5", 0.14), (0.28, "A5", 0.9)), 0.5, "hall", 0.5), 0.62, -2),
               (tones("violas", ((0, "D4", 1.2), (0, "A4", 1.2)), 0.4, "hall", 0.5), 0.62, -7))


@sound(-17)
def knack():
    return put((swoosh(0.7, 700, 70, 0.22), 0, -5), (tones("kalimba", ((0, "D5", 0.6), (0.08, "E5", 0.6), (0.16, "A5", 0.9)), 0.5, "hall", 0.5), 0.1, 0), (tones("glasses", ((0, "A5", 1.0),), 0.4, "hall", 0.7), 0.2, -7))


@sound(-16)
def morning():
    return put((tones("harp", ((0, "D3", 3), (0.05, "A3", 3), (0.1, "D4", 3), (0.5, "A4", 1.5), (0.78, "D5", 1.5), (1.06, "E5", 1.5), (1.34, "A5", 2.8)), 0.5, "hall", 0.6, 2.5), 0, 0),
               (tones("recorder_tenor", ((0, "A4", 0.27), (0.28, "D5", 0.27), (0.56, "E5", 0.27), (0.84, "A5", 1.7)), 0.45, "hall", 0.6, 2.5), 0.5, -3), (tones("air", ((0, "D4", 2.6), (0, "A4", 2.6)), 0.6, "hall", 0.6, 2.5), 0.1, -9))


@sound(-17)
def sparkle():
    out = []
    for k in range(3):
        rng = np.random.default_rng(90 + k)
        notes = [(0.07 * i + float(rng.uniform(0, 0.03)), n, 1.0, float(rng.uniform(0.25, 0.45))) for i, n in enumerate(rng.permutation(["D6", "E6", "F#6", "A6", "B6", "A5"])[:5])]
        out.append(put((tones("glockenspiel", notes, room="lake", amount=0.5), 0, 0), (mix.tone(fade(Instrument("marktree").hit("fastAsc1", 0.5)[: int(1.6 * RATE)], 0.05, 1.0), 1500, 12000), 0, -7)))
    return out


@sound(-15)
def seen():
    """Something that was always there."""
    glow = tones("glasses", ((0, "D5", 2.4), (0.05, "A5", 2.4), (0.4, "D6", 2.2)), 0.5, "lake", 0.8, 3.0)
    back = trim(tones("glockenspiel", ((0, "A5", 1.4), (0, "D6", 1.4), (0, "E6", 1.4)), 0.4, "lake", 0.6), -30)[::-1]
    back = fade(back[-int(1.1 * RATE):], 0.7, 0.01)
    return put((back, 0, -5), (glow, 0.85, 0), (tones("chimes", ((0, "A5", 3),), 0.5, "lake", 0.7, 3), 1.08, -2), (tones("harp", [(0.045 * i, m, 1.5, 0.35) for i, m in enumerate((62, 64, 69, 74, 76, 81, 86, 88))], room="lake", amount=0.6), 1.0, -4),
               (mix.tone(fade(Instrument("marktree").hit("windchimes_asc1", 0.5)[: int(2.5 * RATE)], 0.3, 1.2), 1500, 12000), 0.6, -9))


@sound(-15)
def crystal():
    return put((tones("glasses", ((0, "D6", 1.6),), 0.55, "cave", 0.9, 3.5), 0, 0), (tones("glockenspiel", ((0, "D6", 2), (0.03, "A6", 2)), 0.4, "cave", 0.8, 3.5), 0, -2), (mix.tone(trim(rec("things2/sfx100v2_glass_05")), 1500, 9000), 0, -12))


# the light

@sound(-14)
def bell():
    """Yes."""
    return tones("chimes", ((0, "A5", 3.2),), 0.6, "lake", 0.75, 3.0)


@sound(-16)
def bell_low():
    """No. Not unfriendly, but no."""
    return mix.tone(put((tones("chimes", ((0, "D5", 1.0),), 0.5, "lake", 0.4, 1.8), 0, 0), (tones("marimba", ((0, "D4", 0.6),), 0.4, "lake", 0.3), 0, -5)), 0, 2400)


@sound(-18)
def dark():
    """The light goes out: two notes that sink, and a breath."""
    line = ((0, "D5", 0.5), (0.26, "A4", 1.1))
    return mix.tone(put((tones("glasses", line, 0.45, "lake", 0.7, 2.0), 0, 0), (tones("marimba", [(t, m - 12, d) for t, m, d in ((0, 74, 0.5), (0.26, 69, 1.0))], 0.35, "lake", 0.5, 2.0), 0, -3),
                        (env(noise(1.3, 200, 1400, 7), (0, 0.3), (0.12, 1), (1.2, 0)), 0.05, -16)), 0, 2000)


@sound(-16)
def light_laugh():
    out = []
    for k, line in enumerate((("A5", "B5", "A5", "D6", "B5", "D6", "E6", "D6", "F#6"), ("D6", "B5", "D6", "E6", "D6", "F#6", "E6", "A6"))):
        rng = np.random.default_rng(k)
        at, notes = 0.0, []
        for n in line:
            notes.append((at, n, 0.6, float(rng.uniform(0.35, 0.55))))
            at += float(rng.uniform(0.065, 0.12))
        out.append(put((tones("glockenspiel", notes, room="lake", amount=0.5), 0, 0), (tones("kalimba", notes, room="lake", amount=0.4), 0.01, -4)))
    return out


@sound(-16)
def light_confused():
    """It goes round and round and does not arrive."""
    line = ("A5", "B5", "C#6", "B5", "G5", "A5", "C#6", "A#5")
    return put((tones("glockenspiel", [(0.17 * i + 0.02 * np.sin(i * 2), n, 0.7, 0.4) for i, n in enumerate(line)], room="lake", amount=0.5), 0, 0), (tones("glasses", ((0, "A5", 0.5), (0.5, "G5", 0.5), (1.0, "A#5", 0.6)), 0.45, "lake", 0.6), 0.05, -5))


@sound(-14)
def light_shaken():
    """Three pulses: danger."""
    hits = []
    for i in range(3):
        hits += [(0.34 * i, "E5", 0.3, 0.6), (0.34 * i, "F5", 0.3, 0.5), (0.34 * i + 0.01, "E6", 0.3, 0.45)]
    return put((tones("chimes", hits, room="lake", amount=0.5), 0, 0), (tones("glasses", [(0.34 * i, "A#5", 0.24, 0.6) for i in range(3)], room="lake", amount=0.5), 0, -4))


# living things

@sound(-17)
def purr():
    x = pitch(rec("cat/cat_purrsleepy_loop"), 5)
    x = np.tanh(x / np.abs(x).max() * 2.5)                                    # so that small loudspeakers have something to say
    return fade(mix.tone(x[: int(2.6 * RATE)], 60, 1800, ((180, 16),)), 0.35, 0.8)


@sound(-16)
def frog():
    f = mix.tone(trim(rec("birds/frog")), 300, 4500)
    return [wet(put((pitch(f, -3 + k), 0, 0), (pitch(f, -4 + k), 0.36, -2), (pitch(f, -3 + k), 0.95 + 0.1 * k, -5)), "lake", 0.12, 1.0) for k in range(2)]


@sound(-19)
def cough():
    out = []
    for k in range(2):
        layers = []
        for i, (at, long_) in enumerate(((0.0, 0.17), (0.31, 0.22))):
            n = int(long_ * RATE)
            t = np.arange(n) / RATE
            f0 = np.linspace(260, 175, n) * (1.0 + 0.12 * k)
            buzz = (np.cumsum(f0) / RATE % 1.0 - 0.5) * 0.5
            y = np.stack([buzz, buzz], 1).astype(np.float32) + noise(long_, 200, 5000, 11 * k + i) * 0.55
            v = mix.tone(y, 480, 800) * 1.0 + mix.tone(y, 1050, 1500) * 0.7 + mix.tone(y, 2300, 3200) * 0.35
            v = env(v, (0, 0), (0.012, 1), (0.05, 0.75), (long_, 0))
            click = env(noise(0.05, 700, 4500, 40 + i + k), (0, 1), (0.03, 0.2), (0.05, 0))
            layers += [(v, at + 0.02, -3 * i), (click, at, -4 - 3 * i)]
        out.append(wet(put(*layers), "room", 0.12, 0.4))
    return out


@sound(-14)
def ice():
    """A frozen lake, talking in its sleep."""
    ring = []
    for i, (at, hi, lo, long_) in enumerate(((0.0, 2600, 180, 0.5), (0.9, 1800, 120, 0.7), (1.25, 3000, 240, 0.4), (2.4, 1500, 90, 0.9))):
        t = np.arange(int(long_ * RATE)) / RATE
        f = lo + (hi - lo) * np.exp(-t * 18 / long_ * 0.6)
        y = np.sin(2 * np.pi * np.cumsum(f) / RATE) * np.exp(-t * 5 / long_) * np.clip(t / 0.002, 0, 1)
        side = (0.3, 0.7, 0.55, 0.4)[i]
        ring.append((np.stack([y * np.cos(side * 1.57), y * np.sin(side * 1.57)], 1).astype(np.float32), at, -3 - 2 * (i % 2)))
    groan = mix.tone(pitch(cut(rec("things/door_01"), 0.6, 2.0, 0.2, 0.4), -19), 40, 700)
    return wet(put(*ring, (groan[: int(3.4 * RATE)], 0.2, -2)), "lake", 0.8, 3.0)


@sound(-11)
def thunder():
    x = rec("things2/sfx100v2_thunder_01")
    out = []
    for k, p in enumerate((-2, -6)):
        low = env(noise(6.5, 28, 120, 200 + k), (0, 0), (0.4, 1), (1.2, 0.6), (2.0, 0.9), (6.4, 0))
        out.append(fade(wet(put((mix.tone(pitch(x, p), 35, 2600), 0, 0), (low, 0.2, -5)), "cave", 0.25, 2.5), 0.02, 2.0))
    return out


def voice():
    """Five small vowels. Everybody uses the same ones, higher or lower."""
    out = []
    for i, f in enumerate(((320, 2200, 2900), (480, 900, 2500), (800, 1250, 2700), (340, 760, 2300), (500, 1800, 2550))):
        n = int(0.105 * RATE)
        t = np.arange(n) / RATE
        f0 = 205 * (1.03 - 0.07 * t / t[-1])
        p = 2 * np.pi * np.cumsum(f0) / RATE
        y = np.zeros(n)
        for k in range(1, 20):
            h = 205 * k
            g = sum(a / (1 + ((h - c) / w) ** 2) for c, w, a in zip(f, (130, 170, 230), (1.0, 0.55, 0.18))) + 0.05
            y += np.sin(p * k + k * k) * g / k ** 0.75
        y *= np.clip(t / 0.010, 0, 1) * np.clip((t[-1] - t) / 0.060, 0, 1) ** 1.3
        out.append(np.stack([y, y], 1).astype(np.float32))
    return out


MADE["voice"] = (voice, -14, False)


# the air: these go round and round

@sound(-23, loop=True)
def birds():
    x = rec("park/park_ambience_birds", 236, 291)
    for _ in range(3):                                                        # there is a road behind the park, but not in this valley
        x = mix.tone(x, 1900, 9500)
    ring = Ring(50, 5)
    ring.x += to(seamless(x[: 54 * RATE], 4.0), -20)
    ring.room("lake", 0.25)
    return ring.x


@sound(-26, loop=True)
def crickets():
    x = mix.tone(rec("crickets/crickets_1"), 900, 9000)
    ring = Ring(len(x) / RATE, 9)
    ring.add(x, 0, 0, -0.3)
    ring.add(pitch(x, -1.3)[: ring.n], len(x) / RATE * 0.43, -5, 0.5)
    ring.room("lake", 0.15)
    return ring.x


@sound(-24, loop=True)
def shore():
    ring = Ring(36, 21)
    w = [mix.tone(fade(rec(f"waves/wave_0{k}"), 0.35, 0.6), 130, 5000) for k in (1, 2, 3, 4)]
    at = 0.0
    while at < 34:
        ring.add(to(pitch(w[int(ring.rng.integers(4))], float(ring.rng.uniform(-4, 2))), -20), at, float(ring.rng.uniform(-9, 0)), float(ring.rng.uniform(-0.8, 0.8)))
        at += float(ring.rng.uniform(1.2, 2.9))
    still = seamless(mix.tone(rec("things2/sfx100v2_loop_water_02"), 200, 4000), 0.5)
    for k in range(5):
        ring.add(to(fade(still, 0.8, 0.8), -30), k * 7.2, 0, 0.3 * (-1) ** k)
    ring.noise(300, 1500, -50, 0.4)
    return ring.x


@sound(-22, loop=True)
def rain():
    a = mix.tone(rec("rain/3"), 180, 9000)[: int(44 * RATE)]
    return seamless(a, 3.0)


@sound(-24, loop=True)
def wind():
    ring = Ring(42, 33)
    for lo, hi, db, w, slow in ((90, 260, -26, 0.7, 6), (260, 620, -29, 0.9, 9), (500, 900, -36, 1.2, 12), (1500, 4500, -47, 1.1, 8)):
        ring.noise(lo, hi, db, w, slow)
    return ring.x


@sound(-28, loop=True)
def cave():
    ring = Ring(44, 44)
    drip = [pitch(trim(rec(f"things/plop_0{k}")), 8) for k in (1, 2)]
    at = 0.8
    while at < 43:
        x = to(pitch(drip[int(ring.rng.integers(2))], float(ring.rng.uniform(-5, 6))), -22)
        pan, db = float(ring.rng.uniform(-0.9, 0.9)), float(ring.rng.uniform(-12, 0))
        ring.add(x, at, db, pan)
        if ring.rng.random() < 0.35:
            ring.add(x, at + 0.27, db - 6, pan)
        at += float(ring.rng.uniform(1.0, 4.5))
    ring.room("cave", 0.9)
    ring.noise(75, 190, -39, 0.5)
    ring.noise(300, 700, -52, 0.6)
    return ring.x


# --- out into the world ------------------------------------------------------------------------------------

def _write(path, x, bits):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    aud.Sound.buffer(np.ascontiguousarray(x, np.float32), RATE).write(path, RATE, aud.CHANNELS_STEREO, aud.FORMAT_S16, aud.CONTAINER_OGG, aud.CODEC_VORBIS, bits, 4096)


def write(path, x, bits=112000):
    """The encoder wants whole blocks, or it spoils the last one."""
    _write(path, np.pad(x, ((0, 128 + -len(x) % 128), (0, 0))), bits)


def write_ring(path, x, again=0.0, bits=128000):
    """Something that starts again from `again`, and nobody may hear where. Now and then the encoder
    swallows the very end, so this reads what was written and goes on a little further round if it has to."""
    j = int(round(again * RATE))
    for k in range(-len(x) % 64, 4096, 64):
        y = np.concatenate([x, x[j: j + k]])
        _write(path, y, bits)
        z = np.asarray(aud.Sound.file(path).data(), np.float32).reshape(-1, 2)
        if len(z) == len(y) and np.abs(z[-256:] - y[-256:]).max() < 0.05:
            break
    else:
        raise SystemExit(f"{path} has a seam")
    where = os.path.join(HERE, "..", "..", "assets", "audio", "loops.json")
    loops = json.load(open(where)) if os.path.exists(where) else {}
    loops["/".join(os.path.normpath(path)[:-4].split(os.sep)[-2:])] = round((j + k + 0.25) / RATE, 6)
    with open(where, "w", newline="\n") as f:
        json.dump(dict(sorted(loops.items())), f, indent=1)
        f.write("\n")
    return (j + k) / RATE


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for name, (f, db, loop) in MADE.items():
        name = name.rstrip("_")
        if args and name not in args:
            continue
        takes = f()
        for old in glob.glob(os.path.join(OUT, name + ".ogg")) + [p for p in glob.glob(os.path.join(OUT, name + "_*.ogg")) if p[len(os.path.join(OUT, name)) + 1: -4].isdigit()]:
            os.remove(old)
        many = isinstance(takes, list)
        for i, x in enumerate(takes if many else [takes]):
            if loop:
                x = x * 10 ** ((db - mix.loudness(x)) / 20)
            else:
                x = to(x if name == "voice" else trim(x, -60), db)
            top = float(np.abs(x).max())
            x = mix.limit(x, -1.0) if top > 0.89 else x
            path = os.path.join(OUT, f"{name}_{i + 1}.ogg" if many else name + ".ogg")
            if loop:
                write_ring(path, x)
            else:
                write(path, x)
            print(f"NOISE {name:15s} {i + 1 if many else '':>2}  {len(x) / RATE:5.2f} s  loudest {level(x):6.1f}  peak {np.abs(x).max():.2f}{'  (was %.2f)' % top if top > 0.89 else ''}")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
