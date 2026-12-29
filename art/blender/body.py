"""Bodies, rigs and skin weights, built on Blender Studio's CC0 base meshes.

art/source/base_bodies.blend holds a sculpted man and woman that share one
topology, so any mixture of the two is also a body, and a sewing pattern cut
from one fits all of them.
"""
import numpy as np

from lib import *
from proportions import CONTOURS, Contour

HEAD_SETS = {27, 28, 29, 37, 44, 45, 46, 47, 48, 49}
NECK, CHEST, WAIST, THIGH, CALF, ANKLE = 6, 259, 258, 256, 257, 288
DELTOID, UPPER, FORE, PALM = 260, 263, 262, 273
THUMB = {359, 284, 285}                       # 359 is the ball of the thumb
FINGERS = {272, 274, 275, 276, 277, 278, 279, 280, 281, 282, 283, 286}
DIGITS = {"Index": (278, 283, 282), "Middle": (277, 279, 272), "Ring": (280, 274, 275), "Pinky": (281, 286, 276)}     # knuckle to tip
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
    """A mixture of the two base meshes (male 0..1), and then everything in which people really differ.

    Lengths: height, leg, torso, arm, neck_len. Widths: shoulders, chest, waist, hips, and how deep the ribs are.
    Thickness round the bone: upper (arm), fore, thigh, calf, and slim for all four at once.
    hand and foot are scales, belly and bust are how far they stand out. Everything is 1 (or 0) for an ordinary person."""

    def __init__(s, male=0.0, height=1.0, leg=1.0, belly=0.0, slim=1.0, shoulders=1.0, neck=None, torso=1.0, arm=1.0, neck_len=1.0,
                 chest=1.0, deep=1.0, waist=1.0, hips=1.0, seat=1.0, upper=1.0, fore=1.0, thigh=1.0, calf=1.0, hand=1.0, foot=1.0, bust=0.0, traps=0.0, room=.045, name=None):
        shape = s.contour = CONTOURS.get(name, Contour())
        chest *= 1 + .01 * shape.ribs
        deep *= 1 + .006 * shape.ribs
        waist *= 1 + .01 * shape.waist
        hips *= 1 + .01 * shape.hips
        b = base()
        s.faces, s.sets = b["faces"], b["sets"]
        v = b["female"] * (1 - male) + b["male"] * male
        n = len(v)
        s.vsets = [set() for _ in range(n)]
        for f, g in zip(s.faces, s.sets):
            for i in f:
                s.vsets[i].add(int(g))
        arms = np.array([bool(x & ARM) for x in s.vsets])
        dead = np.array([bool(x & HEAD_SETS) for x in s.vsets])
        throat = np.array([NECK in x for x in s.vsets])
        s.v = v
        hip = s.ring(THIGH, WAIST)[2]
        collar = s.ring(NECK, CHEST)[2]
        ball = s.ring(CHEST, DELTOID, 1)                         # where the arm leaves the trunk
        chin = s.ring(NECK, 46)[2]
        x, y, z = v[:, 0].copy(), v[:, 1].copy(), v[:, 2].copy()
        side = np.sign(x)
        out = np.abs(x)
        up = lambda a, b, q: (lambda t: t * t * (3 - 2 * t))(np.clip((q - a) / (b - a), 0, 1))
        hill = lambda c, w: np.exp(-((z - c) / w) ** 2)
        trunk = ~arms & ~dead
        # Widths, in the proportions of the base mesh: a soft hill for each of hips, waist and ribs.
        rib, middle = collar - .15, hip + .17
        wide = 1 + ((hips - 1) * hill(hip - .015, .105) + (waist - 1) * hill(middle, .075) + (chest - 1) * hill(rib, .105)) * trunk
        # legs move apart with the hips and come together again at the knee
        x = x * np.where((z < hip - .015) & ~arms, 1 + (hips - 1) * up(hip - .42, hip - .015, z), wide) if hips != 1 or waist != 1 or chest != 1 else x
        mid = -.005
        fore_aft = 1 + ((deep - 1) * hill(rib, .12) + (waist - 1) * .8 * hill(middle, .08) + ((seat - 1) * 1.0 + (hips - 1) * .35) * hill(hip - .015, .10)) * trunk
        y = mid + (y - mid) * fore_aft
        # Shoulders: the arms are carried outwards whole, the trunk stretches to meet them.
        dx = (shoulders - 1) * ball[0] + shape.span * .001
        reach = up(.045, ball[0] * .96, out) * np.where(arms, 1, up(rib - .13, collar - .055, z)) * ~dead * ~(throat & (z > collar + .02))
        x = x + side * dx * reach + side * (chest - 1) * .45 * ball[0] * np.where(arms, 1, 0)
        # Carry each arm as a unit with the end of the clavicle. The falloff
        # stays below the throat, so the head and its attachments keep their fit.
        if shape.rise or shape.roll:
            z = z + shape.rise * .001 * reach
            y = y - shape.roll * .001 * reach
        # A longer shin or a longer thigh without moving the hips or soles.
        # A smooth ramp on each side keeps the knee joint's own shape intact.
        if shape.knee:
            knee = s.ring(THIGH, CALF)[2]
            z = z + .001 * shape.knee * up(.16, knee - .04, z) * up(hip - .10, knee + .04, z) * ~arms
        if traps:                                               # the slope between neck and shoulder
            z = z + traps * .05 * np.exp(-((out - .085) / .045) ** 2) * up(collar - .10, collar - .01, z) * ~dead * ~(throat & (z > collar + .03))
        if bust:
            g = np.exp(-((out - .072) / .050) ** 2 - ((z - (rib - .035)) / .060) ** 2) * trunk * (y < 0)
            y = y - bust * .055 * g
        if belly:
            g = hill(hip + .115, .125) * trunk
            x = x * (1 + belly * .50 * g)
            y = np.where(y < 0, y * (1 + belly * 1.45 * g), y * (1 + belly * .30 * g))
        # Heights: legs below the hip, the trunk between hip and collar, the neck up to the chin.
        z0 = z.copy()
        low = (z0 < hip) & ~arms
        lift = hip * (leg - 1)
        grown = lift + (np.minimum(z0, collar) - hip) * (torso - 1) + np.clip((z0 - collar) / (chin - collar), 0, 1) * (chin - collar) * (neck_len - 1) * (throat | dead)
        carried = lift + (ball[2] - hip) * (torso - 1)
        near = np.where(arms, up(ball[0] - .03, ball[0] + .05, out), 0)
        z = np.where(low, z0 * leg, z0 + grown * (1 - near) + carried * near)
        s.v = np.stack([x, y, z], 1)
        s.limbs(arm, dict(upper=upper * slim, fore=fore * slim, thigh=thigh * slim, calf=calf * slim), hand, foot)
        mid = np.array([i for i, x in enumerate(s.vsets) if x & {THIGH, WAIST} and abs(b["female"][i][0]) < .002])
        s.crotch = float(s.v[mid][:, 2].min())
        for i, x in enumerate(s.vsets):                         # thick thighs touch, but neither goes into the other
            if x & {THIGH, CALF}:
                sd = np.sign(b["female"][i][0])
                s.v[i][0] = sd * max(s.v[i][0] * sd, .005 * smooth(s.crotch - .005, s.crotch - .04, s.v[i][2]))
        s.hold_off(room)
        s.v = s.v * height
        s.crotch *= height
        s.h = height
        s.dead = dead
        s.chin_z = float(s.ring(NECK, 46)[2])
        s.find_joints()
        s.shape_neck(neck or lerp(.0425, .0520, male))

    def limbs(s, arm, fat, hand, foot):
        """Length and thickness of arms and legs, each round its own bent axis; then hands and feet."""
        for sd in (1, -1):
            for sets, ends, (k0, k1), long in (
                    ({UPPER, FORE}, ((DELTOID, UPPER), (UPPER, FORE), (FORE, PALM)), (fat["upper"], fat["fore"]), arm),
                    ({THIGH, CALF}, ((THIGH, WAIST), (THIGH, CALF), (CALF, ANKLE)), (fat["thigh"], fat["calf"]), 1.0)):
                a, m, b = (s.ring(p, q, sd) for p, q in ends)
                a2, m2 = a, a + (m - a) * long
                b2 = m2 + (b - m) * long
                ids = np.array([i for i, x in enumerate(s.vsets) if x & sets and s.v[i][0] * sd > 0])
                P = s.v[ids]
                best = None
                for q0, q1, r0, r1, u0 in ((a, m, a2, m2, 0.0), (m, b, m2, b2, .5)):
                    d = q1 - q0
                    t = np.clip(((P - q0) @ d) / (d @ d), 0, 1)
                    c, c2 = q0 + d * t[:, None], r0 + (r1 - r0) * t[:, None]
                    e = np.linalg.norm(P - c, axis=1)
                    if best is None:
                        best = [e, c, c2, u0 + t * .5]
                    else:
                        w = e < best[0]
                        best = [np.where(w, e, best[0]), np.where(w[:, None], c, best[1]), np.where(w[:, None], c2, best[2]), np.where(w, u0 + t * .5, best[3])]
                _, c, c2, u = best
                st = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1))
                k = k0 + (k1 - k0) * st(.40, .62, u)
                last = hand if long is arm and sets == {UPPER, FORE} else lerp(1, foot, .5)
                k = 1 + (k - 1) * st(0, .20, u)
                k = k + (last - k) * st(.84, 1.0, u)
                # Sculpt muscle bellies separately from the joint radii. Keep
                # both ends of each segment fixed, including the wrist seam.
                def bulge(start, peak, end):
                    return st(start, peak, u) * st(end, peak, u)
                if sets == {UPPER, FORE}:
                    k *= 1 + .01 * (s.contour.upper * bulge(.02, .25, .48) + s.contour.fore * bulge(.51, .66, .94))
                else:
                    k *= 1 + .01 * s.contour.calf * bulge(.53, .68, .90)
                moved = c2 + (P - c) * k[:, None]
                if sets == {UPPER, FORE}:                      # everything beyond the wrist goes along
                    rest = np.array([i for i, x in enumerate(s.vsets) if x & HAND and s.v[i][0] * sd > 0 and not x & sets])
                    # Measure across the hand in its own plane, not the world's.
                    # Widen at the metacarpals before locating the finger bones.
                    if s.contour.palm:
                        across = s.ring(PALM, DIGITS["Index"][0], sd) - s.ring(PALM, DIGITS["Pinky"][0], sd)
                        across /= max(np.linalg.norm(across), 1e-8)
                        q = s.v[rest] - b
                        taper = st(.018, .075, np.linalg.norm(q, axis=1))
                        s.v[rest] += (.01 * s.contour.palm * taper * (q @ across))[:, None] * across
                    s.v[rest] = b2 + (s.v[rest] - b) * hand
                else:
                    rest = np.array([i for i, x in enumerate(s.vsets) if x & (FEET | {ANKLE}) and s.v[i][0] * sd > 0 and not x & sets])
                    q = s.v[rest] - b
                    j = 1 + (foot - 1) * np.clip(1 - (s.v[rest][:, 2] / b[2]), 0, 1) ** .5
                    s.v[rest] = b + q * np.stack([j, j, np.ones(len(rest))], 1)
                s.v[ids] = moved

    def hold_off(s, room):
        """Arms hang clear of the hips, however wide those are, or sleeves would be sewn into the skirt."""
        arms = np.array([bool(x & ARM) for x in s.vsets])
        s.swung = {1: 0.0, -1: 0.0}
        for sd in (1, -1):
            c = (s.ring(CHEST, DELTOID, sd) + s.ring(DELTOID, UPPER, sd)) / 2
            mine = np.array([i for i, x in enumerate(s.vsets) if x & ARM and s.v[i][0] * sd > 0])
            for _ in range(12):
                P = s.v[mine]
                need = 0
                for z in np.arange(P[:, 2].min(), c[2] - .22, .02):
                    a, b = P[np.abs(P[:, 2] - z) < .012], s.v[~arms & (np.abs(s.v[:, 2] - z) < .012)]
                    if len(a) and len(b):
                        need = max(need, ((b[:, 0] * sd).max() + room - (a[:, 0] * sd).min()) / (c[2] - z))
                if need < .008:
                    break
                s.swung[sd] += min(need, .10) * sd
                d = P - c
                t = np.clip(np.linalg.norm(d, axis=1) / .13, 0, 1)
                t = t * t * (3 - 2 * t) * min(need, .10) * sd
                s.v[mine] = c + np.stack([d[:, 0] * np.cos(t) - d[:, 2] * np.sin(t), d[:, 1], d[:, 0] * np.sin(t) + d[:, 2] * np.cos(t)], 1)

    def girth(s):
        """How far the trunk reaches from its axis, by height (0 hips, 1 neck) and direction. For hands that rest on it."""
        lo, hi = s.J["hips"].z, s.J["neck"].z
        keep = np.array([not x & (ARM | HEAD_SETS) for x in s.vsets])
        v = s.v[keep]
        out = np.zeros((13, 24))
        for i in range(13):
            z = lo + (hi - lo) * (i / 12 * 1.25 - .25)
            r = v[np.abs(v[:, 2] - z) < .022 * s.h]
            a = np.arctan2(r[:, 0], -r[:, 1])
            d = np.hypot(r[:, 0], r[:, 1])
            for j in range(24):
                t = -math.pi + math.tau * j / 24
                w = np.abs((a - t + math.pi) % math.tau - math.pi)
                m = w < .22
                out[i, j] = d[m].max() if m.any() else 0
            row = out[i]
            row[row == 0] = row[row > 0].mean() if (row > 0).any() else .12
        return lo, hi, out

    def ring(s, a, b, side=0):
        ids = [i for i, x in enumerate(s.vsets) if a in x and b in x and (side == 0 or s.v[i][0] * side > 0)]
        return s.v[ids].mean(0)

    def zone(s, sets, side=0):
        ids = [i for i, x in enumerate(s.vsets) if x & sets and (side == 0 or s.v[i][0] * side > 0)]
        return s.v[ids]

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
            along = lambda p: p[:, 2] * math.cos(s.swung[side]) - p[:, 0] * math.sin(s.swung[side])      # up the arm, however it hangs
            u = along(fing)
            z = np.sort(u)
            top, tip = fing[u > z[int(len(z) * .88)]].mean(0), fing[u < z[int(len(z) * .10)]].mean(0)
            J["knuckle" + n], J["tip" + n] = V3(top), V3(tip)
            J["midfinger" + n] = J["knuckle" + n].lerp(J["tip" + n], .50)
            th = s.zone(THUMB, side)
            u = along(th)
            z = np.sort(u)
            J["thumb" + n] = V3(th[u > z[int(len(z) * .85)]].mean(0))
            J["thumbtip" + n] = V3(th[u < z[int(len(z) * .10)]].mean(0))
            w = J["wrist" + n]
            for f, (a, b, c) in DIGITS.items():               # the knuckle sits deeper than the web between the fingers
                k, mid, far = (V3(s.ring(p, q, side)) for p, q in ((PALM, a), (a, b), (b, c)))
                end = s.zone({c}, side)
                end = end[np.argsort(end @ np.array(mid - far))[: max(4, len(end) // 5)]].mean(0)
                J[f + n] = (k + (k - mid).normalized() * .011 * s.h, mid, far, V3(end) + (far - mid).normalized() * .002)
            k, far, end = V3(s.ring(359, 285, side)), V3(s.ring(285, 284, side)), s.zone({284}, side)
            end = end[np.argsort(end @ np.array(k - far))[: max(4, len(end) // 5)]].mean(0)
            J["Thumb" + n] = (J["thumb" + n], k, far, V3(end))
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
            for f in (*DIGITS, "Thumb"):
                for i in range(3):
                    bone(f"{f}{i + 1}{n}", J[f + n][i], J[f + n][i + 1], f"{f}{i}{n}" if i else "Hand" + n)
            arm["hand" + n] = [x for q in ("knuckle", "tip", "thumbtip") for x in J[q + n]]        # for anims.py: which way a hand looks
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
            s.w.append(s.own_leg(vert.co, s.own_finger(vert.index, {k: x / t for k, x in d.items()})) or {"Hips": 1})
        bpy.data.objects.remove(ob)
        # A lookup for clothes: nearest point on the body, blended weights.
        s.tree = BVHTree.FromPolygons([tuple(p) for p in s.v], s.faces)
        s.split()

    def split(s):
        """The body once more as two: a sleeve asks only the arms, however near the hip it hangs."""
        s.only, s.parts = None, {}
        for name, mine in (("arm", True), ("trunk", False)):
            f = [i for i, g in enumerate(s.sets) if (int(g) in ARM) == mine]
            s.parts[name] = (BVHTree.FromPolygons([tuple(p) for p in s.v], [s.faces[i] for i in f]), f)
        x0 = base()["female"][:, 0]
        for n, sd in (("_L", 1), ("_R", -1)):
            f = [i for i, g in enumerate(s.sets) if int(g) in {THIGH, CALF, ANKLE} | FEET and x0[list(s.faces[i])].mean() * sd > 0]
            s.parts["leg" + n] = (BVHTree.FromPolygons([tuple(p) for p in s.v], [s.faces[i] for i in f]), f)

    def parts_ready(s):
        if not hasattr(s, "parts"):
            s.split()
        return s.parts

    def weight_at(s, p):
        """Skin weights for a point near the body."""
        tree, ids = s.parts[s.only] if s.only else (s.tree, None)
        hit, _, fi, _ = tree.find_nearest(Vector(p))
        fi = ids[fi] if ids else fi
        out, tot = {}, 0
        for i in s.faces[fi]:
            k = 1 / ((Vector(s.v[i]) - hit).length + 1e-4)
            tot += k
            for b, x in s.w[i].items():
                out[b] = out.get(b, 0) + x * k
        side = s.only[-1] if s.only and s.only.startswith("leg") else None
        return top4(s.own_leg(p if not side else (1 if side == "L" else -1, 0, p[2]), {b: x / tot for b, x in out.items()}))

    def tucked(s, near, cover):
        """Weights for a shirt under a waistcoat: what is covered goes with the ribs, like the waistcoat, and the sleeve with the arm."""
        def w(p):
            k = smooth(.034, .018, cover.find_nearest(Vector(p))[3] or 0)
            if k <= 0:
                return near(p)
            a, r = near(p), s.weight_on("trunk", p)
            return top4({b: a.get(b, 0) * (1 - k) + r.get(b, 0) * k for b in {*a, *r}})
        return w

    def weight_on(s, part, p):
        s.only = part
        out = s.weight_at(p)
        s.only = None
        if part == "trunk":                      # below the armpit the ribs don't care what the arms do
            z = s.J["shoulder_L"].z
            k = 1 - smooth(z - .030 * s.h, z - .075 * s.h, p[2])
            rest = {b: x * (k if b.startswith(("UpperArm", "LowerArm")) else 1) for b, x in out.items()}
            if sum(rest.values()) > .05:
                out = top4(rest)
        return out

    def own_finger(s, i, d):
        """Fingers lie close together, but none of them moves its neighbour."""
        mine = [f for f, sets in DIGITS.items() if s.vsets[i] & set(sets)] + (["Thumb"] if s.vsets[i] & THUMB else [])
        if not mine:
            return d
        out = {b: x for b, x in d.items() if b[:-3] not in (*DIGITS, "Thumb") or b[:-3] in mine}
        t = sum(out.values())
        return {b: x / t for b, x in out.items()} if t else d

    def own_leg(s, p, d):
        """What hangs on the left leg goes with the left leg, however close the right one is."""
        k = smooth(s.crotch, s.crotch - .05 * s.h, p[2])
        if k <= 0 or abs(p[0]) < .001:
            return d
        wrong, right = ("_R", "_L") if p[0] > 0 else ("_L", "_R")
        out = {}
        for b, x in d.items():
            if b.endswith(wrong) and b[:-2] in ("UpperLeg", "LowerLeg", "Foot", "Toes"):
                out[b[:-2] + right] = out.get(b[:-2] + right, 0) + x * k
                out[b] = out.get(b, 0) + x * (1 - k)
            else:
                out[b] = out.get(b, 0) + x
        return out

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
