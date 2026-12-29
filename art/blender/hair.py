"""Hair as overlapping locks. Every lock starts at the crown or the parting,
follows the skull, then falls free, so the lines flow the way drawn hair does."""
from lib import *

CHUNKY = 1.34
FINE = .80                                               # guide hairs in the model, with up to 24 strands per guide at runtime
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
        s.fine = FINE                                    # above 0: single strands (how many, against the usual) over a dark core
        mb.custom_normals = True

    def strands(s, frames, w, t, first, tone=0.0, own=None, share=1.0, beard=False):
        """Single hairs over one lock. frames: (point, side, normal, width, thickness, u, weights) from root to tip.
        They wander a little, some stop early, and a few want to be somewhere else. own: the vertex they get their shade from."""
        mb, r, k = s.mb.__dict__.setdefault("fine", MB("Strands")), s.rnd, s.k
        mb.custom_normals = True
        src = mb.__dict__.setdefault("source", [])
        m = len(frames) - 1
        for _ in range(max(4, int(w / (.00088 * k) * s.fine * share))):
            a0, ph, fr = r.uniform(-1.04, 1.04), r.uniform(0, TAU), r.uniform(2.0, 5.5)
            deep, wild = r.random() ** 2 * .36, r.random() < (.014 if beard else .036)
            end = 1 - .34 * r.random() ** 1.6 if not wild else r.uniform(.66, .95)
            start, num = r.uniform(0, .05), mb.__dict__.setdefault("count", 0)
            mb.count += 1
            wide, light = r.uniform(.00048, .00080) * k, r.uniform(-.055, .055)
            rows, n = [], max(7, m // 2)
            for i in range(n + 1):
                u = lerp(start, end, i / n)
                x = min(u * m, m - 1e-6)
                j, f = int(x), x - int(x)
                A, B = frames[j], frames[j + 1]
                p, sd, no = A[0].lerp(B[0], f), A[1].lerp(B[1], f).normalized(), A[2].lerp(B[2], f).normalized()
                ww, tt = lerp(A[3], B[3], f), lerp(A[4], B[4], f)
                ww = max(ww, w * .13 * smooth(.5, .9, u))        # the end of a real lock is a brush, not a needle
                a = a0 + .12 * math.sin(u * fr + ph) * smooth(0, .3, u) + (.48 * math.copysign(u * u, a0) if wild else 0)
                b = math.sqrt(max(0, 1 - min(1, abs(a)) ** 2))
                q = p + sd * (a * ww) + no * (b * tt * (1 - deep) + (.0065 * k * math.sin(u * 2.6) if wild else .0006 * k))
                out = (sd * (a * .80) + no * (b + .20)).normalized()
                rows.append((q, out, u, A[6], (a, j)))
            for i, (q, out, u, wt, (a, j)) in enumerate(rows):
                tan = (rows[min(i + 1, n)][0] - rows[max(i - 1, 0)][0]).normalized()
                ac = out.cross(tan).normalized()
                h = wide * lerp(.55, 1, smooth(0, .12, i / n)) * max(.16, 1 - (i / n) ** 3)
                big = (q - s.o)
                nn = out.lerp(Vector((big.x, big.y, big.z * (1 if big.z > 0 else .12))).normalized(), .69).normalized()
                c = shade(mix(s.col, s.tip, smooth(.25, 1.0, u) * .85), 1 + light + tone * .8 - .20 * smooth(.22, 0, u) - deep * .35)
                rib = min(range(6), key=lambda e: abs(RIB[e][0] - a))
                for e in (-1, 1):
                    # The second component follows the whole lock. It survives the import
                    # and lets the light sweep across a group of hairs in one brush stroke.
                    mb.vert(q + ac * (h * e), c, wt, nn, uv=(num + .5 + .25 * e, u - 2 if beard else u), uv2=(h * 1000, a))
                    src.append(own if own is not None else first + j * len(RIB) + rib)
                if i:
                    z = len(mb.v)
                    mb.face((z - 4, z - 3, z - 1, z - 2), "strand")

    def on(s, az, el, off=.012):
        return s.h.out(aim(az, el), off)

    def face(s, x, z, off=.012):
        return s.h.at(x, z, off)

    def lock(s, pts, w=.018, t=None, n=None, root=.45, taper=2.3, twist=0.0, tone=None, soft=.55, fat=1.0, center=None, bare=False, beard=False):
        """pts: control points (world). w: half width. t: thickness."""
        k = s.k
        w, t = w * k * CHUNKY, (t or w * .42) * k * fat * 1.12       # few big shapes, the way hair is drawn
        path = catmull(pts, n or max(10, (len(pts) - 1) * 5))
        m = len(path) - 1
        c = center or s.o + Vector((0, .006, .0)) * k
        tone = tone if tone is not None else s.rnd.uniform(-.09, .09)
        roll, seed = s.rnd.uniform(-.12, .12), s.rnd.random()
        rows, frames, first = [], [], len(s.mb.v)
        thin, flat, skin_ = (.91, .82, "hair_core") if s.fine else (1, 1, "hair")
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
            born = lerp(.22, 1, smooth(0, .09, u))           # locks grow out of the head, they are not glued on
            ww = w * born * lerp(root, 1, smooth(0, .34, u)) * max(.012, 1 - u ** taper)
            tt = t * born * lerp(.55, 1, smooth(0, .3, u)) * max(.02, 1 - u ** (taper * 1.1))
            wt = s.weights(p)
            frames.append((p, side, nor, ww, tt, u, wt))
            ww, tt = ww * thin, tt * flat
            # A calm, rounded normal keeps the shading in big shapes.
            big = Vector((out.x, out.y, out.z)).normalized()
            row = []
            for a_, b_ in RIB:
                q = p + side * (a_ * ww) + nor * (b_ * tt)
                geo = (side * (a_ * .85) + nor * (b_ + .25)).normalized()
                nn = geo.lerp(big, soft).normalized() if b_ >= 0 else (nor * -.4 + big * .6).normalized()
                cc = mix(s.col, s.tip, smooth(.30, 1.0, u) * .85)
                cc = shade(cc, (1 + tone - (.30 if b_ < 0 else 0) - .16 * smooth(.25, 0, u)) * (.90 if s.fine else 1))
                j = s.mb.vert(q, cc, wt, nn, uv=((a_ * .5 + .5) * .9 + seed * 7, u - 2 if beard else u))
                row.append(j)
            rows.append(row)
        r = len(RIB)
        if bare:                                         # only the single hairs, nothing underneath
            s.strands(frames, w, t, first, tone, beard=beard)
            return path
        for i in range(m):
            for j in range(r):
                l = (j + 1) % r
                s.mb.face((rows[i][j], rows[i][l], rows[i + 1][l], rows[i + 1][j]), skin_)
        s.mb.face(rows[0][::-1], skin_)
        s.mb.face(rows[-1], skin_)
        if s.fine:
            s.strands(frames, w, t, first, tone, beard=beard)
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
                lim = lerp(37 + line, -4, smooth(38, 84, a)) if a < 84 else lerp(-4, -46, smooth(84, 130, a))
                keep = smooth(lim - 7, lim + 3, el)
                p = s.h.out(d, lerp(-.020, off, keep))
                row.append(s.mb.vert(p, c, {"Head": 1}, d, uv=(j / segs * 9, .1)))
            ring_ids.append(row)
        for i in range(rows):
            for j in range(segs):
                k = (j + 1) % segs
                s.mb.face((ring_ids[i][j], ring_ids[i + 1][j], ring_ids[i + 1][k], ring_ids[i][k]), "hair")
        if s.fine:                                       # hair on the parting too, where locks leave the head bare
            for i in range(46):
                a = 360 * (i + .5) / 46 - 180
                f = abs(a)
                lim = lerp(37 + line, -4, smooth(38, 84, f)) if f < 84 else lerp(-4, -46, smooth(84, 130, f))
                s.lock(s.flow(a, max(lim + 3, -20), .0085, steps=5), .021, .006, n=18, root=.5, taper=9, bare=True)

    def tuft(s, a, b, side, nor, w, t, ws, own, tone=0.0):
        """Single hairs round a short thick piece, from a to b: one link of a plait."""
        if not s.fine:
            return
        for g in (1, -1):
            fr = []
            for i in range(7):
                u = i / 6
                q = math.sin(math.pi * lerp(.14, .86, u))
                fr.append((a.lerp(b, u) , side, nor * g, w * q, t * q, u, ws))
            s.strands(fr, w, t, 0, tone, own, 1.0 if g > 0 else .6)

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
