"""Soft modelling with distance fields: describe a shape as blobs that melt into
each other, get back one clean skin. Used for animals, boots, bags and rocks.

    s = Soft(.006)
    s.limb([(0, 0, .3), (0, -.2, .4)], [.09, .06], "#c98b54", bone="Neck")
    s.egg((0, -.3, .45), (.07, .10, .07), "#c98b54", bone="Head", k=.05)
    s.build(mb)
"""
import numpy as np
import openvdb as vdb

from lib import *


def v3(p):
    return np.array([float(x) for x in p], dtype=np.float32)


class Soft:
    def __init__(s, voxel=.008, k=.03):
        s.voxel, s.k = voxel, k
        s.parts = []           # (distance fn, op, blend, colour, bone, lo, hi)
        s.paint = []           # fn(points, normals, colours) -> colours
        s.warp = None          # fn(points) -> displacement added to the distance

    def _push(s, fn, op, k, col, bone, lo, hi):
        s.parts.append((fn, op, s.k if k is None else k, rgb(col) if col else None, bone, lo, hi))
        return s

    def limb(s, pts, radii, col=None, bone=None, k=None, op="+", n=None, squash=None):
        """Tube with rounded ends. radii are spread along it; squash=(axis, factor)."""
        P = np.array([tuple(p) for p in catmull(pts, n or max(1, (len(pts) - 1) * 6))], dtype=np.float32)
        m = len(P) - 1
        R = np.array([sample(list(radii) if isinstance(radii, (list, tuple)) else [radii], i / m) for i in range(m + 1)], dtype=np.float32)
        ax = None if squash is None else (v3(Vector(squash[0]).normalized()), squash[1])

        def fn(q):
            best = None
            for i in range(m):
                a, d = P[i], P[i + 1] - P[i]
                w = q - a
                t = np.clip((w @ d) / max(1e-9, float(d @ d)), 0, 1)
                e = w - t[..., None] * d
                if ax is not None:
                    h = e @ ax[0]
                    e = e + (h * (1 / ax[1] - 1))[..., None] * ax[0]
                r = np.sqrt((e * e).sum(-1)) - (R[i] + (R[i + 1] - R[i]) * t)
                best = r if best is None else np.minimum(best, r)
            return best
        g = float(R.max())
        return s._push(fn, op, k, col, bone, P.min(0) - g, P.max(0) + g)

    def egg(s, c, r, col=None, bone=None, k=None, op="+", rot=None):
        c, r = v3(c), v3(r) if not isinstance(r, (int, float)) else v3((r, r, r))
        M = np.array(euler(*rot), dtype=np.float32) if rot else None

        def fn(q):
            w = q - c
            if M is not None:
                w = w @ M
            a = np.sqrt(((w / r) ** 2).sum(-1))
            b = np.sqrt(((w / (r * r)) ** 2).sum(-1)) + 1e-9
            return a * (a - 1) / b
        g = float(r.max())
        return s._push(fn, op, k, col, bone, c - g, c + g)

    def slab(s, c, half, col=None, bone=None, k=None, op="+", rot=None, r=.01, taper=None):
        """Box with round edges. taper=(x, y) scales the top."""
        c, h = v3(c), v3(half)
        M = np.array(euler(*rot), dtype=np.float32) if rot else None

        def fn(q):
            w = q - c
            if M is not None:
                w = w @ M
            if taper:
                t = np.clip(w[..., 2] / h[2] * .5 + .5, 0, 1)
                w = np.stack([w[..., 0] / (1 + (taper[0] - 1) * t), w[..., 1] / (1 + (taper[1] - 1) * t), w[..., 2]], -1)
            d = np.abs(w) - (h - r)
            return np.sqrt((np.maximum(d, 0) ** 2).sum(-1)) + np.minimum(d.max(-1), 0) - r
        g = float(np.linalg.norm(h)) * 1.2
        return s._push(fn, op, k, col, bone, c - g, c + g)

    def both(s, call, *a, **kw):
        """Call a shape method on both sides: names ending in _L become _R."""
        flip = lambda p: (-p[0], p[1], p[2])
        getattr(s, call)(*a, **kw)
        a = list(a)
        a[0] = [flip(p) for p in a[0]] if call == "limb" else flip(a[0])
        kw = dict(kw)
        if isinstance(kw.get("bone"), str) and kw["bone"].endswith("_L"):
            kw["bone"] = kw["bone"][:-2] + "_R"
        if kw.get("rot"):
            kw["rot"] = (kw["rot"][0], -kw["rot"][1], -kw["rot"][2])
        getattr(s, call)(*a, **kw)
        return s

    def dist(s, q):
        d = None
        for fn, op, k, _, _, _, _ in s.parts:
            e = fn(q)
            if op == "+":
                if d is None:
                    d = e
                else:
                    h = np.clip(.5 + .5 * (d - e) / k, 0, 1) if k > 1e-6 else (e < d).astype(np.float32)
                    d = d + (e - d) * h - k * h * (1 - h)
            else:                      # carve
                h = np.clip(.5 - .5 * (d + e) / max(k, 1e-6), 0, 1)
                d = d + (-e - d) * h + k * h * (1 - h)
        if s.warp:
            d = d + s.warp(q)
        return d

    def mesh(s):
        lo = np.min([p[5] for p in s.parts if p[1] == "+"], 0) - s.voxel * 4 - s.k
        hi = np.max([p[6] for p in s.parts if p[1] == "+"], 0) + s.voxel * 4 + s.k
        n = np.ceil((hi - lo) / s.voxel).astype(int) + 1
        ax = [lo[i] + np.arange(n[i], dtype=np.float32) * s.voxel for i in range(3)]
        out = np.empty(n, dtype=np.float32)
        step = max(1, int(1_500_000 / (n[1] * n[2])))
        for i in range(0, n[0], step):
            g = np.stack(np.meshgrid(ax[0][i:i + step], ax[1], ax[2], indexing="ij"), -1)
            out[i:i + step] = s.dist(g)
        grid = vdb.FloatGrid(1.0)
        grid.copyFromArray(out)
        pts, quads = grid.convertToQuads(0.0)
        P = (np.asarray(pts, dtype=np.float32) * s.voxel + lo).astype(np.float32)
        for _ in range(3):             # settle the points exactly onto the surface
            g = s.grad(P)
            P = P - g * np.clip(s.dist(P), -s.voxel, s.voxel)[:, None]
        N = s.grad(P)
        quads = np.asarray(quads)
        a, b, c = P[quads[:, 0]], P[quads[:, 1]], P[quads[:, 2]]
        if ((np.cross(b - a, c - a) * N[quads[:, 0]]).sum(-1) < 0).mean() > .5:
            quads = quads[:, ::-1]
        return P, quads, N

    def grad(s, P):
        e = s.voxel * .5
        g = np.stack([s.dist(P + d) - s.dist(P - d) for d in np.eye(3, dtype=np.float32) * e], -1)
        return g / (np.linalg.norm(g, axis=-1, keepdims=True) + 1e-9)

    def shares(s, P, sharp, key):
        """How much each part owns each point, grouped by colour (3) or bone (4)."""
        near = [(p[key], np.clip(p[0](P), -.2, 9)) for p in s.parts if p[1] == "+" and p[key] is not None]
        least = np.min([d for _, d in near], 0)
        own = [(v, np.exp(-(d - least) / sharp)) for v, d in near]
        tot = sum(w for _, w in own) + 1e-12
        return [(v, w / tot) for v, w in own]

    def build(s, mb, mat="cloth", weight=None, col_sharp=.004, bone_sharp=.022, uv=None):
        P, F, N = s.mesh()
        C = sum(np.array(c)[None] * w[:, None] for c, w in s.shares(P, col_sharp, 3))
        for fn in s.paint:
            C = np.clip(fn(P, N, C), 0, 1)
        W = None
        if weight is None and any(p[4] for p in s.parts):
            W = {}
            for b, w in s.shares(P, bone_sharp, 4):
                W[b] = W.get(b, 0) + w
        base = len(mb.v)
        for i in range(len(P)):
            p = Vector([float(x) for x in P[i]])
            if W:
                w = {b: float(x[i]) for b, x in W.items() if x[i] > .02}
                t = sum(w.values()) or 1
                w = {b: x / t for b, x in sorted(w.items(), key=lambda x: -x[1])[:4]}
            else:
                w = weight(p) if callable(weight) else weight
            mb.vert(p, tuple(float(x) for x in C[i]), w, Vector([float(x) for x in N[i]]),
                    uv=uv(p) if uv else (p.x, p.y), uv2=(p.z, 0.0))
        for f in F:
            mb.face([base + int(i) for i in f], mat)
        mb.custom_normals = True
        return P, F, N


def fuzz(P, f=1.0, seed=0):
    """Smooth 3D value noise, 0..1. f = features per metre."""
    q = np.asarray(P, dtype=np.float64) * f + seed * 17.3
    i = np.floor(q)
    t = q - i
    t = t * t * (3 - 2 * t)

    def h(d):
        k = i + d
        x = np.sin(k[..., 0] * 127.1 + k[..., 1] * 311.7 + k[..., 2] * 74.7 + seed) * 43758.5453
        return x - np.floor(x)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (t[..., 0] if a else 1 - t[..., 0]) * (t[..., 1] if b else 1 - t[..., 1]) * (t[..., 2] if c else 1 - t[..., 2])
                out = out + h(np.array((a, b, c))) * w
    return out


def spots(P, pts, r, soft=.3):
    """0..1 mask of soft dots around points."""
    m = np.zeros(len(P))
    for p in pts:
        d = np.linalg.norm(P - v3(p), axis=1) / r
        m = np.maximum(m, np.clip((1 + soft - d) / (2 * soft), 0, 1))
    return m


def blend(C, col, m):
    c = np.array(rgb(col))
    return C + (c - C) * np.clip(m, 0, 1)[:, None]


def ramp(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
