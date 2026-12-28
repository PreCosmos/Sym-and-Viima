"""Houses, the square, bridges and fences, and Elun, which is made of other things.

Every building looks towards -Y (south, once it is in Godot) and stands with the
middle of its floor at the origin. Next to each .glb goes a small .json with the
boxes nobody can walk through and the places things happen at (door, smoke,
seats), already in Godot's axes.
"""
import json

from nature import R as leaf_dice, boulder, card, crown, fronds
from sdf import *

RAD = math.radians
CREAM, OAK, DARKOAK, PALEWOOD = "#f3e4c6", "#8a5d3f", "#5f4031", "#c79a68"
STONE = ("#a39c98", "#8f8a8e", "#b4aca2", "#97908a", "#858089")


# ===================================================================== pieces
def quad(m, a, b, c, d, col, mat, out, ao=1.0, uv=None):
    """One face, turned so that it looks towards `out`. Wood grain runs from a to d."""
    P = [Vector(p) for p in (a, b, c, d)]
    if uv is None and mat == "wood":
        h, w = (P[3] - P[0]).length, (P[1] - P[0]).length
        o = (P[0].x * 3.7 + P[0].y * 5.1 + P[0].z * 7.3) % 7
        uv = [(o, o), (o, o + w), (o + h, o + w), (o + h, o)]
    k = [0, 1, 2, 3]
    if (P[1] - P[0]).cross(P[3] - P[0]).dot(Vector(out)) < 0:
        k = [0, 3, 2, 1]
    ids = [m.vert(P[i], col[i] if isinstance(col, list) else col, ao=ao[i] if isinstance(ao, (list, tuple)) else ao, uv=uv[i] if uv else None) for i in k]
    m.face(ids, mat, False)


def beam(m, a, b, w=.16, d=.16, col=OAK, up=Z, mat="wood", ch=.20, wob=.006, r=random, rings=3, taper=1.0):
    """A hewn timber: chamfered, slightly wrong, pale at the ends."""
    a, b = Vector(a), Vector(b)
    t = (b - a).normalized()
    up = Vector(up)
    if abs(t.dot(up)) > .95:
        up = Y if abs(t.y) < .9 else X
    s = t.cross(up).normalized()
    n = s.cross(t)
    c = min(w, d) * ch
    hw, hd = w / 2, d / 2
    prof = [(hw - c, -hd), (hw, -hd + c), (hw, hd - c), (hw - c, hd), (-hw + c, hd), (-hw, hd - c), (-hw, -hd + c), (-hw + c, -hd)]
    col = shade(col, r.uniform(.90, 1.06))
    rows = []
    for i in range(rings + 1):
        p = a.lerp(b, i / rings) + (s * r.uniform(-wob, wob) + n * r.uniform(-wob, wob)) * (0 < i < rings)
        k = lerp(1, taper, i / rings)
        rows.append([p + s * x * k + n * y * k for x, y in prof])
    L, o = (b - a).length, r.uniform(0, 7)
    round_ = [0.0]
    for j in range(8):
        round_.append(round_[-1] + math.dist(prof[j], prof[(j + 1) % 8]))
    for i in range(rings):
        x0, x1 = o + L * i / rings, o + L * (i + 1) / rings
        for j in range(8):
            q = (j + 1) % 8
            y0, y1 = o + round_[j], o + round_[j + 1]
            quad(m, rows[i][j], rows[i][q], rows[i + 1][q], rows[i + 1][j], col, mat, s * (prof[j][0] + prof[q][0]) + n * (prof[j][1] + prof[q][1]), uv=[(x0, y0), (x0, y1), (x1, y1), (x1, y0)])
    for row, o in ((rows[0], -t), (rows[-1], t)):
        ids = [m.vert(p, shade(col, 1.14)) for p in (row if (row[1] - row[0]).cross(row[2] - row[0]).dot(o) > 0 else row[::-1])]
        m.face(ids, mat, False)


def post(m, x, y, z0, z1, w=.17, col=OAK, r=random):
    beam(m, (x, y, z0), (x, y, z1), w, w, col, r=r)


def pebble(m, c, r3, col, r, mat="toon", segs=9, rows=6):
    """A rounded stone, no two alike."""
    ph = [r.uniform(0, 6) for _ in range(4)]

    def fn(d):
        k = 1 + .11 * math.sin(d.x * 3 + ph[0]) + .09 * math.sin(d.y * 4 + ph[1]) + .07 * math.sin(d.z * 5 + ph[2])
        q = [abs(v) ** .74 * (1 if v > 0 else -1) for v in d]
        return Vector((q[0] * r3[0] * k, q[1] * r3[1] * k, q[2] * r3[2] * k))
    base = shade(col, r.uniform(.88, 1.08))
    m.ball(c, 1, lambda p, i, j: mix(base, "#7f8f56", .5 * smooth(.4, 1, (p.z - c[2]) / r3[2]) * (ph[3] > 4)), segs, rows, fn=fn, mat=mat, rot=(0, 0, r.uniform(-14, 14)))


def footing(m, x0, x1, y0, y1, h, r, size=.40, cols=STONE):
    """A course of field stones round the bottom of a house."""
    m.box(((x0 + x1) / 2, (y0 + y1) / 2, h * .42), (x1 - x0, y1 - y0, h * .84), "#6f6868", bevel=.02, mat="wall")
    for a, b, o in (((x0, y0), (x1, y0), (0, -1)), ((x1, y0), (x1, y1), (1, 0)), ((x1, y1), (x0, y1), (0, 1)), ((x0, y1), (x0, y0), (-1, 0))):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        rows = max(1, round(h / (size * .62)))
        for k in range(rows):
            u = r.uniform(0, .2)
            while u < L:
                w = size * r.uniform(.75, 1.35)
                t = min(1, (u + w / 2) / L)
                c = Vector((lerp(a[0], b[0], t), lerp(a[1], b[1], t), h * (k + .5) / rows))
                hz = h / rows * .56
                pebble(m, c, (w * .52, .11, hz) if o[1] else (.11, w * .52, hz), r.choice(cols), r)
                u += w * .96


def masonry(m, a, b, z0, z1, out, r, size=(.52, .27), depth=.10, cols=STONE, mat="toon", top=None):
    """Squared stones laid in courses on a wall from a to b."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    L = (b - a).length
    t = (b - a) / L
    o = Vector((*out, 0)).normalized()
    yaw = math.degrees(math.atan2(t.y, t.x))
    rows = max(1, round((z1 - z0) / size[1]))
    h = (z1 - z0) / rows
    for k in range(rows):
        u = -(k % 2) * size[0] * .5
        while u < L - .02:
            w = size[0] * r.uniform(.7, 1.35)
            u0, u1 = max(0, u), min(L, u + w)
            if u1 - u0 > .08:
                z = z0 + (k + .5) * h
                if top is None or z < top((u0 + u1) / 2 / L):
                    c = a + t * (u0 + u1) / 2 + o * r.uniform(-.015, .015) + Vector((0, 0, z))
                    m.box(c, (u1 - u0 - .018, depth, h - .018), shade(r.choice(cols), r.uniform(.90, 1.08)), (0, 0, yaw), .030, mat=mat)
            u += w


def plaster(m, a, b, z0, top, col, out, mat="wall", cell=.38, r=random, dirt="#a58a6a"):
    """A wall from a to b. top(t) gives its upper edge, so gables follow the roof."""
    a, b = Vector((*a, 0)), Vector((*b, 0))
    L = (b - a).length
    n = max(2, round(L / cell))
    hi = max(top(i / n) for i in range(n + 1))
    k = max(2, round((hi - z0) / cell))
    o = Vector((*out, 0))
    ph = r.uniform(0, 9)
    ids = []
    for j in range(k + 1):
        row = []
        for i in range(n + 1):
            z = lerp(z0, top(i / n), j / k)
            p = a.lerp(b, i / n) + Z * z
            w = .5 + .5 * math.sin(p.x * 2.1 + p.y * 1.7 + ph) * math.sin(z * 1.9 + ph)
            c = mix(mix(col, shade(col, .90), .55 * w), dirt, .42 * smooth(.95, .0, z - z0) * (.6 + .4 * w))
            row.append(m.vert(p + o * .006 * math.sin(i * 2.3 + j * 1.7 + ph), c))
        ids.append(row)
    flip = (b - a).cross(Z).dot(o) < 0
    for j in range(k):
        for i in range(n):
            q = (ids[j][i], ids[j][i + 1], ids[j + 1][i + 1], ids[j + 1][i])
            m.face(q[::-1] if flip else q, mat, True)


class Roof:
    """Ridge along X. at(u, v): u along the ridge -1..1, v from ridge 0 to eaves 1."""

    def __init__(s, L, W, z0, rise, ox=.42, oy=.50, sag=.10, flare=.26, side=0):
        s.L, s.W, s.z0, s.rise, s.ox, s.oy, s.sag, s.flare = L, W, z0, rise, ox, oy, sag, flare
        s.hx, s.hy = L / 2 + ox, W / 2 + oy
        s.drop = rise * (1 + oy / (W / 2) * .72)
        v = W / 2 / s.hy                          # it has to pass over the top of the wall, not through it
        s.zr = z0 + .17 + sag * (1 - .55 * v) + s.drop * ((1 + flare) * v - flare * v * v)

    def z(s, u, v):
        return s.zr - s.drop * ((1 + s.flare) * v - s.flare * v * v) - s.sag * (1 - u * u) * (1 - .55 * v) + .05 * u ** 4

    def at(s, u, v, side):
        return Vector((u * s.hx, side * v * s.hy, s.z(u, v)))

    def normal(s, u, v, side):
        e = .01
        d = (s.at(u + e, v, side) - s.at(u - e, v, side)).cross(s.at(u, v + e, side) - s.at(u, v - e, side)).normalized()
        return d if d.z > 0 else -d

    def under(s, y):
        """Height of the roof's lower side above a point of the gable wall."""
        return s.z(1, min(1, abs(y) / s.hy)) - .10


class Lean(Roof):
    """One slope against a wall: the high edge at y = 0, falling towards +Y."""

    def __init__(s, L, depth, high, low, sag=.05):
        s.hx, s.hy, s.high, s.low, s.sag, s.zr = L / 2, depth, high, low, sag, high

    def z(s, u, v):
        return lerp(s.high, s.low, v) - s.sag * (1 - u * u) * math.sin(math.pi * (.25 + .6 * v))


def shingles(m, tiles, rf, cols, r, step=.30, wide=.36, moss=0.0, sides=(1, -1), wood=DARKOAK, cap=None, thick=.034):
    """Hand-split shingles over a boarded roof."""
    n = 14
    for side in sides:                             # boards underneath, so that no light gets in
        for i in range(n):
            u0, u1 = lerp(-1, 1, i / n), lerp(-1, 1, (i + 1) / n)
            for j in range(6):
                v0, v1 = j / 6, (j + 1) / 6
                P = [rf.at(u, v, side) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
                N = rf.normal((u0 + u1) / 2, (v0 + v1) / 2, side)
                quad(m, *P, shade(cols[0], .62), "toon", N)
                quad(m, *[p - N * .10 for p in P], shade(wood, .8), "wood", -N)
        for i in range(n):                         # edge at the eaves
            a, b = (rf.at(lerp(-1, 1, (i + e) / n), 1, side) for e in (0, 1))
            quad(m, a, b, b - Z * .11, a - Z * .11, wood, "wood", (0, side, 0))
        slope = sum((rf.at(0, (i + 1) / 20, side) - rf.at(0, i / 20, side)).length for i in range(20))
        rows = round(slope / step)
        for k in range(rows):
            v1 = 1.012 - k / rows
            v0 = max(-.01, v1 - 1.55 / rows)
            num = round(rf.hx * 2 / wide)
            for c in range(-1, num + 1):
                w = wide * r.uniform(.84, .97) / rf.hx / 2
                u = -1 + (c + .5 + .5 * (k % 2)) * 2 / num
                if u - w < -1.03 or u + w > 1.03:
                    w = min(1.02 - abs(u), w)
                    if w < .02:
                        continue
                dv = r.uniform(-.012, .012)
                lift = r.uniform(.034, .062)
                col = shade(r.choice(cols), r.uniform(.86, 1.10))
                if moss and r.random() < moss * (.35 + .65 * (1 - k / rows)):
                    col = mix(col, r.choice(("#7f9a4e", "#93ab58", "#6d8848")), r.uniform(.35, .85))
                shape = [(-1, 0, .012, .50), (1, 0, .012, .50), (1, .82, lift, .92), (.66, 1.0, lift, 1), (-.66, 1.0, lift, 1), (-1, .82, lift, .92)]
                pts = []
                for x, y, l, ao in shape:
                    uu, vv = u + x * w, lerp(v0, v1 + dv, y)
                    pts.append((rf.at(uu, vv, side) + rf.normal(uu, vv, side) * l, ao))
                N = rf.normal(u, (v0 + v1) / 2, side)
                order = pts if (pts[1][0] - pts[0][0]).cross(pts[3][0] - pts[0][0]).dot(N) > 0 else pts[::-1]
                tiles.face([tiles.vert(p, col, ao=a) for p, a in order], "toon_plain", False)
                ctr = sum((p for p, _ in pts), Vector()) / 6
                for i in range(1, 5 if k else 6):
                    a, b = pts[i][0], pts[(i + 1) % 6][0]
                    quad(tiles, a, b, b - N * thick, a - N * thick, shade(col, .66), "toon_plain", (a + b) / 2 - ctr, .75)
    for i in range(round(rf.hx * 2 / .34)):       # ridge
        nr = round(rf.hx * 2 / .34)
        u0, u1 = lerp(-1.02, 1.02, i / nr), lerp(-1.02, 1.02, (i + 1.18) / nr)
        a, b = rf.at(u0, 0, 1), rf.at(min(1.03, u1), 0, 1)
        beam(tiles, a + Z * .050, b + Z * .075, .30, .10, cap or shade(cols[0], .86), mat="toon_plain", r=r, rings=1, ch=.35)
    barge(m, rf, wood, r, sides)


def barge(m, rf, wood, r, sides=(1, -1), w=.055, d=.20, lift=.03):
    """The boards that finish a gable."""
    for u in (-1, 1):
        for side in sides:
            pts = [rf.at(u, v, side) + Vector((u * w * .5, 0, lift)) for v in (0, .25, .5, .75, 1.0)]
            for a, b in zip(pts, pts[1:]):
                beam(m, a, b + (b - a) * .04, w, d, wood, up=Z, r=r, rings=1)


def thatch(m, rf, r, col="#dcb765", seed=0, thick=.17, sides=(1, -1)):
    """A roof like a good haircut."""
    s = Soft(.095, .16)
    for side in sides:
        n = 6
        pts = [rf.at(0, v, side) + Z * thick * .55 for v in np.linspace(0, 1.0, n + 1)]
        for a, b in zip(pts, pts[1:]):
            c = (a + b) / 2
            d = b - a
            s.slab(c, (rf.hx + .02, d.length / 2 + .10, thick), col, rot=(math.degrees(math.atan2(d.z, d.y)), 0, 0), r=thick * .92, k=.10)
    a, b = rf.at(-.98, 0, 1), rf.at(.98, 0, 1)
    s.limb([a + Z * .20, rf.at(0, 0, 1) + Z * .20, b + Z * .20], [.20, .17, .20], shade(col, .86), k=.05)
    s.warp = lambda q: -rf.sag * np.clip(q[..., 0] / rf.hx, -1, 1) ** 2 * .75 + .020 * np.sin(q[..., 0] * 6.1 + 2.0 * np.sin(q[..., 0] * 2.3 + seed))

    def straw(P, N, C):
        x, y, z = P[:, 0], np.abs(P[:, 1]), P[:, 2]
        k = fuzz(np.stack([x * 6, y * .9, z * .0], -1), 1.0, seed)
        C = blend(C, "#b98d45", .55 * ramp(k, .55, .80))
        C = blend(C, "#f3dc95", .50 * ramp(k, .42, .18))
        lay = (y / rf.hy * 4.2 + .10 * fuzz(np.stack([x * 5, y * 0, z * 0], -1), 1.0, seed + 3)) % 1
        C = blend(C, "#8f6832", .62 * ramp(lay, .86, .97) * (N[:, 2] > .1))
        C = blend(C, "#f6e2a4", .30 * ramp(lay, .20, .02) * (N[:, 2] > .1))
        green = fuzz(P, .75, seed + 5) * .7 + fuzz(P, 3.2, seed + 6) * .3
        C = blend(C, "#7f9a4e", .72 * ramp(green, .60, .66) * (N[:, 2] > .25))
        C = blend(C, "#9db35a", .60 * ramp(green, .68, .72) * (N[:, 2] > .25))
        rim = np.abs(z - (rf.zr + .24 - rf.sag * (1 - (x / rf.hx) ** 2) * .8)) < .16
        C = blend(C, "#8d6533", .6 * rim * ramp(np.abs(((x * 2.2) % 1) - .5), .34, .44))
        return blend(C, "#80602f", ramp(N[:, 2], .0, -.5) * .8)
    s.paint.append(straw)
    s.build(m, "thatch", uv=lambda p: (abs(p.y) * 1.25, p.x * 1.5))
    for side in sides:                             # the trimmed edge is never quite trimmed
        n = round(rf.hx * 2 / .055)
        for i in range(n):
            u = lerp(-.99, .99, (i + r.random()) / n)
            p = rf.at(u, 1.0, side) + Vector((0, side * r.uniform(.02, .10), -r.uniform(.02, .09)))
            q = p + Vector((r.uniform(-.04, .04), side * r.uniform(.0, .05), -r.uniform(.10, .21)))
            w = r.uniform(.014, .026)
            c = shade(r.choice(("#dcb765", "#b98d45", "#f0d790", "#9a7238")), r.uniform(.9, 1.05))
            f = [m.vert(p - X * w, c), m.vert(p + X * w, c), m.vert(q, shade(c, .85))]
            m.face(f if side < 0 else f[::-1], "toon_plain", False)


# ------------------------------------------------------------ doors and windows
def face_at(M, side, L, W, u, z):
    """A frame on a wall: X to the right, Z up, -Y out of the wall."""
    p, yaw = {"F": ((u, -W / 2, z), 0), "B": ((-u, W / 2, z), 180), "R": ((L / 2, u, z), 90), "L": ((-L / 2, -u, z), -90)}[side]
    return M @ xf(p, (0, 0, yaw))


def window(m, F, w=.80, h=.95, col=OAK, shutters=None, box=None, r=random, cross=(1, 1), sill=True, arch=0.0):
    t = MB("t")
    n = 5
    for i in range(n):
        for j in range(n):
            f = lambda i, j: Vector((lerp(-w / 2, w / 2, i / n), -.030, lerp(-h / 2, h / 2, j / n)))
            c = [mix("#ffcf78", "#bfe0e8", smooth(-.7, .8, (q.z / h * 2) + (q.x / w) * .8)) for q in (f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1))]
            quad(t, f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1), c, "window", (0, -1, 0))
    k = .095
    for z in (-h / 2, h / 2):
        beam(t, (-w / 2 - k, -.055, z), (w / 2 + k, -.055, z), k, k * 1.25, col, r=r, rings=2)
    for x in (-w / 2, w / 2):
        beam(t, (x, -.05, -h / 2), (x, -.05, h / 2), k, k, col, r=r, rings=2)
    for i in range(cross[0]):
        x = lerp(-w / 2, w / 2, (i + 1) / (cross[0] + 1))
        beam(t, (x, -.045, -h / 2), (x, -.045, h / 2), .042, .04, col, r=r, rings=1)
    for i in range(cross[1]):
        z = lerp(-h / 2, h / 2, (i + 1) / (cross[1] + 1))
        beam(t, (-w / 2, -.045, z), (w / 2, -.045, z), .042, .04, col, r=r, rings=1)
    if sill:
        beam(t, (-w / 2 - .17, -.11, -h / 2 - .06), (w / 2 + .17, -.11, -h / 2 - .06), .20, .06, shade(col, 1.1), r=r, rings=2)
    if shutters:
        for s in (-1, 1):
            sw = w * .52
            c = s * (w / 2 + sw / 2 + .10)
            for i in range(3):
                x = c + (i - 1) * sw / 3
                t.box((x, -.052, 0), (sw / 3 - .012, .045, h + .06), shade(shutters, r.uniform(.94, 1.05)), bevel=.012, mat="toon")
            for z in (-h * .30, h * .30):
                t.box((c, -.082, z), (sw * .94, .03, .07), shade(shutters, .82), bevel=.01, mat="toon")
            for q in range(5):                    # a little cut-out heart that is really a leaf
                a = TAU * q / 5
                t.ball((c + .030 * math.cos(a), -.074, .02 + .042 * math.sin(a)), (.020, .010, .026), shade(shutters, .55), 6, 5, mat="toon_plain")
    if box:
        flowerbox(t, (0, -.24, -h / 2 - .20), w + .25, box, r)
    m.add(t, F)


BLOOMS = {"red": "leaves_bloom_red", "gold": "leaves_bloom_gold", "blue": "leaves_bloom_blue", "white": "leaves_bloom_white"}


def blossoms(m, c, spread, n, kinds, r, size=.042):
    """Little five-petalled heads; the season decides whether they are out."""
    for i in range(n):
        p = Vector(c) + Vector((r.uniform(-1, 1) * spread[0], r.uniform(-1, 1) * spread[1], r.uniform(-.3, 1) * spread[2]))
        mat = BLOOMS[r.choice(kinds)]
        f = Vector((r.uniform(-.5, .5), r.uniform(-1, -.1), r.uniform(.3, 1))).normalized()
        u = f.orthogonal().normalized()
        v = f.cross(u)
        dice = r.uniform(.1, .95)
        k = size * r.uniform(.8, 1.25)
        for q in range(5):
            a, b = TAU * q / 5, TAU * (q + .5) / 5
            d0, d1, d2 = (u * math.cos(z) + v * math.sin(z) for z in (a, b, TAU * (q + 1) / 5))
            ids = [m.vert(x, (br, .25, dice)) for x, br in ((p, .62), (p + d0 * k * .52 + f * .004, .92), (p + d1 * k + f * .012, 1.0), (p + d2 * k * .52 + f * .004, .92))]
            m.face(ids, mat, False)


def greens(m, c, rad, n, r, size=.17, mat="leaves_bush", stretch=(1, 1, 1)):
    for i in range(n):
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), abs(r.gauss(0, .8)) + .1)).normalized()
        p = Vector(c) + Vector((d.x * rad * stretch[0], d.y * rad * stretch[1], d.z * rad * stretch[2])) * r.uniform(.4, 1)
        card(m, p, (d + Vector((0, -.3, .2))).normalized(), size * r.uniform(.8, 1.2), mat, d, r.uniform(.82, 1.05), .25, spin=r.uniform(0, 6), dice=r.uniform(.05, .95))


def flowerbox(m, c, w, kinds, r):
    c = Vector(c)
    m.box(c, (w, .22, .17), OAK, bevel=.02, mat="wood", taper=1.06)
    m.box(c + Vector((0, 0, .075)), (w - .05, .17, .03), "#5a4034", bevel=.005, mat="toon_plain")
    for i in range(max(3, round(w / .16))):
        x = lerp(-w / 2 + .08, w / 2 - .08, (i + .5) / max(3, round(w / .16)))
        greens(m, c + Vector((x, -.01, .10)), .12, 5, r, .11)
    blossoms(m, c + Vector((0, -.04, .20)), (w / 2 - .03, .10, .09), round(w * 20), kinds, r)


def door(m, F, w=.92, h=1.95, col="#5f8a86", frame=DARKOAK, r=random, round_=True, step=True, pane=True):
    t = MB("t")
    n = 5
    rise = w * .30 if round_ else 0
    top = lambda x: h - rise + rise * math.sqrt(max(0, 1 - (x / (w / 2)) ** 2)) if round_ else h
    for i in range(n):
        x0, x1 = lerp(-w / 2, w / 2, i / n) + .006, lerp(-w / 2, w / 2, (i + 1) / n) - .006
        poly = [(x0, .02), (x1, .02), (x1, top(x1)), ((x0 + x1) / 2, top((x0 + x1) / 2)), (x0, top(x0))]
        t.prism(poly, .06, shade(col, r.uniform(.92, 1.06)), lambda x, y, d: (x, -.045 - d, y), mat="toon")
    for z in (.38, h - rise - .22):
        t.box((-.06, -.085, z), (w * .80, .025, .075), "#4a4048", bevel=.01, mat="toon")
        t.ball((w * .34 - .06, -.10, z), (.028, .016, .028), "#4a4048", 8, 6)
    t.ball((w * .34, -.115, h * .48), (.036, .036, .036), "#e2b04a", 12, 8)
    if pane:
        for i in range(8):
            a, b = TAU * i / 8, TAU * (i + 1) / 8
            q = lambda a, k: Vector((math.cos(a) * k, -.082, h * .72 + math.sin(a) * k))
            quad(t, q(a, 0), q(a, .13), q(b, .13), q(b, 0), "#ffcf78", "window", (0, -1, 0))
            beam(t, q(a, .145), q(b, .145), .05, .04, frame, r=r, rings=1, wob=0, up=Y)
    k = .15
    for x in (-w / 2 - k / 2, w / 2 + k / 2):
        beam(t, (x, -.05, 0), (x, -.05, h - rise), k, k * 1.1, frame, r=r)
    if round_:
        arc = [Vector((math.cos(a) * (w / 2 + k / 2), -.05, h - rise + math.sin(a) * (rise + k / 2))) for a in np.linspace(math.pi, 0, 8)]
        for a, b in zip(arc, arc[1:]):
            beam(t, a, b + (b - a) * .08, k * 1.1, k, frame, up=Y, r=r, rings=1, wob=0)
    else:
        beam(t, (-w / 2 - k, -.05, h + k / 2), (w / 2 + k, -.05, h + k / 2), k, k * 1.2, frame, r=r)
    if step:
        g = F.translation.z                        # the sill is this high above the ground, and stones lie on the ground
        for i in range(3):
            top_ = min(.13, g * .5 + .04)
            pebble(t, ((i - 1) * .42, -.52 - r.uniform(0, .06), top_ / 2 - .05 - g), (.27, .22, top_ / 2 + .05), r.choice(STONE), r)
        up = g + .035
        pebble(t, (0, -.20, up / 2 - .05 - g), (.64, .26, up / 2 + .05), STONE[2], r)
    m.add(t, F)


def timbers(m, L, W, z0, H, rf, r, col=DARKOAK, posts=(), knees=(), back=(0,)):
    """The frame that holds the plaster. posts: where the front has uprights;
    knees: which front corners (-1, 1) have room for a short brace."""
    e = .035
    x, y = L / 2 + e, W / 2 + e
    for sx in (-1, 1):
        for sy in (-1, 1):
            post(m, sx * (x - .04), sy * (y - .04), z0, H + .05, .20, col, r)
    for sy, ups, ks in ((-1, posts, knees), (1, back, (-1, 1))):
        beam(m, (-x, sy * y, H), (x, sy * y, H), .10, .18, col, r=r)
        beam(m, (-x, sy * y, z0 + .07), (x, sy * y, z0 + .07), .10, .16, col, r=r)
        for u in ups:
            post(m, u, sy * y, z0, H, .13, col, r)
        for k in ks:
            beam(m, (k * x * .985, sy * y, H - .80), (k * (x - .62), sy * y, H - .09), .08, .11, col, up=(0, 1, 0), r=r)
    q, top = W * .30, rf.under(0) - .05
    for sx in (-1, 1):
        beam(m, (sx * x, -y, H), (sx * x, y, H), .10, .17, col, r=r)
        beam(m, (sx * x, -y, z0 + .07), (sx * x, y, z0 + .07), .10, .16, col, r=r)
        for sy in (-1, 1):
            post(m, sx * x, sy * q, z0, H, .13, col, r)
            beam(m, (sx * x, sy * y * .98, H - 1.05), (sx * x, sy * q, H - .1), .08, .11, col, up=(1, 0, 0), r=r)
            u = W * .165
            beam(m, (sx * x, sy * u, H), (sx * x, sy * u, rf.under(u) - .02), .11, .10, col, r=r)
            beam(m, (sx * x, sy * W * .40, H + .02), (sx * x, sy * u, lerp(H, rf.under(u), .72)), .09, .08, col, up=(1, 0, 0), r=r)
        z = lerp(H, top, .66)
        w = W / 2 * .34
        beam(m, (sx * x, -w * .86, z), (sx * x, w * .86, z), .09, .12, col, r=r)


def chimney(m, x, y, z0, z1, r, w=.72, d=.62, cols=STONE, lean=0.0):
    """Returns where the smoke comes out."""
    t = MB("t")
    hh = z1 - z0
    t.box((0, 0, hh / 2), (w - .12, d - .12, hh), "#6f6868", bevel=.01, mat="wall")
    for a, b, o in (((-w / 2, -d / 2), (w / 2, -d / 2), (0, -1)), ((w / 2, -d / 2), (w / 2, d / 2), (1, 0)), ((w / 2, d / 2), (-w / 2, d / 2), (0, 1)), ((-w / 2, d / 2), (-w / 2, -d / 2), (-1, 0))):
        masonry(t, a, b, 0, hh, o, r, (.36, .22), .13, cols)
    t.box((0, 0, hh + .05), (w + .18, d + .18, .12), STONE[2], bevel=.035)
    t.lathe([(.15, hh + .10), (.17, hh + .30), (.20, hh + .33), (.20, hh + .38), (.12, hh + .38), (.11, hh + .2)], "#b86a48", 12, cap0=False, cap1=False)
    M = xf((x, y, z0), (lean, lean * .6, 0))
    m.add(t, M)
    return M @ Vector((0, 0, hh + .45))


# ================================================================ loose things
def barrel(r=random, col=OAK, fill=None, h=.86, rad=.31):
    m = MB("barrel")
    n = 14
    for i in range(n):
        a, b = TAU * i / n + .012, TAU * (i + 1) / n - .012
        c = shade(col, r.uniform(.86, 1.08))
        for j in range(5):
            z0, z1 = j / 5, (j + 1) / 5
            R = lambda z: rad * (1 + .17 * (1 - (2 * z - 1) ** 2))
            q = [Vector((math.cos(t) * R(z), math.sin(t) * R(z), z * h)) for t, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
            quad(m, *q, c, "wood", (q[0] + q[1]) / 2 * 1.0 - Vector((0, 0, z0 * h)))
    m.cyl((0, 0, .03), rad * .98, h - (.08 if not fill else .10), shade(col, .7) if not fill else fill, 14, mat="wood" if not fill else "toon_plain")
    for z in (.10, .30, .70, .90):
        R = rad * (1 + .17 * (1 - (2 * z - 1) ** 2)) + .010
        m.rings([[Vector((math.cos(TAU * i / 18) * R, math.sin(TAU * i / 18) * R, z * h + dz)) for i in range(18)] for dz in (-.028, .028)], "#5d555e", cap0=False, cap1=False)
    return m


def crate(r=random, w=.62, h=.46, col=PALEWOOD, fill=None):
    m = MB("crate")
    m.box((0, 0, h * .46), (w - .08, w - .08, h * .86), shade(col, .55), bevel=.01, mat="wood")
    for s in (-1, 1):
        for k in range(3):
            z = h * (k + .5) / 3
            c = shade(col, r.uniform(.9, 1.06))
            m.box((0, s * (w / 2 - .02), z), (w, .035, h / 3 - .02), c, bevel=.008, mat="wood")
            m.box((s * (w / 2 - .02), 0, z), (.035, w - .07, h / 3 - .02), shade(c, .95), bevel=.008, mat="wood")
        for q in (-1, 1):
            m.box((s * (w / 2 - .03), q * (w / 2 + .010), h / 2), (.07, .03, h + .02), shade(col, .9), bevel=.008, mat="wood")
    if fill:
        for i in range(26):
            m.ball((r.uniform(-.21, .21) * w / .62, r.uniform(-.21, .21) * w / .62, h * .88 + r.uniform(0, .07)), .056 * r.uniform(.85, 1.15), shade(r.choice(fill), r.uniform(.92, 1.08)), 10, 7)
    return m


def lantern(h=.34, arm=None):
    """Hangs from its top at the origin, or from a bracket on a wall."""
    m = MB("lantern")
    z = 0
    if arm:
        beam(m, (0, .02, .12), (0, -arm, .12), .05, .05, "#4a4048", mat="toon", wob=0)
        beam(m, (0, .0, -.12), (0, -arm * .7, .10), .035, .035, "#4a4048", mat="toon", wob=0)
        m.box((0, .01, 0), (.09, .03, .34), "#4a4048", bevel=.01)
    y = -arm if arm else 0
    m.tube([(0, y, .11), (0, y, .02)], [.010, .010], "#4a4048", 6)
    m.lathe([(.012, z + .03), (.050, z), (.118, z - .055), (.110, z - .070)], "#4a4048", 6, c=(0, y, 0))
    m.lathe([(.088, z - .075), (.088, z - .075 - h * .62)], "#ffdf94", 6, c=(0, y, 0), mat="lamp")
    for i in range(6):
        a = TAU * i / 6
        m.tube([(math.cos(a) * .094, y + math.sin(a) * .094, z - .07), (math.cos(a) * .094, y + math.sin(a) * .094, z - .08 - h * .62)], [.009, .009], "#4a4048", 5)
    m.lathe([(.108, z - .078 - h * .62), (.112, z - .10 - h * .62), (.06, z - .13 - h * .62), (.01, z - .15 - h * .62)], "#4a4048", 6, c=(0, y, 0))
    return m


def bench(r=random, L=1.5, col=OAK, back=True, h=.44):
    m = MB("bench")
    for i in range(3):
        beam(m, (-L / 2, (i - 1) * .145, h - .03), (L / 2, (i - 1) * .145, h - .03), .135, .055, col, r=r, ch=.15)
    for x in (-L * .38, L * .38):
        beam(m, (x, -.17, h - .07), (x - .02, -.20, 0), .09, .09, shade(col, .85), r=r)
        beam(m, (x, .17, h - .07), (x, .21, 0), .09, .09, shade(col, .85), r=r)
        beam(m, (x, -.2, h - .09), (x, .2, h - .09), .07, .07, shade(col, .85), r=r)
        if back:
            beam(m, (x, .20, h - .05), (x, .30, h + .52), .075, .06, shade(col, .85), r=r)
    if back:
        for z in (.22, .42):
            beam(m, (-L / 2, .235 + z * .13, h + z), (L / 2, .235 + z * .13, h + z), .035, .13, col, r=r, up=Z)
    return m


def stool(r=random, col=PALEWOOD, h=.44):
    m = MB("stool")
    m.cyl((0, 0, h - .06), .19, .06, col, 14, mat="wood", bevel=.012)
    for i in range(3):
        a = TAU * i / 3 + .5
        beam(m, (math.cos(a) * .11, math.sin(a) * .11, h - .06), (math.cos(a) * .19, math.sin(a) * .19, 0), .05, .05, shade(col, .85), r=r, rings=1)
    return m


def table(r=random, L=1.3, W=.75, h=.74, col=PALEWOOD):
    m = MB("table")
    n = round(W / .17)
    for i in range(n):
        y = lerp(-W / 2, W / 2, (i + .5) / n)
        beam(m, (-L / 2, y, h - .03), (L / 2, y, h - .03), W / n - .008, .055, col, r=r, ch=.12)
    for x in (-L * .40, L * .40):
        for y in (-W * .36, W * .36):
            beam(m, (x, y, h - .06), (x * 1.04, y * 1.08, 0), .085, .085, shade(col, .85), r=r, rings=1)
        beam(m, (x, -W * .4, h - .10), (x, W * .4, h - .10), .06, .08, shade(col, .85), r=r, rings=1)
    return m


def cup(col="#e9e2d2", tea="#8a4a2a", rad=.042, h=.075):
    m = MB("cup")
    m.lathe([(rad * .62, 0), (rad * .86, h * .25), (rad, h * .72), (rad * 1.02, h), (rad * .90, h), (rad * .86, h * .80)], col, 16, cap1=False)
    m.cyl((0, 0, h * .78), rad * .88, .001, tea, 14)
    m.tube([(rad * .9, 0, h * .85), (rad * 1.7, 0, h * .75), (rad * 1.6, 0, h * .35), (rad * .8, 0, h * .25)], [.006, .007, .007, .006], col, 6, 10)
    return m


def basket(r=random, rad=.21, h=.19, col="#c99a5a", fill=None, n=14):
    m = MB("basket")
    rows = 5
    for k in range(rows):
        z0, z1 = h * k / rows, h * (k + 1) / rows
        R = lambda z: rad * (.78 + .28 * (z / h) ** .7)
        for i in range(16):
            a, b = TAU * i / 16, TAU * (i + 1) / 16
            o = .007 if (i + k) % 2 else -.004
            q = [Vector((math.cos(t) * (R(z) + o), math.sin(t) * (R(z) + o), z)) for t, z in ((a, z0), (b, z0), (b, z1), (a, z1))]
            quad(m, *q, shade(col, 1.08 if (i + k) % 2 else .84), "wood", Vector((math.cos((a + b) / 2), math.sin((a + b) / 2), 0)))
    m.rings([[Vector((math.cos(TAU * i / 16) * (rad * 1.07 + dx), math.sin(TAU * i / 16) * (rad * 1.07 + dx), h + dz)) for i in range(16)] for dx, dz in ((0, -.012), (.016, 0), (0, .014), (-.016, 0))], shade(col, .85), "wood", False, False)
    m.cyl((0, 0, 0), rad * .78, h * .72, shade(col, .5), 14, r2=rad * .98, mat="wood")
    if fill:
        for i in range(n):
            a, q = r.uniform(0, TAU), math.sqrt(r.random()) * rad * .78
            m.ball((math.cos(a) * q, math.sin(a) * q, h * .92 + r.uniform(0, .04)), rad * .26 * r.uniform(.85, 1.1), shade(r.choice(fill), r.uniform(.92, 1.08)), 10, 7)
    return m


def loaf(r=random, L=.26, w=.12, col="#d98f45"):
    s = Soft(.018, .02)
    s.limb([(-L * .36, 0, w * .42), (0, 0, w * .50), (L * .36, 0, w * .42)], [w * .40, w * .52, w * .40], col)
    s.warp = lambda q: .006 * np.sin(q[..., 0] * 60)
    s.paint.append(lambda P, N, C: blend(blend(C, "#f6dca6", ramp(np.sin((P[:, 0] + P[:, 1] * .5) * 74), .72, .95) * (P[:, 2] > w * .60)), "#a85f2c", .5 * ramp(N[:, 2], .2, -.4)))
    m = MB("loaf")
    s.build(m, "toon")
    return m


def pot(col="#c8703f", rad=.17, h=.26, soil=True, plant=None, r=random):
    m = MB("pot")
    m.lathe([(rad * .62, 0), (rad * .92, h * .55), (rad, h * .86), (rad * 1.12, h * .87), (rad * 1.12, h), (rad * .94, h), (rad * .92, h * .85)], col, 16, cap1=False)
    m.cyl((0, 0, h * .84), rad * .93, .004, "#5a4034", 14, mat="toon_plain")
    if plant:
        greens(m, (0, 0, h * 1.05), rad * 1.15, 14, r, rad * .85)
        blossoms(m, (0, 0, h * 1.35), (rad, rad, rad * .9), 14, plant, r)
    return m


def wheel(rad=.55, spokes=9, col=OAK, r=random, hub="#e2b04a", mended=False):
    """Stands in the XZ plane, centre at the origin."""
    m = MB("wheel")
    n = 26
    prof = [(rad - .085, -.045), (rad, -.050), (rad, .050), (rad - .085, .045)]
    rows = [[Vector((math.cos(TAU * i / n) * R, y, math.sin(TAU * i / n) * R)) for R, y in prof] for i in range(n)]
    for i in range(n):
        q = (i + 1) % n
        c = shade(col, r.uniform(.9, 1.06) if not mended or i not in (3, 4, 5) else 1.35)
        for j in range(4):
            k = (j + 1) % 4
            mid = (rows[i][j] + rows[i][k]) / 2
            ctr = sum(rows[i], Vector()) / 4
            quad(m, rows[i][j], rows[i][k], rows[q][k], rows[q][j], c if j != 1 else "#5d555e", "wood", mid - ctr)
    for i in range(spokes):
        a = TAU * i / spokes
        beam(m, (math.cos(a) * .06, 0, math.sin(a) * .06), (math.cos(a) * (rad - .06), 0, math.sin(a) * (rad - .06)), .055, .05, shade(col, 1.1 if not mended or i != 1 else 1.4), up=Y, r=r, rings=1)
    m.cyl((0, .085, 0), .085, .17, shade(col, .9), 14, mat="wood", rot=(90, 0, 0), bevel=.015)
    m.cyl((0, -.085, 0), .045, .03, hub, 12, rot=(90, 0, 0), bevel=.008)
    return m


def ladder(L=3.2, w=.44, r=random, col=PALEWOOD):
    m = MB("ladder")
    for x in (-w / 2, w / 2):
        beam(m, (x, 0, 0), (x * .82, 0, L), .06, .075, col, r=r)
    for i in range(int(L / .31)):
        z = .24 + i * .31
        beam(m, (-w / 2, 0, z), (w / 2, 0, z), .042, .042, shade(col, 1.06), r=r, rings=1)
    return m


def woodpile(n=5, L=.62, r=random):
    m = MB("woodpile")
    for k in range(n):
        for i in range(n * 2 - k):
            x = (i - (n * 2 - k - 1) / 2) * .165
            q = .078 * r.uniform(.85, 1.08)
            c = Vector((x + r.uniform(-.01, .01), r.uniform(-.03, .03), .085 + k * .142))
            m.cyl(c + Vector((0, -L / 2, 0)), q, L, shade("#7a5a44", r.uniform(.85, 1.1)), 9, mat="bark", rot=(-90, 0, 0))
            for y in (-L / 2 - .001, L / 2 + .001):
                m.cyl(c + Vector((0, y - (.0 if y > 0 else .006), 0)), q * .86, .006, "#e2bd86", 9, mat="wood", rot=(-90, 0, 0))
    return m


def sign(kind, r=random):
    """A hanging board with a picture, for people who are in a hurry or cannot read."""
    m = MB("sign")
    beam(m, (0, .04, .52), (0, -.82, .52), .06, .06, "#4a4048", mat="toon", wob=0)
    beam(m, (0, .02, .20), (0, -.42, .50), .04, .04, "#4a4048", mat="toon", wob=0)
    for y in (-.24, -.68):
        m.tube([(0, y, .50), (0, y, .38)], [.008, .008], "#4a4048", 5)
    oval = [(math.cos(a) * .30, math.sin(a) * .215) for a in np.linspace(0, TAU, 21)[:-1]]
    m.prism(oval, .05, "#f1ddb0", lambda x, y, d: (d, -.46 + x, .16 + y), mat="wood", side=DARKOAK)
    rim = [Vector((0, -.46 + x, .16 + y)) for x, y in oval]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        beam(m, a, b, .075, .035, DARKOAK, up=X, r=r, rings=1, wob=0)
    for s in (-1, 1):
        at = lambda x, y, d=0: (s * (.030 + d), -.46 - x * s, .16 + y)
        flat = lambda poly, col, dep=.012: m.prism(poly if s > 0 else poly[::-1], dep, col, lambda x, y, d: at(x, y, d), mat="toon_plain")
        ring = lambda cx, cy, rr, n=12, sq=1.0: [(cx + math.cos(a) * rr, cy + math.sin(a) * rr * sq) for a in np.linspace(0, TAU, n + 1)[:-1]]
        if kind == "loaf":
            flat(ring(0, -.01, .17, 16, .62), "#cf8640")
            for x in (-.08, 0, .08):
                flat([(x - .035, -.05), (x - .012, -.05), (x + .035, .06), (x + .012, .06)], "#f6dca6", .018)
        elif kind == "hammer":
            flat([(-.022, -.15), (.022, -.15), (.022, .06), (-.022, .06)], "#8a5d3f")
            flat([(-.12, .03), (.10, .03), (.14, .08), (.10, .13), (-.12, .13)], "#6a6672", .016)
        elif kind == "leaf":
            flat([(0, -.15), (.07, -.07), (.10, .02), (.07, .10), (0, .16), (-.07, .10), (-.10, .02), (-.07, -.07)], "#6f9a4e")
            flat([(-.008, -.17), (.008, -.17), (.005, .12), (-.005, .12)], "#dbe8a8", .018)
        elif kind == "yarn":
            flat(ring(-.02, 0, .125), "#c9503c")
            for k in (-.06, -.02, .02):
                flat([(k - .06, -.08), (k - .045, -.08), (k + .075, .07), (k + .06, .08)], "#f0a58a", .018)
            flat([(.03, -.14), (.045, -.15), (.17, .13), (.155, .14)], "#e9dcb8", .022)
        elif kind == "coin":
            flat(ring(0, 0, .13), "#e2b04a")
            flat(ring(0, 0, .088), "#f6d882", .018)
            flat([(0, -.05), (.05, 0), (0, .05), (-.05, 0)], "#c98f2e", .024)
        elif kind == "bowl":
            flat([(-.15, .03), (-.12, -.06), (-.05, -.11), (.05, -.11), (.12, -.06), (.15, .03)], "#a8683c")
            flat([(-.16, .03), (.16, .03), (.16, .058), (-.16, .058)], "#d39a5e", .018)
        else:
            import quarters
            for i, (poly, col) in enumerate(quarters.EMBLEMS[kind]):
                flat(poly, col, .012 + .004 * i)
    return m


def crisp(m):
    """Leaves bring their own normals, so everything else has to have some too:
    round things smooth, flat things flat."""
    geo = vertex_normals(m)
    done = []
    for idx, mat, soft in m.f:
        if soft or any(m.n[i] for i in idx):
            for i in idx:
                m.n[i] = m.n[i] or geo[i]
            done.append((idx, mat, True))
            continue
        a, b, c, d = m.v[idx[0]], m.v[idx[1]], m.v[idx[2]], m.v[idx[-1]]
        n = ((b - a).cross(c - a) + (c - a).cross(d - a)).normalized()
        new = []
        for i in idx:
            new.append(m.vert(m.v[i], (0, 0, 0), m.w[i], n, m.uv[i], m.uv2[i], m.ao[i]))
            m.c[-1] = m.c[i]
        done.append((tuple(new), mat, True))
    used = sorted({i for f in done for i in f[0]})
    where = {k: j for j, k in enumerate(used)}
    for name in ("v", "c", "w", "uv", "n", "uv2", "ao"):
        old = getattr(m, name)
        setattr(m, name, [old[k] for k in used])
    m.f = [(tuple(where[i] for i in idx), mat, soft) for idx, mat, soft in done]
    m.custom_normals = True


# ====================================================================== a site
class Site:
    def __init__(s, name, seed=1):
        s.name, s.r = name, random.Random(seed)
        s.m, s.t = MB("Main"), MB("Tiles")
        s.solid, s.marks, s.roofs, s.lids = [], {}, [], []

    def put(s, thing, at=(0, 0, 0), yaw=0, scale=1.0, tilt=(0, 0), solid=None):
        s.m.add(thing, xf(at, (tilt[0], tilt[1], yaw), scale))
        if solid:
            s.wall(at[0], at[1], solid[0], solid[1], solid[2] if len(solid) > 2 else 1.0, yaw)

    def wall(s, x, y, hw, hd, h=3.0, yaw=0):
        s.solid.append([round(v, 3) for v in (x, -y, hw, hd, h, yaw)])

    def lid(s, *corners):
        """Four corners of something overhead that the camera must not end up inside."""
        s.lids.append([round(v, 3) for p in corners for v in (p[0], p[2], -p[1])])

    def roofed(s, rf, M=None, sides=(1, -1)):
        for side in sides:                         # two flat pieces for every slope
            for v0, v1 in ((0, .5), (.5, 1)):
                s.lid(*((M or Matrix()) @ rf.at(u, v, side) for u, v in ((-1, v0), (1, v0), (1, v1), (-1, v1))))

    def mark(s, name, p, yaw=0):
        """A place with a direction. yaw 0 looks towards -Y, out of the front door."""
        s.marks[name] = [round(p[0], 3), round(p[2], 3), round(-p[1], 3), yaw]

    def lamp(s, x, y, z, arm=.26):
        """A lantern on a wall that faces the front."""
        s.put(lantern(arm=arm), (x, y, z))
        s.mark(f"light_{sum(k.startswith('light') for k in s.marks)}", (x, y - arm, z - .18))

    def hang(s, kind, x, y, yaw=0, h=2.25, col=DARKOAK):
        """A sign on its own post, facing the street."""
        s.m.lathe([(.15, 0), (.14, .09), (.09, .13)], STONE[1], 9, c=(x, y, 0))
        post(s.m, x, y, 0, h, .12, col, s.r)
        s.put(sign(kind, s.r), (x, y, h - .60), yaw=90 + yaw)
        s.wall(x, y, .1, .1, 2)

    def lean(s, M, L, depth, high, low, tiles, wood, moss=0.0):
        """A roof on posts against a wall, falling towards M's +Y."""
        a, tl = MB("a"), MB("b")
        rf = Lean(L, depth, high, low)
        shingles(a, tl, rf, list(tiles), s.r, moss=moss, sides=(1,), wood=wood)
        n = 5
        for i in range(n):
            u = lerp(-.93, .93, i / (n - 1))
            beam(a, rf.at(u, .02, 1) - Z * .15, rf.at(u, .97, 1) - Z * .15, .08, .10, wood, r=s.r, rings=2)
        s.m.add(a, M)
        s.t.add(tl, M)
        s.roofed(rf, M, (1,))
        c = M @ Vector((0, depth / 2, 0))
        s.roofs.append([round(v, 3) for v in (c.x, -c.y, L / 2, depth / 2, low - .3, high, math.degrees(math.atan2(M[1][0], M[0][0])))])
        return rf

    def house(s, L, W, H, rise, wall=CREAM, timber=DARKOAK, z0=.34, M=None, roof="shingles", tiles=("#b85f3f",), moss=0.0, posts=(), knees=(), back=(0,), open_=(), stone=False, sag=.10, flare=.26, ox=.42, oy=.50, wood=None, straw="#dcb765"):
        """Footing, four walls, frame and roof. open_ lists walls to leave out."""
        M = M or Matrix()
        r = s.r
        a, tl = MB("a"), MB("b")
        rf = Roof(L, W, H, rise, ox, oy, sag, flare)
        footing(a, -L / 2, L / 2, -W / 2, W / 2, z0, r)
        x, y = L / 2, W / 2
        flat = lambda t: H + .05
        gable = lambda t: max(H, rf.under(lerp(-y, y, t)))
        for k, p, q, o, top in (("F", (-x, -y), (x, -y), (0, -1), flat), ("R", (x, -y), (x, y), (1, 0), gable), ("B", (x, y), (-x, y), (0, 1), flat), ("L", (-x, y), (-x, -y), (-1, 0), gable)):
            if k in open_:
                continue
            if stone:
                plaster(a, p, q, z0 - .05, top, "#77707a", o, r=r)
                masonry(a, p, q, z0 - .02, max(top(.5), H), o, r, cols=stone, top=lambda t, f=top: f(t) - .08)
            else:
                plaster(a, p, q, z0 - .05, top, wall, o, r=r)
                plaster(a, p, q, z0 - .05, lambda t, f=top: f(t) - .01, shade(wall, .8), (-o[0], -o[1]), r=r) if open_ else None
        if timber:
            timbers(a, L, W, z0, H, rf, r, timber, posts, knees, back)
        if roof == "thatch":
            thatch(a, rf, r, straw, seed=s.r.uniform(0, 9))
        else:
            shingles(a, tl, rf, list(tiles), r, moss=moss, wood=wood or timber or DARKOAK)
        s.m.add(a, M)
        s.t.add(tl, M)
        s.roofed(rf, M)
        c = M @ Vector((0, 0, 0))
        yaw = math.degrees(math.atan2(M[1][0], M[0][0]))
        s.roofs.append([round(v, 3) for v in (c.x, -c.y, rf.hx, rf.hy, H - .2 if open_ else 0, rf.zr, yaw)])
        if not open_:
            s.wall(c.x, c.y, L / 2 + .08, W / 2 + .08, H + rise, yaw)
        return rf, M

    def finish(s, reach=.9, ground=True):
        m = s.m
        for part in (s.m, s.t):
            crisp(part)
        if ground:                                 # the ground itself darkens the foot of everything
            base = MB("Floor")
            base.fan([(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], "#888888")
            bake_ao([m, s.t, base], reach=reach, rays=22, key_mix=0, calm={"Main": 0, "Tiles": -1, "Floor": -1})
        for i in range(len(m.v)):                  # leaves keep their own brightness
            m.ao[i] = lerp(.28, 1, m.ao[i])
        for idx, mat, _ in m.f:
            if mat.startswith("leaves"):
                for i in idx:
                    m.ao[i] = 1.0
        s.m.add(s.t)
        s.m.name = s.name
        s.m.build()
        export(s.name, sub="village")
        with open(os.path.join(MODELS, "village", s.name + ".json"), "w", newline="\n") as f:
            json.dump({"solid": s.solid, "marks": s.marks, "roofs": s.roofs, "lids": s.lids}, f)


# =================================================================== buildings
def home():
    """Two people live here, and about four hundred bowls."""
    s = Site("home", 3)
    r = s.r
    L, W, H = 6.4, 4.6, 2.45
    rf, M = s.house(L, W, H, 2.35, wall="#f4e2bd", tiles=("#c8683f", "#b85a3a", "#d47a4a", "#a94f38"), moss=.16, posts=(.04, 2.3), knees=(1,))
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    door(s.m, F("F", -.75, .34), col="#4f8a86", r=r)
    window(s.m, F("F", 1.15, 1.55), shutters="#4f8a86", box=("red", "white"), r=r)
    window(s.m, F("F", -2.2, 1.55), .60, .92, shutters="#4f8a86", box=("red", "gold"), r=r)
    window(s.m, F("L", 0, 1.55), .85, .95, box=("gold", "white"), r=r)
    window(s.m, F("L", 0, 3.35), .55, .62, r=r, cross=(1, 1))
    window(s.m, F("B", 1.2, 1.6), .8, .9, shutters="#4f8a86", r=r)
    window(s.m, F("B", -1.5, 1.6), .8, .9, shutters="#4f8a86", r=r)
    s.mark("smoke", chimney(s.m, -2.1, .95, 2.2, 5.25, r))
    s.mark("door", (-.75, -3.1, .1))
    s.lamp(.04, -2.40, 2.0, .26)
    # the workshop leans against the house
    x0, x1, y0, y1 = 3.25, 6.75, -1.8, 1.8
    lean = s.lean(xf((L / 2, 0, 0), (0, 0, -90)), 4.0, 3.9, 2.64, 2.10, ("#c8683f", "#b85a3a", "#d47a4a", "#a94f38"), DARKOAK, moss=.25)
    under = lambda x: lean.z(.9, (x - L / 2) / 3.9) - .20
    for x in (4.95, x1):
        for y in (y0, y1):
            post(s.m, x, y, 0, under(x) - .02, .17, DARKOAK, r)
            s.wall(x, y, .11, .11, 2.2)
    for y in (y0, y1):
        beam(s.m, (x0 - .02, y, under(x0) - .04), (x1 + .22, y, under(x1 + .22) - .04), .13, .15, DARKOAK, r=r)
        beam(s.m, (x1, y, under(x1) - .62), (x1 - .55, y, under(x1 - .55) - .08), .08, .10, DARKOAK, up=Y, r=r)
    beam(s.m, (x1, y0 - .15, under(x1) - .05), (x1, y1 + .15, under(x1) - .05), .14, .15, DARKOAK, r=r)
    for i in range(12):                            # back wall of boards
        x = lerp(x0 + .15, x1, (i + .5) / 12)
        beam(s.m, (x, y1 + .02, 0), (x, y1 + .02, under(x)), .27, .05, shade(PALEWOOD, .92), up=Y, r=r)
    s.wall(5.0, y1, 1.8, .12, 2.4)
    # his bench, his lathe, his shelves
    s.put(table(r, 1.9, .70, .84, OAK), (4.55, .72, 0), solid=(.95, .36))
    bowl_cols = ("#b87840", "#a05f34", "#d09a5c", "#8d5a3a")
    for i, (x, y, z, k) in enumerate(((3.95, .70, .84, 1), (4.35, .88, .84, .8), (4.98, .72, .84, 1.15))):
        s.put(bowl(r, bowl_cols[i]), (x, y, z), scale=k)
    beam(s.m, (5.15, .56, .88), (5.50, .40, .88), .05, .035, "#8d8a96", mat="toon")
    for z in (1.35, 1.78):
        beam(s.m, (3.45, y1 - .16, z), (6.55, y1 - .16, z), .30, .045, PALEWOOD, r=r)
        for i in range(9):
            s.put(bowl(r, r.choice(bowl_cols)), (3.62 + i * .345, y1 - .17, z + .022), scale=r.uniform(.62, .98))
    m = MB("lathe")
    beam(m, (-.62, 0, .78), (.62, 0, .78), .20, .10, DARKOAK, r=r)
    for x in (-.55, .55):
        beam(m, (x, 0, .78), (x * 1.1, 0, 0), .13, .16, DARKOAK, r=r)
        beam(m, (x, 0, .80), (x, 0, 1.12), .12, .13, DARKOAK, r=r)
    m.cyl((-.30, 0, 1.0), .15, .36, PALEWOOD, 16, mat="wood", rot=(0, 90, 0), r2=.20)
    s.put(m, (6.05, -.40, 0), yaw=90, solid=(.62, .15, 1.2))
    s.put(stool(r), (4.0, -.12, 0))
    s.put(woodpile(5, .62, r), (6.0, 1.36, 0), solid=(.85, .36))
    for i in range(26):                            # shavings
        p = Vector((r.uniform(3.7, 6.3), r.uniform(-.6, 1.0), .012))
        d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized() * .05
        s.t.blade([p, p + d + Z * .035, p + d * 1.6 + Z * .01], [.010, .013, .004], "#efcf98", "toon_plain", up=Z)
    s.mark("bench", (4.55, .12, 0), 180)
    s.mark("lathe", (5.62, -.40, 0), -90)
    s.hang("bowl", 7.25, -2.35)
    # in front
    s.put(bench(r, 1.45), (1.18, -2.95, 0), solid=(.75, .28, .6))
    s.mark("seat", (1.18, -3.02, .44), 0)
    s.put(barrel(r, fill="#5f98a4"), (3.05, -2.72, 0), solid=(.35, .35))
    s.put(basket(r, fill=("#d8b23c", "#c5c04a", "#e0a13e")), (.18, -2.78, 0))
    s.put(pot(plant=("red", "white"), r=r), (-2.95, -2.72, 0))
    s.put(pot("#b8593a", .13, .20, plant=("gold",), r=r), (-3.32, -2.45, 0))
    # the ladder to the roof, where he goes to think
    s.put(ladder(3.35, r=r), (-3.98, -.35, 0), yaw=90, tilt=(0, 0))
    s.m.v[-1]
    s.mark("ladder", (-4.35, -.35, 0), -90)
    s.mark("roof", (-.9, -.95, rf.z(-.25, .33) + .06), 0)
    s.finish()


def bowl(r=random, col="#b87840", rad=.13, h=.082):
    m = MB("bowl")
    dark = shade(col, .80)
    m.lathe([(rad * .42, 0), (rad * .48, h * .10), (rad * .78, h * .38), (rad * .97, h * .80), (rad, h), (rad * .92, h), (rad * .74, h * .46), (rad * .30, h * .22), (.001, h * .20)],
            lambda p, i, j: mix(col, dark, .5 + .5 * math.sin(p.x * 90 + math.sin(p.y * 30))), 18, mat="wood", cap1=False)
    return m


def bakery():
    s = Site("bakery", 5)
    r = s.r
    L, W, H = 5.4, 4.6, 2.35
    rf, M = s.house(L, W, H, 2.6, wall="#fbead0", timber="#8d4f38", roof="thatch", posts=(-2.12, .5), knees=(-1,), back=(-1.5, 1.5), ox=.50, oy=.62, flare=.30)
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    door(s.m, F("F", 1.55, .34), col="#c9683c", r=r)
    # a wide hatch to sell bread through
    window(s.m, F("F", -.95, 1.55), 1.75, 1.0, col="#8d4f38", r=r, cross=(3, 0), sill=False)
    beam(s.m, (-2.05, -2.62, 1.02), (.15, -2.62, 1.02), .52, .07, PALEWOOD, r=r)
    for x in (-1.9, 0):
        beam(s.m, (x, -2.34, .72), (x, -2.80, 1.0), .08, .08, "#8d4f38", r=r)
    awning(s, (-.95, -2.36, 2.36), 2.3, 1.15, .42, ("#d9583c", "#fbf0d8"), r)
    for i in range(7):
        s.put(loaf(r, r.uniform(.24, .32), r.uniform(.11, .14), r.choice(("#d98f45", "#c87c38", "#e2a358"))), (-1.85 + i * .29, -2.62 + r.uniform(-.09, .09), 1.055), yaw=r.uniform(50, 120))
    s.put(basket(r, .17, .15, fill=("#e2a358", "#c87c38"), n=9), (-.02, -2.68, 1.055))
    s.wall(-.95, -2.62, 1.1, .26, 1.1)
    s.hang("loaf", 2.95, -3.5, col="#8d4f38")
    s.lamp(.5, -2.42, 2.0, .26)
    window(s.m, F("L", 0, 1.55), .8, .95, col="#8d4f38", shutters="#c9683c", box=("gold", "white"), r=r)
    window(s.m, F("L", 0, 3.25), .5, .55, col="#8d4f38", r=r)
    window(s.m, F("B", 0, 1.6), .9, .95, col="#8d4f38", shutters="#c9683c", r=r)
    # the oven: brick, warm, the size of an opinion
    ov = MB("oven")
    so = Soft(.060, .14)
    so.egg((0, 0, 1.12), (.98, .92, .98), "#d8a27c")
    so.slab((0, 0, .45), (1.05, .98, .48), "#d8a27c", r=.08, k=.08)
    so.limb([(0, -.75, 1.10), (0, -1.15, 1.10)], [.50, .46], "#c98a64", k=.08)
    so.limb([(0, -.2, 1.08), (0, -1.5, 1.08)], [.33, .33], "#3a2420", op="-", k=.03)
    so.slab((0, -.9, .70), (.6, .7, .12), "#c98a64", r=.03, k=.03)

    def brick(P, N, C):
        a = np.arctan2(P[:, 0], -P[:, 1]) * 1.0
        row = np.floor(P[:, 2] / .135)
        u = (a * 1.0 + (row % 2) * .16) / .32
        line = np.minimum(np.abs((P[:, 2] / .135) % 1 - .5) * 2, 9)
        gap = np.maximum(ramp(line, .80, .92), ramp(np.abs(u % 1 - .5) * 2, .88, .96))
        tone = (np.sin(row * 12.9 + np.floor(u) * 7.7) * .5 + .5)
        C = blend(C, "#b8694a", .75 * tone)
        C = blend(C, "#e9cba8", gap * .8)
        inside = (np.hypot(P[:, 0], P[:, 2] - 1.08) < .345) & (P[:, 1] < -.1) & (P[:, 1] > -1.17)
        return blend(C, "#3a2420", inside * 1.0)
    so.paint.append(brick)
    so.build(ov, "toon")
    for i in range(7):
        ov.ball((r.uniform(-.2, .2), -.52 + r.uniform(-.1, .2), .84 + r.uniform(0, .05)), (.09, .09, .06), r.choice(("#ff9a3c", "#ffc24e", "#ff7a2e")), 8, 6, mat="glow")
    beam(ov, (-.62, -1.12, .82), (.62, -1.12, .82), .30, .08, STONE[2], mat="toon", r=r)
    s.put(ov, (3.75, .15, 0), solid=(1.0, 1.0, 2.0))
    s.mark("smoke", chimney(s.m, 3.75, .55, 1.75, 4.55, r, .58, .52, ("#c07a58", "#b06a4c", "#cf9270")))
    s.mark("oven", (3.75, -1.72, 0), 180)
    s.mark("fire", (3.75, -1.35, 1.15))
    s.mark("counter", (-.95, -3.45, 0), 180)
    s.mark("door", (1.55, -3.0, .1))
    peel = MB("peel")
    beam(peel, (0, 0, 0), (0, 0, 1.75), .035, .035, PALEWOOD, r=r)
    peel.box((0, 0, 1.95), (.30, .025, .42), PALEWOOD, bevel=.01, mat="wood")
    s.put(peel, (4.92, -.55, 0), tilt=(0, -9))
    for x, y, k in ((-2.95, -2.35, 1), (-3.2, -1.8, .9), (-2.75, -1.9, .8)):
        s.put(sack(r), (x, y, 0), yaw=r.uniform(0, 90), scale=k)
    s.put(table(r, 1.0, .8, .70), (-2.55, -4.15, 0), yaw=12, solid=(.5, .4, .8))
    s.put(stool(r), (-3.25, -4.45, 0), solid=(.18, .18, .5))
    s.put(stool(r), (-1.9, -4.5, 0), solid=(.18, .18, .5))
    s.put(cup(), (-2.45, -4.05, .70))
    s.put(woodpile(4, .5, r), (4.35, 1.75, 0), solid=(.7, .3))
    s.put(pot(plant=("gold", "white"), r=r), (2.42, -2.75, 0))
    s.finish()


def sack(r=random, col="#e6d6b0", open_=True):
    m = MB("sack")
    so = Soft(.022, .06)
    so.egg((0, 0, .22), (.22, .20, .22), col)
    so.slab((0, 0, .09), (.21, .19, .10), col, r=.08)
    so.limb([(0, 0, .36), (0, 0, .52)], [.12, .14], col, k=.06)
    so.warp = lambda q: .008 * np.sin(q[..., 2] * 38 + q[..., 0] * 9)
    so.paint.append(lambda P, N, C: blend(C, "#b8a27a", .5 * ramp(np.sin(P[:, 2] * 38 + P[:, 0] * 9), .3, .9)))
    so.build(m, "toon")
    m.rings([[Vector((math.cos(TAU * i / 12) * q, math.sin(TAU * i / 12) * q, z)) for i in range(12)] for q, z in ((.128, .425), (.140, .435), (.128, .445))], "#a8683c", cap0=False, cap1=False)
    return m


def awning(s, c, w, d, drop, cols, r, scallop=.12):
    """Striped cloth over a counter; both sides are drawn."""
    m, c = s.m, Vector(c)
    s.lid(*(c + Vector((x, -d * t, -drop * t)) for x, t in ((-w / 2, 0), (w / 2, 0), (w / 2, 1), (-w / 2, 1))))
    n = round(w / .24)
    for i in range(n):
        x0, x1 = lerp(-w / 2, w / 2, i / n), lerp(-w / 2, w / 2, (i + 1) / n)
        col = cols[i % len(cols)]
        f = lambda x, t: c + Vector((x, -d * t, -drop * (t ** 1.25) - .05 * math.sin(t * math.pi)))
        for k in range(5):
            t0, t1 = k / 5, (k + 1) / 5
            q = [f(x0, t0), f(x1, t0), f(x1, t1), f(x0, t1)]
            quad(m, *q, col, "toon", (0, -.3, 1))
            quad(m, *[p - Z * .012 for p in q], shade(col, .72), "toon", (0, .3, -1))
        a, b = f(x0, 1), f(x1, 1)
        e = (a + b) / 2 - Z * scallop
        for o, y in (((0, -1, 0), 0), ((0, 1, 0), .008)):
            ids = [a, b, b.lerp(e, .55) - Z * .035, e, a.lerp(e, .55) - Z * .035]
            ids = [p + Y * y for p in ids]
            if (ids[1] - ids[0]).cross(ids[3] - ids[0]).dot(Vector(o)) < 0:
                ids = ids[::-1]
            m.face([m.vert(p, col if o[1] < 0 else shade(col, .75)) for p in ids], "toon", False)
    for x in (-w / 2 + .05, w / 2 - .05):
        beam(m, c + Vector((x, -.02, -drop - .55)), c + Vector((x, -d + .06, -drop + .02)), .05, .05, DARKOAK, r=r, rings=1)


def forge():
    s = Site("forge", 7)
    r = s.r
    L, W, H = 6.0, 5.0, 2.7
    rf, M = s.house(L, W, H, 2.2, timber=None, stone=("#8f8d99", "#7d7b88", "#a19da4", "#746f7e", "#968f92"), tiles=("#5d6a86", "#6f7c96", "#515d78", "#7b86a0"), open_=("F",), wood="#4a3a3c", oy=.7)
    s.wall(0, W / 2 - .05, L / 2, .22, 3)
    s.wall(-L / 2 + .05, 0, .22, W / 2, 3)
    s.wall(L / 2 - .05, 0, .22, W / 2, 3)
    for x in (-L / 2 + .06, -.98, .98, L / 2 - .06):
        post(s.m, x, -W / 2 + .02, 0, H + .06, .24, "#5d4238", r)
        s.wall(x, -W / 2, .13, .13, 2.5)
    beam(s.m, (-L / 2 - .1, -W / 2 + .02, H), (L / 2 + .1, -W / 2 + .02, H), .22, .24, "#5d4238", r=r)
    for x0, x1 in ((-L / 2, -.98), (.98, L / 2)):
        beam(s.m, (x0 + .1, -W / 2, H - .62), (x0 + .55, -W / 2, H - .1), .11, .11, "#5d4238", r=r)
        beam(s.m, (x1 - .1, -W / 2, H - .62), (x1 - .55, -W / 2, H - .1), .11, .11, "#5d4238", r=r)
    # floor
    for i in range(7):
        for j in range(6):
            pebble(s.m, (-2.55 + i * .85 + r.uniform(-.06, .06), -2.0 + j * .82, .29), (.41, .39, .07), r.choice(STONE), r, segs=8, rows=5)
    # the fire
    f = MB("fire")
    masonry(f, (-1.0, -.62), (1.0, -.62), 0, .92, (0, -1), r, (.42, .26), .16, STONE)
    masonry(f, (1.0, -.62), (1.0, .62), 0, .92, (1, 0), r, (.42, .26), .16, STONE)
    masonry(f, (-1.0, .62), (-1.0, -.62), 0, .92, (-1, 0), r, (.42, .26), .16, STONE)
    f.box((0, 0, .45), (1.9, 1.15, .86), "#5a5058", bevel=.02)
    f.box((0, 0, .93), (2.12, 1.36, .10), "#7d7780", bevel=.03)
    f.box((0, 0, .985), (1.25, .80, .03), "#2c2024", bevel=.01)
    for i in range(34):
        a, q = r.uniform(0, TAU), math.sqrt(r.random())
        hot = r.random()
        f.ball((math.cos(a) * q * .52, math.sin(a) * q * .32, 1.01 + (1 - q) * .10), r.uniform(.045, .075), "#ffb03c" if hot > .6 else "#ff6a2a" if hot > .25 else "#3a2a2c", 7, 5, mat="glow" if hot > .25 else "toon_plain")
    hood = [[Vector((math.cos(a) * w * 1.0, math.sin(a) * d, z)) for a in [TAU * (i + .5) / 4 for i in range(4)]] for w, d, z in ((1.45, .95, 1.85), (.62, .50, 2.55), (.48, .42, 3.0))]
    f.rings([[p * 1 for p in q] for q in hood], "#6a5a5c", "toon", False, False, soft=False)
    f.rings([[Vector((p.x * .96, p.y * .96, p.z)) for p in q][::-1] for q in hood], "#3a3034", "toon", False, False, soft=False)
    s.put(f, (.35, 1.15, .30), solid=(1.0, .65, 1.2))
    s.lid(*(Vector((.35 + p.x * k, 1.15 + p.y * k, z)) for k, z in ((1, 2.2), (.45, 4.2)) for p in hood[0]))
    s.mark("smoke", chimney(s.m, .35, 1.25, 3.0, 5.7, r, .95, .82, ("#8f8d99", "#7d7b88", "#a19da4")))
    # anvil on its stump, always in the way
    a = MB("anvil")
    a.cyl((0, 0, 0), .27, .50, "#7a5a44", 14, mat="bark", r2=.25)
    a.cyl((0, 0, .50), .235, .012, "#d9b27c", 14, mat="wood")
    a.box((0, 0, .57), (.42, .26, .12), "#5b5866", bevel=.03)
    a.box((0, 0, .68), (.22, .16, .14), "#5b5866", bevel=.03)
    a.box((.02, 0, .81), (.52, .20, .13), "#74707e", bevel=.022)
    a.tube([(-.23, 0, .82), (-.36, 0, .83), (-.50, 0, .85)], [.075, .052, .008], "#74707e", 10)
    s.put(a, (-.55, -.65, .30), yaw=-20, solid=(.28, .28, 1.0))
    s.mark("anvil", (-.62, -1.28, .30), 165)
    s.mark("fire", (.35, .75, 1.5))
    s.put(barrel(r, fill="#4f7f92"), (1.75, -1.15, .30), solid=(.35, .35))
    b = MB("bellows")
    for z, k in ((.70, 1), (1.02, 1)):
        b.prism([(-.30, -.28), (.22, -.28), (.55, -.05), (.55, .05), (.22, .28), (-.30, .28)], .05, OAK, lambda x, y, d, z=z: (x, y, z + d + (.10 * (x < .3) if z > .8 else 0)), mat="wood")
    b.rings([[Vector((x * k, y * k, z)) for x, y in ((-.29, -.27), (.22, -.27), (.53, -.05), (.53, .05), (.22, .27), (-.29, .27))] for z, k in ((.73, 1), (.79, .90), (.85, 1), (.91, .90), (.99, 1))], "#8d4f38", cap0=False, cap1=False, soft=False)
    b.tube([(.55, 0, .74), (.95, 0, .78)], [.045, .03], "#5b5866", 8)
    beam(b, (-.2, 0, .70), (-.2, 0, 0), .10, .3, DARKOAK, r=r)
    beam(b, (-.3, 0, 1.12), (-.85, 0, 1.3), .05, .05, PALEWOOD, r=r)
    s.put(b, (-1.45, 1.15, .30), solid=(.5, .35))
    # tools on the wall, each with an outline chalked behind it
    beam(s.m, (-2.72, -.9, 2.0), (-2.72, 1.6, 2.0), .06, .12, "#5d4238", r=r)
    for i in range(6):
        y = -.7 + i * .4
        beam(s.m, (-2.68, y, 2.0), (-2.68, y, 1.42 - .1 * (i % 2)), .035, .035, PALEWOOD, mat="wood", r=r, rings=1)
        s.m.box((-2.66, y, 1.40 - .1 * (i % 2)), (.06, (.20, .09, .15)[i % 3], .10), "#74707e", bevel=.015)
    s.put(table(r, 1.5, .62, .80, OAK), (2.2, .95, .30), yaw=90, solid=(.75, .32))
    for i in range(5):
        s.m.tube([(2.1 + r.uniform(-.1, .1), .4 + i * .25, 1.14), (2.35, .45 + i * .25, 1.14)], [.018, .018], "#8d8a96", 7)
    # outside: horseshoes, and a wheel that has been ready for eight years
    s.put(wheel(.56, 9, r=r, mended=True), (-3.42, -1.35, .54), yaw=90, tilt=(0, 0))
    s.mark("wheel", (-4.2, -1.35, 0), -90)
    s.hang("hammer", -3.35, -3.3, col="#5d4238")
    s.lamp(-2.94, -2.56, 2.15, .28)
    s.put(crate(r), (2.35, -2.98, 0), yaw=8, solid=(.33, .33, .5))
    s.put(barrel(r), (3.05, -3.05, 0), solid=(.35, .35))
    s.put(bench(r, 1.3, back=False), (-1.9, -3.25, 0), solid=(.65, .2, .5))
    s.mark("seat", (-1.9, -3.25, .44), 0)
    s.mark("door", (0, -3.3, .1))
    s.finish()


def healer():
    """Maya's house. The plants have more rooms than Maya does."""
    s = Site("healer", 9)
    r = s.r
    L, W, H = 6.2, 4.4, 2.5
    green = ("#6f8f5a", "#7f9f66", "#5f7f52", "#8aa56e")
    rf, M = s.house(L, W, H, 2.5, wall="#eef0dc", timber="#5d5a48", tiles=green, moss=.5, posts=(-.5,), wood="#5d5a48")
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    M2 = xf((-1.55, -1.75, 0))                      # a gabled porch over the door
    pr = Roof(2.5, 2.2, 2.35, 1.35, .28, .30, .04, .22)
    t, tl = MB("t"), MB("tl")
    shingles(t, tl, pr, list(green), r, moss=.5, wood="#5d5a48")
    R90 = xf((-1.55, -2.55, 0), (0, 0, 90))
    s.m.add(t, R90)
    s.t.add(tl, R90)
    s.roofed(pr, R90)
    for x in (-2.5, -.6):
        post(s.m, x, -3.62, 0, 2.42, .16, "#5d5a48", r)
        s.wall(x, -3.62, .1, .1, 2.4)
        beam(s.m, (x, -3.62, 2.36), (x, -2.2, 2.36), .12, .14, "#5d5a48", r=r)
        beam(s.m, (x, -3.55, 1.9), (x, -3.1, 2.32), .07, .07, "#5d5a48", r=r)
    beam(s.m, (-2.62, -3.62, 2.36), (-.48, -3.62, 2.36), .12, .15, "#5d5a48", r=r)
    for i in range(6):                             # bunches drying under the beam
        herb_bunch(s.m, (-2.3 + i * .30, -3.62, 2.26), r.choice(("#8fa86a", "#b59ad0", "#c9b25a", "#7f9a6a", "#d98f8a")), r)
    door(s.m, F("F", -1.55, .34), col="#6f8f5a", frame="#5d5a48", r=r)
    s.mark("door", (-1.55, -4.0, .1))
    window(s.m, F("F", 1.35, 1.55), 1.25, 1.0, col="#5d5a48", shutters="#b98a4a", box=("blue", "white"), r=r, cross=(2, 1))
    window(s.m, F("L", 0, 1.55), .85, .95, col="#5d5a48", shutters="#b98a4a", box=("blue", "gold"), r=r)
    window(s.m, F("L", 0, 3.3), .55, .6, col="#5d5a48", r=r)
    window(s.m, F("B", -1.6, 1.6), .8, .9, col="#5d5a48", r=r)
    s.mark("smoke", chimney(s.m, 1.9, .75, 3.4, 5.5, r))
    s.hang("leaf", -3.2, -4.0, col="#5d5a48")
    s.lamp(-2.55, -2.30, 1.98, .26)
    # the glass room
    g = MB("glass")
    n, R, hh = 8, 1.65, 2.0
    P = [Vector((math.cos(TAU * (i + .5) / n) * R, math.sin(TAU * (i + .5) / n) * R, 0)) for i in range(n)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        o = (a + b) / 2
        masonry(g, a.xy, b.xy, 0, .62, o.xy, r, (.40, .22), .14, STONE)
        for z in (.64, 1.32, hh):
            beam(g, a + Z * z, b + Z * z, .075, .075, "#e9ecd8", mat="toon", r=r, rings=1, wob=0)
        beam(g, a + Z * .6, a + Z * hh, .09, .09, "#e9ecd8", mat="toon", r=r, wob=0)
        beam(g, a + Z * hh, Vector((0, 0, hh + 1.05)), .07, .07, "#e9ecd8", mat="toon", r=r, wob=0)
        for z0, z1 in ((.68, 1.29), (1.35, hh - .03)):
            m0 = (a * .985 + b * .015, b * .985 + a * .015)
            c = [mix("#a9d8cf", "#e2f4e4", .3 + .5 * (z1 > 1.5)), "#bfe4d8", "#eefaf0", "#cfeee4"]
            quad(g, m0[0] * .985 + Z * z0, m0[1] * .985 + Z * z0, m0[1] * .985 + Z * z1, m0[0] * .985 + Z * z1, c, "pane", o)
        top = Vector((0, 0, hh + 1.03))
        ids = [a * .98 + Z * (hh + .02), b * .98 + Z * (hh + .02), top]
        N = (ids[1] - ids[0]).cross(ids[2] - ids[0])
        ids = ids if N.dot(o + Z) > 0 else ids[::-1]
        g.face([g.vert(p, "#d9f2e6") for p in ids], "pane", False)
    g.ball((0, 0, hh + 1.12), (.09, .09, .12), "#e2b04a", 12, 8)
    for i in range(7):
        a = TAU * i / 7
        q = r.uniform(.35, 1.0)
        c = Vector((math.cos(a) * q, math.sin(a) * q, .72))
        g.add(pot(r.choice(("#c8703f", "#b8593a", "#8fa0a8")), .14, .20, plant=[r.choice(("red", "gold", "blue", "white"))], r=r), xf(c, scale=r.uniform(.9, 1.4)))
    greens(g, (0, 0, 1.35), .75, 40, r, .26, stretch=(1, 1, .7))
    s.put(g, (4.35, -.55, 0), yaw=12, solid=(1.5, 1.5, 2.6))
    # work table outside: mortar, jars, a book held open with a stone
    s.put(table(r, 1.55, .72, .78), (1.35, -3.15, 0), solid=(.8, .38, .9))
    mo = MB("mortar")
    mo.lathe([(.07, 0), (.085, .02), (.105, .10), (.115, .135), (.095, .135), (.075, .06), (.001, .045)], "#b4aca2", 16, cap1=False)
    beam(mo, (.02, 0, .08), (.10, .03, .27), .032, .032, "#8f8a8e", mat="toon", wob=0)
    s.put(mo, (1.15, -3.18, .78))
    for i, c in enumerate(("#7fc4b0", "#e2a34a", "#c96a5a", "#9a86c8", "#d9e2a8")):
        s.put(jar(c), (1.55 + i * .11, -3.05 + .10 * (i % 2), .78), scale=r.uniform(.8, 1.1))
    s.put(book(open_=True), (.78, -3.22, .78), yaw=14)
    s.mark("table", (1.25, -3.75, 0), 180)
    # herb beds
    for i, x in enumerate((2.9, 3.95)):
        s.put(bed(r, 1.0, 1.9, ("blue", "white") if i else ("gold", "blue")), (x, -3.9, 0), solid=(.5, .95, .4))
    s.put(bench(r, 1.4), (-4.05, -.9, 0), yaw=-90, solid=(.7, .28, .6))
    s.mark("seat", (-4.12, -.9, .44), -90)
    s.put(barrel(r, fill="#5f98a4"), (-3.35, -2.35, 0), solid=(.35, .35))
    s.finish()


def herb_bunch(m, at, col, r, L=.34):
    a = Vector(at)
    m.cyl(a - Z * .055, .022, .05, "#c9a36a", 7, mat="toon_plain")
    for i in range(9):
        th = TAU * i / 9
        d = Vector((math.cos(th) * .32, math.sin(th) * .32, -1)).normalized()
        e = a + d * L * r.uniform(.8, 1.1)
        m.blade([a, a.lerp(e, .55), e], [.006, .026, .004], shade(col, r.uniform(.85, 1.12)), "toon_plain", up=(math.cos(th), math.sin(th), .2))


def jar(col):
    m = MB("jar")
    m.lathe([(.036, 0), (.044, .012), (.046, .085), (.034, .105), (.034, .118)], col, 12)
    m.cyl((0, 0, .112), .030, .024, "#b98a5a", 10, mat="wood")
    return m


def book(col="#8c3b3b", open_=False, w=.19, h=.26, t=.045):
    m = MB("book")
    if not open_:
        m.box((0, 0, t / 2), (w, h, t * .72), "#f6ecd2", bevel=.004)
        for z in (.004, t - .004):
            m.box((-.004, 0, z), (w + .018, h + .016, .009), col, bevel=.003)
        m.box((-w / 2 - .008, 0, t / 2), (.012, h + .014, t), shade(col, .85), bevel=.004)
        return m
    for s in (-1, 1):
        for i in range(5):
            x0, x1 = w * i / 5, w * (i + 1) / 5
            f = lambda x: .012 + .028 * math.sin(min(1, x / w * 1.6) * math.pi * .62)
            quad(m, (s * x0, -h / 2, f(x0)), (s * x1, -h / 2, f(x1)), (s * x1, h / 2, f(x1)), (s * x0, h / 2, f(x0)), "#fbf2da", "toon", Z)
        for k in range(8):
            y = lerp(h * .36, -h * .36, k / 7)
            quad(m, (s * w * .16, y, .046), (s * w * .84, y, .042), (s * w * .84, y - .006, .042), (s * w * .16, y - .006, .046), "#8d7a68", "toon_plain", Z)
        m.box((s * w / 2, 0, .006), (w + .012, h + .016, .010), col, bevel=.003)
    return m


def bed(r, w, d, kinds):
    m = MB("bed")
    for s in (-1, 1):
        beam(m, (-w / 2, s * d / 2, .13), (w / 2, s * d / 2, .13), .06, .26, PALEWOOD, r=r)
        beam(m, (s * w / 2, -d / 2, .13), (s * w / 2, d / 2, .13), .06, .26, PALEWOOD, r=r)
        for q in (-1, 1):
            post(m, s * w / 2, q * d / 2, 0, .32, .09, OAK, r)
    m.box((0, 0, .12), (w - .06, d - .06, .22), "#5a4034", bevel=.02, mat="toon_plain")
    for i in range(round(d / .32)):
        for x in (-w * .24, w * .24):
            c = (x, lerp(-d / 2 + .2, d / 2 - .2, i / max(1, round(d / .32) - 1)), .28)
            greens(m, c, .15, 7, r, .13)
    blossoms(m, (0, 0, .44), (w / 2 - .08, d / 2 - .1, .10), round(w * d * 26), kinds, r)
    return m


def cottage():
    """Thea's. Two chairs, two cups, one visitor nobody has met."""
    s = Site("cottage", 11)
    r = s.r
    L, W, H = 5.2, 4.2, 2.15
    rf, M = s.house(L, W, H, 2.65, wall="#f6e6da", timber="#6d4a55", roof="thatch", posts=(-.42,), knees=(1,), back=(-.9, .9), ox=.55, oy=.66, flare=.36, sag=.16, straw="#cfae68")
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    door(s.m, F("F", -1.35, .34), .95, 1.75, col="#7a5a96", frame="#6d4a55", r=r)
    s.mark("door", (-1.35, -2.75, .1))
    window(s.m, F("F", .95, 1.42), .95, .85, col="#6d4a55", shutters="#7a5a96", box=("blue", "white"), r=r)
    window(s.m, F("R", 0, 1.42), .85, .85, col="#6d4a55", shutters="#7a5a96", box=("red", "white"), r=r)
    window(s.m, F("R", 0, 3.0), .5, .5, col="#6d4a55", r=r)
    window(s.m, F("L", 0, 1.42), .85, .85, col="#6d4a55", shutters="#7a5a96", box=("blue",), r=r)
    s.mark("smoke", chimney(s.m, 1.5, .55, 3.1, 5.6, r, .62, .56, lean=5))
    s.lamp(-2.2, -2.16, 1.75, .26)
    # a porch of flat stones, a table, and the chairs
    for i in range(6):
        for j in range(3):
            pebble(s.m, (-.35 + i * .72 + r.uniform(-.05, .05), -2.62 - j * .62, .03), (.35, .30, .06), r.choice(STONE), r, segs=8, rows=5)
    t = MB("table")
    t.cyl((0, 0, .63), .42, .05, PALEWOOD, 20, mat="wood", bevel=.012)
    t.tube([(0, 0, .64), (0, 0, .30), (0, 0, .06)], [.06, .045, .07], OAK, 10, mat="wood")
    for i in range(3):
        a = TAU * i / 3
        beam(t, (0, 0, .12), (math.cos(a) * .33, math.sin(a) * .33, .025), .06, .05, OAK, r=r, rings=1)
    t.cyl((0, 0, .681), .33, .006, "#f7efe2", 20, mat="toon_plain")
    s.put(t, (1.35, -3.35, 0), solid=(.42, .42, .8))
    s.put(cup("#e8dcc8"), (1.13, -3.38, .688), yaw=200)
    s.put(cup("#c8d8e6", "#7a5a3a"), (1.60, -3.30, .688), yaw=20)
    tp = MB("teapot")
    tp.ball((0, 0, .085), (.095, .095, .080), "#9a5a78", 16, 11)
    tp.lathe([(.055, .155), (.040, .168), (.012, .178), (.016, .19), (.010, .20)], "#9a5a78", 12)
    tp.tube([(.085, 0, .07), (.14, 0, .10), (.165, 0, .155)], [.026, .017, .012], "#9a5a78", 8, 8)
    tp.tube([(-.085, 0, .13), (-.15, 0, .13), (-.15, 0, .06), (-.08, 0, .045)], [.010, .012, .012, .010], "#9a5a78", 7, 10)
    s.put(tp, (1.36, -3.12, .688), yaw=-30)
    s.put(rocker(r), (.55, -3.35, 0), yaw=62, solid=(.32, .32, .9))
    s.mark("rocker", (.55, -3.35, .44), 62)
    s.put(rocker(r, "#6d7a9a", rock=False), (2.15, -3.35, 0), yaw=-62, solid=(.32, .32, .9))
    s.mark("guest", (2.15, -3.35, .44), -62)
    s.mark("visit", (1.3, -4.5, 0), 180)
    # roses, or whatever is out
    for x, y, k in ((-2.95, -1.6, 1.0), (-2.9, -.4, .8), (2.95, -1.55, 1.1), (2.95, .6, .9), (-2.35, -2.5, .7)):
        greens(s.m, (x, y, .35 * k), .45 * k, 34, r, .22)
        blossoms(s.m, (x, y, .55 * k), (.42 * k, .42 * k, .36 * k), 20, ("red", "white", "blue"), r, .055)
    for i in range(16):                            # and a climbing one
        t = i / 15
        p = Vector((-.45 - .35 * math.sin(t * 5), -2.19, .4 + t * 1.75))
        greens(s.m, p, .16, 5, r, .14)
        blossoms(s.m, p - Y * .06, (.15, .05, .12), 2, ("red", "white"), r, .05)
    s.put(woodpile(4, .5, r), (-1.2, 2.55, 0), solid=(.7, .3))
    s.finish()


def rocker(r=random, cushion="#b8584a", rock=True, col=OAK):
    m = MB("chair")
    h = .44
    for i in range(4):
        beam(m, (-.23, lerp(-.19, .19, i / 3), h - .04), (.23, lerp(-.19, .19, i / 3), h - .04), .12, .035, col, r=r, rings=1)
    m.box((0, -.01, h - .005), (.40, .38, .06), cushion, bevel=.025)
    for x in (-.24, .24):
        beam(m, (x, -.21, .06), (x, -.20, h + .20), .045, .045, col, r=r, rings=1)
        beam(m, (x, .20, .06), (x * .92, .34, h + .66), .045, .045, col, r=r)
        beam(m, (x, -.24, h + .21), (x, .28, h + .23), .07, .035, col, r=r, rings=1)
        if rock:
            arc = [Vector((x, lerp(-.42, .46, t), .035 + .16 * (2 * t - 1) ** 2 - .02)) for t in np.linspace(0, 1, 8)]
            for a, b in zip(arc, arc[1:]):
                beam(m, a, b, .045, .05, shade(col, .85), r=r, rings=1, wob=0)
        else:
            for y in (-.21, .20):
                beam(m, (x, y, .08), (x, y, 0), .045, .045, col, r=r, rings=1)
    for i in range(5):
        x = lerp(-.17, .17, i / 4)
        beam(m, (x, .225, h), (x * .95, .335, h + .60), .035, .025, col, r=r, rings=1)
    beam(m, (-.27, .345, h + .64), (.27, .345, h + .64), .045, .10, col, r=r, rings=2)
    return m


def weaver():
    """Rhea's. The bell is a flag, because Rhea is deaf and visitors are not."""
    s = Site("weaver", 13)
    r = s.r
    L, W, H = 5.6, 4.6, 2.6
    plum = ("#8a5a86", "#9a6a92", "#7a4d78", "#a67a9c")
    rf, M = s.house(L, W, H, 2.7, wall="#f8ecd2", timber="#7a4a3a", tiles=plum, moss=.10, posts=(.62, -2.4), back=(-1.5, 1.5), wood="#7a4a3a")
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    door(s.m, F("F", 1.65, .34), col="#d9983c", frame="#7a4a3a", r=r)
    s.mark("door", (1.65, -3.0, .1))
    window(s.m, F("F", -.95, 1.62), 2.1, 1.15, col="#7a4a3a", box=("gold", "red"), r=r, cross=(3, 1))
    window(s.m, F("L", 0, 1.6), 1.0, 1.0, col="#7a4a3a", shutters="#d9983c", box=("gold", "blue"), r=r)
    window(s.m, F("L", 0, 3.5), .6, .7, col="#7a4a3a", r=r)
    window(s.m, F("R", 0, 3.5), .6, .7, col="#7a4a3a", r=r)
    window(s.m, F("B", 0, 1.6), 1.0, 1.0, col="#7a4a3a", r=r)
    s.mark("smoke", chimney(s.m, -1.6, 1.0, 3.3, 5.9, r))
    s.hang("yarn", 2.85, -3.45, col="#7a4a3a")
    s.lamp(.62, -2.42, 2.05, .26)
    # the flag that says somebody is here
    s.m.tube([(.42, -2.45, .9), (.42, -2.45, 2.42)], [.014, .014], "#e2b04a", 6)
    for o in (-1, 1):
        ids = [Vector((.42, -2.46 + .004 * o, 2.40)), Vector((.42, -2.46 + .004 * o, 2.14)), Vector((.10, -2.53 + .004 * o, 2.25))]
        s.m.face([s.m.vert(p, "#d9483c") for p in (ids if o < 0 else ids[::-1])], "toon", False)
    # loom under a lean-to roof
    X0 = -L / 2
    lean = s.lean(xf((X0, 0, 0), (0, 0, 90)), 3.9, 2.75, 2.72, 2.12, plum, "#7a4a3a")
    under = lambda x: lean.z(.9, (X0 - x) / 2.75) - .20
    X1 = X0 - 2.35
    for y in (-1.75, 1.75):
        post(s.m, X1, y, 0, under(X1) - .02, .16, "#7a4a3a", r)
        s.wall(X1, y, .1, .1, 2)
        beam(s.m, (X0, y, under(X0) - .04), (X1 - .2, y, under(X1 - .2) - .04), .11, .14, "#7a4a3a", r=r)
        beam(s.m, (X1, y, under(X1) - .62), (X1 + .55, y, under(X1 + .55) - .08), .08, .10, "#7a4a3a", up=Y, r=r)
    beam(s.m, (X1, -1.9, under(X1) - .05), (X1, 1.9, under(X1) - .05), .13, .14, "#7a4a3a", r=r)
    lo = MB("loom")
    for x in (-.62, .62):
        for y, h in ((-.42, 1.05), (.42, 1.62)):
            beam(lo, (x, y, 0), (x, y, h), .09, .09, OAK, r=r)
        beam(lo, (x, -.46, .62), (x, .46, .62), .07, .08, OAK, r=r)
        beam(lo, (x, .42, 1.55), (x, -.42, 1.02), .06, .07, OAK, r=r)
    for y, z in ((-.42, .92), (.42, 1.50), (.42, .62), (-.42, .55)):
        lo.cyl((-.68, y, z), .045, 1.36, PALEWOOD, 10, mat="wood", rot=(0, 90, 0))
    stripes = ("#3f7f74", "#f3e6c8", "#d9643c", "#dba43c", "#6a4a86")
    for i in range(18):
        z0, z1 = lerp(.94, 1.50, i / 18), lerp(.94, 1.50, (i + 1) / 18)
        y0, y1 = lerp(-.44, .40, i / 18), lerp(-.44, .40, (i + 1) / 18)
        if i < 9:
            quad(lo, (-.50, y0, z0), (.50, y0, z0), (.50, y1, z1), (-.50, y1, z1), stripes[(i * 3 // 2) % 5], "toon", (0, -.5, 1))
            quad(lo, (-.50, y0, z0 - .01), (.50, y0, z0 - .01), (.50, y1, z1 - .01), (-.50, y1, z1 - .01), shade(stripes[(i * 3 // 2) % 5], .8), "toon", (0, .5, -1))
    for i in range(22):
        x = lerp(-.49, .49, i / 21)
        lo.tube([(x, -.02, 1.22), (x, .40, 1.50)], [.0045, .0045], "#f3e6c8", 4, 1, mat="toon_plain")
    for i in range(6):
        quad(lo, (-.5, -.45, .9 - i * .06), (.5, -.45, .9 - i * .06), (.5, -.45, .84 - i * .06), (-.5, -.45, .84 - i * .06), stripes[i % 5], "toon", (0, -1, 0))
    s.put(lo, (X0 - 1.05, .15, 0), yaw=0, solid=(.7, .5, 1.6))
    s.put(bench(r, .9, back=False), (X0 - 1.05, -.72, 0), solid=(.45, .18, .5))
    s.mark("loom", (X0 - 1.05, -.72, .44), 180)
    for i, c in enumerate(("#c9503c", "#dba43c", "#3f7f74", "#6a4a86", "#f3e6c8", "#5f8fc0")):
        s.put(yarn(c, r), (X0 - .38 + .1 * (i % 2), -1.45 + i * .16, .12 + .17 * (i % 3 == 1)))
    s.put(basket(r, .26, .22, fill=("#c9503c", "#dba43c", "#3f7f74", "#5f8fc0"), n=10), (X0 - 1.75, -1.35, 0))
    # washing line with this week's colours
    for x in (3.55, 7.0):
        post(s.m, x, -.6, 0, 2.05, .11, OAK, r)
        s.wall(x, -.6, .08, .08, 2)
        beam(s.m, (x, -1.0, 1.98), (x, -.2, 1.98), .07, .07, OAK, r=r, rings=1)
    line = [Vector((lerp(3.55, 7.0, t), -.9, 1.97 - .16 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 13)]
    s.m.tube(line, [.007, .007], "#e9dcb8", 5, 12)
    for i, c in enumerate(("#c9503c", "#dba43c", "#3f7f74", "#6a4a86")):
        t0, t1 = .06 + i * .235, .26 + i * .235
        hanging(s.m, line, t0, t1, r.uniform(.85, 1.15), c, r, "#f3e6c8" if i % 2 else shade(c, 1.35))
    # dye pots
    for x, c in ((3.6, "#c9503c"), (4.5, "#3f7f74"), (5.4, "#dba43c")):
        p = MB("vat")
        p.lathe([(.20, .06), (.34, .16), (.38, .36), (.35, .50), (.40, .54), (.40, .57), (.33, .56), (.32, .46)], "#5b5866", 16, cap1=False)
        p.cyl((0, 0, .46), .33, .004, c, 16, mat="toon_plain")
        for i in range(3):
            a = TAU * i / 3
            p.tube([(math.cos(a) * .24, math.sin(a) * .24, .10), (math.cos(a) * .28, math.sin(a) * .28, 0)], [.03, .025], "#5b5866", 6)
        s.put(p, (x, -2.75, 0), solid=(.36, .36, .6))
    s.mark("vats", (4.5, -3.5, 0), 180)
    s.put(bench(r, 1.4), (-1.0, -3.0, 0), solid=(.7, .28, .6))
    s.mark("seat", (-1.0, -3.07, .44), 0)
    s.finish()


def yarn(col, r=random, rad=.11):
    m = MB("yarn")
    m.ball((0, 0, 0), rad, shade(col, .92), 14, 10)
    for i in range(9):
        ax = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        u = ax.orthogonal().normalized()
        v = ax.cross(u)
        o = ax * r.uniform(-.3, .3) * rad
        q = math.sqrt(rad ** 2 - o.length ** 2) + .002
        m.tube([o + (u * math.cos(TAU * k / 14) + v * math.sin(TAU * k / 14)) * q for k in range(15)], [.008, .008], shade(col, r.uniform(1.0, 1.18)), 5, 28)
    return m


def hanging(m, line, t0, t1, drop, col, r, band=None):
    """Cloth on a line, folded over it."""
    at = lambda t: sample([tuple(p) for p in line], t)
    n, k = 10, 7
    ph = r.uniform(0, 6)
    for o in (-1, 1):
        g = []
        for j in range(k + 1):
            row = []
            for i in range(n + 1):
                t = lerp(t0, t1, i / n)
                p = Vector(at(t))
                p += Vector((0, .035 * math.sin(i * 1.25 + ph) * (j / k) + .006 * o, -drop * j / k))
                row.append(p)
            g.append(row)
        for j in range(k):
            for i in range(n):
                c = band if band and j in (k - 2,) else col
                quad(m, g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i], c if o < 0 else shade(c, .8), "toon", (0, o, 0))


def wagon():
    """Kass's. It came for a week, nine years ago."""
    s = Site("wagon", 15)
    r = s.r
    blue, gold = "#3f5f96", "#e2b04a"
    zf = .92
    L, W, H = 3.6, 2.0, 1.75
    # floor and frame
    s.m.box((0, 0, zf), (L + .3, W + .1, .14), DARKOAK, bevel=.02, mat="wood")
    for x in (-1.25, 1.25):
        beam(s.m, (x, -W / 2 - .12, .60), (x, W / 2 + .12, .60), .12, .12, DARKOAK, r=r)
        beam(s.m, (x, 0, .60), (x, 0, zf), .3, .5, DARKOAK, r=r, rings=1)
    for x, y in ((-1.25, -1.22), (-1.25, 1.22), (1.25, 1.22)):
        s.put(wheel(.60, 10, "#c9503c", r), (x, y, .60))
    for i in range(4):                             # the fourth corner is a pile of flat stones and habit
        pebble(s.m, (1.25 + r.uniform(-.03, .03), -1.02, .09 + i * .145), (.30 - i * .02, .26, .085), r.choice(STONE), r)
    # body
    wid = lambda t: lerp(W / 2 - .12, W / 2 + .14, t)
    for sy in (-1, 1):
        n = 12
        for i in range(n):
            x0, x1 = lerp(-L / 2, L / 2, i / n), lerp(-L / 2, L / 2, (i + 1) / n)
            for j in range(5):
                t0, t1 = j / 5, (j + 1) / 5
                f = lambda x, t: Vector((x, sy * wid(t), zf + .07 + t * H))
                quad(s.m, f(x0 + .004, t0), f(x1 - .004, t0), f(x1 - .004, t1), f(x0 + .004, t1), shade(blue, r.uniform(.96, 1.04)), "toon", (0, sy, 0))
        for i in range(5):
            x = lerp(-L / 2, L / 2, i / 4)
            for t0, t1 in ((0, .25), (.85, 1)) if sy < 0 and i in (2, 3) else ((0, 1),):        # not across the counter window
                beam(s.m, (x, sy * (wid(t0) + .02), zf + (.05 if t0 == 0 else .07 + H * t0)), (x, sy * (wid(t1) + .02), zf + .07 + H * t1), .08, .06, gold, mat="toon", up=X, r=r)
        for z in (0, .5, 1):
            beam(s.m, (-L / 2, sy * (wid(z) + .025), zf + .08 + z * H), (L / 2, sy * (wid(z) + .025), zf + .08 + z * H), .05, .08, gold, mat="toon", r=r)
        for i in range(4):                         # painted suns
            c = Vector((lerp(-L / 2, L / 2, (i + .5) / 4), sy * (wid(.24) + .035), zf + .07 + H * .24))
            s.m.cyl(c, .10, .012, "#f6d882", 14, rot=(90 * sy, 0, 0))
            for k in range(8):
                a = TAU * k / 8
                d = Vector((math.cos(a), 0, math.sin(a)))
                s.m.blade([c + d * .11, c + d * .15, c + d * .19], [.012, .016, .002], gold, "toon_plain", up=(0, sy, 0))
    for sx in (-1, 1):
        for j in range(5):
            t0, t1 = j / 5, (j + 1) / 5
            f = lambda y, t: Vector((sx * L / 2, y * wid(t), zf + .07 + t * H))
            quad(s.m, f(-1, t0), f(1, t0), f(1, t1), f(-1, t1), shade(blue, .92), "toon", (sx, 0, 0))
        arc = [(math.cos(a) * wid(1), math.sin(a) * .52) for a in np.linspace(0, math.pi, 11)]
        ids = [Vector((sx * L / 2, x, zf + .07 + H + z)) for x, z in arc]
        s.m.face([s.m.vert(p, shade(blue, .92)) for p in (ids if sx > 0 else ids[::-1])], "toon", False)
    # curved roof
    n = 12
    R0 = W / 2 + .36
    prev = None
    for i in range(n + 1):
        a = math.pi * i / n
        p = (math.cos(a) * R0, math.sin(a) * .62 + (.10 if 0 < i < n else 0))
        if prev:
            for o, dz, c in ((1, 0, "#d9643c"), (-1, -.06, "#8a4434")):
                m = 8
                for k in range(m):
                    x0, x1 = lerp(-L / 2 - .38, L / 2 + .38, k / m), lerp(-L / 2 - .38, L / 2 + .38, (k + 1) / m)
                    q = [Vector((x, y, zf + .10 + H + z + dz)) for x, (y, z) in ((x0, prev), (x1, prev), (x1, p), (x0, p))]
                    quad(s.m, *q, shade(c, 1.0 if k % 2 else .93), "toon", (0, (prev[0] + p[0]) * o, (1.2) * o))
        prev = p
    for sx in (-1, 1):
        arc = [Vector((sx * (L / 2 + .38), math.cos(a) * R0, zf + .08 + H + math.sin(a) * .62 + (.10 if .1 < a < 3.0 else 0))) for a in np.linspace(0, math.pi, 13)]
        for a, b in zip(arc, arc[1:]):
            beam(s.m, a, b, .07, .11, gold, mat="toon", up=X, r=r, rings=1, wob=0)
    s.wall(0, 0, L / 2 + .1, W / 2 + .2, 3)
    # window, door, steps
    window(s.m, xf((0, W / 2 + .03, zf + 1.05), (0, 0, 180)), .7, .62, col=gold, r=r)
    door(s.m, xf((-L / 2 - .02, 0, zf + .08), (0, 0, -90)), .72, 1.62, col="#c9503c", frame=gold, r=r, step=False)
    for i in range(3):
        beam(s.m, (-L / 2 - .25 - i * .26, -.38, zf - .12 - i * .27), (-L / 2 - .25 - i * .26, .38, zf - .12 - i * .27), .28, .06, PALEWOOD, r=r)
    for y in (-.40, .40):
        beam(s.m, (-L / 2 - .1, y, zf), (-L / 2 - 1.0, y, .05), .06, .16, DARKOAK, r=r)
    s.wall(-L / 2 - .55, 0, .45, .45, .7)
    s.mark("smoke", chimney_pipe(s.m, (.95, .35, zf + H + .55)))
    # the counter side, facing the customers
    s.m.box((.25, -W / 2 - .06, zf + 1.02), (2.3, .06, 1.05), "#2c2430", bevel=.01)
    beam(s.m, (-1.0, -W / 2 - .30, zf + .44), (1.5, -W / 2 - .30, zf + .44), .56, .06, PALEWOOD, r=r)
    awning(s, (.25, -W / 2 - .10, zf + 1.70), 2.9, 1.25, .30, ("#e2b04a", "#fbf0d8"), r)
    goods = [(-.8, jar("#7fc4b0")), (-.62, jar("#e2a34a")), (-.45, jar("#c96a5a")), (-.15, book("#3f7f74")), (.22, basket(r, .15, .12, fill=("#8d6a4a", "#a8845c"), n=12)), (.62, bowl(r)), (.95, yarn("#5f8fc0", r)), (1.25, cup("#c8d8e6"))]
    for x, g in goods:
        s.put(g, (x, -W / 2 - .30, zf + (.47 if x != .95 else .58)), yaw=r.uniform(-20, 20))
    for i in range(6):
        s.put(lantern(.20) if i % 3 == 1 else bell_(), (-.85 + i * .42, -W / 2 - .28, zf + 1.42))
    s.wall(.25, -W / 2 - .3, 1.3, .3, 1.4)
    s.mark("counter", (.25, -W / 2 - 1.35, 0), 180)
    s.mark("keeper", (2.05, -W / 2 - .75, 0), 20)
    for x, y, k in ((2.35, -1.75, 1), (2.45, -1.1, .9), (-1.75, -1.75, .85)):
        s.put(crate(r, fill=(("#c8703f", "#d98a4a"), ("#8aa04e", "#a9b85a"), None)[int(k * 10) % 3]), (x, y, 0), yaw=r.uniform(-15, 15), scale=k, solid=(.32, .32, .5))
    rug = MB("rug")
    for i in range(12):
        c = ("#c9503c", "#e2b04a", "#3f5f96", "#f3e6c8")[(i * 5) % 4]
        quad(rug, (-1.2 + i * .2, -.6, .012), (-1.0 + i * .2, -.6, .012), (-1.0 + i * .2, .6, .012), (-1.2 + i * .2, .6, .012), c, "toon_plain", Z)
    s.put(rug, (.25, -2.45, 0), yaw=-3)
    s.hang("coin", 3.05, -2.3)
    s.mark("door", (-L / 2 - 1.5, 0, 0), -90)
    # folding chair, permanently unfolded
    s.put(stool(r, "#c9503c"), (-1.1, -2.6, 0), solid=(.18, .18, .5))
    s.mark("seat", (-1.1, -2.6, .44), 0)
    s.finish()


def chimney_pipe(m, at):
    a = Vector(at)
    m.tube([a, a + Z * .55], [.075, .075], "#5b5866", 10)
    m.lathe([(.13, .52), (.03, .70), (.001, .71)], "#5b5866", 10, c=a)
    return a + Z * .75


def bell_(col="#d98f45", k=1.0):
    m = MB("bell")
    m.tube([(0, 0, .11), (0, 0, .02)], [.004, .004], "#4a4048", 4)
    m.lathe([(.050 * k, -.075 * k), (.044 * k, -.055 * k), (.032 * k, -.015 * k), (.020 * k, .005 * k), (.004, .012 * k)], col, 14)
    m.ball((0, 0, -.082 * k), .012 * k, "#8a5a34", 8, 6)
    return m


def old_well():
    """Abandoned. The rope is newer than it should be."""
    s = Site("old_well", 17)
    r = s.r
    n = 13
    for k in range(4):
        for i in range(n):
            a = TAU * (i + .5 * (k % 2)) / n
            c = Vector((math.cos(a) * .92, math.sin(a) * .92, .12 + k * .21))
            q = MB("q")
            pebble(q, (0, 0, 0), (.24, .17, .13), r.choice(STONE), r)
            s.m.add(q, xf(c, (0, 0, math.degrees(a) + 90)))
    s.m.rings([[Vector((math.cos(TAU * i / 24) * .74, math.sin(TAU * i / 24) * .74, z)) for i in range(24)][::-1] for z in (.88, .55, .16)], ["#5a5460", "#2a2330", "#0d0a12"], "toon_plain", cap0=False, cap1=False)
    s.m.cyl((0, 0, .15), .78, .01, "#0d0a12", 20, mat="toon_plain")
    for x, tilt in ((-1.02, 3), (1.02, -6)):
        beam(s.m, (x, 0, 0), (x + tilt * .02, 0, 2.05), .15, .15, "#6d5a4c", r=r)
    beam(s.m, (-1.05, 0, 1.55), (1.0, 0, 1.50), .13, .13, "#6d5a4c", r=r)
    s.m.cyl((-.32, 0, 1.53), .10, .64, "#8d765c", 12, mat="wood", rot=(0, 90, 0))
    for i in range(7):
        x = -.24 + i * .08
        s.m.rings([[Vector((x + dx, math.cos(TAU * k / 12) * .118, 1.53 + math.sin(TAU * k / 12) * .118)) for k in range(12)] for dx in (-.02, .02)], "#d9c08a", cap0=False, cap1=False)
    s.m.tube([(.05, -.11, 1.52), (.06, -.05, .9), (.02, 0, .4), (.0, 0, .16)], [.016, .016], "#d9c08a", 6, 12)
    # half a roof
    rf = Roof(2.1, 1.3, 1.27, .62, .12, .18, .06, .2)
    t, tl = MB("t"), MB("tl")
    shingles(t, tl, rf, ["#7d7260", "#6d6454", "#8d826c"], r, step=.24, wide=.28, moss=.8, sides=(1,), wood="#6d5a4c")
    s.m.add(t)
    s.t.add(tl)
    s.wall(0, 0, .95, .95, 1.0, 45)
    s.wall(0, 0, .95, .95, 1.0, 0)
    for i in range(20):
        a = r.uniform(0, TAU)
        greens(s.m, (math.cos(a) * 1.05, math.sin(a) * 1.05, r.uniform(.05, .6)), .16, 3, r, .15)
    s.mark("rope", (0, -1.45, 0), 180)
    s.finish()


# ================================================================== the square
def square():
    """Sundial, notice board, benches, and the pole for the lights."""
    s = Site("square", 19)
    r = s.r
    for ring, n, q in ((.55, 6, .34), (1.18, 12, .35), (1.80, 18, .36)):
        for i in range(n):
            a = TAU * (i + r.uniform(-.1, .1)) / n
            b = MB("b")
            pebble(b, (0, 0, .015), (.31, q * .82, .06), r.choice(STONE), r, segs=8, rows=5)
            s.m.add(b, xf((math.cos(a) * ring, math.sin(a) * ring, 0), (0, 0, math.degrees(a) + 90)))
    d = MB("dial")
    d.lathe([(.44, 0), (.44, .14), (.32, .20), (.24, .30), (.21, .72), (.27, .80), (.42, .84), (.44, .92), (.42, .945)], STONE[2], 18)
    d.cyl((0, 0, .945), .385, .012, "#d9c79a", 24, mat="toon_plain")
    for i in range(12):
        a = TAU * i / 12
        d.box((math.cos(a) * .33, math.sin(a) * .33, .960), (.055, .014, .006), "#6a5440", (0, 0, math.degrees(a)), .001, mat="toon_plain")
    d.prism([(-.02, 0), (.30, 0), (-.02, .27)], .022, "#c98f3c", lambda x, y, z: (-z, -x + .1, .955 + y))
    s.put(d, solid=(.45, .45, 1.0))
    s.mark("dial", (0, -1.2, 0), 180)
    b = MB("board")
    for x in (-.85, .85):
        post(b, x, 0, 0, 1.95, .14, DARKOAK, r)
    b.box((0, 0, 1.25), (1.62, .07, .98), PALEWOOD, bevel=.015, mat="wood")
    for z in (.74, 1.76):
        beam(b, (-.95, 0, z), (.95, 0, z), .11, .09, DARKOAK, r=r)
    rf = Roof(2.0, .5, 1.78, .30, .1, .16, .02, .1)
    t, tl = MB("t"), MB("tl")
    shingles(t, tl, rf, ["#c8683f", "#b85a3a"], r, step=.17, wide=.24)
    b.add(t)
    b.add(tl)
    for x, z, w, h, c, a in ((-.55, 1.42, .34, .42, "#fbf2da", 4), (-.12, 1.30, .30, .36, "#f3e0b8", -5), (.28, 1.48, .26, .30, "#fbf2da", 7), (.58, 1.18, .32, .42, "#e8f0e0", -3), (-.48, .98, .28, .24, "#f6d8c0", -6), (.16, 1.0, .26, .22, "#fbf2da", 3)):
        n = MB("n")
        n.box((0, 0, 0), (w, .008, h), c, bevel=.001, mat="toon_plain")
        for k in range(4):
            n.box((-.02, -.006, h * .28 - k * h * .17), (w * r.uniform(.5, .75), .003, .012), "#8d7a68", bevel=.0005, mat="toon_plain")
        n.ball((0, -.012, h * .44), .014, "#c9503c", 7, 5)
        b.add(n, xf((x, -.045, z), (0, a, 0)))
    s.put(b, (-4.6, 3.4, 0), yaw=30, solid=(.95, .12, 2))
    s.mark("board", (-4.1, 2.35, 0), 210)
    for x, y, yaw in ((3.7, 3.4, -42), (4.6, -2.6, -118), (-4.3, -3.0, 122)):
        s.put(bench(r, 1.6), (x, y, 0), yaw=yaw, solid=(.8, .28, .6))
    s.mark("seat_a", (3.7, 3.4, .44), -42)
    s.mark("seat_b", (4.6, -2.6, .44), -118)
    s.mark("seat_c", (-4.3, -3.0, .44), 122)
    from quarters import tub
    for i, (x, y) in enumerate(((4.75, 2.45), (2.65, 4.35), (5.2, -1.4), (4.0, -3.8), (-5.0, -1.9), (-3.6, -4.1))):
        s.put(tub((("red", "white"), ("gold", "blue"), ("white", "blue"))[i % 3], r), (x, y, 0), solid=(.34, .34, .5))
    s.finish()


def lamp_post():
    s = Site("lamp_post", 21)
    r = s.r
    s.m.lathe([(.17, 0), (.17, .10), (.10, .18), (.07, .24)], STONE[1], 10)
    beam(s.m, (0, 0, .1), (0, 0, 2.55), .11, .11, DARKOAK, r=r)
    beam(s.m, (0, .02, 2.42), (0, -.52, 2.42), .07, .07, DARKOAK, r=r)
    beam(s.m, (0, 0, 2.05), (0, -.34, 2.40), .05, .05, DARKOAK, r=r)
    s.put(lantern(.36), (0, -.46, 2.28))
    s.wall(0, 0, .12, .12, 2.5)
    beam(s.m, (0, 0, 2.30), (0, .50, 2.30), .05, .05, DARKOAK, r=r)      # a basket of flowers on the other side
    for a in (0, 120, 240):
        s.m.tube([(math.cos(RAD(a)) * .16, .42 + math.sin(RAD(a)) * .16, 1.95), (0, .42, 2.27)], [.006, .006], "#4a4048", 4)
    s.m.lathe([(.05, 1.78), (.15, 1.84), (.19, 1.96), (.16, 1.97)], "#c99a5a", 14, c=(0, .42, 0), mat="wood", cap1=False)
    greens(s.m, (0, .42, 1.98), .22, 24, r, .15)
    blossoms(s.m, (0, .42, 2.02), (.23, .23, .13), 24, ("red", "white", "blue"), r, .05)
    s.mark("light_0", (0, -.46, 2.06))
    s.finish(reach=.5)


def signpost():
    s = Site("signpost", 22)
    r = s.r
    post(s.m, 0, 0, 0, 2.1, .13, OAK, r)
    for z, yaw, L, c in ((1.82, 82, .82, "#e2c48a"), (1.52, -96, .74, "#d9b67c"), (1.24, 20, .62, "#e2c48a")):
        b = MB("b")
        b.prism([(-.12, -.10), (L - .14, -.10), (L, 0), (L - .14, .10), (-.12, .10)], .045, c, lambda x, y, d: (x, -.085 - d, y), mat="wood", side=OAK)
        for k in range(3):
            b.box((L * (.18 + .22 * k), -.112, 0), (L * .14, .004, .03), "#6a5440", bevel=.0005, mat="toon_plain")
        s.m.add(b, xf((0, 0, z), (0, 0, yaw)))
    s.wall(0, 0, .1, .1, 2)
    s.finish(reach=.5)


def bridge():
    """Over the brook, four metres and one good jump long."""
    s = Site("bridge", 23)
    r = s.r
    L, W = 6.2, 1.9
    z = lambda x: .52 * (1 - (2 * x / L) ** 2)
    for sy in (-1, 1):
        pts = [Vector((x, sy * W * .40, z(x) - .16)) for x in np.linspace(-L / 2, L / 2, 9)]
        for a, b in zip(pts, pts[1:]):
            beam(s.m, a, b + (b - a) * .03, .16, .22, DARKOAK, r=r, rings=1)
        rail = [Vector((x, sy * (W / 2 + .02), z(x) + .82)) for x in np.linspace(-L / 2 + .15, L / 2 - .15, 9)]
        for a, b in zip(rail, rail[1:]):
            beam(s.m, a, b + (b - a) * .03, .09, .10, OAK, r=r, rings=1)
        for x in np.linspace(-L / 2 + .15, L / 2 - .15, 5):
            post(s.m, x, sy * (W / 2 + .02), z(x) - .2, z(x) + .90, .12, OAK, r)
        for x0, x1 in zip(np.linspace(-L / 2 + .15, L / 2 - .15, 5), np.linspace(-L / 2 + .15, L / 2 - .15, 5)[1:]):
            beam(s.m, (x0, sy * (W / 2 + .02), z(x0) + .10), (x1, sy * (W / 2 + .02), z(x1) + .74), .05, .05, OAK, up=Y, r=r, rings=1)
        s.wall(0, sy * (W / 2 + .02), L / 2, .06, 1.4)
    n = 26
    for i in range(n):
        x = lerp(-L / 2, L / 2, (i + .5) / n)
        sl = math.degrees(math.atan(-.52 * 8 * x / L / L))
        s.m.box((x, r.uniform(-.02, .02), z(x) + r.uniform(-.004, .008)), (L / n - .014, W + r.uniform(-.05, .08), .06), shade(PALEWOOD, r.uniform(.82, 1.05)), (0, -sl, r.uniform(-1.2, 1.2)), .012, mat="wood")
    s.finish(ground=True, reach=.5)


def fence():
    """One two-metre piece, along X, and a post at its start."""
    s = Site("fence", 25)
    r = s.r
    post(s.m, 0, 0, -.3, 1.02, .13, OAK, r)
    for z in (.36, .74):
        beam(s.m, (-.04, -.02, z), (2.04, -.02, z + r.uniform(-.03, .03)), .07, .10, PALEWOOD, r=r)
    for i in range(6):
        x = .22 + i * .315
        h = .92 + r.uniform(-.05, .05)
        s.m.prism([(-.055, .10), (.055, .10), (.055, h - .06), (0, h), (-.055, h - .06)], .03, shade(PALEWOOD, r.uniform(.88, 1.06)), lambda q, y, d, x=x: (x + q, -.075 - d, y), mat="wood")
    s.finish(reach=.4)


def gate():
    s = Site("gate", 26)
    r = s.r
    for x in (-.95, .95):
        post(s.m, x, 0, -.3, 2.25, .17, DARKOAK, r)
        s.wall(x, 0, .1, .1, 2.2)
    arc = [Vector((math.cos(a) * 1.08, 0, 2.15 + math.sin(a) * .42)) for a in np.linspace(math.pi, 0, 9)]
    for a, b in zip(arc, arc[1:]):
        for y in (-.16, .16):
            beam(s.m, a + Y * y, b + Y * y, .06, .09, OAK, r=r, rings=1, up=Y)
        beam(s.m, a - Y * .2, a + Y * .2, .05, .05, PALEWOOD, r=r, rings=1)
    for i in range(22):
        t = i / 21
        a = math.pi * (1 - t)
        p = Vector((math.cos(a) * 1.08, 0, 2.18 + math.sin(a) * .42))
        greens(s.m, p, .20, 7, r, .16)
        blossoms(s.m, p + Vector((0, -.10, .02)), (.18, .12, .16), 3, ("white", "red"), r, .05)
    g = MB("g")
    for z in (.30, .85):
        beam(g, (-.78, 0, z), (.78, 0, z), .06, .10, PALEWOOD, r=r)
    beam(g, (-.72, 0, .32), (.72, 0, .84), .05, .08, PALEWOOD, up=Y, r=r)
    for i in range(6):
        x = lerp(-.70, .70, i / 5)
        beam(g, (x, -.045, .12), (x, -.045, 1.02 + .10 * math.sin(math.pi * i / 5)), .10, .03, PALEWOOD, up=Y, r=r, rings=1)
    s.put(g, (-.86, -.78, 0), yaw=-100)            # it has been open for years
    s.finish(reach=.5)


def crate_kass():
    """Leave things in it overnight. Coins appear. Do not think about it."""
    s = Site("crate_kass", 27)
    r = s.r
    s.put(crate(r, .95, .62, "#c79a68"), solid=(.5, .5, .8))
    lid = MB("lid")
    for i in range(4):
        beam(lid, (-.5, -.36 + i * .24, 0), (.5, -.36 + i * .24, 0), .225, .045, PALEWOOD, r=r)
    s.put(lid, (0, .52, .70), tilt=(-68, 0))
    s.m.cyl((0, -.485, .34), .13, .02, "#e2b04a", 16, rot=(90, 0, 0))
    s.m.cyl((0, -.50, .34), .085, .02, "#3f5f96", 14, rot=(90, 0, 0))
    s.finish(reach=.4)


def long_table():
    """For feasts."""
    s = Site("long_table", 28)
    r = s.r
    s.put(table(r, 4.6, .95, .74), solid=(2.3, .48, .8))
    for y in (-.92, .92):
        s.put(bench(r, 4.2, back=False), (0, y, 0), solid=(2.1, .18, .5))
    s.t.box((0, 0, .748), (4.7, .46, .006), "#c9503c", bevel=.001, mat="toon_plain")
    food = [(-1.9, loaf(r)), (-1.35, basket(r, .17, .12, fill=("#d8483c", "#c8c04a"), n=9)), (-.8, bowl(r)), (-.3, loaf(r)), (.25, jar("#e2a34a")), (.45, jar("#c96a5a")), (.95, basket(r, .17, .12, fill=("#8a4a86", "#6a3a76"), n=14)), (1.5, bowl(r)), (1.95, loaf(r))]
    for x, g in food:
        s.put(g, (x, r.uniform(-.12, .12), .752), yaw=r.uniform(0, 180))
    for i in range(7):
        for y in (-.36, .36):
            s.put(cup(), (-1.95 + i * .65, y, .742), yaw=r.uniform(0, 360))
    for i in range(5):
        s.mark(f"seat_{i}", (-1.6 + i * .8, -.92, .44), 180)
        s.mark(f"seat_{i + 5}", (-1.6 + i * .8, .92, .44), 0)
    s.finish(reach=.4)


def seed_corner():
    """Two old walls and a ring of stones, where she stood every summer. A wall
    that has had the sun on it all day is still warm at midnight."""
    s = Site("seed_corner", 61)
    r = s.r

    def dry(a, b, high):
        """Laid without mortar from a to b; high(t) is how much of it still stands."""
        a, b = Vector((*a, 0)), Vector((*b, 0))
        L = (b - a).length
        d = (b - a) / L
        turn = math.degrees(math.atan2(d.y, d.x))
        z, k = -.06, 0
        while z < .72:
            h = r.uniform(.150, .185) - .010 * k
            x = -.10 if k % 2 else 0
            while x < L - .05:
                w = r.uniform(.26, .46)
                if z + h * .55 < high(min(1, max(0, (x + w / 2) / L))):
                    q = MB("q")
                    pebble(q, (0, 0, 0), (w * .54, .205 - .012 * k, h * .62), r.choice(STONE), r, segs=11, rows=7)
                    s.m.add(q, xf(a + d * (x + w / 2) + Z * (z + h / 2), (r.uniform(-4, 4), r.uniform(-3, 3), turn + r.uniform(-4, 4))))
                x += w * .95
            z += h * .96
            k += 1
        x = .05
        while x < L - .02:                               # flat ones on edge, all along the top
            if high(x / L) > .70:
                q = MB("q")
                pebble(q, (0, 0, 0), (.055, .165, .115), r.choice(STONE), r, segs=8, rows=6)
                s.m.add(q, xf(a + d * x + Z * (z + .045), (r.uniform(-5, 5), r.uniform(9, 19), turn)))
            x += r.uniform(.105, .135)

    dry((-1.29, -1.62), (-1.29, 1.29), lambda t: lerp(.20, .80, smooth(.02, .30, t)))
    dry((-1.29, 1.29), (1.70, 1.29), lambda t: lerp(.80, .16, smooth(.66, .97, t)))
    for p, k in (((-1.12, -1.86), 1.0), ((-1.42, -2.02), .8), ((1.86, 1.14), 1.0), ((2.06, 1.40), .75), ((-.86, -1.62), .6), ((1.62, .96), .55)):
        pebble(s.m, (*p, .05 * k), (.17 * k, .13 * k, .10 * k), r.choice(STONE), r, segs=10, rows=7)
    so = Soft(.028, .05)
    so.egg((0, 0, -.045), (.57, .57, .085), "#7a5640")
    so.warp = lambda q: .010 * np.sin(q[..., 0] * 23) * np.sin(q[..., 1] * 19 + 1) + .006 * np.sin(q[..., 0] * 51 + q[..., 1] * 37)
    so.paint.append(lambda P, N, C: blend(C, "#573c2e", .75 * ramp(fuzz(P, 14, 2), .46, .70)))
    so.build(s.m, "toon")
    n = 15                                               # the ring she laid
    for i in range(n):
        a = TAU * (i + r.uniform(-.12, .12)) / n
        q = MB("q")
        pebble(q, (0, 0, 0), (.115 * r.uniform(.85, 1.1), .080, .072), r.choice(STONE), r, segs=9, rows=6)
        s.m.add(q, xf((math.cos(a) * .56, math.sin(a) * .56, .025), (0, 0, math.degrees(a) + 90)))
    for c, rad, k in (((-1.22, 1.22, .46), .30, 26), ((-1.20, .55, .22), .22, 14), ((-.45, 1.18, .30), .24, 16), ((-1.26, 1.30, .80), .20, 14), ((-1.22, -.55, .10), .16, 9), ((.85, 1.16, .12), .18, 10)):
        greens(s.m, c, rad, k, r, .15)
    blossoms(s.m, (-1.10, 1.08, .52), (.22, .16, .24), 26, ("white", "blue"), r, .036)
    blossoms(s.m, (-.42, 1.04, .36), (.24, .08, .14), 16, ("blue",), r, .034)
    blossoms(s.m, (-1.04, .52, .26), (.08, .22, .12), 13, ("white", "gold"), r, .034)
    s.wall(-1.29, -.12, .22, 1.52, .85)
    s.wall(.12, 1.29, 1.45, .22, .85)
    s.mark("bed", (.0, -1.05, 0), 180)
    s.finish(reach=.35)


def lantern_line():
    """A rope between two posts and ten hooks, for the last night of autumn. Petra's work."""
    s = Site("lantern_line", 51)
    r = s.r
    L = 6.4
    for x in (-L / 2, L / 2):
        s.m.lathe([(.20, 0), (.19, .10), (.12, .16)], STONE[1], 9, c=(x, 0, 0))
        post(s.m, x, 0, 0, 2.86, .13, DARKOAK, r)
        k = 1 if x < 0 else -1
        beam(s.m, (x, 0, 2.70), (x - k * .30, 0, 2.70), .07, .07, DARKOAK, r=r)
        s.wall(x, 0, .1, .1, 2)
    f = lambda t: Vector((lerp(-L / 2, L / 2, t), 0, 2.66 - .42 * math.sin(math.pi * t)))
    s.m.tube([f(t) for t in np.linspace(0, 1, 23)], [.013, .013], "#d9c69a", 6, 40)
    for i in range(10):
        p = f((i + 1) / 11)
        low = .30 if i == 7 else 0                   # one hangs lower, as if for somebody who is sitting
        s.m.tube([p + Vector((0, .013, .012)), p + Vector((0, -.012, .016)), p - Z * .03, p - Z * (.05 + low), p + Vector((.020, 0, -.072 - low)), p + Vector((0, 0, -.092 - low)), p + Vector((-.022, 0, -.074 - low))],
                 [.0065, .0065, .006, .006, .006, .006, .003], "#4a4650", 6, 22, "metal")
        s.mark(f"hook_{i}", (p.x, 0, p.z - .086 - low), r.uniform(-25, 25))
    s.finish(ground=False)


def garland():
    """Flags and paper lanterns between two poles. It comes out for every feast there is."""
    s = Site("garland", 29)
    r = s.r
    L = 8.4
    for x in (-L / 2, L / 2):
        s.m.lathe([(.22, 0), (.20, .11), (.12, .17)], STONE[1], 9, c=(x, 0, 0))
        post(s.m, x, 0, 0, 3.42, .115, "#a37a52", r)
        for i in range(9):                               # a ribbon goes round and round, and ends in two tails
            a0, a1 = i * 1.25, (i + 1) * 1.25
            p, q = (Vector((x + math.cos(a) * .088, math.sin(a) * .088, 1.0 + a * .20)) for a in (a0, a1))
            s.m.tube([p, (p + q) / 2 + Vector((math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2), 0)) * .018, q], [(.010, .034)] * 3, "#d9483c", 6, 6, up=Z, cap0=False, cap1=False)
        s.m.ball((x, 0, 3.47), .085, "#e2b04a", 12, 8)
        for k in range(7):
            greens(s.m, (x + r.uniform(-.09, .09), r.uniform(-.09, .09), 3.34 + r.uniform(-.06, .05)), .10, 4, r, .13)
        s.wall(x, 0, .1, .1, 2)
    cols = ("#d9483c", "#e2b04a", "#3f7f74", "#f3e6c8", "#6a4a86", "#5f8fc0")
    for row, (hang, high, n) in enumerate(((.62, 3.36, 23), (1.05, 3.24, 25))):
        y = (-.03, .05)[row]
        f = lambda t: Vector((lerp(-L / 2, L / 2, t), y, high - hang * 4 * t * (1 - t)))
        s.m.tube([f(t) for t in np.linspace(0, 1, 17)], [.011, .011], "#e9dcb8", 5, 36)
        for i in range(n):
            t = (i + .5) / n
            p = f(t)
            if row == 0 and i % 4 == 3:
                s.m.tube([p, p - Z * .07], [.004, .004], "#4a4650", 5, 2)
                s.m.lathe([(.03, -.06), (.115, -.11), (.150, -.20), (.115, -.29), (.03, -.34)], "#ffcf78" if i % 8 == 3 else "#ffa868", 14, c=p, mat="lamp")
                for z in (-.06, -.34):
                    s.m.cyl(p + Z * (z - .01), .042, .022, "#8d4f38", 10)
                s.mark(f"light_{i // 4}", p - Z * .20)
            else:
                turn = r.uniform(-.25, .25)
                for o in (-1, 1):
                    q = [p + Vector((-.115, .004 * o, 0)), p + Vector((.115, .004 * o, 0)), p + Vector((turn * .1, .004 * o + turn * .12, -.27))]
                    n_ = (q[1] - q[0]).cross(q[2] - q[0]).y * o > 0
                    s.m.face([s.m.vert(v, cols[(i + row * 3) % 6]) for v in (q if n_ else q[::-1])], "toon", False)
    s.finish(ground=False)


def cave_mouth():
    s = Site("cave_mouth", 31)
    r = s.r
    so = Soft(.115, .10)
    rng = np.random.default_rng(5)

    def stone(c, q, seed):
        so._push(boulder(q, seed, 12, c), "+", .10, ("#9a96a6", "#928da0", "#a39dab")[seed % 3], None, v3(c) - v3(q), v3(c) + v3(q))
    for i, (x, y, z, w, d, h) in enumerate(((-2.75, .1, .55, 1.25, 1.35, 1.25), (-2.55, .3, 1.95, 1.05, 1.25, 1.0), (-1.75, .2, 3.1, 1.15, 1.30, .85),
                                            (-.1, .0, 3.55, 1.45, 1.35, .80), (1.65, .3, 3.15, 1.25, 1.30, .90), (2.55, .15, 1.95, 1.0, 1.25, 1.05),
                                            (2.85, -.05, .6, 1.3, 1.4, 1.3), (-3.9, .9, .5, 1.2, 1.4, .95), (4.05, 1.0, .5, 1.25, 1.4, .9),
                                            (-3.3, 1.9, 1.9, 1.7, 1.6, 1.7), (3.3, 2.0, 1.9, 1.7, 1.6, 1.7), (0, 2.2, 3.7, 2.6, 1.7, 1.5), (-1.4, -1.5, .12, .55, .5, .35), (3.6, -1.5, .15, .7, .6, .5))):
        stone((x, y, z), (w, d, h), 60 + i)
    so.egg((0, 3.4, 1.6), (2.6, 1.2, 2.2), "#6d6880")
    so.limb([(0, -2.6, 1.05), (0, .6, 1.10), (0, 2.6, 1.0)], [1.62, 1.50, 1.30], "#2a2430", op="-", k=.06)

    def tint(P, N, C):
        C = blend(C, "#b9b0b2", ramp(N[:, 2], .1, .9) * .7)
        C = blend(C, "#7a758c", ramp(-N[:, 2], -.1, .8) * .7)
        C = blend(C, "#7fa05a", ramp(N[:, 2] + .5 * (fuzz(P, 2.1, 3) - .5), .55, .75) * .85)
        inside = np.hypot(P[:, 0], P[:, 2] - 1.05) < 1.75
        return blend(C, "#1f1a2b", inside * ramp(P[:, 1], -.2, 1.5))
    so.paint.append(tint)
    so.build(s.m, "toon")
    s.m.f = [f for f in s.m.f if s.m.v[f[0][0]].z > -.4]
    for x, y, h, c in ((-1.95, -1.1, .60, "#8fd8e8"), (-1.62, -1.25, .36, "#b8a6f0"), (1.95, -1.0, .46, "#8fd8e8"), (1.1, 1.2, .55, "#b8a6f0"), (-1.0, 1.6, .7, "#8fd8e8")):
        crystal(s.m, (x, y, 0), h, c, r)
    for x, n in ((-1.95, 7), (-1.70, 9), (-1.42, 6), (-1.12, 3), (1.15, 3), (1.48, 6), (1.78, 8), (2.02, 5)):     # ivy down both sides
        for k in range(n):
            greens(s.m, (x + r.uniform(-.07, .07), -1.06 - .10 * min(k, 2), 3.35 - k * .17), .12, 4, r, .15)
    s.wall(-2.7, .6, 1.1, 1.6, 4)
    s.wall(2.7, .6, 1.1, 1.6, 4)
    s.wall(0, 2.6, 1.8, .5, 4)
    s.mark("in", (0, .3, 0), 180)
    s.mark("front", (0, -2.8, 0), 180)
    s.finish(reach=1.0)


def mottle(P, f, seed=0):
    """Patches without corners: three sizes of noise, none of them square to the world."""
    M = np.array(euler(31, 47, 18), dtype=np.float64)
    q = np.asarray(P, dtype=np.float64) @ M
    return .52 * fuzz(q, f, seed) + .30 * fuzz(q[:, ::-1], f * 2.1, seed + 1) + .18 * fuzz(q, f * 4.3, seed + 2)


def hidden_spring():
    """Under a slab of rock, behind some ferns, where everybody has walked past all their life."""
    s = Site("hidden_spring", 38)
    r = s.r
    low = lambda x: -.32 * x                                # the ground falls towards the lake
    so = Soft(.040, .05)

    def stone(c, q, seed, col="#918c9e"):
        so._push(boulder(q, seed, 12, c), "+", .05, col, None, v3(c) - v3(q), v3(c) + v3(q))
    stone((-1.28, .62, .55), (.72, 1.05, .82), 11, "#968fa2")
    stone((1.30, .55, .12), (.76, 1.00, 1.02), 14, "#8d889b")
    stone((-.10, 1.75, .40), (1.75, .75, 1.12), 17, "#87829a")
    stone((-2.02, -.02, .56), (.42, .46, .40), 21, "#9c97a8")
    stone((2.05, -.10, -.62), (.46, .52, .46), 23, "#8f8a9c")
    so.slab((.02, .52, 1.12), (1.62, 1.05, .10), "#a29dac", r=.09, k=.03)
    so.slab((.30, .72, 1.27), (1.05, .72, .07), "#a8a3b0", r=.07, k=.06)
    so.egg((0, .10, .40), (.76, 1.05, .56), "#2a2836", op="-", k=.10)
    # The basin is one stone, worn hollow, with a lip where the water leaves.
    so.egg((.02, -.68, -.16), (1.02, .80, .42), "#a19cab", k=.09)
    stone((-.74, -.98, .02), (.26, .22, .20), 31, "#a7a2ae")
    stone((.40, -1.30, -.12), (.24, .20, .20), 33, "#9a95a6")
    stone((.88, -.60, -.12), (.24, .27, .26), 35, "#a29dac")
    so.egg((0, -.68, .24), (.70, .50, .30), "#6f7f8e", op="-", k=.05)
    so.limb([(.34, -.84, .16), (.70, -.98, .13), (1.15, -1.10, -.02)], [.10, .085, .10], "#7d8593", op="-", k=.04)
    # A tongue of rock carries the water out of the dark, step by step.
    so.limb([(.04, 1.25, .33), (.02, .78, .25), (0, .42, .10), (0, .02, .0), (0, -.24, -.08)], [.27, .27, .27, .26, .22], "#8a8698", k=.07)
    so.warp = lambda q: .035 * np.sin(q[..., 0] * 3.1 + 1) * np.sin(q[..., 1] * 3.7) + .014 * np.sin(q[..., 0] * 9 + q[..., 2] * 6) * np.sin(q[..., 1] * 8) + .05 * q[..., 0] * (q[..., 2] > .9)

    def tint(P, N, C):
        C = blend(C, "#6f6a82", ramp(-N[:, 2], -.1, .8) * .6)
        C = blend(C, "#b8b1b4", ramp(N[:, 2], .3, 1) * .5)
        dry = ramp(np.hypot(P[:, 0], P[:, 1] + .68), .62, .95)
        C = blend(C, "#739a52", ramp(N[:, 2] * .55 + mottle(P, 1.7, 3) * .8, .62, .92) * .9 * dry)
        C = blend(C, "#5d8449", ramp(mottle(P, 2.6, 5), .52, .74) * ramp(.8 - P[:, 2], 0, .7) * .55 * dry)
        wet = (1 - dry) * ramp(.30 - P[:, 2], 0, .20)
        C = blend(C, "#5a6a7c", wet * .75)
        inside = ramp(.90 - np.abs(P[:, 0]), 0, .16) * ramp(1.0 - P[:, 2], 0, .06) * ramp(P[:, 1], -.45, .35)
        return blend(C, "#454159", inside * .92)
    so.paint.append(tint)
    so.build(s.m, "toon")
    s.m.f = [f for f in s.m.f if s.m.v[f[0][0]].z > low(s.m.v[f[0][0]].x) - .5]

    mid, rx, ry, top = (0, -.68), .74, .55, .105            # the water is level, although the hill is not
    n, rings = 40, []
    for k in (0, .35, .62, .84, 1.0):
        col = mix("#2f8496", "#a5dcd8", smooth(.35, 1.0, k))
        rings.append([s.m.vert(Vector((mid[0] + rx * k * math.cos(TAU * i / n), mid[1] + ry * k * math.sin(TAU * i / n), top)), col, None, Z) for i in range(n if k else 1)])
    for i in range(n):
        j = (i + 1) % n
        s.m.face((rings[0][0], rings[1][i], rings[1][j]), "pool")
        for p, q in zip(rings[1:], rings[2:]):
            s.m.face((p[i], q[i], q[j], p[j]), "pool")

    def runs(way, wide, steep):
        """Water that knows where it is going."""
        way, far, rows = [Vector(p) for p in way], 0, []
        for i, p in enumerate(way):
            d = (way[min(i + 1, len(way) - 1)] - way[max(i - 1, 0)]).normalized()
            q = Vector((d.y, -d.x, 0)).normalized()
            far += (p - way[i - 1]).length if i else 0
            rows.append([s.m.vert(p + q * wide[i] * e + Z * (.014 * (1 - e * e)), (steep[i], 0, 0), None, (Z + q * e * .3).normalized(), uv=(e * .36 + .5, far * 3.2)) for e in (-1, 0, 1)])
        for a, b in zip(rows, rows[1:]):
            for e in range(2):
                s.m.face((a[e], b[e], b[e + 1], a[e + 1]), "stream")
    runs([(.04, 1.20, .615), (.03, .96, .575), (.02, .76, .535), (.01, .58, .455), (0, .42, .385), (0, .22, .325), (0, .02, .275), (0, -.14, .215), (0, -.30, .112)],
         [.10, .13, .16, .15, .17, .18, .19, .23, .32], [.1, .2, .5, .9, .6, .4, .5, .9, .3])
    runs([(.44, -.88, .110), (.66, -.965, .098), (.86, -1.02, .05), (1.04, -1.06, -.09), (1.16, -1.09, low(1.16) + .05), (1.50, -1.16, low(1.5) + .04), (2.0, -1.16, low(2.0) + .03), (2.6, -1.08, low(2.6) + .0)],
         [.13, .085, .075, .085, .13, .10, .08, .02], [.1, .3, .7, 1.0, .8, .4, .4, .3])
    for i in range(24):                                     # what rolled down with the water
        x = r.uniform(.95, 2.7)
        q = r.uniform(.035, .10)
        pebble(s.m, (x, -1.12 + r.choice((-1, 1)) * r.uniform(.13, .34), low(x) + q * .1), (q * 1.15, q, q * .62), r.choice(("#a39fae", "#938ea0", "#b0a9b0", "#8a8c9a")), r, segs=10, rows=7)
    for x, y, q in ((-1.02, -.92, .13), (-1.12, -.66, .09), (-.42, -1.44, .10), (.02, -1.50, .07), (.74, -1.42, .12), (1.22, -.80, .11), (-1.30, -1.22, .10)):
        pebble(s.m, (x, y, low(x) + q * .25), (q * 1.25, q, q * .72), r.choice(("#a39fae", "#938ea0", "#b0a9b0")), r, segs=12, rows=8)
    leaf_dice.seed(38)
    for at, k, n, turn in (((-1.42, -.62, .40), 1.02, 11, (0, TAU)), ((-1.24, -1.34, .36), .80, 10, (0, TAU)), ((1.42, -.46, -.42), 1.10, 12, (0, TAU)), ((2.35, .30, -.72), .95, 10, (0, TAU)),
                           ((1.30, -1.62, -.42), .74, 9, (0, TAU)), ((-2.25, .62, .72), 1.05, 10, (0, TAU)), ((-1.05, .02, 1.20), .74, 7, (3.4, 6.0)), ((.95, -.22, 1.18), .82, 7, (3.3, 5.9)), ((-.15, 1.35, 1.34), .85, 9, (0, TAU))):
        fronds(s.m, at, k, n, 5, turn, lean=.16 if at[2] > 1 else 0)
    for x in (-.62, -.30, .12, .46):                        # what hangs over the edge
        greens(s.m, (x, -.42, 1.04 + .05 * x), .10, 5, r, .11, stretch=(1.4, .6, 1.0))
    s.wall(0, .85, 1.95, 1.0, 1.3)
    s.wall(0, -.68, .86, .62, .35)
    s.mark("cup", (0, -1.74, 0), 180)
    s.finish(reach=.8)


def crystal(m, at, h, col, r, n=5):
    for i in range(n):
        a = TAU * i / n + r.uniform(-.3, .3)
        k = 1 if i == 0 else r.uniform(.4, .75)
        d = Vector((math.cos(a) * .32 * (i > 0), math.sin(a) * .32 * (i > 0), 1)).normalized()
        c = Vector(at) + Vector((math.cos(a), math.sin(a), 0)) * .07 * (i > 0)
        w = h * .16 * (.6 + .5 * k)
        u = d.orthogonal().normalized()
        v = d.cross(u)
        ring = lambda z, q: [c + d * z + (u * math.cos(TAU * j / 6) + v * math.sin(TAU * j / 6)) * q for j in range(6)]
        m.rings([ring(0, w * .8), ring(h * k * .72, w), ring(h * k, .002)], [shade(col, .72), col, shade(col, 1.4)], "crystal", soft=False)


def _cave_rock():
    """The hill with a room in it."""
    so = Soft(.17, .6)
    rng = np.random.default_rng(9)
    so.egg((0, 0, 2.2), (12.5, 10.0, 6.4), "#6d6880")
    so.egg((0, 0, 2.3), (10.6, 8.2, 5.0), "#5d5870", op="-", k=.4)
    so.slab((0, 0, -1.0), (12, 10, 1.0), "#7a7488", r=.05, k=.5)
    for i in range(18):                            # teeth of the hill
        a, q = rng.uniform(0, TAU), rng.uniform(4.5, 8.0)
        x, y = math.cos(a) * q, math.sin(a) * q * .78
        h = rng.uniform(.7, 2.2)
        if abs(x) < 2.2 and y < -3:
            continue
        so.limb([(x, y, 6.8 - q * .30), (x + .1, y, 6.6 - q * .30 - h)], [.55, .05], "#7a7490", k=.35)
        if i % 2:
            so.limb([(x * 1.02, y, -.1), (x, y, h * .7)], [.55, .06], "#7a7490", k=.35)
    so.limb([(0, -6.0, .9), (0, -9.4, 1.0), (0, -12, 1.2)], [1.5, 1.4, 1.4], "#5d5870", op="-", k=.3)
    so.warp = lambda q: .12 * np.sin(q[..., 0] * 1.9 + 1) * np.sin(q[..., 1] * 1.7) * np.sin(q[..., 2] * 2.1) + .05 * np.sin(q[..., 0] * 5) * np.sin(q[..., 1] * 4.6) * (q[..., 2] > .35)
    return so, rng


def cave():
    """The chamber under the hill, where one lamp has to become many."""
    s = Site("cave", 33)
    r = s.r
    so, rng = _cave_rock()

    def tint(P, N, C):
        C = blend(C, "#8b84a4", .5 * ramp(np.sin(P[:, 2] * 3 + np.sin(P[:, 0] * 1.2) * 1.5), .2, .8))
        C = blend(C, "#5a7a78", .35 * ramp(np.sin(P[:, 0] * .8) * np.sin(P[:, 1] * .9 + 1), .3, .8))
        return blend(C, "#8d86a0", .5 * ramp(N[:, 2], .6, .95))
    so.paint.append(tint)
    P, Fc, N = so.build(s.m, "rock")
    # only what can be seen from inside
    keep = [f for f in s.m.f if all((s.m.v[i].x / 11.7) ** 2 + (s.m.v[i].y / 9.2) ** 2 + ((s.m.v[i].z - 2.2) / 5.8) ** 2 < 1.02 or s.m.v[i].y < -7 for i in f[0]) and s.m.v[f[0][0]].z > -.6]
    s.m.f = keep
    for i in range(16):
        a, q = rng.uniform(0, TAU), rng.uniform(6.2, 8.4)
        x, y = math.cos(a) * q, math.sin(a) * q * .78
        if y < -4.5:
            continue
        crystal(s.m, (x, y, .02), rng.uniform(.4, 1.3), ("#8fd8e8", "#b8a6f0", "#f0b8d8")[i % 3], r)
    for a in range(20):
        t = TAU * a / 20
        x, y = math.cos(t) * 9.6, math.sin(t) * 7.4
        if y < -5.5 and abs(x) < 3:
            continue
        s.wall(x, y, 1.7, .8, 4, math.degrees(math.atan2(math.cos(t) * 7.4, -math.sin(t) * 9.6)))
    s.mark("out", (0, -7.6, 0), 0)
    s.finish(reach=1.4, ground=False)


def lamp_moss():
    """What Maya needs from the last corner: moss all over the rock, and small lamps all over the moss.
    It is made for that corner and nothing else, so it sits where the cave sits."""
    s = Site("lamp_moss", 52)
    r = s.r
    P, _, N = _cave_rock()[0].build(MB("rock"), "rock")
    P, N = np.asarray(P), np.asarray(N)
    mid = np.array([7.0, -4.6])
    far = np.hypot(P[:, 0] - mid[0], P[:, 1] - mid[1])
    inside = (P[:, 0] / 11.4) ** 2 + (P[:, 1] / 8.9) ** 2 < 1
    want = np.clip(1.15 - far / 2.7, 0, 1) ** .8 * np.clip(1.12 - P[:, 2] / 2.5, 0, 1) * (P[:, 2] > -.1) * inside
    order = np.argsort(-want * np.random.default_rng(3).random(len(P)) ** .35)
    spots = []
    for i in order[:9000]:
        if want[i] < .05 or len(spots) > 520:
            break
        p = P[i]
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 > .016 for q, _, _ in spots):
            spots.append((p, N[i], want[i]))
    for p, n, k in spots:
        n = Vector([float(v) for v in n]).normalized()
        q = r.uniform(.09, .17) * (.55 + .6 * float(k))
        bump = MB("bump")
        pebble(bump, (0, 0, 0), (q * r.uniform(.9, 1.3), q * r.uniform(.9, 1.3), q * r.uniform(.45, .8)), r.choice(("#3c7448", "#46824c", "#548f4e", "#33684a")), r, "toon_plain", 9, 5)
        c = Vector([float(v) for v in p])
        s.m.add(bump, Matrix.Translation(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(r.uniform(0, TAU), 4, "Z"))
        side = n.cross(Vector((.3, .2, 1))).normalized()
        for _ in range(r.choice((0, 1, 1, 2, 3))):
            foot = c + n * q * .35 + side * r.uniform(-q, q) * .7
            up = (n * .7 + Z * .9 + side * r.uniform(-.4, .4)).normalized()
            tip = foot + up * r.uniform(.07, .17)
            s.m.tube([foot, foot.lerp(tip, .55) + side * r.uniform(-.012, .012), tip], [.0045, .0035, .0025], "#8fc070", 4, 5, "toon_plain")
            s.m.ball(tip, (.013, .013, .016), "#ffffff", 7, 5, mat="glow")
    s.finish(ground=False)


# ======================================================================== Elun
def elun_arch():
    """The Invi build with memory. It holds as long as two of them agree on it."""
    s = Site("elun_arch", 41)
    for k, (R, w) in enumerate(((1.75, .10), (2.05, .055))):
        for sx in (-1, 1):
            s.m.tube([(sx * R, 0, 0), (sx * R * 1.02, 0, 1.5), (sx * R * .80, 0, 2.75), (sx * R * .34, 0, 3.62 + k * .22), (0, 0, 3.95 + k * .30)], [w * 1.5, w, w, w * .8, w * .3], "#e6f0ff", 10, 26, "invi_stone")
    for i in range(7):
        t = i / 6
        a = math.pi * t
        p = Vector((math.cos(a) * 1.2, 0, 2.2 + math.sin(a) * 1.15))
        s.m.lathe([(.002, -.24), (.05, -.12), (.035, -.02), (.004, .02)], "#ffffff", 8, c=p, mat="invi_stone")
    s.finish(ground=False)


def elun_hall():
    """The Hall of First Voices."""
    s = Site("elun_hall", 43)
    n = 10
    for i in range(n):
        a = TAU * (i + .5) / n
        x, y = math.cos(a) * 5.2, math.sin(a) * 4.4
        if y < -3.6 and abs(x) < 2.2:
            continue
        s.m.tube([(x, y, 0), (x * 1.02, y * 1.02, 2.2), (x * .84, y * .84, 4.0), (x * .36, y * .36, 5.4), (0, 0, 5.9)], [.17, .10, .085, .06, .02], "#e6f0ff", 10, 30, "invi_stone")
        s.m.lathe([(.34, 0), (.30, .12), (.20, .24), (.17, .3)], "#e6f0ff", 12, c=(x, y, 0), mat="invi_stone")
        b = TAU * (i + 1.5) / n
        p, q = Vector((x * 1.0, y * 1.0, 2.7)), Vector((math.cos(b) * 5.2, math.sin(b) * 4.4, 2.7))
        s.m.tube([p, (p + q) / 2 - Z * .5, q], [.02, .015, .02], "#ffffff", 6, 12, "invi_stone")
        s.m.lathe([(.002, -.38), (.09, -.20), (.07, -.05), (.004, .02)], "#ffffff", 10, c=(p + q) / 2 - Z * .55, mat="invi_stone")
    for k in range(3):
        s.m.lathe([(3.4 - k * .75, .0 + k * .11), (3.4 - k * .75, .11 + k * .11)], "#e6f0ff", 40, mat="invi_stone")
    s.mark("middle", (0, 0, .33))
    s.finish(ground=False)


def elun_mirror():
    """What the mirrors hang from: a thread of light and a hook. The mirrors are items/mirror."""
    s = Site("elun_mirror", 45)
    s.m.tube([(0, 0, 1.76), (.012, 0, 2.6), (-.010, 0, 3.5), (0, 0, 4.6)], [.007, .006, .005, .003], "#fff2c8", 6, 24, "invi_gold")
    s.m.tube([(0, 0, 1.79), (.034, 0, 1.745), (.020, 0, 1.700), (-.022, 0, 1.712)], [.010, .010, .009, .003], "#fff2c8", 7, 12, "invi_gold")
    s.finish(ground=False)


def elun_game():
    """Bel and Hask's board. It has been one move from finished for three centuries."""
    s = Site("elun_game", 47)
    r = s.r
    s.m.lathe([(.16, 0), (.10, .10), (.08, .50), (.46, .60), (.50, .64), (.50, .67)], "#e6f0ff", 24, mat="invi_stone")
    for i in range(23):
        a, q = i * 2.399963, .43 * math.sqrt((i + .5) / 23)
        h = .05 + .09 * r.random()
        k = r.choice(((.022, .4), (.018, 1.0), (.028, .2)))
        s.m.lathe([(k[0], 0), (k[0] * .6, h * .5), (k[0] * (.5 + k[1] * .6), h * .8), (.002, h)], r.choice(("#fff2c8", "#e6f0ff", "#ffd8e8")), 9, c=(math.cos(a) * q, math.sin(a) * q, .67), mat="invi_gold" if i % 3 == 0 else "invi_stone")
    s.finish(ground=False)


ALL = {f.__name__: f for f in (home, bakery, forge, healer, cottage, weaver, wagon, old_well, square, lamp_post, signpost, bridge, fence, gate, crate_kass, seed_corner, long_table, garland, lantern_line, lamp_moss, cave_mouth, cave, hidden_spring, elun_arch, elun_hall, elun_mirror, elun_game)}


def build_all(names=None):
    import quarters
    every = {**ALL, **quarters.ALL}
    for n in names or every:
        reset()
        every[n]()
