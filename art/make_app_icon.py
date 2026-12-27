"""The picture on the desktop: a sunflower on the lake at dusk, and the light behind it.

    python art/make_app_icon.py

Writes assets/icons/app.png, and app.ico for Windows. The smallest sizes leave the valley out,
because at 16 pixels a sunflower is all that anybody can see.
"""
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "icons")
N, S = 512, 4
W = N * S
INK = (62, 34, 58)


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def sky_and_water():
    """Dusk above, the same dusk upside down below, and a glow where the light is."""
    y, x = np.mgrid[0:W, 0:W].astype(np.float32) / W
    stops = [(0.0, "33295f"), (0.22, "6d3f7c"), (0.42, "d8697a"), (0.60, "ffb56b"), (0.605, "f08f6e"), (0.74, "8a4f80"), (0.90, "2f4a7d"), (1.0, "22386a")]
    im = np.zeros((W, W, 3), np.float32)
    for c in range(3):
        im[..., c] = np.interp(y, [s[0] for s in stops], [rgb(s[1])[c] for s in stops])
    d = np.hypot(x - .5, (y - .53) * 1.05)
    for r, k, col in ((.60, .55, "ffc98a"), (.40, .75, "ffe3a6"), (.27, .85, "fff6d6")):
        a = np.clip(1 - d / r, 0, 1)[..., None] ** 1.6 * k
        im = im * (1 - a) + rgb(col) * a
    return Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))


def hills(im):
    d = ImageDraw.Draw(im)
    for col, top, bumps in (("8a4a74", .505, ((.10, .11, .20), (.93, .13, .22))), ("5b3566", .555, ((-.02, .15, .21), (1.04, .17, .23)))):
        xs = np.linspace(0, 1, 200)
        ys = np.full(200, .603)
        for at, high, wide in bumps:
            ys = np.minimum(ys, .603 - (high + .603 - top - .05) * np.exp(-((xs - at) / wide) ** 2))
        d.polygon([(x * W, y * W) for x, y in zip(xs, ys)] + [(W, .604 * W), (0, .604 * W)], fill=tuple(int(v) for v in rgb(col)))
    for x, h in ((.055, .15), (.105, .11), (.02, .10), (.955, .16), (.905, .12), (.99, .11)):       # firs
        base = .575
        for k in range(4):
            w, y0 = .030 * (1 - k * .2), base - h * k * .22
            d.polygon([((x - w) * W, y0 * W), ((x + w) * W, y0 * W), (x * W, (y0 - h * .42) * W)], fill=(66, 38, 82))


def glints(im):
    """The light on the water: broad below the flower, thin towards the shores."""
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(3)
    for k in range(46):
        y = .62 + .36 * (k / 46) ** 1.15
        spread = .10 + .34 * (y - .6) / .4
        x = .5 + r.normal(0, spread * .62)
        w, h = r.uniform(.025, .085) * (1.25 - abs(x - .5)), r.uniform(.0035, .0075)
        col = (255, 240, 190) if abs(x - .5) < .2 else (255, 196, 138)
        d.polygon([((x - w) * W, y * W), (x * W, (y - h) * W), ((x + w) * W, y * W), (x * W, (y + h) * W)], fill=col)
    for rx, ry in ((.40, .060), (.475, .085)):                                                       # rings around it
        d.arc([(.5 - rx) * W, (.79 - ry) * W, (.5 + rx) * W, (.79 + ry) * W], 8, 172, fill=(255, 224, 170), width=int(.006 * W))


def petal(angle, r0, r1, wide, bend=0.0):
    pts = []
    for side in (1, -1):
        for i in range(25):
            t = i / 24 if side > 0 else 1 - i / 24
            w = side * wide * math.sin(math.pi * min(1, t * .92 + .10)) ** .72 * (1 - .22 * t)
            a = angle + bend * t * t
            r = r0 + (r1 - r0) * t
            pts.append((math.cos(a) * r - math.sin(a) * w, math.sin(a) * r + math.cos(a) * w))
    return pts


def sunflower(size, cx, cy, scale, ink):
    """Ink, three tones of gold, and a middle full of seeds. The light falls from the upper left."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    at = lambda pts, grow=1.0: [((cx + x * scale * grow) * size, (cy + y * scale * grow) * size) for x, y in pts]
    r = np.random.default_rng(8)
    for ring, n, r1, wide, tones in ((0, 17, 1.0, .150, ("d9772c", "ef9a35")), (1, 15, .90, .150, ("f2a531", "ffd152"))):
        for k in range(n):
            a = math.tau * (k + ring * .5) / n + r.normal(0, .025)
            long = r1 * r.uniform(.95, 1.04)
            bend = r.normal(0, .05)
            shape = petal(a, .22, long, wide, bend)
            spine = [(math.cos(a + bend * t * t) * (.22 + (long - .22) * t), math.sin(a + bend * t * t) * (.22 + (long - .22) * t)) for t in np.linspace(.12, .90, 12)]
            lit = .5 + .5 * math.cos(a + math.radians(135))
            low, high = rgb(tones[0]), rgb(tones[1])
            body = tuple(int(v) for v in low + (high - low) * (.35 + .65 * lit))
            d.line(at(shape + shape[:2]), fill=INK, width=int(ink * size * 2), joint="curve")
            d.polygon(at(shape), fill=body)
            half = petal(a, .22, long, wide * .62, bend)[2:23]                                        # the brighter side of it
            d.polygon(at(half + spine[::-1]), fill=tuple(int(v) for v in np.minimum(255, np.array(body) * 1.09 + 6)))
            d.line(at(spine[2:9]), fill=tuple(int(v * .80) for v in body), width=max(1, int(ink * size * .55)), joint="curve")
    for rad, col in ((.425, INK), (.395, (104, 58, 40)), (.30, (82, 44, 36)), (.17, (62, 34, 34))):
        d.ellipse([(cx - rad * scale) * size, (cy - rad * scale) * size, (cx + rad * scale) * size, (cy + rad * scale) * size], fill=col)
    for k in range(150):
        rad, a = .375 * math.sqrt((k + .5) / 150), k * 2.39996
        x, y = math.cos(a) * rad, math.sin(a) * rad
        q = .0145 + .006 * rad / .375
        lit = np.clip(.45 - (x + y) * 1.1 + (rad / .375 - .5) * .5, 0, 1)
        col = tuple(int(v) for v in rgb("6b3b2a") + (rgb("e2a04a") - rgb("6b3b2a")) * lit)
        d.ellipse([(cx + (x - q) * scale) * size, (cy + (y - q) * scale) * size, (cx + (x + q) * scale) * size, (cy + (y + q) * scale) * size], fill=col)
    return im


def rounded(im, radius=.225):
    n = im.size[0]
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, n - 1, n - 1], radius * n, fill=255)
    out = im.convert("RGBA")
    out.putalpha(ImageChops.multiply(out.getchannel("A"), m))
    return out


def big():
    im = sky_and_water()
    hills(im)
    glints(im)
    im = im.convert("RGBA")
    flower = sunflower(W, .5, .50, .375, .0075)
    glow = Image.new("RGBA", (W, W), (255, 236, 170, 0))
    glow.putalpha(flower.getchannel("A").filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(W * .022)).point(lambda v: int(v * .75)))
    im.alpha_composite(glow)
    im.alpha_composite(flower)
    return rounded(im).resize((N, N), Image.LANCZOS)


def small(n):
    k = 16
    im = Image.new("RGBA", (n * k, n * k), (58, 44, 104, 255))
    im.alpha_composite(sunflower(n * k, .5, .5, .50, .018))
    return rounded(im, .2).resize((n, n), Image.LANCZOS)


if __name__ == "__main__":
    a = big()
    a.save(os.path.join(OUT, "app.png"))
    sizes = [small(16), small(24), small(32)] + [a.resize((n, n), Image.LANCZOS) for n in (48, 64, 128, 256)]
    sizes[-1].save(os.path.join(OUT, "app.ico"), append_images=sizes[:-1], sizes=[i.size for i in sizes])
    print("app.png and app.ico")
