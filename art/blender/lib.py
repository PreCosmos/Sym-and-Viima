"""Mesh-building toolkit shared by every generator in this folder.

Conventions
-----------
* Metres, Z up, characters face -Y (glTF turns that into +Z forward in Godot).
* Colours are sRGB and live in the vertices, not in textures. Each mesh has one
  colour attribute, "Col". Godot's toon shader reads it, so a whole prop is one
  surface and one draw call.
* Material *names* choose the Godot material: "toon" becomes
  res://materials/toon.tres, "face" becomes face.tres and so on.
  See tools/toon_import.gd.
* UV.x is a random phase and UV.y is sway weight, both used by the wind.
* Colour alpha is baked occlusion (1 = open, 0 = deep crease).
* On people, cloth stores its rest position in UV + UV2.x so that fabric texture
  can be mapped without seams; hair stores (across, along).
"""
import io
import math
import os
import random
import re

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MODELS = os.path.join(ROOT, "assets", "models")
BLENDS = os.path.join(ROOT, "art", "blend")
TAU = math.tau
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


# --------------------------------------------------------------- colour helpers
def rgb(h):
    """'#rrggbb' (or an rgb tuple) -> sRGB floats."""
    if not isinstance(h, str):
        return tuple(h[:3])
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def shade(c, k):
    """k < 1 darkens towards a cool violet, k > 1 lightens towards warm cream."""
    c = rgb(c)
    if k < 1:
        return mix((c[0] * 0.45, c[1] * 0.38, c[2] * 0.55), c, k)
    return mix(c, (1.0, 0.97, 0.88), k - 1)


def smooth(a, b, x):
    if a == b:
        return 0.0 if x < a else 1.0
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return a + (b - a) * t


# ---------------------------------------------------------------- curve helpers
def catmull(points, n):
    """n+1 points along a Catmull-Rom spline through `points`."""
    P = [Vector(p) for p in points]
    if len(P) == 2:
        return [P[0].lerp(P[1], i / n) for i in range(n + 1)]
    ext = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(n + 1):
        u = i / n * (len(P) - 1)
        k = min(int(u), len(P) - 2)
        t = u - k
        a, b, c, d = ext[k], ext[k + 1], ext[k + 2], ext[k + 3]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                          + (3 * b - a - 3 * c + d) * t * t * t))
    return out


def sample(values, u):
    """Linear lookup in a list of numbers or tuples, u in 0..1."""
    x = max(0.0, min(1.0, u)) * (len(values) - 1)
    i = min(int(x), len(values) - 2) if len(values) > 1 else 0
    if len(values) == 1:
        return values[0]
    t = x - i
    a, b = values[i], values[i + 1]
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return tuple(p + (q - p) * t for p, q in zip(a, b))


# ----------------------------------------------------------------- mesh builder
class MB:
    """Collects geometry from many small shapes and bakes one Blender object."""

    def __init__(self, name):
        self.name = name
        self.v, self.c, self.w, self.uv, self.n = [], [], [], [], []
        self.uv2, self.ao = [], []
        self.f = []
        self.custom_normals = False
        self.sway = None      # optional fn(co) -> 0..1
        self.phase = 0.0

    # -- raw
    def vert(self, co, col, w=None, n=None, uv=None, uv2=(0.0, 0.0), ao=1.0):
        co = Vector(co)
        self.v.append(co)
        self.c.append(rgb(col))
        self.w.append(w)
        self.n.append(n)
        if uv is None:
            uv = (self.phase, self.sway(co) if self.sway else 0.0)
        self.uv.append(uv)
        self.uv2.append(uv2)
        self.ao.append(ao)
        return len(self.v) - 1

    def face(self, idx, mat="toon", soft=True):
        self.f.append((tuple(idx), mat, soft))

    # -- lofted surface from rings of points
    def rings(self, rings, cols, mat="toon", cap0=True, cap1=True, ws=None, soft=True,
              closed=True):
        n = len(rings[0])
        base = []
        for i, ring in enumerate(rings):
            col = cols[i] if isinstance(cols, list) else cols
            row = []
            for j, p in enumerate(ring):
                cc = col(p, i, j) if callable(col) else col
                ww = ws(p, i) if callable(ws) else (ws[i] if isinstance(ws, list) else ws)
                row.append(self.vert(p, cc, ww))
            base.append(row)
        m = n if closed else n - 1
        for i in range(len(rings) - 1):
            for j in range(m):
                k = (j + 1) % n
                self.face((base[i][j], base[i][k], base[i + 1][k], base[i + 1][j]), mat, soft)
        for cap, row, flip in ((cap0, base[0], True), (cap1, base[-1], False)):
            if cap:
                centre = sum((self.v[i] for i in row), Vector()) / n
                c = self.vert(centre, self.c[row[0]], self.w[row[0]])
                for j in range(n):
                    k = (j + 1) % n
                    tri = (c, row[k], row[j]) if flip else (c, row[j], row[k])
                    self.face(tri, mat, soft)
        return base

    def tube(self, pts, radii, col, segs=8, n=None, mat="toon", flat=1.0, up=None,
             cap0=True, cap1=True, ws=None, soft=True, twist=0.0):
        """Tube along a spline. radii may be numbers or (across, thick) pairs."""
        n = n or max(2, (len(pts) - 1) * 4)
        path = catmull(pts, n)
        radii = [r if isinstance(r, tuple) else (r, r * flat) for r in radii]
        rows, cols = [], []
        tang = [(path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized() for i in range(n + 1)]
        ref = Vector(up) if up else (Y if abs(tang[0].dot(Y)) < 0.9 else X)
        side = tang[0].cross(ref)
        if side.length < 1e-5:
            side = tang[0].cross(X)
        side.normalize()
        for i, p in enumerate(path):
            if i:
                q = tang[i - 1].rotation_difference(tang[i])
                side = (q @ side)
                side = (side - tang[i] * side.dot(tang[i])).normalized()
            other = tang[i].cross(side).normalized()
            ra, rb = sample(radii, i / n)
            a0 = twist * i / n
            rows.append([p + side * (math.cos(TAU * j / segs + a0) * ra)
                         - other * (math.sin(TAU * j / segs + a0) * rb) for j in range(segs)])
            if isinstance(col, list):
                cols.append(sample([rgb(c) for c in col], i / n))
            else:
                cols.append(col)
        # The frame is left-handed on purpose so that faces point outwards.
        rows = [list(reversed(r)) for r in rows]
        return self.rings(rows, cols, mat, cap0, cap1, ws if not isinstance(ws, list)
                          else [sample_w(ws, i / n) for i in range(n + 1)], soft)

    def ball(self, c, r, col, segs=14, rows=9, fn=None, mat="toon", w=None, rot=None, soft=True):
        """Ellipsoid. fn(unit direction) may return a replacement local offset."""
        c = Vector(c)
        r = Vector(r) if not isinstance(r, (int, float)) else Vector((r, r, r))
        q = Quaternion(rot) if isinstance(rot, Quaternion) else (
            Matrix.Identity(3) if rot is None else euler(*rot))
        out, colrow = [], []
        for i in range(rows + 1):
            th = math.pi * i / rows
            ring = []
            for j in range(segs):
                ph = TAU * j / segs
                d = Vector((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), -math.cos(th)))
                o = fn(d) if fn else Vector((d.x * r.x, d.y * r.y, d.z * r.z))
                ring.append(c + (q @ o))
            out.append(ring)
        top, bot = out[-1][0], out[0][0]
        body = out[1:-1]
        cc = col
        base = self.rings(body, cc, mat, False, False, w, soft)
        for pole, row, flip in ((bot, base[0], True), (top, base[-1], False)):
            pc = col(pole, 0, 0) if callable(col) else col
            pw = w(pole, 0) if callable(w) else w
            pi = self.vert(pole, pc, pw)
            for j in range(segs):
                k = (j + 1) % segs
                self.face((pi, row[k], row[j]) if flip else (pi, row[j], row[k]), mat, soft)
        return base

    def box(self, c, size, col, rot=None, bevel=0.02, taper=1.0, mat="toon", w=None, shear=(0, 0)):
        """Box with chamfered edges. taper scales the top, shear slides it."""
        c = Vector(c)
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2
        b = min(bevel, hx * 0.9, hy * 0.9, hz * 0.9)
        R = euler(*rot) if rot else Matrix.Identity(3)

        def P(x, y, z):
            t = lerp(1.0, taper, (z + hz) / (2 * hz)) if hz else 1
            s = (z + hz) / (2 * hz)
            return c + R @ Vector((x * t + shear[0] * s, y * t + shear[1] * s, z))
        axis = max(range(3), key=lambda k: size[k])       # wood grain runs along the longest side
        luck = (c.x * 3.7 + c.y * 5.1 + c.z * 7.3) % 7

        def V(*p):
            uv = (p[axis] + luck, p[axis - 1] + p[axis - 2] + luck) if mat == "wood" else None
            return self.vert(P(*p), col, w, uv=uv)
        idx = {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    idx[sx, sy, sz, 0] = V(sx * hx, sy * (hy - b), sz * (hz - b))
                    idx[sx, sy, sz, 1] = V(sx * (hx - b), sy * hy, sz * (hz - b))
                    idx[sx, sy, sz, 2] = V(sx * (hx - b), sy * (hy - b), sz * hz)

        def quad(a, b_, c_, d, flip):
            self.face((a, b_, c_, d) if not flip else (d, c_, b_, a), mat, False)
        for s in (-1, 1):
            quad(idx[s, -1, -1, 0], idx[s, 1, -1, 0], idx[s, 1, 1, 0], idx[s, -1, 1, 0], s < 0)
            quad(idx[-1, s, -1, 1], idx[1, s, -1, 1], idx[1, s, 1, 1], idx[-1, s, 1, 1], s > 0)
            quad(idx[-1, -1, s, 2], idx[1, -1, s, 2], idx[1, 1, s, 2], idx[-1, 1, s, 2], s < 0)
        if b > 1e-5:
            for a in (-1, 1):
                for d in (-1, 1):
                    quad(idx[a, d, -1, 0], idx[a, d, -1, 1], idx[a, d, 1, 1], idx[a, d, 1, 0], a * d < 0)
                    quad(idx[a, -1, d, 0], idx[a, 1, d, 0], idx[a, 1, d, 2], idx[a, -1, d, 2], a * d < 0)
                    quad(idx[-1, a, d, 1], idx[1, a, d, 1], idx[1, a, d, 2], idx[-1, a, d, 2], a * d > 0)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        t = (idx[sx, sy, sz, 0], idx[sx, sy, sz, 1], idx[sx, sy, sz, 2])
                        self.face(t if sx * sy * sz > 0 else t[::-1], mat, False)

    def cyl(self, c, r, h, col, segs=12, r2=None, mat="toon", w=None, rot=None, bevel=0.0, soft=True):
        """Upright cylinder or cone frustum with its base at c."""
        r2 = r if r2 is None else r2
        R = euler(*rot) if rot else Matrix.Identity(3)
        c = Vector(c)
        prof = [(r, 0), (r2, h)]
        if bevel:
            prof = [(r - bevel, 0), (r, bevel), (r2, h - bevel), (r2 - bevel, h)]
        rows = [[c + R @ Vector((math.cos(TAU * j / segs) * rr, math.sin(TAU * j / segs) * rr, z))
                 for j in range(segs)] for rr, z in prof]
        # Separate rings for the caps keep their edges crisp.
        for a, b in zip(rows, rows[1:]):
            self.rings([a, b], col, mat, False, False, w, soft)
        self.fan(list(reversed(rows[0])), col, mat, w)
        self.fan(rows[-1], col, mat, w)

    def lathe(self, prof, col, segs=14, c=(0, 0, 0), mat="toon", rot=None, w=None, cap0=True, cap1=True):
        """Surface of revolution from [(radius, z), ...], bottom to top."""
        R = euler(*rot) if rot else Matrix.Identity(3)
        c = Vector(c)
        rows = [[c + R @ Vector((math.cos(TAU * j / segs) * max(r, 1e-4),
                                 math.sin(TAU * j / segs) * max(r, 1e-4), z)) for j in range(segs)]
                for r, z in prof]
        return self.rings(rows, col, mat, cap0, cap1, w)

    def fan(self, pts, col, mat="toon", w=None, soft=False):
        n = len(pts)
        centre = sum((Vector(p) for p in pts), Vector()) / n
        ci = self.vert(centre, col, w)
        ids = [self.vert(p, col, w) for p in pts]
        for j in range(n):
            self.face((ci, ids[j], ids[(j + 1) % n]), mat, soft)

    def prism(self, poly, depth, col, place, mat="toon", w=None, side=None):
        """Extrude a 2D polygon (counter-clockwise). place(x, y, d) -> 3D point."""
        a = [Vector(place(x, y, depth / 2)) for x, y in poly]
        b = [Vector(place(x, y, -depth / 2)) for x, y in poly]
        n = len(poly)
        ia = [self.vert(p, col, w) for p in a]
        ib = [self.vert(p, col, w) for p in b]
        self.face(ia, mat, False)
        self.face(list(reversed(ib)), mat, False)
        sc = side or col
        for j in range(n):
            k = (j + 1) % n
            q = [self.vert(p, sc, w) for p in (a[j], b[j], b[k], a[k])]
            self.face(q, mat, False)

    def blade(self, pts, widths, col, mat="toon", up=(0, 0, 1), sway=None, w=None, fold=0.0, fine=3):
        """Flat leaf or petal along a spline; both sides are emitted. fine: pieces per point."""
        n = max(3, (len(pts) - 1) * fine)
        path = catmull(pts, n)
        upv = Vector(up)
        for sidei in (0, 1):
            rows = []
            for i, p in enumerate(path):
                t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
                s = t.cross(upv)
                s = s.normalized() if s.length > 1e-5 else X
                nn = s.cross(t).normalized()
                wd = sample(widths, i / n)
                cc = sample([rgb(c) for c in col], i / n) if isinstance(col, list) else rgb(col)
                k = 0.0 if sidei == 0 else 0.0015
                uvs = None if sway is None else (self.phase, sway * i / n)
                rows.append([self.vert(p + s * wd * e + nn * (abs(e) * fold * wd - k), cc, w, uv=uvs)
                             for e in (-1, 0, 1)])
            for i in range(n):
                for j in range(2):
                    q = (rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j])
                    self.face(q if sidei == 0 else q[::-1], mat, True)

    def add(self, other, m=None):
        """Append another builder, optionally transformed by a matrix."""
        base = len(self.v)
        r = m.to_3x3().normalized() if m else None
        for i, p in enumerate(other.v):
            self.v.append(m @ p if m else p.copy())
            self.c.append(other.c[i])
            self.w.append(other.w[i])
            self.uv.append(other.uv[i])
            self.uv2.append(other.uv2[i])
            self.ao.append(other.ao[i])
            nn = other.n[i]
            self.n.append((r @ nn).normalized() if (m and nn) else nn)
        flip = m is not None and m.determinant() < 0
        for idx, mat, soft in other.f:
            ids = tuple(base + k for k in idx)
            self.f.append((ids[::-1] if flip else ids, mat, soft))
        self.custom_normals |= other.custom_normals

    # -- bake
    def build(self, parent=None, origin=(0, 0, 0)):
        o = Vector(origin)
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(p - o) for p in self.v], [], [f[0] for f in self.f])
        names = []
        for _, m, _ in self.f:
            if m not in names:
                names.append(m)
        for m in names:
            me.materials.append(material(m))
        me.polygons.foreach_set("material_index", [names.index(f[1]) for f in self.f])
        me.polygons.foreach_set("use_smooth", [f[2] for f in self.f])
        col = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        flat = []
        for c, a in zip(self.c, self.ao):
            flat.extend((c[0], c[1], c[2], a))
        col.data.foreach_set("color", flat)
        me.color_attributes.active_color = col
        lv = [0] * len(me.loops)
        me.loops.foreach_get("vertex_index", lv)
        layers = [("UVMap", self.uv)]
        if any(u != (0.0, 0.0) for u in self.uv2):
            layers.append(("UV2", self.uv2))
        for lname, src in layers:
            uv = me.uv_layers.new(name=lname)
            buf = []
            for i in lv:
                buf.extend((src[i][0], 1.0 - src[i][1]))   # glTF flips V back
            uv.uv.foreach_set("vector", buf)
        me.validate(clean_customdata=False)
        if self.custom_normals:
            me.normals_split_custom_set_from_vertices(          # no direction given: the one of the surface
                [tuple(n) if n else (0, 0, 0) for n in self.n])
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = o
        if parent:
            ob.parent = parent
            ob.matrix_parent_inverse = Matrix.Identity(4)
            ob.location = o - (Vector(parent.get("pivot", (0, 0, 0))))
        ob["pivot"] = tuple(o)
        if any(self.w):
            groups = {}
            for i, w in enumerate(self.w):
                for b, k in (w or {}).items():
                    if k > 0.001:
                        g = groups.get(b) or groups.setdefault(b, ob.vertex_groups.new(name=b))
                        g.add([i], k, "REPLACE")
        return ob


def sample_w(ws, u):
    """Blend between bone-weight dictionaries placed evenly along a tube."""
    x = max(0.0, min(1.0, u)) * (len(ws) - 1)
    i = min(int(x), len(ws) - 2)
    t = x - i
    out = {}
    for d, k in ((ws[i], 1 - t), (ws[i + 1], t)):
        for b, v in d.items():
            out[b] = out.get(b, 0) + v * k
    return out


def euler(x, y, z):
    """Rotation matrix from degrees, applied X then Y then Z."""
    return (Matrix.Rotation(math.radians(z), 3, "Z") @ Matrix.Rotation(math.radians(y), 3, "Y")
            @ Matrix.Rotation(math.radians(x), 3, "X"))


def xf(loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
    s = scale if not isinstance(scale, (int, float)) else (scale, scale, scale)
    return Matrix.Translation(Vector(loc)) @ euler(*rot).to_4x4() @ Matrix.Diagonal((*s, 1))


# -------------------------------------------------------------------- materials
def material(name):
    """Preview material for Blender. Godot replaces it by name on import."""
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    att = nt.nodes.new("ShaderNodeVertexColor")
    att.layer_name = "Col"
    gam = nt.nodes.new("ShaderNodeGamma")
    gam.inputs[1].default_value = 2.2
    nt.links.new(att.outputs[0], gam.inputs[0])
    nt.links.new(gam.outputs[0], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 1.0
    if name == "glow":
        nt.links.new(gam.outputs[0], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 2.0
    return m


# ------------------------------------------------------------------ scene & file
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


HOME = re.compile(rb"(?:[A-Za-z]:[\\/]Users[\\/]|/home/|/Users/|//(?:\.\.[\\/])+AppData)[^\x00]{0,1000}")


def forget_home(path):
    """Blender notes down in which folder of which user somebody works. That is nobody else's business."""
    import zstandard
    with open(path, "rb") as f:
        raw = f.read()
    packed = raw[:4] == b"\x28\xb5\x2f\xfd"
    if packed:
        raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(raw), read_across_frames=True).read()
    raw = HOME.sub(lambda m: re.split(rb"[\\/]", m.group())[-1].ljust(len(m.group()), b"\0"), raw)
    with open(path, "wb") as f:
        f.write(zstandard.ZstdCompressor(level=9, threads=-1).compress(raw) if packed else raw)


def export(name, objs=None, anims=False, sub="", save_blend=False):
    """Write assets/models/<sub>/<name>.glb, and optionally a .blend to edit."""
    out = os.path.join(MODELS, sub)
    os.makedirs(out, exist_ok=True)
    for o in bpy.context.scene.objects:
        o.select_set(objs is None or o in objs)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(out, name + ".glb"), export_format="GLB", use_selection=True,
        export_yup=True, export_apply=False, export_vertex_color="ACTIVE",
        export_all_vertex_colors=False, export_texcoords=True, export_normals=True,
          export_animations=anims, export_animation_mode="ACTIONS", export_skins=True,
          # Only the rig is animated. Do not skin every strand and garment
          # in the viewport as the exporter samples the rig's actions.
          export_optimize_disable_viewport=anims and sub == "people",
        export_morph=False, export_optimize_animation_size=True, export_materials="EXPORT")
    if save_blend:
        os.makedirs(BLENDS, exist_ok=True)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(BLENDS, name + ".blend"), compress=True)
        forget_home(os.path.join(BLENDS, name + ".blend"))
    tris = sum(len(p.vertices) - 2 for o in (objs or bpy.context.scene.objects)
               if o.type == "MESH" for p in o.data.polygons)
    print(f"[asset] {sub + '/' if sub else ''}{name}: {tris} tris")


def bvh(mb):
    return BVHTree.FromPolygons([tuple(p) for p in mb.v], [f[0] for f in mb.f])


def bake_ao(parts, reach=.16, rays=30, key=(0, -.62, .78), key_mix=.5, calm=None):
    """Soft occlusion plus one drawn-on shadow from a light above and in front.

    That second part is what puts the shadow of the fringe on the neck and of the
    chin on the throat, always in the flattering place. `calm` says how many
    times each part's result is smoothed, so that shadows get clean edges.
    """
    v, f = [], []
    for m in parts:
        base = len(v)
        v += [tuple(p) for p in m.v]
        f += [tuple(base + i for i in q[0]) for q in m.f if q[1] != "brow"]
    tree = BVHTree.FromPolygons(v, f)
    dirs = []
    for i in range(rays):
        z = 1 - (i + .5) / rays
        a = i * 2.399963
        r = math.sqrt(1 - z * z)
        dirs.append(Vector((math.cos(a) * r, math.sin(a) * r, z)))
    k0 = Vector(key).normalized()
    K = [(k0 + Vector((math.cos(a) * r, math.sin(a) * r, 0))).normalized() for a, r in ((0, 0), (0, .1), (2.1, .1), (4.2, .1), (1, .2), (3.1, .2), (5.2, .2))]
    for m in parts:
        n_calm = (calm or {}).get(m.name, 2)
        if n_calm < 0:
            continue
        geo = vertex_normals(m)
        for i, p in enumerate(m.v):
            n = geo[i] if geo[i].length > .5 else (m.n[i] or Z)
            q = Z.rotation_difference(n)
            o = p + n * .0022
            hit = 0.0
            for d in dirs:
                h, _, _, dist = tree.ray_cast(o, q @ d, reach)
                if h is not None:
                    hit += 1 - (dist / reach) ** .7
            open_ = 1 - hit / rays * 1.35
            if key_mix:
                lit = sum(tree.ray_cast(o, k, .30)[0] is None for k in K) / len(K)
                open_ = lerp(open_, open_ * lerp(1, lit, smooth(-.15, .25, n.dot(k0))), key_mix)
            m.ao[i] = max(0.0, min(1.0, open_))
        if n_calm:
            near = [set() for _ in m.v]
            for idx, _, _ in m.f:
                for x, y in zip(idx, idx[1:] + idx[:1]):
                    near[x].add(y)
                    near[y].add(x)
            for _ in range(n_calm):
                m.ao = [(m.ao[i] + sum(m.ao[j] for j in q)) / (1 + len(q)) for i, q in enumerate(near)]


def vertex_normals(m):
    acc = [Vector() for _ in m.v]
    for idx, _, _ in m.f:
        a, b, c = m.v[idx[0]], m.v[idx[1]], m.v[idx[2]]
        nn = (b - a).cross(c - a)
        if len(idx) > 3:
            nn += (c - a).cross(m.v[idx[3]] - a)
        for i in idx:
            acc[i] += nn
    return [n.normalized() if n.length > 1e-12 else Vector() for n in acc]


def write_png(path, a):
    """Save a (height, width, channels) uint8 array without any extra library."""
    import struct
    import zlib
    h, w, c = a.shape

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(b"".join(b"\0" + a[i].tobytes() for i in range(h)), 6)) + chunk(b"IEND", b""))
