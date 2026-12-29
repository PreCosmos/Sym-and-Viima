"""Clothes and hairstyles that several people share. Each function sews one thing
onto a Fit, which knows the wearer's measurements and what they already have on."""
from characters import *

RAD = math.radians


class Fit:
    def __init__(s, person):
        b, J = person.b, person.b.J
        s.p, s.b, s.J, s.W, s.mb, s.near = person, b, J, person.w, person.body, person.near
        s.waist, s.nk, s.k = J["spine"].z + .006, J["neck"], J["neck"].z / 1.372
        ring = [q for q, x in zip(b.v, b.vsets) if abs(q[2] - s.waist) < .012 and not x & ARM]
        s.y0 = (max(q[1] for q in ring) + min(q[1] for q in ring)) / 2
        s.wx, s.wy = max(q[0] for q in ring), (max(q[1] for q in ring) - min(q[1] for q in ring)) / 2
        s.sx = J["shoulder_L"].x
        s.broad = max(.80, min(1.45, s.sx / .152))            # against somebody ordinary: for shawls
        s.round_hips = max(q[0] for q, x in zip(b.v, b.vsets) if abs(q[2] - J["hips"].z) < .02 * b.h and not x & ARM)
        s.worn = []

    # ------------------------------------------------------------- measuring
    def axis(s, z):
        return Vector((0, s.y0, z))

    def arm(s, p):
        """0 at the shoulder, .5 at the elbow, 1 at the wrist."""
        n = "_L" if p.x > 0 else "_R"
        a, e, w = (s.J[j + n] for j in ("shoulder", "elbow", "wrist"))
        d = (w - e)
        t = (p - e).dot(d) / d.length_squared
        if t > 0:
            return .5 + .5 * t
        d = (e - a)
        return .5 * max(0, min(1, (p - a).dot(d) / d.length_squared))

    def sleeved(s, p):
        """Is this a point of an arm, and not of the trunk beside it?"""
        if not hasattr(s, "_kd"):
            s._kd = KDTree(len(s.b.v))
            for i, q in enumerate(s.b.v):
                s._kd.insert(Vector(q), i)
            s._kd.balance()
        x = s.b.vsets[s._kd.find(p)[1]]
        return bool(x & ARM) and not x & {CHEST, WAIST} and s.arm(p) > .10

    def on_arm(s, n, u):
        a, e, w = (s.J[j + n] for j in ("shoulder", "elbow", "wrist"))
        q = a.lerp(e, u * 2) if u < .5 else e.lerp(w, u * 2 - 1)
        return q, ((a - e) if u < .5 else (e - w)).normalized()

    def outer(s, skin=True, arms=True):
        """Everything worn so far as one surface."""
        v, f = [], []
        for g in s.worn:
            no = set() if arms else {i for i, q in enumerate(g.v) if abs(q.x) > s.sx * .7 and s.sleeved(q)}
            f += [tuple(i + len(v) for i in q) for q in g.f if not no.intersection(q)]
            v += [tuple(q) for q in g.v]
        if skin:
            f += [tuple(i + len(v) for i in q) for q, st in zip(s.b.faces, s.b.sets) if arms or int(st) not in ARM]
            v += [tuple(q) for q in s.b.v]
        return BVHTree.FromPolygons(v, f)

    def hug(s, tree, p, off, reach=.32):
        c = s.axis(p.z)
        d = Vector((p.x, p.y - s.y0, 0)).normalized()
        h = tree.ray_cast(c + d * reach, -d, reach)[0]
        return (h or c + d * .13) + d * off

    def clear(s, sheet, gap=.006):
        """Move hanging cloth outside everything that is already worn."""
        t = s.outer(arms=False)
        reach = max(.19 * s.k, s.wx * 1.35)         # stops short of the sleeves
        for i, p in enumerate(sheet.v):
            d = Vector((p.x, p.y - s.y0, 0))
            r = d.length
            if r < 1e-5 or r > reach:
                continue
            d /= r
            h = t.ray_cast(s.axis(p.z) + d * reach, -d, reach)[0]
            if h:
                q = Vector((h.x, h.y - s.y0, 0)).length + gap
                if q > r:
                    sheet.v[i] = s.axis(p.z) + d * q
        return sheet

    def ride(s, tree, pts, off, n=40):
        """A strap's path that lies on top of whatever it crosses."""
        path = catmull([Vector(p) for p in pts], max(2, n // (len(pts) - 1)))
        for rnd in range(3):
            for i, p in enumerate(path):
                q, nn, _, _ = tree.find_nearest(p)
                if q:
                    if nn.dot(q - s.axis(q.z - .05)) < 0:
                        nn = -nn
                    path[i] = q + nn * off
            if rnd < 2:
                path = [path[0]] + [(path[i - 1] + path[i] * 2 + path[i + 1]) / 4 for i in range(1, len(path) - 1)] + [path[-1]]
        return path

    # ---------------------------------------------------------------- pieces
    def shirt(s, sleeve=1.0, neck=.050, dip=.0, loose=.0095, wide=.019, puff=.010, grow=.085, tuck=.035, tight=True, gather=0):
        J, nk, waist = s.J, s.nk, s.waist

        def push(p, n):
            ax = abs(p.x)
            t = smooth(s.sx, J["elbow_L"].x, ax)
            cuff = smooth(sleeve - .16, sleeve - .02, s.arm(p)) if ax > s.sx and tight else 0
            pf = puff * smooth(waist, waist + .04, p.z) * smooth(waist + .13, waist + .05, p.z) * (ax < s.sx)
            if gather and ax > s.sx:
                # Extra material above the cuff, gathered back into the band.
                u = s.arm(p)
                pf += gather * smooth(s.sx, s.sx + .044, ax) * smooth(0, .14, u) * smooth(sleeve, sleeve - .11, u)
            return p + n * (lerp(loose + wide * t, .0045, cuff) + pf)

        def keep(p):
            if s.sleeved(p):
                return s.arm(p) < sleeve + .02
            return waist - tuck < p.z < nk.z + neck - dip * smooth(.07, .0, abs(p.x)) * (p.y < s.y0)
        sh = s.W.cut({CHEST, WAIST, DELTOID, UPPER, FORE, NECK}, push, keep=keep, relax=3)
        ends = [s.on_arm(n, sleeve) for n in ("_L", "_R")]

        def pin(p):
            k = smooth(nk.z + neck - .050 - dip, nk.z + neck - .026 - dip * .6, p.z) if abs(p.x) < .09 else 0
            if tight:
                for e, d in ends:
                    if (p - e).length < .10:
                        k = max(k, smooth(.045, .026, (p - e).dot(d)))
            return max(k, smooth(waist + .006, waist - .016, p.z) if abs(p.x) < s.sx + .02 and not s.sleeved(p) else 0)
        sh = s.W.drape(sh, pin, frames=32, stiff=10, bend=.45, grow=grow, mass=.2)
        s.worn.append(sh)
        return sh

    def cuffs(s, sheet, u, col, wide=.017, mat="cloth", fat=1.0):
        t = sheet.bvh()
        for n in ("_L", "_R"):
            c, d = s.on_arm(n, u)
            bone = "LowerArm" if u > .5 else "UpperArm"
            wrap(s.mb, [t, s.b.tree], c + d * wide, d, [(-.002, -wide), (.0035 * fat, -wide), (.0055 * fat, -wide * .75), (.0055 * fat, wide * .7), (.0035 * fat, wide), (-.004, wide)],
                 col, {bone + n: 1}, mat, 36, miss=.03, calm=6, far=.09)

    def own_side(s, p, q):
        """The inside of one trouser leg stays on its side of the other."""
        if abs(p.x) < .001 or p.z > s.b.crotch:
            return q
        sd = 1 if p.x > 0 else -1
        q.x = sd * max(q.x * sd, .0035 * smooth(s.b.crotch, s.b.crotch - .03, p.z))
        return q

    def trousers(s, low, col, col2=None, room=.016, grow=.075, soft=2, up=9.0):
        """Tucked in at height `low` (the top of the boots). up: nothing above this, because a skirt hides it."""
        w = s.waist
        tr = s.W.cut({THIGH, CALF, WAIST}, lambda p, n: s.own_side(p, p + n * (.010 + room * smooth(low - .02, low + .10, p.z) * smooth(w, w - .12, p.z))), keep=lambda p: low - .05 < p.z < w + .012, relax=3)
        tr = s.W.drape(tr, lambda p: max(smooth(w - .05, w - .01, p.z), smooth(low + .03, low, p.z)), frames=26, stiff=12, bend=.8, grow=grow)
        whole, tr.f = tr.f, [f for f in tr.f if min(tr.v[i].z for i in f) < up]
        tr.emit(s.mb, lambda p, n: mix(col, col2 or shade(col, .82), smooth(low + .22, low, p.z)), s.near, soft_n=soft, back=False)
        tr.f = whole
        s.worn.append(tr)
        return tr

    def shorts(s, low, col, room=.03):
        w = s.waist
        tr = s.W.cut({THIGH, WAIST}, lambda p, n: s.own_side(p, p + n * (.010 + room * smooth(w, low, p.z))), keep=lambda p: low - .012 < p.z < w + .012, relax=3)
        tr.snap(lambda p: p.z < low + .03, lambda p: Vector((p.x, p.y, low)))
        tr = s.W.drape(tr, lambda p: smooth(w - .05, w - .01, p.z), frames=22, stiff=12, bend=1.2, grow=.03)
        tr.emit(s.mb, col, s.near, soft_n=2)
        s.worn.append(tr)
        return tr

    def skirt(s, top, hem, wide, col, folds=(13, .045), petti=None, chains=8, deep=None, over=(), mass=.20, bend=.30, gravity=.8, emit=True, letters="ABCDEFGH", frames=30, thick=.0032):
        """A full skirt or the lower half of a robe. hem(a) or a number; a = 0 is the front."""
        hm = hem if callable(hem) else lambda a: hem
        k, f = folds
        wide = max(wide, s.round_hips + .055)
        if petti:
            petti = max(petti, s.round_hips + .020)
        if petti:
            petti = s.W.sheet(26, 72, lambda t, a: s.axis(lerp(top - .01, .05, t)) + Vector((math.sin(a), -math.cos(a), 0)) * lerp(s.wx * .9, petti, t ** .75) * (1 + .07 * math.cos(9 * a) * smooth(.1, .5, t)))
        rx, ry = s.wx + .012, s.wy + .012
        rows = max(9, min(56, int((top - hm(0)) / .0135)))        # rows closer than the cloth is thick would fight
        sk = s.W.sheet(rows, 126, lambda t, a: s.axis(lerp(top, hm(a), t)) + Vector((math.sin(a) * lerp(rx, wide, t ** .85), -math.cos(a) * lerp(ry, wide * .95, t ** .85), 0)) * (1 + f * math.sin(a * k + math.sin(a * 3) * 1.4) * smooth(0, .5, t)))
        if s.worn:
            s.clear(sk)
        sk = s.W.drape(sk, lambda p: smooth(top - .032, top - .010, p.z), frames=frames, stiff=9, bend=bend, mass=mass, extra=tuple(x for x in (petti,) if x) + tuple(over), gravity=gravity)
        if s.worn:
            s.clear(sk, .004).relax(.35)
        s.swing(sk, top, hm, chains, letters)
        if emit:
            sk.emit(s.mb, col, s.sw, soft_n=3, thick=thick)
        s.worn.append(sk)
        return sk

    def swing(s, sheet, top, hm, n=8, letters="ABCDEFGH", reach=.22):
        """Bones that let hanging cloth move by itself."""
        t = sheet.bvh()
        names = []
        for i in range(n):
            a = TAU * i / n
            d = Vector((math.sin(a), -math.cos(a), 0))
            low = hm(a) + .02
            pts = []
            for z in (top - .05, lerp(top - .05, low, .36), lerp(top - .05, low, .68), low):
                h = t.ray_cast(s.axis(z) + d * .8, -d, .8)[0]
                pts.append(h or s.axis(z) + d * lerp(s.wx, s.wx * 1.5, i / n))
            s.p.chains["Skirt" + letters[i]] = ("Hips", pts)
            names.append("Skirt" + letters[i])
        s.sw = s.p.skirt_w(top - .02, names, reach=min(reach, (top - hm(0)) * .5))

    def coat(s, col, deep, gap, low, sleeve=0.0, off=.0225, high=.030, thick=.0042, inner="#d9b98a", band="trim_leaf", band_w=.0165, repeat=.052, wide=.012, under=None):
        """An open waistcoat, or with sleeves the upper half of a coat. gap(z) is half the opening."""
        J, nk, y0 = s.J, s.nk, s.y0
        sets = {CHEST, WAIST, DELTOID} | ({UPPER, FORE} if sleeve else set())

        def keep(p):
            if sleeve and s.sleeved(p):
                return s.arm(p) < sleeve + .01
            return low - .010 < p.z < nk.z + high and (sleeve > 0 or abs(p.x) < s.sx + .014) and not (p.y < y0 and abs(p.x) < gap(p.z) - .008)
        ve = s.W.cut(sets, lambda p, n: p + n * (off + (wide * smooth(s.sx, s.sx + .10, abs(p.x)) if sleeve else 0)), keep=keep, relax=4)
        ve.relax(.5)
        t0 = s.outer()

        def edge(p):
            x = math.copysign(gap(p.z), p.x)
            h = t0.ray_cast(Vector((x, -1, p.z)), Y, 2)[0]
            return Vector((x, min(p.y, h.y - .006), p.z)) if h else p
        ve.snap(lambda p: p.y < y0 and abs(p.x) < gap(p.z) + .034 and p.z > low + .012, edge)
        ve.snap(lambda p: p.z < low + .010 and not s.sleeved(p), lambda p: Vector((p.x, p.y, low)))
        ve.relax(.4)
        ve.relax(.3)
        if under:
            cover = ve.bvh()
            under.limit(s.b.tree, lambda p: off * (.56 if sleeve else lerp(.56, .26, smooth(.55, .80, abs(p.x) / s.sx))) if cover.find_nearest(p)[3] < .020 and (sleeve or abs(p.x) < s.sx) else None)
        near = s.near
        if not sleeve:                                    # a waistcoat stays where the ribs are, whatever the arms do
            ve.part, near = ["trunk"] * len(ve.v), lambda p: s.b.weight_on("trunk", p)
        ve.emit(s.mb, col, near, soft_n=2, thick=thick, inner=inner)
        if band:
            for r in ve.loops():
                trim(s.mb, ve, r, band_w, deep, near, band, repeat=repeat, lift=.0034, smooth_n=5)
        s.worn.append(ve)
        return ve

    def tails(s, top, hem, open_deg, wide, col, deep, band="trim_leaf", band_w=.0165, repeat=.052, folds=(9, .03), inner="#d9b98a", over=(), chains=8, r0=.012, gap=.004):
        """The lower half of a coat, open in front."""
        a0 = RAD(open_deg)
        wide = max(wide, s.round_hips + .060)
        k, f = folds

        def at(t, u):
            a = lerp(a0 * (1 + .25 * t), TAU - a0 * (1 + .25 * t), (u + 1) / 2)
            return s.axis(lerp(top, hem, t)) + Vector((math.sin(a) * lerp(s.wx + r0, wide, t ** .8), -math.cos(a) * lerp(s.wy + r0, wide * .95, t ** .8), 0)) * (1 + f * math.sin(a * k) * smooth(0, .5, t))
        sk = s.W.sheet(46, 110, at, closed=False)
        s.clear(sk)
        sk = s.W.drape(sk, lambda p: smooth(top - .032, top - .010, p.z), frames=28, stiff=11, bend=.8, mass=.24, extra=over, gravity=.8)
        s.clear(sk, gap).relax(.35)
        if not hasattr(s, "sw"):
            s.swing(sk, top, lambda a: hem, chains)
        sk.emit(s.mb, col, s.sw, soft_n=3, thick=.0042, inner=inner)
        if band:
            for r in sk.loops():
                trim(s.mb, sk, r, band_w, deep, s.sw, band, repeat=repeat, lift=.0034, smooth_n=3)
        s.worn.append(sk)
        return sk

    def apron(s, col, top, low, half, bib=.075, off=.010, pocket=None, straps=True, edge=None, curve=0):
        """Hangs from the widest point of whoever wears it."""
        t0 = s.outer()
        waist = s.waist
        rows, segs = 44, 26
        width = lambda z: lerp(bib, half, smooth(waist + .16, waist - .05, z)) if z > waist - .05 else half * lerp(1, 1.10, smooth(waist, low, z))
        ys = {}

        def at(t, u):
            z = lerp(top, low, t) + curve * u ** 4 * smooth(.68, 1, t)
            x = u * width(z)
            j = round((u + 1) * segs / 2)
            c = s.axis(z)
            h = t0.ray_cast(Vector((x, -1, z)), Y, 1 + s.y0)[0]
            y = (h.y if h else c.y - .05) - off
            if z < waist:                      # below the belly it hangs, it does not cling
                y = min(y, ys.get(j, 9) + .0006)
            ys[j] = y
            return Vector((x, y + .10 * max(0, abs(x) - s.wx * .8), z))
        ap = s.W.sheet(rows, segs, at, closed=False)
        ap.relax(.5)
        ap.relax(.5)
        ap.f = [q[::-1] for q in ap.f] if ap.normals()[len(ap.v) // 2].y > 0 else ap.f
        if not hasattr(s, "sw"):
            s.swing(ap, waist, lambda a: low, 8)
        ap.emit(s.mb, col, s.sw, soft_n=2, thick=.0040)
        for r in ap.loops():
            trim(s.mb, ap, r, .0085, edge or shade(col if isinstance(col, str) else "#c9b48c", .86), s.sw, "trim_plain", repeat=.018, lift=.0022, smooth_n=2)
        s.worn.append(ap)
        if straps:
            t1 = s.outer(skin=False)
            for m in (1, -1):
                pts = [Vector((m * bib * .86, ap.v[0].y - .001, top - .008))]
                for deg in (60, 25, 0, -30, -62):
                    d = Vector((0, -math.sin(RAD(deg)), math.cos(RAD(deg))))
                    c = Vector((m * lerp(bib * .9, .040, smooth(60, -62, deg)), s.nk.y, s.nk.z - .075 * s.k))
                    h = t1.ray_cast(c + d * .25, -d, .25)[0]
                    pts.append((h or c + d * .08) + d * .0040)
                pts.append(s.hug(t1, Vector((m * -.045, s.y0 + .1, waist + .02)), .004))
                pts = s.ride(t1, pts, .0075)
                strap(s.mb, pts, .0110, .0032, edge or "#8a5a38", s.near, lambda p: Vector((0, p.y - s.y0, .06 if p.z < s.nk.z - .02 else .2)).normalized(), "leather", 60)
        if pocket:
            z = lerp(waist, low, .38)
            t1 = ap.bvh()
            for m in (1, -1):
                q = lambda u, v: t1.ray_cast(Vector((m * half * .48 + u * half * .34, -1, z + v * .055)), Y, 2)[0]
                g = [[q(u, v) for u in (-1, -.5, 0, .5, 1)] for v in (1, .4, -.4, -1)]
                if any(p is None for r in g for p in r):
                    continue
                pk = Sheet([p + Vector((0, -.0045, 0)) for r in g for p in r], [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(3) for j in range(4)])
                pk.f = [x[::-1] for x in pk.f] if pk.normals()[7].y > 0 else pk.f
                pk.emit(s.mb, pocket, s.sw, thick=.0030)
                if curve:
                    # The turned opening and two tacks follow the pocket's own weights.
                    pts = [p - Y * .002 for p in pk.v[:5]]
                    strap(s.mb, pts, .004, .0018, edge or pocket, s.sw, -Y, "cloth", 12)
                    m0 = len(s.mb.v)
                    for p in (pts[0], pts[-1]):
                        s.mb.ball(p - Y * .002, (.0034, .0017, .0034), "#edbd65", 8, 5, mat="metal", w=s.sw(p))
                    solid(s.mb, m0)
        return ap

    def shawl(s, cols, wide=.27, drop=.30, point=.0, rows=26, mat="wool", frames=34, grow=0.0, neck=.072, high=.036, bend=.6, edge=None, open_=False):
        """A round of wool over the shoulders. cols: a list from the neck outwards."""
        segs = 96
        nk = s.nk
        wide *= s.broad
        drop *= lerp(1, s.broad, .5)

        def at(t, a):
            r = lerp(neck, wide, t ** .8)
            sag = drop * t ** 1.6 * (1 + point * max(0, math.cos(a)) ** 3 + point * .6 * max(0, -math.cos(a)) ** 3)
            return Vector((math.sin(a) * r * 1.12, nk.y - .004 - math.cos(a) * r * .86, nk.z + high - sag - .012 * max(0, math.cos(a)) * (1 - t)))
        sh = s.W.sheet(rows, segs, at)
        sh = s.W.drape(sh, lambda p: smooth(neck + .020, neck + .004, math.hypot(p.x / 1.12, (p.y - nk.y) / .86)) if p.z > nk.z - .03 else 0, frames=frames, stiff=11, bend=bend, mass=.22, grow=grow, extra=tuple(s.worn), gap=.006)
        m = len(cols) - 1
        n = segs
        tint = []
        for i in range(len(sh.v)):
            u = (i // n) / rows * m
            tint.append(rgb(cols[min(m, int(u + .5))]))
        sh.emit(s.mb, tint, s.near, mat, thick=.0050, soft_n=2)
        s.worn.append(sh)
        if edge:
            for r in sh.loops():
                trim(s.mb, sh, r, .0125, edge, s.near, "trim_plain", mat == "x" or .0030, repeat=.026, smooth_n=2)
        return sh

    def belt(s, z, col, high=.036, fat=.0060, buckle="#e2b04a", far=.20, mat="leather"):
        t = [s.outer(arms=False)]
        c = s.axis(z)
        R, dirs = wrap(s.mb, t, c, Z, band(high, fat), col, s.near, mat, 64, far=far * max(1, s.wx / .13))
        s.round = lambda i, off=0.0, dz=0.0: c + dirs[i % 64] * (R[i % 64] + off) + Z * dz
        if buckle:
            q = s.round(0, fat + .0015)
            m0 = len(s.mb.v)
            h = high * .62
            for x, zz, sx, sz in ((0, h, h * 2.3, .006), (0, -h, h * 2.3, .006), (h, 0, .006, h * 2.3), (-h, 0, .006, h * 2.3), (h * .2, 0, h * 1.8, .005)):
                s.mb.box(q + Vector((x, 0, zz)), (sx, .007, sz), buckle, bevel=.002, mat="metal", w={"Hips": .6, "Spine": .4})
            solid(s.mb, m0)
        return R, dirs

    def pouch(s, i, col, size=1.0, flap=None, dz=-.034, w=None):
        """A small bag at step i of 64 round the belt."""
        q = s.round(i, .024 * size, dz)
        ang = math.degrees(math.atan2(q.x, -(q.y - s.y0)))
        w = w or {"Hips": 1}
        d = Vector((q.x, q.y - s.y0, 0)).normalized()
        po = Soft(.0048, .010)
        po.slab(q, (.028 * size, .018 * size, .031 * size), col, r=.013 * size, rot=(0, 0, ang), taper=(.86, .9))
        po.egg(q - Z * .008 * size, (.028 * size, .022 * size, .024 * size), col, rot=(0, 0, ang))
        po.build(s.mb, "leather", w)
        po = Soft(.0048, .006)
        po.slab(q + Z * .019 * size + d * .003, (.031 * size, .021 * size, .015 * size), flap or shade(col, 1.2), r=.009 * size, rot=(0, 0, ang))
        po.build(s.mb, "leather", w)
        m0 = len(s.mb.v)
        s.mb.ball(q + Z * .010 * size + d * .0225 * size, (.005,) * 3, "#e2b04a", 12, 7, mat="metal", w=w)
        solid(s.mb, m0)
        return q

    def bottle(s, i, col, dz=-.040, size=1.0):
        """Glass with a cork, hanging from the belt."""
        q = s.round(i, .016 * size, dz)
        m0 = len(s.mb.v)
        w = {"Hips": 1}
        s.mb.ball(q, (.0125 * size, .0125 * size, .017 * size), col, 14, 9, mat="metal", w=w)
        s.mb.cyl(q + Z * .019 * size, .0052 * size, .014 * size, shade(col, 1.15), 10, mat="metal", w=w)
        s.mb.cyl(q + Z * .029 * size, .0062 * size, .009 * size, "#b98a5a", 10, mat="leather", w=w)
        solid(s.mb, m0)

    def herbs(s, i, cols, dz=-.02, size=1.0):
        q = s.round(i, .012, dz)
        d = Vector((q.x, q.y - s.y0, 0)).normalized()
        side = d.cross(Z)
        m0 = len(s.mb.v)
        for j, c in enumerate(cols):
            a = (j / max(1, len(cols) - 1) - .5) * 1.1
            e = q + (Vector((0, 0, -1)) * math.cos(a) + side * math.sin(a)) * .062 * size + d * .010
            s.mb.blade([q, q.lerp(e, .55) + d * .006, e], [.0022, .0085 * size, .0010], c, mat="cloth", up=d, w={"Hips": 1})
        s.mb.cyl(q, .0075, .010, "#c9a36a", 10, mat="leather", w={"Hips": 1})
        solid(s.mb, m0)

    def scarf(s, col, tails=((.016, -.012, -.09, .016), (-.020, -.012, -.07, .015)), fat=1.0, low=.0, mat="wool", stripes=None):
        nk = s.nk
        c2 = rgb(col)
        sc = Soft(.0050, .012)
        lp, rad = [], []
        for i in range(19):
            a = TAU * i / 18
            f = max(0, math.cos(a)) ** 1.5
            lp.append(Vector((math.sin(a) * .066 * fat ** .4, nk.y - .002 - math.cos(a) * .062 * fat ** .4, nk.z + .034 - low - .034 * f - .004 * math.cos(2 * a))))
            rad.append((.0195 + .0065 * f + .002 * math.sin(a * 3)) * fat)
        sc.limb(lp, rad, c2, n=36)
        kn = Vector((.012, nk.y - .092 - .012 * fat, nk.z - .010 - low))
        sc.egg(kn, (.0185 * fat, .0145 * fat, .0170 * fat), shade(c2, .92), k=.006)
        for x, y, z, r in tails:
            sc.limb([kn, kn + Vector((x * .6, y - .004, z * .45)), kn + Vector((x, y + .004, z))], [.010 * fat, r, r * .8], c2, k=.006, squash=((x * 8, 1, 0), .42))
        if stripes:
            sc.paint.append(lambda P, N, C: blend(C, rgb(stripes), ((np.sin(P[:, 2] * 260) > .55) & (P[:, 2] < kn.z - .016)).astype(float)))
        sc.build(s.mb, mat, lambda p: {"Chest": 1} if p.z < nk.z - .02 else {"Chest": .75, "Neck": .25})

    def bells(s, u0, r0, r1, extra, col, edge, band="trim_sun", folds=7, repeat=.060, drop=.05):
        """Wide sleeves that open towards the hand."""
        J, mb = s.J, s.mb
        for n in ("_L", "_R"):
            el, wr = J["elbow" + n], J["wrist" + n]
            a0 = s.on_arm(n, u0)[0]
            d1 = (wr - el).normalized()
            pts = [a0, el, wr, wr + d1 * extra] if u0 < .42 else [a0, wr, wr + d1 * extra]
            path = catmull(pts, 60)
            te = min(range(61), key=lambda i: (path[i] - el).length) / 60

            def at(t, a):
                i = min(int(t * 60), 59)
                c = path[i].lerp(path[i + 1], t * 60 - i)
                d = (path[min(i + 2, 60)] - path[max(i - 1, 0)]).normalized()
                u = d.cross(Y).normalized()
                q = u.cross(d).normalized()
                r = r0 + (r1 - r0) * smooth(.30, 1, t) ** 1.3
                r *= 1 + .12 * smooth(.35, 1, t) * math.sin(a * folds + 1.3 * math.sin(a * 2))
                o = u * math.cos(a) + q * math.sin(a)
                return c + o * r - Z * drop * smooth(.5, 1, t) * (.35 + .65 * max(0, -o.z + .3))
            sl = s.W.sheet(36, 56, at)
            f = sl.f[0]
            if (sl.v[f[1]] - sl.v[f[0]]).cross(sl.v[f[2]] - sl.v[f[0]]).dot(sl.v[f[0]] - path[0]) < 0:
                sl.f = [q[::-1] for q in sl.f]

            def w(p, a0=a0, el=el, wr=wr, n=n):
                k = smooth(-.055, .055, (p - el).dot((wr - a0).normalized()))
                return {"UpperArm" + n: 1 - k, "LowerArm" + n: k}
            sl.emit(mb, col, w, soft_n=2)
            for r in sl.loops():
                c = sum((sl.v[i] for i in r), Vector()) / len(r)
                trim(mb, sl, r, .015 if (c - a0).length < .08 else .023, edge, w, band, repeat=repeat * (.6 if (c - a0).length < .08 else 1))

    def hide(s, body=True, arms=1.0, legs=True, feet=True, top=-.030):
        """Leave out the skin that clothes cover."""
        lim = s.nk.z + top
        P = s.p
        if body:
            P.covered.append(lambda p, v: bool(v & {CHEST, WAIST, DELTOID}) and p.z < lim and not v & {UPPER, NECK})
        if legs:
            P.covered.append(lambda p, v: bool(v & {THIGH, CALF, ANKLE}) and (legs is True or p.z > legs))
        if feet:
            P.covered.append(lambda p, v: bool(v & FEET))
        if arms:
            P.covered.append(lambda p, v: bool(v & {UPPER, FORE, DELTOID}) and s.arm(p) < arms - .10)


# ======================================================================= hair
def hairline(a):
    a = abs((a + 180) % 360 - 180)
    return lerp(37, -4, smooth(38, 84, a)) if a < 84 else lerp(-4, -46, smooth(84, 130, a))


def follow(s, name):
    """Weights along a chain of swinging bones, whichever way it runs."""
    parent, pts = s.chains[name]
    seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]

    def w(p):
        best = None
        for i in range(len(seg)):
            d = pts[i + 1] - pts[i]
            t = max(0, min(1, (p - pts[i]).dot(d) / d.length_squared))
            e = (p - pts[i] - d * t).length
            if best is None or e < best[0]:
                best = (e, i, t)
        _, i, t = best
        out = {f"{name}{i + 1}": 1.0}
        if t < .35:
            k = (.5 if i else 1) * (1 - t / .35)
            out = {f"{name}{i + 1}": 1 - k, (f"{name}{i}" if i else parent): k}
        elif t > .65 and i < len(seg) - 1:
            k = .5 * (t - .65) / .35
            out[f"{name}{i + 1}"] = 1 - k
            out[f"{name}{i + 2}"] = k
        return top4(out)
    return w


BANGS = {        # for each lock: where it starts, the middle, the tip (x, z), half its width
    "swept": [((-.050, 66), (-.066, .076), (-.094, .004), .0165), ((-.030, 68), (-.034, .082), (-.070, .022), .0170), ((-.012, 70), (.000, .086), (-.036, .030), .0160), ((.010, 70), (.036, .084), (.014, .026), .0165), ((.030, 68), (.066, .078), (.062, .014), .0170), ((.050, 64), (.092, .066), (.104, -.014), .0160)],
    "straight": [((x * .8, 66), (x, .074), (x * 1.04, .010 - abs(x) * .22), .0160) for x in (-.094, -.070, -.046, -.022, .002, .026, .050, .074, .096)],
    "parted": [((m * .006, 72), (m * x, .080 - x * .1), (m * (x + .030), .034 - x * .60), .0165) for m in (1, -1) for x in (.022, .048, .074)],
    "wispy": [((-.040, 66), (-.044, .072), (-.062, .012), .0090), ((-.014, 68), (-.018, .076), (-.026, .016), .0085), ((.012, 68), (.010, .076), (.000, .008), .0090), ((.036, 66), (.044, .072), (.052, .012), .0090), ((.070, 62), (.084, .060), (.100, -.020), .0100), ((-.070, 62), (-.084, .060), (-.100, -.020), .0100)],
    "spiky": [((x * .7, 68), (x * .9, .082), (x * 1.12 + d, .012 + h), .0150) for x, d, h in ((-.090, -.010, -.020), (-.062, .010, .000), (-.036, -.012, .008), (-.008, .012, .002), (.020, -.008, .012), (.048, .012, -.002), (.076, .004, -.014))],
    "curtain": [((m * .008, 72), (m * (.030 + .030 * i), .078 - .008 * i), (m * (.076 + .020 * i), .010 - .034 * i), .0170) for m in (1, -1) for i in range(3)],
}


def bangs(H, kind, long=1.0, m=1, wild=.004):
    """A fringe. Half of what makes a drawn face young, and all of what makes it somebody's."""
    hd, r = H.h, H.rnd
    j = lambda: r.uniform(-wild, wild)
    for (x0, el), (mx, mz), (tx, tz), w in BANGS[kind]:
        x0, mx, tx = x0 * m, mx * m, tx * m
        tz = .060 + (tz - .060) * long
        pts = [hd.out(aim(x0 * 420, el), .010), hd.at(mx, mz, .034), hd.at((mx + tx) / 2 + (tx - mx) * .16 + j(), (mz + tz) / 2, .033), hd.at(tx + j(), tz + j(), .018)]
        H.lock(pts, w, .010, n=20, root=.45, taper=2.3, twist=r.uniform(-14, 14))


def swept(H, to, end, n=24, span=(-122, 122), lift=.024, w=.021, skip=None, layers=2, tint=None, rise=0.0, start=2, back=(122, 238), via=None):
    """All hair combed from the hairline towards one point. via: the way round the back for hair from the other side of the face."""
    hd, r = H.h, H.rnd
    to = Vector(to).normalized()

    def comb(d0, t, a):
        if via is None or not -180 < a < -8:
            return slerp(d0, to, t)
        return slerp(d0, via, t * 2) if t < .5 else slerp(via, to, t * 2 - 1)
    for lay in range(layers):
        m = n - lay * 3
        for i in range(m):
            a = lerp(span[0], span[1], (i + .5 * lay) / (m - 1 + .5 * lay))
            if skip and skip(a):
                continue
            d0 = aim(a, hairline(a) + start + lay * 13)
            pts = []
            for j in range(6):
                t = j / 5
                d = comb(d0, t * .93, a)
                pts.append(hd.out(d, lerp(.002 if lay == 0 else .006, lift + lay * .006, math.sin(min(1, t * 1.3) * math.pi / 2)) + rise * math.sin(t * math.pi)))
            pts.append(end + Vector((r.uniform(-.008, .008), r.uniform(-.004, .004), r.uniform(-.008, .008))) * H.k)
            H.lock(pts, w * r.uniform(.88, 1.12), .010, n=26, root=.16 if lay == 0 else .5, taper=9, twist=r.uniform(-10, 10), tone=tint(a) if tint else None)
    for i in range(11):                          # the nape goes up
        a = lerp(*back, i / 10)
        d0 = aim(a, -43)
        pts = [hd.out(slerp(d0, to, j / 5 * .9), lerp(.004, lift * .8, j / 5)) for j in range(6)] + [end]
        H.lock(pts, w * .9, .009, n=18, root=.5, taper=9, tone=tint(a) if tint else None)


def bun(H, c, r, axis, turns=1.25, strands=5, w=.46):
    axis = Vector(axis).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    n0 = len(H.mb.v)
    H.mb.ball(c, (r * .84,) * 3, shade(H.col, .80), 18, 12, mat="hair_core" if H.fine else "hair", w={"Head": 1})
    for i in range(n0, len(H.mb.v)):
        H.mb.n[i] = (H.mb.v[i] - c).normalized()
        H.mb.uv[i] = (.3, .2)
    for i in range(strands):
        pts = []
        for j in range(9):
            t = j / 8
            th = TAU * (i / strands + turns * t)
            ph = lerp(math.pi * .62, .22, t)
            pts.append(c + (u * math.cos(th) * math.sin(ph) + v * math.sin(th) * math.sin(ph) + axis * math.cos(ph)) * r)
        H.lock(pts, r * w / H.k, r * .20 / H.k, n=30, root=.7, taper=5, center=c)


def bundle(H, pts, n=11, spread=.030, w=.019, jag=.05, tip=.35, taper=2.6, seed=0.0, wave=.008):
    """A tail of hair: locks that share a path but not a mind."""
    r = H.rnd
    path = catmull([Vector(p) for p in pts], 10)
    for i in range(n):
        a = TAU * (i * .618 + seed)
        k = math.sqrt((i + .5) / n)
        ph = r.uniform(0, 6.28)
        q = []
        L = 1 - jag * r.uniform(0, 1.0) * 2
        for j in range(9):
            t = j / 8 * L
            p = sample_path(path, t)
            d = (sample_path(path, min(1, t + .05)) - sample_path(path, max(0, t - .05))).normalized()
            u = d.cross(Y).normalized() if abs(d.y) < .9 else d.cross(X).normalized()
            v = d.cross(u)
            s_ = spread * k * lerp(.45, 1, smooth(0, .35, t)) * lerp(1, tip, smooth(.55, 1, t))
            q.append(p + (u * math.cos(a) + v * math.sin(a)) * s_ * H.k + u * math.sin(t * 5 + ph) * wave * H.k * t)
        H.lock(q, w * r.uniform(.85, 1.15), w * .5, n=30, root=.6, taper=taper, twist=r.uniform(-20, 20), center=sample_path(path, .5) if spread < .02 else None)


def sample_path(path, t):
    x = max(0, min(1, t)) * (len(path) - 1)
    i = min(int(x), len(path) - 2)
    return path[i].lerp(path[i + 1], x - i)


def braid(H, pts, r0, r1, n, w=None, tie=None):
    """Plaited hair along a path."""
    k = H.k
    path = catmull([Vector(p) for p in pts], n)
    for i, p in enumerate(path[:-1]):
        d = (path[i + 1] - p).normalized()
        nor = (p - H.o)
        nor = (nor - d * nor.dot(d)).normalized()
        up = nor.cross(d).normalized()
        g = -1 if i % 2 else 1
        t = i / n
        R = lerp(r0, r1, t)
        q = p + up * R * .55 * g
        ax = (d + up * -.75 * g).normalized()
        n0 = len(H.mb.v)
        L = max((path[-1] - path[0]).length / n, sum((b - a).length for a, b in zip(path, path[1:])) / len(path[1:]) if (path[-1] - path[0]).length < .05 * k else 0) * 1.9 + R * .5
        ws = w(p) if w else {"Head": 1}
        H.mb.tube([q - ax * L * .5, q, q + ax * L * .5], [(R * .40, R * .32), (R, R * .80), (R * .40, R * .32)], mix(H.col, H.tip, .15 + .35 * (i % 2) + .3 * t), 10, 7, "hair_core" if H.fine else "hair", up=nor, ws=ws)
        H.tuft(q - ax * L * .56, q + ax * L * .56, up, nor, R * 1.04, R * .86, ws, n0 + (len(H.mb.v) - n0) // 2, .10 if i % 2 else -.04)
        for v in range(n0, len(H.mb.v)):
            e = H.mb.v[v] - q
            H.mb.n[v] = (e - ax * e.dot(ax) + nor * R * .5).normalized()
            H.mb.uv[v] = (i * .37 + e.dot(up) * 8, .5)
    if tie:
        c = path[-1]
        d = (path[-1] - path[-2]).normalized()
        gold(H.mb, c, r1 * 1.05, r1 * .34, d, w(c) if w else {"Head": 1}, tie, mat="wool")


BEARD_LINE = ((0, -49), (15, -47), (29, -38), (46, -27), (62, -17), (79, -3))      # from the chin to just in front of the ear


def beard(s, H, length=.085, full=1.0, col=None):
    """Grows from the ears, along the jaw, and all the way round underneath."""
    hd, k, r = s.h, s.h.k, H.rnd

    def edge(t, lower=0.0):
        u = min(abs(t), .9999) * (len(BEARD_LINE) - 1)
        i = int(u)
        a, b = BEARD_LINE[i], BEARD_LINE[i + 1]
        az = lerp(a[0], b[0], u - i)
        return aim(math.copysign(az, t), max(lerp(a[1], b[1], u - i) - lower, -78))

    rows, segs = 6, 34                            # shadow underneath, so that no chin shows through
    ids = []
    for i in range(rows + 1):
        v, row = i / rows, []
        for j in range(segs + 1):
            t = lerp(-1, 1, j / segs)
            d = edge(t, lerp(1, 34, v))
            hide = max(smooth(.25, 0, v), smooth(.75, 1, v), smooth(.90, 1, abs(t)))
            row.append(H.mb.vert(hd.out(d, lerp(.0035, -.006, hide)), shade(H.col, .74), {"Head": 1}, d, uv=(j / segs * 9, .1)))
        ids.append(row)
    for i in range(rows):
        for j in range(segs):
            q = (ids[i][j], ids[i + 1][j], ids[i + 1][j + 1], ids[i][j + 1])
            H.mb.face(q, "hair")
    # Broad undercoat, then overlapping, finer groups. The outer hairs emerge
    # from the skin and sweep inward below the cheek instead of hanging in rows.
    for lay, (lower, n, w, root) in enumerate(((25, 19, .013, .7), (13, 30, .0105, .58), (2, 52, .0066, .48))):
        for i in range(n):
            t = max(-1, min(1, lerp(-1, 1, (i + .5 * (lay % 2)) / (n - 1 + .5 * (lay % 2))) + r.uniform(-.018, .018)))
            a = abs(t)
            d = edge(t, lower + r.uniform(-3.2, 3.2))
            p = hd.out(d, .0003 if lay < 2 else -.001)
            flat = Vector((d.x, d.y, 0)).normalized()
            L = length * lerp(1, .56, smooth(.08, .85, a)) * r.uniform(.90 - .16 * a, 1.08 + .16 * a) * (.80, .92, 1)[lay]
            way = Vector((-d.x * (.13 + .48 * (1 - a)) + r.uniform(-.08, .08), -.48 * smooth(.35, .9, a), -1)).normalized()
            arch = flat * (.0060 + .0029 * lay) * full
            pts = [p, p + (arch * .73 + way * L * .22) * k, p + (arch + way * L * .53) * k,
                   p + (arch * (.64 - .35 * a) + way * L) * k]
            H.lock(pts, w * lerp(1, .84, a), (.007, .005, .0031)[lay] * full, n=13, root=root, taper=2.5, twist=r.uniform(-20, 20), beard=True)
    for m in (1, -1):                             # moustache
        for j, (x, z, dz) in enumerate(((.005, -.0660, -.013), (.010, -.0680, -.021), (.003, -.0640, -.006))):
            H.lock([hd.at(m * x, z, .001), hd.at(m * (x + .023), z - .002 + dz * .2, .012), hd.at(m * (x + .047), z + dz, .007)], .0076, .0062, n=12, root=.72, taper=1.9, beard=True)


def curls(H, pts, size, w=None):
    """Tight curls: many small rolled locks."""
    r = H.rnd
    for p, c in pts:
        ax = (p - c).normalized()
        u = ax.orthogonal().normalized()
        u = (u * math.cos(r.uniform(0, 6)) + ax.cross(u) * math.sin(r.uniform(0, 6))).normalized()
        v = ax.cross(u)
        R = size * r.uniform(.8, 1.15) * H.k
        q = [p + (u * math.cos(t * 5.2) + v * math.sin(t * 5.2)) * R * lerp(1, .35, t) + ax * R * (.15 + .9 * t) for t in [j / 7 for j in range(8)]]
        H.lock(q, R * .62 / H.k, R * .36 / H.k, n=16, root=.75, taper=4, center=p - ax * R)


def glasses(s, r=.034, col="#c9a24a"):
    hd, k, mb = s.h, s.h.k, s.body
    cs = []
    for m in (1, -1):
        ex, ez = s.sp["eye"][:2]
        p = hd.at(m * ex, ez, .0)
        c = Vector((m * (ex + .001) * k + hd.o.x, hd.at(0, -.03, .0).y - .010, p.z))
        gold(mb, c, r * k, .0017, (m * -.10, -1, .06), {"Head": 1}, col)
        cs.append(c)
        a = c + Vector((m * r * k, .004, .006))
        e = hd.out(aim(m * 84, -4), .012)
        n0 = len(mb.v)
        mb.tube([a, a.lerp(e, .5) + Vector((m * .008, 0, 0)), e], [.0014] * 3, col, 8, 10, "metal", ws={"Head": 1})
        solid(mb, n0)
    n0 = len(mb.v)
    mb.tube([cs[0] - Vector((r * k, 0, 0)), (cs[0] + cs[1]) / 2 + Vector((0, -.002, .006)), cs[1] + Vector((r * k, 0, 0))], [.0015] * 3, col, 8, 8, "metal", ws={"Head": 1})
    solid(mb, n0)
