"""An anime head, defined by its silhouettes, with painted eyes and mouth on top.

The skull is stacked from horizontal slices. For each height (metres from the
centre of the head) PROFILE gives the half width, how far the face reaches
forward, how far the back reaches backward, and where the slice is widest.
"""
from lib import *

#            z      width   front    back   widest at
PROFILE = [(.1450, .0010, -.0090, .0110, .010), (.1425, .0270, .0190, .0400, .010), (.1340, .0540, .0480, .0700, .011),
           (.1160, .0800, .0785, .0980, .013), (.0880, .1000, .1010, .1200, .015), (.0540, .1110, .1130, .1320, .016),
           (.0200, .1145, .1172, .1330, .016), (-.0080, .1130, .1162, .1250, .015), (-.0300, .1085, .1150, .1110, .012),
           (-.0500, .1012, .1155, .0930, .006), (-.0680, .0905, .1150, .0700, -.004), (-.0840, .0770, .1128, .0440, -.016),
           (-.0980, .0610, .1092, .0150, -.030), (-.1100, .0445, .1040, -.0130, -.044), (-.1200, .0290, .0975, -.0360, -.055),
           (-.1270, .0155, .0905, -.0530, -.066), (-.1305, .0012, .0755, -.0740, -.075)]
EYE_X, EYE_Z, EYE_S = .0470, -.0185, .0410     # centre and half size of a painted eye
MOUTH_Z, MOUTH_S = -.0830, .0220
MAP_W, MAP_H = .28, .34                        # metres covered by the face textures

# The lane people share patterns for their clothes. Cut their profiles separately.
# These override the starting head in folk_looks, before hair, glasses and beards fit to it.
PORTRAITS = {
    "odile": dict(jaw=1.01, bones=.62, nose=1.10, chin=.009),
    "bram": dict(square=.40, tip=1.42, chin=.001),
    "tamsin": dict(jaw=.94, crown=1.045, cheeks=1.45, tip=1.25),
    "wren": dict(wide=.99, full=.5, jaw=.94, chin=.001),
    "col": dict(square=.55, jaw=1.075, tip=1.32, bones=.68),
    "fenn": dict(jaw=1.015, square=.23, chin=.003, nose=1.18),
    "agda": dict(wide=1.065, chin=-.004, full=1.14, tip=1.24),
    "garrick": dict(bones=.93, chin=.017, tip=1.23, nose=1.65),
    "lunet": dict(wide=1.015, crown=1.05, jaw=.93, chin=-.004),
    "osk": dict(jaw=1.12, full=.57, tip=1.33, crown=.96),
    "mirren": dict(wide=1.01, jaw=.99, chin=.006, cheeks=1.62, tip=1.2),
    "tobin": dict(jaw=1.04, square=.27, full=.50, nose=.95),
    "oona": dict(wide=1.04, jaw=.98, cheeks=1.65, tip=1.28),
    "hollis": dict(wide=.96, chin=.012, square=.75, bones=.47),
    "saskia": dict(bones=.82, square=.51, jaw=1.015, tip=1.35),
    "pim": dict(crown=1.05, tip=1.36, chin=-.009),
    "sunniva": dict(wide=.985, square=.62, full=.24, nose=1.62, bones=.42),
    "anselm": dict(jaw=.94, chin=.015, nose=1.83, bones=.73),
    "linnea": dict(wide=.95, jaw=.94, chin=.007, bones=.31),
    "ottoline": dict(jaw=.90, wide=.935, chin=.013, nose=1.14, bones=.74),
    "corvin": dict(wide=.945, jaw=.93, bones=.74, nose=1.34),
    "juno": dict(square=.32, chin=.004, jaw=1.01, full=.28),
    "matthis": dict(wide=1.01, jaw=1.07, square=.56, tip=1.32),
    "berit": dict(wide=1.045, jaw=1.08, square=.68, full=.44, nose=1.2),
    "aldo": dict(wide=1.10, chin=-.004, full=1.24, nose=1.22),
    "nessa": dict(jaw=.90, chin=.004, bones=.51, crown=1.03),
    "nico": dict(wide=.95, chin=.009, square=.19, cheeks=1.12),
    "wim": dict(wide=1.02, full=.74, tip=1.47, chin=.003),
    "fabian": dict(crown=1.03, jaw=.90, nose=1.22, chin=.009),
    "edda": dict(jaw=.94, wide=.94, chin=.011, full=.29, bones=.89),
    "joss": dict(wide=1.04, full=.42, tip=1.43, chin=.004),
    "marit": dict(jaw=1.10, full=.79, nose=1.18, tip=1.37),
    "calla": dict(wide=1.02, jaw=.91, cheeks=1.4, crown=1.04, tip=1.18),
    "idris": dict(wide=.965, jaw=1.06, chin=.011, tip=1.26),
    "rook": dict(wide=1.025, chin=.003, full=.42, jaw=.96, nose=.88),
}


def spline(rows, z):
    """Smooth lookup down the profile table (which runs top to bottom)."""
    for i in range(len(rows) - 1):
        if rows[i][0] >= z >= rows[i + 1][0]:
            break
    p0, p1, p2, p3 = rows[max(i - 1, 0)], rows[i], rows[i + 1], rows[min(i + 2, len(rows) - 1)]
    h = p2[0] - p1[0]
    t = (z - p1[0]) / h
    out = []
    for k in range(1, len(p1)):
        m1 = (p2[k] - p0[k]) / ((p2[0] - p0[0]) or 1) * h
        m2 = (p3[k] - p1[k]) / ((p3[0] - p1[0]) or 1) * h
        out.append((2 * t ** 3 - 3 * t * t + 1) * p1[k] + (t ** 3 - 2 * t * t + t) * m1
                   + (-2 * t ** 3 + 3 * t * t) * p2[k] + (t ** 3 - t * t) * m2)
    return out


def bump(x, z, cx, cz, sx, sz_up, sz_dn=None):
    sz = sz_up if z > cz else (sz_dn or sz_up)
    return math.exp(-((x - cx) / sx) ** 2 - ((z - cz) / sz) ** 2)


class Head:
    def __init__(s, origin, scale=1.0, jaw=1.0, chin=0.0, cheeks=1.0, nose=1.0, wide=1.0, age=0.0, square=0.0, full=0.0, crown=1.0, bones=0.0, tip=1.0, tall=1.0, eye=(EYE_X, EYE_Z, EYE_S), socket=1.0, bridge=1.0, lip=None):
        s.o, s.k = Vector(origin), scale
        s.jaw, s.chin, s.cheeks, s.nose, s.wide, s.age = jaw, chin, cheeks, nose, wide, age
        # square: corners of the jaw. full: soft lower cheeks. crown: width above the eyes. bones: high cheekbones. tip: how round the nose is.
        s.square, s.full, s.crown, s.bones, s.tip, s.tall = square, full, crown, bones, tip, tall
        s.eye = eye
        s.socket, s.bridge, s.lip = socket, bridge, lip
        s.brow_at = (eye[0], eye[1] + .011 + eye[2] * .76)
        s.nose_z = -.0525 - .20 * s.chin
        s.surface = MB("surface")
        s.loft(s.surface, "#ffffff", 72, 64)
        s.tree = bvh(s.surface)

    def slice(s, z, phi):
        W, F, B, yw = spline(PROFILE, z)
        low = smooth(-.03, -.11, z)
        W *= s.wide * lerp(1.0, s.jaw, low)
        W *= lerp(1.0, s.crown, smooth(.015, .085, z))
        W += (.010 * s.full * math.exp(-((z + .062) / .040) ** 2) + .011 * s.square * math.exp(-((z + .088) / .022) ** 2)) * smooth(-.130, -.114, z)
        W += .0055 * s.bones * math.exp(-((z + .034) / .016) ** 2) - .0060 * s.bones * math.exp(-((z + .070) / .018) ** 2)
        front = math.cos(phi) > 0
        nf = lerp(2.0, 2.45, smooth(.09, .0, z)) - .45 * low * (1 - .8 * s.square)
        e = 2 / (nf if front else 2.12)
        sx, cx = math.sin(phi), math.cos(phi)
        x = math.copysign(abs(sx) ** e, sx) * W
        y = yw - (F + yw) * abs(cx) ** e if front else yw + (B - yw) * abs(cx) ** e
        zz = z - s.chin * low + (s.tall - 1) * max(0, z - .05)
        if front and y < -.02:
            ax = abs(x)
            y -= s.nose * (.0125 * bump(ax, zz, 0, s.nose_z, .0095 * s.tip, .0185, .0062 * s.tip)
                           + .0042 * s.bridge * bump(ax, zz, 0, -.028, .010, .023 * s.bridge)
                           + .0028 * bump(ax, zz, .008 * s.tip, s.nose_z - .003, .005, .005))
            y += .0038 * s.socket * bump(ax, zz, s.eye[0], s.eye[1], .026, .019)
            y -= .0024 * bump(ax, zz, s.brow_at[0], s.brow_at[1], .035, .016)
            centre, width = s.lip if s.lip else (-.0800, .028)
            level = zz if s.lip else z
            y -= .0026 * bump(ax, level, 0, centre, .75 * width, .0085)
            y += .0024 * bump(ax, level, 0, centre - .0135, .020, .0070)
            y -= .0030 * s.cheeks * bump(ax, z, .062, -.054, .024, .020) + .0050 * s.full * bump(ax, z, .058, -.066, .026, .020)
        return Vector((x, y, zz))

    def loft(s, mb, col, rows, segs, w=None, mat="skin"):
        zs = []
        top, bot = PROFILE[0][0], PROFILE[-1][0]
        for i in range(rows + 1):
            t = i / rows
            u = .5 - .5 * math.cos(math.pi * lerp(.04, .985, t))        # tighter at both ends
            zs.append(lerp(top, bot, lerp(t, u, .75)))
        rings = []
        for z in reversed(zs):
            rings.append([s.o + s.slice(z, TAU * j / segs + math.pi) * s.k for j in range(segs)])
        base = mb.rings(rings, col, mat, True, True, w)
        # Clean anime shading needs calm normals: mostly those of a plain egg.
        mb.custom_normals = True
        first = base[0][0]
        true = vertex_normals(mb)
        for i in range(first, len(mb.v)):
            p = (mb.v[i] - s.o) / s.k
            mb.uv[i] = (p.x / MAP_W + .5, p.z / MAP_H + .5)
            mb.uv2[i] = (p.y, 0.0)
            egg = Vector((p.x / .114 ** 2, (p.y - .006) / .126 ** 2, (p.z - .012) / .150 ** 2)).normalized()
            under = smooth(-.112, -.128, p.z) + smooth(.0, .05, p.y) * smooth(-.05, -.08, p.z)
            n = egg.lerp(Vector((egg.x * .4, egg.y * .3, -1)).normalized(), min(1, under)).normalized()
            if p.y < -.05:                 # let the nose catch the light
                n = n.lerp(true[i], .78 * bump(abs(p.x), p.z, 0, s.nose_z, .014 * s.tip, .020)).normalized()
            mb.n[i] = n
        return base

    def at(s, x, z, off=0.0):
        """Point on the face in front of (x, z), lifted by `off`."""
        p, n, _, _ = s.tree.ray_cast(s.o + Vector((x, -1, z)) * s.k, Y)
        if p is None:
            p, n, _, _ = s.tree.find_nearest(s.o + Vector((x, -.05, z)) * s.k)
        return p + (-n if n.y > 0 else n) * off * s.k

    def out(s, d, off=0.0):
        """Point where a ray from the centre leaves the skull."""
        d = Vector(d).normalized()
        c = s.o + Vector((0, .008, .012)) * s.k
        p, n, _, _ = s.tree.ray_cast(c + d * .5 * s.k, -d)
        return p + d * off * s.k

    def brow(s, mb, k, col, thick=1.0, arch=1.0, length=1.0, tail=0, lead=0):
        """Tapered brush stroke above one eye, on its own bone."""
        bone = {"Brow_L" if k > 0 else "Brow_R": 1}
        n = 18
        peak = .0355 + .0028 * arch + .021 * lead * k
        path = catmull([(.0225, 0, .0315 - tail * .30), (.0370, 0, .0350 + .001 * arch),
                        (.0540 + tail * .45, 0, peak + tail * .47), (.0225 + .0520 * length, 0, .0280 + tail)], n)
        rows = []
        for i, p in enumerate(path):
            t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
            q = Vector((-t.z, 0, t.x))
            w = sample([.0008, .0024, .0028, .0020, .0004], i / n) * thick
            row = []
            for e in (-1, -.35, .35, 1):
                r = p + q * e * w
                x, z = s.brow_at
                row.append(mb.vert(s.at((r.x + x - .046) * k, r.z + z - .034, .003 + .0012 * (1 - abs(e))), col, bone))
            rows.append(row)
        for i in range(n):
            for j in range(3):
                q = (rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1])
                mb.face(q if k > 0 else q[::-1], "brow")


def ears(mb, head, verts, faces, face_sets, skin, scale=.80):
    """Borrow the sculpted ears from the base body and seat them on this skull."""
    used = [f for f, g in zip(faces, face_sets) if g == 29]
    for k in (1, -1):
        fs = [f for f in used if all(verts[i][0] * k > 0 for i in f)]
        ids = sorted({i for f in fs for i in f})
        pts = [Vector(verts[i]) for i in ids]
        lo = Vector([min(p[a] for p in pts) for a in range(3)])
        hi = Vector([max(p[a] for p in pts) for a in range(3)])
        mid = (lo + hi) / 2
        inner = lo.x if k > 0 else hi.x
        R = euler(0, 0, -10 * k)
        remap = {}
        for i, p in zip(ids, pts):
            q = Vector((p.x - inner, p.y - mid.y, p.z - mid.z)) * scale
            q = R @ Vector((q.x * .62, q.y * .92, q.z * .88))
            c = mix(skin, shade(skin, .80), smooth(.012, -.002, abs(q.x)) * .6)
            remap[i] = mb.vert(head.o + (Vector((.1030 * head.wide * k, .014, -.016)) + q) * head.k, c, {"Head": 1})
        for f in fs:
            mb.face([remap[i] for i in f], "skin")
        # normals follow the ear itself
        acc = {remap[i]: Vector() for i in ids}
        for f in fs:
            a, b, c = (mb.v[remap[i]] for i in f[:3])
            nn = (b - a).cross(c - a)
            for i in f:
                acc[remap[i]] += nn
        for i, nn in acc.items():
            mb.n[i] = nn.normalized() if nn.length > 0 else Vector((k, 0, 0))


def shade_map(head, hair, path, n=512):
    """Shadow of the hair on the face, for light from the person's left (red),
    from the front (green) and from their right (blue)."""
    import numpy as np
    tree = bvh(hair)
    out = np.ones((n, n, 3), dtype=np.float32)
    dirs = []
    for az in (42, 0, -42):
        a, e = math.radians(az), math.radians(46)
        dirs.append(Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))))
    cast, front = tree.ray_cast, head.tree.ray_cast
    for j in range(n):
        z = (1 - (j + .5) / n - .5) * MAP_H
        if not -.15 < z < .15:
            continue
        for i in range(n):
            x = ((i + .5) / n - .5) * MAP_W
            if abs(x) > .122:
                continue
            p = front(head.o + Vector((x, -1, z)) * head.k, Y)[0]
            if p is None:
                continue
            for c, d in enumerate(dirs):
                if cast(p + d * .003, d, .30)[0] is not None:
                    out[j, i, c] = 0
    k = np.exp(-np.linspace(-2, 2, 23) ** 2)                # broad: one single hair throws no shadow
    k /= k.sum()
    for ax in (0, 1):
        out = sum(np.roll(out, s_ - 11, ax) * w for s_, w in enumerate(k))
    write_png(path, (np.clip(out, 0, 1) * 255).astype(np.uint8))
