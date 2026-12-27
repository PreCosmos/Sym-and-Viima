"""What the sky offers Sym and Vima, drawn as constellations. Run: python art/make_visions.py

Each picture goes to assets/textures/visions/<name>.png:
  r = the lines and their glow, g = when each bit is drawn (0 first, 1 last), b = stars.
shaders/vision.gdshader lets them draw themselves.
"""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "textures", "visions")
W, H, SS = 1600, 1200, 2
X, Y = 2.0, 1.5                                          # the canvas runs from -2..2 and -1.5..1.5
rnd = np.random.default_rng(11)


def curve(*pts, n=26, closed=False):
    """A smooth line through points (Catmull-Rom)."""
    p = [np.array(q, float) for q in pts]
    p = [p[-1]] + p + [p[0], p[1]] if closed else [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False):
            a, b, c, d = p[i - 1:i + 3]
            out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[-2])
    return [tuple(q) for q in out]


def arc(cx, cy, rx, ry, a0, a1, n=30):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(a0, a1, n)]


class Sky:
    def __init__(s):
        s.lines, s.stars = [], []

    def line(s, pts, w=1.0, stars=True):
        s.lines.append((pts, w))
        if stars:
            for q in (pts[0], pts[-1]):
                s.star(*q, .8 * w)

    def star(s, x, y, r=1.0):
        s.stars.append((x, y, r, len(s.lines)))

    def save(s, name):
        px = lambda q: ((q[0] / X * .5 + .5) * W * SS, (.5 - q[1] / Y * .5) * H * SS)
        total = sum(sum(math.dist(a, b) for a, b in zip(p, p[1:])) for p, _ in s.lines)
        line, when = Image.new("L", (W * SS, H * SS), 0), Image.new("L", (W * SS, H * SS), 255)
        dl, dw = ImageDraw.Draw(line), ImageDraw.Draw(when)
        seg, at, begins = [], 0.0, []
        for p, w in s.lines:
            begins.append(at / total)
            for a, b in zip(p, p[1:]):
                seg.append((px(a), px(b), w, at / total))
                at += math.dist(a, b)
        for a, b, w, t in reversed(seg):                 # what comes first lies on top
            dw.line([a, b], fill=int(4 + t * 246), width=int(44 * max(.35, w)))
            for q in (a, b):
                r = 22 * max(.35, w)
                dw.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=int(4 + t * 246))
        for a, b, w, t in seg:
            dl.line([a, b], fill=255, width=max(2, int(4.6 * w)), joint="curve")
        begins.append(1.0)
        dots = Image.new("L", (W * SS, H * SS), 0)
        db = ImageDraw.Draw(dots)
        for x, y, r, i in s.stars:
            q, r = px((x, y)), r * 7.5
            db.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=255)
            k = 30 * max(.4, r / 7.5)
            if when.getpixel((min(W * SS - 1, max(0, int(q[0]))), min(H * SS - 1, max(0, int(q[1]))))) > 252:
                dw.ellipse([q[0] - k, q[1] - k, q[0] + k, q[1] + k], fill=int(4 + begins[min(i, len(begins) - 1)] * 246))
        soft = lambda im, r: np.asarray(im.filter(ImageFilter.GaussianBlur(r * SS)).resize((W, H), Image.LANCZOS), np.float32) / 255
        r = np.clip(soft(line, .5) * .95 + soft(line, 5) * .95 + soft(line, 16) * .75, 0, 1)
        b = np.clip(soft(dots, .8) * 1.1 + soft(dots, 6) * .9 + soft(dots, 14) * .6, 0, 1)
        g = np.asarray(when.resize((W, H), Image.BILINEAR), np.float32) / 255
        edge = np.minimum(np.minimum(np.arange(W), np.arange(W)[::-1])[None, :] / 40, np.minimum(np.arange(H), np.arange(H)[::-1])[:, None] / 40).clip(0, 1)
        os.makedirs(OUT, exist_ok=True)
        Image.fromarray((np.stack([r * edge, g, b * edge], -1) * 255).astype("uint8")).save(os.path.join(OUT, name + ".png"))
        print("vision:", name, len(seg))


def cloud(s, x, y, k, w=.8):
    bumps = [(-1.0, 0), (-.92, .22), (-.62, .30), (-.42, .52), (-.02, .56), (.22, .36), (.55, .42), (.80, .18), (1.0, 0)]
    s.line(curve(*[(x + a * k, y + b * k * .62) for a, b in bumps], n=10), w, False)
    s.line([(x - k * 1.12, y), (x + k * 1.1, y)], w * .8, False)
    s.line([(x - k * .6, y - k * .14), (x + k * .72, y - k * .14)], w * .6, False)


def thrones():
    s = Sky()
    for m in (-1, 1):
        c = 1.18 * m
        L = lambda pts, w=1.0, st=True: s.line([(c + x * m, y) for x, y in pts], w, st)
        L([(-.27, .42), (-.25, 1.02)], 1.2)                                      # the back
        L([(.27, .42), (.25, 1.02)], 1.2)
        L(curve((-.25, 1.02), (-.14, 1.16), (0, 1.22), (.14, 1.16), (.25, 1.02)), 1.2)
        L(curve((-.17, .98), (0, 1.08), (.17, .98)), .8, False)
        L([(-.17, .98), (-.18, .50)], .8, False)
        L([(.17, .98), (.18, .50)], .8, False)
        for a in range(-60, 61, 30):                                             # a sun on top of it, just in case
            q = math.radians(90 + a)
            L([(.09 * math.cos(q), 1.27 + .09 * math.sin(q)), (.165 * math.cos(q), 1.27 + .165 * math.sin(q))], .8, False)
        L(arc(0, 1.27, .06, .06, 0, 6.2832, 22), .9, False)
        L([(-.36, .42), (.36, .42), (.36, .34), (-.36, .34), (-.36, .42)], 1.2)  # the seat
        for k in (-1, 1):
            L(curve((k * .36, .42), (k * .37, .60), (k * .33, .68), (k * .26, .66), (k * .27, .60), n=10), 1.0, False)
        for i in range(4):                                                       # and far too many stairs
            w0, y0 = .42 + .07 * i, .30 - .075 * i
            L([(-w0, y0), (w0, y0)], .9, False)
            L([(-w0, y0), (-w0 - .0, y0 - .045)], .7, False)
            L([(w0, y0), (w0, y0 - .045)], .7, False)
        for x0, x1 in ((-.55, -.42), (.55, .42), (-.20, -.16), (.20, .16)):      # so high that there is weather halfway
            L([(x0, .02), (x1, -1.32)], 1.0, False)
        for i in range(5):
            y0 = -.12 - .27 * i
            q = lambda y, a, b: a + (b - a) * (.02 - y) / 1.34
            L(curve((-q(y0, .55, .42), y0), (-.30, y0 - .07), (-q(y0, .20, .16), y0), n=8), .6, False)
            L(curve((q(y0, .55, .42), y0), (.30, y0 - .07), (q(y0, .20, .16), y0), n=8), .6, False)
    cloud(s, -1.52, -.50, .34)
    cloud(s, -.80, -.66, .30)
    cloud(s, .84, -.46, .32)
    cloud(s, 1.55, -.70, .36)
    cloud(s, -.02, -.98, .26, .6)
    for x, y in ((-.42, .92), (.10, .60), (.44, 1.15), (-.10, 1.28), (0, .12), (.36, -.10), (-.34, -.22)):
        s.star(x, y, rnd.uniform(.5, .9))
    s.save("thrones")


def kneeler(s, x, y, k, m, w, low=False):
    """On their knees: hands together and head bowed, or all the way down."""
    k *= 1.12
    L = lambda pts, q=1.0: s.line([(x + a * k * m, y + b * k) for a, b in pts], w * q, False)
    if low:
        L(curve((-.60, .02), (-.66, .22), (-.50, .40), (-.20, .40), (.14, .28), (.26, .22), n=7), 1.0)   # hips high, back long
        L(curve((-.60, .02), (-.36, .02), (-.16, .06), (-.24, .20), n=6), .8)
        L(curve((.06, .30), (.24, .06), (.52, .02), (.78, .02), n=6), .8)
        L([(.40 + .115 * math.cos(a), .17 + .115 * math.sin(a)) for a in np.linspace(0, 6.2832, 12)], .9)
        return
    L(curve((-.46, .02), (-.30, .10), (-.10, .10), (.20, .04), (.30, .02), n=6), .9)                     # shins, and what one sits on
    L(curve((-.40, .06), (-.36, .24), (-.22, .32), (-.18, .56), (-.10, .74), (.02, .82), n=7), 1.0)      # a back
    L(curve((.26, .06), (.16, .22), (.06, .34), (.08, .52), (.10, .70), n=7), .9)                        # a front, over the knees
    L(curve((-.06, .70), (.06, .48), (.22, .50), (.36, .66), n=6), .9)                                   # arms
    L([(.36, .66), (.42, .78)], .9)                                                                      # hands together
    L([(.12 + .135 * math.cos(a), .95 + .150 * math.sin(a)) for a in np.linspace(0, 6.2832, 14)], 1.0)   # head


def hills():
    s = Sky()
    rows = [(-1.18, .20, 1.7, .0, .300), (-.80, .17, 2.3, 1.2, .205), (-.50, .14, 2.9, 2.6, .140), (-.27, .11, 3.6, .7, .096), (-.10, .085, 4.4, 3.1, .066), (.03, .06, 5.4, 1.9, .046)]
    for i, (y, a, f, ph, k) in enumerate(rows):
        at = lambda x: y + a * math.sin(x * f + ph) * .6 + a * .4 * math.sin(x * f * 2.1 + ph * 1.7)
        w = 1.15 - .13 * i
        xs = np.linspace(-1.98, 1.98, 90)
        s.line([(x, at(x)) for x in xs], w, False)
        n = int(3.4 / (k * 1.60))
        for j in range(n):
            x = -1.72 + 3.44 * (j + .5 + rnd.uniform(-.16, .16)) / n
            kneeler(s, x, at(x) + .004, k * rnd.uniform(.92, 1.06), 1 if x < 0 else -1, w * .82, j % 4 == 2)
    for x in (-.17, .17):                                                         # two stars, being stared at
        s.star(x, .86, 2.0)
        for q in range(8):
            a = TAU * q / 8
            r = .20 if q % 2 == 0 else .13
            s.line([(x + .055 * math.cos(a), .86 + .055 * math.sin(a)), (x + r * math.cos(a), .86 + r * math.sin(a))], .75, False)
    for _ in range(16):
        s.star(rnd.uniform(-1.8, 1.8), rnd.uniform(.35, 1.35), rnd.uniform(.3, .7))
    s.save("hills")


def heart(s, x, y, k, w, tilt=0.0, handle=True):
    c, n = math.cos(tilt), math.sin(tilt)
    T = lambda pts: [(x + (a * c - b * n) * k, y + (a * n + b * c) * k) for a, b in pts]
    t = np.linspace(0, TAU, 64)
    s.line(T([(16 * math.sin(a) ** 3 / 17, (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17) for a in t]), w, False)
    if k > .3:
        s.line(T(curve((-.62, .42), (-.70, .20), (-.56, -.06), n=8)), w * .6, False)
        s.line(T(arc(0, .06, .085, .085, -1.0, 4.14, 20)), w * .8, False)          # a keyhole as well, for good measure
        s.line(T([(-.045, -.01), (-.08, -.24), (.08, -.24), (.045, -.01)]), w * .8, False)
    if handle:
        s.line(T([(.92, .22), (1.22, .22)]), w * .95, False)
        s.line(T([(.92, .13), (1.16, .13), (1.16, -.42)]), w * .95, False)
        s.line(T([(1.22, .22), (1.25, .17), (1.25, -.42)]), w * .95, False)
        s.line(T(arc(1.205, -.50, .115, .085, 0, TAU, 22)), w * .95, False)


def handles():
    s = Sky()
    heart(s, -.10, .30, .74, 1.3, .06)
    placed = [(-.10, .22, .98)]
    tries = 0
    while len(placed) < 25 and tries < 9000:
        tries += 1
        k = rnd.uniform(.07, .17)
        x, y = rnd.uniform(-1.72, 1.62), rnd.uniform(-1.22, 1.24)
        if all(math.hypot(x - a, y - b) > k * 1.45 + r * (1.28 if i else 1.12) for i, (a, b, r) in enumerate(placed)):
            placed.append((x, y, k))
    for x, y, k in sorted(placed[1:], key=lambda q: math.hypot(q[0], q[1] - .2)):
        heart(s, x, y, k, .62 + k * 1.6, rnd.uniform(-.30, .30))
    s.save("handles")


TAU = math.tau
if __name__ == "__main__":
    thrones()
    hills()
    handles()
