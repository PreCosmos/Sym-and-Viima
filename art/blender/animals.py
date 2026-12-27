"""The animals of the valley: eleven individuals and one committee.

A Beast collects soft shapes, each tagged with the bone that carries it, and the
joints of its legs. Clips are functions of time. Feet are told where to be and
the legs follow (inverse kinematics), so nobody skates.

Directions: nose towards -Y, left side +X, up +Z.
"""
import json

from sdf import *

RAD = math.radians
FPS = 24


class Beast:
    def __init__(s, name, voxel, k, joint=.02):
        s.name, s.s, s.mb, s.joint = name, Soft(voxel, k), MB("Body"), joint
        s.bones, s.legs, s.after, s.clips = [], {}, [], {}
        s.speed = {}

    # ------------------------------------------------------------- skeleton
    def bone(s, name, parent, a, b):
        s.bones.append((name, parent, Vector(a), Vector(b)))

    def pair(s, name, parent, a, b):
        for n, m in (("_L", 1), ("_R", -1)):
            p = parent + n if parent + n in [q[0] for q in s.bones] else parent
            s.bone(name + n, p, (a[0] * m, a[1], a[2]), (b[0] * m, b[1], b[2]))

    def trunk(s, mid, chest, neck, head, nose, tail=()):
        s.bone("Root", None, (0, 0, 0), (0, 0, .1))
        s.bone("Body", "Root", mid, (mid[0], mid[1], mid[2] + .06))
        s.bone("Hips", "Body", mid, tail[0] if tail else (0, mid[1] * 2 - chest[1], mid[2]))
        s.bone("Chest", "Body", mid, chest)
        s.bone("Neck", "Chest", neck, head)
        s.bone("Head", "Neck", head, nose)
        for i in range(len(tail) - 1):
            s.bone(f"Tail{i + 1}", f"Tail{i}" if i else "Hips", tail[i], tail[i + 1])

    def leg(s, key, pts, radii, cols, k=None, paw=None, bend=None):
        """Three bones from the body to the toes, on both sides."""
        for n, m in (("_L", 1), ("_R", -1)):
            q = [Vector((p[0] * m, p[1], p[2])) for p in pts]
            parent = "Chest" if key == "F" else "Hips"
            for i, b in enumerate(("Up", "Lo", "Ft")):
                s.bone(key + b + n, parent, q[i], q[i + 1])
                parent = key + b + n
                s.s.limb([q[i], q[i + 1]], radii[i], cols[i], bone=key + b + n, k=k)
            if paw:
                c, r, col = paw
                s.s.egg(q[3] + Vector(c), r, col, bone=key + "Ft" + n, k=k)
        a, b, c, d = (Vector(p) for p in pts)
        mid = a.lerp(c, .5)
        pole = Vector(bend) if bend else Vector((0, b.y - mid.y, b.z - mid.z))
        s.legs[key] = (a, b, c, d, pole.normalized())

    def on(s, c, d):
        """Where a ray from inside the body leaves its skin."""
        c, d = v3(c), v3(Vector(d).normalized())
        t = np.linspace(0, .6, 1200, dtype=np.float32)
        e = s.s.dist(c + t[:, None] * d)
        i = int(np.max(np.nonzero(e < 0)[0]))
        p = c + d * t[i]
        return Vector([float(x) for x in p]), Vector([float(x) for x in s.s.grad(p[None])[0]])

    def eyes(s, c, d, r, iris="#7a4a28", tall=1.12, out=.18, face=.35, lid=None, white=None):
        """Big, dark and wet. They close by getting flat, so each has its own bone."""
        def put():
            for n, m in (("_L", 1), ("_R", -1)):
                p, nn = s.on(c, (d[0] * m, d[1], d[2]))
                f = nn.lerp(Vector((0, -1, 0)), face).normalized()
                up = (Z - f * f.z).normalized()
                sd = f.cross(up) * -1
                at = p + f * r * out
                s.bone("Eye" + n, "Head", at, at + f * r * 2)
                w = {"Eye" + n: 1}

                def dome(k, x, z, col, depth=.42, seg=18):
                    o = at + (sd * x + up * z) * r + f * r * .02
                    M = Matrix((sd, f, up)).transposed()
                    dark, warm = rgb(col[0]), shade(col[1], 1.22)
                    s.mb.ball(o, r * k, lambda q, i, j: mix(warm, dark, smooth(-.70, .55, (q - o).dot(up) / (r * k))), seg, 9, mat="eye", w=w,
                              fn=lambda u, k=k: M @ Vector((u.x * r * k, u.y * r * depth * (k * .6 + .4), u.z * r * k * tall)))
                if white:
                    dome(1.22, 0, 0, (white, white), .30)
                dome(1.0, 0, 0, ("#1c1114", iris))
                dome(.60, 0, .06, ("#08060a", "#1a1012"), .66)
                for k, x, z in ((.30, -.34 * 1, .42), (.14, .36, -.40)):
                    o = at + (sd * x + up * z * tall) * r + f * r * .40
                    s.mb.ball(o, (r * k,) * 3, "#ffffff", 10, 7, mat="eye", w=w)
        s.after.append(put)

    def whiskers(s, pts, L, col="#fff6e4", w=.0011):
        def put():
            for (x, y, z), (dx, dy, dz) in pts:
                for m in (1, -1):
                    a = Vector((x * m, y, z))
                    b = a + Vector((dx * m, dy, dz)).normalized() * L
                    s.mb.tube([a, a.lerp(b, .5) + Vector((0, 0, L * .06)), b], [w, w * .8, w * .2], col, 4, 5, "eye", ws={"Head": 1})
        s.after.append(put)

    # -------------------------------------------------------------- finishing
    def finish(s, calm=2, reach=None):
        s.s.build(s.mb, "fur", bone_sharp=s.joint)
        for fn in s.after:
            fn()
        size = max((max(p[i] for p in s.mb.v) - min(p[i] for p in s.mb.v)) for i in range(3))
        bake_ao([s.mb], reach=reach or size * .14, rays=24, key_mix=.35, calm={"Body": calm})
        arm = bpy.data.armatures.new("Rig")
        rig = bpy.data.objects.new("Rig", arm)
        bpy.context.scene.collection.objects.link(rig)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, parent, a, b in s.bones:
            e = arm.edit_bones.new(name)
            e.head, e.tail = a, b
            e.align_roll(Z if abs((b - a).normalized().z) < .8 else -Y)
            if parent:
                e.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        ob = s.mb.build()
        ob.parent = rig
        ob.modifiers.new("Armature", "ARMATURE").object = rig
        s.animate(rig)
        export(s.name, [rig, ob], anims=True, sub="animals", save_blend=True)
        top = max(p.z for p in s.mb.v)
        info = {"size": [round(size, 3), round(top, 3)], "walk": round(s.speed.get("walk", 0), 3), "run": round(s.speed.get("run", 0), 3),
                "back": round(s.back, 3) if hasattr(s, "back") else round(top * .7, 3)}
        os.makedirs(os.path.join(MODELS, "animals"), exist_ok=True)
        with open(os.path.join(MODELS, "animals", s.name + ".json"), "w", newline="\n") as f:
            json.dump(info, f)

    def solve(s, pose):
        """Pose in degrees and places -> local rotation of every bone."""
        rest = {b: (p, a) for b, p, a, _ in s.bones}
        D, X, Q = {}, {}, {}
        for b, p, a, tail in s.bones:
            if p is None:
                D[b], X[b] = Matrix.Identity(3), a
                continue
            if b[0] in "FB" and b[1:3] in ("Up", "Lo", "Ft"):
                continue                        # legs come last, by where the toes are
            X[b] = X[p] + D[p] @ (a - rest[p][1])
            if b == "Body":
                X[b] = X[b] + Vector(pose.get("loc", (0, 0, 0)))
            r = pose.get(b)
            Q[b] = turn(*r) if r else Matrix.Identity(3)
            D[b] = D[p] @ Q[b]
        for key, (a, b, c, d, pole) in s.legs.items():
            for n, m in (("_L", 1), ("_R", -1)):
                mir = lambda v: Vector((v[0] * m, v[1], v[2]))
                par = "Chest" if key == "F" else "Hips"
                P0 = X[par] + D[par] @ (mir(a) - rest[par][1])
                g = pose.get("toe" + key + n) or pose.get("toe" + key)
                if g is None:
                    g = (0, 0, 0, 0)
                hang = pose.get("hang" + key + n, pose.get("hang" + key))
                if hang:                        # paws in the air move with the body
                    T = P0 + D[par] @ (mir(d) - mir(a) + Vector((hang[0] * m, hang[1], hang[2])))
                    F = D[par] @ turn(hang[3], 0, 0)
                else:
                    T = mir(d) + Vector((g[0] * m, g[1], g[2]))
                    F = turn(g[3], 0, (g[4] if len(g) > 4 else 0) * m)
                A = T + F @ (mir(c) - mir(d))
                l1, l2 = (b - a).length, (c - b).length
                v = A - P0
                L = max(abs(l1 - l2) + 1e-4, min(v.length, (l1 + l2) * .9995))
                v.normalize()
                pl = D[par] @ mir(pole)
                pl = (pl - v * pl.dot(v))
                pl = pl.normalized() if pl.length > 1e-5 else Vector((0, 1, 0))
                ca = max(-1, min(1, (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)))
                K = P0 + v * (l1 * ca) + pl * (l1 * math.sqrt(1 - ca * ca))
                A = P0 + v * L
                D1 = aimed(mir(b) - mir(a), K - P0, D[par])
                D2 = aimed(mir(c) - mir(b), A - K, D1)
                D3 = F
                for nm, M, pm in ((key + "Up" + n, D1, D[par]), (key + "Lo" + n, D2, D1), (key + "Ft" + n, D3, D2)):
                    D[nm] = M
                    Q[nm] = pm.transposed() @ M
                X[key + "Lo" + n], X[key + "Ft" + n] = K, A
        return Q

    def animate(s, rig):
        rig.animation_data_create()
        R = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
        for pb in rig.pose.bones:
            pb.rotation_mode = "QUATERNION"
        for name, (frames, fn) in s.clips.items():
            loop = name.endswith("_loop")
            rows, places, scales = {}, [], {}
            for f in range(frames + 1):
                pose = trailing(fn, f % frames if loop else f, frames, loop)
                for b, B in s.solve(pose).items():
                    q = (R[b].transposed() @ B @ R[b]).to_quaternion()
                    r = rows.setdefault(b, [])
                    if r and r[-1].dot(q) < 0:
                        q.negate()
                    r.append(q)
                places.append(R["Body"].transposed() @ Vector(pose.get("loc", (0, 0, 0))))
                shut = pose.get("shut", 0)
                for b in ("Eye_L", "Eye_R"):
                    if b in R:
                        scales.setdefault(b, []).append((1, 1, lerp(1, .10, shut)))
                for b, v in pose.get("size", {}).items():
                    scales.setdefault(b, []).append(v if isinstance(v, tuple) else (v, v, v))
            act = bpy.data.actions.new(name)
            act.use_fake_user = True
            slot = act.slots.new(id_type="OBJECT", name="Rig")
            bag = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)

            def write(path, i, ys, group):
                fc = bag.fcurves.new(path, index=i, group_name=group)
                fc.keyframe_points.add(len(ys))
                fc.keyframe_points.foreach_set("co", [x for f, y in enumerate(ys) for x in (f, y)])
                fc.keyframe_points.foreach_set("interpolation", [1] * len(ys))
                fc.update()
            for b, r in rows.items():
                for i in range(4):
                    write(f'pose.bones["{b}"].rotation_quaternion', i, [q[i] for q in r], b)
            for i in range(3):
                write('pose.bones["Body"].location', i, [p[i] for p in places], "Body")
            for b, r in scales.items():
                if any(abs(x - 1) > .001 for v in r for x in v):
                    for i in range(3):
                        write(f'pose.bones["{b}"].scale', i, [v[i] for v in r], b)
            rig.animation_data.action = act
            rig.animation_data.action_slot = slot
        first = bpy.data.actions["idle_loop"]
        rig.animation_data.action, rig.animation_data.action_slot = first, first.slots[0]


def turn(lean=0, side=0, yaw=0):
    """lean + tips the nose down, side + rolls to the left, yaw + turns left."""
    return Matrix.Rotation(RAD(yaw), 3, "Z") @ Matrix.Rotation(RAD(lean), 3, "X") @ Matrix.Rotation(RAD(side), 3, "Y")


def aimed(a, b, base):
    """The base rotation, plus the smallest extra turn that points a along b."""
    q = (base @ a).normalized().rotation_difference(Vector(b).normalized())
    return q.to_matrix() @ base


# ===================================================================== movement
def late(bone):
    """How many frames a part of the body comes after the rest of it: whatever hangs, drags."""
    if bone.startswith("Tail"):
        return 1.6 * int("".join(c for c in bone if c.isdigit()) or 1)
    return {"Neck": .5, "Head": 1.1, "Ear_L": 1.8, "Ear_R": 1.8, "Ear2_L": 3.4, "Ear2_R": 3.4, "Wing2_L": 1.3, "Wing2_R": 1.3}.get(bone, 0)


def trailing(fn, f, frames, loop):
    """The pose at frame f, in which ears, tails and heads are still where they were a moment ago."""
    now, then = fn(f / frames), {}
    for b in list(now):
        back = min(late(b), frames * .16)
        if back and isinstance(now[b], tuple):
            when = f - back
            when = when % frames if loop else max(0, when)
            if when not in then:
                then[when] = fn(when / frames)
            now[b] = then[when].get(b, now[b])
    return now


def pulse(t, at, w=.04):
    d = (t - at + .5) % 1 - .5
    return math.exp(-(d / w) ** 2)


def hold(t, *keys):
    """Values that rest, then move on: hold(t, (0, a), (.4, b), ...). They gather themselves first and swing a little past."""
    keys = list(keys) + [(keys[0][0] + 1, keys[0][1])]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if a <= t < b:
            from_ = b - min(.10, (b - a) * .8)
            u = min(1, max(0, (t - from_) / (b - from_)))
            return lerp(x, y, smooth(0, 1, u) + 1.3 * u ** 3 * (1 - u) - .7 * u * (1 - u) ** 3)
    return keys[0][1]


def gait(u, duty, stride, lift, bend=30.0, land=-8.0):
    """One foot: how far back, how high, and how much the toes trail."""
    u %= 1
    if u < duty:
        k = u / duty
        return lerp(-.5, .5, k) * stride, 0.0, bend * .45 * smooth(.72, 1, k)
    k = (u - duty) / (1 - duty)
    return lerp(.5, -.5, smooth(0, 1, k)) * stride, math.sin(math.pi * k ** .8) * lift, lerp(bend * .45, bend, smooth(0, .35, k)) * (1 - smooth(.35, .85, k)) + land * smooth(.6, .95, k)


def sway(t, n=1, ph=0.0):
    return math.sin(TAU * (t * n + ph))


def quad(b, *, walk, run, h, trot=False, ears=8, tail=(6, 14), nod=3, look=26, graze=(20, 55, 30), rest=None, sit=None, wag=20, lift=None, hop=False, neck_up=0):
    """The usual four-legged repertoire. walk and run are (stride, seconds per cycle)."""
    lift = lift or h * .16
    tails = [q[0] for q in b.bones if q[0].startswith("Tail")]
    two = any(q[0] == "Ear2_L" for q in b.bones)

    def rig_tail(p, yaw=0.0, up=0.0, roll=0.0):
        for i, n in enumerate(tails):
            p[n] = (up / len(tails) + (0 if i else 0), roll, yaw / len(tails) * (1 + i * .5))
        return p

    def rig_ears(p, l=(0, 0), r=(0, 0)):
        p["Ear_L"], p["Ear_R"] = (l[0], l[1], 0), (r[0], r[1], 0)
        if two:
            p["Ear2_L"], p["Ear2_R"] = (l[0] * .8, l[1] * .4, 0), (r[0] * .8, r[1] * .4, 0)
        return p

    def idle(t):
        br = sway(t, 3)
        yaw = hold(t, (0, 0), (.16, look), (.42, look * .9), (.55, -look * .8), (.80, 0))
        p = {"loc": (0, 0, br * h * .004), "Chest": (br * .8, 0, 0), "Neck": (br * -.8 + neck_up, 0, yaw * .4), "Head": (hold(t, (0, 0), (.30, -4), (.62, 6), (.80, 0)), yaw * .16, yaw * .6)}
        f = pulse(t, .28, .015) + pulse(t, .33, .015)
        g = pulse(t, .70, .015)
        rig_ears(p, (f * -ears * 2, f * -ears * 1.5), (g * -ears * 2, g * ears * 1.5))
        rig_tail(p, yaw=sway(t, 2) * tail[1], up=br * 1.5)
        # The weight goes from one side to the other, and one foot is put down again where it stands better.
        side = hold(t, (0, 1), (.36, -1), (.78, 1))
        p["loc"] = (side * h * .014, 0, br * h * .004 - h * .004)
        p["Hips"], p["Body"] = (0, side * 2.6, side * -1.4), (0, side * .8, 0)
        for k, at in (("F_L", .315), ("B_R", .74)):
            up_ = pulse(t, at, .022)
            p["toe" + k] = (0, 0, up_ * lift * .55, up_ * 16)
        p["shut"] = max(pulse(t, .13, .012), pulse(t, .56, .012), pulse(t, .60, .012))
        return p
    b.clips["idle_loop"] = (120, idle)

    S, T = walk
    duty = .64
    b.speed["walk"] = S / duty / T

    def walking(t):
        p = {"loc": (sway(t) * h * .012, 0, sway(t, 2, .10) * h * .010), "Body": (sway(t, 2) * .8, sway(t, 1, .05) * 1.6, 0), "Hips": (0, sway(t) * 2.0, sway(t, 1, .25) * 3.0), "Chest": (0, sway(t, 1, .5) * 2.0, sway(t, 1, .25) * -2.5),
             "Neck": (sway(t, 2, .2) * nod + neck_up, 0, 0), "Head": (sway(t, 2, .30) * -nod * .8, 0, sway(t, 1, .1) * 2)}
        for k, ph in (("B_L", 0), ("F_L", .25), ("B_R", .5), ("F_R", .75)):
            y, z, a = gait(t - ph, duty, S, lift, 34 if k[0] == "F" else 26)
            p["toe" + k] = (0, y, z, a)
        rig_ears(p, (sway(t, 2) * 3, 0), (sway(t, 2, .1) * 3, 0))
        return rig_tail(p, yaw=sway(t, 1, .2) * tail[1] * .8, up=tail[0])
    b.clips["walk_loop"] = (round(T * FPS), walking)

    S2, T2 = run
    air = .40 if not trot else .46
    b.speed["run"] = S2 / air / T2

    def running(t):
        if trot:
            order = (("B_L", 0), ("F_R", .02), ("B_R", .5), ("F_L", .52))
            p = {"loc": (0, 0, sway(t, 2, .05) * h * .035 + h * .01), "Body": (sway(t, 2, .2) * 1.2, 0, 0), "Neck": (sway(t, 2, .3) * nod + 6, 0, 0), "Head": (sway(t, 2, .4) * -nod - 5, 0, 0)}
        else:
            order = (("B_L", 0), ("B_R", .07), ("F_L", .46), ("F_R", .55))
            a = 9 if not hop else 14
            p = {"loc": (0, 0, sway(t, 2, -.10) * h * .05 + h * .06), "Body": (sway(t, 1, .02) * a * -1, 0, 0), "Chest": (sway(t, 1, .30) * a * .8, 0, 0), "Hips": (sway(t, 1, .30) * a * -1.1, 0, 0),
                 "Neck": (sway(t, 1, .1) * a * .6 + 8, 0, 0), "Head": (sway(t, 1, .1) * a * .5 - 6, 0, 0)}
        for k, ph in order:
            y, z, a = gait(t - ph, air, S2, lift * 1.9, 52 if k[0] == "F" else 44, -14)
            p["toe" + k] = (0, y, z, a)
        rig_ears(p, (24 + sway(t, 1) * 8, 0), (24 + sway(t, 1, .1) * 8, 0))
        return rig_tail(p, yaw=sway(t) * 5, up=tail[0] * 1.6 + sway(t, 1, .4) * 9)
    b.clips["run_loop"] = (round(T2 * FPS), running)

    def eating(t):
        ch = sway(t, 8)
        g = graze
        p = {"Body": (g[3] if len(g) > 3 else 0, 0, 0), "loc": (0, 0, -h * (g[4] if len(g) > 4 else .04)), "Neck": (g[1] + ch * 1.2 + sway(t) * 2, 0, sway(t) * 5), "Head": (g[2] + ch * 3.0, 0, sway(t, 1, .2) * 5), "Chest": (g[0], 0, 0)}
        rig_ears(p, (pulse(t, .4, .02) * -20, 0), (pulse(t, .75, .02) * -20, 0))
        p["shut"] = pulse(t, .5, .02)
        return rig_tail(p, yaw=sway(t, 2) * tail[1])
    b.clips["eat_loop"] = (72, eating)

    r = dict(drop=.62, F=(0, .06, 0, 60), B=(.02, -.10, 0, 20), neck=(26, 0, 20), head=(22, 0, 12), body=(0, 6, 0))
    r.update(rest or {})

    def sleeping(t):
        br = sway(t)
        p = {"loc": (0, 0, -h * r["drop"] + br * h * .006), "Body": r["body"], "Chest": (br * 1.0, 0, 0), "Neck": (r["neck"][0] + br * -.8, r["neck"][1], r["neck"][2]), "Head": r["head"], "shut": 1,
             "toeF": r["F"], "toeB": r["B"]}
        rig_ears(p, (16, 10), (16 + pulse(t, .7, .03) * -22, -10))
        return rig_tail(p, yaw=r.get("tail", 70), up=r.get("tail_up", 0))
    b.clips["sleep_loop"] = (96, sleeping)

    def happy(t):
        a = abs(math.sin(math.pi * 2 * t)) * smooth(0, .06, t) * smooth(1, .94, t)
        s_ = math.sin(math.pi * 4 * t) * smooth(1, .8, t)
        p = {"loc": (0, 0, a * h * .30 - h * .05 * pulse(t, .5, .05)), "Body": (s_ * -7, 0, 0), "Neck": (-8 * a, 0, 0), "Head": (-6 * a, 14 * math.sin(math.pi * 2 * t), 0), "shut": smooth(.05, .15, t) * smooth(.95, .85, t)}
        for k in ("B_L", "B_R", "F_L", "F_R"):
            p["toe" + k] = (0, 0, max(0, a * h * .30 - h * .03), a * 26)
        rig_ears(p, (-14 * a, 0), (-14 * a, 0))
        return rig_tail(p, yaw=math.sin(t * TAU * 5) * wag, up=-20 * smooth(0, .1, t) * smooth(1, .9, t))
    b.clips["happy"] = (36, happy)

    def petted(t):
        k = sway(t)
        p = {"loc": (0, 0, -h * .015), "Chest": (-2, 0, 0), "Neck": (-6 + k * 2 + neck_up, k * 5, 8), "Head": (-10 + k * 3, 14 + k * 7, 5), "shut": 1}
        rig_ears(p, (20, 6), (20, -6))
        return rig_tail(p, yaw=sway(t, 3) * wag, up=-12)
    b.clips["pet_loop"] = (48, petted)

    if sit:
        q = dict(lean=-46, drop=.30, B=(.01, -.05, 0, 0), F=None, hang=None, neck=(24, 0, 0), head=(18, 0, 0), chest=(-4, 0, 0), hips=(0, 0, 0), y=0.0, tail=40, tail_up=20)
        q.update(sit)

        def sitting(t):
            br = sway(t, 3)
            yaw = hold(t, (0, 0), (.2, look), (.45, look), (.55, -look), (.85, 0))
            p = {"loc": (0, h * q["y"], -h * q["drop"] + br * h * .004), "Body": (q["lean"], 0, 0), "Chest": q["chest"], "Hips": q["hips"], "Neck": (q["neck"][0] + br * .8, 0, yaw * .35), "Head": (q["head"][0], 0, yaw * .6), "toeB": q["B"],
                 "shut": max(pulse(t, .18, .012), pulse(t, .7, .012))}
            if q["hang"]:
                p["hangF"] = q["hang"]
            elif q["F"]:
                p["toeF"] = q["F"]
            rig_ears(p, (pulse(t, .3, .015) * -18, 0), (pulse(t, .62, .015) * -18, 0))
            return rig_tail(p, yaw=q["tail"] + sway(t, 1) * tail[1] * .5, up=q["tail_up"])
        b.clips["sit_loop"] = (120, sitting)


# ====================================================================== species
def pear():
    """A young stag who has never paid for anything."""
    b = Beast("pear", .0105, .055, joint=.045)
    s = b.s
    fur, belly, dark, horn = "#b87748", "#f1ddc0", "#54362c", "#d9bd92"
    b.trunk((0, .04, .90), (0, -.30, .93), (0, -.36, 1.00), (0, -.53, 1.31), (0, -.80, 1.24), [(0, .46, .95), (0, .55, .90), (0, .60, .80)])
    s.limb([(0, .36, .90), (0, .16, .87)], [.165, .172], fur, "Hips")
    s.limb([(0, .16, .87), (0, -.08, .87)], [.172, .176], fur, "Body")
    s.limb([(0, -.08, .87), (0, -.30, .92)], [.178, .165], fur, "Chest")
    s.limb([(0, -.30, .94), (0, -.40, 1.06), (0, -.49, 1.20), (0, -.53, 1.31)], [.140, .100, .078, .072], fur, "Neck")
    s.egg((0, -.565, 1.345), (.092, .112, .088), fur, "Head", k=.04)
    s.limb([(0, -.62, 1.325), (0, -.76, 1.270)], [.066, .040], belly, "Head", k=.035)
    s.egg((0, -.798, 1.283), (.027, .018, .019), "#2c2022", "Head", k=.004)
    b.pair("Ear", "Head", (.060, -.520, 1.400), (.215, -.480, 1.485))
    s.both("limb", [(.060, -.515, 1.395), (.145, -.490, 1.455), (.225, -.470, 1.500)], [.026, .046, .006], fur, bone="Ear_L", k=.02, squash=((-.25, -1, .35), .34))
    s.both("limb", [(.085, -.534, 1.408), (.150, -.512, 1.452), (.200, -.496, 1.480)], [.010, .024, .004], "#f0c4ac", bone="Ear_L", k=.004, squash=((-.25, -1, .35), .40))
    for m in (1, -1):
        s.limb([(.040 * m, -.520, 1.415), (.062 * m, -.490, 1.500), (.100 * m, -.500, 1.590), (.094 * m, -.530, 1.665)], [.018, .0145, .0115, .004], horn, "Head", k=.012)
        s.limb([(.066 * m, -.494, 1.510), (.070 * m, -.565, 1.575)], [.0115, .003], horn, "Head", k=.010)
        s.limb([(.098 * m, -.500, 1.580), (.150 * m, -.505, 1.640)], [.0100, .003], horn, "Head", k=.010)
    b.leg("F", [(.092, -.27, .84), (.100, -.215, .60), (.098, -.268, .335), (.098, -.285, .0)], [[.088, .052], [.047, .030], [.029, .024]], [fur, fur, dark], k=.035, paw=((0, -.012, .030), (.027, .036, .032), "#33262a"))
    b.leg("B", [(.090, .31, .84), (.112, .200, .600), (.104, .385, .365), (.104, .340, .0)], [[.118, .062], [.054, .031], [.030, .025]], [fur, fur, dark], k=.04, paw=((0, -.012, .030), (.027, .036, .032), "#33262a"))
    s.limb([(0, .46, .95), (0, .54, .90), (0, .585, .800)], [.034, .046, .010], belly, "Tail1", k=.02)
    s.limb([(0, .47, .975), (0, .555, .925)], [.026, .024], fur, "Tail1", k=.012)
    rng = np.random.default_rng(3)
    dots = [(m * (.07 + .075 * (i % 3) / 2), .40 - i * .055 + rng.uniform(-.012, .012), 1.045 - .10 * (i % 3) / 2 - .02 * (i % 2)) for m in (1, -1) for i in range(13)]
    dots = [tuple(b.on((0, y, .88), (x, 0, z - .88))[0]) for x, y, z in dots]

    def coat(P, N, C):
        C = blend(C, "#96593a", .55 * ramp(N[:, 2], .55, .95) * (P[:, 2] > .7))
        C = blend(C, belly, ramp(N[:, 2], -.35, -.75) * (P[:, 2] > .60) * (P[:, 1] > -.5))
        C = blend(C, belly, ramp(N[:, 1], -.35, -.80) * ramp(P[:, 2], .84, .94) * ramp(P[:, 2], 1.22, 1.05) * (np.abs(P[:, 0]) < .075))
        C = blend(C, "#fff4de", .95 * spots(P, dots, .0165, .35))
        # the mark that gave him his name: a small white pear between the eyes
        x, z = P[:, 0], P[:, 2]
        front = (N[:, 1] < -.05) & (P[:, 1] < -.55) & (z > 1.34)
        d = np.minimum(np.hypot(x / .021, (z - 1.374) / .022), np.hypot(x / .0135, (z - 1.402) / .021))
        C = blend(C, "#fff8ea", front * ramp(d, 1.12, .92))
        return blend(C, dark, .8 * ramp(P[:, 2], .30, .12) * (np.abs(P[:, 0]) > .04))
    s.paint.append(coat)
    b.eyes((0, -.575, 1.350), (.86, -.62, .10), .0290, "#8a5428", face=.18)
    b.back = 1.06
    quad(b, walk=(.60, 1.05), run=(1.25, .62), h=.90, trot=False, ears=11, tail=(0, 10), nod=4, look=34, graze=(16, 80, -38, 10, .10), wag=30, lift=.17,
         rest=dict(drop=.70, F=(0, .16, .02, 84), B=(.05, -.16, .02, 78), neck=(16, 0, 46), head=(30, 0, 34), body=(0, 7, 0), tail=10))

    def nibble(t):
        c = sway(t, 5)
        p = {"loc": (0, -.05, -.01), "Chest": (8, 0, 0), "Neck": (46 + sway(t) * 2 + c * .8, 0, sway(t, 1, .3) * 3), "Head": (-20 + c * 3.2, 0, 0), "toeF_L": (0, -.10, 0, 0), "toeB_R": (0, .06, 0, 0)}
        p["Ear_L"], p["Ear_R"] = (pulse(t, .35, .02) * -22, 0, 0), (pulse(t, .72, .02) * -22, 0, 0)
        p["Tail1"] = (0, 0, sway(t, 4) * 14)
        p["shut"] = .35 + .65 * pulse(t, .5, .05)
        return p
    b.clips["nibble_loop"] = (72, nibble)
    b.finish()


def maybe():
    """A fox. Possibly."""
    b = Beast("maybe", .0068, .034, joint=.026)
    s = b.s
    fur, cream, sock = "#e2752f", "#fff2dc", "#4a2c2a"
    b.trunk((0, .02, .345), (0, -.18, .36), (0, -.20, .400), (0, -.275, .520), (0, -.44, .490), [(0, .24, .365), (0, .37, .340), (0, .53, .330), (0, .70, .400)])
    s.limb([(0, .175, .345), (0, .06, .335)], [.092, .088], fur, "Hips")
    s.limb([(0, .06, .335), (0, -.06, .335)], [.088, .092], fur, "Body")
    s.limb([(0, -.06, .335), (0, -.185, .355)], [.095, .096], fur, "Chest")
    s.limb([(0, -.175, .375), (0, -.225, .450), (0, -.265, .515)], [.088, .076, .072], fur, "Neck")
    s.egg((0, -.290, .545), (.108, .098, .092), fur, "Head", k=.03)
    s.both("egg", (.064, -.315, .515), (.052, .046, .042), cream, bone="Head", k=.02)
    s.both("limb", [(.090, -.300, .520), (.138, -.268, .488)], [.032, .003], cream, bone="Head", k=.02)
    s.both("limb", [(.080, -.300, .498), (.112, -.262, .452)], [.028, .003], cream, bone="Head", k=.02)
    s.limb([(0, -.350, .520), (0, -.425, .500)], [.047, .024], cream, "Head", k=.025)
    s.limb([(0, -.345, .543), (0, -.425, .515)], [.034, .016], fur, "Head", k=.012)
    s.egg((0, -.447, .515), (.0145, .0115, .0115), "#241a1e", "Head", k=.003)
    b.pair("Ear", "Head", (.062, -.272, .610), (.106, -.250, .745))
    s.both("limb", [(.058, -.270, .598), (.082, -.260, .665), (.110, -.248, .748)], [.044, .036, .003], sock, bone="Ear_L", k=.014, squash=((.2, -1, .1), .36))
    s.both("limb", [(.060, -.288, .604), (.080, -.281, .662), (.102, -.270, .715)], [.030, .023, .003], cream, bone="Ear_L", k=.003, squash=((.2, -1, .1), .40))
    for x, z, L in ((0, .400, .085), (.040, .405, .075), (-.040, .405, .075), (.020, .370, .075), (-.020, .370, .075)):
        s.limb([(x, -.245, z), (x * 1.2, -.262, z - L * .6), (x * 1.1, -.250, z - L)], [.036, .024, .003], cream, "Chest", k=.022)
    b.leg("F", [(.055, -.165, .330), (.060, -.135, .220), (.058, -.162, .105), (.058, -.178, .0)], [[.050, .031], [.028, .021], [.021, .020]], [fur, sock, sock], k=.02, paw=((0, -.018, .020), (.026, .037, .021), sock))
    b.leg("B", [(.055, .150, .330), (.066, .085, .220), (.062, .175, .115), (.062, .145, .0)], [[.068, .040], [.034, .021], [.021, .020]], [fur, fur, sock], k=.022, paw=((0, -.018, .020), (.026, .038, .021), sock))
    tl = [(0, .24, .365), (0, .37, .340), (0, .53, .330), (0, .70, .400)]
    s.limb(tl[0:2], [.034, .070], fur, "Tail1", k=.03)
    s.limb(tl[1:3], [.072, .092], fur, "Tail2", k=.03)
    s.limb([tl[2], (0, .62, .355), tl[3], (0, .745, .440)], [.092, .080, .040, .003], cream, "Tail3", k=.03)
    for a in range(5):
        an = TAU * a / 5
        s.limb([(math.sin(an) * .05, .55, .340 + math.cos(an) * .05), (math.sin(an) * .085, .635, .365 + math.cos(an) * .070)], [.040, .003], fur, "Tail3", k=.018)

    def coat(P, N, C):
        body = (P[:, 1] > -.24) & (P[:, 1] < .30)
        C = blend(C, "#bf5522", .5 * ramp(N[:, 2], .5, .95) * body)
        C = blend(C, cream, ramp(N[:, 2], -.35, -.75) * body * (P[:, 2] > .2))
        C = blend(C, sock, ramp(P[:, 2], .215, .165) * (P[:, 1] > .05) * (P[:, 1] < .24))
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = blend(C, "#fff9ee", spots(P, [(.046, -.374, .596), (-.046, -.374, .596)], .0125, .4) * (y < -.33))
        return C
    s.paint.append(coat)
    b.eyes((0, -.295, .540), (.56, -.83, .11), .0200, "#d08a2a", tall=1.18, face=.42)
    b.whiskers([((.026, -.425, .497), (1, -.1, .12)), ((.026, -.422, .492), (1, 0, -.12))], .085)
    b.back = .44
    quad(b, walk=(.34, .72), run=(.80, .44), h=.345, ears=14, tail=(6, 16), nod=3, look=36, graze=(14, 64, -24, 14, .16), wag=60, lift=.055,
         rest=dict(drop=.72, F=(.01, -.10, .012, 0), B=(.05, -.09, .012, 0), neck=(34, 0, 26), head=(12, 0, 22), body=(0, 5, 0), tail=150),
         sit=dict(lean=-42, drop=.27, y=.06, B=(.02, -.07, 0, 0), F=(0, .045, 0, 0), neck=(22, 0, 0), head=(20, 0, 0), tail=95, tail_up=58))
    b.finish()


def uncle():
    """A badger with opinions about paths."""
    b = Beast("uncle", .0085, .045, joint=.032)
    s = b.s
    grey, black, white = "#8f8b92", "#33303a", "#f6f1e6"
    b.trunk((0, .03, .250), (0, -.20, .255), (0, -.235, .285), (0, -.315, .350), (0, -.52, .300), [(0, .335, .270), (0, .42, .250), (0, .49, .215)])
    s.limb([(0, .235, .240), (0, .08, .245)], [.150, .160], grey, "Hips")
    s.limb([(0, .08, .245), (0, -.06, .245)], [.160, .158], grey, "Body")
    s.limb([(0, -.06, .245), (0, -.215, .260)], [.156, .138], grey, "Chest")
    s.limb([(0, -.215, .270), (0, -.310, .335)], [.128, .110], grey, "Neck")
    s.egg((0, -.340, .360), (.116, .108, .096), white, "Head", k=.035)
    s.both("egg", (.070, -.355, .325), (.055, .055, .044), white, bone="Head", k=.025)
    s.limb([(0, -.410, .338), (0, -.515, .305)], [.066, .036], white, "Head", k=.03)
    s.egg((0, -.550, .316), (.026, .019, .018), "#241c22", "Head", k=.004)
    b.pair("Ear", "Head", (.088, -.300, .425), (.122, -.285, .465))
    s.both("egg", (.098, -.298, .432), (.032, .016, .030), black, bone="Ear_L", k=.010)
    s.both("egg", (.102, -.303, .452), (.020, .013, .014), white, bone="Ear_L", k=.006)
    b.leg("F", [(.105, -.180, .230), (.118, -.145, .150), (.114, -.175, .075), (.114, -.195, .0)], [[.072, .056], [.052, .042], [.040, .036]], [black] * 3, k=.03, paw=((0, -.026, .024), (.043, .058, .025), black))
    b.leg("B", [(.100, .200, .230), (.120, .130, .155), (.114, .210, .085), (.114, .175, .0)], [[.092, .064], [.056, .042], [.040, .036]], [grey, black, black], k=.034, paw=((0, -.026, .024), (.043, .060, .025), black))
    s.limb([(0, .335, .270), (0, .42, .250), (0, .50, .205)], [.055, .050, .004], grey, "Tail1", k=.03)
    for i in range(9):                            # shaggy skirts
        y = lerp(-.12, .26, i / 8)
        for m in (1, -1):
            s.limb([(m * .130, y, .215), (m * .158, y + .02, .150), (m * .150, y + .045, .112)], [.040, .024, .003], grey, "Chest" if y < -.06 else "Body" if y < .08 else "Hips", k=.026)

    def claws():
        for k, y in (("F", -.195), ("B", .175)):
            for m, n in ((1, "_L"), (-1, "_R")):
                for j in (-1, 0, 1):
                    a = Vector((m * .114 + j * .020, y - .078, .020))
                    b.mb.tube([a, a + Vector((0, -.018, .002)), a + Vector((0, -.032, -.012))], [.0062, .005, .0008], "#e9dcc0", 6, 5, "eye", ws={k + "Ft" + n: 1})
    b.after.append(claws)

    def coat(P, N, C):
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
        head = y < -.268 - .25 * (z - .30)
        band = ramp(np.abs(x - lerp(.036, .066, np.clip((y + .53) / .22, 0, 1))), .030, .023)
        C = blend(C, black, band * head * (z > .300 - (y + .53) * .10) * (y > -.515))
        C = blend(C, "#c9c4c6", .55 * ramp(N[:, 2], .45, .9) * (y > -.20))
        C = blend(C, black, ramp(N[:, 2], -.30, -.65) * (y > -.24))
        return blend(C, black, ramp(z, .30, .24) * (y < -.20) * (y > -.30))
    s.paint.append(coat)
    b.eyes((0, -.345, .358), (.50, -.86, .10), .0165, "#6a4a3a", face=.40)
    b.back = .41

    def brows():
        for n, m in (("_L", 1), ("_R", -1)):
            p, nn = b.on((0, -.345, .358), (.47 * m, -.80, .36))
            a, c = p + Vector((-m * .026, -.006, -.010)), p + Vector((m * .030, .006, .010))
            b.mb.tube([a, a.lerp(c, .5) + Vector((0, -.004, .006)), c], [(.004, .0036), (.0085, .006), (.003, .003)], white, 8, 8, "fur", ws={"Head": 1})
    b.after.append(brows)
    quad(b, walk=(.30, .82), run=(.58, .46), h=.245, trot=True, ears=8, tail=(4, 14), nod=4, look=26, graze=(10, 34, 8, 8, .12), wag=40, lift=.045,
         rest=dict(drop=.44, F=(.02, -.07, .010, 0), B=(.03, -.05, .010, 0), neck=(26, 0, 8), head=(10, 10, 12), body=(0, 4, 0), tail=20),
         sit=dict(lean=-34, drop=.12, y=.10, B=(.03, -.09, 0, 0), F=(0, .06, 0, 0), neck=(18, 0, 0), head=(14, 0, 0), tail=10, tail_up=30))
    b.finish()


def rumor():
    """An otter. Did you hear?"""
    b = Beast("rumor", .0068, .036, joint=.028)
    s = b.s
    fur, pale = "#7d5238", "#ecd2ad"
    b.trunk((0, .02, .185), (0, -.20, .195), (0, -.25, .215), (0, -.33, .285), (0, -.46, .262), [(0, .30, .180), (0, .42, .150), (0, .57, .110), (0, .72, .070)])
    s.limb([(0, .22, .180), (0, .08, .180)], [.098, .102], fur, "Hips")
    s.limb([(0, .08, .180), (0, -.07, .182)], [.102, .100], fur, "Body")
    s.limb([(0, -.07, .182), (0, -.21, .195)], [.099, .090], fur, "Chest")
    s.limb([(0, -.21, .200), (0, -.285, .245), (0, -.325, .285)], [.086, .076, .074], fur, "Neck")
    s.egg((0, -.350, .305), (.092, .088, .076), fur, "Head", k=.028)
    s.both("egg", (.038, -.418, .282), (.040, .034, .030), pale, bone="Head", k=.018)
    s.egg((0, -.412, .264), (.040, .034, .022), pale, "Head", k=.018)
    s.egg((0, -.452, .305), (.020, .013, .013), "#2a1c1e", "Head", k=.004)
    b.pair("Ear", "Head", (.066, -.330, .355), (.090, -.322, .380))
    s.both("egg", (.074, -.326, .358), (.020, .011, .019), fur, bone="Ear_L", k=.008)
    b.leg("F", [(.066, -.180, .165), (.078, -.150, .112), (.074, -.172, .055), (.074, -.188, .0)], [[.042, .034], [.032, .026], [.025, .024]], [fur] * 3, k=.02, paw=((0, -.016, .014), (.030, .036, .014), "#5f3c2a"))
    b.leg("B", [(.066, .190, .165), (.084, .130, .115), (.078, .195, .062), (.078, .165, .0)], [[.058, .042], [.036, .028], [.026, .025]], [fur] * 3, k=.022, paw=((0, -.026, .014), (.036, .052, .014), "#5f3c2a"))
    s.limb([(0, .29, .178), (0, .42, .150)], [.076, .056], fur, "Tail1", k=.03)
    s.limb([(0, .42, .150), (0, .57, .110)], [.056, .036], fur, "Tail2", k=.02)
    s.limb([(0, .57, .110), (0, .74, .068)], [.036, .006], fur, "Tail3", k=.02)

    def coat(P, N, C):
        y, z = P[:, 1], P[:, 2]
        C = blend(C, "#64402c", .5 * ramp(N[:, 2], .4, .95))
        under = ramp(N[:, 2], -.10, -.55) * (y < .34) * (z > .05)
        C = blend(C, pale, .9 * under)
        return blend(C, pale, ramp(N[:, 1], -.30, -.75) * (z < .285) * (z > .15) * (y < -.2))
    s.paint.append(coat)
    b.eyes((0, -.355, .305), (.55, -.82, .16), .0175, "#7a4a2c", face=.42)
    b.whiskers([((.050, -.440, .282), (1, -.25, .10)), ((.052, -.436, .275), (1, -.2, -.10)), ((.050, -.430, .268), (1, -.1, -.32))], .085)
    b.back = .29
    quad(b, walk=(.24, .60), run=(.60, .46), h=.185, ears=8, tail=(0, 16), nod=3, look=40, graze=(10, 34, 8, 6, .10), wag=30, lift=.035, hop=True,
         rest=dict(drop=.45, F=(.01, -.03, .008, 0), B=(.03, -.03, .008, 0), neck=(22, 0, 40), head=(4, 14, 40), body=(0, 6, 0), tail=95),
         sit=dict(lean=-64, drop=-.18, y=.55, B=(.02, .01, 0, 0), hang=(-.022, -.055, .045, 10), neck=(30, 0, 0), head=(34, 0, 0), chest=(-6, 0, 0), tail=0, tail_up=-58))

    def swim(t):
        p = {"loc": (0, 0, sway(t, 2) * .006), "Body": (sway(t, 1) * 2, sway(t, 1) * 4, 0), "Hips": (0, 0, sway(t) * 7), "Chest": (-4, 0, sway(t, 1, .4) * 5), "Neck": (-16, 0, 0), "Head": (12, 0, sway(t, 1, .3) * 6),
             "hangF_L": (0, .06 + sway(t) * .03, .05, 40), "hangF_R": (0, .06 - sway(t) * .03, .05, 40), "hangB_L": (0, .09 + sway(t, 2) * .03, .06, 60), "hangB_R": (0, .09 - sway(t, 2) * .03, .06, 60)}
        for i in range(3):
            p[f"Tail{i + 1}"] = (0, 0, sway(t, 1, -.15 * i - .1) * 20)
        return p
    b.clips["swim_loop"] = (32, swim)
    b.speed["swim"] = .9

    def drift(t):                                 # on the back, holding a stone, thinking of nothing
        p = {"loc": (0, 0, sway(t) * .006), "Body": (180 + sway(t) * 2, 0, sway(t, 1, .3) * 5), "Chest": (6, 0, 0), "Neck": (30, 0, 0), "Head": (24, 0, hold(t, (0, 0), (.3, 25), (.6, -20))), "hangF": (-.030, -.02, .060, 0), "hangB": (.01, -.02, .03, 20),
             "Tail1": (0, 0, sway(t) * 9), "Tail2": (0, 0, sway(t, 1, -.1) * 12), "Tail3": (0, 0, sway(t, 1, -.2) * 14), "shut": hold(t, (0, 1), (.28, 0), (.7, 1))}
        return p
    b.clips["drift_loop"] = (120, drift)
    b.finish()


def soon():
    """A hare who is always about to leave."""
    b = Beast("soon", .0058, .030, joint=.022)
    s = b.s
    fur, pale = "#b99468", "#fbf0dc"
    b.trunk((0, .03, .200), (0, -.11, .235), (0, -.125, .262), (0, -.165, .350), (0, -.275, .330), [(0, .175, .195), (0, .215, .205), (0, .235, .235)])
    s.egg((0, .085, .175), (.096, .110, .110), fur, "Hips", k=.03)
    s.limb([(0, .03, .195), (0, -.06, .215)], [.090, .084], fur, "Body")
    s.limb([(0, -.06, .215), (0, -.120, .240)], [.084, .074], fur, "Chest")
    s.limb([(0, -.110, .255), (0, -.150, .330)], [.070, .062], fur, "Neck")
    s.egg((0, -.185, .368), (.074, .084, .070), fur, "Head", k=.022)
    s.both("egg", (.026, -.246, .345), (.028, .026, .023), pale, bone="Head", k=.014)
    s.egg((0, -.272, .359), (.0100, .0075, .0070), "#c9726a", "Head", k=.002)
    b.pair("Ear", "Head", (.030, -.150, .425), (.048, -.115, .550))
    b.pair("Ear2", "Ear", (.048, -.115, .550), (.066, -.098, .690))
    s.both("limb", [(.030, -.150, .418), (.040, -.128, .490), (.050, -.113, .555)], [.020, .029, .030], fur, bone="Ear_L", k=.012, squash=((.25, -1, .25), .40))
    s.both("limb", [(.050, -.113, .555), (.060, -.101, .635), (.068, -.096, .705)], [.030, .024, .003], fur, bone="Ear2_L", k=.008, squash=((.25, -1, .15), .40))
    s.both("limb", [(.036, -.152, .455), (.048, -.126, .540), (.060, -.111, .625), (.065, -.106, .665)], [.008, .018, .013, .002], "#f0b8a4", bone="Ear_L", k=.003, squash=((.25, -1, .2), .42))
    b.leg("F", [(.046, -.100, .205), (.050, -.075, .135), (.048, -.105, .062), (.048, -.118, .0)], [[.036, .024], [.022, .017], [.017, .017]], [fur, fur, pale], k=.016, paw=((0, -.014, .015), (.019, .030, .016), pale))
    b.leg("B", [(.062, .085, .175), (.092, -.010, .118), (.080, .110, .048), (.078, -.030, .0)], [[.074, .050], [.040, .021], [.021, .020]], [fur, fur, pale], k=.02, paw=((0, .010, .015), (.022, .044, .016), pale), bend=(.25, -1, .15))
    s.egg((0, .195, .205), (.040, .038, .044), pale, "Tail1", k=.012)

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = blend(C, "#96704a", .5 * ramp(N[:, 2], .5, .95) * (z < .5))
        C = blend(C, pale, ramp(N[:, 2], -.25, -.65) * (z > .06) * (z < .33))
        C = blend(C, "#54382c", ramp(z, .655, .682))
        return blend(C, pale, .8 * ramp(np.hypot((np.abs(x) - .058) / .022, (z - .378) / .024), 1.15, .9) * (y < -.19) * (y > -.262))
    s.paint.append(coat)
    b.eyes((0, -.190, .368), (.78, -.60, .13), .0180, "#a5652c", face=.22)
    b.whiskers([((.034, -.262, .348), (1, -.2, .10)), ((.034, -.258, .342), (1, -.1, -.15))], .065)
    b.back = .30
    quad(b, walk=(.24, .50), run=(.95, .42), h=.200, ears=10, tail=(0, 10), nod=3, look=30, graze=(18, 44, -8, 10, .14), wag=16, lift=.05, hop=True,
         rest=dict(drop=.36, F=(0, -.04, .006, 0), B=(.01, .0, 0, 0), neck=(20, 0, 0), head=(12, 0, 0), body=(0, 0, 0), tail=0),
         sit=dict(lean=-52, drop=-.10, y=.24, B=(.01, .0, 0, 0), hang=(-.012, -.018, .040, 30), neck=(24, 0, 0), head=(26, 0, 0), tail=0, tail_up=0))

    def hopping(t):                               # hares do not walk, they reconsider in small steps
        k = max(0, math.sin(TAU * (t - .10)))
        p = {"loc": (0, 0, k * .055), "Body": (-16 * sway(t, 1, -.02), 0, 0), "Chest": (10 * sway(t, 1, .2), 0, 0), "Hips": (-8 * sway(t, 1, .2), 0, 0), "Neck": (6 * sway(t, 1, .1), 0, 0), "Head": (8 * sway(t, 1, 0), 0, 0)}
        for q, ph in (("B_L", 0), ("B_R", .02), ("F_L", .42), ("F_R", .47)):
            y, z, a = gait(t - ph + .05, .46, .26, .045, 40 if q[0] == "F" else 46, -8)
            p["toe" + q] = (0, y, z, a)
        p["Ear_L"] = p["Ear_R"] = (10 * sway(t, 1, -.2), 0, 0)
        p["Ear2_L"] = p["Ear2_R"] = (14 * sway(t, 1, -.3), 0, 0)
        return p
    b.clips["walk_loop"] = (13, hopping)
    b.speed["walk"] = .26 / .46 / (13 / FPS)
    b.finish()


def tax():
    """A squirrel. He takes a percentage."""
    b = Beast("tax", .0046, .024, joint=.018)
    s = b.s
    fur, pale, dark = "#c2562c", "#fff0d6", "#7d3420"
    b.trunk((0, .015, .105), (0, -.075, .125), (0, -.085, .145), (0, -.115, .205), (0, -.200, .190), [(0, .100, .110), (0, .155, .150), (0, .180, .235), (0, .165, .320), (0, .220, .375)])
    s.egg((0, .052, .092), (.056, .066, .058), fur, "Hips", k=.02)
    s.limb([(0, .015, .105), (0, -.045, .115)], [.052, .049], fur, "Body")
    s.limb([(0, -.045, .115), (0, -.080, .130)], [.049, .044], fur, "Chest")
    s.limb([(0, -.075, .140), (0, -.105, .190)], [.043, .040], fur, "Neck")
    s.egg((0, -.130, .215), (.053, .055, .048), fur, "Head", k=.016)
    s.both("egg", (.026, -.160, .200), (.026, .022, .020), pale, bone="Head", k=.012)
    s.egg((0, -.186, .208), (.0068, .0052, .0050), "#3a2224", "Head", k=.002)
    b.pair("Ear", "Head", (.030, -.115, .252), (.044, -.105, .305))
    s.both("limb", [(.028, -.114, .248), (.037, -.108, .276), (.043, -.104, .300)], [.016, .013, .003], fur, bone="Ear_L", k=.007, squash=((.2, -1, .1), .45))
    for dx in (-.006, 0, .006):
        s.both("limb", [(.040 + dx * .5, -.105, .290), (.048 + dx * 1.6, -.098, .332)], [.0070, .0008], dark, bone="Ear_L", k=.003)
    b.leg("F", [(.034, -.068, .110), (.040, -.048, .076), (.038, -.066, .034), (.038, -.074, .0)], [[.022, .016], [.0145, .011], [.011, .011]], [fur, fur, pale], k=.011, paw=((0, -.008, .010), (.013, .019, .010), pale))
    b.leg("B", [(.036, .046, .090), (.060, -.012, .064), (.052, .058, .028), (.050, -.020, .0)], [[.044, .032], [.025, .014], [.0135, .013]], [fur, fur, pale], k=.013, paw=((0, .006, .010), (.015, .030, .0105), pale), bend=(.3, -1, .2))
    tl = [(0, .100, .110), (0, .155, .150), (0, .180, .235), (0, .165, .320), (0, .220, .375)]
    for i, (r0, r1) in enumerate(((.022, .046), (.047, .062), (.062, .058), (.058, .020))):
        s.limb(tl[i:i + 2], [r0, r1], fur if i < 3 else dark, f"Tail{i + 1}", k=.022, squash=((1, 0, 0), .86))
    for i in range(12):
        t = .30 + .66 * i / 11
        q = sample([tuple(p) for p in tl], t)
        m = 1 if i % 2 else -1
        s.limb([(q[0] + m * .025, q[1] + .010, q[2]), (q[0] + m * .064, q[1] + .034, q[2] + .046)], [.030, .002], dark, f"Tail{min(4, int(t * 4) + 1)}", k=.014)

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = blend(C, "#9c4122", .5 * ramp(N[:, 2], .5, .95) * (y < .1))
        under = ramp(N[:, 2], -.05, -.50) * (y < .08) * (z > .03)
        C = blend(C, pale, under)
        return blend(C, pale, ramp(N[:, 1], -.40, -.80) * (z < .175) * (z > .07) * (y < .05))
    s.paint.append(coat)
    b.eyes((0, -.132, .214), (.70, -.70, .14), .0135, "#6a3a1e", face=.28)
    b.whiskers([((.022, -.178, .200), (1, -.2, .10)), ((.022, -.175, .195), (1, -.1, -.15))], .040, w=.0007)
    b.back = .17
    quad(b, walk=(.15, .34), run=(.46, .32), h=.105, ears=12, tail=(0, 7), nod=4, look=40, graze=(16, 36, 2, 8, .10), wag=12, lift=.028, hop=True,
         rest=dict(drop=.42, F=(0, -.015, .004, 0), B=(0, 0, 0, 0), neck=(26, 0, 0), head=(18, 0, 0), tail=0, tail_up=60),
         sit=dict(lean=-58, drop=-.16, y=.34, B=(0, 0, 0, 0), hang=(-.018, -.028, .036, 8), neck=(28, 0, 0), head=(30, 0, 0), tail=0, tail_up=46))
    b.finish()


def button():
    """A hedgehog, slightly too round."""
    b = Beast("button", .0044, .022, joint=.018)
    s = b.s
    face, spine = "#f0d3ac", "#5b4238"
    b.trunk((0, .02, .085), (0, -.055, .082), (0, -.070, .080), (0, -.095, .082), (0, -.170, .066), [(0, .115, .060), (0, .130, .050)])
    s.egg((0, .045, .085), (.088, .085, .078), spine, "Hips", k=.02)
    s.egg((0, -.005, .085), (.088, .075, .080), spine, "Body", k=.02)
    s.egg((0, -.050, .082), (.078, .062, .070), spine, "Chest", k=.02)
    s.egg((0, -.092, .076), (.056, .052, .048), face, "Head", k=.014)
    s.limb([(0, -.120, .070), (0, -.168, .064)], [.030, .0125], face, "Head", k=.016)
    s.egg((0, -.182, .068), (.0125, .0105, .0105), "#231a1f", "Head", k=.002)
    b.pair("Ear", "Head", (.040, -.085, .112), (.052, -.080, .128))
    s.both("egg", (.043, -.086, .114), (.0155, .0075, .0155), "#d9a988", bone="Ear_L", k=.005)
    b.leg("F", [(.040, -.050, .050), (.045, -.040, .034), (.043, -.052, .018), (.043, -.056, .0)], [[.018, .014], [.013, .012], [.012, .011]], [face] * 3, k=.008, paw=((0, -.006, .007), (.0125, .0165, .008), "#c98f70"))
    b.leg("B", [(.044, .060, .050), (.050, .045, .034), (.047, .062, .018), (.047, .052, .0)], [[.020, .016], [.014, .012], [.012, .011]], [face] * 3, k=.008, paw=((0, -.008, .007), (.013, .021, .008), "#c98f70"))

    def coat(P, N, C):
        y, z = P[:, 1], P[:, 2]
        C = blend(C, face, ramp(N[:, 2], -.20, -.55) * (z < .07))
        return blend(C, "#eaa083", .5 * spots(P, [(.040, -.122, .066), (-.040, -.122, .066)], .012, .6))
    s.paint.append(coat)

    def spikes():
        rng = random.Random(5)
        n = 330
        for i in range(n):
            z = 1 - 2 * (i + .5) / n
            a = i * 2.399963
            q = math.sqrt(1 - z * z)
            d = Vector((math.cos(a) * q, math.sin(a) * q, z))
            if d.z < -.18 or (d.y < -.52 and d.z < .55) or d.y < -.80:
                continue
            p, nn = b.on((0, .010, .080), d)
            out = (nn + Vector((0, .55, .10)) + Vector([rng.uniform(-.14, .14) for _ in range(3)])).normalized()
            L = rng.uniform(.030, .040) * lerp(.62, 1, smooth(-.075, -.02, p.y))
            bone = {"Chest": 1} if p.y < -.035 else {"Body": 1} if p.y < .03 else {"Hips": 1}
            b.mb.tube([p - out * .006, p + out * L * .55, p + out * L], [.0058, .0046, .0004], [spine, "#8d6a52", "#f8e6c4"], 5, 3, "fur", ws=bone, cap0=False)
    b.after.append(spikes)
    b.eyes((0, -.095, .078), (.56, -.80, .24), .0110, "#5a3626", face=.40)
    b.back = .17
    quad(b, walk=(.075, .36), run=(.13, .24), h=.085, trot=True, ears=6, tail=(0, 0), nod=3, look=22, graze=(4, 10, 8, 4, .05), wag=0, lift=.012,
         rest=dict(drop=.20, F=(0, .01, .004, 0), B=(0, 0, 0, 0), neck=(28, 0, 0), head=(20, 0, 0)))
    b.finish()


def hurry():
    """A tortoise with a garden."""
    b = Beast("hurry", .0062, .024, joint=.024)
    s = b.s
    skin, shell, rim, moss = "#a7a56a", "#8d6a3c", "#d9b56a", "#7da243"
    b.trunk((0, .02, .150), (0, -.10, .140), (0, -.175, .135), (0, -.245, .185), (0, -.330, .180), [(0, .205, .085), (0, .245, .070)])
    s.egg((0, .015, .140), (.168, .205, .122), shell, "Body", k=.02)
    s.egg((0, .015, .090), (.176, .212, .046), rim, "Body", k=.018)
    s.egg((0, .015, .066), (.150, .185, .030), "#ead3a0", "Body", k=.02)
    s.limb([(0, -.150, .105), (0, -.210, .140), (0, -.245, .180)], [.050, .039, .038], skin, "Neck", k=.02)
    s.egg((0, -.268, .196), (.046, .054, .043), skin, "Head", k=.02)
    s.limb([(0, -.295, .188), (0, -.318, .184)], [.030, .021], skin, "Head", k=.016)
    b.leg("F", [(.115, -.110, .090), (.140, -.120, .062), (.142, -.135, .034), (.142, -.145, .0)], [[.044, .040], [.038, .036], [.036, .037]], [skin] * 3, k=.02, paw=((0, -.010, .014), (.038, .044, .015), skin), bend=(.6, 1, .2))
    b.leg("B", [(.108, .125, .085), (.134, .135, .060), (.136, .145, .034), (.136, .140, .0)], [[.046, .040], [.038, .036], [.036, .037]], [skin] * 3, k=.02, paw=((0, -.006, .014), (.038, .042, .015), skin), bend=(.6, -1, .2))
    s.limb([(0, .195, .085), (0, .245, .064)], [.026, .003], skin, "Tail1", k=.012)
    seeds = [(0, y, z) for y, z in ((-.105, .22), (.010, .262), (.125, .235))] + [(m * .105, y, .185) for m in (1, -1) for y in (-.09, .025, .135)]
    seeds = np.array([tuple(b.on((0, .015, .10), (x, y - .015, z - .10))[0]) for x, y, z in seeds], dtype=np.float32)

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        d = np.sort(np.stack([np.linalg.norm(P - q, axis=1) for q in seeds], 1), 1)
        edge = d[:, 1] - d[:, 0]
        on = ramp(z, .112, .128) * (np.abs(x) < .175) * (y > -.20) * (y < .225) * (np.abs(N[:, 2]) + 1 > 0)
        on = on * ((x / .170) ** 2 + ((y - .015) / .207) ** 2 < 1.02)
        C = blend(C, "#b98d4e", on * .8 * ramp(d[:, 0], .050, .010))
        C = blend(C, "#5a4028", on * ramp(edge, .012, .006))
        wig = np.sin(x * 61 + 1) * np.sin(y * 53) + .6 * np.sin(x * 23 - y * 37)
        C = blend(C, moss, on * ramp(z + wig * .010, .222, .234))
        C = blend(C, "#96b858", .7 * on * ramp(z + wig * .014, .236, .250))
        sk = (y < -.215) | (z < .06)
        return blend(C, "#7d7c4a", .45 * sk * ramp(np.sin(x * 210) * np.sin(z * 190) * np.sin(y * 200), .15, .5))
    s.paint.append(coat)

    def garden():
        rng = random.Random(4)
        for i in range(30):
            a = rng.uniform(0, TAU)
            r = rng.uniform(0, .092) ** .9
            p, nn = b.on((0, .02, .10), (math.cos(a) * r, math.sin(a) * r * 1.2, .16))
            for j in range(3):
                e = p + (nn * rng.uniform(.018, .036) + Vector((rng.uniform(-.015, .015), rng.uniform(-.015, .015), 0)))
                b.mb.blade([p - nn * .003, p.lerp(e, .6), e], [.0035, .0042, .0006], rng.choice(["#8fb04e", "#a9c763", "#6f9440"]), "fur", up=Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), .2)), w={"Body": 1})
        for x, y, c in ((.030, -.020, "#ffffff"), (-.038, .030, "#ffd76a"), (.010, .075, "#ffffff")):
            p, nn = b.on((0, .02, .10), (x, y, .16))
            t = p + nn * .042
            b.mb.tube([p, p.lerp(t, .5) + Vector((.004, 0, 0)), t], [.0014, .0012, .0012], "#6f9440", 5, 4, "fur", ws={"Body": 1})
            for k in range(6):
                a = TAU * k / 6
                e = t + Vector((math.cos(a), math.sin(a), .25)) * .014
                b.mb.blade([t, t.lerp(e, .6), e], [.0020, .0048, .0010], c, "fur", up=nn, w={"Body": 1})
            b.mb.ball(t + nn * .002, (.0042,) * 3, "#f2b134", 8, 6, mat="fur", w={"Body": 1})
        p, nn = b.on((0, .02, .10), (-.050, -.050, .13))
        b.mb.cyl(p, .0055, .026, "#fbf1da", 10, r2=.0048, mat="fur", w={"Body": 1})
        b.mb.lathe([(.0185, 0), (.0175, .006), (.0110, .013), (.0001, .016)], "#d9553c", 14, c=p + Vector((0, 0, .022)), mat="fur", w={"Body": 1})
    b.after.append(garden)
    b.eyes((0, -.268, .196), (.78, -.55, .22), .0105, "#5a4024", face=.24)
    b.back = .27
    quad(b, walk=(.095, 1.70), run=(.11, 1.10), h=.150, trot=True, ears=0, tail=(0, 12), nod=4, look=34, graze=(0, 34, 22, 2, .04), wag=20, lift=.018,
         rest=dict(drop=.34, F=(.0, .02, .006, 0), B=(.0, -.01, .006, 0), neck=(20, 0, 0), head=(6, 0, 0)))

    def tucked(t):
        k = .5 + .5 * sway(t)
        return {"loc": (0, 0, -.058), "Neck": (30, 0, 0), "Head": (0, 0, 0), "size": {"Neck": (1, .22, 1)}, "shut": k > .5, "toeF": (-.02, .04, .008, 0), "toeB": (-.02, -.03, .008, 0)}
    b.clips["hide_loop"] = (48, tucked)
    b.finish()


# ------------------------------------------------------------ feathers and damp
def bird(b, *, h, step, T, look=40, flap=0, lean=0, peck=(30, 60, 30)):
    def wings(p, l, r=None, sweep=0):
        r = l if r is None else r
        p["Wing_L"], p["Wing_R"] = (sweep, -l, 0), (sweep, r, 0)
        if any(q[0] == "Wing2_L" for q in b.bones):
            p["Wing2_L"], p["Wing2_R"] = (0, -l * .35, 0), (0, r * .35, 0)
        return p

    def idle(t):
        br = sway(t, 3)
        yaw = hold(t, (0, 0), (.12, look), (.30, look * .6), (.45, -look), (.66, -look * .4), (.82, 0))
        tip = hold(t, (0, 0), (.30, 16), (.45, 0), (.66, -14), (.82, 0))
        p = {"loc": (0, 0, br * h * .004), "Chest": (br, 0, 0), "Neck": (0, 0, yaw * .4), "Head": (0, tip, yaw * .6), "Tail1": (pulse(t, .5, .02) * -8, 0, pulse(t, .53, .015) * 14 - pulse(t, .56, .015) * 14),
             "shut": max(pulse(t, .2, .012), pulse(t, .6, .012), pulse(t, .9, .012))}
        return wings(p, pulse(t, .74, .02) * 14)
    b.clips["idle_loop"] = (144, idle)

    duty = .58
    b.speed["walk"] = step / duty / T

    def walking(t):
        p = {"loc": (sway(t, 1, .1) * h * .03, 0, abs(sway(t, 1)) * h * .02), "Body": (0, sway(t, 1, .1) * 8, sway(t) * 4), "Neck": (sway(t, 2) * 6, 0, 0), "Head": (sway(t, 2) * -6, sway(t, 1, .1) * -6, sway(t) * -4), "Tail1": (0, 0, sway(t, 1, .3) * 10)}
        for k, ph in (("B_L", 0), ("B_R", .5)):
            y, z, a = gait(t - ph, duty, step, h * .12, 30)
            p["toe" + k] = (0, y, z, a)
        return wings(p, 3)
    b.clips["walk_loop"] = (round(T * FPS), walking)
    b.speed["run"] = b.speed["walk"] * 1.9

    def running(t):
        p = walking(t)
        return wings(p, 38 + sway(t, 2) * 20)
    b.clips["run_loop"] = (max(6, round(T * FPS * .55)), running)

    def eating(t):
        d = hold(t, (0, 1), (.25, .55), (.4, 1), (.62, .55), (.8, 1))
        p = {"Body": (peck[0] * d, 0, 0), "Neck": (peck[1] * d, 0, 0), "Head": (peck[2] * d + sway(t, 9) * 4 * d, 0, 0), "Tail1": (-6 * d, 0, 0)}
        return wings(p, 0)
    b.clips["eat_loop"] = (72, eating)

    def happy(t):
        a = abs(math.sin(TAU * t)) * smooth(0, .06, t) * smooth(1, .94, t)
        p = {"loc": (0, 0, a * h * .22), "Body": (0, math.sin(TAU * t) * 8, 0), "Head": (-10 * a, 0, 0), "shut": smooth(.05, .15, t) * smooth(.95, .85, t), "toeB": (0, 0, a * h * .22, a * 20)}
        return wings(p, (50 + 34 * math.sin(t * TAU * 5)) * smooth(0, .1, t) * smooth(1, .85, t))
    b.clips["happy"] = (36, happy)

    def petted(t):
        k = sway(t)
        return wings({"loc": (0, 0, -h * .03), "Neck": (0, 0, 0), "Head": (-6 + k * 3, 16 + k * 8, 6), "shut": 1}, 6)
    b.clips["pet_loop"] = (48, petted)
    return wings


def who():
    """An owl. Do not ask."""
    b = Beast("who", .0062, .030, joint=.024)
    s = b.s
    fur, pale, dark, beak = "#8d6846", "#f6e4c4", "#5a4032", "#e0a13e"
    b.bone("Root", None, (0, 0, 0), (0, 0, .1))
    b.bone("Body", "Root", (0, .010, .150), (0, .010, .21))
    b.bone("Hips", "Body", (0, .010, .150), (0, .090, .095))
    b.bone("Chest", "Body", (0, .010, .150), (0, .0, .270))
    b.bone("Neck", "Chest", (0, .0, .285), (0, -.004, .320))
    b.bone("Head", "Neck", (0, -.004, .320), (0, -.10, .360))
    b.bone("Tail1", "Hips", (0, .085, .095), (0, .165, .030))
    s.egg((0, .012, .175), (.118, .104, .130), fur, "Body", k=.03)
    s.egg((0, .0, .245), (.108, .094, .080), fur, "Chest", k=.03)
    s.egg((0, -.006, .372), (.126, .106, .100), fur, "Head", k=.020)
    s.both("egg", (.052, -.082, .374), (.058, .034, .062), pale, bone="Head", k=.010)
    s.both("limb", [(.070, -.030, .450), (.108, -.018, .492), (.140, -.006, .528)], [.030, .018, .002], dark, bone="Head", k=.018)
    s.limb([(0, -.112, .372), (0, -.134, .350), (0, -.130, .326)], [.0135, .0110, .001], beak, "Head", k=.005)
    b.pair("Wing", "Chest", (.092, .004, .292), (.126, .040, .130))
    s.both("limb", [(.092, .002, .285), (.126, .018, .215), (.122, .052, .120), (.104, .088, .062)], [.034, .056, .046, .004], dark, bone="Wing_L", k=.012, squash=((1, -.1, .15), .34))
    b.leg("B", [(.048, -.002, .098), (.052, -.016, .066), (.050, -.008, .030), (.050, -.014, .0)], [[.030, .024], [.022, .015], [.013, .010]], [pale, pale, beak], k=.012, paw=None)
    for m, n in ((1, "_L"), (-1, "_R")):
        for a in (-26, 0, 26, 180):
            d = Vector((math.sin(RAD(a)), -math.cos(RAD(a)), 0))
            q = Vector((.050 * m, -.014, .010))
            s.limb([q, q + d * .022 + Vector((0, 0, .003)), q + d * .040 - Vector((0, 0, .006))], [.0085, .0075, .002], beak, "BFt" + n, k=.005)
    s.limb([(0, .080, .100), (0, .125, .060), (0, .168, .026)], [.040, .040, .006], dark, "Tail1", k=.016, squash=((0, .6, 1), .40))

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        chest = ramp(N[:, 1], -.25, -.60) * ramp(z, .300, .280) * (z > .06) * (np.abs(x) < .092)
        C = blend(C, pale, chest)
        row = np.round(z / .026)
        u = (x + (row % 2) * .015) / .030
        v = np.hypot((u - np.round(u)) * 1.0, (z / .026 - row) * .8 - .12 * np.abs(u - np.round(u)))
        C = blend(C, "#b98a58", chest * ramp(v, .30, .20))
        wing = (np.abs(x) > .100) & (z < .29) & (y > -.04)
        bar = np.sin(z * 190 + np.sin(y * 60))
        C = blend(C, "#c9a274", wing * ramp(bar, .55, .80))
        disc = np.minimum(np.hypot((np.abs(x) - .052) / .052, (z - .374) / .056), 9)
        C = blend(C, dark, (y < -.055) * ramp(np.abs(disc - 1.04), .12, .05) * (z > .30))
        return blend(C, "#6a4a36", .4 * ramp(N[:, 2], .4, .9) * (y > -.03))
    s.paint.append(coat)
    b.eyes((0, -.030, .376), (.50, -.86, .02), .0300, "#f0a52c", tall=1.04, face=.62, out=.10)
    b.back = .46
    wings = bird(b, h=.40, step=.07, T=.42, look=70, peck=(26, 20, 26))

    def fly(t):
        a = math.sin(TAU * t)
        p = {"loc": (0, 0, .16 - a * .03), "Body": (54, 0, 0), "Hips": (14, 0, 0), "Neck": (-26, 0, 0), "Head": (-24, 0, 0), "Tail1": (26 + a * 5, 0, 0), "hangB": (0, .03, .035, 50)}
        w = 78 + 44 * math.sin(TAU * t)
        p["Wing_L"], p["Wing_R"] = (0, -w, 0), (0, w, 0)
        return p
    b.clips["fly_loop"] = (16, fly)
    b.speed["fly"] = 4.2

    def dozing(t):
        return wings({"loc": (0, 0, -.022 + sway(t) * .003), "Neck": (10, 0, 0), "Head": (12, 0, 6), "shut": 1}, 2)
    b.clips["sleep_loop"] = (96, dozing)

    def turning(t):                               # all the way round, for effect
        yaw = hold(t, (0, 0), (.25, 150), (.62, 150), (.80, 0))
        return wings({"Head": (0, 0, yaw * .72), "Neck": (0, 0, yaw * .28), "shut": max(pulse(t, .4, .012), pulse(t, .46, .012))}, 0)
    b.clips["stare_loop"] = (120, turning)
    b.finish()


def admiral():
    """A duck in command."""
    b = Beast("admiral", .0062, .032, joint=.024)
    s = b.s
    grey, green, white, brown, bill = "#d5cfc6", "#1f7a5a", "#fdf8ec", "#7a4630", "#f0a43a"
    b.bone("Root", None, (0, 0, 0), (0, 0, .1))
    b.bone("Body", "Root", (0, .02, .150), (0, .02, .21))
    b.bone("Hips", "Body", (0, .02, .150), (0, .16, .160))
    b.bone("Chest", "Body", (0, .02, .150), (0, -.09, .175))
    b.bone("Neck", "Chest", (0, -.100, .200), (0, -.120, .330))
    b.bone("Head", "Neck", (0, -.120, .330), (0, -.23, .325))
    b.bone("Tail1", "Hips", (0, .165, .165), (0, .235, .205))
    s.limb([(0, .150, .150), (0, .06, .140)], [.072, .098], grey, "Hips", k=.03)
    s.limb([(0, .06, .140), (0, -.03, .142)], [.100, .102], grey, "Body", k=.03)
    s.limb([(0, -.03, .142), (0, -.095, .165)], [.100, .080], brown, "Chest", k=.03)
    s.limb([(0, -.100, .195), (0, -.118, .255), (0, -.118, .325)], [.060, .042, .044], green, "Neck", k=.024)
    s.egg((0, -.132, .348), (.060, .066, .057), green, "Head", k=.020)
    s.limb([(0, -.180, .340), (0, -.222, .328), (0, -.258, .326)], [.026, .022, .017], bill, "Head", k=.008, squash=((0, .12, 1), .50))
    b.pair("Wing", "Chest", (.082, -.045, .185), (.110, .090, .170))
    s.both("limb", [(.080, -.050, .176), (.106, .020, .168), (.096, .110, .180), (.050, .190, .205)], [.030, .058, .044, .004], "#a9a097", bone="Wing_L", k=.012, squash=((1, 0, .25), .32))
    b.leg("B", [(.046, .020, .090), (.052, .000, .062), (.050, .014, .030), (.050, .000, .0)], [[.026, .019], [.016, .011], [.010, .009]], [grey, bill, bill], k=.010, paw=None)
    for m, n in ((1, "_L"), (-1, "_R")):
        for a in (-24, 0, 24):
            d = Vector((math.sin(RAD(a)), -math.cos(RAD(a)), 0))
            q = Vector((.050 * m, .004, .008))
            s.limb([q, q + d * .052], [.0080, .0060], bill, "BFt" + n, k=.012, squash=((0, 0, 1), .8))
    s.limb([(0, .150, .165), (0, .205, .185), (0, .245, .210)], [.052, .036, .004], white, "Tail1", k=.02, squash=((0, .5, 1), .5))
    s.limb([(0, .195, .195), (0, .225, .235), (0, .200, .262), (0, .180, .245)], [.012, .010, .007, .002], "#28303a", "Tail1", k=.006)

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = blend(C, white, ramp(np.abs(z - .236 + (y + .11) * .3), .0135, .0095) * (y < -.05) * (np.abs(x) < .075))
        C = blend(C, white, .7 * ramp(N[:, 2], -.3, -.7) * (y > -.05) * (z > .03))
        w = (np.abs(x) > .062) & (y > .055) & (y < .125) & (z > .12) & (z < .245)
        C = blend(C, "#3f63b8", w * ramp(np.abs(y - .088 - (z - .17) * .2), .024, .018))
        C = blend(C, white, w * ramp(np.abs(np.abs(y - .088 - (z - .17) * .2) - .026), .006, .003))
        return blend(C, "#2f9a72", .55 * ramp(N[:, 2], .3, .8) * (y < -.08) * (z > .30))
    s.paint.append(coat)
    b.eyes((0, -.135, .350), (.82, -.50, .20), .0130, "#5a3a24", face=.22)
    b.back = .28

    def nostrils():
        for m in (1, -1):
            b.mb.ball(Vector((m * .009, -.214, .3405)), (.0022, .0045, .0016), "#a8621c", 8, 5, mat="eye", w={"Head": 1})
    b.after.append(nostrils)
    wings = bird(b, h=.33, step=.12, T=.46, look=50, peck=(18, 62, 34))

    def swim(t):
        p = {"loc": (0, 0, -.085 + sway(t, 2) * .004), "Body": (sway(t, 2, .2) * 2, sway(t) * 2, 0), "Neck": (sway(t, 2) * 3, 0, 0), "Head": (sway(t, 2) * -3, 0, hold(t, (0, 0), (.3, 30), (.6, -25), (.85, 0))), "Tail1": (0, 0, pulse(t, .5, .03) * 16 - pulse(t, .56, .03) * 16), "hangB": (0, .03, .02, 40),
             "shut": max(pulse(t, .2, .015), pulse(t, .7, .015))}
        return wings(p, 0)
    b.clips["swim_loop"] = (96, swim)

    def doze(t):
        return wings({"loc": (0, 0, -.075 + sway(t) * .003), "Neck": (-10, 0, 90), "Head": (24, 0, 76), "shut": 1}, 1)
    b.clips["sleep_loop"] = (96, doze)

    def salute(t):
        k = smooth(.08, .2, t) * smooth(.92, .78, t)
        p = {"Body": (-16 * k, 0, 0), "Neck": (-6 * k, 0, 0), "Head": (6 * k, 0, 0), "Wing_L": (0, -8 * k, 0), "Wing_R": (-60 * k, 88 * k, 30 * k)}
        return p
    b.clips["salute"] = (48, salute)
    b.finish()


def drama():
    """A frog with range."""
    b = Beast("drama", .0036, .017, joint=.014)
    s = b.s
    green, pale, dark = "#6fae3c", "#f6edbf", "#4a7f2c"
    b.trunk((0, .012, .066), (0, -.050, .072), (0, -.052, .074), (0, -.056, .078), (0, -.12, .078), [])
    b.bone("Throat", "Head", (0, -.082, .052), (0, -.120, .046))
    s.egg((0, .032, .056), (.056, .064, .044), green, "Hips", k=.018)
    s.egg((0, -.010, .064), (.056, .056, .046), green, "Body", k=.018)
    s.egg((0, -.045, .070), (.054, .046, .042), green, "Chest", k=.016)
    s.egg((0, -.078, .080), (.060, .050, .034), green, "Head", k=.014)
    s.egg((0, -.090, .064), (.050, .040, .022), pale, "Head", k=.010)
    s.egg((0, -.086, .050), (.038, .032, .020), pale, "Throat", k=.012)
    s.both("egg", (.038, -.074, .110), (.0215, .0205, .0205), green, bone="Head", k=.008)
    b.leg("F", [(.046, -.040, .052), (.064, -.028, .034), (.058, -.052, .016), (.062, -.062, .0)], [[.016, .012], [.012, .009], [.008, .008]], [green, green, green], k=.008, paw=None, bend=(1, .6, .1))
    b.leg("B", [(.040, .058, .048), (.078, -.002, .046), (.070, .066, .018), (.078, .012, .0)], [[.026, .021], [.019, .012], [.010, .008]], [green, green, green], k=.009, paw=None, bend=(1, -1, .5))
    for m, n in ((1, "_L"), (-1, "_R")):
        for key, q, L, angs in (("F", Vector((.062 * m, -.060, .005)), .020, (-38, 0, 38)), ("B", Vector((.078 * m, .012, .005)), .034, (-28, 0, 26))):
            for a in angs:
                d = Vector((math.sin(RAD(a + 14 * m)), -math.cos(RAD(a + 14 * m)), 0))
                s.limb([q, q + d * L], [.0050, .0035], green, key + "Ft" + n, k=.005)
                s.egg(q + d * L + Vector((0, 0, .0005)), (.0062, .0062, .0045), "#f0a04a", key + "Ft" + n, k=.002)

    def coat(P, N, C):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        C = blend(C, pale, ramp(N[:, 2], -.15, -.50) * (z > .018) * (np.abs(x) < .058))
        C = blend(C, dark, .8 * spots(P, [(.022, .045, .099), (-.026, .030, .104), (.006, .012, .110), (.034, .008, .100), (-.032, -.008, .104), (-.010, .066, .088), (.086, .022, .062), (-.084, .030, .062)], .0088, .3))
        lip = np.abs(z - .0705 - .006 * np.cos(x * 34)) < .0016
        C = blend(C, "#3d5e28", (lip & (y < -.082)).astype(float))
        return blend(C, "#8fcc4e", .5 * ramp(N[:, 2], .5, .9))
    s.paint.append(coat)
    b.eyes((0, -.074, .110), (.90, -.55, .12), .0135, "#f0b030", tall=.92, face=.16, out=.02)
    b.back = .12

    def base(t):
        return {"Neck": (0, 0, 0)}

    def idle(t):
        br = .5 + .5 * sway(t, 4)
        return {"loc": (0, 0, sway(t, 2) * .001), "Head": (hold(t, (0, 0), (.35, -5), (.6, 0)), 0, hold(t, (0, 0), (.25, 14), (.55, -12), (.8, 0))), "size": {"Throat": 1 + br * .14}, "shut": max(pulse(t, .22, .012), pulse(t, .58, .012), pulse(t, .62, .012))}
    b.clips["idle_loop"] = (120, idle)

    def leap(high, far, frames):
        def fn(t):
            k = max(0, math.sin(math.pi * (t - .22) / .56)) if .22 < t < .78 else 0
            sq = smooth(0, .16, t) * (1 - smooth(.18, .26, t)) + smooth(.76, .84, t) * (1 - smooth(.86, 1, t))
            st = smooth(.2, .3, t) * (1 - smooth(.5, .72, t))
            y = lerp(-.5, .5, t) * 0
            p = {"loc": (0, 0, k * high - sq * .014), "Body": (-28 * smooth(.16, .30, t) * (1 - smooth(.42, .70, t)) + 18 * smooth(.5, .72, t) * (1 - smooth(.78, .92, t)), 0, 0), "shut": st * .5}
            p["toeB"] = (-.012 * st, .085 * st, k * high * (1 - .15 * st) - 0, 70 * st)
            p["toeF"] = (0, .030 * st - .012 * smooth(.6, .78, t) * (1 - smooth(.8, 1, t)), k * high * .92, 30 * st)
            return p
        return (frames, fn)
    b.clips["walk_loop"] = leap(.055, .24, 16)
    b.clips["run_loop"] = leap(.120, .50, 15)
    b.speed["walk"], b.speed["run"] = .28 / (16 / FPS), .62 / (15 / FPS)

    def sing(t):
        k = max(0, sway(t, 2)) ** .5 if t < .75 else 0
        return {"loc": (0, 0, k * .006), "Body": (-14, 0, 0), "Chest": (-6 * k, 0, 0), "Head": (-10 * k - 6, 0, sway(t) * 10), "size": {"Throat": 1 + 1.05 * k}, "shut": smooth(.1, .4, k)}
    b.clips["sing_loop"] = (56, sing)

    def eat(t):
        k = pulse(t, .35, .05)
        return {"loc": (0, -.010 * k, 0), "Body": (6 * k, 0, 0), "Head": (12 * k - 4, 0, 0), "size": {"Throat": 1 + .5 * pulse(t, .55, .06)}, "shut": max(k, pulse(t, .55, .05))}
    b.clips["eat_loop"] = (60, eat)
    b.clips["sleep_loop"] = (96, lambda t: {"loc": (0, 0, -.014 + sway(t) * .0012), "Head": (6, 0, 0), "shut": 1, "size": {"Throat": 1.05 + .08 * sway(t)}})
    b.clips["pet_loop"] = (48, lambda t: {"loc": (0, 0, -.004), "Head": (-8 + 3 * sway(t), 10 + 6 * sway(t), 0), "shut": 1, "size": {"Throat": 1.2 + .15 * sway(t, 2)}})
    hf = leap(.10, 0, 30)[1]
    b.clips["happy"] = (30, hf)
    b.finish()


def bee():
    """One member of the Committee."""
    reset()
    m = MB("Bee")
    s = Soft(.0016, .006)
    s.egg((0, .010, .0), (.0125, .0170, .0120), "#f2b632")
    s.egg((0, -.012, .001), (.0105, .0100, .0100), "#e8a72a")
    s.egg((0, -.0225, .001), (.0085, .0075, .0085), "#3a2a2c")
    s.paint.append(lambda P, N, C: blend(C, "#3a2a2c", ramp(np.sin(P[:, 1] * 620 - 1.2), .15, .45) * (P[:, 1] > .001)))
    s.paint.append(lambda P, N, C: blend(C, "#fff0c0", ramp(P[:, 1], -.005, -.010) * (P[:, 1] > -.017)))
    s.build(m, "fur")
    for k in (1, -1):
        m.ball((k * .0062, -.0275, .003), (.0024, .0018, .0032), "#0c080c", 8, 6, mat="fur")
        m.ball((k * .0068, -.0290, .0046), (.0008, .0006, .0008), "#ffffff", 6, 5, mat="fur")
        a = Vector((k * .003, -.029, .008))
        m.tube([a, a + Vector((k * .003, -.006, .006)), a + Vector((k * .007, -.012, .006))], [.0006, .0005, .0007], "#3a2a2c", 4, 4, "fur")
        for dy, L in ((-.006, .026), (.003, .019)):
            a = Vector((k * .004, dy, .010))
            d = Vector((k * .80, .35, .52)).normalized()
            m.blade([a, a + d * L * .55, a + d * L], [.002, .0078 * L / .026, .003], "#eef6ff", "fur", up=(0, 1, -.3))
    m.build()
    export("bee", sub="animals")


ALL = {f.__name__: f for f in (pear, maybe, uncle, rumor, soon, tax, button, hurry, who, admiral, drama, bee)}


def build_all(names=None):
    for n in names or ALL:
        reset()
        ALL[n]()
