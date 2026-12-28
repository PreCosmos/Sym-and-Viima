"""The orchestra: recorded instruments, tuned, and played note by note.

A recording is loaded once, its beginning is found, its real pitch is measured, and
after that it can play any note near it. Sustained instruments can hold a note for
as long as somebody wants by going round a loop in the middle of it.
"""
import glob
import hashlib
import json
import os
import re
import wave

import numpy as np

RATE = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(os.path.dirname(HERE), ".cache")
SAMPLES = os.path.join(CACHE, "samples")
STEPS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    """'F#4' -> 66"""
    m = re.fullmatch(r"([A-G])([#b]?)(-?\d)", name)
    return STEPS[m[1]] + {"#": 1, "b": -1, "": 0}[m[2]] + 12 * (int(m[3]) + 1)


def hertz(m):
    return 440.0 * 2.0 ** ((m - 69) / 12.0)


def read(path):
    """A wave file as float32, two channels, and its rate."""
    with wave.open(path, "rb") as w:
        n, ch, width, rate = w.getnframes(), w.getnchannels(), w.getsampwidth(), w.getframerate()
        raw = w.readframes(n)
    if width == 2:
        x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    elif width == 3:
        b = np.frombuffer(raw, np.uint8).reshape(-1, 3)
        x = ((b[:, 0].astype(np.int32) << 8 | b[:, 1].astype(np.int32) << 16 | b[:, 2].astype(np.int32) << 24) >> 8).astype(np.float32) / 8388608
    else:
        x = np.frombuffer(raw, "<i4").astype(np.float32) / 2147483648
    x = x.reshape(-1, ch)
    return (np.repeat(x, 2, 1) if ch == 1 else x[:, :2]).copy(), rate


def envelope(x, rate, ms=10.0):
    """How loud it is, every few milliseconds."""
    k = max(1, int(rate * ms / 1000))
    y = np.abs(x).max(1) if x.ndim > 1 else np.abs(x)
    y = y[: len(y) // k * k].reshape(-1, k)
    return np.sqrt((y ** 2).mean(1)), k


def begins(x, rate):
    e, k = envelope(x, rate, 2.0)
    loud = np.nonzero(e > e.max() * 0.035)[0]
    return max(0, int(loud[0]) * k - int(0.004 * rate)) if len(loud) else 0


def pitch(x, rate, lo=25.0, hi=5000.0):
    """The fundamental, by comparing the sound with itself (McLeod's method)."""
    y = x.mean(1)
    e, k = envelope(x, rate)
    at = int(np.argmax(e)) * k + int(0.10 * rate)
    n = min(int(0.35 * rate), 16384)
    y = y[at: at + n]
    if len(y) < 4096:
        y = x.mean(1)[: 16384]
    n = len(y)
    y = (y - y.mean()) * np.hanning(n)
    f = np.fft.rfft(y, 2 * n)
    r = np.fft.irfft(f * np.conj(f))[:n]
    s = np.cumsum(y[::-1] ** 2)[::-1]
    p = np.cumsum(y ** 2)
    m = p[::-1] + s
    d = 2 * r / np.maximum(m, 1e-12)
    a, b = int(rate / hi), min(int(rate / lo), n // 2)
    start = a
    below = np.nonzero(d[1:b] < 0)[0]
    if len(below):
        start = max(a, below[0] + 1)
    seg = d[start:b]
    if len(seg) < 3:
        return 0.0
    peaks = [i for i in range(1, len(seg) - 1) if seg[i] > seg[i - 1] and seg[i] >= seg[i + 1] and seg[i] > 0]
    if not peaks:
        return 0.0
    top = max(seg[i] for i in peaks)
    i = next(i for i in peaks if seg[i] > top * 0.90)
    u, v, w = seg[i - 1], seg[i], seg[i + 1]
    shift = 0.5 * (u - w) / (u - 2 * v + w) if u - 2 * v + w != 0 else 0.0
    return rate / (start + i + shift)


def fine(x, rate, f):
    """How far off the named pitch it is, in semitones, measured on its strongest low partials."""
    y = x.mean(1)[int(0.08 * rate): int(1.6 * rate)]
    if len(y) < 8192:
        return 0.0
    n = 1 << 18
    mag = np.abs(np.fft.rfft(y * np.hanning(len(y)), n))
    out, weight = 0.0, 0.0
    for k in (1, 2, 3):
        c = f * k * n / rate
        a, b = int(c * 2 ** (-0.7 / 12)), int(c * 2 ** (0.7 / 12)) + 2
        if b >= len(mag):
            break
        i = a + int(np.argmax(mag[a:b]))
        out += 12 * np.log2(i / c) * mag[i]
        weight += mag[i]
    return float(np.clip(out / weight, -0.7, 0.7)) if weight else 0.0


LAYERS = {"p": 0, "pp": 0, "soft": 0, "v1": 0, "vl1": 0, "vl2": 1, "v2": 1, "v3": 1, "vl3": 1, "med": 1, "medium": 1, "f": 1}
UNTUNED = {"chimes", "tubular", "glockenspiel"}          # bells: trust the name, their partials are not harmonic


def study(name):
    """Looks at every recording of an instrument once and remembers what it found."""
    folder = os.path.join(SAMPLES, name)
    note = os.path.join(folder, "_about.json")
    files = sorted(glob.glob(os.path.join(glob.escape(folder), "*.wav")))
    if not files:
        raise SystemExit(f"No recordings of {name}. Run art/audio/fetch.py first.")
    if os.path.exists(note):
        about = json.load(open(note))
        if len(about) == len(files):
            return about
    about, off = [], []
    for f in files:
        base = os.path.basename(f)[:-4]
        x, rate = read(f)
        q = re.search(r"(?:^|[_ ])([A-G]#?)(-?\d)(?=_|$|\.)", base)
        layer = next((LAYERS[w] for w in reversed(base.split("_")) if w in LAYERS), 0)
        a = begins(x, rate)
        e, k = envelope(x[a:], rate)
        d = {"file": os.path.basename(f), "rate": rate, "start": a, "layer": layer, "peak": float(np.abs(x).max()), "loud": float(np.sort(e)[-max(1, len(e) // 5):].mean()), "seconds": (len(x) - a) / rate}
        if q:
            d["named"] = midi(q[1] + q[2])
            hz = pitch(x[a:], rate)
            d["heard"] = float(69 + 12 * np.log2(hz / 440)) if hz > 0 else None
            if d["heard"] is not None and name not in UNTUNED:
                off.append(round((d["heard"] - d["named"]) / 12))
        about.append(d)
    octave = int(np.median(off)) * 12 if off else 0
    for d in about:
        if "named" in d:
            root = d["named"] + octave
            x, rate = read(os.path.join(folder, d["file"]))
            d["root"] = root + (fine(x[d["start"]:], rate, hertz(root)) if name not in UNTUNED else 0.0)
    json.dump(about, open(note, "w"), indent=1)
    return about


# ------------------------------------------------------------------ playing

def resample(x, ratio):
    """Plays x `ratio` times as fast (and so as high), with a windowed sinc."""
    if abs(ratio - 1.0) < 1e-6:
        return x.copy()
    n = int((len(x) - 1) / ratio)
    at = np.arange(n, dtype=np.float64) * ratio
    i = at.astype(np.int64)
    f = (at - i).astype(np.float32)
    half, cut = 8, min(1.0, 1.0 / ratio)
    # a table of 256 positions between two samples is plenty
    k = np.arange(-half + 1, half + 1, dtype=np.float32)
    t = (np.arange(257, dtype=np.float32) / 256)[:, None] - k[None, :]
    w = np.sinc(t * cut) * cut * (0.5 + 0.5 * np.cos(np.pi * np.clip(t / half, -1, 1)))
    w /= w.sum(1, keepdims=True)
    q = f * 256
    j = q.astype(np.int64)
    r = (q - j)[:, None]
    pad = np.pad(x, ((half, half + 1), (0, 0)))
    out = np.zeros((n, 2), np.float32)
    for m in range(2 * half):
        c = w[j, m][:, None] * (1 - r) + w[np.minimum(j + 1, 256), m][:, None] * r
        out += c.astype(np.float32) * pad[i + m + 1]
    return out


def smooth(n):
    return 0.5 - 0.5 * np.cos(np.pi * np.arange(n, dtype=np.float32) / max(n, 1))


HELD = {"violins", "violas", "cellos", "bass", "violins_trem", "violas_trem", "fiddle", "flute", "oboe", "clarinet", "horn", "bassoon", "glasses", "organ", "ocarina", "recorder_tenor",
        "recorder_alto", "recorder_soprano", "harmonica", "psaltery", "vibraphone_bowed"}
# seconds: how long they take to speak, and how long to fall silent
RELEASE = {"violins": 0.30, "violas": 0.32, "cellos": 0.34, "bass": 0.34, "violins_trem": 0.30, "violas_trem": 0.30, "fiddle": 0.12, "glasses": 0.9, "organ": 0.14, "horn": 0.22, "vibraphone_bowed": 0.8,
           "harp": 0.5, "piano": 0.28, "strumstick": 0.18, "kalimba": 0.5, "marimba": 0.35, "vibraphone": 0.5, "psaltery": 0.5, "chimes": 1.0, "tubular": 1.6, "glockenspiel": 0.9}


class Instrument:
    """One instrument and somebody who can play it."""
    shelf = {}                                                  # recordings that are already open
    heard = {}                                                  # notes that were just played, for the next time

    def __init__(s, name, seed=0):
        s.name = name
        s.about = [dict(d) for d in study(name)]
        s.tuned = [d for d in s.about if "root" in d]
        s.rng = np.random.default_rng(hash_(name) + seed)
        s.held = name in HELD
        loud = float(np.median([d["loud"] for d in s.about]))
        for d in s.about:                                       # recordings differ in level: bring them together
            d["gain"] = float((0.10 / max(d["loud"], 1e-4)) ** 0.75 * (0.10 / max(loud, 1e-4)) ** 0.25)
        s.last = None

    def sound(s, d):
        """The recording, and how long it takes to speak."""
        key = (s.name, d["file"])
        if key not in Instrument.shelf:
            x, rate = read(os.path.join(SAMPLES, s.name, d["file"]))
            x = x[d["start"]:]
            n = min(len(x), int(0.002 * rate))
            x[:n] *= smooth(n)[:, None]
            if s.name == "kalimba":                             # the thumbnail on the tine is louder than the note: round it off
                k = int(0.030 * rate)
                t = np.clip((np.arange(k) / rate - 0.008) / 0.016, 0, 1).astype(np.float32)[:, None]
                x[:k] = dull(x[: k * 2].copy(), 1100)[:k] * (1 - t) + x[:k] * t
            rise = 0.0
            if s.held:
                e, k = envelope(x[: int(1.6 * rate)], rate, 10.0)
                top = float(np.median(np.sort(e)[len(e) // 2:]))
                rise = float(np.argmax(e > top * 0.55)) * k / rate
            Instrument.shelf[key] = (x, rate, min(rise, 0.30))
        return Instrument.shelf[key]

    def pick(s, m, vel):
        """The nearest recording; now and then the second nearest, so that no two notes are quite the same."""
        layers = sorted({d["layer"] for d in s.tuned})
        want = layers[-1] if vel > 0.62 and len(layers) > 1 else layers[0]
        near = sorted((d for d in s.tuned if d["layer"] == want), key=lambda d: abs(d["root"] - m))
        best = [d for d in near[:4] if abs(d["root"] - m) < abs(near[0]["root"] - m) + 1.3]
        if len(best) > 1 and best[0] is s.last:
            best = best[1:]
        s.last = best[0]
        return best[0]

    def note(s, m, seconds, vel=0.6, cents=0.0, release=None, attack=0.0, swell=0.0):
        """A note as it comes out of the instrument, with its tail, and by how much it has to
        begin early in order to be heard in time."""
        d = s.pick(m, vel)
        x, rate, rise = s.sound(d)
        ratio = 2 ** ((m + cents / 100 - d["root"]) / 12) * rate / RATE
        rel = release if release is not None else RELEASE.get(s.name, 0.2)
        skip = 0.0
        if s.held:                                              # quick notes have no time for a slow beginning
            skip = max(0.0, rise - 0.30 * seconds)
        lead = (rise - skip) * 0.75 / max(ratio * RATE / rate, 0.5)
        need = int((seconds + rel + lead) * RATE)
        key = (s.name, d["file"], round(ratio, 5), need // 2205, round(skip, 2))
        if key in Instrument.heard:
            y = Instrument.heard[key][:need].copy()
        else:
            z = x[int(skip * rate):]
            size = (need // 2205 + 1) * 2205
            y = s.hold(z, ratio, size) if s.held else resample(z[: int(size * ratio) + 64], ratio)[:size]
            if len(Instrument.heard) > 160:
                Instrument.heard.pop(next(iter(Instrument.heard)))
            Instrument.heard[key] = y
            y = y[:need].copy()
        n = len(y)
        if n < need and not s.held:                             # it rang out by itself
            rel = 0.0
        if skip > 0:
            k = min(n, int(0.012 * RATE))
            y[:k] *= smooth(k)[:, None]
        env = np.ones(n, np.float32)
        k = min(n, int(max(rel, 0.02) * RATE))
        t = np.arange(k, dtype=np.float32) / k
        env[n - k:] = np.cos(t * np.pi / 2) ** 2 if s.held else (1 - t) ** 2 * (1 + 0.3 * t)
        if attack > 0:
            a = min(n, int(attack * RATE))
            env[:a] *= smooth(a)
        if swell:                                               # louder towards the middle, as anyone who breathes would play it
            t = np.arange(n, dtype=np.float32) / max(1, n - k)
            env *= 1 + swell * (np.sin(np.pi * np.clip(t, 0, 1)) - 0.5)
        y *= (env * d["gain"] * vel ** 1.5 * 1.9)[:, None]
        if (vel < 0.55 and not s.held) or vel < 0.40:           # softly played is also darker
            y = dull(y, 1400 + 9000 * vel ** 1.2 + hertz(m) * 2)
        return y, lead

    def hold(s, x, ratio, need):
        """As long as it takes: round and round a quiet stretch in the middle of the recording."""
        have = int(len(x) / ratio)
        if need <= have - int(0.35 * RATE):
            return resample(x[: int(need * ratio) + 64], ratio)[:need]
        y = resample(x, ratio)
        a, b = int(len(y) * 0.30), int(len(y) * 0.80)
        fade = int(0.40 * RATE)
        if b - a < fade * 3:
            a, b = int(len(y) * 0.2), int(len(y) * 0.9)
            fade = max(64, (b - a) // 4)
        # two places that look alike, so that nobody hears the seam
        w = min(4096, fade)
        ref = y[a: a + w].mean(1)
        lo, hi = max(a + fade * 2, b - int(0.15 * RATE)), b
        seg = y[lo: hi + w].mean(1)
        n = 1 << int(np.ceil(np.log2(len(seg) + w)))
        c = np.fft.irfft(np.fft.rfft(seg, n) * np.conj(np.fft.rfft(ref, n)), n)[: max(1, len(seg) - w)]
        b = lo + int(np.argmax(c))
        g = float(np.sqrt((y[a: a + fade] ** 2).mean() / max((y[b: b + fade] ** 2).mean(), 1e-9)))
        turn = y[a:b].copy()                                    # one round
        turn *= (1.0 / g) ** (1 - np.linspace(0, 1, len(turn), dtype=np.float32))[:, None]   # it starts as loud as it left off
        t = np.arange(fade, dtype=np.float32)[:, None] / fade
        seam = y[b: b + fade] if b + fade <= len(y) else np.pad(y[b:], ((0, b + fade - len(y)), (0, 0)))
        turn[:fade] = seam * np.cos(t * np.pi / 2) + turn[:fade] * np.sin(t * np.pi / 2)
        out = [y[:b]]
        size = b
        while size < need:
            out.append(turn)
            size += len(turn)
        return np.concatenate(out)[:need]

    def hit(s, which, vel=0.6, semis=0.0):
        """Drums and shakers have names instead of notes."""
        ds = [d for d in s.about if re.search(which, d["file"])]
        if not ds:
            raise KeyError(f"{s.name} has no {which}: {[d['file'] for d in s.about]}")
        d = ds[int(s.rng.integers(len(ds)))]
        x, rate, _ = s.sound(d)
        y = resample(x, 2 ** (semis / 12) * rate / RATE)
        return y * (d["gain"] * vel ** 1.5 * 1.9)


class Air:
    """Not an instrument at all: a warm, slow, breathing tone, for everything that cannot be seen."""
    held = True
    name = "air"

    def __init__(s, _name="air", seed=0):
        s.rng = np.random.default_rng(77 + seed)

    def note(s, m, seconds, vel=0.6, cents=0.0, release=None, attack=0.0, swell=0.0):
        up, rel = max(attack, min(0.9, seconds * 0.4)), release if release is not None else 1.5
        n = int((seconds + rel) * RATE)
        t = np.arange(n, dtype=np.float64) / RATE
        y = np.zeros((n, 2), np.float32)
        f = hertz(m)
        for k in range(1, 6):
            if f * k > 9000:
                break
            for detune in (-3.5, 0.0, 4.0):
                side = s.rng.uniform(0.25, 0.75)
                w = 2 * np.pi * f * k * 2 ** ((detune * s.rng.uniform(0.7, 1.3) + cents) / 1200)
                breath = 1 + 0.35 * np.sin(2 * np.pi * s.rng.uniform(0.05, 0.17) * t + s.rng.uniform(0, 6.28))
                v = (np.sin(w * t + s.rng.uniform(0, 6.28)) * breath * (0.045 / k ** 1.9)).astype(np.float32)
                y[:, 0] += v * np.cos(side * np.pi / 2)
                y[:, 1] += v * np.sin(side * np.pi / 2)
        a, b = min(n, int(up * RATE)), min(n, int(rel * RATE))
        env = np.ones(n, np.float32)
        env[:a] = smooth(a)
        env[n - b:] *= 1 - smooth(b)
        return y * (env * vel ** 1.3)[:, None], up * 0.25


def hash_(name):
    return int(hashlib.md5(name.encode()).hexdigest()[:8], 16)


def dull(y, hz):
    """A gentle low-pass: 6 dB per octave above hz."""
    n = 1 << int(np.ceil(np.log2(len(y) + 256)))
    f = np.fft.rfftfreq(n, 1 / RATE)
    g = 1 / np.sqrt(1 + (f / hz) ** 2)
    return np.fft.irfft(np.fft.rfft(y, n, axis=0) * g[:, None], n, axis=0)[: len(y)].astype(np.float32)


if __name__ == "__main__":
    import sys
    from concurrent.futures import ProcessPoolExecutor
    names = sys.argv[1:] or sorted(os.listdir(SAMPLES))
    with ProcessPoolExecutor(12) as pool:
        for n, about in zip(names, pool.map(study, names)):
            tuned = [d for d in about if "root" in d]
            if tuned:
                wrong = sum(1 for d in tuned if d["heard"] is not None and abs((d["heard"] - d["root"] + 6) % 12 - 6) > 0.8 or d["heard"] is not None and abs(d["heard"] - d["root"]) > 6)
                print(f"{n:18s} {len(about):3d} notes {min(d['root'] for d in tuned):5.1f} to {max(d['root'] for d in tuned):5.1f}  octave {round(tuned[0]['root'] - tuned[0]['named']):+3d}  detuned up to {max(abs(d['root'] - round(d['root'])) for d in tuned) * 100:3.0f} cents  layers {sorted({d['layer'] for d in about})}  {min(d['seconds'] for d in about):4.1f}-{max(d['seconds'] for d in about):4.1f} s  misheard {wrong}")
            else:
                print(f"{n:18s} {len(about):3d} sounds  {min(d['seconds'] for d in about):4.1f}-{max(d['seconds'] for d in about):4.1f} s  {[d['file'][:-4] for d in about][:4]}")
