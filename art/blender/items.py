"""Everything that fits in a hand, a pocket or a flower bed.

Things held in the right hand have their grip at the origin. Up (+Z) is the
thumb's side of the fist and -Y is where the fingers point, so a hoe is built
upright with its blade at the top, facing -Y.

A crop file holds four meshes: s1, s2, s3 (small, half grown, ripe) and item.
"""
from sdf import *
from village import DARKOAK, OAK, PALEWOOD, STONE, basket, beam, bell_, book, bowl, crisp, crystal, cup, jar, lantern, loaf, pebble, quad, sack, yarn

R = random.Random(8)
GREEN, LIME, DEEP = "#6fae4c", "#a4cf5e", "#3f7f43"


# ===================================================================== helpers
def leaf(m, base, yaw, L, w, col=GREEN, lean=55, droop=.5, tip=None, mat="crop", fold=.35, shape=(.25, .8, 1, .7, 0), roll=0, fine=3):
    """A leaf that leaves `base` in the direction yaw, `lean` degrees from upright."""
    b = Vector(base)
    a, t = math.radians(yaw), math.radians(lean)
    out = Vector((math.cos(a), math.sin(a), 0))
    pts = []
    p, th = b.copy(), t
    n = 4
    for i in range(n + 1):
        pts.append(p.copy())
        d = out * math.sin(th) + Z * math.cos(th)
        p = p + d * L / n
        th += droop / n * 1.6
    up = (out * -math.cos(t) + Z * math.sin(t))
    side = Vector((-out.y, out.x, 0))
    up = (up + side * roll).normalized()
    m.blade(pts, [k * w for k in shape], [shade(col, .72), col, tip or shade(col, 1.16)], mat, up=up, fold=fold, fine=fine)
    return pts[-1]


def round_leaf(m, c, r, col, face=Z, mat="crop", lobes=5, notch=.10, cup=.12, spin=0.0):
    """A flat leaf like a pumpkin's or a clover's."""
    f = Vector(face).normalized()
    u = f.orthogonal().normalized()
    v = f.cross(u)
    c = Vector(c)
    n = lobes * 4
    for o in (1, -1):
        ctr = m.vert(c - f * cup * r * .6 - f * .001 * (o < 0), shade(col, .74))
        ring = []
        for i in range(n):
            a = TAU * i / n + spin
            k = 1 - notch * (1 + math.cos(a * lobes - spin * lobes + math.pi)) - (.5 * notch if i % 2 else 0)
            ring.append(m.vert(c + (u * math.cos(a) + v * math.sin(a)) * r * k + f * cup * r * (.4 * math.cos(a * lobes)) - f * .001 * (o < 0), shade(col, 1.0 + .12 * math.cos(a * lobes))))
        for i in range(n):
            t = (ctr, ring[i], ring[(i + 1) % n])
            m.face(t if o > 0 else t[::-1], mat, True)


def stem(m, pts, r0, r1, col=GREEN, mat="crop", segs=6):
    m.tube([Vector(p) for p in pts], [r0, r1], col, segs, mat=mat)


def bloom(m, c, face, r, col, n=8, mid="#f0b83a", mat="crop", cup=.25, width=.36, rm=.32):
    """A daisy, more or less."""
    f = Vector(face).normalized()
    u = f.orthogonal().normalized()
    v = f.cross(u)
    c = Vector(c)
    for i in range(n):
        a = TAU * i / n + R.uniform(-.08, .08)
        d = u * math.cos(a) + v * math.sin(a)
        m.blade([c + d * r * rm * .6, c + d * r * .62 + f * cup * r * .5, c + d * r + f * cup * r * .3], [r * width * .5, r * width, r * width * .25], [shade(col, .86), col, col], mat, up=f)
    m.ball(c + f * r * .06, (r * rm, r * rm, r * rm * .7), mid, 9, 6, mat=mat, rot=Z.rotation_difference(f))


def egg(m, c, r, col, voxel=.012, mat="toon", paint=None, warp=None, rot=None):
    s = Soft(voxel, .01)
    s.egg(c, r if isinstance(r, tuple) else (r, r, r), col, rot=rot)
    if warp:
        s.warp = warp
    if paint:
        s.paint.append(paint)
    s.build(m, mat)


def save(name, *parts, scale=1.0, origin=(0, 0, 0)):
    obs = []
    for m in parts:
        if scale != 1.0:
            q = MB(m.name)
            q.add(m, xf(scale=scale))
            m = q
        crisp(m)
        obs.append(m.build())
    export(name, obs, sub="items")


def staged(name, grow, item):
    """grow(m, k, ripe) draws the plant at growth k; item(m) what one carries home."""
    parts = []
    for i, k in enumerate((.38, .72, 1.0)):
        R.seed(hash_(name) + 3)
        m = MB(f"s{i + 1}")
        grow(m, k, i == 2)
        parts.append(m)
    m = MB("item")
    R.seed(5)
    item(m)
    parts.append(m)
    save(name, *parts)


def hash_(s):
    return sum(ord(c) * (i + 3) for i, c in enumerate(s))


# ======================================================================= crops
def turnip():
    def bulb(m, c, k):
        c = Vector(c)

        def paint(P, N, C):
            h = (P[:, 2] - c.z) / (.075 * k)
            C = blend(C, "#a8508f", ramp(h + .25 * (fuzz(P, 60, 2) - .5), -.05, .30))
            return blend(C, "#8a3a78", .5 * ramp(h, .55, .95))
        s = Soft(.010 * k, .02 * k)
        s.egg(c, (.085 * k, .085 * k, .075 * k), "#fbf3e8")
        s.limb([c - Z * .05 * k, c - Z * .10 * k, c - Z * .155 * k], [.034 * k, .012 * k, .004 * k], "#fbf3e8")
        s.paint.append(paint)
        s.build(m, "toon")

    def top(m, c, k, n=8):
        for i in range(n):
            leaf(m, Vector(c) + Vector((0, 0, 0)), 360 * i / n + R.uniform(-14, 14), (.30 + .06 * (i % 2)) * k, .052 * k, "#6fa84a", 18 + 22 * (i % 3) / 2, .55, "#9ccb5e", shape=(.18, .34, .95, 1, 0))

    def grow(m, k, ripe):
        if ripe:
            bulb(m, (0, 0, .035), 1.0)
        top(m, (0, 0, .09 if ripe else 0), k * 1.05, 5 + round(k * 4))

    def item(m):
        bulb(m, (0, 0, 0), 1.15)
        top(m, (0, 0, .07), .85, 7)
    staged("turnip", grow, item)


def carrot():
    def frond(m, b, yaw, L, lean, col="#5fa54a"):
        a = math.radians(yaw)
        o = Vector((math.cos(a), math.sin(a), 0))
        t = math.radians(lean)
        pts = [Vector(b) + (o * math.sin(t + .35 * q) + Z * math.cos(t + .35 * q)) * L * q for q in (0, .33, .66, 1)]
        stem(m, pts, .006, .003, col)
        for i in range(7):
            q = .30 + .70 * i / 6
            p = Vector(sample([tuple(x) for x in pts], q))
            for s in (-1, 1):
                leaf(m, p, yaw + s * 58, L * .26 * (1.15 - .6 * q), .017, col, 42 + 20 * q, .5, "#8fce62", shape=(.4, 1, .8, .5, 0), fold=.1)

    def root(m, c, k):
        c = Vector(c)
        m.lathe([(.002, -.24 * k), (.012 * k, -.19 * k), (.026 * k, -.11 * k), (.036 * k, -.03 * k), (.036 * k, .005 * k), (.016 * k, .016 * k)],
                lambda p, i, j: shade("#f08a2c", .92 + .12 * ((i * 7 + j * 3) % 5) / 4), 12, c=c)

    def grow(m, k, ripe):
        n = 4 + round(k * 4)
        for i in range(n):
            frond(m, (0, 0, .01), 360 * i / n + R.uniform(-15, 15), (.34 + .05 * (i % 2)) * k, 10 + 24 * (i % 3) / 2)
        if ripe:
            root(m, (0, 0, .02), 1.15)

    def item(m):
        root(m, (0, 0, 0), 1.1)
        for i in range(5):
            frond(m, (0, 0, .01), 72 * i, .20, 8 + 14 * (i % 2))
    staged("carrot", grow, item)


def gourd(m, c, r, col, ribs=9, dark=None, squash=.78, stalk="#7a8a45", stripes=None):
    c = Vector(c)
    s = Soft(max(.011, r * .085), .02)
    s.egg(c, (r, r, r * squash), col)
    s.warp = lambda q: r * .055 * np.abs(np.cos(np.arctan2(q[..., 1] - c.y, q[..., 0] - c.x) * ribs / 2)) * -1 + r * .16 * np.exp(-((q[..., 0] - c.x) ** 2 + (q[..., 1] - c.y) ** 2) / (r * .30) ** 2)

    def paint(P, N, C):
        a = np.arctan2(P[:, 1] - c.y, P[:, 0] - c.x)
        if stripes:
            z = np.sin(P[:, 2] * 60 + np.sin(a * 5) * 3) * .22
            C = blend(C, stripes, ramp(np.cos(a * ribs) + z, .15, .35))
        else:
            C = blend(C, dark or shade(col, .72), .75 * ramp(np.abs(np.cos(a * ribs / 2)), .30, .02))
        return blend(C, shade(col, 1.2), .4 * ramp(N[:, 2], .5, .95))
    s.paint.append(paint)
    s.build(m, "toon")
    if stalk:
        m.tube([c + Z * r * squash * .72, c + Z * r * squash * 1.18 + X * r * .05, c + Z * r * squash * 1.42 + X * r * .22], [r * .17, r * .10, r * .13], stalk, 7)


def vine(m, k, col, lobes, n=13, reach=.40, big=.135):
    for i in range(4):
        a = TAU * i / 4 + .4
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        pts = [Vector((0, 0, .03)), d * reach * .5 * k + s * .06 + Z * .07, d * reach * k + Z * .02, d * reach * 1.25 * k - s * .09 + Z * .05]
        stem(m, pts, .013 * k, .005, shade(col, .85))
        for j in range(n // 2 + 1):
            t = (j + .6) / (n // 2 + 1)
            p = Vector(sample([tuple(x) for x in pts], t))
            q = p + Vector((R.uniform(-.08, .08), R.uniform(-.08, .08), .09 * k + R.uniform(0, .13) * k))
            stem(m, [p, (p + q) / 2 + Vector((.01, 0, 0)), q], .005, .004, shade(col, .9))
            round_leaf(m, q, big * k * R.uniform(.85, 1.15), shade(col, R.uniform(.9, 1.1)), (R.uniform(-.4, .4), R.uniform(-.4, .4), 1), lobes=lobes, notch=.13, spin=R.uniform(0, 6))


def pumpkin():
    def grow(m, k, ripe):
        vine(m, k, "#5f9a45", 5)
        if k > .6 and not ripe:
            bloom(m, (.16, -.10, .15), (.2, -.4, 1), .07, "#f6b52e", 5, width=.55, cup=.9)
        if ripe:
            gourd(m, (.05, -.05, .155), .205, "#ef8a2c")
    staged("pumpkin", grow, lambda m: gourd(m, (0, 0, 0), .15, "#ef8a2c"))


def melon():
    def grow(m, k, ripe):
        vine(m, k, "#6aa84e", 3, big=.095)
        if k > .6 and not ripe:
            bloom(m, (.14, -.10, .13), (.2, -.4, 1), .05, "#f6d24e", 5, width=.5, cup=.5)
        if ripe:
            gourd(m, (.05, -.04, .15), .19, "#7fb552", 7, squash=.92, stripes="#3f7a3c")
    staged("melon", grow, lambda m: gourd(m, (0, 0, 0), .145, "#7fb552", 7, squash=.92, stripes="#3f7a3c"))


def herb(name, col, tip, head=None, n=16, h=.30, leafy=5, w=.020, bundle="#c9a36a", spread=34):
    """Bushy herbs; head(m, p, d, k) may put a flower on every stem."""
    def shoot(m, b, d, L, ripe):
        b, d = Vector(b), Vector(d).normalized()
        e = b + d * L + Z * L * .08
        stem(m, [b, b.lerp(e, .5) + Vector((R.uniform(-.01, .01), R.uniform(-.01, .01), 0)), e], .0045, .003, shade(col, .85), segs=5)
        a0 = R.uniform(0, 360)
        for i in range(leafy):
            t = .22 + .74 * i / leafy
            for s in (0, 180):
                leaf(m, b.lerp(e, t), a0 + i * 90 + s, w * 2.9 * (1.15 - .5 * t), w, shade(col, R.uniform(.92, 1.08)), 52, .4, tip, fold=.25, fine=1)
        if ripe and head:
            head(m, e, d)

    def grow(m, k, ripe):
        for i in range(round(n * (.35 + .65 * k))):
            a, q = i * 2.399963, math.sqrt((i + .5) / n)
            t = math.radians(spread) * q
            shoot(m, (math.cos(a) * .07 * q * k, math.sin(a) * .07 * q * k, 0), (math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)), h * k * R.uniform(.82, 1.08), ripe)

    def item(m):
        for i in range(9):
            a, q = i * 2.399963, math.sqrt((i + .5) / 9)
            t = .30 * q
            shoot(m, (math.cos(a) * .012 * q, math.sin(a) * .012 * q, -.10), (math.cos(a) * math.sin(t), math.sin(a) * math.sin(t), math.cos(t)), .30 * R.uniform(.88, 1.05), True)
        m.lathe([(.018, -.022), (.022, 0), (.018, .022)], bundle, 9)
    staged(name, grow, item)


def spike(col, L=.075, r=.013, n=5):
    def fn(m, p, d):
        for i in range(n):
            t = i / n
            q = Vector(p) + Vector(d) * L * t
            for j in range(4):
                a = TAU * j / 4 + i * .8
                u = Vector(d).orthogonal().normalized()
                v = Vector(d).cross(u)
                m.ball(q + (u * math.cos(a) + v * math.sin(a)) * r * (1 - .5 * t), r * .82 * (1 - .4 * t), shade(col, R.uniform(.9, 1.15)), 5, 3, mat="crop")
        m.ball(Vector(p) + Vector(d) * L, r * .6, shade(col, 1.2), 6, 4, mat="crop")
    return fn


def daisy_head(m, p, d):
    bloom(m, p, (d + Z * .5).normalized(), .034, "#ffffff", 9, "#f3bb35", cup=.1, rm=.42)


def tiny_white(m, p, d):
    for i in range(5):
        a = TAU * i / 5
        m.ball(Vector(p) + Vector((math.cos(a) * .010, math.sin(a) * .010, .004 * (i % 2))), .008, "#ffffff", 5, 3, mat="crop")


def sage():
    herb("sage", "#93ad86", "#c3d3b4", spike("#8a72c4", .07, .011), 15, .29, 5, .022)


def wintermint():
    herb("wintermint", "#58a583", "#a5dcc0", tiny_white, 16, .24, 6, .024)


def chamomile():
    herb("chamomile", "#86b45c", "#b5d780", daisy_head, 17, .33, 6, .009, spread=30)


def lavender():
    herb("lavender", "#8aa886", "#b8cba6", spike("#8f7ae0", .10, .013, 7), 20, .34, 4, .010, "#b58ad0", spread=30)


def leek():
    def body(m, b, L, k, n=7):
        b = Vector(b)
        m.tube([b, b + Z * L * .30, b + Z * L * .48], [.026 * k, .024 * k, .028 * k], ["#fbf7ea", "#e6efc2", "#a8cc72"], 10, mat="crop")
        for i in range(n):
            s = 1 if i % 2 else -1
            leaf(m, b + Z * L * (.34 + .02 * i), 90 + s * 90 + R.uniform(-16, 16), L * (.62 + .05 * (i % 3)), .026 * k, "#5f9a72", 14 + 5.5 * i, .7, "#86bf8a", shape=(.9, 1, .9, .6, 0), fold=.5)

    def grow(m, k, ripe):
        body(m, (0, 0, -.02), .50 * k, k, 4 + round(3 * k))

    def item(m):
        body(m, (0, 0, -.16), .46, 1.0, 6)
        for i in range(7):
            a = TAU * i / 7
            stem(m, [(0, 0, -.155), (math.cos(a) * .015, math.sin(a) * .015, -.185)], .002, .001, "#e9dcc0", segs=4)
    staged("leek", grow, item)


def cabbage():
    def head(m, c, r, outer=True):
        c = Vector(c)
        egg(m, c, (r, r, r * .88), "#b9d98a", max(.010, r * .09), paint=lambda P, N, C: blend(blend(C, "#e4f0b8", .8 * ramp(np.abs(np.sin(np.arctan2(P[:, 1] - c.y, P[:, 0] - c.x) * 3 + (P[:, 2] - c.z) / r * 2.2)), .93, .99)), "#8fc06a", .6 * ramp(N[:, 2], .2, -.6)))
        for ring, (n, lean, L) in enumerate(((5, 8, 1.55), (6, 34, 1.75), (7, 62, 1.75))):
            if not outer and ring == 2:
                continue
            for i in range(n):
                a = 360 * (i + .5 * (ring % 2)) / n + R.uniform(-6, 6)
                d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
                b = c - Z * r * .75 + d * r * (.42 + .16 * ring)
                leaf(m, b, a, r * L, r * (.60 + .06 * ring), ("#a6cf7a", "#86bb66", "#6aa65c")[ring], lean, -1.35 + .75 * ring, "#c4e096", shape=(.55, 1, 1.05, .8, .30), fold=-.28)

    def grow(m, k, ripe):
        if ripe:
            head(m, (0, 0, .12), .125)
        else:
            for i in range(5 + round(k * 4)):
                leaf(m, (0, 0, 0), i * 137.5, .24 * k, .075 * k, "#7fb562", 22 + 34 * (i % 3) / 2, .3, "#a6cf7a", shape=(.35, .9, 1, .8, .2), fold=-.25)
    staged("cabbage", grow, lambda m: head(m, (0, 0, 0), .115, False))


def potato():
    def spud(m, c, r, seed):
        c = Vector(c)
        egg(m, c, (r * 1.25, r * .95, r * .90), "#d3a869", max(.008, r * .13), warp=lambda q: r * .10 * np.sin(q[..., 0] / r * 1.9 + seed) * np.cos(q[..., 1] / r * 2.3 + seed),
            paint=lambda P, N, C: blend(blend(C, "#b98a4e", .5 * ramp(fuzz(P, 2.6 / r, seed), .55, .75)), "#8d6236", spots(P, [tuple(c + Vector((math.cos(a + seed) * r * 1.1, math.sin(a + seed) * r * .85, r * .35 * math.sin(a * 2)))) for a in (0, 1.4, 2.9, 4.4)], r * .13)))

    def grow(m, k, ripe):
        for i in range(4 + round(5 * k)):
            a = i * 2.399963
            q = math.sqrt((i + .5) / 9)
            b = Vector((math.cos(a) * .05 * q, math.sin(a) * .05 * q, 0))
            e = b + Vector((math.cos(a) * .16 * q, math.sin(a) * .16 * q, .32 * (1.1 - .3 * q))) * k
            stem(m, [b, b.lerp(e, .5) + Z * .02, e], .008, .005, "#6a9a48")
            for j in range(5):
                t = .35 + .65 * j / 4
                p = b.lerp(e, t)
                leaf(m, p, math.degrees(a) + j * 128, .105 * k, .036 * k, "#5f9f4a", 52, .5, "#86c262", shape=(.3, 1, .95, .6, 0))
            if ripe and i % 2 == 0:
                bloom(m, e + Z * .02, (.1, -.1, 1), .032, "#efe4ff", 5, width=.55)
        if ripe:
            for x, y, r, s in ((.12, -.10, .045, 1), (-.10, -.13, .038, 2), (.02, -.17, .034, 4)):
                spud(m, (x, y, .012), r, s)

    def item(m):
        spud(m, (0, 0, 0), .062, 1)
        spud(m, (.085, -.045, -.018), .044, 3)
    staged("potato", grow, item)


def peas():
    def pod(m, p, yaw, L, open_=False):
        p = Vector(p)
        a = math.radians(yaw)
        d = Vector((math.cos(a), math.sin(a), 0))
        s = Vector((-d.y, d.x, 0))
        pts = [p, p + d * L * .28 - Z * L * .34, p + d * L * .30 - Z * L * .72, p + d * L * .12 - Z * L]
        m.tube(pts, [(L * .03, L * .02), (L * .125, L * .085), (L * .12, L * .080), (L * .012, L * .012)], "#86c94e", 9, 9, mat="crop", up=d)
        for i in range(4):
            q = Vector(sample([tuple(x) for x in pts], .25 + .17 * i))
            m.ball(q + d * L * .035, (L * .10, L * .10, L * .085), "#a6df62", 9, 6, mat="crop")
        round_leaf(m, p, L * .15, "#5f9f4a", d + Z, lobes=5, notch=.2)

    def grow(m, k, ripe):
        for i in range(3):
            a = TAU * i / 3 + .5
            beam(m, (math.cos(a) * .19, math.sin(a) * .19, -.03), (math.cos(a) * -.02, math.sin(a) * -.02, 1.0), .018, .018, PALEWOOD, r=R, rings=2)
        m.lathe([(.032, .90), (.036, .92), (.032, .94)], "#d9c08a", 9)
        top = .92 * k
        for i in range(3):
            a0 = TAU * i / 3 + .5
            pts = []
            for j in range(8):
                z = top * j / 7
                w = lerp(.19, .02, z / 1.0) + .02
                a = a0 + j * .55
                pts.append(Vector((math.cos(a) * w, math.sin(a) * w, z)))
            stem(m, pts, .006, .003, "#6fae4c")
            for j in range(1, round(9 * k) + 2):
                t = j / (round(9 * k) + 2)
                p = Vector(sample([tuple(x) for x in pts], t))
                o = math.degrees(math.atan2(p.y, p.x))
                for s in (-40, 40):
                    leaf(m, p, o + s, .078, .030, "#6fae4c", 62, .4, LIME, shape=(.5, 1, .9, .6, 0))
                if ripe and j % 3 == 1:
                    pod(m, p + Vector((p.x, p.y, 0)).normalized() * .02, o + 10, .105)
                elif k > .6 and j % 3 == 2:
                    bloom(m, p + Vector((p.x, p.y, 0)).normalized() * .04, (p.x, p.y, .1), .026, "#ffffff", 5, width=.6)

    def item(m):
        pod(m, (0, 0, .09), 0, .19)
        pod(m, (.02, .03, .08), 140, .16)
    staged("peas", grow, item)


def berry(m, c, r, col="#e23c3c"):
    c = Vector(c)
    m.lathe([(.001, -r * 1.15), (r * .45, -r * .80), (r * .86, -r * .1), (r * .92, r * .35), (r * .55, r * .68), (.001, r * .70)], lambda p, i, j: col if (i + j) % 2 else shade(col, .90), 11, c=c, mat="crop")
    for i in range(12):
        a, z = i * 2.4, lerp(-.8, .35, i / 11)
        w = math.sqrt(max(0, 1 - (z * .85) ** 2)) * r * .90
        m.ball(c + Vector((math.cos(a) * w, math.sin(a) * w, z * r)), r * .05, "#ffe08a", 5, 4, mat="crop")
    for i in range(6):
        leaf(m, c + Z * r * .66, 60 * i, r * .80, r * .20, "#5fa84a", 78, .7, LIME)


def strawberry():
    def grow(m, k, ripe):
        for i in range(4 + round(6 * k)):
            a = i * 137.5
            L = (.13 + .05 * (i % 3) / 2) * k
            t = math.radians(28 + 32 * (i % 3) / 2)
            d = Vector((math.cos(math.radians(a)) * math.sin(t), math.sin(math.radians(a)) * math.sin(t), math.cos(t)))
            e = d * L
            stem(m, [(0, 0, 0), d * L * .5 + Z * .01, e], .005, .004, "#86b45c")
            for j in (-1, 0, 1):
                leaf(m, e, a + j * 62, .088 * k, .034 * k, "#5fa84a", 70, .35, "#8fce62", shape=(.4, 1, 1, .7, .1))
        spots_ = [(38, .17), (110, .15), (165, .18), (235, .16), (300, .18)]
        if k > .6:
            for i, (a, q) in enumerate(spots_):
                d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
                if ripe and i != 3:
                    stem(m, [(0, 0, .04), d * q * .6 + Z * .11, d * q + Z * .065], .004, .003, "#86b45c", segs=5)
                    berry(m, d * q + Z * .042, .032)
                else:
                    stem(m, [(0, 0, .03), d * q * .5 + Z * .10, d * q * .8 + Z * .13], .004, .003, "#86b45c", segs=5)
                    bloom(m, d * q * .8 + Z * .13, d * .4 + Z, .030, "#ffffff", 5, width=.6)

    def item(m):
        berry(m, (0, 0, 0), .050)
        berry(m, (.075, .02, -.012), .040)
    staged("strawberry", grow, item)


def tomato():
    def fruit(m, c, r, col="#e2432f"):
        c = Vector(c)
        egg(m, c, (r, r, r * .86), col, max(.007, r * .14), warp=lambda q: r * .10 * np.exp(-((q[..., 0] - c.x) ** 2 + (q[..., 1] - c.y) ** 2) / (r * .3) ** 2) - r * .02 * np.cos(np.arctan2(q[..., 1] - c.y, q[..., 0] - c.x) * 5))
        for i in range(5):
            leaf(m, c + Z * r * .74, 72 * i, r * .75, r * .16, "#5fa84a", 82, .5, LIME)
        stem(m, [c + Z * r * .7, c + Z * r * 1.15], r * .09, r * .07, "#5f9a45", segs=5)

    def grow(m, k, ripe):
        beam(m, (.02, .02, -.04), (.0, .03, 1.02), .022, .022, PALEWOOD, r=R, rings=2)
        H = .95 * k
        pts = [Vector((0, 0, 0)), Vector((.025, -.01, H * .35)), Vector((-.015, .015, H * .7)), Vector((.01, 0, H))]
        stem(m, pts, .012, .006, "#6a9a48")
        n = round(9 * k)
        for i in range(n):
            t = .18 + .80 * i / n
            p = Vector(sample([tuple(x) for x in pts], t))
            a = i * 137.5
            d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), .25))
            L = .20 * k * (1.15 - .45 * t)
            e = p + d * L
            stem(m, [p, p + d * L * .6 + Z * .015, e], .005, .003, "#6a9a48", segs=5)
            for j, (q, s) in enumerate(((.45, 60), (.45, -60), (.75, 50), (.75, -50), (1, 0))):
                leaf(m, p.lerp(e, q), a + s, .095 * k, .032 * k, "#5a9a48", 66, .7, "#86c262", shape=(.3, 1, .8, .55, 0))
        if k > .6:
            for i, (a, z, r) in enumerate(((20, .30, .046), (140, .38, .042), (255, .26, .048), (60, .56, .040), (200, .60, .038), (310, .50, .042))):
                d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
                p = d * .085 + Z * z * (1 if ripe else .75)
                if ripe:
                    fruit(m, p, r, "#e2432f" if i != 4 else "#f08a3a")
                elif i % 2:
                    bloom(m, p, d + Z * .2, .024, "#f8dc4e", 5)
    staged("tomato", grow, lambda m: fruit(m, (0, 0, 0), .068))


def corn():
    def cob(m, c, d, L, r, husk=True):
        c, d = Vector(c), Vector(d).normalized()
        u = d.orthogonal().normalized()
        v = d.cross(u)
        for i in range(11):
            t = i / 11
            w = r * math.sin(math.pi * lerp(.24, .93, t)) ** .6
            for j in range(10):
                a = TAU * (j + .5 * (i % 2)) / 10
                m.ball(c + d * L * t + (u * math.cos(a) + v * math.sin(a)) * w, r * .30, shade("#f6cd48", R.uniform(.92, 1.10)), 5, 4, mat="crop")
        m.tube([c, c + d * L * .5, c + d * L * .97], [r * .8, r * .85, r * .4], "#e2b03a", 8, mat="crop")
        if husk:
            for i in range(5):
                a = TAU * i / 5
                o = u * math.cos(a) + v * math.sin(a)
                q = c + o * r * .55 - d * .02
                m.blade([q, q + d * L * .45 + o * r * .75, q + d * L * .95 + o * r * 1.7], [r * .5, r * .85, .002], ["#7fb552", "#a6cf7a", "#c4e096"], "crop", up=o, fold=-.2)

    def grow(m, k, ripe):
        H = 1.55 * k
        pts = [Vector((0, 0, -.02)), Vector((.01, 0, H * .5)), Vector((0, .01, H))]
        stem(m, pts, .021 * k, .009, "#86b45c", segs=8)
        n = 4 + round(5 * k)
        for i in range(n):
            t = .08 + .82 * i / n
            leaf(m, Vector(sample([tuple(x) for x in pts], t)), i * 180 + R.uniform(-26, 26), .62 * k * (1.05 - .5 * abs(t - .45)), .040 * k, "#6aa84e", 26, 1.7, "#9ccb5e", shape=(.7, 1, .9, .6, 0), fold=.45)
        if ripe:
            cob(m, (.03, -.01, .60), (.30, -.10, 1), .22, .030)
            cob(m, (-.03, .01, .80), (-.30, .10, 1), .20, .028)
        if k > .6:
            for i in range(7):
                a = TAU * i / 7
                d = Vector((math.cos(a) * .42, math.sin(a) * .42, 1)).normalized()
                stem(m, [(0, .01, H), Vector((0, .01, H)) + d * .10, Vector((0, .01, H)) + d * .20 + Vector((d.x, d.y, 0)) * .05], .004, .006, "#e6c96a", segs=5)
    staged("corn", grow, lambda m: cob(m, (0, 0, -.10), (0, 0, 1), .24, .036))


def sprout():
    m = MB("sprout")
    stem(m, [(0, 0, -.01), (.004, 0, .035), (0, 0, .06)], .005, .004, "#a6d86a")
    for a in (20, 200):
        leaf(m, (0, 0, .058), a, .065, .022, "#8fce5a", 58, .5, "#c4ee8a", shape=(.4, 1, 1, .7, .1))
    save("sprout", m)
    m = MB("seedling")                                    # four leaves, and a very stubborn look
    stem(m, [(0, 0, -.02), (.008, 0, .05), (.004, .003, .11), (0, 0, .165)], .0085, .0065, "#8fbf5c", segs=8)
    for a in (28, 205):
        leaf(m, (.004, 0, .055), a, .085, .030, "#8fce5a", 72, .7, "#c4ee8a", shape=(.4, 1, 1, .7, .1))
    for a, h, k, lean in ((112, .125, .135, 58), (296, .130, .130, 60), (20, .158, .105, 44), (200, .160, .100, 46)):
        heart_leaf(m, (0, 0, h), a, k, "#74b84e", lean=lean)
    save("seedling", m)


# ================================================================ the sunflower
def ray(m, base, out, f, L, W, lift, cols, curl=0.0, mat="sun_petal"):
    """One petal of a sunflower: narrow, broad, and a point; hollow along the middle, the
    rib darker than the rim. out: which way it goes, f: which way the flower looks."""
    side = out.cross(f).normalized()
    root, mid, tip = (np.array(rgb(c)) for c in cols)
    rows = 8
    path = []
    for i in range(rows + 1):
        t = i / rows
        path.append(base + out * L * t + f * (lift * L * math.sin(t * math.pi * .62) - curl * L * t ** 3))
    wide = lambda t: W * sample([.42, .86, 1.0, .93, .66, .02], t)
    for back in (0, 1):
        ids = []
        for i, p in enumerate(path):
            t = i / rows
            w = wide(t)
            c = np.array(sample([tuple(root), tuple(mid), tuple(mid), tuple(tip)], t))
            row = []
            for e in (-1, -.5, 0, .5, 1):
                cup = abs(e) ** 1.5 * w * .55
                k = c * (.80 + .24 * abs(e) ** .8) * (.80 if back else 1.0)
                row.append(m.vert(p + side * w * e + f * (cup - (.0016 if back else 0)), tuple(k.clip(0, 1))))
            ids.append(row)
        for i in range(rows):
            for j in range(4):
                q = (ids[i][j], ids[i][j + 1], ids[i + 1][j + 1], ids[i + 1][j])
                m.face(q[::-1] if back else q, mat, True)


def sun_head(m, c, face, r, open_=1.0, mat="sunflower"):
    """The whole point of the story. c: the middle of its face, r: how far the petals go."""
    f = Vector(face).normalized()
    u = f.cross(Z).normalized() if abs(f.z) < .95 else X
    v = u.cross(f).normalized()
    c = Vector(c)
    at = lambda a, q: u * (math.cos(a) * q) + v * (math.sin(a) * q)

    def skin(idx, away, soft=True):                        # whichever way round it takes to look `away`
        a_, b_, c_ = (m.v[k] for k in idx[:3])
        m.face(idx if (b_ - a_).cross(c_ - a_).dot(away) > 0 else idx[::-1], mat, soft)
    shut = lerp(1.22, 0, open_)
    # n, length, width, how far forward, how much it curls back, colours from the root to the tip
    for ring, (n, k, w, z, lift, curl, cols) in enumerate((
            (21, .68, .088, -.030, .10, .20, ("#c96a0c", "#ee9a18", "#ffc233")),
            (21, .62, .084, .012, .24, .12, ("#dc7d10", "#ffb520", "#ffd84a")),
            (15, .40, .066, .044, .52, .02, ("#e88a14", "#ffc42c", "#ffe673")))):
        for i in range(n):
            a = TAU * (i + .5 * (ring % 2)) / n + R.uniform(-.045, .045)
            d = at(a, 1)
            fold = shut + R.uniform(-.06, .06)
            out = (d * math.cos(fold) + f * math.sin(fold)).normalized()
            up = (f * math.cos(fold) - d * math.sin(fold)).normalized()
            L = r * k * R.uniform(.93, 1.06)
            g = R.uniform(.95, 1.04)
            ray(m, c + d * r * .36 + f * r * z, out, up, L, r * w * R.uniform(.94, 1.08), lift, [shade(x, g) for x in cols], curl * R.uniform(.4, 1.5))
    # the seeds: a shallow dome with a dimple, then a hundred and fifty florets, golden where they are open
    R0 = r * .425
    high = lambda q: r * (.090 * (1 - q ** 2.4) - .030 * math.exp(-(q / .28) ** 2)) + r * .012
    tone = lambda q: sample([rgb(x) for x in ("#6b5a26", "#4a3416", "#33190e", "#472412", "#8a4a18")], q)
    segs, ids = 30, []
    for i in range(8):
        q = i / 7
        ids.append([m.vert(c + at(TAU * j / segs, R0 * q) + f * high(q), tone(q)) for j in range(segs)] if i else [m.vert(c + f * high(0), tone(0))])
    for j in range(segs):
        k = (j + 1) % segs
        skin((ids[0][0], ids[1][j], ids[1][k]), f)
        for i in range(1, 7):
            skin((ids[i][j], ids[i + 1][j], ids[i + 1][k], ids[i][k]), f)
    for i in range(150):
        q = math.sqrt((i + .6) / 151)
        a = i * 2.399963
        p = c + at(a, R0 * q) + f * high(q)
        size = r * lerp(.017, .026, q)
        ripe = smooth_(.66, .84, q)
        green = 1 - smooth_(.16, .36, q)
        foot = mix3(mix3("#2a140b", "#74621f", green), "#b4661a", ripe)
        top = mix3(mix3("#6a3f22", "#b7a640", green), "#ffc545", ripe)
        d = at(a, 1)
        tall = r * lerp(.026, .052, ripe)
        lean = f * tall + d * tall * .45 * q
        base = [m.vert(p + (at(a + TAU * (e + .5) / 4, size)), foot) for e in range(4)]
        head = m.vert(p + lean, top)
        for e in range(4):
            skin((base[e], base[(e + 1) % 4], head), at(a + TAU * (e + 1) / 4, 1) + f * .4, False)
    # and what holds it all: a green cup, and two rows of sepals behind the petals
    cup = [(.34, -.045), (.40, -.075), (.34, -.135), (.20, -.185), (.085, -.215), (.05, -.27)]
    rows = [[m.vert(c + at(TAU * j / 18, r * a) + f * r * z, shade(GREEN, lerp(1.0, .78, i / 5))) for j in range(18)] for i, (a, z) in enumerate(cup)]
    for i in range(5):
        for j in range(18):
            k = (j + 1) % 18
            skin((rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]), at(TAU * (j + .5) / 18, 1) - f * .6)
    for ring, (n, L, z) in enumerate(((13, .34, -.075), (13, .27, -.115))):
        for i in range(n):
            a = TAU * (i + .5 * ring) / n + R.uniform(-.06, .06)
            d = at(a, 1)
            ray(m, c + d * r * .33 + f * r * z, (d - f * .16).normalized(), (f + d * .16).normalized(), r * L * R.uniform(.9, 1.1), r * .072, -.10, (DEEP, GREEN, LIME), .25, mat)


def smooth_(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mix3(a, b, t):
    a, b = (rgb(k) if isinstance(k, str) else k for k in (a, b))
    return tuple(p + (q - p) * t for p, q in zip(a, b))


def heart_leaf(m, b, yaw, L, col=GREEN, lean=62, mat="crop"):
    a = math.radians(yaw)
    o = Vector((math.cos(a), math.sin(a), 0))
    e = Vector(b) + (o * math.sin(math.radians(lean)) + Z * math.cos(math.radians(lean))) * L * .35
    stem(m, [b, Vector(b).lerp(e, .5) - Z * .006, e], .006, .005, shade(col, .9), mat)
    leaf(m, e, yaw, L, L * .34, col, lean + 14, .75, shade(col, 1.25), shape=(.55, 1, .88, .5, 0), fold=.28, mat=mat)


def sunflower():
    """Every part of it moves alike: see `sunflower` and `sun_petal` in tools/make_materials.gd."""
    green, mat = "#6a9a48", "sunflower"
    R.seed(21)
    m = MB("sunflower")
    face = Vector((0, -1, .28)).normalized()
    c = Vector((0, -.045, .515))
    pts = [Vector((0, 0, -.13)), Vector((.006, 0, .12)), Vector((0, .006, .36)), Vector((0, .012, .47)), c - face * .175 * .22]
    stem(m, pts, .011, .0105, green, mat, 10)
    heart_leaf(m, (0, 0, .14), 20, .13, mat=mat)
    heart_leaf(m, (0, 0, .24), 195, .11, mat=mat)
    sun_head(m, c, face, .175)
    save("sunflower", m)
    parts = []
    for i, (H, r, op) in enumerate(((.50, 0, 0), (1.25, .10, .15), (1.72, .23, 1.0))):
        R.seed(31)
        m = MB(f"s{i + 1}")
        k = (.34, .8, 1.0)[i]
        face = Vector((0, -1, .30)).normalized()
        c = Vector((0, -.05 * k - r * .28, H + r * .10))
        pts = [Vector((0, 0, -.03)), Vector((.02, 0, H * .35)), Vector((-.01, .01, H * .8)), Vector((0, .02 * k, H * .965)) if r else Vector((0, -.02 * k, H))]
        if r:
            pts.append(c - face * r * .22)
        stem(m, pts, .020 * k, .014 * k, green, mat, 11)
        n = (4, 7, 9)[i]
        for j in range(n):
            t = .12 + .72 * j / n
            heart_leaf(m, Vector(sample([tuple(x) for x in pts], t)), j * 137.5, .30 * k * (1.1 - .55 * t), "#5fa04a", mat=mat)
        if r:
            sun_head(m, c, face, r, op)
        parts.append(m)
    save("sunflower_plant", *parts)
    R.seed(41)
    m = MB("sunflower_float")                             # lying on its back on the water
    sun_head(m, (0, 0, .055), (0, 0, 1), .19)
    stem(m, [(0, .0, .012), (0, .08, .006), (0, .18, .012), (.02, .31, .008)], .011, .010, green, mat, 9)
    heart_leaf(m, (.0, .20, .014), 60, .12, lean=86, mat=mat)
    save("sunflower_float", m)


def sun_head_far(m, c, face, r):
    """The same flower for people who are standing on the other side of the lake."""
    f = Vector(face).normalized()
    u = f.cross(Z).normalized()
    v = u.cross(f).normalized()
    c = Vector(c)
    at = lambda a, q: u * (math.cos(a) * q) + v * (math.sin(a) * q)
    for ring, (n, k, w, z, lift, cols) in enumerate(((17, 1.0, .125, -.02, .04, ("#d07410", "#f3a51f", "#ffc83c")), (15, .84, .120, .04, .16, ("#e28a14", "#ffbf2c", "#ffe062")))):
        for i in range(n):
            a = TAU * (i + .5 * ring) / n + R.uniform(-.07, .07)
            d, e = at(a, 1), at(a + math.pi / 2, 1)
            L, W = r * k * R.uniform(.92, 1.06), r * w * R.uniform(.92, 1.1)
            row = lambda t, wide, up, col, back: [m.vert(c + d * L * t + e * W * x * wide + f * (r * (z + up) - (.003 if back else 0)), shade(col, .80 if back else 1)) for x in (-1, 1)]
            for back in (0, 1):
                a0, a1, a2 = row(.34, .55, 0, cols[0], back), row(.68, 1.0, lift, cols[1], back), row(1.0, .06, lift * .7, cols[2], back)
                for p, q in ((a0, a1), (a1, a2)):
                    g = (p[0], p[1], q[1], q[0])
                    m.face(g if back else g[::-1], "sun_petal", True)
    segs, rows = 11, []
    for q, h, col in ((0, .10, "#8a7a34"), (.30, .125, "#4a3416"), (.66, .11, "#3a1d0f"), (.86, .09, "#a65f1c"), (1.0, .02, "#e9a02c")):
        rows.append([m.vert(c + at(TAU * j / segs, r * .43 * q) + f * r * h, col) for j in range(segs)])
    for a_, b_ in zip(rows, rows[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            m.face((a_[j], b_[j], b_[k], a_[k])[::-1], "sunflower", True)
    rows = [[m.vert(c + at(TAU * j / 9, r * a) + f * r * z, col) for j in range(9)] for a, z, col in ((.52, -.05, LIME), (.36, -.16, GREEN), (.06, -.26, DEEP))]
    for a_, b_ in zip(rows, rows[1:]):
        for j in range(9):
            k = (j + 1) % 9
            m.face((a_[j], b_[j], b_[k], a_[k]), "sunflower", True)


def sunflower_field():
    """Three of them, light enough to stand all the way round a lake."""
    parts = []
    for i, (H, r, lean, turn) in enumerate(((1.62, .205, .30, 0), (1.44, .185, .42, 70), (1.80, .215, .18, 200))):
        R.seed(77 + i)
        m = MB(f"f{i + 1}")
        face = Vector((0, -1, lean)).normalized()
        c = Vector((0, -.05 - r * .28, H + r * .10))
        pts = [Vector((0, 0, -.06)), Vector((.03, 0, H * .35)), Vector((-.02, .01, H * .8)), Vector((0, .02, H * .965)), c - face * r * .22]
        m.tube(pts, [.019, .013], "#6a9a48", 5, 7, mat="sunflower")
        for j in range(7):
            t = .14 + .70 * j / 7
            b = Vector(sample([tuple(x) for x in pts], t))
            a, L = math.radians(turn + j * 137.5), .30 * (1.12 - .55 * t)
            o, e = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            root, tip = b + o * L * .30 + Z * L * .12, b + o * L * 1.22 - Z * L * .34
            mid = b + o * L * .66 + Z * L * .10
            for back in (0, 1):
                g = .78 if back else 1.0
                d = Z * (-.004 if back else 0)
                k = [m.vert(q + d, shade(col, g)) for q, col in ((b, "#5a9440"), (root + e * L * .26, "#5fa04a"), (root - e * L * .26, "#5fa04a"), (mid + e * L * .30 + Z * L * .05, "#74b456"), (mid - e * L * .30 + Z * L * .05, "#74b456"), (mid, "#549540"), (tip, "#86c25e"))]
                for q in ((0, 2, 5), (0, 5, 1), (1, 5, 3), (2, 4, 5), (3, 5, 6), (5, 4, 6)):
                    q = tuple(k[x] for x in q)
                    m.face(q[::-1] if back else q, "sunflower", True)
        sun_head_far(m, c, face, r)
        parts.append(m)
    save("sunflower_field", *parts)


def little_mirrors():
    """What people leave in the reeds when they come by. Nobody ever told them to."""
    parts = []

    def glass(m, pts, back="#8a6a48"):
        """pts: the rim, in the plane y = 0, looking towards -y."""
        mid = sum((Vector(p) for p in pts), Vector()) / len(pts)
        big = max((Vector(p) - mid).length for p in pts) * 2
        for o in (-1, 1):
            c = m.vert(mid + Y * o * .004, "#ffffff", uv=(.5, .5))
            ids = [m.vert(Vector(p) + Y * o * .003, "#dfeaff" if o < 0 else back, uv=(.5 + (p[0] - mid.x) / big, .5 + (p[2] - mid.z) / big)) for p in pts]
            for i in range(len(ids)):
                q = (c, ids[i], ids[(i + 1) % len(ids)])
                m.face(q if o < 0 else q[::-1], "mirror_glass" if o < 0 else "toon", False)

    def turned(src, name, tilt=(0, 0, 0), at=(0, 0, 0)):
        m = MB(name)
        m.add(src, xf(at, tilt))
        parts.append(m)
        return m
    oval = lambda a, b, n=26: [(math.cos(TAU * i / n) * a, 0, math.sin(TAU * i / n) * b) for i in range(n)]
    q = MB("q")                                            # somebody's shaving mirror, handle down in the sand
    rim = oval(.075, .075)
    glass(q, rim)
    q.tube([Vector(p) for p in rim + [rim[0]]], [.009, .009], "#a8663a", 8, 52, mat="wood")
    q.tube([(0, 0, -.078), (0, 0, -.14), (0, 0, -.27)], [.009, .013, .010], "#a8663a", 8, mat="wood")
    turned(q, "m1", (-14, 7, 0), (0, 0, .24))
    q = MB("q")                                            # an oval one on a ribbon, from a bent stick
    rim = oval(.058, .082)
    glass(q, rim)
    q.tube([Vector(p) for p in rim + [rim[0]]], [.008, .008], "#e2b04a", 8, 52, mat="gold")
    q.tube([(0, 0, .082), (.004, 0, .12), (0, 0, .165)], [(.009, .002), (.009, .002)], "#c9503c", 6)
    m = turned(q, "m2", (-4, 0, 9), (.17, 0, .50))
    m.tube([(-.02, .01, -.08), (0, 0, .30), (.02, 0, .60), (.08, 0, .70), (.15, 0, .69), (.175, 0, .655)], [.012, .006], "#7a5a3a", 7, mat="bark")
    for x in (-1, 1):
        m.tube([(.17, 0, .665), (.17 + x * .035, -.01, .685), (.17 + x * .05, -.012, .640)], [(.010, .002), (.008, .002)], "#c9503c", 6)
    q = MB("q")                                            # a square one with a blue frame, against a stone
    k = .062
    glass(q, [(-k, 0, -k), (k, 0, -k), (k, 0, k), (-k, 0, k)])
    for a in range(4):
        d = Matrix.Rotation(TAU * a / 4, 3, "Y")
        q.box(d @ Vector((0, 0, k + .008)), (k * 2 + .034, .016, .020) if a % 2 == 0 else (.020, .016, k * 2 + .034), ("#4f77b8", "#5a86c8")[a % 2], None, .004, mat="wood")
    m = turned(q, "m3", (-24, 0, 4), (0, -.04, .088))
    pebble(m, (.01, .055, .02), (.10, .065, .10), "#9a93a4", R)
    q = MB("q")                                            # a pocket mirror, open like a shell
    rim = oval(.046, .046, 20)
    glass(q, rim)
    q.tube([Vector(p) for p in rim + [rim[0]]], [.006, .006], "#d9d6e0", 7, 40, mat="gold")
    m = turned(q, "m4", (-18, 0, -8), (0, .01, .098))
    m.cyl((0, -.045, .040), .049, .010, "#d9d6e0", 20, mat="gold")
    pebble(m, (0, -.01, .0), (.13, .10, .044), "#a79fae", R)
    q = MB("q")                                            # a shard with a string round it
    glass(q, [(-.05, 0, -.045), (.012, 0, -.085), (.058, 0, -.01), (.03, 0, .07), (-.03, 0, .055)], "#6a6672")
    for a, b in (((-.05, -.006, .0), (.055, -.006, .012)), ((.055, .006, .012), (-.05, .006, .0))):
        q.tube([a, b], [.0035, .0035], "#efe4cc", 5)
    q.tube([(0, 0, .02), (.004, 0, .10), (0, 0, .20)], [.0025, .0025], "#efe4cc", 5)
    m = turned(q, "m5", (0, 0, -14), (0, -.01, .33))
    for a in (20, 145, 262):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
        m.tube([d * .17 - Z * .05, d * .03 + Z * .50, -d * .035 + Z * .62], [.007, .005], "#a8965a", 6, mat="bark")
    m.lathe([(.022, .515), (.026, .535), (.020, .555)], "#c9503c", 9)
    q = MB("q")                                            # and one that a child has made: a sun, more or less
    rim = oval(.050, .050, 22)
    glass(q, rim)
    q.tube([Vector(p) for p in rim + [rim[0]]], [.008, .008], "#f0b93e", 7, 44)
    for i in range(9):
        a = TAU * i / 9 + R.uniform(-.1, .1)
        d = Vector((math.cos(a), 0, math.sin(a)))
        q.blade([d * .054, d * R.uniform(.074, .082), d * R.uniform(.095, .118)], [.016, .012, .002], ("#f6cf62", "#e9862f")[i % 2], up=(0, -1, 0))
    m = turned(q, "m6", (-10, -9, 6), (0, -.012, .40))
    m.tube([(.03, 0, -.06), (.01, 0, .2), (-.01, .004, .44)], [.011, .008], "#c79a68", 7, mat="wood")
    save("little_mirrors", *parts)


def seed():
    m = MB("seed")
    s = Soft(.0022, .004)
    s.egg((0, 0, 0), (.0135, .0075, .024), "#3f342f")
    s.egg((0, 0, .012), (.008, .006, .018), "#3f342f")
    s.paint.append(lambda P, N, C: blend(C, "#efe4cc", ramp(np.abs(np.sin(P[:, 0] * 360)), .78, .92)))
    s.build(m, "toon")
    save("seed", m)


# ======================================================================= tools
def hoe():
    m = MB("hoe")
    beam(m, (0, 0, -.42), (0, 0, .82), .032, .032, PALEWOOD, r=R, ch=.3)
    m.lathe([(.021, .74), (.024, .80), (.020, .855)], "#6a6672", 10)
    m.tube([(0, 0, .83), (0, -.05, .862), (0, -.10, .85)], [.013, .011, .010], "#6a6672", 8)
    m.prism([(-.075, 0), (.075, 0), (.088, .15), (-.088, .15)], .012, "#8d8a96", lambda x, y, d: (x, -.095 - y * .42 - d * .9, .868 - y * .92 + d * .4), side="#c9c6d2")
    m.box((0, -.155, .738), (.172, .010, .016), "#d9d6e0", (24, 0, 0), .003)
    save("hoe", m)


def axe():
    m = MB("axe")
    beam(m, (0, 0, -.30), (0, 0, .50), .034, .044, PALEWOOD, r=R, ch=.3)
    m.prism([(-.045, -.05), (.03, -.04), (.13, -.095), (.155, 0), (.13, .095), (.03, .04), (-.045, .05)], .030, "#6a6672", lambda x, y, d: (d, -x, .45 + y))
    m.prism([(.105, -.085), (.135, -.105), (.172, -.01), (.172, .01), (.135, .105), (.105, .085)], .018, "#c9c6d2", lambda x, y, d: (d, -x, .45 + y))
    m.box((0, .012, .485), (.05, .075, .03), "#c9503c", bevel=.006)
    save("axe", m)


def sickle():
    m = MB("sickle")
    m.tube([(0, 0, -.07), (0, 0, 0), (0, 0, .07)], [.017, .015, .018], OAK, 10, mat="wood")
    m.lathe([(.019, .065), (.021, .085), (.014, .095)], "#e2b04a", 10)
    pts = [(0, 0, .09), (0, -.02, .15), (0, -.12, .235), (0, -.235, .215), (0, -.29, .12), (0, -.285, .055)]
    path = catmull(pts, 18)
    for i in range(18):
        a, b = path[i], path[i + 1]
        w0, w1 = (.022 * math.sin(math.pi * min(1, (k + 2.5) / 20.5)) ** .6 for k in (i, i + 1))
        t = (b - a).normalized()
        n = Vector((0, -t.z, t.y))
        for s in (-1, 1):
            quad(m, a + n * w0 + X * s * .004, b + n * w1 + X * s * .004, b - n * w1 + X * s * .0008, a - n * w0 + X * s * .0008, ["#8d8a96", "#8d8a96", "#e2e0ea", "#e2e0ea"], "toon", (s, 0, 0))
    save("sickle", m)


def watering_can():
    """Held by the top handle, spout forward."""
    m = MB("can")
    c = "#5f9aa0"
    m.lathe([(.098, -.30), (.105, -.29), (.102, -.12), (.090, -.105)], c, 20, c=(0, .02, 0))
    m.lathe([(.108, -.285), (.111, -.275), (.108, -.265)], "#e2b04a", 20, c=(0, .02, 0), cap0=False, cap1=False)
    m.lathe([(.107, -.145), (.110, -.135), (.105, -.125)], "#e2b04a", 20, c=(0, .02, 0), cap0=False, cap1=False)
    m.cyl((0, .02, -.108), .088, .004, "#3f6f86", 18, mat="toon_plain")
    m.tube([(0, -.07, -.24), (0, -.16, -.19), (0, -.27, -.085)], [.026, .018, .014], c, 10)
    m.lathe([(.014, 0), (.040, .030), (.044, .036), (.001, .042)], "#e2b04a", 14, c=(0, -.265, -.095), rot=(62, 0, 0))
    m.tube([(0, -.055, -.115), (0, -.045, -.03), (0, 0, .0), (0, .055, -.02), (0, .125, -.13), (0, .118, -.21)], [.010, .011, .013, .012, .010, .009], OAK, 9, 26, mat="wood")
    save("watering_can", m)


def hammer():
    m = MB("hammer")
    beam(m, (0, 0, -.14), (0, 0, .24), .028, .034, PALEWOOD, r=R, ch=.3)
    m.box((0, 0, .25), (.062, .072, .066), "#6a6672", bevel=.008)
    m.box((0, -.065, .25), (.072, .075, .072), "#8d8a96", bevel=.012)
    m.box((0, .06, .25), (.058, .055, .056), "#8d8a96", bevel=.012, taper=.9)
    save("hammer", m)


def broom():
    m = MB("broom")
    beam(m, (0, 0, -1.12), (0, 0, .42), .030, .030, PALEWOOD, r=R, ch=.3)
    for i in range(60):
        a, q = i * 2.399963, math.sqrt((i + .5) / 60)
        t = Vector((math.cos(a) * q * .125, math.sin(a) * q * .055, 0))
        m.blade([Vector((t.x * .24, t.y * .3, -1.0)), Vector((t.x * .75, t.y * .8, -1.18)), Vector((t.x, t.y, -1.40 + R.uniform(-.015, .015)))], [.006, .011, .007], shade("#d9b45c", R.uniform(.80, 1.12)), "toon_plain", up=(t.x + .01, t.y - .2, 0))
    for z in (-1.02, -1.09):
        m.lathe([(.036, z - .012), (.040, z), (.036, z + .012)], "#c9503c", 12)
    save("broom", m)


def basket_carry():
    m = basket(R, .20, .17)
    m.name = "basket"
    n = MB("basket")
    n.add(m, xf((0, 0, -.36)))
    arc = [(math.cos(a) * .205, 0, -.19 + math.sin(a) * .19) for a in np.linspace(0, math.pi, 9)]
    n.tube(arc, [.013, .013], "#a87a42", 8, 24, mat="wood")
    save("basket", n)


def hand_things():
    """What people have in their hands while they write, read, knit or carve."""
    m = MB("open_book")
    m.add(book("#a83f36", True, w=.150, h=.205))
    m.tube([(0, .100, .010), (.004, .110, .006), (.010, .128, -.006), (.012, .150, -.022)], [.0035, .003], "#e2b04a", 5, 6)
    save("open_book", m)
    m = MB("pencil")                                      # point down, the way a fist holds it
    m.tube([(0, 0, -.052), (0, 0, .092)], [.0052, .0052], "#d9a441", 6, mat="wood")
    m.tube([(0, 0, -.052), (0, 0, -.068)], [.0052, .0016], "#efd2a2", 6)
    m.tube([(0, 0, -.068), (0, 0, -.074)], [.0018, .0004], "#3a3140", 6)
    save("pencil", m)
    m = MB("needle")
    m.tube([(0, 0, -.085), (0, 0, .130), (0, 0, .150)], [.0036, .0034, .0006], "#c9a26a", 6, mat="wood")
    m.ball((0, 0, -.088), .0085, "#a83f36", 9, 6)
    save("needle", m)
    m = MB("knitting")                                    # hangs off the needles, lies down over the lap
    way = [(.010, 0), (-.012, -.022), (-.036, -.040), (-.078, -.050), (-.132, -.051), (-.186, -.052), (-.232, -.066), (-.254, -.106), (-.260, -.156)]
    rows, bands = 24, ("#c9503c", "#c9503c", "#e2b04a", "#c9503c", "#c9503c", "#f3e6c8")
    path = [Vector((0, y, z)) for y, z in way]
    pts = []
    for i in range(rows + 1):
        t = i / rows * (len(path) - 1)
        k = min(int(t), len(path) - 2)
        p0, p1, p2, p3 = path[max(k - 1, 0)], path[k], path[k + 1], path[min(k + 2, len(path) - 1)]
        f = t - k
        pts.append(.5 * ((2 * p1) + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3))
    for i in range(rows):                                 # every row a fat stitch, so that it reads as wool
        d = (pts[i + 1] - pts[i]).normalized()
        out = Vector((0, -d.z, d.y))
        for j in range(11):
            x0, x1 = lerp(-.075, .075, j / 11), lerp(-.075, .075, (j + 1) / 11)
            mid = (pts[i] + pts[i + 1]) * .5 + Vector(((x0 + x1) / 2, 0, 0)) + out * .004
            m.ball(mid, (.0084, .0096, .0052), bands[(i // 2) % 6], 6, 3, rot=Z.rotation_difference(out))
    save("knitting", m)
    m = MB("whittling")                                   # it's going to be something. It doesn't know yet
    s = Soft(.005, .012)
    s.egg((0, 0, .022), (.028, .044, .024), "#d3a267")
    s.egg((0, -.030, .040), (.019, .020, .018), "#d3a267")
    s.slab((.030, .012, .030), (.012, .05, .03), "#efd2a2", r=.004, op="-", k=.004)
    s.slab((-.004, .034, .052), (.05, .03, .012), "#efd2a2", r=.004, op="-", k=.004)
    s.build(m, "wood")
    save("whittling", m, scale=1.35)


def flask():
    """Stoneware, a cork on a string, and a strap that has been mended twice."""
    m = MB("flask")
    m.lathe([(.0, -.205), (.044, -.205), (.054, -.196), (.060, -.160), (.061, -.105), (.054, -.064), (.034, -.036), (.0215, -.020), (.0195, .010), (.0235, .020), (.0235, .030), (.017, .033), (.0, .033)],
            "#7f9fae", 22)
    m.lathe([(.0545, -.1965), (.0612, -.158), (.0622, -.140), (.0612, -.140)], "#5d7d90", 22)                 # where the glaze ran
    m.lathe([(.0, .030), (.0135, .030), (.0155, .052), (.0, .054)], "#c99b62", 10, mat="wood")
    m.tube([(0, -.0135, .050), (.004, -.026, .040), (.004, -.030, .018), (0, -.022, .004)], [.0022, .0022], "#e8dcc0", 5, 10)
    for z in (.004, -.002):
        ring = [(math.cos(TAU * i / 14) * .0215, math.sin(TAU * i / 14) * .0215, z) for i in range(15)]
        m.tube(ring, [.0026, .0026], "#e8dcc0", 5, 28)
    save("flask", m)


def ice_hole():
    """Where Sym went through: dark water, a broken edge, and some of the lid."""
    m = MB("ice_hole")
    r = random.Random(27)
    n = 30
    rim = []
    for i in range(n):
        a = TAU * i / n
        k = .80 + .13 * math.sin(a * 3 + 1) + .08 * math.sin(a * 7 + 2) + r.uniform(-.07, .07)
        rim.append((math.cos(a) * k, math.sin(a) * k * .88))
    heart = m.vert((0, 0, .012), "#1d4a60")
    a = [m.vert((x * .72, y * .72, .012), "#235a70") for x, y in rim]
    b = [m.vert((x, y, .012), "#3f8597") for x, y in rim]
    for i in range(n):
        j = (i + 1) % n
        m.face((heart, a[i], a[j]), "pool")
        m.face((a[i], b[i], b[j], a[j]), "pool")
    for i in range(n):                                    # the edge: thick, pale and blue underneath
        j = (i + 1) % n
        p, q = Vector((*rim[i], 0)), Vector((*rim[j], 0))
        up, out = .052, 1.0 + .10 + .05 * math.sin(i * 2.1)
        c = [m.vert(p * .99 + Z * .0, "#7fc3d8"), m.vert(q * .99 + Z * .0, "#7fc3d8"), m.vert(q + Z * up, "#e4f4fa"), m.vert(p + Z * up, "#e4f4fa"),
             m.vert(q * out + Z * .012, "#eef6fb"), m.vert(p * out + Z * .012, "#eef6fb")]
        m.face((c[1], c[0], c[3], c[2]), "toon")
        m.face((c[2], c[3], c[5], c[4]), "toon")

    def floe(x, y, z, size, tilt, turn, seed):
        q = random.Random(seed)
        k = q.randint(5, 7)
        pts = [Vector((math.cos(TAU * i / k + q.uniform(-.25, .25)) * size * q.uniform(.75, 1.1), math.sin(TAU * i / k + q.uniform(-.25, .25)) * size * q.uniform(.6, .95), 0)) for i in range(k)]
        M = Matrix.Translation((x, y, z)) @ euler(tilt[0], tilt[1], turn).to_4x4()
        t = [m.vert(M @ (p + Z * .028), "#eaf5fb") for p in pts]
        u = [m.vert(M @ (p * 1.04 - Z * .028), "#8accdd") for p in pts]
        s = [m.vert(M @ (p + Z * .028), "#bfe4ef") for p in pts]
        m.face(t, "toon")
        for i in range(k):
            j = (i + 1) % k
            m.face((u[i], u[j], s[j], s[i]), "toon")
    floe(-.46, .30, .018, .17, (6, -4), 20, 1)
    floe(.50, .16, .016, .14, (-5, 7), 70, 2)
    floe(.36, -.42, .020, .19, (4, 8), 140, 3)
    floe(-.38, -.40, .014, .11, (-6, 3), 200, 4)
    floe(-.02, .52, .016, .12, (5, 2), 260, 5)
    floe(-1.02, -.12, .085, .25, (11, 14), 35, 6)       # and three that were thrown out
    floe(.62, .92, .080, .22, (-15, 6), 110, 7)
    floe(1.10, -.40, .070, .16, (8, -16), 300, 8)
    save("ice_hole", m)


def small_tools():
    m = MB("chisel")
    m.tube([(0, 0, -.06), (0, 0, 0), (0, 0, .055)], [.013, .015, .011], OAK, 10, mat="wood")
    m.box((0, 0, .115), (.018, .006, .13), "#c9c6d2", bevel=.002, taper=.8)
    save("chisel", m)
    m = MB("spoon")
    beam(m, (0, 0, -.10), (0, 0, .24), .016, .012, PALEWOOD, r=R, ch=.3)
    m.ball((0, 0, .275), (.030, .010, .045), PALEWOOD, 12, 8, mat="wood")
    save("spoon", m)
    m = MB("staff")
    beam(m, (0, 0, -1.05), (0, 0, .38), .036, .036, "#a37a52", r=R, ch=.3, wob=.012, rings=6)
    m.tube([(0, 0, .36), (.05, 0, .47), (.02, 0, .56), (-.05, 0, .52), (-.02, 0, .45)], [.018, .016, .014, .012, .009], "#a37a52", 9, 20, mat="wood")
    save("staff", m)
    m = MB("hand_lantern")
    m.add(lantern(.20), xf((0, 0, -.14)))
    m.tube([(-.055, 0, -.06), (-.045, 0, -.01), (0, 0, .012), (.045, 0, -.01), (.055, 0, -.06), (.02, 0, -.10), (-.02, 0, -.10), (-.055, 0, -.06)], [.006, .006], "#4a4048", 7, 28)
    save("hand_lantern", m)


def mirror():
    """Hers. Gold, warm, and older than the word for mirror. Held by the rim at its sides."""
    m = MB("mirror")
    n = 40
    ring = [Vector((math.cos(TAU * i / n) * .118, 0, math.sin(TAU * i / n) * .118)) for i in range(n)]
    m.tube(ring + [ring[0]], [.014, .014], "#f0b93e", 10, n * 2, mat="gold")
    for i in range(16):
        a = TAU * i / 16
        d = Vector((math.cos(a), 0, math.sin(a)))
        L = .046 if i % 2 == 0 else .030
        m.blade([ring[0] * 0 + d * .124, d * (.124 + L * .55), d * (.124 + L)], [.011, .013, .001], "#f6cf62", "gold", up=(0, -1, 0), fold=.3)
    for o in (-1, 1):
        c = m.vert((0, o * .006, 0), "#ffffff", uv=(.5, .5))
        ids = [m.vert(Vector((math.cos(TAU * i / n) * .112, o * .004, math.sin(TAU * i / n) * .112)), "#dfeaff", uv=(.5 + math.cos(TAU * i / n) * .5, .5 + math.sin(TAU * i / n) * .5)) for i in range(n)]
        for i in range(n):
            f = (c, ids[i], ids[(i + 1) % n])
            m.face(f if o < 0 else f[::-1], "mirror_glass" if o < 0 else "gold", False)
    save("mirror", m)


# ============================================================ gifts and gleanings
def fruits():
    def pome(name, col, blush, r, pear):
        m = MB(name)
        s = Soft(r * .085, r * .5)
        if pear:
            s.egg((0, 0, -r * .15), (r, r, r * .98), col)
            s.egg((0, 0, r * .95), (r * .50, r * .50, r * .72), col)
        else:
            s.egg((0, 0, 0), (r, r, r * .90), col)
            s.warp = lambda q: r * .26 * np.exp(-(q[..., 0] ** 2 + q[..., 1] ** 2) / (r * .26) ** 2) - r * .02 * np.cos(np.arctan2(q[..., 1], q[..., 0]) * 5)
        s.paint.append(lambda P, N, C: blend(blend(C, blush, .85 * ramp(N[:, 0] * .8 - N[:, 1] * .4 + .5 * (fuzz(P, 1.6 / r, 3) - .5), .0, .55)), shade(col, 1.15), .35 * ramp(fuzz(P, 9 / r, 1), .72, .80)))
        s.build(m, "toon")
        top = r * (1.62 if pear else .70)
        m.tube([(0, 0, top - r * .1), (r * .05, 0, top + r * .25), (r * .16, 0, top + r * .48)], [r * .06, r * .05, r * .07], "#7a5a3a", 7)
        leaf(m, (r * .08, 0, top + r * .30), 30, r * .85, r * .22, "#6fae4c", 58, .7, LIME)
        save(name, m)
    pome("pear", "#d9cf5a", "#e89a4a", .052, True)
    pome("apple", "#d8382f", "#f0b04a", .050, False)


def forage():
    m = MB("acorn")
    for x, y, a in ((0, 0, 0), (.038, .012, 24)):
        q = MB("q")
        q.lathe([(.001, -.030), (.004, -.027), (.013, -.018), (.0165, 0), (.0155, .014)], "#b9803f", 12)
        q.lathe([(.0185, .008), (.0205, .014), (.016, .026), (.004, .031)], lambda p, i, j: shade("#7a5a3a", 1.15 if (i + j) % 2 else .9), 12)
        q.tube([(0, 0, .030), (.002, 0, .042)], [.0026, .003], "#6a4a30", 5)
        m.add(q, xf((x, y, 0), (a, a, 0)))
    save("acorn", m, scale=1.6)
    m = MB("pinecone")
    for i in range(46):
        t = i / 46
        a = i * 2.399963
        w = .026 * math.sin(math.pi * lerp(.18, .97, t)) ** .8
        d = Vector((math.cos(a), math.sin(a), 0))
        p = d * w * .6 + Z * lerp(-.045, .045, t)
        m.blade([p, p + d * .012 + Z * .004, p + d * .019 + Z * .012], [.006, .009, .003], ["#6a4a34", "#9a6f4c", "#c39a6c"], "toon_plain", up=Z)
    m.lathe([(.012, -.045), (.018, 0), (.004, .045)], "#5f4231", 9)
    save("pinecone", m, scale=1.3)
    for name, cap, spot in (("mushroom", "#c96a3a", None), ("mushrooms", "#b9583a", "#f6e6cc")):
        m = MB(name)
        for x, y, k, lean in (((0, 0, 1.0, 4),) if not spot else ((0, 0, 1.15, 5), (.075, .03, .8, -10), (-.06, .055, .62, 12), (.02, -.075, .5, -6))):
            q = MB("q")
            q.lathe([(.017, -.035), (.014, -.01), (.0125, .025), (.015, .04)], "#f3e6cf", 12)
            q.lathe([(.002, .030), (.030, .028), (.043, .030), (.042, .038), (.031, .056), (.015, .066), (.001, .069)], lambda p, i, j: "#e6d3b4" if i < 2 else cap, 16)
            if spot:
                for i in range(8):
                    a, r = i * 2.4, .010 + .026 * i / 8
                    q.ball((math.cos(a) * r, math.sin(a) * r, .067 - r * r * 17), (.005, .005, .002), spot, 6, 4)
            m.add(q, xf((x, y, .030 if spot else 0), (lean, lean * .6, 0), k * (1.5 if spot else 1.15)))
        save(name, m)
    m = MB("berries")
    for x, y, z, k in ((0, 0, 0, 1), (.036, .010, -.010, .92), (.012, -.036, -.012, .95)):
        for i in range(18):
            a, t = i * 2.399963, 1 - 2 * (i + .5) / 18
            w = math.sqrt(1 - t * t)
            m.ball(Vector((x, y, z)) + Vector((math.cos(a) * w * .015, math.sin(a) * w * .015, t * .017)) * k, .0068 * k, shade("#4a2a5e", R.uniform(.85, 1.25)), 7, 5)
        for i in range(5):
            leaf(m, (x, y, z + .017 * k), 72 * i, .016, .005, GREEN, 70, .6)
    save("berries", m, scale=1.5)
    m = MB("feather")
    q = catmull([(0, 0, -.10), (.006, 0, 0), (0, 0, .10), (-.018, 0, .16)], 12)
    m.tube([tuple(p) for p in q], [.0022, .0008], "#fbf3e6", 5, 12)
    for s in (-1, 1):
        m.blade([q[3] + X * s * .010, q[7] + X * s * .017, q[11] + X * s * .006], [.010, .017, .002], ["#a8c4dc", "#6f97c4", "#3f5f96"], "toon_plain", up=(0, -1, 0))
    save("feather", m)
    m = MB("stone")
    pebble(m, (0, 0, 0), (.062, .052, .042), STONE[2], random.Random(2), segs=11, rows=7)
    pebble(m, (.062, .03, -.014), (.036, .034, .028), STONE[1], random.Random(3), segs=10, rows=7)
    save("stone", m)
    m = MB("wood")
    for x, z, a in ((-.045, 0, 4), (.045, 0, -5), (0, .072, 2)):
        m.cyl(Vector((x, -.17, z)), .040, .34, "#7a5a44", 10, mat="bark", rot=(-90, 0, a))
        for y in (-.171, .166):
            m.cyl(Vector((x + math.sin(math.radians(-a)) * (y + .17), y, z)), .034, .005, "#e6c48f", 10, mat="wood", rot=(-90, 0, 0))
    m.lathe([(.098, -.012), (.102, 0), (.098, .012)], "#d9c08a", 14, c=(0, 0, .022), rot=(90, 0, 0), cap0=False, cap1=False)
    save("wood", m)
    m = MB("reeds")
    for i in range(13):
        a, q = i * 2.4, .020 * math.sqrt(i / 13)
        d = Vector((math.cos(a) * .10, math.sin(a) * .10, 1)).normalized()
        b = Vector((math.cos(a) * q, math.sin(a) * q, -.15))
        stem(m, [b, b + d * .17, b + d * R.uniform(.30, .36)], .005, .003, shade("#a9bf62", R.uniform(.85, 1.1)), "toon_plain", 5)
        if i % 3 == 0:
            e = b + d * .33
            m.tube([e, e + d * .05], [.010, .009], "#8a5a34", 7)
    m.lathe([(.026, -.013), (.030, 0), (.026, .013)], "#d9c08a", 10)
    save("reeds", m)
    m = MB("hay")
    for i in range(70):
        a, q = i * 2.399963, math.sqrt((i + .5) / 70)
        d = Vector((math.cos(a) * q, math.sin(a) * q, 0))
        m.blade([d * .062 - Z * .13, d * .040, d * .085 + Z * (.15 + R.uniform(-.02, .02))], [.004, .005, .003], shade("#e2bf68", R.uniform(.80, 1.12)), "toon_plain", up=d + Z * .01)
    m.lathe([(.040, -.012), (.045, 0), (.040, .012)], "#c9503c", 12)
    save("hay", m)
    m = MB("leaves")
    for k, (a, c, s) in enumerate(((-38, "#e0762c", 1.0), (30, "#c8402a", .92), (-4, "#f0b53a", 1.05))):
        d = Vector((math.sin(math.radians(a)), -.03 * k, math.cos(math.radians(a))))
        side = Vector((d.z, 0, -d.x))
        b = Vector((0, -.012 * k, -.06))
        stem(m, [b, b + d * .05], .0035, .003, "#8a4a2a", "toon_plain", 5)
        for o in (1, -1):
            mid = [m.vert(b + d * (.04 + .15 * t) * s + Vector((0, -.004 * o, 0)), shade(c, .80)) for t in (0, .33, .66, 1)]
            for sg in (-1, 1):
                edge = [m.vert(b + d * (.04 + .15 * t) * s + side * sg * w * s + Vector((0, -.004 * o - .006, 0)), shade(c, 1.08)) for t, w in ((.06, .030), (.22, .066), (.36, .046), (.52, .070), (.68, .038), (.84, .034))]
                ring = [mid[0], edge[0], edge[1], edge[2], mid[1]], [mid[1], edge[2], edge[3], edge[4], mid[2]], [mid[2], edge[4], edge[5], mid[3]]
                for f in ring:
                    m.face(f if (sg * o) > 0 else f[::-1], "toon_plain", True)
    save("leaves", m)
    m = MB("posy")
    cols = ("#f2b33a", "#e2604a", "#ffffff", "#7f98ec", "#d98ad0")
    for i in range(11):
        a, q = i * 2.399963, math.sqrt((i + .5) / 11)
        d = Vector((math.cos(a) * .42 * q, math.sin(a) * .42 * q, 1)).normalized()
        e = d * .21 * R.uniform(.88, 1.05)
        stem(m, [Vector((0, 0, -.10)) - d * .0, d * .04, e], .003, .0025, "#6fae4c", segs=5)
        bloom(m, e, (d + Vector((0, -.35, 0))).normalized(), .034, cols[i % 5], 7, "#f6d24e" if i % 5 != 0 else "#a8602c")
        leaf(m, d * .09, math.degrees(a) + 30, .075, .014, GREEN, 40, .4, LIME)
    m.lathe([(.013, -.018), (.018, 0), (.013, .018)], "#c9503c", 10)
    save("posy", m)
    m = MB("honey")
    m.lathe([(.036, -.045), (.046, -.036), (.048, .020), (.040, .036), (.038, .044)], "#f0a52a", 16)
    m.lathe([(.043, .040), (.046, .046), (.046, .058), (.036, .064)], "#e9dcc0", 14)
    m.lathe([(.042, .034), (.050, .040), (.042, .046)], "#c9503c", 14, cap0=False, cap1=False)
    m.box((0, -.0475, -.008), (.046, .004, .034), "#fbf2da", bevel=.002)
    save("honey", m)
    m = MB("crystal")
    crystal(m, (0, 0, -.05), .15, "#8fd8e8", random.Random(4), 4)
    save("crystal", m)
    m = MB("copper")
    egg(m, (0, 0, 0), (.055, .046, .042), "#8d8590", .008, warp=lambda q: .006 * np.sin(q[..., 0] * 70) * np.sin(q[..., 1] * 64 + 1) * np.sin(q[..., 2] * 75),
        paint=lambda P, N, C: blend(blend(C, "#d9793f", ramp(fuzz(P, 34, 2), .52, .58)), "#ffc08a", ramp(fuzz(P, 34, 2), .70, .76)))
    save("copper", m)
    m = MB("snowdrop_bulb")
    m.lathe([(.004, -.030), (.022, -.018), (.026, 0), (.014, .022), (.005, .038)], "#d9b98a", 12)
    for a in (0, 130, 250):
        leaf(m, (0, 0, .030), a, .045, .008, LIME, 14, .4)
    save("bulb", m)


def keepsakes():
    m = MB("bell")                                        # copper, for finding goats in fog
    c = "#dd8a4c"
    m.lathe([(.070, -.054), (.070, -.046), (.056, -.030), (.044, .010), (.040, .045), (.030, .066), (.010, .070)], lambda p, i, j: shade(c, 1.12 if i in (0, 1) else 1.0), 22, mat="gold", cap0=False)
    m.lathe([(.001, .0), (.040, -.020), (.062, -.052)], "#8a4a34", 22, mat="toon_plain", cap0=False, cap1=False)
    m.lathe([(.0465, .006), (.0495, .010), (.0465, .014)], "#f6c48a", 22, cap0=False, cap1=False, mat="gold")
    m.ball((.012, -.004, -.062), .016, "#8a5a3a", 10, 7)
    ring = [Vector((math.cos(a) * .024, 0, .092 + math.sin(a) * .026)) for a in np.linspace(-1.3, math.pi + 1.3, 12)]
    m.tube(ring, [.008, .008], "#8a4a34", 8, 22)
    m.tube([(-.004, -.026, .078), (.014, -.040, .055), (.008, -.052, .022)], [.008, .006], "#c9503c", 7)
    m.tube([(.004, -.026, .078), (-.022, -.036, .060), (-.034, -.048, .034)], [.008, .006], "#c9503c", 7)
    save("bell", m)
    m = MB("scarf")                                       # folded over once, fringe showing
    for k, (z, w) in enumerate(((0, .125), (.030, .118))):
        for i in range(10):
            x0, x1 = lerp(-w, w, i / 10), lerp(-w, w, (i + 1) / 10)
            m.box(((x0 + x1) / 2, 0, z), ((x1 - x0) + .002, .15 - .008 * k, .030), ("#3f7f74", "#3f7f74", "#e2b04a", "#3f7f74", "#f3e6c8")[i % 5], bevel=.011)
    for i in range(14):
        x = lerp(-.115, .115, i / 13)
        m.tube([(x, -.072, .0), (x + R.uniform(-.004, .004), -.090, -.006), (x + R.uniform(-.008, .008), -.112, -.013)], [.0036, .003], "#f3e6c8", 5, 4)
    save("scarf", m)
    m = MB("carved_fox")                                  # father's; sits, looks back at you
    s = Soft(.0042, .018)
    c = "#c08a52"
    s.egg((0, .010, .038), (.028, .036, .034), c)
    s.egg((0, -.010, .062), (.020, .020, .032), c)
    s.egg((0, -.022, .100), (.0215, .020, .018), c)
    s.limb([(0, -.034, .098), (0, -.050, .093), (0, -.058, .091)], [.012, .008, .005], c)
    s.both("limb", [(.011, -.018, .112), (.0145, -.016, .128), (.017, -.015, .142)], [.008, .006, .0015], c)
    s.both("limb", [(.010, -.028, .050), (.011, -.034, .022), (.012, -.038, .006)], [.009, .0075, .008], c)
    s.both("egg", (.020, .010, .016), (.013, .022, .015), c)
    s.limb([(.004, .040, .020), (.032, .042, .018), (.044, .010, .018), (.036, -.024, .020)], [.012, .016, .016, .004], c)
    def carved(P, N, C):
        C = blend(C, "#a06d38", .35 * ramp(fuzz(P, 90, 4), .55, .75))
        chest = np.clip(1 - np.hypot(P[:, 0] / .020, (P[:, 2] - .058) / .030), 0, 1) * (P[:, 1] < -.012)
        C = blend(C, "#efd2a2", ramp(chest, .0, .25))
        C = blend(C, "#efd2a2", ramp(P[:, 2], .0985, .0945) * (P[:, 1] < -.026) * (P[:, 2] > .078))          # cheeks and muzzle
        C = blend(C, "#efd2a2", spots(P, [(.036, -.024, .020)], .017, .5))                                    # tip of the tail
        C = blend(C, "#7a4a24", spots(P, [(.017, -.013, .143), (-.017, -.013, .143)], .010, .4))
        C = blend(C, "#7a4a24", ramp(.012 - P[:, 2], 0, .004) * (P[:, 1] < -.022))
        return blend(C, "#3f2618", np.maximum(spots(P, [(.0118, -.0400, .1045), (-.0118, -.0400, .1045)], .0042), spots(P, [(0, -.0625, .0925)], .0058)))
    s.paint.append(carved)
    s.build(m, "wood")
    save("carved_fox", m, scale=1.25)
    for name, col, open_ in (("songbook", "#a83f36", False), ("book_blue", "#3f5f96", False)):
        m = MB(name)
        m.add(book(col, open_), xf((0, 0, -.02)))
        m.box((.02, -.02, .0265), (.075, .10, .002), "#e2b04a", bevel=.0008)
        m.box((.02, -.02, .0275), (.063, .088, .002), col, bevel=.0008)
        save(name, m)
    m = MB("loaf")
    m.add(loaf(random.Random(3), .24, .12))
    save("loaf", m)
    m = MB("bowl")
    m.add(bowl())
    save("bowl", m)
    m = MB("cup")
    m.add(cup("#e9e2d2", "#8a2f4a"))
    save("cup", m)
    m = MB("yarn")
    m.add(yarn("#c9503c", random.Random(5)), xf(scale=.62))
    save("yarn", m)
    m = MB("list")                                        # everything he has guessed, crossed out
    s0 = R.getstate()
    n = 9
    for i in range(n):                                   # it has been folded, and it has been slept on
        y0, y1 = lerp(-.12, .12, i / n), lerp(-.12, .12, (i + 1) / n)
        z0, z1 = (.010 * math.sin(y * 26 + .6) + .006 for y in (y0, y1))
        for up in (Z, -Z):
            quad(m, (-.082, y0, z0), (.082, y0, z0 + .004), (.082, y1, z1 + .004), (-.082, y1, z1), "#f3ead2", "toon_plain", up)
        if i < 8:
            y = (y0 + y1) / 2
            w = (.060, .044, .070, .052, .064, .040, .058, .034)[i]
            z = (z0 + z1) / 2 + .002 * (1 + (w - .07) / .16)
            m.box((-.060 + w / 2, y, z + .0022), (w, .0065, .0012), "#6d6472", (0, -1.4, 0), 0, mat="toon_plain")
            m.box((-.060 + w / 2, y + .001, z + .0036), (w + .022, .0026, .0012), "#b8453a", (0, -1.4, R.uniform(-5, 5)), 0, mat="toon_plain")
    save("list", m)
    R.setstate(s0)
    m = MB("letter")
    m.box((0, 0, 0), (.15, .10, .004), "#fbf2da", bevel=.0015)
    for s in (-1, 1):
        quad(m, (s * .075, -.05, .0026), (0, .004, .0026), (0, .006, .0026), (s * .075, -.047, .0026), "#c9b68a", "toon_plain", Z)
    m.cyl((0, .0, .002), .013, .004, "#c9503c", 12, bevel=.0015)
    save("letter", m)
    m = MB("coins")
    for i, (x, y, z) in enumerate(((0, 0, 0), (.004, .002, .006), (-.002, .003, .012), (.034, .010, 0), (.030, .014, .006), (-.018, -.034, 0))):
        m.cyl((x, y, z), .018, .0055, "#e9b43e", 18, bevel=.0014)
        m.cyl((x, y, z + .0045), .011, .0016, "#f8d878", 14)
    save("coins", m, scale=1.25)
    for name, col in (("tea", "#c98a3a"), ("salve", "#8fb56a"), ("tonic", "#7a9ad8"), ("syrup", "#b8486a")):
        m = MB(name)
        if name == "salve":
            m.lathe([(.034, -.022), (.042, -.016), (.043, .010), (.040, .016)], "#e9e2d2", 16)
            m.lathe([(.043, .012), (.0445, .016), (.0445, .028), (.040, .033)], PALEWOOD, 16, mat="wood")
            m.cyl((0, 0, .032), .024, .003, col, 14)
        else:
            m.lathe([(.022, -.055), (.034, -.048), (.036, .000), (.030, .022), (.012, .036), (.012, .056)], col, 14)
            m.lathe([(.015, .050), (.015, .056), (.012, .058)], "#e9dcc0", 10)
            m.cyl((0, 0, .055), .0105, .018, "#b98a5a", 9, mat="wood")
            m.box((0, -.0355, -.020), (.034, .003, .030), "#fbf2da", bevel=.0012)
        save(name, m)
    m = MB("packet")
    m.box((0, 0, 0), (.085, .014, .115), "#f3e6c8", bevel=.005, taper=.96)
    m.box((0, 0, .050), (.082, .017, .016), "#c9a36a", bevel=.003)
    m.box((0, -.0078, -.006), (.060, .002, .060), "#ffffff", bevel=.0008)
    save("packet", m)


# ==================================================== homes for wild neighbours
def placeables():
    r = random.Random(12)
    m = MB("leaf_pile")
    s = Soft(.05, .2)
    s.egg((0, 0, .02), (.62, .55, .30), "#a8602c")
    s.build(m, "toon_plain")
    for i in range(330):
        a, t = i * 2.399963, math.sqrt((i + .5) / 330)
        p = Vector((math.cos(a) * t * .74, math.sin(a) * t * .66, .02 + .31 * math.sqrt(max(0, 1 - (t * .98) ** 2))))
        n = Vector((p.x, p.y, p.z * 1.6 + .1)).normalized()
        d = n.orthogonal().normalized()
        d = (d * math.cos(i) + n.cross(d) * math.sin(i) + n * .30).normalized()
        L = r.uniform(.075, .125)
        m.blade([p, p + d * L * .5 + n * .012, p + d * L], [L * .14, L * .30, .001], shade(r.choice(("#d9622c", "#e8a02c", "#b8402a", "#c98a3a", "#f0b93e")), r.uniform(.85, 1.1)), "toon_plain", up=n, fold=.2)
    save("leaf_pile", m)

    m = MB("nest_box")                                    # for Tax
    beam(m, (0, .02, -.1), (0, .02, 1.45), .09, .09, OAK, r=r)
    m.box((0, 0, 1.62), (.32, .30, .40), PALEWOOD, bevel=.012, mat="wood")
    m.cyl((0, -.158, 1.63), .062, .016, "#4a3326", 16, rot=(90, 0, 0), mat="toon_plain")
    m.lathe([(.062, 0), (.078, .004), (.078, .014), (.062, .018)], OAK, 16, c=(0, -.150, 1.63), rot=(90, 0, 0), cap0=False, cap1=False, mat="wood")
    beam(m, (0, -.14, 1.50), (0, -.27, 1.50), .024, .024, OAK, r=r, rings=1)
    for sx in (-1, 1):
        beam(m, (sx * .01, -.24, 1.95), (sx * .01, .22, 1.95), .02, .02, "#b85a3a", r=r, rings=1)
        for k in range(3):
            m.box((sx * (.045 + k * .075), -.01, 1.925 - k * .055), (.105, .46, .022), shade("#c8683f", r.uniform(.88, 1.08)), (0, sx * 37, 0), .006, mat="toon")
    for a in range(5):
        m.ball((-.09 + a * .045, -.19, 1.435), .018, "#b9803f", 8, 6)
    beam(m, (-.14, -.20, 1.41), (.14, -.20, 1.41), .09, .02, OAK, r=r, rings=1)
    save("nest_box", m)

    m = MB("sett")                                        # Uncle's front door
    s = Soft(.055, .25)
    s.egg((0, .15, .0), (.95, .85, .52), "#8d6a48")
    s.egg((.35, .35, .0), (.6, .6, .40), "#8d6a48")
    s.limb([(0, -1.0, .10), (0, -.35, .16), (0, .3, .02)], [.30, .28, .25], "#3a2a22", op="-", k=.08)
    s.warp = lambda q: .022 * np.sin(q[..., 0] * 9) * np.sin(q[..., 1] * 8) * np.sin(q[..., 2] * 10)
    s.paint.append(lambda P, N, C: blend(blend(blend(C, "#a88258", .6 * ramp(fuzz(P, 5, 2), .5, .7)), "#7f9f4e", ramp(N[:, 2] + .5 * (fuzz(P, 3, 7) - .5), .62, .78) * (P[:, 2] > .22)), "#2c201c", ramp(P[:, 1], -.45, -.1) * (np.abs(P[:, 0]) < .29) * (P[:, 2] < .42) * (N[:, 1] > -.95)))
    s.build(m, "toon")
    m.f = [f for f in m.f if m.v[f[0][0]].z > -.12]
    for a in np.linspace(.15, math.pi - .15, 7):
        pebble(m, (math.cos(a) * .36, -.60 - .04 * math.sin(a), .06 + math.sin(a) * .34), (.11, .09, .09), r.choice(STONE), r)
    m.box((.42, -.72, .06), (.32, .20, .035), "#c9503c", (0, 0, 12), .012, mat="toon")
    save("sett", m)

    m = MB("river_slide")                                 # Rumor does not call it a slide
    for i in range(7):
        t = i / 6
        beam(m, (-.30, .75 - t * 1.5, .62 * (1 - t) ** 1.5 + .05), (.30, .75 - t * 1.5, .62 * (1 - t) ** 1.5 + .05), .28, .05, shade("#a98d6d", r.uniform(.9, 1.08)), r=r)
    for x in (-.33, .33):
        pts = [Vector((x, .85 - t * 1.75, .62 * (1 - min(1, t)) ** 1.5 + .13)) for t in np.linspace(0, 1, 7)]
        for a, b in zip(pts, pts[1:]):
            beam(m, a, b + (b - a) * .05, .09, .09, "#8d7458", r=r, rings=1)
        post = Vector((x, .70, 0))
        beam(m, post - Z * .1, post + Z * .72, .09, .09, "#8d7458", r=r)
    for i in range(6):
        pebble(m, (r.uniform(-.55, .55), r.uniform(-1.05, -.85), .03), (.13, .11, .06), r.choice(STONE), r)
    save("river_slide", m)

    m = MB("river_stones")
    for i in range(7):
        a, q = i * 2.4, .36 * math.sqrt(i / 7)
        pebble(m, (math.cos(a) * q, math.sin(a) * q, .03), (r.uniform(.10, .19), r.uniform(.09, .15), r.uniform(.05, .10)), r.choice(("#8fa0ac", "#a9b4b8", "#7f8f9c", "#b9b4aa")), r, segs=11, rows=7)
    save("river_stones", m)

    m = MB("owl_house")                                   # a hollow with an office feeling
    m.lathe([(.17, -.1), (.13, .15), (.11, .9), (.12, 1.7), (.10, 1.75)], "#6f5641", 11, mat="bark")
    m.lathe([(.12, 1.62), (.22, 1.70), (.26, 1.95), (.25, 2.25), (.19, 2.36)], "#7a5f48", 14, mat="bark")
    m.cyl((0, -.235, 2.05), .105, .03, "#2c211c", 18, rot=(90, 0, 0), mat="toon_plain")
    m.lathe([(.105, 0), (.125, .005), (.125, .025), (.105, .03)], "#a98058", 18, c=(0, -.225, 2.05), rot=(90, 0, 0), cap0=False, cap1=False, mat="wood")
    for k in range(4):
        n = 14 - k * 3
        for i in range(n):
            a = TAU * (i + .5 * (k % 2)) / n
            q = .30 - k * .085
            m.box((math.cos(a) * q, math.sin(a) * q, 2.38 + k * .085), (.15, .15, .022), shade("#5d6a86", r.uniform(.85, 1.12)), (0, 0, math.degrees(a)), .006, shear=(0, 0), mat="toon")
    m.lathe([(.36, 2.33), (.02, 2.72)], "#4a5570", 14)
    beam(m, (-.02, -.26, 1.88), (.34, -.30, 1.88), .05, .05, "#8a6a4c", r=r)
    beam(m, (-.30, -.24, 1.84), (.06, -.27, 1.86), .05, .05, "#8a6a4c", r=r)
    save("owl_house", m)

    m = MB("fox_den")                                     # roots, a gap, two reasons to look inside
    s = Soft(.05, .10)
    s.limb([(0, .15, .1), (0, .12, .55), (.05, .10, .95)], [.52, .40, .36], "#6f5641")
    for a, L in ((-150, 1.0), (-28, 1.05), (30, .85), (100, .8), (160, .95), (-95, .0)):
        if L:
            d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
            s.limb([d * .22 + Z * .42, d * L * .6 + Z * .20, d * L + Z * -.05], [.20, .13, .05], "#6f5641")
    s.limb([(0, -1.0, .10), (0, -.3, .20), (0, .15, .15)], [.27, .25, .22], "#2c211c", op="-", k=.06)
    s.warp = lambda q: .020 * np.sin(np.arctan2(q[..., 1] - .1, q[..., 0]) * 13 + q[..., 2] * 4)
    s.paint.append(lambda P, N, C: blend(blend(blend(C, "#8a6c50", .6 * ramp(np.sin(np.arctan2(P[:, 1] - .1, P[:, 0]) * 13 + P[:, 2] * 4), .1, .8)), "#7f9f4e", ramp(N[:, 2] + .5 * (fuzz(P, 4, 3) - .5), .45, .65) * (P[:, 2] < .7)), "#2a1d1c", (np.abs(P[:, 0]) < .24) * (P[:, 2] < .42) * ramp(P[:, 1], -.42, -.1) * (P[:, 1] < .2)))
    s.build(m, "bark")
    m.f = [f for f in m.f if m.v[f[0][0]].z > -.08]
    m.cyl((.05, .10, .93), .355, .025, "#dcb27a", 16, mat="wood")
    for q in (.10, .19, .27):
        m.lathe([(q, .957), (q + .014, .960), (q + .028, .957)], "#b98a54", 18, c=(.05, .10, 0), cap0=False, cap1=False, mat="toon_plain")
    save("fox_den", m)

    m = MB("clover")                                      # Soon says it is a restaurant
    for i in range(64):
        a, q = i * 2.399963, .46 * math.sqrt((i + .5) / 64)
        b = Vector((math.cos(a) * q, math.sin(a) * q, 0))
        h = r.uniform(.07, .15) * (1.2 - .5 * q / .46)
        e = b + Vector((r.uniform(-.03, .03), r.uniform(-.03, .03), h))
        stem(m, [b, b.lerp(e, .5), e], .003, .0025, "#86b45c", segs=4)
        if i % 9 == 4:
            for k in range(10):
                d = Vector((math.cos(k * 2.4) * .7, math.sin(k * 2.4) * .7, .5 + .5 * (k % 2))).normalized()
                m.ball(e + Z * .02 + d * .013, .010, shade("#f0b0cc", r.uniform(.92, 1.1)), 6, 4, mat="crop")
        else:
            for k in range(3):
                leaf(m, e, 120 * k + i * 40, .040, .019, r.choice(("#5fae52", "#6fbd58", "#4f9f4c")), 72, .1, "#b8e08a", shape=(.4, .95, 1.1, 1, .45), fold=.18)
    save("clover", m)

    m = MB("pond")                                        # a theatre with one seat
    for i in range(15):
        a = TAU * i / 15
        q = MB("q")
        pebble(q, (0, 0, .04), (.17, .12, .08), r.choice(STONE), r)
        m.add(q, xf((math.cos(a) * .82, math.sin(a) * .70, 0), (0, 0, math.degrees(a) + 90)))
    rim = [Vector((math.cos(TAU * i / 26) * .76, math.sin(TAU * i / 26) * .64, .045)) for i in range(26)]
    m.fan(rim, "#5fb0b8", mat="pool")
    for x, y, q in ((.25, .22, .15), (-.30, -.10, .13), (.05, -.32, .11)):
        ids = [Vector((x + math.cos(a) * q, y + math.sin(a) * q, .056)) for a in np.linspace(.35, TAU - .05, 14)]
        c = m.vert((x, y, .054), "#5a9a4c")
        v = [m.vert(p, "#74b85a") for p in ids]
        for i in range(13):
            m.face((c, v[i], v[i + 1]), "toon_plain", False)
    pebble(m, (-.10, .34, .07), (.20, .16, .09), STONE[2], r)
    for i in range(9):
        p = Vector((.55 + r.uniform(-.12, .12), .40 + r.uniform(-.1, .1), 0))
        leaf(m, p, r.uniform(0, 360), r.uniform(.5, .8), .014, "#86b45c", 7, .3, "#b5cf72", shape=(.9, 1, .8, .5, 0))
    save("pond", m)

    m = MB("flat_stone")                                  # Hurry's terrace
    s = Soft(.035, .03)
    s.slab((0, 0, .07), (.62, .46, .085), "#b4aca2", r=.06)
    s.slab((.30, .28, .15), (.30, .24, .055), "#a39c98", rot=(0, 0, 20), r=.045)
    s.warp = lambda q: .020 * np.sin(q[..., 0] * 5 + 1) * np.cos(q[..., 1] * 6) + .012 * np.sin(q[..., 0] * 13) * np.sin(q[..., 1] * 11)
    s.paint.append(lambda P, N, C: blend(blend(C, "#cfc6b8", .7 * ramp(N[:, 2], .6, .95)), "#8fa868", ramp(fuzz(P, 5, 3), .62, .70) * .8 * (N[:, 2] > .2)))
    s.build(m, "toon")
    save("flat_stone", m)

    m = MB("duck_house")                                  # flies a flag
    m.box((0, 0, .14), (.86, 1.05, .06), PALEWOOD, bevel=.01, mat="wood")
    for x in (-.36, .36):
        for y in (-.44, .44):
            beam(m, (x, y, -.15), (x, y, .13), .07, .07, OAK, r=r, rings=1)
    m.box((0, .10, .40), (.70, .72, .48), "#5f8fb0", bevel=.012, mat="toon")
    for k in range(4):
        m.box((0, .10, .22 + k * .12), (.72, .74, .012), "#4a7898", bevel=.003, mat="toon_plain")
    m.prism([(-.13, .0), (.13, .0), (.13, .20), (.09, .285), (0, .32), (-.09, .285), (-.13, .20)], .02, "#20304a", lambda x, y, d: (x, -.262 - d, .17 + y), mat="toon_plain")
    for sx in (-1, 1):
        for k in range(4):
            m.box((sx * (.055 + k * .105), .08, .905 - k * .088), (.15, .90, .026), shade("#e9dcc0", r.uniform(.88, 1.04)), (0, sx * 40, 0), .006, mat="toon")
    for y in (-.26, .455):
        m.prism([(-.35, 0), (.35, 0), (0, .29)], .02, "#5f8fb0", lambda x, z, d, y=y: (x, y - d, .635 + z))
    beam(m, (0, -.55, .15), (0, -.95, .0), .34, .035, PALEWOOD, r=r)
    beam(m, (.30, .40, .8), (.30, .40, 1.42), .022, .022, PALEWOOD, r=r, rings=1)
    for o in (1, -1):
        q = [Vector((.31, .40 + .002 * o, 1.40)), Vector((.31, .40 + .002 * o, 1.20)), Vector((.60, .40 + .002 * o, 1.30))]
        m.face([m.vert(p, "#c9503c") for p in (q if o < 0 else q[::-1])], "toon", False)
    save("duck_house", m)

    m = MB("skep")                                        # The Committee meets here
    beam(m, (-.36, 0, .52), (.36, 0, .52), .70, .05, PALEWOOD, r=r)
    for x in (-.27, .27):
        for y in (-.24, .24):
            beam(m, (x, y, -.08), (x, y, .50), .06, .06, OAK, r=r, rings=1)
    for i in range(11):
        t = i / 11
        q = .27 * math.sqrt(max(0, 1 - (t * .97) ** 2.3)) + .012
        m.rings([[Vector((math.cos(TAU * j / 22) * (q + dx), math.sin(TAU * j / 22) * (q + dx), .565 + t * .46 + dz)) for j in range(22)] for dx, dz in ((-.02, -.022), (.012, -.012), (.018, .004), (.006, .020), (-.02, .026))], shade("#dcb055", 1.06 if i % 2 else .92), "wood", False, False)
    m.ball((0, 0, 1.03), (.045, .045, .03), "#c99a48", 10, 6)
    m.cyl((0, -.262, .625), .045, .03, "#3a2a1c", 14, rot=(90, 0, 0), mat="toon_plain")
    save("skep", m)

    m = MB("flower_patch")
    cols = ("#f2b33a", "#e2604a", "#ffffff", "#7f98ec", "#d98ad0")
    R.seed(77)
    for i in range(30):
        a, q = i * 2.399963, .44 * math.sqrt((i + .5) / 30)
        b = Vector((math.cos(a) * q, math.sin(a) * q, 0))
        e = b + Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), R.uniform(.20, .38)))
        stem(m, [b, b.lerp(e, .5) + X * .01, e], .004, .003, "#6fae4c", segs=5)
        for k in range(3):
            leaf(m, b.lerp(e, .12 + .22 * k), i * 70 + k * 140, .12, .016, GREEN, 48, .6, LIME)
        bloom(m, e, (R.uniform(-.4, .4), R.uniform(-.6, .2), 1), R.uniform(.034, .050), cols[(i * 7) % 5], 7, "#f6d24e" if (i * 7) % 5 else "#a8602c")
    save("flower_patch", m)

    m = MB("tall_grass")
    for i in range(70):
        a, q = i * 2.399963, .40 * math.sqrt((i + .5) / 70)
        leaf(m, (math.cos(a) * q, math.sin(a) * q, -.01), math.degrees(a) + R.uniform(-40, 40), R.uniform(.45, .80), .013, R.choice(("#86c052", "#6fae4c", "#a4cf5e")), R.uniform(4, 20), .7, "#cfe88a", shape=(.9, 1, .8, .5, 0), fold=.5)
        if i % 6 == 0:
            e = Vector((math.cos(a) * q * 1.3, math.sin(a) * q * 1.3, .78))
            stem(m, [(math.cos(a) * q, math.sin(a) * q, 0), e], .003, .002, "#a8b86a", segs=4)
            for k in range(6):
                m.ball(e - Z * k * .016 + Vector((.006 * (-1) ** k, 0, 0)), (.007, .007, .012), "#d9c878", 5, 4, mat="crop")
    save("tall_grass", m)

    m = MB("feed_bowl")
    m.add(bowl(rad=.20, h=.11), xf((0, 0, 0)))
    for i in range(34):
        a, q = i * 2.4, .155 * math.sqrt(i / 34)
        m.ball((math.cos(a) * q, math.sin(a) * q, .075 + r.uniform(0, .018)), .020, r.choice(("#b9803f", "#d9a45c", "#8a5a34", "#c9503c")), 7, 5)
    save("feed_bowl", m)

    m = MB("path_stones")
    for i in range(5):
        pebble(m, ((i % 2) * .42 - .20 + r.uniform(-.03, .03), -.36 + i * .18, .01), (.21, .155, .045), r.choice(STONE), r, segs=9, rows=5)
    save("path_stones", m)

    m = MB("garden_lantern")
    m.lathe([(.16, 0), (.17, .05), (.09, .10), (.07, .42), (.13, .47), (.15, .52)], STONE[2], 12)
    m.lathe([(.095, .53), (.095, .72)], "#ffdf94", 6, mat="lamp")
    for i in range(6):
        a = TAU * i / 6
        beam(m, (math.cos(a) * .105, math.sin(a) * .105, .52), (math.cos(a) * .105, math.sin(a) * .105, .73), .026, .026, STONE[1], mat="toon", r=r, rings=1)
    m.lathe([(.20, .72), (.21, .75), (.08, .86), (.03, .90), (.035, .94), (.001, .97)], STONE[2], 12)
    save("garden_lantern", m)

    m = MB("scarecrow")                                   # wears one of father's hats; scares nobody
    beam(m, (0, 0, -.15), (0, 0, 1.55), .055, .055, OAK, r=r)
    beam(m, (-.62, 0, 1.18), (.62, 0, 1.18), .045, .045, OAK, r=r)
    s = Soft(.022, .05)
    s.limb([(0, 0, .70), (0, 0, .95), (0, 0, 1.20)], [.17, .15, .16], "#4f8a86")
    s.both("limb", [(.10, 0, 1.18), (.34, 0, 1.17), (.54, 0, 1.12)], [.085, .07, .085], "#4f8a86")
    s.egg((0, -.01, 1.46), (.135, .13, .145), "#e6cf9a")
    s.warp = lambda q: .008 * np.sin(q[..., 0] * 30) * np.sin(q[..., 2] * 26)
    s.paint.append(lambda P, N, C: blend(blend(C, "#3f342f", np.maximum(spots(P, [(.048, -.13, 1.485), (-.048, -.13, 1.485)], .016), (np.abs(P[:, 2] - 1.415 - .9 * P[:, 0] ** 2 * 6) < .0065) * (np.abs(P[:, 0]) < .055) * (P[:, 1] < -.08))), "#d9643c", .9 * spots(P, [(.12, -.12, .92)], .05, .1)))
    s.build(m, "toon")
    m.lathe([(.27, 1.545), (.28, 1.555), (.15, 1.575), (.135, 1.66), (.10, 1.73), (.001, 1.75)], "#d9b45c", 18)
    m.lathe([(.152, 1.575), (.150, 1.60), (.144, 1.62)], "#c9503c", 18, cap0=False, cap1=False)
    for x in (-.60, .60):
        for i in range(12):
            a = i * 2.4
            m.blade([(x, 0, 1.13), (x + math.copysign(.07, x), math.cos(a) * .03, 1.10 + math.sin(a) * .03), (x + math.copysign(.15, x), math.cos(a) * .07, 1.06 + math.sin(a) * .07)], [.006, .008, .002], "#dcb765", "toon_plain", up=(0, -1, .2))
    save("scarecrow", m)

    m = MB("sapling")
    stem(m, [(0, 0, -.03), (.015, 0, .35), (0, .01, .75)], .017, .009, "#7a5a44", "bark", 8)
    for i in range(26):
        t = .35 + .65 * i / 26
        a = i * 137.5
        p = Vector((0, 0, .75 * t))
        q = p + Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), .5)) * .12 * (1.3 - t)
        stem(m, [p, q], .004, .003, "#7a5a44", "bark", 4)
        for s in (-35, 35):
            leaf(m, q, a + s, .10, .028, r.choice((GREEN, "#7fbf52")), 62, .5, LIME)
    save("sapling", m)


def debris():
    """What seven years without her did to the garden."""
    m = MB("weeds")
    R.seed(15)
    for i in range(30):
        a, q = i * 2.399963, .30 * math.sqrt((i + .5) / 30)
        leaf(m, (math.cos(a) * q, math.sin(a) * q, 0), R.uniform(0, 360), R.uniform(.25, .52), .020, R.choice(("#8a9a4a", "#a8a052", "#7a8f48")), R.uniform(8, 40), .9, "#c9c072", shape=(.7, 1, .9, .5, 0), fold=.4, mat="weed")
    for i in range(4):
        a = i * 1.7
        e = Vector((math.cos(a) * .16, math.sin(a) * .16, .42 + .05 * i))
        stem(m, [(math.cos(a) * .08, math.sin(a) * .08, 0), e], .005, .003, "#8a8a52", "weed", 5)
        m.ball(e, .034, "#e9e2d2" if i % 2 else "#b08ac4", 9, 6, mat="weed")
    save("weeds", m)
    m = MB("rubble")
    r = random.Random(4)
    for x, y, k in ((0, 0, 1.0), (.26, .10, .62), (-.20, .16, .55), (.06, -.26, .45)):
        pebble(m, (x, y, .10 * k), (.24 * k, .20 * k, .16 * k), r.choice(STONE), r, segs=11, rows=7)
    save("rubble", m)
    m = MB("branch")
    m.tube([(-.42, .05, .05), (-.1, -.02, .09), (.2, .04, .08), (.48, -.05, .05)], [.045, .040, .032, .018], "#7a5a44", 8, mat="bark")
    m.tube([(.05, 0, .08), (.18, .16, .13), (.30, .26, .10)], [.022, .016, .008], "#7a5a44", 7, mat="bark")
    m.tube([(-.2, 0, .07), (-.26, -.16, .10), (-.36, -.25, .07)], [.020, .014, .007], "#7a5a44", 7, mat="bark")
    save("branch", m)
    m = MB("mound")                                       # where the unlabelled seed waits
    s = Soft(.022, .05)
    s.egg((0, 0, -.03), (.24, .22, .10), "#7a5640")
    s.warp = lambda q: .010 * np.sin(q[..., 0] * 40) * np.sin(q[..., 1] * 37)
    s.paint.append(lambda P, N, C: blend(C, "#5a3f30", .7 * ramp(fuzz(P, 18, 2), .5, .7)))
    s.build(m, "toon")
    m.f = [f for f in m.f if m.v[f[0][0]].z > -.03]
    beam(m, (.13, .10, -.05), (.14, .11, .26), .024, .018, PALEWOOD, r=r, rings=1)
    m.box((.14, .092, .235), (.13, .012, .075), PALEWOOD, (0, 4, 0), .004, mat="wood")
    save("mound", m)


def kite():
    """Lunet's. It can read, and there is something written on it."""
    m = MB("kite")
    A = [(0, .80), (-.52, .22), (0, -.80), (.52, .22)]
    C = ("#f2607a", "#ffd166", "#6ec5e9", "#fbf4e4")
    for k in range(4):
        a, b = A[k], A[(k + 1) % 4]
        for o in (-1, 1):
            m.face([m.vert((0, 0, .22), C[k]), m.vert((a[0], .05, a[1]), C[k]), m.vert((b[0], .05, b[1]), C[k])][::o], "toon", False)
    beam(m, (0, .01, -.80), (0, .01, .80), .022, .022, OAK, r=R)
    beam(m, (-.52, .05, .22), (.52, .05, .22), .020, .020, OAK, r=R)
    tail = [Vector((.10 * math.sin(i * .9), .02 * i, -.80 - .16 * i)) for i in range(12)]
    m.tube(tail, [.008, .006], "#fbf4e4", 5, 22)
    for i in range(1, 12, 2):
        for s in (-1, 1):
            m.ball(tail[i] + Vector((s * .05, 0, 0)), (.055, .012, .032), C[(i // 2) % 4], 8, 6)
    save("kite", m)


ALL = {f.__name__: f for f in (kite, turnip, carrot, pumpkin, sage, leek, cabbage, wintermint, potato, peas, strawberry, chamomile, tomato, corn, melon, lavender, sprout,
                               sunflower, sunflower_field, little_mirrors, seed, hoe, axe, sickle, watering_can, hammer, broom, basket_carry, small_tools, hand_things, flask, ice_hole, mirror, fruits, forage, keepsakes, placeables, debris)}


def build_all(names=None):
    for n in names or ALL:
        reset()
        R.seed(8)
        ALL[n]()
