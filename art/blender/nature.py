"""Trees, bushes, water plants and stones.

Leaves are cards. Their vertex colour is data for shaders/leaves.gdshader:
red = brightness, green = how much the wind moves it, blue = a dice roll that
decides when this leaf falls. Every plant is built twice: the second, "_far",
has fewer and bigger leaves.
"""
from lib import *
from sdf import *

R = random.Random(4)
BARK = {"oak": ("#6d5340", "#8a6c50"), "maple": ("#6a4c42", "#87655a"), "birch": ("#e9e3d8", "#cfc6ba"), "pine": ("#6b4a3a", "#875f49"),
        "willow": ("#6f6247", "#8d7d5a"), "pear": ("#66564a", "#85705f"), "cherry": ("#5e3d3f", "#7d5452")}


def ball_dir(i, n, jitter=.0):
    z = 1 - 2 * (i + .5) / n
    a = i * 2.399963 + R.uniform(-jitter, jitter)
    r = math.sqrt(max(0, 1 - z * z))
    return Vector((r * math.cos(a), r * math.sin(a), z))


def card(mb, p, face, half, mat, normal, bright, sway, spin=None, aspect=1.0, dice=None, hang=False):
    """One leaf card at p, looking along `face`. normal (a direction, or a function of the point) shades it."""
    f = Vector(face).normalized()
    u = f.cross(Z if abs(f.z) < .95 else X).normalized()
    v = u.cross(f).normalized()
    a = R.uniform(0, TAU) if spin is None else spin
    u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
    d = R.random()
    d = d if dice is None else dice
    ids = []
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = p + u * x * half * aspect + v * (y * half if not hang else (y - 1) * half)
        b = bright(q) if callable(bright) else bright
        s = sway if not hang else sway * (.15 + .85 * (1 - (y + 1) / 2))
        ids.append(mb.vert(q, (b, s, d), None, normal(q) if callable(normal) else normal, uv=((x + 1) / 2, (1 - y) / 2)))
    mb.face(ids, mat)
    mb.custom_normals = True


def crown(mb, blobs, cards, size, mat, far=False, middle=None, core=True, spread=(.70, 1.02), low=-.62, dark=.20):
    """Leaf cards over a handful of round masses, shaded as those masses."""
    zs = [c.z + r[2] for c, r in blobs] + [c.z - r[2] for c, r in blobs]
    z0, z1 = min(zs), max(zs)
    mid = middle or sum((c for c, _ in blobs), Vector()) / len(blobs)
    if far:
        cards, size = max(6, int(cards * .30)), size * 1.62
    for bi, (c, r) in enumerate(blobs):
        r = Vector(r)

        def normal(q, c=c, r=r):
            e = q - c
            e = Vector((e.x / r.x, e.y / r.y, e.z / r.z)).normalized()
            return (e * .72 + (q - mid).normalized() * .28 + Z * .10).normalized()

        def bright(q, c=c, r=r):
            up = (q.z - c.z) / r.z
            return max(.05, min(1, .46 + .24 * up + .22 * smooth(z0, z1, q.z)))
        if core:
            n0 = len(mb.v)
            mb.ball(c, r * .66, (dark, .15, .42), 10 if not far else 7, 7 if not far else 5, mat=mat)
            for i in range(n0, len(mb.v)):
                mb.uv[i] = (.5, .5)
                mb.n[i] = normal(mb.v[i])
            keep = R.getstate()                 # leaves behind the leaves: what shows when the outer ones have let go
            inner = 26 if not far else 9
            wide = max(r) * (.40 if not far else .62)
            for i in range(inner):
                d = ball_dir(i, inner, .3)
                if d.z < low - .15:
                    continue
                f = (d + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))) * .22).normalized()
                p = c + Vector((d.x * r.x, d.y * r.y, d.z * r.z)) * R.uniform(.69, .75)
                t = R.uniform(-.26, -.12)
                card(mb, p, f, wide * R.uniform(.88, 1.12), mat, normal, lambda q, b=bright, t=t: max(dark, b(q) + t), .30, dice=R.uniform(.18, .52))
            R.setstate(keep)
        turn = (bi * .37) % 1
        for i in range(cards):
            d = ball_dir(i, cards, .5)
            if d.z < low:
                continue
            p = c + Vector((d.x * r.x, d.y * r.y, d.z * r.z)) * R.uniform(*spread)
            if any(k != bi and ((p - c2).x / r2[0]) ** 2 + ((p - c2).y / r2[1]) ** 2 + ((p - c2).z / r2[2]) ** 2 < .55 for k, (c2, r2) in enumerate(blobs)):
                continue
            f = (d + Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.6, 1))) * .42).normalized()
            t = R.uniform(-.08, .08)
            # neighbours on this spiral are 5, 8, 13 or 21 steps apart, and with this number none of them fall together
            card(mb, p, f, size * R.uniform(.82, 1.18), mat, normal, lambda q, b=bright, t=t: b(q) + t, .35 + .65 * R.random(), dice=(i * .41421356 + turn) % 1)


def bark(kind):
    a, b = BARK[kind]

    def col(p, i, j):
        k = .5 + .5 * math.sin(j * 2.4 + p.z * 1.3)
        c = mix(a, b, k * .8)
        if kind == "birch":
            c = mix(c, "#463e40", .85 * (math.sin(p.z * 9.1 + j * 1.9) * math.sin(p.z * 3.3 + j * 2.7) > .52))
            c = mix("#5b4c46", c, smooth(.0, .8, p.z))
        return shade(c, .80 + .20 * smooth(0, .8, p.z))
    return col


def trunk(mb, kind, pts, r0, r1, far=False, roots=5, flare=.9):
    """Trunk with buttress roots."""
    segs, n = (14, 12) if not far else (6, 5)
    path = catmull(pts, n)
    ph = R.uniform(0, 6)
    rows = []
    for i, p in enumerate(path):
        t = i / n
        h = p.z - path[0].z
        r = lerp(r0, r1, t ** .8)
        row = []
        for j in range(segs):
            a = TAU * j / segs
            k = 1 + flare * math.exp(-h / (r0 * 1.15)) * (.30 + .70 * max(0, math.cos(a * roots + ph)) ** 1.5) + .045 * math.cos(a * 7 + h * 1.4)
            row.append(p + Vector((math.cos(a), math.sin(a), 0)) * r * k)
        rows.append(row)
    mb.rings(rows, bark(kind), "bark", False, True)
    return path


def branch(mb, kind, a, b, r0, r1, lift=.25, far=False):
    a, b = Vector(a), Vector(b)
    m = (a + b) / 2 + Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), lift * (b - a).length * .5))
    mb.tube([a, m, b], [r0, lerp(r0, r1, .55), r1], shade(BARK[kind][0], .92), 7 if not far else 4, 6 if not far else 2, "bark")


def finish(mb, name):
    """Occlusion for wood and stone, then save."""
    export(name, [mb.build()], sub="nature")


def broadleaf(name, kind, mat, height, r0, spread, blobs_n, cards, size, far, seed, lean=.25, flat=.78, base=.34):
    R.seed(seed)
    mb = MB(name)
    h1 = height * .52
    pts = [(0, 0, -.35), (R.uniform(-lean, lean) * .3, R.uniform(-lean, lean) * .3, h1 * .45), (R.uniform(-lean, lean), R.uniform(-lean, lean), h1)]
    path = trunk(mb, kind, pts, r0, r0 * .52, far)
    top = path[-1]
    blobs = [(Vector((top.x * 1.2, top.y * 1.2, height * .80)), (spread * .60, spread * .60, spread * .60 * flat))]
    for i in range(blobs_n):
        a = TAU * i / blobs_n + R.uniform(-.25, .25)
        lvl = i % 2
        d = spread * (.62 if lvl == 0 else .50) * R.uniform(.88, 1.12)
        z = height * (lerp(base, .80, .30) + (.0 if lvl == 0 else .20)) + R.uniform(-.25, .25)
        s = spread * R.uniform(.40, .50) * (1 if lvl == 0 else .92)
        blobs.append((Vector((math.cos(a) * d + top.x, math.sin(a) * d + top.y, z)), (s, s, s * flat)))
    for i, (c, r) in enumerate(blobs):
        s = path[int(len(path) * R.uniform(.62, .95))]
        branch(mb, kind, s, c - Z * r[2] * .2, r0 * .34, r0 * .08, .18, far)
        if not far and i:
            for _ in range(2):          # bare twigs give winter trees a drawing of their own
                d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(.1, 1))).normalized()
                e = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * .80        # never out of the leaves
                branch(mb, kind, s.lerp(c, .72), e, r0 * .13, r0 * .025, .12, True)
        if not far:                     # and the fine ones, which one only sees against a winter sky
            keep = R.getstate()
            for k in range(6):
                d = Vector((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.15, 1))).normalized()
                a_ = s.lerp(c, R.uniform(.50, .98))
                e = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * R.uniform(.56, .82)
                branch(mb, kind, a_, e, max(.016, r0 * .07), .005, R.uniform(-.1, .35), True)
                f = a_.lerp(e, R.uniform(.40, .70))
                branch(mb, kind, f, f + (d + Vector((R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(0, .6)))).normalized() * r[0] * .30, .010, .004, .1, True)
            R.setstate(keep)            # so that the crowns stay as they were
    crown(mb, blobs, cards, size, mat, far)
    finish(mb, name)


def pine(name, height, far, seed):
    """Tiers of sweeping branches that end in points, dark inside."""
    R.seed(seed)
    mb = MB(name)
    trunk(mb, "pine", [(0, 0, -.3), (0, 0, height * .5), (R.uniform(-.1, .1), 0, height * .97)], .24, .03, far, 5, .7)
    reach = lambda t: lerp(height * .260, height * .040, t ** .85)
    lo, hi = height * .17, height * .93
    n0 = len(mb.v)
    core = []
    for i in range(5):
        t = i / 4
        core.append([Vector((math.cos(TAU * j / 7), math.sin(TAU * j / 7), 0)) * reach(t) * (.085 if not far else .24) + Z * (lerp(lo, hi, t) - reach(t) * .05) for j in range(7)])
    mb.rings(core, (.08, .1, .3), "leaves_pine", True, True)
    for i in range(n0, len(mb.v)):
        mb.uv[i] = (.5, .30)
        mb.n[i] = (Vector((mb.v[i].x, mb.v[i].y, 0)).normalized() * .8 + Z * .2).normalized()
    tiers = int(height * 1.55) if not far else int(height * .82)
    rounds = [(i / (tiers - 1), 1.10 if i % 2 else .94, False) for i in range(tiers)]
    if not far:                                     # short dark ones in between, close to the trunk
        rounds += [((i + .5) / (tiers - 1), .56, True) for i in range(tiers - 1)]
    for i, (t, long, short) in enumerate(rounds):
        z, rad = lerp(lo, hi, t), reach(t) * long
        n = max(5, int(lerp(11, 5, t))) if not far else max(4, int(lerp(7, 4, t)))
        if short:
            n = max(4, int(lerp(8, 4, t)))
        ph = R.uniform(0, 6)
        for j in range(n):
            a = TAU * j / n + ph + R.uniform(-.16, .16)
            d = Vector((math.cos(a), math.sin(a), 0))
            L = rad * R.uniform(.84, 1.14)
            side = Vector((-d.y, d.x, 0))
            wide = L * (.40 if not far else .52) * (1.5 if short else 1)
            dice, tone = R.random(), R.uniform(-.06, .06) - (.20 if short else 0)
            fall = lerp(.62, .20, t)
            steps = (2 if short else 4) if not far else 2
            rows = []
            for k in range(steps + 1):
                u = k / steps
                # out and down, then the tips turn up again
                c = Vector((0, 0, z + height * .035)) + d * L * u - Z * L * (fall * u - .26 * u ** 3)
                row = []
                for e in (-1, 0, 1):
                    q = c + side * e * wide * (1 if k else .6) - Z * abs(e) * wide * .42
                    nn = (d * .70 + side * e * .30 + Z * (.50 + .25 * t)).normalized()
                    b = .16 + .58 * u ** .8 + .16 * t - .14 * abs(e) + tone
                    row.append(mb.vert(q, (max(.04, min(1, b)), .25 + .75 * u, dice), None, nn, uv=(e * .5 + .5, u)))
                rows.append(row)
            for k in range(steps):
                for e in range(2):
                    mb.face((rows[k][e], rows[k][e + 1], rows[k + 1][e + 1], rows[k + 1][e]), "leaves_pine")
    for i in range(3):                              # the leader
        a = TAU * i / 3
        s_ = Vector((math.cos(a), math.sin(a), 0)) * height * .017
        ids = [mb.vert(Vector((0, 0, height * h_)) + s_ * e, (.7, .8, 0), None, (Vector((math.cos(a + 1.5), math.sin(a + 1.5), .5))).normalized(), uv=(.5 + .06 * e, .2 + .1 * h_)) for h_, e in ((.90, -1), (.90, 1), (1.045, 0))]
        mb.face(ids, "leaves_pine")
    mb.custom_normals = True
    finish(mb, name)


def willow(name, far, seed):
    R.seed(seed)
    mb = MB(name)
    path = trunk(mb, "willow", [(0, 0, -.35), (.25, .05, 1.2), (.05, .20, 2.6)], .42, .27, far, 5, .8)
    top = path[-1]
    blobs = [(Vector((.05, .2, 5.0)), (1.9, 1.9, 1.15))]
    for i in range(6):
        a = TAU * i / 6 + .2
        blobs.append((Vector((math.cos(a) * 1.75, math.sin(a) * 1.75 + .2, 4.35 + .25 * (i % 2))), (1.25, 1.25, .85)))
    for c, r in blobs:
        branch(mb, "willow", top, c, .16, .04, .3, far)
    crown(mb, blobs, 26, .62, "leaves_bush_willow", far, low=-.2)
    rings = ((2.75, 4.55, 34, 1.45), (2.15, 4.75, 26, 1.55), (1.35, 4.7, 16, 1.5)) if not far else ((2.75, 4.55, 15, 1.6), (1.9, 4.75, 10, 1.6))
    for rad, z, n, half in rings:
        for i in range(n):
            a = TAU * i / n + R.uniform(-.1, .1)
            d = Vector((math.cos(a), math.sin(a), 0))
            k = R.uniform(.92, 1.1)
            c = Vector((.05, .2, z + R.uniform(-.25, .25))) + d * rad * k
            normal = lambda q, d=d: (d * .85 + Z * .35 + (q - Vector((0, .2, 3.6))).normalized() * .3).normalized()
            card(mb, c, d + Vector((R.uniform(-.4, .4), R.uniform(-.4, .4), 0)), half * R.uniform(.8, 1.12), "leaves_willow", normal,
                 lambda q: .36 + .40 * smooth(1.0, 5.2, q.z), 1.0, spin=0, aspect=.42 if not far else .75, hang=True)
    finish(mb, name)


def bush(name, mat, far, seed, n=4, size=.34, berries=None):
    R.seed(seed)
    mb = MB(name)
    blobs = [(Vector((0, 0, .46)), (.62, .62, .50))]
    for i in range(n):
        a = TAU * i / n + R.uniform(-.4, .4)
        s = R.uniform(.34, .48)
        blobs.append((Vector((math.cos(a) * .52, math.sin(a) * .52, s * .72)), (s, s, s * .86)))
    crown(mb, blobs, 26, size, mat, far, low=-.35)
    if berries and not far:
        for i in range(34):
            c, r = R.choice(blobs)
            d = ball_dir(R.randrange(40), 40)
            if d.z > -.1:
                n0 = len(mb.v)
                p = c + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * 1.06
                mb.ball(p, .026, berries, 7, 5, mat="toon")
                for k in range(n0, len(mb.v)):
                    mb.n[k] = (mb.v[k] - p).normalized()
    finish(mb, name)


def fronds(mb, at, scale=1.0, n=10, steps=5, turn=(0, TAU), lean=0.0):
    """A fern's leaves, unrolled in a ring (or a part of one)."""
    at = Vector(at)
    for i in range(n):
        a = lerp(turn[0], turn[1], i / n) + R.uniform(-.2, .2)
        d = Vector((math.cos(a), math.sin(a), 0))
        side = Vector((-d.y, d.x, 0))
        L, wide, rise = R.uniform(.55, .82), R.uniform(.13, .17), R.uniform(.34, .52)
        dice, rows = R.random(), []
        for k in range(steps + 1):
            u = k / steps
            c = d * L * (u ** 1.15) + Z * (rise * math.sin(u * 2.35) + .02 - lean * u * u)
            row = []
            for e in (-1, 0, 1):
                q = at + (c + side * e * wide - Z * abs(e) * .035) * scale
                row.append(mb.vert(q, (.36 + .42 * u, .15 + .5 * u, dice), None, (Z * .8 + d * .5 * u + side * e * .25).normalized(), uv=(e * .5 + .5, 1 - u)))
            rows.append(row)
        for k in range(steps):
            for e in range(2):
                mb.face((rows[k][e], rows[k][e + 1], rows[k + 1][e + 1], rows[k + 1][e]), "leaves_fern")
    mb.custom_normals = True


def fern(name, far, seed):
    R.seed(seed)
    mb = MB(name)
    fronds(mb, (0, 0, 0), 1.0, 10 if not far else 5, 5 if not far else 2)
    mb.custom_normals = True
    finish(mb, name)


def reed(name, seed):
    R.seed(seed)
    mb = MB(name)
    for i in range(11):
        a, r = R.uniform(0, TAU), R.uniform(0, .20)
        b = Vector((math.cos(a) * r, math.sin(a) * r, -.5))
        h = R.uniform(1.1, 1.9)
        lean = Vector((math.cos(a), math.sin(a), 0)) * R.uniform(.05, .35)
        dice = R.random()
        side = Vector((-math.sin(a), math.cos(a), 0))
        rows = []
        for k in range(5):
            u = k / 4
            p = b + Z * h * u + lean * u ** 2.2
            w = .020 * (1 - u ** 2.5) + .001
            rows.append([mb.vert(p + side * w * e, (.35 + .45 * u, u, dice), None, (side.cross(Z) + Z * .4).normalized(), uv=(.5, .5)) for e in (-1, 1)])
        for k in range(4):
            mb.face((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]), "leaves_reed")
    for i in range(3):
        a = R.uniform(0, TAU)
        b = Vector((math.cos(a) * .1, math.sin(a) * .1, -.4))
        t = b + Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), R.uniform(1.6, 2.0)))
        n0 = len(mb.v)
        mb.tube([b, (b + t) / 2, t], [.007, .006, .004], "#8f9a58", 5, 4)
        mb.tube([b.lerp(t, .80), b.lerp(t, .86), b.lerp(t, .93)], [.010, .024, .012], "#7a4a2e", 8, 5)
        for k in range(n0, len(mb.v)):
            mb.n[k] = Vector((math.cos(a), math.sin(a), .3)).normalized()
    mb.custom_normals = True
    finish(mb, name)


def lily(name, seed, flower=True):
    R.seed(seed)
    mb = MB(name)
    for i in range(4):
        c = Vector((R.uniform(-.42, .42), R.uniform(-.42, .42), .012 + .004 * i))
        r, a0, dice = R.uniform(.17, .28), R.uniform(0, 6), R.random() * .8
        mid = mb.vert(c, (.50, .0, dice), None, Z, uv=(.5, .5))
        ring = []
        for j in range(19):
            a = a0 + .16 + (TAU - .32) * j / 18
            q = c + Vector((math.cos(a), math.sin(a), 0)) * r * (1 + .02 * math.sin(j * 2.1)) + Z * .010
            ring.append(mb.vert(q, (.62 + .10 * math.sin(j * 1.7), .0, dice), None, (Z + Vector((math.cos(a), math.sin(a), 0)) * .3).normalized(), uv=(.5, .5)))
        for j in range(18):
            mb.face((mid, ring[j], ring[j + 1]), "leaves_lily")
    if flower:
        c = Vector((R.uniform(-.1, .1), R.uniform(-.1, .1), .03))
        for lay, (n, L, up) in enumerate(((8, .135, .35), (8, .115, .75), (6, .085, 1.3))):
            for j in range(n):
                a = TAU * (j + lay * .5) / n
                d = Vector((math.cos(a), math.sin(a), 0))
                s = Vector((-d.y, d.x, 0))
                ax = (d + Z * up).normalized()
                pts = [(0, .010), (.45, .034), (.8, .026), (1, .002)]
                rows = [[mb.vert(c + ax * L * u + s * w * e + Z * .01 * (1 - abs(e)), (.55 + .4 * u - .08 * lay, 0, .2), None, (ax * .3 + Z).normalized(), uv=(.5, .5)) for e in (-1, 1)] for u, w in pts]
                for k in range(3):
                    mb.face((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]), "leaves_waterlily")
    mb.custom_normals = True
    finish(mb, name)


def boulder(r, seed, planes=11, at=(0, 0, 0)):
    """Distance to an egg cut by planes, with worn edges."""
    R.seed(seed)
    r, at = v3(r), v3(at)
    P = []
    for i in range(planes):
        d = ball_dir(i, planes, .8)
        d = (d + Vector((R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(-.2, .3)))).normalized()
        P.append((v3(d), R.uniform(.62, .90)))

    def fn(q):
        q = q - at
        a = np.sqrt(((q / r) ** 2).sum(-1))
        b = np.sqrt(((q / (r * r)) ** 2).sum(-1)) + 1e-9
        d = a * (a - 1) / b
        for n, k in P:
            e = q @ n - k * float(np.sqrt(((r * n) ** 2).sum()))
            s = .05 * float(r.mean())
            h = np.clip(.5 + .5 * (e - d) / s, 0, 1)
            d = d + (e - d) * h + s * h * (1 - h)
        return d + .012 * np.sin(q[..., 0] * 9 + q[..., 2] * 7) * np.sin(q[..., 1] * 8 - q[..., 2] * 5)
    return fn


def rock(name, seed, r, voxel, planes=11, moss=.75):
    fn, r = boulder(r, seed, planes), v3(r)
    s = Soft(voxel, .05)
    s._push(fn, "+", .05, "#9a96a6", None, -r, r)

    def tint(P_, N, C):
        t = np.clip(P_[:, 2] / r[2] * .5 + .5, 0, 1)
        n = .5 + .5 * np.sin(P_[:, 0] * 5 + P_[:, 1] * 4 + P_[:, 2] * 9)
        C = blend(C, "#b9b0b2", ramp(N[:, 2], .1, .9) * .8)
        C = blend(C, "#7a758c", ramp(-N[:, 2], -.1, .8) * .7 + .25 * n * (1 - t))
        C = blend(C, "#7fa05a", ramp(N[:, 2] + .25 * np.sin(P_[:, 0] * 11) * np.sin(P_[:, 1] * 12), .62, .80) * moss)
        return C
    s.paint.append(tint)
    mb = MB(name)
    s.build(mb, "toon")
    for i, p in enumerate(mb.v):
        mb.ao[i] = .35 + .65 * smooth(-r[2] * .55, r[2] * .35, p.z)
    export(name, [mb.build()], sub="nature")


def log(name, seed):
    R.seed(seed)
    mb = MB(name)
    n0 = 0
    rows = []
    for i in range(9):
        t = i / 8
        rows.append([Vector((lerp(-1.25, 1.25, t), math.cos(TAU * j / 14) * .25 * (1 + .05 * math.sin(j * 3 + i)), .20 + math.sin(TAU * j / 14) * .25 * (1 + .04 * math.sin(j * 2 + i * 1.3)))) for j in range(14)])
    mb.rings([r[::-1] for r in rows], lambda p, i, j: mix(mix("#74573f", "#8d6d4e", .5 + .5 * math.sin(j * 2.2)), "#7fa05a", .85 * smooth(.30, .42, p.z + .05 * math.sin(p.x * 7))), "bark", False, False)
    for sx in (-1, 1):
        for r0, r1, c0, c1 in ((0, .10, "#caa06a", "#b98a55"), (.10, .205, "#d6b27c", "#c49862"), (.205, .25, "#8a6a4a", "#6d5340")):
            a = [Vector((1.25 * sx + .002 * sx, math.cos(TAU * j / 14) * max(r0, .001), .20 + math.sin(TAU * j / 14) * max(r0, .001))) for j in range(14)]
            b = [Vector((1.25 * sx + .002 * sx, math.cos(TAU * j / 14) * r1, .20 + math.sin(TAU * j / 14) * r1)) for j in range(14)]
            mb.rings([a, b] if sx < 0 else [b, a], [c0, c1] if sx < 0 else [c1, c0], "bark", False, False, soft=False)
    branch(mb, "oak", (.4, .1, .35), (.75, .35, .72), .06, .02, .1)
    export(name, [mb.build()], sub="nature")


def stump(name, seed):
    R.seed(seed)
    mb = MB(name)
    trunk(mb, "oak", [(0, 0, -.3), (0, 0, .1), (.02, 0, .46)], .34, .28, False, 6, .8)
    for r0, r1, c in ((0, .09, "#c99c66"), (.09, .18, "#dab681"), (.18, .265, "#c2945f")):
        a = [Vector((.02 + math.cos(TAU * j / 16) * max(r0, .001), math.sin(TAU * j / 16) * max(r0, .001), .468)) for j in range(16)]
        b = [Vector((.02 + math.cos(TAU * j / 16) * r1, math.sin(TAU * j / 16) * r1, .468)) for j in range(16)]
        mb.rings([b, a], c, "bark", False, False, soft=False)
    export(name, [mb.build()], sub="nature")


def blades(name, count, segs, height, wide, area, seed, bend=.35):
    """A tuft of grass. UV.y = height along the blade, UV.x = dice."""
    R.seed(seed)
    mb = MB(name)
    for i in range(count):
        a, r = R.uniform(0, TAU), area * math.sqrt(R.random())
        b = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        y = R.uniform(0, TAU)
        side, out = Vector((math.cos(y), math.sin(y), 0)), Vector((-math.sin(y), math.cos(y), 0))
        h, w, be, dice = height * R.uniform(.62, 1.12), wide * R.uniform(.8, 1.2), bend * R.uniform(.3, 1.2), R.random()
        rows = []
        for k in range(segs + 1):
            u = k / segs
            p = b + Z * h * (u - .10 * be * u * u) + out * h * be * u * u
            ww = w * (1 - u ** 1.6) if k < segs else 0
            rows.append([mb.vert(p + side * ww * e, "#ffffff", None, Z, uv=(dice, u)) for e in ((-1, 1) if k < segs else (0,))])
        for k in range(segs):
            if k < segs - 1:
                mb.face((rows[k][0], rows[k][1], rows[k + 1][1], rows[k + 1][0]), "grass")
            else:
                mb.face((rows[k][0], rows[k][1], rows[k + 1][0]), "grass")
    mb.custom_normals = True
    export(name, [mb.build()], sub="nature")


def flower(name, kind, seed):
    """Little meadow flowers. Colour comes from the vertices; UV.y bends in the wind."""
    R.seed(seed)
    mb = MB(name)
    for i in range({"daisy": 5, "poppy": 3, "bell": 4, "butter": 5, "aster": 5, "snowdrop": 5}[kind]):
        a, r = R.uniform(0, TAU), R.uniform(.02, .17)
        b = Vector((math.cos(a) * r, math.sin(a) * r, 0))
        h = R.uniform(.20, .36) * {"poppy": 1.35, "snowdrop": .6}.get(kind, 1)
        t = b + Vector((R.uniform(-.05, .05), R.uniform(-.05, .05), h))
        S = lambda q, h=h: max(0, q.z / .5)

        def v(q, c, n):
            return mb.vert(q, c, None, n, uv=(.0, S(q)))
        side = Vector((math.cos(a + 1.5), math.sin(a + 1.5), 0))
        st = [[v(b + side * e * .004, "#6f9a48", Z) for e in (-1, 1)], [v(t + side * e * .003, "#86b052", Z) for e in (-1, 1)]]
        mb.face((st[0][0], st[0][1], st[1][1], st[1][0]), "flower")
        for s_ in (1, -1):
            m = b.lerp(t, .35)
            q = m + side * s_ * .055 + Z * .045
            mb.face((v(m, "#6f9a48", Z), v(m + side * s_ * .03 + Z * .005, "#7fae52", Z), v(q, "#8fbe5c", Z), v(m + side * s_ * .02 + Z * .035, "#7fae52", Z)), "flower")
        up = (Vector((R.uniform(-.5, .5), R.uniform(-.5, .5), 1))).normalized()
        u = up.cross(X).normalized()
        w = up.cross(u)
        petals, L, wd, tilt, c0, c1, eye = {"daisy": (11, .036, .009, .15, "#fff4dc", "#ffffff", "#f3bd3a"), "poppy": (5, .046, .030, .75, "#a82a2a", "#ea5038", "#3b2836"),
                                            "bell": (5, .034, .014, -1.6, "#7a7fe0", "#a9b2ff", "#f6f0c0"), "butter": (6, .024, .013, .7, "#f0a92a", "#ffd74a", "#e79a28"),
                                            "aster": (13, .034, .007, .2, "#8a62c4", "#bd97ea", "#f3bd3a"), "snowdrop": (4, .034, .013, -1.9, "#eef4f2", "#ffffff", "#9cc77a")}[kind]
        for j in range(petals):
            p = TAU * j / petals
            d = u * math.cos(p) + w * math.sin(p)
            s2 = u * -math.sin(p) + w * math.cos(p)
            ax = (d + up * tilt).normalized()
            n = (up + d * -.4).normalized()
            i0 = v(t, c0, n)
            i1, i2 = v(t + ax * L * .6 + s2 * wd, mix(c0, c1, .7), n), v(t + ax * L * .6 - s2 * wd, mix(c0, c1, .7), n)
            i3 = v(t + ax * L, c1, n)
            mb.face((i0, i2, i3, i1), "flower")
        n0 = len(mb.v)
        mb.ball(t + up * .004, (.010, .010, .007), eye, 6, 4, mat="flower")
        for k in range(n0, len(mb.v)):
            mb.n[k] = (mb.v[k] - t).normalized()
            mb.uv[k] = (0, S(mb.v[k]))
    mb.custom_normals = True
    export(name, [mb.build()], sub="nature")


JOBS = {}
for f_, tail in ((False, ""), (True, "_far")):
    JOBS.update({
        "oak_a" + tail: lambda n, f=f_: broadleaf(n, "oak", "leaves_oak", 7.6, .40, 2.9, 8, 49, .66, f, 11),
        "oak_b" + tail: lambda n, f=f_: broadleaf(n, "oak", "leaves_oak", 6.6, .36, 3.1, 7, 49, .66, f, 23, .45, .72),
        "maple_a" + tail: lambda n, f=f_: broadleaf(n, "maple", "leaves_maple", 7.2, .30, 2.4, 8, 46, .60, f, 31, .2, .95, .30),
        "maple_b" + tail: lambda n, f=f_: broadleaf(n, "maple", "leaves_maple", 6.1, .27, 2.3, 7, 46, .58, f, 37, .35, .85, .32),
        "birch_a" + tail: lambda n, f=f_: broadleaf(n, "birch", "leaves_birch", 8.2, .17, 1.75, 7, 31, .52, f, 41, .3, 1.25, .36),
        "birch_b" + tail: lambda n, f=f_: broadleaf(n, "birch", "leaves_birch", 7.0, .15, 1.55, 6, 31, .50, f, 47, .5, 1.2, .38),
        "pear_a" + tail: lambda n, f=f_: broadleaf(n, "pear", "leaves_pear", 4.6, .20, 1.75, 6, 39, .46, f, 53, .3, .80, .36),
        "cherry_a" + tail: lambda n, f=f_: broadleaf(n, "cherry", "leaves_cherry", 5.6, .25, 2.45, 8, 42, .52, f, 57, .5, .70, .36),
        "cherry_b" + tail: lambda n, f=f_: broadleaf(n, "cherry", "leaves_cherry", 6.4, .27, 2.60, 8, 44, .54, f, 59, .7, .74, .38),
        "pine_a" + tail: lambda n, f=f_: pine(n, 10.5, f, 61),
        "pine_b" + tail: lambda n, f=f_: pine(n, 8.0, f, 67),
        "willow_a" + tail: lambda n, f=f_: willow(n, f, 71),
        "bush_a" + tail: lambda n, f=f_: bush(n, "leaves_bush", f, 73),
        "bush_b" + tail: lambda n, f=f_: bush(n, "leaves_bush", f, 79, 3, .30, "#c8443c"),
        "fern_a" + tail: lambda n, f=f_: fern(n, f, 83),
    })
JOBS.update({
    "rock_a": lambda n: rock(n, 5, (.85, .70, .60), .085), "rock_b": lambda n: rock(n, 8, (.70, .95, .50), .085),
    "rock_c": lambda n: rock(n, 13, (.62, .58, .85), .080), "rock_d": lambda n: rock(n, 21, (1.25, .95, .42), .10, 12, .95),
    "reed_a": lambda n: reed(n, 3), "reed_b": lambda n: reed(n, 6), "lily_a": lambda n: lily(n, 2), "lily_b": lambda n: lily(n, 9, False),
    "log_a": lambda n: log(n, 4), "stump_a": lambda n: stump(n, 5),
    "grass_near": lambda n: blades(n, 11, 3, .34, .0085, .22, 1), "grass_mid": lambda n: blades(n, 9, 2, .34, .016, .34, 2), "grass_far": lambda n: blades(n, 7, 1, .32, .040, .60, 3),
    "daisy": lambda n: flower(n, "daisy", 1), "poppy": lambda n: flower(n, "poppy", 2), "bell": lambda n: flower(n, "bell", 3),
    "butter": lambda n: flower(n, "butter", 4), "aster": lambda n: flower(n, "aster", 5), "snowdrop": lambda n: flower(n, "snowdrop", 6),
})


def build_all(only=None):
    for n, job in JOBS.items():
        if not only or n in only or any(k.endswith("*") and n.startswith(k[:-1]) for k in only):
            reset()
            job(n)
