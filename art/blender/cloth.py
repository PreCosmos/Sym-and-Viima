"""Clothes: patterns cut from the body's own surface, then draped with Blender's
cloth simulation so that the folds are real ones."""
import hashlib
import time

import numpy as np

from lib import *

CACHE = os.path.join(ROOT, "art", ".cache")     # finished simulations, safe to delete


class Wardrobe:
    def __init__(s, body):
        s.b = body
        s.axis = {}

    # ---------------------------------------------------------------- patterns
    def cut(s, sets, push, keep=None, subdiv=1, relax=2):
        """Copy body faces in `sets`, move each point with push(p, n), refine."""
        b = s.b
        use = [f for f, g in zip(b.faces, b.sets) if int(g) in sets and (keep is None or all(keep(Vector(b.v[i])) for i in f))]
        bm = bmesh.new()
        m = {}
        for f in use:
            for i in f:
                if i not in m:
                    m[i] = bm.verts.new(b.v[i])
        for f in use:
            bm.faces.new([m[i] for i in f])
        bm.normal_update()
        for _ in range(relax):
            bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        bm.normal_update()
        for v in bm.verts:
            v.co = Vector(push(v.co.copy(), v.normal.copy()))
        if subdiv:
            bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=subdiv, use_grid_fill=True, smooth=.4)
        out = Sheet.from_bm(bm)
        bm.free()
        out.body = b
        out.part = [s.part_of(p) for p in out.v]
        return out

    def part_of(s, p):
        """Was this cut from an arm or from the trunk? None close to the shoulder, where it is both."""
        b = s.b
        n = "_L" if p.x > 0 else "_R"
        if p.z < b.crotch - .02 * b.h and b.parts_ready().get("leg" + n) and b.parts["trunk"][0].find_nearest(p)[3] <= b.parts["arm"][0].find_nearest(p)[3]:
            return "leg" + n
        sh = b.J["shoulder" + n]
        if (p - sh).length < .11 * b.h or p.z > sh.z - .05 * b.h and abs(p.x) < abs(sh.x):
            return None
        if not hasattr(b, "parts"):
            b.split()
        return min(("arm", "trunk"), key=lambda k: b.parts[k][0].find_nearest(p)[3])

    def sheet(s, rows, segs, fn, closed=True):
        """Cloth from a formula: fn(t, a) -> point, t runs down, a runs round (or -1..1)."""
        v, f = [], []
        n = segs if closed else segs + 1
        for i in range(rows + 1):
            for j in range(n):
                v.append(Vector(fn(i / rows, TAU * j / segs if closed else j / segs * 2 - 1)))
        for i in range(rows):
            for j in range(segs):
                k = (j + 1) % n
                f.append((i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k))
        return Sheet(v, f)

    # ---------------------------------------------------------------- physics
    def drape(s, sheet, pin, frames=36, stiff=12, bend=.4, mass=.22, grow=.0, extra=(), gravity=1.0, gap=.0045, selfhit=True,
              smooth_after=1):
        """Simulate. pin(p) -> 0..1. grow > 0 makes the cloth roomier, so it folds."""
        pins = [min(1.0, pin(p)) for p in sheet.v]
        h = hashlib.sha1(repr((sheet.f, frames, stiff, bend, mass, grow, gravity, gap, selfhit, smooth_after, 2)).encode())
        for pts in [sheet.v, s.b.v] + [e.v for e in extra]:
            h.update(np.array([tuple(p) for p in pts]).round(5).tobytes())
        h.update(np.array(pins).round(4).tobytes())
        path = os.path.join(CACHE, h.hexdigest() + ".npy")
        if os.path.exists(path):
            return Sheet([Vector(p) for p in np.load(path)], sheet.f).like(sheet)
        t0 = time.time()
        out = s.simulate(sheet, pins, frames, stiff, bend, mass, grow, extra, gravity, gap, selfhit, smooth_after)
        os.makedirs(CACHE, exist_ok=True)
        np.save(path, np.array([tuple(p) for p in out.v]))
        print(f"[cloth] {len(sheet.v)} points, {frames} frames: {time.time() - t0:.1f} s")
        return out.like(sheet)

    def simulate(s, sheet, pins, frames, stiff, bend, mass, grow, extra, gravity, gap, selfhit, smooth_after):
        sc = bpy.context.scene
        for o in list(bpy.data.objects):
            if o.name.startswith("sim_"):
                bpy.data.objects.remove(o)
        me = bpy.data.meshes.new("sim_cloth")
        me.from_pydata([tuple(p) for p in sheet.v], [], sheet.f)
        ob = bpy.data.objects.new("sim_cloth", me)
        sc.collection.objects.link(ob)
        g = ob.vertex_groups.new(name="pin")
        for i, k in enumerate(pins):
            if k > 0:
                g.add([i], k, "REPLACE")
        solids = [("sim_body", [tuple(p) for p in s.b.v], [f for f, q in zip(s.b.faces, s.b.sets) if int(q) not in (47, 48, 49, 27, 28, 37, 45)])]
        solids += [(f"sim_x{i}", [tuple(p) for p in e.v], e.f) for i, e in enumerate(extra)]
        for n, v, f in solids:
            m2 = bpy.data.meshes.new(n)
            m2.from_pydata(v, [], f)
            o2 = bpy.data.objects.new(n, m2)
            sc.collection.objects.link(o2)
            o2.modifiers.new("Collision", "COLLISION")
            o2.collision.thickness_outer = gap
            o2.collision.thickness_inner = .02
            o2.collision.cloth_friction = 12
        md = ob.modifiers.new("Cloth", "CLOTH")
        c, k = md.settings, md.collision_settings
        c.quality = 5
        c.mass = mass
        c.tension_stiffness = c.compression_stiffness = stiff
        c.shear_stiffness = stiff * .5
        c.bending_stiffness = bend
        c.tension_damping = c.compression_damping = 8
        c.air_damping = 2
        c.vertex_group_mass = "pin"
        c.pin_stiffness = 1
        c.effector_weights.gravity = gravity
        if grow:
            c.use_dynamic_mesh = False
            c.shrink_min = -grow
        k.use_collision = True
        k.collision_quality = 2
        k.distance_min = gap
        k.use_self_collision = selfhit
        k.self_distance_min = .004
        md.point_cache.frame_start, md.point_cache.frame_end = 1, frames
        sc.frame_start, sc.frame_end = 1, frames
        for i in range(1, frames + 1):
            sc.frame_set(i)
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m3 = ev.to_mesh()
        out = Sheet([v.co.copy() for v in m3.vertices], sheet.f)
        ev.to_mesh_clear()
        sc.frame_set(1)
        for o in list(bpy.data.objects):
            if o.name.startswith("sim_"):
                bpy.data.objects.remove(o)
        bad = sum(1 for p in out.v if p.length > 5 or p.length != p.length)
        if bad:
            print(f"[cloth] {bad} points flew away; using the undraped pattern")
            return sheet
        for _ in range(smooth_after):
            out.relax(.35)
        return out


class Sheet:
    """A single layer of cloth: points and faces."""

    def __init__(s, v, f):
        s.v, s.f = v, [tuple(x) for x in f]
        s.part = s.body = None

    def like(s, other):
        s.part, s.body = other.part, other.body
        return s

    def weights(s, weight):
        if not s.part:
            return [weight(p) for p in s.v]
        out = []
        for p, k in zip(s.v, s.part):
            s.body.only = k
            out.append(weight(p))
        s.body.only = None
        return s.even(out)

    def even(s, w, rounds=7):
        """Under the arm the sleeve belongs to one half of the body and the side to the other: they meet gradually there."""
        near = [set() for _ in w]
        for f in s.f:
            for i, j in zip(f, f[1:] + f[:1]):
                near[i].add(j)
                near[j].add(i)
        far = lambda a, b: sum(abs(a.get(k, 0) - b.get(k, 0)) for k in a.keys() | b.keys())
        torn = {i for i in range(len(w)) if any(far(w[i], w[j]) > .45 for j in near[i])}
        for _ in range(4):
            torn |= {j for i in torn for j in near[i]}
        for _ in range(rounds if torn else 0):
            new = {}
            for i in torn:
                sum_ = dict((k, x * 1.0) for k, x in w[i].items())
                for j in near[i]:
                    for k, x in w[j].items():
                        sum_[k] = sum_.get(k, 0) + x
                n = 1 + len(near[i])
                new[i] = {k: x / n for k, x in sum_.items()}
            for i, d in new.items():
                w[i] = d
        for i in torn:
            best = sorted(w[i].items(), key=lambda x: -x[1])[:4]
            t = sum(x for _, x in best)
            w[i] = {k: x / t for k, x in best}
        return w

    @staticmethod
    def from_bm(bm):
        bm.verts.ensure_lookup_table()
        bm.verts.index_update()
        return Sheet([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces])

    def bvh(s):
        return BVHTree.FromPolygons([tuple(p) for p in s.v], s.f)

    def edges(s):
        e = {}
        for f in s.f:
            for a, b in zip(f, f[1:] + f[:1]):
                e.setdefault((min(a, b), max(a, b)), []).append((a, b))
        return e

    def relax(s, k):
        nb = [[] for _ in s.v]
        rim = {}
        for (a, b), fs in s.edges().items():
            nb[a].append(b)
            nb[b].append(a)
            if len(fs) == 1:
                rim.setdefault(a, []).append(b)
                rim.setdefault(b, []).append(a)
        new = []
        for i, p in enumerate(s.v):
            q = rim.get(i, nb[i])
            m = sum((s.v[j] for j in q), Vector()) / max(1, len(q))
            new.append(p.lerp(m, k))
        s.v = new
        return s

    def loops(s):
        """Open borders as ordered rings, following the faces' direction."""
        nxt = {}
        for fs in s.edges().values():
            if len(fs) == 1:
                nxt[fs[0][0]] = fs[0][1]
        out = []
        while nxt:
            a = next(iter(nxt))
            ring = [a]
            b = nxt.pop(a)
            while b != a and b in nxt:
                ring.append(b)
                b = nxt.pop(b)
            if len(ring) > 5:
                out.append(ring)
        return out

    def normals(s):
        acc = [Vector() for _ in s.v]
        for f in s.f:
            a, b, c = (s.v[i] for i in f[:3])
            n = (b - a).cross(c - a)
            if len(f) > 3:
                n += (c - a).cross(s.v[f[3]] - a)
            for i in f:
                acc[i] += n
        return [n.normalized() if n.length > 1e-12 else Z.copy() for n in acc]

    def drop(s, bad):
        """Remove faces whose every corner satisfies bad(p)."""
        keep = [f for f in s.f if not all(bad(s.v[i]) for i in f)]
        used = sorted({i for f in keep for i in f})
        m = {i: k for k, i in enumerate(used)}
        return Sheet([s.v[i] for i in used], [[m[i] for i in f] for f in keep])

    def limit(s, tree, far):
        """Keep points within far(p) metres of a surface (None = leave alone)."""
        for i, p in enumerate(s.v):
            m = far(p)
            if m is None:
                continue
            hit, n, _, d = tree.find_nearest(p)
            if d > m and (p - hit).dot(n) > 0:
                s.v[i] = hit + (p - hit) * (m / d)

    def snap(s, pick, move):
        """Give a ragged border a clean line: move(p) for border points where pick(p)."""
        rim = {i for r in s.loops() for i in r}
        for i in rim:
            if pick(s.v[i]):
                s.v[i] = Vector(move(s.v[i]))

    def emit(s, mb, col, weight, mat="cloth", thick=.0032, inner=None, soft_n=0, param=0.0, back=True):
        """Write both sides into a builder, joined along the hems."""
        n = s.normals()
        for _ in range(soft_n):       # calmer normals: big shadow shapes, not crumpled paper
            acc = [x.copy() for x in n]
            for f in s.f:
                m = sum((n[i] for i in f), Vector())
                for i in f:
                    acc[i] += m * .5
            n = [a.normalized() for a in acc]
        ws = weight if isinstance(weight, list) else s.weights(weight)

        def lay(off, flip, shade_k):
            ids = []
            for i, p in enumerate(s.v):
                c = col(p, n[i]) if callable(col) else col[i] if isinstance(col, list) else col
                if flip:
                    c = inner or shade(c, .74)
                ids.append(mb.vert(p + n[i] * off, c, ws[i], -n[i] if flip else n[i], uv=(p.x, p.y), uv2=(p.z, param)))
            for f in s.f:
                q = [ids[i] for i in f]
                mb.face(q[::-1] if flip else q, mat)
            return ids
        a = lay(thick * .5, False, 1)
        if not back:                   # the inside can never be seen
            mb.custom_normals = True
            return a
        b = lay(-thick * .5, True, .7)
        for ring in s.loops():
            for i, j in zip(ring, ring[1:] + ring[:1]):
                mb.face((a[j], a[i], b[i], b[j]), mat)
        mb.custom_normals = True
        return a


def trim(mb, sheet, ring, width, col, weight, mat="cloth", lift=.0030, out=.0015, repeat=.05, smooth_n=3, edge=None):
    """A sewn band along one open border, with (along, across) UVs."""
    tree = BVHTree.FromPolygons([tuple(p) for p in sheet.v], sheet.f)
    nor = sheet.normals()
    N = len(ring)
    P = [sheet.v[i].copy() for i in ring]
    nb = {i: [] for i in ring}
    rs = set(ring)
    for (a, b) in sheet.edges():
        for x, y in ((a, b), (b, a)):
            if x in nb and y not in rs:
                nb[x].append(y)
    D = []
    for k, i in enumerate(ring):
        t = (P[(k + 1) % N] - P[k - 1]).normalized()
        q = sum((sheet.v[j] - sheet.v[i] for j in nb[i]), Vector())
        if q.length < 1e-6:
            q = nor[i].cross(t)
        q = (q - t * q.dot(t)).normalized()
        D.append(q)
    for _ in range(smooth_n):
        D = [(D[k - 1] + D[k] * 2 + D[(k + 1) % N]).normalized() for k in range(N)]
        P = [(P[k - 1] + P[k] * 2 + P[(k + 1) % N]) / 4 for k in range(N)]
    s_ = [0.0]
    for k in range(N):
        s_.append(s_[-1] + (P[(k + 1) % N] - P[k]).length)
    rep = max(1, round(s_[-1] / repeat))
    prof = [(-out, -.7), (-out, 1.0), (width * .33, 1.15), (width * .67, 1.15), (width, .9), (width + .001, -.4)]
    rows = []
    for k in range(N + 1):
        j = k % N
        row = []
        for m, (d, h) in enumerate(prof):
            p = P[j] + D[j] * d
            hit, nn, _, _ = tree.find_nearest(p)
            n0 = nor[ring[j]]
            if nn.dot(n0) < 0:
                nn = -nn
            nn = (nn + n0).normalized()
            base = hit if d > 0 else P[j]
            q = base + nn * lift * h + (D[j] * d if d < 0 else Vector())
            nq = nn if h > 0 else (nn * .2 - D[j] * (1 if d < 0 else -1)).normalized()
            row.append(mb.vert(q, edge if (edge and m in (0, 1, 4, 5)) else col, weight(hit), nq,
                               uv=(s_[k] / s_[-1] * rep, max(0.0, min(1.0, d / width)))))
        rows.append(row)
    a, b, c = mb.v[rows[0][1]], mb.v[rows[1][1]], mb.v[rows[0][3]]
    flip = (b - a).cross(c - a).dot(nor[ring[0]]) < 0
    for k in range(N):
        for m in range(len(prof) - 1):
            q = (rows[k][m], rows[k + 1][m], rows[k + 1][m + 1], rows[k][m + 1])
            mb.face(q[::-1] if flip else q, mat)
    mb.custom_normals = True


def strap(mb, pts, half, thick, col, weight, up, mat="leather", n=None, uvrep=.05, closed=False):
    """Flat band with rounded edges, for belts, straps and ribbons."""
    path = catmull(pts, n or len(pts) * 4)
    m = len(path) - 1
    prof = [(-1, 0), (-.86, 1), (0, 1.15), (.86, 1), (1, 0), (.86, -1), (-.86, -1)]
    rows, dist = [], 0
    for i, p in enumerate(path):
        t = (path[min(i + 1, m)] - path[max(i - 1, 0)]).normalized()
        if closed and i in (0, m):
            t = (path[1] - path[m - 1]).normalized()
        u = up(p) if callable(up) else Vector(up)
        side = t.cross(u).normalized()
        nn = side.cross(t).normalized()
        h = sample(half, i / m) if isinstance(half, list) else half
        if i:
            dist += (p - path[i - 1]).length
        w = weight(p)
        rows.append([mb.vert(p + side * a * h + nn * b * thick, shade(col, .72) if b < 0 else col, w, (nn * b + side * a * .3).normalized(),
                             uv=(dist / uvrep, a * .5 + .5), uv2=(p.z, 0)) for a, b in prof])
    r = len(prof)
    for i in range(m):
        for j in range(r):
            k = (j + 1) % r
            mb.face((rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]), mat)
    if not closed:
        mb.face(rows[0][::-1], mat)
        mb.face(rows[-1], mat)
    mb.custom_normals = True
    return path


def wrap(mb, trees, c, axis, prof, col, weight, mat="leather", segs=44, calm=3, repeat=.05, front=(0, -1, 0), miss=.05, closed=True, far=.20):
    """A band that hugs whatever it is wrapped around: belts, cuffs, bracelets.
    prof is a list of (distance out, distance up), bottom to top or closed.
    Nothing further than `far` from the centre is taken into account."""
    c, axis = Vector(c), Vector(axis).normalized()
    f = Vector(front)
    f = (f - axis * f.dot(axis)).normalized()
    sd = f.cross(axis)
    dirs = [f * math.cos(TAU * i / segs) + sd * math.sin(TAU * i / segs) for i in range(segs)]
    ups = [u for _, u in prof]
    levels = [min(ups), (min(ups) + max(ups)) / 2, max(ups)]
    R = []
    for d in dirs:
        best = 0
        for t in trees:
            for u in levels:
                h = t.ray_cast(c + axis * u + d * far, -d, far)[0]
                if h is not None:
                    best = max(best, (h - c - axis * u).dot(d))
        R.append(best or miss)
    for _ in range(calm):
        R = [max(R[i], (R[i - 1] + 2 * R[i] + R[(i + 1) % segs]) / 4) if _ == 0 else (R[i - 1] + 2 * R[i] + R[(i + 1) % segs]) / 4 for i in range(segs)]
    ln = sum(R) / segs * TAU
    rep = max(1, round(ln / repeat))
    hi, lo = max(ups), min(ups)
    m = len(prof)
    rows = []
    for i in range(segs + 1):
        d, r = dirs[i % segs], R[i % segs]
        row = []
        for k, (o, u) in enumerate(prof):
            p = c + axis * u + d * (r + o)
            q0, q1 = prof[(k - 1) % m], prof[(k + 1) % m]
            t = Vector((q1[0] - q0[0], q1[1] - q0[1]))
            nn = (d * t.y - axis * t.x).normalized()
            row.append(mb.vert(p, col(p) if callable(col) else col, weight(p) if callable(weight) else weight, nn,
                               uv=(i / segs * rep, (u - lo) / (hi - lo)) if mat.startswith("trim") else (p.x, p.y), uv2=(p.z, 0)))
        rows.append(row)
    a, b, e = mb.v[rows[0][0]], mb.v[rows[1][0]], mb.v[rows[0][1]]
    flip = (b - a).cross(e - a).dot(mb.n[rows[0][0]]) < 0
    for i in range(segs):
        for k in range(m if closed else m - 1):
            l = (k + 1) % m
            q = (rows[i][k], rows[i + 1][k], rows[i + 1][l], rows[i][l])
            mb.face(q[::-1] if flip else q, mat)
    mb.custom_normals = True
    return R, dirs


def band(h, t, sink=.004):
    """Profile of a flat strap: h tall, t thick."""
    b = min(h, t) * .35
    return [(-sink, -h / 2), (t - b, -h / 2), (t, -h / 2 + b), (t * 1.05, 0), (t, h / 2 - b), (t - b, h / 2), (-sink, h / 2)]
