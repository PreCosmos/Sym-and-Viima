"""Hair as overlapping locks. Every lock starts at the crown or the parting,
follows the skull, then falls free, so the lines flow the way drawn hair does."""
from lib import *

RIB = [(-1, 0), (-.62, .74), (-.2, 1.0), (.22, .96), (.64, .70), (1, 0), (.5, -.34), (-.5, -.34)]


def slerp(a, b, t):
    a, b = Vector(a).normalized(), Vector(b).normalized()
    w = a.angle(b)
    if w < 1e-4:
        return a
    return (a * math.sin((1 - t) * w) + b * math.sin(t * w)) / math.sin(w)


def aim(az, el):
    """Direction from the head's centre. az 0 = face, + = their left; el up."""
    a, e = math.radians(az), math.radians(el)
    return Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))


class Hair:
    def __init__(s, mb, head, col, tip=None, seed=1, whorl=(12, 74)):
        s.mb, s.h, s.k, s.o = mb, head, head.k, head.o
        s.col, s.tip = rgb(col), rgb(tip or shade(col, 1.25))
        s.rnd = random.Random(seed)
        s.whorl = aim(180 - whorl[0], whorl[1])
        s.weights = lambda p: {"Head": 1}
        mb.custom_normals = True

    def on(s, az, el, off=.012):
        return s.h.out(aim(az, el), off)

    def face(s, x, z, off=.012):
        return s.h.at(x, z, off)

    def lock(s, pts, w=.018, t=None, n=None, root=.45, taper=2.3, twist=0.0, tone=None, soft=.55, fat=1.0, center=None):
        """pts: control points (world). w: half width. t: thickness."""
        k = s.k
        w, t = w * k, (t or w * .42) * k * fat
        path = catmull(pts, n or max(10, (len(pts) - 1) * 5))
        m = len(path) - 1
        c = center or s.o + Vector((0, .006, .0)) * k
        tone = tone if tone is not None else s.rnd.uniform(-.09, .09)
        roll, seed = s.rnd.uniform(-.12, .12), s.rnd.random()
        rows = []
        for i, p in enumerate(path):
            u = i / m
            tan = (path[min(i + 1, m)] - path[max(i - 1, 0)]).normalized()
            out = p - c
            if not center:
                out.z *= 1.0 if out.z > 0 else .12
            side = tan.cross(out)
            side = side.normalized() if side.length > 1e-6 else X
            nor = side.cross(tan).normalized()
            a = roll + math.radians(twist) * u
            side, nor = side * math.cos(a) + nor * math.sin(a), nor * math.cos(a) - side * math.sin(a)
            ww = w * lerp(root, 1, smooth(0, .34, u)) * max(.012, 1 - u ** taper)
            tt = t * lerp(.55, 1, smooth(0, .3, u)) * max(.02, 1 - u ** (taper * 1.1))
            # A calm, rounded normal keeps the shading in big shapes.
            big = Vector((out.x, out.y, out.z)).normalized()
            row = []
            for a_, b_ in RIB:
                q = p + side * (a_ * ww) + nor * (b_ * tt)
                geo = (side * (a_ * .85) + nor * (b_ + .25)).normalized()
                nn = geo.lerp(big, soft).normalized() if b_ >= 0 else (nor * -.4 + big * .6).normalized()
                cc = mix(s.col, s.tip, smooth(.30, 1.0, u) * .85)
                cc = shade(cc, 1 + tone - (.30 if b_ < 0 else 0) - .16 * smooth(.25, 0, u))
                j = s.mb.vert(q, cc, s.weights(p), nn, uv=((a_ * .5 + .5) * .9 + seed * 7, u))
                row.append(j)
            rows.append(row)
        r = len(RIB)
        for i in range(m):
            for j in range(r):
                l = (j + 1) % r
                s.mb.face((rows[i][j], rows[i][l], rows[i + 1][l], rows[i + 1][j]), "hair")
        s.mb.face(rows[0][::-1], "hair")
        s.mb.face(rows[-1], "hair")
        return path

    def cap(s, line=.0, off=.004, col=None):
        """A skullcap underneath, so no scalp ever shows between locks."""
        rows, segs = 22, 40
        c = shade(col or s.col, .78)
        ring_ids = []
        for i in range(rows + 1):
            el = lerp(89, -48, i / rows)
            row = []
            for j in range(segs):
                az = 360 * j / segs
                d = aim(az, el)
                a = abs((az + 180) % 360 - 180)
                lim = lerp(46 + line, -4, smooth(38, 84, a)) if a < 84 else lerp(-4, -46, smooth(84, 130, a))
                keep = smooth(lim - 7, lim + 3, el)
                p = s.h.out(d, lerp(-.020, off, keep))
                row.append(s.mb.vert(p, c, {"Head": 1}, d, uv=(j / segs * 9, .1)))
            ring_ids.append(row)
        for i in range(rows):
            for j in range(segs):
                k = (j + 1) % segs
                s.mb.face((ring_ids[i][j], ring_ids[i + 1][j], ring_ids[i + 1][k], ring_ids[i][k]), "hair")

    def flow(s, az, el, lift=.016, start=None, steps=4, arc=0.0):
        """Points over the skull from the crown (or `start`) to a direction."""
        a = start if start is not None else s.whorl
        b = aim(az, el)
        out = []
        for i in range(steps + 1):
            t = i / steps
            d = slerp(a, b, t)
            if arc:
                d = (d + a.cross(b).normalized() * math.sin(t * math.pi) * arc).normalized()
            out.append(s.h.out(d, lift * lerp(.45, 1, smooth(0, .6, t))))
        return out
