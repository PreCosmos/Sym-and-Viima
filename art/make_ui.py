"""Draws the small pictures of the interface: weather, hearts, coins, the signs of
Vima's light. Ink lines and flat colour, drawn four times too large and shrunk.

    python art/make_ui.py
"""
import math, os
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "icons", "ui")
S = 4
INK = (74, 48, 64, 255)
SUN = (240, 176, 62, 255)
PALE = (255, 226, 160, 255)
PAPER = (252, 244, 226, 255)
SKY = (142, 186, 226, 255)
GREY = (168, 178, 200, 255)
SNOW = (236, 244, 255, 255)
RED = (214, 86, 66, 255)
LEAF = (124, 172, 84, 255)


def sheet(n=64):
    im = Image.new("RGBA", (n * S, n * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def save(im, name):
    n = im.size[0] // S
    im.resize((n, im.size[1] // S), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def P(*xy):
    return [(x * S, y * S) for x, y in xy]


def disc(d, x, y, r, fill, w=2.6, ink=INK):
    d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill, outline=ink if w else None, width=int(w * S))


def line(d, pts, w=3, col=INK, closed=False):
    pts = P(*pts)
    if closed:
        pts = pts + pts[:2]
    d.line(pts, fill=col, width=int(w * S), joint="curve")
    for p in (pts[0], pts[-1]):
        r = w * S / 2
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)


def blob(pts, fill, w=2.8, n=64):
    """A closed smooth outline through the points."""
    im, d = sheet(n)
    out = []
    k = len(pts)
    for i in range(k):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % k], pts[(i + 2) % k]
        for j in range(12):
            t = j / 12
            out.append(tuple(.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t ** 3) for a in (0, 1)))
    d.polygon(P(*out), fill=fill)
    line(d, out, w, closed=True)
    return im


def rays(d, x, y, r0, r1, n=10, w=3.2, col=SUN, turn=0.0):
    for i in range(n):
        a = math.tau * i / n + turn
        line(d, [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)], w, col)


def cloud(fill, x=0, y=0, k=1.0):
    pts = [(12, 44), (8, 36), (14, 28), (22, 27), (28, 18), (40, 18), (46, 27), (54, 30), (57, 38), (52, 44)]
    return blob([((px - 32) * k + 32 + x, (py - 32) * k + 32 + y) for px, py in pts], fill)


def weather():
    im, d = sheet()
    rays(d, 32, 32, 20, 27)
    disc(d, 32, 32, 14, SUN)
    save(im, "sky_sun")
    im, d = sheet()
    rays(d, 24, 24, 15, 20, 9, 2.8)
    disc(d, 24, 24, 10.5, SUN)
    im.alpha_composite(cloud(PAPER, 6, 8, .82))
    save(im, "sky_cloud")
    save(cloud(GREY), "sky_grey")
    im = cloud(GREY, 0, -7)
    d = ImageDraw.Draw(im)
    for x in (20, 32, 44):
        line(d, [(x, 45), (x - 4, 56)], 3.2, SKY)
    save(im, "sky_rain")
    im = cloud((128, 128, 168, 255), 0, -8)
    d = ImageDraw.Draw(im)
    bolt = [(34, 34), (24, 49), (32, 49), (27, 61), (43, 44), (34, 44), (40, 34)]
    d.polygon(P(*bolt), fill=SUN)
    line(d, bolt, 2.2, closed=True)
    save(im, "sky_storm")
    im = cloud(SNOW, 0, -8)
    d = ImageDraw.Draw(im)
    for x, y in ((20, 49), (32, 55), (44, 49)):
        for i in range(3):
            a = math.pi * i / 3 + .3
            line(d, [(x - math.cos(a) * 4.6, y - math.sin(a) * 4.6), (x + math.cos(a) * 4.6, y + math.sin(a) * 4.6)], 2.0, (120, 160, 210, 255))
    save(im, "sky_snow")
    im, d = sheet()
    disc(d, 32, 32, 21, PALE)
    hole = Image.new("L", im.size, 0)
    ImageDraw.Draw(hole).ellipse([(30) * S, 5 * S, 66 * S, 47 * S], fill=255)
    im.paste((0, 0, 0, 0), mask=hole)
    ring, rd = sheet()
    rd.arc([(30) * S, 5 * S, 66 * S, 47 * S], 92, 232, fill=INK, width=int(2.6 * S))
    im.alpha_composite(ring)
    save(im, "sky_moon")


def tokens():
    pts = [(32, 55), (16, 42), (8, 28), (12, 15), (23, 12), (32, 21), (41, 12), (52, 15), (56, 28), (48, 42)]
    save(blob(pts, RED), "heart")
    save(blob(pts, (74, 48, 64, 34)), "heart_empty")
    im, d = sheet()
    disc(d, 32, 32, 23, SUN, 3)
    disc(d, 32, 32, 16, (0, 0, 0, 0), 1.8, (170, 112, 30, 255))
    line(d, [(25, 33), (32, 24), (39, 33), (32, 42)], 2.6, (150, 96, 30, 255), closed=True)
    save(im, "coin")
    im = blob([(12, 52), (12, 34), (22, 17), (40, 10), (54, 10), (54, 24), (46, 42), (30, 52)], LEAF)
    d = ImageDraw.Draw(im)
    line(d, [(10, 56), (24, 41), (44, 20)], 2.6)
    line(d, [(26, 39), (26, 29)], 2)
    line(d, [(28, 37), (39, 37)], 2)
    save(im, "leaf")
    # the bubble over people with something new to say
    im = blob([(12, 26), (14, 14), (32, 9), (50, 14), (53, 27), (48, 39), (36, 43), (30, 54), (26, 43), (15, 38)], PAPER)
    d = ImageDraw.Draw(im)
    for x in (22, 32, 42):
        disc(d, x, 26, 3.2, INK, 0)
    save(im, "news")
    im, d = sheet()
    for i in range(5):
        a = -math.pi / 2 + math.tau * i / 5
        im.alpha_composite(blob([(32 + math.cos(a) * 9, 32 + math.sin(a) * 9), (32 + math.cos(a + .55) * 19, 32 + math.sin(a + .55) * 19), (32 + math.cos(a) * 26, 32 + math.sin(a) * 26), (32 + math.cos(a - .55) * 19, 32 + math.sin(a - .55) * 19)], (255, 214, 226, 255), 2.2))
    d = ImageDraw.Draw(im)
    disc(d, 32, 32, 7, SUN, 2.2)
    save(im, "season_2")
    im = blob([(32, 6), (37, 18), (50, 12), (46, 25), (59, 28), (47, 37), (50, 49), (36, 44), (32, 58), (28, 44), (14, 49), (17, 37), (5, 28), (18, 25), (14, 12), (27, 18)], (224, 108, 48, 255), 2.4)
    d = ImageDraw.Draw(im)
    line(d, [(32, 58), (32, 24)], 2.2)
    save(im, "season_0")
    im, d = sheet()
    for i in range(6):
        a = math.tau * i / 6 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        line(d, [(32, 32), (32 + c * 25, 32 + s * 25)], 3.4, (110, 150, 206, 255))
        for k in (.55, .8):
            for t in (.75, -.75):
                line(d, [(32 + c * 25 * k, 32 + s * 25 * k), (32 + c * 25 * k + math.cos(a + t) * 7, 32 + s * 25 * k + math.sin(a + t) * 7)], 2.6, (110, 150, 206, 255))
    save(im, "season_1")
    im, d = sheet()
    for i in range(14):
        a = math.tau * i / 14
        p = blob([(32 + math.cos(a) * 11, 32 + math.sin(a) * 11), (32 + math.cos(a + .16) * 22, 32 + math.sin(a + .16) * 22), (32 + math.cos(a) * 29, 32 + math.sin(a) * 29), (32 + math.cos(a - .16) * 22, 32 + math.sin(a - .16) * 22)], SUN, 1.6)
        im.alpha_composite(p)
    d = ImageDraw.Draw(im)
    disc(d, 32, 32, 12, (122, 74, 46, 255), 2.4)
    save(im, "season_3")
    save(im, "sunflower")


def lights():
    """How Vima talks. One picture for every word she has."""
    def glow(im, x, y, r):
        g = Image.new("RGBA", im.size, (255, 206, 110, 0))
        ImageDraw.Draw(g).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(255, 206, 110, 150))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(5 * S)))

    def new(w=96, h=48):
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        return im

    def out(im, name):
        im.resize((im.size[0] // S, im.size[1] // S), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))

    def flash(im, x, y, r):
        glow(im, x, y, r + 6)
        d = ImageDraw.Draw(im)
        rays(d, x, y, r + 3, r + 7, 8, 2.2)
        disc(d, x, y, r, PALE, 2.2)
    im = new(); flash(im, 48, 24, 9); out(im, "light_yes")
    im = new(); disc(ImageDraw.Draw(im), 48, 24, 13, (214, 196, 236, 255), 0); disc(ImageDraw.Draw(im), 48, 24, 10, (40, 28, 52, 255), 0); out(im, "light_no")
    im = new(); flash(im, 32, 24, 8); flash(im, 64, 24, 8); out(im, "light_again")
    im = new()
    for x in (18, 48, 78):
        flash(im, x, 24, 7)
    out(im, "light_danger")
    im = new(); glow(im, 48, 24, 16); d = ImageDraw.Draw(im)
    d.rounded_rectangle([14 * S, 18 * S, 82 * S, 30 * S], 6 * S, fill=PALE, outline=INK, width=int(2.2 * S)); out(im, "light_laugh")
    im = new(); glow(im, 48, 24, 14); d = ImageDraw.Draw(im)
    pts = [(48 + math.cos(t * .36) * (2 + t * .42), 24 + math.sin(t * .36) * (2 + t * .42)) for t in range(44)]
    line(d, pts, 5.4, INK); line(d, pts, 2.6, PALE); out(im, "light_confused")
    im = new(); glow(im, 48, 24, 14); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(((26, 20), (40, 31), (52, 16), (64, 29), (74, 21))):
        q = 5 - (i % 2)
        d.polygon(P((x, y - q), (x + q, y), (x, y + q), (x - q, y)), fill=PALE); line(d, [(x, y - q), (x + q, y), (x, y + q), (x - q, y)], 1.8, closed=True)
    out(im, "light_shaken")
    im = new(); flash(im, 48, 24, 12); out(im, "light_steady")


def pieces():
    # a corner mark for the garden tile in front of you
    n = 128
    im = Image.new("RGBA", (n * 2, n * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a, b, w, L = 14, n * 2 - 14, 12, 62
    for x, y, sx, sy in ((a, a, 1, 1), (b, a, -1, 1), (a, b, 1, -1), (b, b, -1, -1)):
        d.line([(x + sx * L, y), (x + sx * 14, y), (x, y + sy * 14), (x, y + sy * L)], fill=(255, 250, 235, 255), width=w, joint="curve")
    im.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, "tile.png"))
    # soft round shadow and glow used by several screens
    n = 128
    im = Image.new("RGBA", (n, n))
    px = im.load()
    for y in range(n):
        for x in range(n):
            r = math.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2)
            px[x, y] = (255, 255, 255, int(255 * max(0, 1 - r) ** 1.8))
    im.save(os.path.join(OUT, "soft.png"))
    # paper grain, tiled over panels
    import random
    random.seed(4)
    n = 256
    im = Image.new("L", (n, n), 128)
    for _ in range(3800):
        x, y, L, a = random.random() * n, random.random() * n, random.uniform(3, 14), random.uniform(-.5, .5)
        v = random.randint(96, 160)
        for q in range(int(L)):
            im.putpixel((int(x + q * math.cos(a)) % n, int(y + q * math.sin(a)) % n), v)
    im = im.filter(ImageFilter.GaussianBlur(.8))
    im.save(os.path.join(OUT, "grain.png"))


os.makedirs(OUT, exist_ok=True)
weather()
tokens()
lights()
pieces()
print(len(os.listdir(OUT)), "pictures")
