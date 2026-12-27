"""Draws the few textures the game needs. Run: python art/make_textures.py"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures")
os.makedirs(OUT, exist_ok=True)


def leaf_shape(kind, length, width):
    """Outline of one leaf pointing along +x, centred on its middle."""
    pts = []
    n = 26
    if kind == "maple":                  # five pointed lobes
        lobes = [(0, .62), (28, .27), (52, .54), (84, .24), (118, .38), (158, .16), (180, .30)]
        half = [(math.cos(math.radians(a)) * r * length, math.sin(math.radians(a)) * r * length) for a, r in lobes]
        return half + [(x, -y) for x, y in half[-2:0:-1]]
    for side in (1, -1):
        for i in (range(n + 1) if side == 1 else range(n, -1, -1)):
            t = i / n
            w = math.sin(math.pi * t ** .82) ** .85
            if kind == "oak":
                w *= .72 + .28 * abs(math.cos(t * math.pi * 4.2)) ** .6
            elif kind == "birch":
                w *= 1 + .08 * (1 if i % 2 else -1) * (0 < i < n)
            pts.append(((t - .5) * length, w * width * side))
    return pts


def clump(name, count, length, width, spread, seed, kind="plain", size=512, droop=0.0, core=.30):
    """A spray of leaves. Red = tone of each leaf, alpha = shape. The middle is
    filled so that crowns look dense."""
    rnd = random.Random(seed)
    S = size * 2
    tone, mask = Image.new("L", (S, S), 90), Image.new("L", (S, S), 0)
    dt, dm = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    order = []
    for i in range(count):
        a = math.tau * i * .381966
        r = math.sqrt((i + .5) / count)
        order.append((r, a))
    order.sort(reverse=True)               # outer leaves first, inner ones on top
    if core:
        r = S * spread * core
        dm.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], fill=255)
    for r, a in order:
        a += rnd.uniform(-.25, .25)
        R = S * spread * r
        cx, cy = S / 2 + math.cos(a) * R, S / 2 + math.sin(a) * R
        ang = a + rnd.uniform(-.55, .55)
        if droop:
            ang = lerp_(ang, math.pi / 2, droop)
        L, W = S * length * rnd.uniform(.82, 1.15), S * width * rnd.uniform(.85, 1.15)
        c, s_ = math.cos(ang), math.sin(ang)
        T = lambda p: (cx + p[0] * c - p[1] * s_, cy + p[0] * s_ + p[1] * c)
        shape = [T(p) for p in leaf_shape(kind, L, W)]
        k = rnd.uniform(.0, 1.0)
        v = int(112 + 95 * k * (1.12 - .45 * r) + 20 * (.5 - math.sin(ang)) * .5)
        dt.polygon(shape, fill=max(40, v - 46))
        dt.polygon([T((p[0] * .93, p[1] * .84)) for p in leaf_shape(kind, L, W)], fill=min(255, v))
        half = [T((p[0] * .90, p[1] * .78)) for p in leaf_shape(kind, L, W) if p[1] >= 0] + [T((L * .45, 0)), T((-L * .45, 0))]
        dt.polygon(half, fill=min(255, v + 18))
        dt.line([T((-L * .5, 0)), T((L * .42, 0))], fill=max(40, v - 34), width=max(1, int(S * .0030)))
        dm.polygon(shape, fill=255)
    save_tone(name, tone, mask, size)


def save_tone(name, tone, mask, size, h=None):
    """Bleed the tones outwards so that mipmaps never pick up a dark fringe."""
    size = (size, h or size)
    t = tone.resize(size, Image.LANCZOS)
    m = mask.resize(size, Image.LANCZOS)
    a = np.asarray(m, float) / 255
    v = np.asarray(t, float)
    w = (a > .5).astype(float)
    fill, wt = v * w, w
    for r in (2, 4, 8, 16, 32):
        f = np.asarray(Image.fromarray((np.clip(fill, 0, 255)).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float)
        q = np.asarray(Image.fromarray((np.clip(wt, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r)), float) / 255
        g = np.where(q > .004, f / np.maximum(q, .004), 130)
        fill = np.where(wt > .5, fill, np.where(q > .02, g, fill))
        wt = np.where(wt > .5, wt, (q > .02) * 1.0)
    v = np.where(w > 0, v, np.where(wt > 0, fill, 130)).clip(0, 255).astype("uint8")
    im = Image.fromarray(v)
    Image.merge("RGBA", (im, im, im, m)).save(os.path.join(OUT, name + ".png"))


def strands(name, seed, size=512):
    """A hanging curtain of narrow leaves, for willows. Top of the picture = branch."""
    rnd = random.Random(seed)
    S = size * 2
    tone, mask = Image.new("L", (S, S), 90), Image.new("L", (S, S), 0)
    dt, dm = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    for i in range(9):
        x0 = S * (.10 + .80 * i / 8 + rnd.uniform(-.03, .03))
        L = S * rnd.uniform(.72, .97)
        ph, amp = rnd.uniform(0, 6), S * rnd.uniform(.008, .022)
        X = lambda y: x0 + math.sin(y / S * 5 + ph) * amp * (y / S)
        for y in range(0, int(L), 6):
            dm.line([(X(y), y), (X(y + 6), y + 6)], fill=255, width=int(S * .006))
            dt.line([(X(y), y), (X(y + 6), y + 6)], fill=100, width=int(S * .006))
        n = int(L / (S * .034))
        for j in range(n):
            y = S * .01 + j * S * .034
            for side in (1, -1):
                ang = math.pi / 2 - side * rnd.uniform(.28, .62)
                ln, wd = S * rnd.uniform(.060, .080) * (1 - .35 * y / S), S * .0085
                c, s_ = math.cos(ang), math.sin(ang)
                sh = [(X(y) + (p[0] + ln / 2) * c - p[1] * s_, y + (p[0] + ln / 2) * s_ + p[1] * c) for p in leaf_shape("plain", ln, wd)]
                v = rnd.randint(125, 235)
                dt.polygon(sh, fill=v)
                dm.polygon(sh, fill=255)
    save_tone(name, tone, mask, size)


def needles(name, seed, size=512):
    """One fir branch seen from above, tip at the bottom."""
    rnd = random.Random(seed)
    S = size * 2
    tone, mask = Image.new("L", (S, S), 90), Image.new("L", (S, S), 0)
    dt, dm = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    twigs = [((S * .5, S * .02), (S * .5, S * .97), 1.0)]
    for i in range(9):
        y = S * (.06 + .092 * i)
        for side in (1, -1):
            ln = S * (.43 * math.sin(math.pi * min(1, .28 + i / 10.5)) + .03) * rnd.uniform(.9, 1.08)
            twigs.append(((S * .5, y), (S * .5 + side * ln * .92, y + ln * .55), .8))
    for (x0, y0), (x1, y1), k in twigs:
        d = math.hypot(x1 - x0, y1 - y0)
        ax, ay = (x1 - x0) / d, (y1 - y0) / d
        n = int(d / (S * .0085))
        for j in range(n):
            t = j / n
            px, py = x0 + ax * d * t, y0 + ay * d * t
            for side in (1, -1):
                ln = S * .066 * (1 - .55 * t ** 2) * rnd.uniform(.8, 1.15) * k
                q = math.atan2(ay, ax) + side * rnd.uniform(.55, .85)
                v = rnd.randint(110, 225)
                e = (px + math.cos(q) * ln, py + math.sin(q) * ln)
                w = int(S * .0088)
                dt.line([(px, py), e], fill=v, width=w)
                dm.line([(px, py), e], fill=255, width=w)
        dt.line([(x0, y0), (x1, y1)], fill=95, width=int(S * .005))
    save_tone(name, tone, mask, size)


def frond(name, seed, size=512):
    """A fern leaf, root at the bottom."""
    rnd = random.Random(seed)
    W, H = size, size * 2
    tone, mask = Image.new("L", (W * 2, H * 2), 90), Image.new("L", (W * 2, H * 2), 0)
    dt, dm = ImageDraw.Draw(tone), ImageDraw.Draw(mask)
    S = W * 2
    n = 25
    for i in range(n):
        t = i / (n - 1)
        y = H * 2 * (.97 - .93 * t)
        ln = S * .47 * math.sin(math.pi * min(1, .16 + .84 * t)) ** .7 * (1 - t ** 3 * .6)
        for side in (1, -1):
            ang = -side * .22 + (0 if side == 1 else math.pi)
            c, s_ = math.cos(ang), math.sin(ang)
            pts = []
            m = 18
            for e in (1, -1):
                for j in (range(m + 1) if e == 1 else range(m, -1, -1)):
                    u = j / m
                    w = S * .030 * (1 - u) ** .7 * (.72 + .28 * abs(math.sin(u * math.pi * 7)))
                    pts.append((S / 2 + ln * u * c - w * e * s_, y + ln * u * s_ + w * e * c))
            v = rnd.randint(130, 225)
            dt.polygon(pts, fill=v)
            dm.polygon(pts, fill=255)
            dt.line([(S / 2, y), (S / 2 + ln * .9 * c, y + ln * .9 * s_)], fill=v - 40, width=3)
    dt.line([(S / 2, H * 2 * .99), (S / 2, H * 2 * .05)], fill=90, width=int(S * .014))
    dm.line([(S / 2, H * 2 * .99), (S / 2, H * 2 * .05)], fill=255, width=int(S * .014))
    save_tone(name, tone, mask, W, H)


def tile_noise(size, cells, seed):
    """Smooth noise that wraps, from a random lattice."""
    rng = np.random.default_rng(seed)
    g = rng.random((cells, cells))
    x = np.arange(size) * cells / size
    i = np.floor(x).astype(int)
    f = x - i
    f = f * f * (3 - 2 * f)
    a, b = i % cells, (i + 1) % cells
    top = g[np.ix_(a, a)] * (1 - f)[None, :] + g[np.ix_(a, b)] * f[None, :]
    bot = g[np.ix_(b, a)] * (1 - f)[None, :] + g[np.ix_(b, b)] * f[None, :]
    return top * (1 - f)[:, None] + bot * f[:, None]


def noise_map():
    """r: broad patches, g: brush strokes, b: fine grain. Tiles seamlessly."""
    n = 512
    r = sum(tile_noise(n, c, s) * k for c, s, k in ((6, 1, .55), (13, 2, .3), (29, 3, .15)))
    g = sum(tile_noise(n, c, s) * k for c, s, k in ((24, 4, .6), (53, 5, .4)))
    b = sum(tile_noise(n, c, s) * k for c, s, k in ((90, 6, .5), (170, 7, .5)))
    chans = []
    for a in (r, g, b):
        a = (a - a.min()) / (a.max() - a.min())
        chans.append(Image.fromarray((a * 255).astype("uint8")))
    Image.merge("RGB", chans).save(os.path.join(OUT, "noise.png"))


def soft_dot():
    n = 128
    y, x = np.mgrid[0:n, 0:n]
    d = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2)
    a = np.clip(1 - d, 0, 1) ** 2
    im = np.full((n, n, 4), 255, "uint8")
    im[..., 3] = (a * 255).astype("uint8")
    Image.fromarray(im).save(os.path.join(OUT, "dot.png"))


def sparkle():
    n = 128
    y, x = np.mgrid[0:n, 0:n]
    u, v = np.abs(x - n / 2 + .5) / (n / 2), np.abs(y - n / 2 + .5) / (n / 2)
    a = np.clip(1 - (np.sqrt(u) + np.sqrt(v)), 0, 1) ** 0.8
    a = np.maximum(a, np.clip(1 - np.hypot(u, v) * 3.2, 0, 1) ** 1.5)
    im = np.full((n, n, 4), 255, "uint8")
    im[..., 3] = (np.clip(a, 0, 1) * 255).astype("uint8")
    Image.fromarray(im).save(os.path.join(OUT, "sparkle.png"))


def weaves():
    """Tiling fabric grain: linen, wool and leather, as brightness around 0.5."""
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    rng = np.random.default_rng(5)
    slub = (tile_noise(n, 64, 11) - .5) * .5 + (tile_noise(n, 9, 12) - .5) * .5
    k = 32
    warp = np.sin(x / n * k * math.tau) * .5 + .5
    weft = np.sin(y / n * k * math.tau) * .5 + .5
    over = ((np.floor(x / n * k) + np.floor(y / n * k)) % 2)
    linen = np.where(over > 0, warp, weft) ** .7
    linen = .5 + (linen - linen.mean()) * .55 + slub * .5
    k = 16
    u = (x / n * k) % 1 - .5
    v = (y / n * k + np.abs(u) * .9) % 1
    knit = np.clip(1 - np.abs(v - .5) * 2.2, 0, 1) ** .6 * (1 - np.abs(u) * .9)
    wool = .5 + (knit - knit.mean()) * .9 + slub * .25
    pts = rng.random((420, 2)) * n
    d = np.full((n, n), 1e9)
    d2 = np.full((n, n), 1e9)
    for px_, py_ in pts:
        dx = np.minimum(np.abs(x - px_), n - np.abs(x - px_))
        dy = np.minimum(np.abs(y - py_), n - np.abs(y - py_))
        q = np.hypot(dx, dy)
        d2 = np.where(q < d, d, np.minimum(d2, q))
        d = np.minimum(d, q)
    hide = .5 + (np.clip((d2 - d) / 5, 0, 1) - .75) * .8 + slub * .7
    for name, a in (("linen", linen), ("wool", wool), ("hide", hide)):
        Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).save(os.path.join(OUT, "weave_" + name + ".png"))


def motif(name, draw, w=512, h=256):
    """Embroidery: white with thread in the alpha."""
    S = 3
    im = Image.new("L", (w * S, h * S), 0)
    draw(ImageDraw.Draw(im), w * S, h * S)
    im = im.resize((w, h), Image.LANCZOS)
    white = Image.new("L", (w, h), 255)
    Image.merge("RGBA", (white, white, white, im)).save(os.path.join(OUT, "motif_" + name + ".png"))


def edges(d, W, H, t=.055):
    for y in (.10, .90):
        d.rectangle([0, H * (y - t / 2), W, H * (y + t / 2)], fill=255)


def petal(d, cx, cy, ang, r0, r1, w):
    c, s = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(17):
        t = i / 16
        pts.append((lerp_(r0, r1, t), math.sin(math.pi * t ** .8) * w))
    for i in range(16, -1, -1):
        t = i / 16
        pts.append((lerp_(r0, r1, t), -math.sin(math.pi * t ** .8) * w))
    d.polygon([(cx + x * c - y * s, cy + x * s + y * c) for x, y in pts], fill=255)


def lerp_(a, b, t):
    return a + (b - a) * t


def m_sun(d, W, H):
    edges(d, W, H)
    cx, cy, r = W / 2, H / 2, H * .30
    for i in range(12):
        petal(d, cx, cy, math.tau * i / 12, r * .45, r * 1.05, r * .14)
    d.ellipse([cx - r * .34, cy - r * .34, cx + r * .34, cy + r * .34], fill=255)
    for sx in (0, W):
        for k in range(3):
            q = H * (.17 - k * .052)
            d.ellipse([sx - q, cy - q, sx + q, cy + q], outline=255, width=int(H * .022))
    for k in (.25, .75):
        q = H * .035
        d.ellipse([W * k - q, cy - q, W * k + q, cy + q], fill=255)


def m_leaf(d, W, H):
    edges(d, W, H, .045)
    pts = [(W * i / 60, H * (.5 + .13 * math.sin(math.tau * i / 60))) for i in range(61)]
    d.line(pts, fill=255, width=int(H * .035), joint="curve")
    for i in range(6):
        x = W * (i + .5) / 6
        y = H * (.5 + .13 * math.sin(math.tau * (i + .5) / 6))
        up = -1 if i % 2 else 1
        petal(d, x, y, up * 1.05, H * .02, H * .27, H * .070)


def m_stitch(d, W, H):
    for y in (.20, .80):
        for i in range(8):
            d.rounded_rectangle([W * (i + .2) / 8, H * (y - .035), W * (i + .8) / 8, H * (y + .035)], radius=H * .03, fill=255)


def m_diamond(d, W, H):
    edges(d, W, H, .05)
    for i in range(4):
        x, r = W * (i + .5) / 4, H * .25
        d.polygon([(x - r, H / 2), (x, H / 2 - r), (x + r, H / 2), (x, H / 2 + r)], outline=255, width=int(H * .045))
        q = r * .35
        d.polygon([(x - q, H / 2), (x, H / 2 - q), (x + q, H / 2), (x, H / 2 + q)], fill=255)


def m_wave(d, W, H):
    edges(d, W, H, .05)
    for i in range(3):
        cx = W * (i + .5) / 3
        for k in range(3):
            r = H * (.30 - k * .095)
            d.arc([cx - r, H * .62 - r, cx + r, H * .62 + r], 180, 360, fill=255, width=int(H * .035))


weaves()
for nm, fn in (("sun", m_sun), ("leaf", m_leaf), ("stitch", m_stitch), ("diamond", m_diamond), ("wave", m_wave)):
    motif(nm, fn)
clump("leaf_oak", 120, .118, .033, .425, 3, "oak", core=.42)
clump("leaf_maple", 105, .092, .078, .425, 4, "maple", core=.42)
clump("leaf_birch", 120, .084, .029, .435, 5, "birch", core=.30)
clump("leaf_bush", 140, .088, .026, .435, 6, "plain", core=.45)
clump("leaf_blossom", 150, .066, .030, .435, 8, "plain", core=.36)
strands("leaf_willow", 9)
needles("leaf_needles", 10)
frond("leaf_fern", 12)
def light_pool():
    """Sun from a mirror, lying on the ground: soft at the rim, with the ripples of the lake in it."""
    n = 512
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    r = np.sqrt(x * x + y * y)
    rim = np.clip(1 - r, 0, 1) ** 1.15
    rim = rim * rim * (3 - 2 * rim)
    lines = np.zeros((n, n))
    for i in range(6):
        a = i * 1.047 + .3
        q = (x * math.cos(a) + y * math.sin(a)) * (7 + i * 1.7)
        w = np.sin(q + 1.6 * np.sin((x * math.sin(a) - y * math.cos(a)) * 5.0 + i) + i * 2.1)
        lines += np.exp(-(w * 3.2) ** 2)
    lines = np.clip(lines / 2.2, 0, 1)
    k = np.clip(rim * (.50 + .75 * lines), 0, 1)
    rgb = np.stack([k, k * .93, k * .78], -1)
    out = np.dstack([rgb, np.clip(rim * 1.1, 0, 1)])
    Image.fromarray((out * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, "light_pool.png"))


# Letters the way one scratches them into rock with a nail: straight lines, x 0..4, y 0..6.
SCRATCHED = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(.8, 4), (3.3, 3.9)]], "B": [[(.3, 0), (.2, 6)], [(.3, .1), (3, .8), (3, 2.2), (.3, 3)], [(.3, 3), (3.6, 3.8), (3.4, 5.4), (.2, 6)]],
    "C": [[(3.8, .8), (2, 0), (.3, 1.6), (.2, 4.4), (1.8, 6), (3.8, 5.2)]], "D": [[(.3, 0), (.3, 6)], [(.3, 0), (3, 1), (3.8, 3), (3, 5.2), (.3, 6)]],
    "E": [[(3.6, 0), (.3, .1), (.3, 6), (3.7, 5.9)], [(.3, 3), (2.8, 2.9)]], "F": [[(3.6, 0), (.3, .1), (.3, 6)], [(.3, 2.9), (2.8, 2.8)]],
    "G": [[(3.7, .9), (2, 0), (.3, 1.6), (.3, 4.5), (2, 6), (3.7, 5), (3.7, 3.3), (2.3, 3.3)]], "H": [[(.3, 0), (.2, 6)], [(3.7, 0), (3.7, 6)], [(.3, 3.1), (3.7, 2.9)]],
    "I": [[(2, 0), (2, 6)]], "J": [[(3, 0), (3, 4.8), (1.8, 6), (.4, 5)]], "K": [[(.3, 0), (.3, 6)], [(3.6, 0), (.4, 3.2), (3.8, 6)]], "L": [[(.4, 0), (.3, 6), (3.6, 5.9)]],
    "M": [[(.1, 6), (.4, 0), (2, 3.4), (3.6, 0), (3.9, 6)]], "N": [[(.3, 6), (.3, 0), (3.7, 6), (3.7, 0)]], "O": [[(2, 0), (.3, 1.6), (.3, 4.4), (2, 6), (3.7, 4.4), (3.7, 1.6), (2, 0)]],
    "P": [[(.3, 6), (.3, 0), (3.2, .5), (3.4, 2.4), (.3, 3.2)]], "Q": [[(2, 0), (.3, 1.6), (.3, 4.4), (2, 6), (3.7, 4.4), (3.7, 1.6), (2, 0)], [(2.4, 4.3), (4, 6.5)]],
    "R": [[(.3, 6), (.3, 0), (3.2, .5), (3.4, 2.4), (.3, 3.2)], [(1.6, 3.1), (3.7, 6)]], "S": [[(3.6, .8), (2, 0), (.5, 1), (.8, 2.6), (3.2, 3.5), (3.6, 5), (2, 6), (.3, 5.2)]],
    "T": [[(.1, .1), (3.9, 0)], [(2, 0), (2, 6)]], "U": [[(.3, 0), (.3, 4.6), (2, 6), (3.7, 4.6), (3.7, 0)]], "V": [[(.2, 0), (2, 6), (3.8, 0)]],
    "W": [[(0, 0), (1, 6), (2, 2.4), (3, 6), (4, 0)]], "X": [[(.3, 0), (3.7, 6)], [(3.7, 0), (.3, 6)]], "Y": [[(.2, 0), (2, 3), (3.8, 0)], [(2, 3), (2, 6)]],
    "Z": [[(.3, .1), (3.7, 0), (.2, 6), (3.8, 5.9)]], ".": [[(1.7, 5.7), (2.2, 6)]],
}


def old_alphabet():
    """What a goatherd scratched into the deep cave, four hundred winters ago."""
    rnd = random.Random(400)
    W, H, k = 1536, 1024, 2
    im = Image.new("L", (W * k, H * k), 0)
    d = ImageDraw.Draw(im)

    def scratch(a, b, w, ink):
        """One pull of the nail: thin where it starts, deep in the middle, never quite straight."""
        n = max(5, int(math.dist(a, b) / 9))
        nx, ny = -(b[1] - a[1]), b[0] - a[0]
        long = math.hypot(nx, ny) or 1
        bow = rnd.uniform(-.018, .018) * long
        for pull in range(2 if ink > 150 else 1):
            ox, oy = rnd.uniform(-2.2, 2.2) * pull, rnd.uniform(-2.2, 2.2) * pull
            last = None
            for i in range(n + 1):
                t = i / n
                off = bow * math.sin(t * math.pi) + rnd.uniform(-1.1, 1.1)
                p = (a[0] + (b[0] - a[0]) * t + nx / long * off + ox, a[1] + (b[1] - a[1]) * t + ny / long * off + oy)
                if last:
                    e = w * (.35 + .65 * math.sin(math.pi * min(1, t * 1.15 + .08)) ** .6) * rnd.uniform(.75, 1.2)
                    d.line([last, p], fill=int(ink * rnd.uniform(.72, 1)), width=max(1, int(e)))
                last = p

    def write(text, x, y, size, ink=235, w=9.0, wobble=1.0, gap=1.42):
        for ch in text:
            if ch != " ":
                tilt = rnd.uniform(-.07, .07) * wobble
                s_ = size * rnd.uniform(.92, 1.08)
                dy = rnd.uniform(-.06, .06) * size * wobble
                T = lambda p: ((x + (p[0] / 4 * .68 - (p[1] - 3) / 6 * tilt * 1.4) * s_) * k, (y + dy + (p[1] / 6 + (p[0] - 2) / 4 * tilt) * s_) * k)
                for line in SCRATCHED[ch]:
                    for a, b in zip(line, line[1:]):
                        scratch(T(a), T(b), w * k * size / 100, ink)
            x += size * .68 * (gap if ch != "." else .8) * (.55 if ch == " " else 1) * (.62 if ch == "I" else 1)
        return x

    for row, y in (("ABCDEFG", 40), ("HIJKLMN", 172), ("OPQRSTU", 304), ("VWXYZ", 436)):
        write(row, 150 + rnd.uniform(-14, 14), y, 100, gap=2.45)
    old = ("ARE YOU HAPPY TODAY", "THE BROWN GOAT AGAIN", "SNOW COME DOWN", "YES AND YOU")
    for i, words in enumerate(old):                     # written, rubbed out, written, rubbed out
        y = 588 + i * 60
        x1 = write(words, 120 + rnd.uniform(0, 60), y, 46, 62, 7.5)
        for _ in range(16):
            yy = y + rnd.uniform(-4, 50)
            scratch(((110 + rnd.uniform(-40, 60)) * k, yy * k), ((x1 + rnd.uniform(-60, 50)) * k, (yy + rnd.uniform(-9, 9)) * k), 13, 38)
    im = im.filter(ImageFilter.GaussianBlur(.8))
    d = ImageDraw.Draw(im)
    write("YES. ASK ME AGAIN TOMORROW.", 70, 872, 68, 250, 12.0, .7, 1.24)
    a = np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
    grain = np.random.default_rng(4).normal(0, 1, (H, W))
    grain = np.asarray(Image.fromarray(((grain * 40 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32) / 255
    a = np.clip(a * (.66 + (grain - .5) * 2.6 + .30), 0, 1)
    rgb = (np.dstack([np.full((H, W), 226), np.full((H, W), 220), np.full((H, W), 236)]) * np.sqrt(a)[..., None]).astype(np.uint8)      # black between the lines, so that they may glow
    Image.fromarray(np.dstack([rgb, (a * 255).astype(np.uint8)]), "RGBA").save(os.path.join(OUT, "old_alphabet.png"))


HOUSE = {
    1: [[(-1.10, .81), (-.3, .79), (.5, .81), (1.12, .79)], [(-.95, .80), (-.95, -.12)], [(.95, .80), (.95, -.12)], [(-.97, -.12), (.97, -.12)],
        [(-1.15, 0), (0, -.92), (1.15, 0)], [(0, -.92), (0, -.12)], [(-.56, -.12), (-.31, -.67)], [(.56, -.12), (.31, -.67)],
        [(-.42, -.60), (-.42, -1.0), (-.22, -1.0), (-.22, -.75)], [(-.32, -1.04), (-.25, -1.09), (-.34, -1.14), (-.25, -1.19), (-.31, -1.23)]],
    2: [[(-.84, .79), (-.84, .10), (-.54, .10), (-.54, .79)], [(-.90, .87), (-.47, .87)], [(-.60, .45), (-.585, .47), (-.60, .49), (-.615, .47), (-.60, .45)],
        [(-.69, .24), (-.655, .28), (-.69, .33), (-.725, .28), (-.69, .24)]],
    3: [[(-.45, .79), (-.45, .42), (-.17, .42), (-.17, .79)], [(-.39, .70), (-.39, .55), (-.23, .55), (-.23, .70), (-.39, .70)], [(-.36, .68), (-.33, .60), (-.31, .66), (-.28, .59), (-.26, .68)],
        [(-.35, .42), (-.35, -.10)], [(-.27, .42), (-.27, -.10)], [(.13, .46), (.57, .46)], [(.19, .46), (.19, .79)], [(.51, .46), (.51, .79)],
        [(.19, .03), (.51, .03), (.51, .27), (.19, .27), (.19, .03)], [(.35, .03), (.35, .27)], [(.19, .15), (.51, .15)]],
    4: [[(-.08, .25), (-.06, .58), (.09, .58)], [(-.05, .58), (-.05, .79)], [(.08, .58), (.08, .79)], [(.24, .39), (.25, .45), (.30, .45), (.31, .39)]],
    5: [[(.78, .25), (.76, .58), (.61, .58)], [(.75, .58), (.75, .79)], [(.62, .58), (.62, .79)], [(.40, .39), (.41, .45), (.46, .45), (.47, .39)]],
}


def sand_house():
    """The house Sym draws on the beach, in the order in which he draws it. 2.5 m from edge to edge."""
    n = 1024
    rnd = random.Random(47)
    rng = np.random.default_rng(47)
    grain = np.asarray(Image.fromarray((rng.normal(0, 1, (n, n)) * 40 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32) / 255 - .5
    for part, strokes in HOUSE.items():
        im = Image.new("L", (n, n), 0)
        d = ImageDraw.Draw(im)
        for line in strokes:
            a, b, c = rnd.uniform(0, 9), rnd.uniform(0, 9), rnd.uniform(.8, 1.15)
            gone = 0
            for (x0, y0), (x1, y1) in zip(line, line[1:]):
                L = math.hypot(x1 - x0, y1 - y0)
                k = max(2, int(L * n / 2.5 / 3))
                for i in range(k + 1):
                    t = i / k
                    s = gone + L * t
                    x = lerp_(x0, x1, t) + .006 * math.sin(s * 9 + a) + .003 * math.sin(s * 31 + b)
                    y = lerp_(y0, y1, t) + .006 * math.sin(s * 8 + b) + .003 * math.sin(s * 27 + a)
                    r = 4.4 * c * (1 + .22 * math.sin(s * 14 + a))
                    px, py = (x / 2.5 + .5) * n, (y / 2.5 + .5) * n
                    d.ellipse((px - r, py - r, px + r, py + r), fill=255)
                gone += L
        groove = np.asarray(im.filter(ImageFilter.GaussianBlur(1.1))).astype(np.float32) / 255
        wide = np.asarray(im.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(2.4))).astype(np.float32) / 255
        ridge = np.clip(wide - groove, 0, 1) * np.clip(.75 + grain * 3.2, 0, 1)
        groove = groove * np.clip(1.0 + grain * .9, 0, 1)
        alpha = np.clip(groove * .92 + ridge * .62, 0, 1)
        k = (groove * .92 / np.maximum(alpha, 1e-4))[..., None]
        rgb = np.array([112, 82, 50]) * k + np.array([255, 240, 206]) * (1 - k)
        Image.fromarray(np.dstack([rgb.clip(0, 255), alpha * 255]).astype(np.uint8), "RGBA").save(os.path.join(OUT, f"sand_house_{part}.png"))


def smooth_sand():
    """A place on the beach that somebody has brushed flat with the side of a hand."""
    n = 512
    rng = np.random.default_rng(3)
    y, x = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1
    blur = lambda r: np.asarray(Image.fromarray((rng.normal(0, 1, (n, n)) * 40 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 - .5
    big, fine = blur(26), blur(1.0)
    r = np.sqrt(x * x + (y * 1.08) ** 2) + big * 5.0
    a = np.clip((1.0 - r) / .34, 0, 1)
    a = a * a * (3 - 2 * a)
    swept = np.sin((np.sqrt((x + 1.7) ** 2 + (y - 2.2) ** 2)) * 46 + big * 60) * .5 + .5         # the marks of a sleeve
    tone = 1.0 - .035 * swept - fine * .30
    rgb = np.array([236, 205, 146]) * tone[..., None]
    Image.fromarray(np.dstack([rgb.clip(0, 255), a * 250]).astype(np.uint8), "RGBA").save(os.path.join(OUT, "sand_smooth.png"))


noise_map()
light_pool()
smooth_sand()
sand_house()
old_alphabet()
soft_dot()
sparkle()
print("textures written")
