"""Paints the clouds: a long strip of cumulus that wraps around the horizon.

    python art/make_sky.py [preview.png]

The strip stores shape, not colour, so the sky shader can light the same clouds
at dawn, noon and midnight:  R, G = which way the surface faces (right, up),
B = how thick the cloud is, A = distance to the edge (0.5 is the edge itself).
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "assets", "textures"))


def noise(w, h, size, seed):
    """Smooth noise in 0..1 with blobs `size` pixels wide."""
    g = np.random.default_rng(seed).random((int(h / size) + 3, int(w / size) + 3))
    x, y = np.arange(w) / size, np.arange(h) / size
    i, j = x.astype(int), y.astype(int)
    f, k = x - i, (y - j)[:, None]
    f, k = f * f * (3 - 2 * f), k * k * (3 - 2 * k)
    top = g[j][:, i] * (1 - f) + g[j][:, i + 1] * f
    low = g[j + 1][:, i] * (1 - f) + g[j + 1][:, i + 1] * f
    return top * (1 - k) + low * k


def remap(a, dx, dy):
    h, w = a.shape
    y, x = np.mgrid[0:h, 0:w]
    u, v = np.clip(x + dx, 0, w - 1.001), np.clip(y + dy, 0, h - 1.001)
    i, j = u.astype(int), v.astype(int)
    f, k = u - i, v - j
    return (a[j, i] * (1 - f) + a[j, i + 1] * f) * (1 - k) + (a[j + 1, i] * (1 - f) + a[j + 1, i + 1] * f) * k


def blur(a, r):
    r = max(1, int(r))
    for _ in range(3):
        for axis in (0, 1):
            p = np.pad(a, [(r + 1, r) if q == axis else (0, 0) for q in (0, 1)], mode="edge")
            c = np.cumsum(p, axis)
            n = c.shape[axis]
            a = (np.take(c, range(2 * r + 1, n), axis) - np.take(c, range(0, n - 2 * r - 1), axis)) / (2 * r + 1)
    return a


def normals(z):
    gy, gx = np.gradient(z)
    n = np.stack([-gx, -gy, np.ones_like(z)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def cloud(job):
    """One heap: broad below, cauliflower on top, worn away underneath."""
    seed, w, h, towers, edge = job
    rnd = np.random.default_rng(seed)
    pad = int(h * .35 + 24)
    W, H = int(w * 1.25 + pad * 2), int(h * 1.35 + pad * 2)
    cx, base = W / 2, pad
    Y, X = np.mgrid[0:H, 0:W].astype(float)
    z, sd = np.full((H, W), -1e3), np.full((H, W), -1e3)
    n = max(5, int(w / h * 4))
    peak = [(rnd.uniform(-.55, .55), rnd.uniform(.65, 1.0)) for _ in range(towers)]
    puffs = []
    for i in range(n):
        t = (i + .5) / n * 2 - 1
        top = max(p * math.exp(-((t - c) / .36) ** 2) for c, p in peak) * (1 - t ** 4 * .8) + .14
        r = h * (.17 + .15 * top) * rnd.uniform(.85, 1.15)
        y = 0
        while y < h * top:
            puffs.append((cx + t * w / 2 + rnd.uniform(-.3, .3) * r, base + y + r * .4, r, rnd.uniform(-.3, .5) * r))
            y += r * .8
    grown = list(puffs)
    for level in (1, 2, 3):
        new = []
        for x, y, r, d in grown:
            for j in range((0, 6, 4, 3)[level]):
                a = rnd.uniform(-.1, math.pi + .1)
                q = r * rnd.uniform(.38, .62)
                if q < edge * .7:
                    continue
                e = r * rnd.uniform(.60, .90)
                new.append((x + math.cos(a) * e, y + math.sin(a) * e, q, d + r * rnd.uniform(-.35, .45)))
        grown = new
        puffs += new
    for x, y, r, d in puffs:
        m = int(r + edge * 2 + 3)
        s = np.s_[max(0, int(y) - m):int(y) + m, max(0, int(x) - m):int(x) + m]
        q = np.hypot(X[s] - x, (Y[s] - y) * 1.05)
        nz = d + np.sqrt(np.maximum(r * r - q * q, 0)) - np.maximum(q - r, 0) * 3
        k = max(3., r * .42)
        hh = np.clip(.5 + .5 * (nz - z[s]) / k, 0, 1)
        z[s] = np.where(z[s] < -500, nz, z[s] + (nz - z[s]) * hh + k * hh * (1 - hh))
        sd[s] = np.maximum(sd[s], r - q)
    z = np.maximum(np.where(z < -500, 0, z), 0)
    sd = np.maximum(sd, -edge * 3)
    n1, n2, n3 = noise(W, H, h * .42 + 12, seed + 3), noise(W, H, h * .16 + 9, seed + 4), noise(W, H, h * .05 + 6, seed + 5)
    lift = (Y - base) / (h * .13) + (n1 - .5) * 2.2 + (n2 - .5) * 1.9 + (n3 - .5) * .6
    sd = np.minimum(sd, lift * edge * 1.3)
    k = edge * 1.25
    dx, dy = (n1 - .5) * k * 2.4 + (n2 - .5) * k * 1.9 + (n3 - .5) * k, (n1[::-1] - .5) * k * 2 + (n2[::-1] - .5) * k * 1.9 + (n3[::-1] - .5) * k
    z, sd = remap(z, dx, dy), remap(sd, dx, dy)
    N = normals(blur(z, max(1, edge * .25))) * .60 + normals(blur(z, h * .035 + 2)) * .45 + normals(blur(z, h * .10 + 4) * 1.6) * .35
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    return np.stack([N[..., 0], N[..., 1], np.clip((Y - base) / h, 0, 1), np.clip(.5 + sd / (2 * edge), 0, 1)], -1), cx, base


def strip(name, w, h, heaps, edge, pool):
    """heaps: (centre, base, width, height, towers), furthest first."""
    out = np.zeros((h, w, 4))
    out[..., 1] = .3
    jobs = [(100 + i * 7, cw, ch, t, edge) for i, (_, _, cw, ch, t) in enumerate(heaps)]
    for (cx, base, *_), (c, ox, oy) in zip(heaps, pool.map(cloud, jobs)):
        H, W = c.shape[:2]
        y0 = int(base - oy)
        ys = np.arange(max(0, y0), min(h, y0 + H))
        xs = (np.arange(W) + int(cx - ox)) % w
        c = c[ys - y0]
        ix = np.ix_(ys, xs)
        on = np.clip((c[..., 3:4] - .42) / .16, 0, 1)
        old = out[ix]
        new = old * (1 - on) + c * on
        new[..., 3] = np.maximum(old[..., 3], c[..., 3])
        far_ = old[..., 3] < .3
        new[..., :3] = np.where(far_[..., None], c[..., :3], new[..., :3])
        out[ix] = new
    out[..., :2] = out[..., :2] * .5 + .5
    im = (np.clip(out, 0, 1) * 255).astype("uint8")[::-1]
    Image.fromarray(im, "RGBA").save(os.path.join(OUT, name))
    return im


def main():
    rnd = np.random.default_rng(11)
    with ProcessPoolExecutor(12) as pool:
        # 0 to 56 degrees above the horizon
        near = strip("clouds_near.png", 4096, 640, [
            (1000, 350, 330, 74, 2), (1840, 430, 280, 50, 1), (2760, 380, 380, 80, 2), (3420, 440, 260, 44, 1), (650, 500, 230, 40, 1), (2450, 520, 290, 46, 2),
            (1330, 120, 700, 210, 2), (3050, 130, 640, 180, 2), (320, 75, 980, 320, 3), (3700, 100, 760, 270, 2), (2080, 80, 1150, 330, 4)], 7, pool)
        x, rows = 0, []
        while x < 4096:                         # 0 to 17.5 degrees
            w = rnd.uniform(200, 460)
            rows.append((x, rnd.uniform(12, 30), w, min(112, w * rnd.uniform(.20, .34)), int(rnd.integers(1, 4))))
            x += w * rnd.uniform(.6, 1.1)
        far = strip("clouds_far.png", 4096, 200, rows, 4, pool)
    if len(sys.argv) > 1:
        L = np.array([.62, .66, .42])
        ims = []
        for t in (near, far):
            f = t.astype(float) / 255
            n = np.stack([f[..., 0] * 2 - 1, f[..., 1] * 2 - 1], -1)
            nz = np.sqrt(np.maximum(0, 1 - (n ** 2).sum(-1)))
            k = np.clip((n[..., 0] * L[0] + n[..., 1] * L[1] + nz * L[2]) * .5 + .5, 0, 1)
            s = (np.clip((k - .50) / .12, 0, 1) * .6 + np.clip((k - .72) / .12, 0, 1) * .4)[..., None]
            c = np.array([150, 170, 216]) * (1 - s) + np.array([255, 252, 244]) * s
            al = np.clip((f[..., 3:4] - .46) / .08, 0, 1)
            ims.append(np.clip(np.array([92, 160, 222]) * (1 - al) + c * al, 0, 255).astype("uint8"))
        Image.fromarray(np.concatenate(ims, 0)).resize((2048, 420), Image.LANCZOS).save(sys.argv[1])


if __name__ == "__main__":
    main()
