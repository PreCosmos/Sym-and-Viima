"""The mixing desk: tone, room, balance and loudness.

Nobody listens while this runs, so nothing here is left to taste: every part is measured
the way ears hear it, and set to the level that the score asks for.
"""
import numpy as np

from band import RATE


def spectrum(x, gain):
    """Applies gain(frequencies) to a sound."""
    n = 1 << int(np.ceil(np.log2(len(x) + 2048)))
    f = np.fft.rfftfreq(n, 1 / RATE)
    g = gain(f)
    return np.fft.irfft(np.fft.rfft(x, n, axis=0) * (g[:, None] if x.ndim > 1 else g), n, axis=0)[: len(x)].astype(np.float32)


def tone(x, lo=0.0, hi=0.0, shelves=()):
    """lo: nothing below this. hi: nothing above it. shelves: (from Hz, dB) lifts or lowers everything above."""
    def gain(f):
        g = np.ones_like(f)
        if lo:
            r = (np.maximum(f, 1e-3) / lo) ** 4
            g *= np.sqrt(r / (1 + r))
        if hi:
            g *= 1 / np.sqrt(1 + (f / hi) ** 4)
        for at, db in shelves:
            r = (f / at) ** 2
            g *= 10 ** (db / 20 * r / (1 + r))
        return g
    return spectrum(x, gain)


def ears(x):
    """What is left of a sound once ears have weighed it (after ITU-R BS.1770)."""
    def gain(f):
        r = (f / 1500.0) ** 2
        high = 10 ** (4.0 / 20 * r / (1 + r))
        q = (np.maximum(f, 1e-3) / 48.0) ** 4
        return high * np.sqrt(q / (1 + q))
    return spectrum(x, gain)


def loudness(x, gate=-10.0, window=0.4):
    """In LUFS: the average of all the moments that are not much quieter than the rest."""
    y = ears(x)
    n, hop = int(window * RATE), int(window * RATE / 4)
    c = np.concatenate([[0.0], np.cumsum((y.astype(np.float64) ** 2).sum(1))])
    i = np.arange(0, max(1, len(y) - n), hop)
    p = (c[np.minimum(i + n, len(y))] - c[i]) / n
    p = p[p > 10 ** (-7)]
    if len(p) == 0:
        return -90.0
    mean = p.mean()
    p = p[p > mean * 10 ** (gate / 10)]
    return float(-0.691 + 10 * np.log10(p.mean()))


ROOMS = {                       # seconds until silence: low, middle, high; how far away the walls are; brightness
    "room": (0.9, 0.8, 0.5, 0.010, 7000),
    "hall": (2.5, 2.2, 1.2, 0.024, 7500),
    "lake": (3.6, 3.4, 1.9, 0.034, 8500),
    "cave": (6.0, 5.2, 2.4, 0.045, 5500),
}
_made = {}


def room(name):
    """An impulse response made of nothing but dying noise and a handful of first echoes."""
    if name in _made:
        return _made[name]
    low, mid, high, far, bright = ROOMS[name]
    rng = np.random.default_rng(len(name) * 1009 + 5)
    n = int(max(low, mid) * 1.1 * RATE)
    t = np.arange(n) / RATE
    y = np.zeros((n, 2), np.float32)
    f = np.fft.rfftfreq(n, 1 / RATE)
    edges = [0, 180, 500, 1400, 3600, 8000, 22050]
    times = np.interp([0, 1, 2, 3, 4, 5], [0, 2, 5], [low, mid, high])
    for i in range(6):
        for c in range(2):
            z = np.fft.rfft(rng.normal(size=n))
            z *= ((f >= edges[i]) & (f < edges[i + 1])).astype(float)
            y[:, c] += (np.fft.irfft(z, n) * np.exp(-6.91 * t / times[i])).astype(np.float32)
    y *= (1 - np.exp(-t / 0.018))[:, None]
    wet = np.zeros((n + int(far * RATE), 2), np.float32)
    wet[int(far * RATE):] = y / np.sqrt((y ** 2).sum(0)).mean()
    for _ in range(14):
        at = int((far * 0.45 + rng.exponential(far * 0.9)) * RATE)
        if at < n:
            side = rng.uniform(0.1, 0.9)
            wet[at] += np.array([np.cos(side * np.pi / 2), np.sin(side * np.pi / 2)]) * rng.uniform(0.05, 0.16) * rng.choice([-1, 1])
    wet = tone(wet, lo=170, hi=bright)
    _made[name] = wet
    return wet


def reverb(x, name):
    h = room(name)
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    y = np.fft.irfft(np.fft.rfft(x, n, axis=0) * np.fft.rfft(h, n, axis=0), n, axis=0)
    return y[: len(x)].astype(np.float32)


def place(x, pan, width=1.0):
    """Somewhere between left (-1) and right (1); width 0 is a point, 1 is as recorded."""
    mid, side = x.mean(1), (x[:, 0] - x[:, 1]) * 0.5 * width
    a = (pan + 1) * np.pi / 4
    return np.stack([(mid * np.cos(a) * 1.414 + side), (mid * np.sin(a) * 1.414 - side)], 1).astype(np.float32)


def follow(p, up, down):
    """An envelope that rises quickly and falls slowly (per block)."""
    out = np.empty_like(p)
    v = p[0]
    for i, k in enumerate(p):
        v += (k - v) * (up if k > v else down)
        out[i] = v
    return out


def glue(x, above=-22.0, ratio=1.7):
    """A gentle hand on the fader whenever everybody plays at once."""
    hop = 256
    m = len(x) // hop + 1
    y = np.pad(ears(x), ((0, m * hop - len(x)), (0, 0)))
    p = np.sqrt((y.reshape(m, hop, 2) ** 2).mean((1, 2)))
    db = 20 * np.log10(np.maximum(follow(p, 0.12, 0.012), 1e-6))
    cut = -np.maximum(0, db - above) * (1 - 1 / ratio)
    g = 10 ** (np.interp(np.arange(len(x)), (np.arange(m) + 0.5) * hop, cut) / 20)
    return x * g[:, None].astype(np.float32)


def limit(x, ceiling=-1.2):
    """No peak gets past here."""
    top = 10 ** (ceiling / 20)
    hop = 64
    m = len(x) // hop + 1
    p = np.pad(np.abs(x).max(1), (0, m * hop - len(x))).reshape(m, hop).max(1)
    need = np.minimum(1.0, top / np.maximum(p, 1e-9))
    k = 5                                                       # look a little ahead
    w = np.lib.stride_tricks.sliding_window_view(np.pad(need, (k, k), constant_values=1.0), 2 * k + 1).min(1)
    g = 1 - follow(1 - w, 0.7, 0.02)
    g = np.minimum(np.convolve(np.pad(g, (k, k), mode="edge"), np.ones(2 * k + 1) / (2 * k + 1), "valid"), w)
    return np.clip(x * np.interp(np.arange(len(x)), (np.arange(m) + 0.5) * hop, g)[:, None], -top, top).astype(np.float32)


def master(x, target=-17.0, shelves=((9000, 1.5),), press=True):
    x = tone(x, lo=28, shelves=shelves)
    x = x * 10 ** ((-19.0 - loudness(x)) / 20)
    if press:
        x = glue(x)
    x = x * 10 ** ((target - loudness(x)) / 20)
    return limit(x)
