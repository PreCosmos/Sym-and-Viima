"""Paints the eyes and mouths. Run: python art/make_faces.py [name ...]

For each person it writes three textures to assets/textures/faces:
  <name>_line.png   lashes, lids and mouths, as a 4x4 sheet of expressions
  <name>_mask.png   r = eye opening, g = shade under the lid, b = freckles (cell 8)
  <name>_iris.png   the iris on its own, so the eyes can look around

One eye fills one cell, seen as the character's LEFT eye (outer corner at the
right). The other eye is the same picture mirrored.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from visages import FACES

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
def iris(col, deep=None, glow=None, seed=1, spoke=None, sun=False):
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
    size = rng.uniform(.88, 1.075) if seed != 1 else 1.0
    pr = np.hypot(U / (.33 * size), (V - .06) / (.35 * size))
    pupil = np.clip((1.12 - pr) / .22, 0, 1)
    c += (deep * .46 - c) * pupil[..., None]
    halo = np.exp(-((pr - 1.28) / .17) ** 2) * .34
    c += (base * 1.1 - c) * halo[..., None]
    if spoke:
        # A broken amber star around the pupil, strongest in the lower half.
        petals = int(rng.integers(10, 21)) if seed != 1 else 14
        tips = .55 + .075 * np.sin(ang * petals + .6) + .040 * np.cos(ang * (2 * petals - 1))
        light = np.clip((tips - r) / .055, 0, 1) * np.clip((r - .365) / .12, 0, 1)
        light *= np.clip(.28 - V * .94, 0, .74)
        c += (rgb(spoke) - c) * light[..., None]
        if seed != 1:
            # Shards of the inner colour caught in the lower crescent.
            for a in rng.uniform(3.45, 5.96, 7):
                x, y = rng.uniform(.57, .76), rng.uniform(.011, .035)
                fleck = np.exp(-((U - x * math.cos(a)) ** 2 + (V - x * math.sin(a)) ** 2) / y**2)
                c += (glow * .54 + .46 - c) * fleck[..., None]
    if sun:
        # A scalloped aureole and gold flecks as in the embroidery on Vima's sash.
        petals = .59 + .044 * np.cos(12 * ang + .2) + .012 * np.sin(27 * ang)
        edge = np.exp(-((r - petals) / .026) ** 2) * np.clip(.38 - V, .035, .68)
        c += (rgb("#ffdd8e") - c) * edge[..., None]
        for a, distance, size in ((3.66, .72, .033), (3.99, .65, .015), (4.38, .78, .023),
                                  (4.99, .60, .021), (5.20, .74, .034), (5.79, .70, .013)):
            spot = np.exp(-((U - distance * math.cos(a)) ** 2 + (V - distance * math.sin(a)) ** 2) / size**2)
            c += (rgb("#fff9d8") - c) * spot[..., None]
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
    crooked = 0.0
    almond = 0.0
    pearl = False
    rim = 0.0
    freckles = ()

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

    up = bez(I, [-W * (.72 - s.almond * .26), lift * 1.02], [W * .34, lift * (1.40 - s.almond * .26)], O)
    dn = bez(O, [W * (.86 - s.almond * .22), -low * .98], [-W * .30, -low * (1.36 - s.almond * .25)], I)
    opening = poly(np.concatenate([up, dn]), .0012)
    if s.pearl:
        # A narrow glint along the lower waterline and a soft plum eyelid.
        lid = ribbon(up, [.005, .125, .195, .23, .05], .94)
        L.put(poly(lid, .024), rgb("#ba637d"), .22)
        L.put(poly(ribbon(dn[12:40] + [0, -.024], [.001, .031, .023, .001]), .003), rgb("#fff4d9"), .84)
    elif s.rim:
        # A soft fold of skin where the lashes turn. Follow each person's
        # lid, including the change of curve on a half-closed eye.
        L.put(poly(ribbon(up, [.003, .095, .18, .16, .005], .98), .019), warm, .19)
        L.put(poly(ribbon(dn[10:37] + [0, -.019], [.001, .025, .017, .001]), .002), rgb("#fff0d6"), s.rim)
    lidpath = up + [0, 0]
    under = poly(np.concatenate([up + [0, .3], (up - [0, .30])[::-1]]), .035)
    # crease and lower lid sit under the ink of the lashes
    cr = bez([-W * .66, lift * .80 + .13], [-W * .30, lift * 1.12 + .17], [W * .42, lift * 1.16 + .17], [W * 1.02, s.outer + .30])
    L.put(poly(ribbon(cr, [.002, .020, .026, .016, .002]), .0008), sk, .95 * s.crease)
    if s.bags:
        L.put(poly(ribbon(bez([-W * .5, -low - .10], [-W * .1, -low - .20], [W * .4, -low - .16], [W * .75, -low + .02]), [.002, .018, .002]), .001), sk, .8)
    lo = dn[1:33] + [0, -.023] if s.rim else bez([W * .98, s.outer - .06], [W * .80, -low * .86], [W * .18, -low * 1.08], [-W * .30, -low * .98])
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
        if s.rim:
            lower = bez([-.82*w, up*.52 - s.crooked], [-w*.42, -.19], [w*.43, -.20], [.82*w, up*.52 + s.crooked])
            L.put(poly(ribbon(lower, [.005, .092, .129, .085, .002]), .018), (lip + rgb("#cf6257")) * .5, s.rim * .62)
            line(lower[16:27] + [0, -.034], [.002, .018, .013, .001], rgb("#ffe9c9"), s.rim)
        if s.pearl:
            path = bez([-.85*w, up*.62], [-w*.40, -.21], [w*.46, -.19], [.85*w, up*.83])
            L.put(poly(ribbon(path, [.006, .087, .13, .092, .002]), .018), rgb("#dd6f78"), .38)
            line(bez([-.14, -.146], [-.10, -.155], [.02, -.161], [.086, -.148]), [.002, .023, .019, .002], rgb("#fff8da"), .93)
        line(bez([-w, .02 + up - s.crooked], [-w * .52, -.12], [w * .52, -.12], [w, .02 + up + s.crooked]), [.010, .036, .046, .036, .010])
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
    "sym": (Style(lift=.385, open=.365, width=.665, outer=.095, inner=-.060, almond=.80, lash=.85, wing=.50, crease=1.22, lower=.90,
                  flick=1, smile=(.69, .16), crooked=.048, ink="#311d29", warm="#934537", skin="#c88162",
                  freckles=((-46, -47, 1.15), (-38, -51, .84), (-60, -49, .85), (-23, -48, .98),
                            (26, -48, .81), (52, -47, 1.11), (42, -51, .88), (61, -51, .7))),
            dict(col="#388976", deep="#162c40", glow="#d4ed89", spoke="#fcd56d")),
    "vima": (Style(lift=.404, open=.382, width=.692, outer=.153, inner=-.065, almond=.72, lash=.98,
                   wing=.88, crease=1.12, lower=1.09, flick=2, pearl=True, smile=(.633, .163), crooked=.027,
                   ink="#2c1a38", warm="#994455", skin="#c47471"),
             dict(col="#c77431", deep="#491c32", glow="#ffdd86", spoke="#ffb132", sun=True)),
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
        # A patch 180 mm across at the bridge of the nose. Keep even the
        # smallest freckles round when the face mesh switches levels of detail.
        marks = Image.new("L", (C, C))
        if i == 8 and s.freckles:
            dots = sum(poly(ellipse(x / 90, (y + 50) / 90, r / 90, r * .88 / 90), .0009)
                       for x, y, r in s.freckles)
            marks = small(dots)
        mask.paste(Image.merge("RGB", [small(op), small(sh), marks]), box)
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

for name, p in FACES.items():
    s, ir = STYLES[name]
    s.width, s.almond, s.outer, s.tilt = p.width * 1.05, p.taper, p.rise, 0
    s.lift *= 1.01 - .14 * p.taper
    s.open *= .98 - .13 * p.taper
    s.inner = -.08 + .17 * p.rise
    s.rim = .34 + .14 * s.flick
    s.smile, s.crooked = (.575 + .36 * p.smile, p.smile), p.lead
    # The seed is derived from the name, independent of build order.
    ir.update(seed=sum((i + 1) * ord(c) for i, c in enumerate(name)), spoke=p.ring)
    if name in {"ilo", "fenn", "mirren", "tobin", "juno", "nessa", "nico"}:
        rng = np.random.default_rng(ir["seed"])
        s.freckles = tuple((side * rng.uniform(18, 68), rng.normal(-52, 4), rng.uniform(.60, 1.43))
                           for side in (-1, 1) for _ in range(8))
    else:
        s.freckles = {"odile": ((-54, -51, 1.85),), "linnea": ((53, -49, 1.35),),
                      "kass": ((-59, -46, 1.22),), "calla": ((-55, -52, 1.5), (-51, -54, .7)),
                      "marit": ((33, -72, 1.52),), "rhea": ((-46, -51, 1.07),)}.get(name, ())

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("preview=")]
    for n in args or STYLES:
        make(n)
        for a in sys.argv[1:]:
            if a.startswith("preview="):
                preview(n, a[8:] + n + ".png")
