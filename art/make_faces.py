"""Paints the eyes and mouths. Run: python art/make_faces.py [name ...]

For each person it writes three textures to assets/textures/faces:
  <name>_line.png   lashes, lids and mouths, as a 4x4 sheet of expressions
  <name>_mask.png   r = where the eyeball shows, g = shade under the lid, b = mouth
  <name>_iris.png   the iris on its own, so the eyes can look around

One eye fills one cell, seen as the character's LEFT eye (outer corner at the
right). The other eye is the same picture mirrored.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "faces")
os.makedirs(OUT, exist_ok=True)
C = 512            # pixels per cell
SS = int(os.environ.get("SS", 3))       # supersampling
N = C * SS
EYES = ["open", "half", "closed", "happy", "wide", "soft", "stern", "tears"]
MOUTHS = ["smile", "talk", "open", "oh", "flat", "sad", "grin", "pout"]


def rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def bez(p0, p1, p2, p3, n=48):
    t = np.linspace(0, 1, n)[:, None]
    p0, p1, p2, p3 = map(np.asarray, (p0, p1, p2, p3))
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def px(pts):
    p = np.asarray(pts, float)
    return [((x * 0.5 + 0.5) * N, (0.5 - y * 0.5) * N) for x, y in p]


def poly(pts, blur=0.0):
    im = Image.new("L", (N, N), 0)
    ImageDraw.Draw(im).polygon(px(pts), fill=255)
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur * N))
    return np.asarray(im, np.float32) / 255


def ribbon(path, widths, side=0.0):
    """Tapered brush stroke. side = -1..1 pushes the ink to one side of the path."""
    path = np.asarray(path, float)
    n = len(path)
    t = np.gradient(path, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    nn = np.stack([-t[:, 1], t[:, 0]], 1)
    w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(widths)), widths)[:, None]
    return np.concatenate([path + nn * w * (1 + side) / 2, (path - nn * w * (1 - side) / 2)[::-1]])


def ellipse(cx, cy, rx, ry, rot=0.0, n=80):
    a = np.linspace(0, math.tau, n, endpoint=False)
    x, y = np.cos(a) * rx, np.sin(a) * ry
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([cx + x * c - y * s, cy + x * s + y * c], 1)


GY, GX = np.mgrid[0:N, 0:N]
U = (GX + 0.5) / N * 2 - 1
V = 1 - (GY + 0.5) / N * 2


class Layer:
    """RGBA canvas with ordinary 'over' compositing."""

    def __init__(self):
        self.c = np.zeros((N, N, 3), np.float32)
        self.a = np.zeros((N, N), np.float32)

    def put(self, mask, col, k=1.0):
        m = np.clip(mask * k, 0, 1)
        col = np.asarray(col, np.float32)
        out = m + self.a * (1 - m)
        safe = np.maximum(out, 1e-5)[..., None]
        self.c = (col * m[..., None] + self.c * (self.a * (1 - m))[..., None]) / safe
        self.a = out


def small(a):
    a8 = np.clip(a * 255 + 0.5, 0, 255).astype("uint8")
    return Image.fromarray(a8).resize((C, C), Image.LANCZOS)


# ------------------------------------------------------------------------ iris
def iris(col, deep=None, glow=None, seed=1):
    base = rgb(col)
    deep = rgb(deep) if deep else base * np.array([.30, .26, .38])
    glow = rgb(glow) if glow else np.clip(base * 1.25 + np.array([.16, .16, .10]), 0, 1)
    r = np.hypot(U / .94, V / .94)
    ang = np.arctan2(V, U)
    rng = np.random.default_rng(seed)
    streak = sum(np.cos(ang * k + rng.uniform(0, 6.3)) * a for k, a in ((23, .5), (37, .35), (58, .25), (11, .4)))
    c = np.empty((N, N, 3), np.float32)
    t = np.clip((V + .75) / 1.55, 0, 1)
    t = t * t * (3 - 2 * t)
    c[:] = glow
    c += (base - glow) * np.clip(t * 1.7, 0, 1)[..., None]
    c += (deep - c) * (np.clip((t - .45) / .55, 0, 1) ** 1.15)[..., None]
    c *= (1 + .09 * streak * np.clip(1.15 - r, 0, 1) * np.clip(r * 2, 0, 1))[..., None]
    # bright crescent low in the iris, then the dark limbal ring
    cres = np.exp(-((r - .70) / .13) ** 2) * np.clip(-V * 1.5 - .15, 0, 1)
    c += (np.clip(glow * 1.18 + .06, 0, 1) - c) * (cres * .80)[..., None]
    ring = np.clip((r - .80) / .16, 0, 1) ** 1.3
    c += (deep * .62 - c) * (ring * .92)[..., None]
    pr = np.hypot(U / .33, (V - .06) / .35)
    pupil = np.clip((1.12 - pr) / .22, 0, 1)
    c += (deep * .46 - c) * pupil[..., None]
    halo = np.exp(-((pr - 1.28) / .17) ** 2) * .34
    c += (base * 1.1 - c) * halo[..., None]
    a = np.clip((1.0 - r) / .035, 0, 1)
    out = np.dstack([np.asarray(small(c[..., i])) for i in range(3)] + [np.asarray(small(a))])
    return Image.fromarray(out)


# ------------------------------------------------------------------------ eyes
class Style:
    """One person's eye. Coordinates: x -1 nose side .. 1 temple side, y up."""
    lift, open, width = .56, .52, .64       # top of the lid, bottom of the eye, half width
    outer = .17                              # height of the outer corner
    inner = -.10
    lash = 1.0                               # ink weight
    wing = .7
    crease = 1.0
    lower = 1.0
    tilt = 0.0
    ink = "#2b1c22"
    warm = "#8a4a3c"
    skin = "#c9826a"
    flick = 3
    bags = 0
    smile = (.46, .13)                       # half width, and how far the corners go up

    def __init__(self, **k):
        self.__dict__.update(k)
        self.lift, self.open = .30 + self.lift * .80, .20 + self.open * .80      # drawn eyes are taller than real ones
        self.width, self.lash = self.width * 1.05, .22 + self.lash * .95
        self.crease *= .75
        self.lower *= .75


def eye_cell(s, kind):
    L = Layer()
    lift, low, iris_k = s.lift, s.open, 1.0
    if kind == "half":
        lift, low = s.lift * .46, s.open * .92
    if kind == "soft":
        lift, low = s.lift * .74, s.open * .88
    if kind == "stern":
        lift, low = s.lift * .72, s.open * .92
    if kind == "wide":
        lift, low = s.lift * 1.16, s.open * 1.08
    if kind == "tears":
        lift, low = s.lift * .92, s.open * .96
    W = s.width
    I, O = np.array([-W, s.inner]), np.array([W, s.outer + s.tilt])
    if kind == "stern":
        O, I = O + [0, .05], I - [0, .03]
    if kind in ("half", "soft"):
        O = O - [0, .05]
    ink, warm, sk = rgb(s.ink), rgb(s.warm), rgb(s.skin)

    if kind in ("closed", "happy"):
        k = 1 if kind == "happy" else -1
        mid = .30 if kind == "happy" else -.30
        a, b = [-W * .98, -.05 - .06 * k], [W * 1.04, -.02 - .06 * k]
        path = bez(a, [-W * .5, mid], [W * .45, mid], b)
        L.put(poly(ribbon(path, [.012, .060, .085, .080, .030]), .001), ink)
        if kind == "closed" and s.lash > .6:
            for i in range(s.flick):
                p = path[int(47 * (.70 + .125 * i))]
                L.put(poly(ribbon(bez(p, p + [.05, -.06], p + [.10, -.09], p + [.17, -.10 + .02 * i], 14), [.045 * s.lash, .002])), ink)
        L.put(poly(ribbon(bez([-W * .55, .10 + .16 * (k > 0)], [-W * .2, .24 + .2 * (k > 0)], [W * .4, .24 + .2 * (k > 0)], [W * .8, .10 + .16 * (k > 0)]), [.002, .020 * s.crease, .002])), sk, .9)
        zero = np.zeros((N, N), np.float32)
        return L, zero, zero

    up = bez(I, [-W * .72, lift * 1.02], [W * .34, lift * 1.40], O)
    dn = bez(O, [W * .86, -low * .98], [-W * .30, -low * 1.36], I)
    opening = poly(np.concatenate([up, dn]), .0012)
    lidpath = up + [0, 0]
    under = poly(np.concatenate([up + [0, .3], (up - [0, .30])[::-1]]), .035)
    # crease and lower lid sit under the ink of the lashes
    cr = bez([-W * .66, lift * .80 + .13], [-W * .30, lift * 1.12 + .17], [W * .42, lift * 1.16 + .17], [W * 1.02, s.outer + .30])
    L.put(poly(ribbon(cr, [.002, .020, .026, .016, .002]), .0008), sk, .95 * s.crease)
    if s.bags:
        L.put(poly(ribbon(bez([-W * .5, -low - .10], [-W * .1, -low - .20], [W * .4, -low - .16], [W * .75, -low + .02]), [.002, .018, .002]), .001), sk, .8)
    lo = bez([W * .98, s.outer - .06], [W * .80, -low * .86], [W * .18, -low * 1.08], [-W * .30, -low * .98])
    L.put(poly(ribbon(lo, [.030 * s.lower, .024 * s.lower, .016 * s.lower, .002]), .0008), ink * .5 + warm * .5)
    if s.lower > .8:
        for f, l in ((.18, .085), (.33, .075)):
            p = lo[int(47 * f)]
            L.put(poly(ribbon(bez(p, p + [.02, -.03], p + [.05, -.05], p + [.07 + l * .3, -l], 12), [.022, .001])), ink * .5 + warm * .5)
    # upper lash: a warm edge first, then the ink itself
    end = O + np.array([.15 * s.wing, .035 + .07 * s.wing])
    top = np.concatenate([up[:-3], bez(up[-3], O + [.02, .0], O + [.06 * s.wing, .015], end, 14)])
    th = np.array([.022, .060, .088, .104, .120, .112, .062, .003]) * s.lash
    L.put(poly(ribbon(top - [0, .012], th * 1.16, .75), .002), warm)
    L.put(poly(ribbon(top, th, .80), .0008), ink)
    for i in range(s.flick):
        f = .74 + .10 * i
        p = top[int((len(top) - 1) * f)] + [0, .05 * s.lash]
        ln = (.13 + .035 * i) * (.6 + .5 * s.wing)
        L.put(poly(ribbon(bez(p, p + [.03, .05], p + [ln * .55, ln * .55], p + [ln * .95, ln * (.80 - .14 * i)], 14), [.075 * s.lash, .040 * s.lash, .001])), ink)
    p = top[5]
    L.put(poly(ribbon(bez(p, p + [-.03, -.02], p + [-.05, -.05], p + [-.05, -.09], 10), [.030 * s.lash, .002])), ink)
    if kind == "tears":
        w = poly(np.concatenate([dn[8:44], (dn[8:44] + [0, .11 + 0 * .02])[::-1]]), .002) * opening
        L.put(w, [.86, .96, 1.0], .80)
        for cx, r in ((.30, .035), (-.12, .025)):
            L.put(poly(ellipse(cx, -low * .86 + .06, r, r * .8)), [1, 1, 1], .95)
    return L, opening, np.clip(under, 0, 1) * opening


# ---------------------------------------------------------------------- mouths
def mouth_cell(s, kind):
    L = Layer()
    ink = rgb(s.ink) * .55 + rgb(s.warm) * .45
    inside, tongue, teeth, lip = rgb("#6d2230"), rgb("#e07b7d"), rgb("#fffaf2"), rgb(s.skin)
    line = lambda pts, w, col=ink, k=1.0: L.put(poly(ribbon(pts, w), .0010), col, k)

    def hole(top, bottom, show_teeth=.0, tong=.5):
        shape = np.concatenate([top, bottom])
        m = poly(shape, .001)
        L.put(m, inside)
        L.put(poly(np.concatenate([top, (top - [0, .16])[::-1]]), .03) * m, rgb("#3f1220"), .55)
        yb = shape[:, 1].min()
        L.put(poly(ellipse(.02, yb + .02, .30, .20), .006) * m, tongue, tong * 1.8)
        if show_teeth:
            L.put(poly(np.concatenate([top, (top * [.95, 1] - [0, show_teeth])[::-1]]), .001) * m, teeth)
        line(np.concatenate([top[::1], bottom]), [.024, .030, .024, .020, .026, .024])
    if kind == "smile":
        w, up = s.smile
        line(bez([-w, .02 + up], [-w * .52, -.12], [w * .52, -.12], [w, .02 + up]), [.010, .036, .046, .036, .010])
        line(bez([-.15, -.24], [-.05, -.28], [.05, -.28], [.15, -.24]), [.002, .020, .002], lip, .7)
    elif kind == "flat":
        line(bez([-.36, .00], [-.12, -.03], [.12, -.03], [.36, .00]), [.004, .034, .040, .034, .004])
        line(bez([-.13, -.22], [-.05, -.25], [.05, -.25], [.13, -.22]), [.002, .018, .002], lip, .7)
    elif kind == "sad":
        line(bez([-.36, -.10], [-.16, .06], [.16, .06], [.36, -.10]), [.004, .036, .042, .036, .004])
        line(bez([-.13, -.24], [-.05, -.27], [.05, -.27], [.13, -.24]), [.002, .020, .002], lip, .8)
    elif kind == "pout":
        line(bez([-.22, -.04], [-.10, .10], [.10, .10], [.22, -.04]), [.004, .040, .046, .040, .004])
        line(bez([-.14, -.20], [-.05, -.25], [.05, -.25], [.14, -.20]), [.002, .024, .002], lip, .9)
    elif kind == "talk":
        hole(bez([-.36, .10], [-.14, .03], [.14, .03], [.36, .10]), bez([.36, .10], [.24, -.22], [-.24, -.22], [-.36, .10]), .055, .4)
    elif kind == "open":
        hole(bez([-.50, .18], [-.20, .08], [.20, .08], [.50, .18]), bez([.50, .18], [.40, -.50], [-.40, -.50], [-.50, .18]), .085, .7)
    elif kind == "oh":
        e = ellipse(0, -.03, .16, .21)
        hole(e[:40], e[40:], 0, .3)
    elif kind == "grin":
        hole(bez([-.58, .20], [-.24, .06], [.24, .06], [.58, .20]), bez([.58, .20], [.38, -.24], [-.38, -.24], [-.58, .20]), .17, .4)
    return L


STYLES = {
    "sym": (Style(lift=.415, open=.42, width=.655, outer=-.055, inner=-.065, lash=.86, wing=.46, crease=1.15, lower=.75, flick=2, smile=(.70, .30), ink="#33211f", warm="#9c5c44", skin="#c47f64"),
            dict(col="#6fa65c", deep="#2f5a3a", glow="#f3eda0")),
    "vima": (Style(lift=.58, open=.52, width=.66, outer=.17, lash=1.0, wing=.95, ink="#231a2c", warm="#8f4a52", skin="#c98a76"),
             dict(col="#e39b2a", deep="#6a2c18", glow="#ffe489")),
    "maya": (Style(lift=.43, open=.37, width=.62, outer=.13, lash=.85, wing=.5, crease=1.2, lower=.8, bags=1, flick=2, ink="#2b2630", warm="#8a5a50", skin="#bd8468"),
             dict(col="#6c93ae", deep="#28405a", glow="#c4e6ee")),
    "father": (Style(lift=.38, open=.36, width=.58, outer=.04, lash=.62, wing=.10, crease=1.1, lower=.55, bags=1, flick=0, ink="#2c1f1c", warm="#8c5240", skin="#b9785a"),
               dict(col="#7f9552", deep="#2c3f1e", glow="#d3dc90")),
    "ilo": (Style(lift=.60, open=.56, width=.66, outer=.09, lash=.70, wing=.20, crease=.6, lower=.6, flick=1, ink="#3a2a22", warm="#9a5a40", skin="#d08d6e"),
            dict(col="#4f9fd6", deep="#1f4a80", glow="#c4f1ff")),
    "thea": (Style(lift=.36, open=.33, width=.58, outer=.02, lash=.72, wing=.30, crease=1.3, lower=.9, bags=1, flick=2, ink="#3a3038", warm="#94605a", skin="#c98d78"),
             dict(col="#8d72b4", deep="#3d2c5c", glow="#e2cdf6")),
    "doro": (Style(lift=.50, open=.46, width=.62, outer=.10, lash=.95, wing=.45, crease=.9, lower=.7, flick=2, ink="#24140f", warm="#5f2c1c", skin="#7d4028"),
             dict(col="#a5652f", deep="#3f1f10", glow="#f6c070")),
    "kass": (Style(lift=.41, open=.36, width=.66, outer=.22, lash=.90, wing=.55, crease=1.0, lower=.6, tilt=.03, flick=0, ink="#1f1a24", warm="#7a4636", skin="#a86c4c"),
             dict(col="#3f8796", deep="#16323f", glow="#a4ece6")),
    "petra": (Style(lift=.47, open=.41, width=.64, outer=.22, lash=1.0, wing=.60, crease=.9, lower=.8, tilt=.03, flick=2, ink="#1d100e", warm="#4f2018", skin="#5f3022"),
              dict(col="#d08632", deep="#5a2510", glow="#ffdb86")),
    "rhea": (Style(lift=.56, open=.48, width=.66, outer=.17, lash=1.0, wing=.80, crease=.9, lower=.9, flick=3, ink="#2c1d1c", warm="#8c4e3c", skin="#c98a6a"),
             dict(col="#5fa582", deep="#1f4a3c", glow="#d0f6d8")),
    "sava": (Style(lift=.42, open=.36, width=.64, outer=.18, lash=1.0, wing=.70, crease=1.1, lower=.8, bags=1, flick=2, ink="#2a1c20", warm="#6a382c", skin="#74432f"),
             dict(col="#8fb4ea", deep="#2f4688", glow="#eaf6ff")),
    "nim": (Style(lift=.62, open=.56, width=.66, outer=.12, lash=.8, wing=.4, crease=.6, lower=.6, flick=1, ink="#2c2a3a", warm="#8a5258", skin="#cf8f78"),
            dict(col="#36b3a4", deep="#125a62", glow="#c8fff0")),
    "oru": (Style(lift=.38, open=.35, width=.59, outer=.03, lash=.66, wing=.15, crease=1.2, lower=.7, bags=1, flick=0, ink="#33282c", warm="#8c5644", skin="#b57c5e"),
            dict(col="#7a94c4", deep="#2c3c66", glow="#e0ecff")),
    "bel": (Style(lift=.50, open=.43, width=.66, outer=.22, lash=1.05, wing=.95, crease=1.0, lower=.8, tilt=.03, flick=3, ink="#2a1628", warm="#7a3c40", skin="#94573c"),
            dict(col="#d0689a", deep="#5c1f4c", glow="#ffd6e6")),
    "hask": (Style(lift=.42, open=.40, width=.60, outer=.06, lash=.70, wing=.15, crease=.9, lower=.6, flick=0, ink="#1f1310", warm="#542a1e", skin="#573020"),
             dict(col="#e0a53c", deep="#6a3a10", glow="#ffeaa0")),
}


def make(name):
    s, ir = STYLES[name]
    line = Image.new("RGBA", (C * 4, C * 4))
    mask = Image.new("RGB", (C * 4, C * 4))
    for i, k in enumerate(EYES + MOUTHS):
        box = ((i % 4) * C, (i // 4) * C)
        if i < 8:
            L, op, sh = eye_cell(s, k)
        else:
            L = mouth_cell(s, k)
            op = sh = np.zeros((N, N), np.float32)
        # Spread the ink colour under transparent pixels, so edges never go grey.
        blank = L.a < 1e-3
        L.c[blank] = rgb(s.ink)
        line.paste(Image.merge("RGBA", [small(L.c[..., j]) for j in range(3)] + [small(L.a)]), box)
        mask.paste(Image.merge("RGB", [small(op), small(sh), Image.new("L", (C, C))]), box)
    line.save(os.path.join(OUT, name + "_line.png"))
    mask.save(os.path.join(OUT, name + "_mask.png"))
    iris(**ir).save(os.path.join(OUT, name + "_iris.png"))
    print("face:", name)


def preview(name, path):
    """Flattened sheet on skin colour, for checking by eye."""
    s, _ = STYLES[name]
    line = Image.open(os.path.join(OUT, name + "_line.png"))
    mask = np.asarray(Image.open(os.path.join(OUT, name + "_mask.png")), np.float32) / 255
    ir = Image.open(os.path.join(OUT, name + "_iris.png"))
    skin = rgb("#f7d9c1")
    H = C * 4
    out = np.ones((H, H, 3), np.float32) * skin
    white = np.ones((H, H, 3), np.float32) * rgb("#fffdf8")
    white += (rgb("#aab2d6") - white) * mask[..., 1:2] * .75
    layer = Image.new("RGBA", (H, H))
    w, h = int(C * .50), int(C * .60)
    for i in range(8):
        im = ir.resize((w, h), Image.LANCZOS)
        layer.paste(im, ((i % 4) * C + (C - w) // 2, (i // 4) * C + (C - h) // 2), im)
    la = np.asarray(layer, np.float32) / 255
    e = white * (1 - la[..., 3:]) + la[..., :3] * (1 - .45 * mask[..., 1:2]) * la[..., 3:]
    for i in range(8):
        d = ImageDraw.Draw(im2 := Image.new("L", (C, C), 0))
        d.ellipse([C * .335, C * .295, C * .455, C * .435], fill=255)
        d.ellipse([C * .565, C * .60, C * .620, C * .655], fill=230)
        m = np.asarray(im2.filter(ImageFilter.GaussianBlur(1.2)), np.float32)[..., None] / 255
        y, x = (i // 4) * C, (i % 4) * C
        e[y:y + C, x:x + C] = e[y:y + C, x:x + C] * (1 - m) + m
    out = out * (1 - mask[..., :1]) + e * mask[..., :1]
    l = np.asarray(line, np.float32) / 255
    out = out * (1 - l[..., 3:]) + l[..., :3] * l[..., 3:]
    Image.fromarray((np.clip(out, 0, 1) * 255).astype("uint8")).resize((1200, 1200), Image.LANCZOS).save(path)


import folk_looks                                   # the people of Upper Lane and Lower Green
STYLES.update(folk_looks.styles(Style))

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("preview=")]
    for n in args or STYLES:
        make(n)
        for a in sys.argv[1:]:
            if a.startswith("preview="):
                preview(n, a[8:] + n + ".png")
