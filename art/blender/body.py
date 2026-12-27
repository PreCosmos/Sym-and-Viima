"""Bodies, rigs and skin weights, built on Blender Studio's CC0 base meshes.

art/source/base_bodies.blend holds a sculpted man and woman that share one
topology, so any mixture of the two is also a body, and a sewing pattern cut
from one fits all of them.
"""
import numpy as np

from lib import *

HEAD_SETS = {27, 28, 29, 37, 44, 45, 46, 47, 48, 49}
NECK, CHEST, WAIST, THIGH, CALF, ANKLE = 6, 259, 258, 256, 257, 288
DELTOID, UPPER, FORE, PALM = 260, 263, 262, 273
THUMB = {359, 284, 285}                       # 359 is the ball of the thumb
FINGERS = {272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 286}
FEET = set(range(316, 323))
HAND = {PALM} | THUMB | FINGERS
ARM = {UPPER, FORE} | HAND
_cache = {}


def base():
    if not _cache:
        path = os.path.join(ROOT, "art", "source", "base_bodies.blend")
        with bpy.data.libraries.load(path, link=False) as (_, dst):
            dst.objects = ["body_male", "body_female"]
        for o, k in zip(dst.objects, ("male", "female")):
            me = o.data
            co = np.empty(len(me.vertices) * 3)
            me.vertices.foreach_get("co", co)
            _cache[k] = co.reshape(-1, 3)
            if "faces" not in _cache:
                _cache["faces"] = [tuple(p.vertices) for p in me.polygons]
                fs = np.empty(len(me.polygons), int)
                me.attributes[".sculpt_face_set"].data.foreach_get("value", fs)
                _cache["sets"] = fs
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
    return _cache


class Body:
    """male 0..1, height scale, leg scale, belly, and overall slimness of limbs."""

    def __init__(s, male=0.0, height=1.0, leg=1.0, belly=0.0, slim=1.0, shoulders=1.0, neck=None):
        b = base()
        s.faces, s.sets = b["faces"], b["sets"]
        v = b["female"] * (1 - male) + b["male"] * male
        n = len(v)
        s.vsets = [set() for _ in range(n)]
        for f, g in zip(s.faces, s.sets):
            for i in f:
                s.vsets[i].add(int(g))
        arm = np.array([bool(x & ARM) for x in s.vsets])
        dead = np.array([bool(x & HEAD_SETS) for x in s.vsets])
        s.v = v
        hip = s.ring(THIGH, WAIST)[2]
        # legs: stretch below the hip, carry everything above along
        z = v[:, 2].copy()
        low = (z < hip) & ~arm
        v[:, 2] = np.where(low, z * leg, z + hip * (leg - 1))
        if shoulders != 1.0:
            k = 1 + (shoulders - 1) * np.clip((np.abs(v[:, 0]) - .05) / .06, 0, 1)
            up = np.clip((v[:, 2] - hip * leg - .12) / .15, 0, 1) if not arm.all() else 1
            v[:, 0] *= 1 + (k - 1) * np.where(arm, 1, up)
        if belly:
            zc = hip * leg + .12
            g = np.exp(-((v[:, 2] - zc) / .13) ** 2) * ~arm
            v[:, 0] *= 1 + belly * .55 * g
            v[:, 1] = np.where(v[:, 1] < 0, v[:, 1] * (1 + belly * 1.5 * g), v[:, 1] * (1 + belly * .35 * g))
        s.v = v * height
        s.h = height
        if slim != 1.0:
            s.slim(slim)
        s.dead = dead
        s.chin_z = float(s.ring(NECK, 46)[2])
        s.find_joints()
        s.shape_neck(neck or lerp(.0425, .0520, male))

    def ring(s, a, b, side=0):
        ids = [i for i, x in enumerate(s.vsets) if a in x and b in x and (side == 0 or s.v[i][0] * side > 0)]
        return s.v[ids].mean(0)

    def zone(s, sets, side=0):
        ids = [i for i, x in enumerate(s.vsets) if x & sets and (side == 0 or s.v[i][0] * side > 0)]
        return s.v[ids]

    def slim(s, k):
        """Thin the limbs around their own axes."""
        for side in (1, -1):
            for sets, a, m, b in (({UPPER, FORE}, s.ring(DELTOID, UPPER, side), s.ring(UPPER, FORE, side), s.ring(FORE, PALM, side)),
                                  ({THIGH, CALF}, s.ring(THIGH, WAIST, side), s.ring(THIGH, CALF, side), s.ring(CALF, ANKLE, side))):
                for i, x in enumerate(s.vsets):
                    if x & sets and s.v[i][0] * side > 0:
                        p = s.v[i]
                        best = None
                        for q0, q1, u0 in ((a, m, 0.0), (m, b, .5)):       # nearest point on the bent axis
                            d = q1 - q0
                            t = min(1.0, max(0.0, np.dot(p - q0, d) / np.dot(d, d)))
                            c = q0 + d * t
                            e = np.linalg.norm(p - c)
                            if best is None or e < best[0]:
                                best = (e, c, u0 + t * .5)
                        _, c, u = best
                        f = lerp(1, k, smooth(0, .22, u) * smooth(1, .90, u))
                        s.v[i] = c + (p - c) * f

    def shape_neck(s, r):
        """A slender column that disappears inside the drawn head."""
        c0 = s.ring(NECK, CHEST)[:2]
        c1 = np.array([0, s.J["head"].y + .004])

        def border(sets):
            ids = [i for i, x in enumerate(s.vsets) if NECK in x and x & sets]
            a = np.arctan2(s.v[ids][:, 0], -(s.v[ids][:, 1] - c0[1]))
            o = np.argsort(a)
            return a[o], s.v[ids][o, 2]
        (al, zl), (ah, zh) = border({CHEST}), border(HEAD_SETS)
        top = s.chin_z + .072 * s.h
        for i, x in enumerate(s.vsets):
            if NECK in x:
                p = s.v[i]
                a = math.atan2(p[0], -(p[1] - c0[1]))
                lo, hi = np.interp(a, al, zl, period=math.tau), np.interp(a, ah, zh, period=math.tau)
                t = min(1.0, max(0.0, (p[2] - lo) / (hi - lo)))
                p[2] = lerp(p[2], lo + (top - lo) * t, smooth(.05, .5, t))
                c = c0 * (1 - t) + c1 * t
                d = p[:2] - c
                m = np.linalg.norm(d) + 1e-9
                p[:2] = c + d / m * lerp(m, min(m, r * lerp(1.06, .96, t)), smooth(.02, .40, t))

    def find_joints(s):
        J = {}
        V3 = lambda p: Vector([float(x) for x in p])
        for side, n in ((1, "_L"), (-1, "_R")):
            r0, r1 = s.ring(CHEST, DELTOID, side), s.ring(DELTOID, UPPER, side)
            sh = r0 * .52 + r1 * .48
            sh[2] = r0[2] * .5 + r1[2] * .5 + .012 * s.h
            J["shoulder" + n] = V3(sh)
            J["elbow" + n] = V3(s.ring(UPPER, FORE, side))
            J["wrist" + n] = V3(s.ring(FORE, PALM, side))
            fing = s.zone(FINGERS, side)
            z = np.sort(fing[:, 2])
            top, tip = fing[fing[:, 2] > z[int(len(z) * .88)]].mean(0), fing[fing[:, 2] < z[int(len(z) * .10)]].mean(0)
            J["knuckle" + n], J["tip" + n] = V3(top), V3(tip)
            J["midfinger" + n] = J["knuckle" + n].lerp(J["tip" + n], .50)
            th = s.zone(THUMB, side)
            z = np.sort(th[:, 2])
            J["thumb" + n] = V3(th[th[:, 2] > z[int(len(z) * .85)]].mean(0))
            J["thumbtip" + n] = V3(th[th[:, 2] < z[int(len(z) * .10)]].mean(0))
            hip = s.zone({THIGH}, side)
            top = hip[hip[:, 2] > np.quantile(hip[:, 2], .85)].mean(0)
            kn = s.ring(THIGH, CALF, side)
            J["hip" + n] = V3((kn[0] * .25 + top[0] * .75, top[1] * .5, top[2] + .03 * s.h))
            J["knee" + n] = V3(kn)
            J["ankle" + n] = V3(s.ring(CALF, ANKLE, side) * [1, 1, .72])
            ft = s.zone(FEET, side)
            J["ball" + n] = V3((ft[:, 0].mean(), np.quantile(ft[:, 1], .30), .022 * s.h))
            J["toe" + n] = V3((ft[:, 0].mean(), ft[:, 1].min(), .018 * s.h))
        hz = (J["hip_L"].z + J["hip_R"].z) / 2
        nb = s.ring(NECK, CHEST)
        nt = s.ring(NECK, 44)
        J["hips"] = Vector((0, float(nb[1]) * .2, hz + .015 * s.h))
        J["neck"] = Vector((0, float(nb[1]), float(nb[2]) - .012 * s.h))
        J["spine"] = J["hips"].lerp(J["neck"], .28)
        J["chest"] = J["hips"].lerp(J["neck"], .58)
        J["head"] = Vector((0, float(nt[1]) - .005, float(nt[2]) - .010 * s.h))
        s.J = J

    def rig(s, head_top, chains=None, brows=None):
        arm = bpy.data.armatures.new("Rig")
        ob = bpy.data.objects.new("Rig", arm)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode="EDIT")
        J = s.J

        def bone(n, a, b, parent=None, deform=True):
            e = arm.edit_bones.new(n)
            e.head, e.tail = Vector(a), Vector(b)
            e.roll = 0
            e.use_deform = deform
            if parent:
                e.parent = arm.edit_bones[parent]
        bone("Root", (0, 0, 0), (0, 0, .12), deform=False)
        bone("Hips", J["hips"], J["spine"], "Root")
        bone("Spine", J["spine"], J["chest"], "Hips")
        bone("Chest", J["chest"], J["neck"], "Spine")
        bone("Neck", J["neck"], J["head"], "Chest")
        bone("Head", J["head"], (0, J["head"].y, head_top), "Neck")
        for n in ("_L", "_R"):
            bone("Shoulder" + n, J["neck"].lerp(J["shoulder" + n], .25), J["shoulder" + n], "Chest")
            bone("UpperArm" + n, J["shoulder" + n], J["elbow" + n], "Shoulder" + n)
            bone("LowerArm" + n, J["elbow" + n], J["wrist" + n], "UpperArm" + n)
            bone("Hand" + n, J["wrist" + n], J["knuckle" + n], "LowerArm" + n)
            bone("Fingers" + n, J["knuckle" + n], J["midfinger" + n], "Hand" + n)
            bone("Tips" + n, J["midfinger" + n], J["tip" + n], "Fingers" + n)
            bone("Thumb" + n, J["thumb" + n], J["thumbtip" + n], "Hand" + n)
            # Where a held thing goes: the bone runs along its handle, from little finger to thumb.
            w = J["wrist" + n]
            f = (J["tip" + n] - w).normalized()
            t = J["thumbtip" + n] - w
            t = (t - f * t.dot(f)).normalized()
            g = w.lerp(J["knuckle" + n], .90) + f.cross(t) * (.024 if n == "_L" else -.024)
            bone("Grip" + n, g, g + t * .05, "Hand" + n, False)
            arm.edit_bones["Grip" + n].align_roll(f)
            bone("UpperLeg" + n, J["hip" + n], J["knee" + n], "Hips")
            bone("LowerLeg" + n, J["knee" + n], J["ankle" + n], "UpperLeg" + n)
            bone("Foot" + n, J["ankle" + n], J["ball" + n], "LowerLeg" + n)
            bone("Toes" + n, J["ball" + n], J["toe" + n], "Foot" + n)
        s.bones = [b.name for b in arm.edit_bones]
        for n, p in (brows or {}).items():
            bone(n, p, Vector(p) + Vector((0, 0, .02)), "Head", False)
        for n, (parent, pts) in (chains or {}).items():
            prev = parent
            for i in range(len(pts) - 1):
                bone(f"{n}{i + 1}", pts[i], pts[i + 1], prev, False)
                prev = f"{n}{i + 1}"
        bpy.ops.object.mode_set(mode="OBJECT")
        s.rig_ob = ob
        if not hasattr(s, "w"):        # hair and skirt bones never change the body's own weights
            s.weigh()
        return ob

    def weigh(s):
        """Blender's heat-map weights for the bare body, kept as plain dicts."""
        me = bpy.data.meshes.new("skinning")
        keep = [f for f, g in zip(s.faces, s.sets) if int(g) not in {47, 48, 49}]
        me.from_pydata([tuple(p) for p in s.v], [], keep)
        ob = bpy.data.objects.new("skinning", me)
        bpy.context.scene.collection.objects.link(ob)
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        s.rig_ob.select_set(True)
        bpy.context.view_layer.objects.active = s.rig_ob
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
        names = {g.index: g.name for g in ob.vertex_groups}
        s.w = []
        for vert in me.vertices:
            d = {names[g.group]: g.weight for g in vert.groups if g.weight > .01}
            t = sum(d.values()) or 1
            s.w.append({k: x / t for k, x in d.items()} or {"Hips": 1})
        bpy.data.objects.remove(ob)
        # A lookup for clothes: nearest point on the body, blended weights.
        s.tree = BVHTree.FromPolygons([tuple(p) for p in s.v], s.faces)

    def weight_at(s, p):
        """Skin weights for a point near the body."""
        hit, _, fi, _ = s.tree.find_nearest(Vector(p))
        out, tot = {}, 0
        for i in s.faces[fi]:
            k = 1 / ((Vector(s.v[i]) - hit).length + 1e-4)
            tot += k
            for b, x in s.w[i].items():
                out[b] = out.get(b, 0) + x * k
        return top4({b: x / tot for b, x in out.items()})

    def skin(s, mb, keep, col):
        """Copy the visible skin into a builder. keep(vertex index) -> bool."""
        n = np.zeros((len(s.v), 3))
        for f in s.faces:
            p = s.v[list(f)]
            c = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(f) == 4 else 0)
            for i in f:
                n[i] += c
        m = {}
        for f in s.faces:
            if all(keep(i) for i in f):
                for i in f:
                    if i not in m:
                        c = col(i, Vector(s.v[i])) if callable(col) else col
                        m[i] = mb.vert(s.v[i], c, top4(s.w[i]), Vector(n[i]).normalized())
                mb.face([m[i] for i in f], "skin")


def top4(d):
    best = sorted(d.items(), key=lambda x: -x[1])[:4]
    t = sum(x for _, x in best) or 1
    return {b: x / t for b, x in best}
