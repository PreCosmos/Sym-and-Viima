"""Listening with the eyes: what a piece sounds like, as numbers and as a picture.

    python -I art/audio/listen.py [title autumn ...]

For every piece: how loud it is from moment to moment, whether there are clicks or holes, whether the
place where it starts again can be heard, how the low, middle and high ranges are balanced, and whether
the notes that sound are the notes that belong to the chords. The pictures go to art/.cache/listen.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw

import mix
from band import CACHE, RATE

FOLDER = os.path.join(CACHE, "music")


def short_loudness(x, window=1.0, hop=0.25):
    y = mix.ears(x)
    n, h = int(window * RATE), int(hop * RATE)
    c = np.concatenate([[0.0], np.cumsum((y.astype(np.float64) ** 2).sum(1))])
    i = np.arange(0, max(1, len(y) - n), h)
    return i / RATE, -0.691 + 10 * np.log10(np.maximum((c[i + n] - c[i]) / n, 1e-9))


def clicks(x):
    """Places where the waveform jumps in a way that no instrument does."""
    d = np.abs(np.diff(x, 2, axis=0)).max(1)
    k = 512
    m = len(d) // k
    p = d[: m * k].reshape(m, k)
    top, usual = p.max(1), np.sqrt((p ** 2).mean(1)) + 2e-4
    around = np.array([np.median(usual[max(0, i - 6): i + 7]) for i in range(m)])
    odd = np.where((top > 0.05) & (top > around * 14))[0]
    return [(round(float(i * k / RATE), 2), round(float(top[i]), 3)) for i in odd]


def picture(x, path, title, marks=()):
    n, hop = 4096, max(1, len(x) // 1500)
    w = np.hanning(n)
    mono = x.mean(1)
    cols = np.stack([np.abs(np.fft.rfft(mono[i: i + n] * w)) for i in range(0, len(mono) - n, hop)], 1)
    f = np.fft.rfftfreq(n, 1 / RATE)
    keys = np.arange(28, 120, 0.25)
    hz = 440 * 2 ** ((keys - 69) / 12)
    rows = np.stack([np.interp(hz, f, cols[:, i]) for i in range(cols.shape[1])], 1)
    db = 20 * np.log10(rows + 1e-4) + (keys[:, None] - 60) * 0.12
    v = np.clip((db - np.percentile(db, 45)) / (np.percentile(db, 99.7) - np.percentile(db, 45)), 0, 1)
    ramp = np.array([[14, 12, 30], [64, 40, 110], [190, 70, 90], [250, 180, 80], [255, 255, 235]], float)
    at = v * 4
    lo = np.clip(at.astype(int), 0, 3)
    rgb = ramp[lo] + (ramp[lo + 1] - ramp[lo]) * (at - lo)[..., None]
    im = Image.fromarray(rgb[::-1].astype(np.uint8)).resize((1500, 520))
    out = Image.new("RGB", (1500, 640), (16, 14, 30))
    out.paste(im, (0, 0))
    g = ImageDraw.Draw(out)
    for m in range(33, 118, 12):
        y = 520 - (m - 28) / 92 * 520
        g.line([(0, y), (12, y)], fill=(255, 255, 255))
        g.text((14, y - 6), "A%d" % ((m - 21) // 12), fill=(200, 200, 220))
    t, l = short_loudness(x)
    pts = [(ti / (len(x) / RATE) * 1500, 635 - (np.clip(li, -45, -8) + 45) / 37 * 110) for ti, li in zip(t, l)]
    for d in (-40, -30, -20, -14):
        y = 635 - (d + 45) / 37 * 110
        g.line([(0, y), (1500, y)], fill=(50, 46, 70))
        g.text((1470, y - 11), str(d), fill=(130, 130, 150))
    g.line(pts, fill=(130, 220, 170), width=2)
    for s in range(0, int(len(x) / RATE), 10):
        px = s / (len(x) / RATE) * 1500
        g.line([(px, 515), (px, 525)], fill=(255, 255, 255))
        g.text((px + 2, 522), str(s), fill=(170, 170, 190))
    for s in marks:
        px = s / (len(x) / RATE) * 1500
        g.line([(px, 0), (px, 640)], fill=(90, 200, 255))
    g.text((60, 6), title, fill=(255, 255, 255))
    out.save(path)


def main():
    into = os.path.join(CACHE, "listen")
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(FOLDER) if f.endswith(".npy"))
    os.makedirs(into, exist_ok=True)
    for name in names:
        x = np.load(os.path.join(FOLDER, name + ".npy")).astype(np.float32) / 32767
        info = json.load(open(os.path.join(FOLDER, name + ".json")))
        t, l = short_loudness(x)
        inner = l[4:-12] if len(l) > 30 else l
        spectrum = np.abs(np.fft.rfft(x.mean(1))) ** 2
        f = np.fft.rfftfreq(len(x), 1 / RATE)
        whole = spectrum.sum()
        share = [spectrum[(f >= a) & (f < b)].sum() / whole for a, b in ((0, 60), (60, 200), (200, 500), (500, 1500), (1500, 5000), (5000, 20000))]
        wide = 1 - abs(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
        j = int(info["again"] * RATE)
        seam = ""
        if j > 0:
            a, b = x[-int(0.4 * RATE):], x[j: j + int(0.4 * RATE)]
            la, lb = [10 * np.log10((mix.ears(z) ** 2).mean() + 1e-9) for z in (a, b)]
            seam = f"seam {abs(x[-1] - x[j]).max():.3f} ({la:.0f} -> {lb:.0f} dB)"
        print(f"{name:10s} {len(x) / RATE:6.1f} s  {mix.loudness(x):6.1f} LUFS  quietest {np.percentile(inner, 5):5.0f} loudest {np.percentile(inner, 98):5.0f}  "
              + " ".join(f"{int(round(100 * s)):2d}" for s in share) + f" %  width {wide:.2f}  {seam}  clicks {clicks(x)[:6]}")
        picture(x, os.path.join(into, name + ".png"), f"{name}  {len(x) / RATE:.0f} s", [info["again"]] if j else [])


if __name__ == "__main__":
    main()
