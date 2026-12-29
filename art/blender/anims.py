"""Every human animation.

A clip is a list of (frame, pose). A pose maps a bone to (lean, side, turn) in
degrees, measured in the body's own axes rather than each bone's:
  lean  + bends the trunk forward, and swings a hanging arm or leg back
  side  + tips the trunk to its left, and swings a hanging limb to the body's right
  turn  + turns towards the body's left
"loc" moves the hips (metres).

Feet and hands are usually not posed by angle at all. They are told where to go
and the knee or elbow follows (inverse kinematics), so feet stay planted while
the body breathes and hands really touch what they hold:
  Step=step(...)   where the sole of a foot rests
  Grab=grab(...)   where a hand goes, and which way palm and fingers point
  Curl=0..1        how closed the hand is, or five numbers: index, middle, ring, little finger, thumb
  Hand=(flex, side, turn)   an arm that hangs free: + bends the wrist towards the palm, + turns the palm down and
                   back. At 0 the palm looks at the thigh and the thumb leads, as it does in everybody who is not thinking about it.
  Lift=(degrees, 0, 0)  both shoulders up, or down

Whose movements these are is not decided here: see manners.py.

A name without _L/_R applies to both sides, mirrored. Distances are for a grown
person of ordinary height and are scaled to everyone else.
"""
import json

from lib import *

TRUNK = ["Hips", "Spine", "Chest", "Neck", "Head"]
LIMBS = ["UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot"]
PAIRS = set(LIMBS) | {"Step", "Grab", "Curl"}
LOOSE = {"UpperArm": (2, 15, 0), "LowerArm": (-14, 0, 0), "Curl": .16}
RAD = math.radians
POINT = (.02, .84, .90, .92, .72)         # one finger out
PINCH = (.52, .46, .34, .26, .55)         # something small between finger and thumb
FINGERS = ("Index", "Middle", "Ring", "Pinky")


def step(x=.086, y=.006, up=0.0, yaw=0.0, pitch=0.0, knee=(.16, -1, 0)):
    """Sole on the floor below (x, y). pitch + lifts the heel, - lifts the toes."""
    return ("sole", x, y, up, yaw, pitch, *knee)


def ankle(x, y, z, yaw=0.0, pitch=0.0, knee=(.16, -1, 0)):
    """For legs that are not standing: says where the ankle itself goes."""
    return ("ankle", x, y, z, yaw, pitch, *knee)


def grab(x, y, z, at="Chest", elbow=(.6, .7, -.5), fingers=None, palm=None, thumb=None, grip=False):
    """Hand to a point measured from a bone ("Chest", "Head", "Hips") or from the
    floor ("Root"). Give two of fingers/palm/thumb to aim the hand. With grip the
    point is the middle of the fist, not the wrist."""
    return ("grab", at, x, y, z, elbow, fingers, palm, thumb, grip)


def mirror(g):
    m = lambda v: None if v is None else (-v[0], v[1], v[2])
    if g[0] == "grab":
        return (*g[:2], -g[2], g[3], g[4], *(m(v) for v in g[5:9]), g[9])
    return (g[0], -g[1], g[2], g[3], -g[4], g[5], -g[6], g[7], g[8])


def other(b, r):
    return r if b == "Curl" else mirror(r) if b in ("Step", "Grab") else (r[0], -r[1], -r[2])


def P(base=LOOSE, **kw):
    """A pose: relaxed arms, planted feet, and the changes on top."""
    out = {}
    for src in (base, kw):
        for b, r in src.items():
            if b in PAIRS:
                out[b + "_L"], out[b + "_R"] = r, other(b, r)
            elif b[:-2] in PAIRS and b.endswith("_R") and b[:-2] in ("Step", "Grab"):
                out[b] = mirror(r)           # right hands and feet are written as if they were left ones
            else:
                out[b] = r
    return out


def flip(p):
    """The same pose seen in a mirror."""
    out = {}
    for b, r in p.items():
        if b == "loc":
            out[b] = (-r[0], r[1], r[2])
        elif b[-2:] in ("_L", "_R"):
            out[b[:-2] + {"_L": "_R", "_R": "_L"}[b[-2:]]] = other(b[:-2], r)
        else:
            out[b] = (r[0], -r[1], -r[2])
    return out


def rot(x, y, z):
    return Matrix.Rotation(RAD(z), 3, "Z") @ Matrix.Rotation(RAD(x), 3, "X") @ Matrix.Rotation(RAD(y), 3, "Y")


def frame3(a, b):
    """Right-handed axes from a direction and a second one roughly across it."""
    a = Vector(a).normalized()
    b = Vector(b)
    b = (b - a * b.dot(a))
    b = b.normalized() if b.length > 1e-6 else a.orthogonal().normalized()
    return Matrix((a, b, a.cross(b))).transposed()


class Figure:
    """Measurements of one skeleton, and the solver that poses it."""

    def __init__(s, rig, body=None, exact=False):
        s.body = None
        bones = rig.data.bones
        s.rest = {b.name: b.matrix_local.to_3x3() for b in bones}
        h = s.h = {b.name: b.head_local.copy() for b in bones}
        s.parent = {b.name: b.parent.name if b.parent else None for b in bones}
        up, lo = h["LowerArm_L"] - h["UpperArm_L"], h["Hand_L"] - h["LowerArm_L"]
        s.arm = (up.length + lo.length) / .445
        s.k = h["UpperLeg_L"].z / .859
        s.thigh = (h["LowerLeg_L"] - h["UpperLeg_L"]).length
        s.shin = (h["Foot_L"] - h["LowerLeg_L"]).length
        s.hip = h["UpperLeg_L"].z
        # Angles in the poses were drawn for arms hanging 27 degrees out and
        # straight; measure how this body's arms really hang.
        a_up, a_lo = (math.degrees(math.atan2(v.x, -v.z)) for v in (up, lo))
        fwd = math.degrees(math.atan2(-lo.y, -lo.z)) - math.degrees(math.atan2(-up.y, -up.z))
        s.fix = {"UpperArm": (0, a_up - 25, 0), "LowerArm": (fwd * .5, -(a_up - a_lo) * .75, 0)}
        s.head = rig.data.get("head", 1.0)
        s.hand, s.digits, s.flat, knuckle = {}, {}, {}, {}
        for n, m in (("_L", 1), ("_R", -1)):
            k = rig.data["hand" + n]
            knuckle[n], tip, thumb = (Vector(k[i:i + 3]) for i in (0, 3, 6))
            f = (tip - h["Hand" + n]).normalized()
            t = thumb - h["Hand" + n]
            t = (t - f * t.dot(f)).normalized()
            s.hand[n] = (f, f.cross(t) * m, t)          # fingers, palm, thumb
            if m > 0:
                s.palm = max(0.0, (tip - h["Hand_L"]).length - .165)      # how much longer than an ordinary hand
            s.digits[n] = s.joints(n, h, bones)
            t = h["Index1" + n] - h["Pinky1" + n]
            t = (t - f * t.dot(f)).normalized()
            s.flat[n] = (f, f.cross(t) * m)
        s.tail = {b.name: b.tail_local.copy() for b in bones}
        s.skirts = {}
        for b in bones:
            if b.name.startswith("Skirt"):
                s.skirts.setdefault(b.name.rstrip("0123456789"), []).append(b.name)
        s.fist = {n: grip_point(h["Hand" + n], knuckle[n], s.hand[n][1]) for n in ("_L", "_R")}
        s.bum, s.inward = .095 * s.arm, 90
        if body and not exact:                      # Sym and Vima are who the poses were measured on
            s.body, s.usual = body.girth(), usual()
            lo, hi, g = s.body
            hips = max(g[i][j] for i in range(5) for j in (17, 18, 19))
            s.inward = 25 - math.degrees(math.atan2(hips + .062 * s.arm - h["UpperArm_L"].x, .40 * s.arm))
            s.bum *= max(1, min(1.35, hips / (.175 * s.arm)))

    def joints(s, n, h, bones):
        """The axis every finger bends round, and how far it has to come to lie beside its neighbours."""
        f0, p0, t0 = s.hand[n]
        out = {}
        flat = lambda v: (v - p0 * v.dot(p0)).normalized()
        way = {f: flat(h[f + "2" + n] - h[f + "1" + n]) for f in FINGERS}
        for f in FINGERS:
            d, mid = way[f], way["Middle"]
            out[f] = (d.cross(p0).normalized(), math.atan2(d.cross(mid).dot(p0), d.dot(mid)))
        th = (h["Thumb3" + n] - h["Thumb1" + n]).normalized()
        out["Thumb"] = (th.cross(-t0 * .85 + p0 * .55).normalized(), t0.cross(p0).normalized(), th.cross(f0).normalized())
        return out

    def curl(s, n, c, put):
        """A hand closes from the little finger, and the thumb lies down on top."""
        c = c if isinstance(c, (tuple, list)) else (c,) * 5
        turn = lambda deg, ax: Matrix.Rotation(RAD(deg), 3, ax)
        p0 = s.hand[n][1]
        for f, x, lazy in zip(FINGERS, c, (-.32, -.08, .10, .20)):
            x = max(0.0, x)
            x *= 1 + lazy * max(0, 4 * x * (1 - x))
            ax, side = s.digits[n][f]
            put(f"{f}1{n}", turn(72 * x, ax) @ Matrix.Rotation(side * .85 * smooth(.0, .22, x), 3, p0))
            put(f"{f}2{n}", turn(96 * x ** .85, ax))
            put(f"{f}3{n}", turn(56 * x, ax))
        x = max(0.0, c[4])
        ax, over, beside = s.digits[n]["Thumb"]
        put("Thumb1" + n, turn(34 * x, over) @ turn(9 * x, ax) @ turn(13 * smooth(0, .25, x), beside))
        put("Thumb2" + n, turn(34 * x, ax))
        put("Thumb3" + n, turn(50 * x, ax))

    def easy_hand(s, n, U, Lw, r):
        """The hand of an arm that hangs or swings: it goes on where the forearm points, the thumb leads."""
        m = 1 if n == "_L" else -1
        d = Lw @ (s.h["Hand" + n] - s.h["LowerArm" + n]).normalized()
        inward = Matrix.Rotation(RAD((16 + r[2] * m) * m), 3, d) @ (U @ Vector((-m, 0, 0)))
        f0, p0 = s.flat[n]
        A = frame3(d, inward)
        flex = A @ Matrix.Rotation(RAD(r[0]), 3, "Z") @ Matrix.Rotation(RAD(r[1] * m), 3, "Y")
        return flex @ frame3(f0, p0).transposed()

    def wrist(s, n, Lw, H, free):
        """Palms turn in the forearm, not in the wrist; and a wrist has its limits."""
        ax = (s.h["Hand" + n] - s.h["LowerArm" + n]).normalized()
        q = (Lw.transposed() @ H).to_quaternion()
        if q.w < 0:
            q.negate()
        tw = Quaternion((q.w, *(ax * Vector((q.x, q.y, q.z)).dot(ax)))).normalized()
        sw = q @ tw.inverted()
        far, most = math.degrees(sw.angle), 72
        s.strain = max(s.strain, (far, math.degrees(tw.angle)))
        if free and far > most:
            sw = Quaternion().slerp(sw, most / far)
            H = Lw @ (sw @ tw).to_matrix()
        return Lw @ Quaternion().slerp(tw, .55).to_matrix(), H

    strain = (0, 0)

    def effort(s, n, Lw, H):
        ax = (s.h["Hand" + n] - s.h["LowerArm" + n]).normalized()
        q = (Lw.transposed() @ H).to_quaternion()
        if q.w < 0:
            q.negate()
        tw = Quaternion((q.w, *(ax * Vector((q.x, q.y, q.z)).dot(ax)))).normalized()
        a, b = math.degrees((q @ tw.inverted()).angle), abs((math.degrees(tw.angle) + 180) % 360 - 180)
        return (a / 34) ** 2 + (b / 62) ** 2

    def comfort(s, n, up, lo, hd, P0, goal, pole, aim, spin):
        """Where the elbow goes when nobody tells it: a little to every side is tried, and what bends the wrist
        least counts most. A second hand on a handle may also turn round the handle."""
        ax = (goal - P0).normalized()
        th = aim @ s.hand[n][2]
        best = lambda rows: sum(v * w for v, w in rows) / sum(w for _, w in rows)
        for _ in range(2 if spin else 1):
            rows = []
            for a in range(-60, 61, 12):
                u, l = s.bend(up, lo, hd, P0, goal, Matrix.Rotation(RAD(a), 3, ax) @ pole, -1)
                rows.append((a, math.exp(-(s.effort(n, l, aim) + (a / 46) ** 2) * 1.6)))
            turned = Matrix.Rotation(RAD(best(rows)), 3, ax) @ pole if sum(w for _, w in rows) > 1e-30 else pole
            if not spin or _:
                break
            u, l = s.bend(up, lo, hd, P0, goal, turned, -1)
            cost = [(a, s.effort(n, l, Matrix.Rotation(RAD(a), 3, th) @ aim) + (a / 90) ** 2) for a in range(-100, 101, 20)]
            low = min(c for _, c in cost)
            aim = Matrix.Rotation(RAD(best([(a, math.exp(-(c - low) * 1.2)) for a, c in cost])), 3, th) @ aim
        return aim, turned

    def drop(s, height):
        """loc.z that brings the hip joints to a height above the floor (metres, already scaled)."""
        return (height - s.hip) / s.k

    def around(s, goal, X, D, hold):
        """A hand that rests on somebody's trunk rests on this trunk, however round it is."""
        b = "Chest" if (goal - X["Chest"]).dot(D["Chest"] @ Z) > -.12 * s.arm else "Hips"
        q = s.h[b] + D[b].transposed() @ (goal - X[b])
        lo, hi, g = s.body
        t = (q.z - lo) / (hi - lo)
        if t < -.40 or t > 1.12:
            return goal
        a, d = math.atan2(q.x, -q.y), math.hypot(q.x, q.y)
        mine, theirs = sample2(g, t, a), sample2(s.usual[2], t, a) * s.arm
        near = smooth(.26 * s.arm, .07 * s.arm, d - theirs)
        far = d + (max(-.03, mine - theirs) * near if hold else 0)
        far = max(far, mine + (.016 if hold else .056 + 1.6 * max(0, mine - theirs)) +      # a fist with a broom in it needs more room than a palm
                  (.030 if t < .15 else 0) * near)
        k = smooth(-.40, -.20, t) * smooth(1.12, .95, t)
        far = lerp(d, far, k)
        return X[b] + D[b] @ (Vector((math.sin(a) * far, -math.cos(a) * far, q.z)) - s.h[b])

    # ------------------------------------------------------------------ solving
    def solve(s, pose):
        """Local rotation of every bone, plus where the hips went."""
        h, D, X, Q = s.h, {"Root": Matrix.Identity(3)}, {"Root": Vector()}, {}

        def put(b, B):
            p = s.parent[b]
            D[b], X[b], Q[b] = D[p] @ B, X[p] + D[p] @ (h[b] - h[p]), B
        loc = Vector(pose.get("loc", (0, 0, 0))) * s.k
        put("Hips", rot(*pose.get("Hips", (0, 0, 0))))
        X["Hips"] += loc
        for b in TRUNK[1:]:
            put(b, rot(*pose.get(b, (0, 0, 0))))
        for n in ("_L", "_R"):
            s.leg(n, pose, D, X, Q, put)
            s.limb_arm(n, pose, D, X, Q, put)
        for chain in s.skirts.values():
            s.skirt(chain, D, X, Q, put)
        return Q, loc

    def skirt(s, chain, D, X, Q, put):
        """Hanging cloth goes along with the thighs, then the shins, and lies down
        where it meets the floor. The game adds the swinging on top of this."""
        q = s.h[chain[0]] - s.h["Hips"]
        a = math.atan2(q.x, -q.y)                          # 0 in front, + towards the left
        front = (.5 + .5 * math.cos(a)) ** .8
        left = .5 + .5 * max(-1, min(1, q.x / .07))
        both = lambda bone: blend(Q[bone + "_R"], Q[bone + "_L"], left)
        thigh, shin = blend(Matrix.Identity(3), both("UpperLeg"), front), blend(Matrix.Identity(3), both("LowerLeg"), front)
        hip, knee = s.h["UpperLeg_L"].z, s.h["LowerLeg_L"].z
        for b in chain:
            z = s.tail[b].z
            want = D["Hips"] @ blend(Matrix.Identity(3), thigh, smooth(hip + .06, hip - .14, z)) @ blend(Matrix.Identity(3), shin, smooth(knee + .08, knee - .10, z))
            p = s.parent[b]
            at = X[p] + D[p] @ (s.h[b] - s.h[p])
            d = want @ (s.tail[b] - s.h[b])
            room = .018 - at.z
            if d.z < room:
                flat = Vector((d.x, d.y, 0)) + (D["Hips"] @ Vector((q.x, q.y, 0))) * Vector((1, 1, 0)).length * .6
                flat.z = 0
                flat = flat.normalized() if flat.length > 1e-5 else Vector((0, 1, 0))
                up = max(room, -d.length * .98)
                e = flat * math.sqrt(max(1e-8, d.length ** 2 - up ** 2)) + Vector((0, 0, up))
                want = d.rotation_difference(e).to_matrix() @ want
            put(b, D[p].transposed() @ want)

    def bend(s, a, b, c, P0, goal, pole, back):
        """Two-bone limb a-b-c from P0 to goal. Returns both absolute rotations."""
        u1, u2 = s.h[b] - s.h[a], s.h[c] - s.h[b]
        l1, l2 = u1.length, u2.length
        d = goal - P0
        L = max(abs(l1 - l2) * 1.02 + .01, min(d.length, (l1 + l2) * .9985))
        d = d.normalized() if d.length > 1e-6 else Vector((0, 0, -1))
        p = Vector(pole)
        p = p - d * p.dot(d)
        p = p.normalized() if p.length > 1e-5 else d.orthogonal().normalized()
        q = (l1 * l1 - l2 * l2 + L * L) / (2 * L)
        K = P0 + d * q + p * math.sqrt(max(0, l1 * l1 - q * q))
        hinge = p.cross(d)
        h0 = u1.cross(Vector((0, back, 0)))
        return tuple(frame3(w, hinge) @ frame3(u, h0).transposed() for w, u in ((K - P0, u1), (P0 + d * L - K, u2)))

    def foot_goal(s, n, g):
        kind, x, y, z, yaw, pitch = g[:6]
        turn = Matrix.Rotation(RAD(yaw), 3, "Z")
        F = turn @ Matrix.Rotation(RAD(pitch), 3, "X")
        at = Vector((x, y, z)) * s.k
        if kind == "sole":             # roll over the ball of the foot, or over the heel
            A, ball = s.h["Foot" + n], s.h["Toes" + n]
            piv = Vector((ball.x, ball.y, 0)) if pitch > 0 else Vector((A.x, A.y + .045 * s.k, 0))
            at += turn @ (piv - Vector((A.x, A.y, 0))) + F @ (A - piv)
        return at, F

    def leg(s, n, pose, D, X, Q, put):
        up, lo, ft = "UpperLeg" + n, "LowerLeg" + n, "Foot" + n
        g = pose.get("Step" + n)
        w = pose.get("w:Step" + n, 1.0 if g else 0.0)
        fk = [rot(*pose.get(b, (0, 0, 0))) for b in (up, lo, ft)]
        if w > 0:
            at, F = s.foot_goal(n, g)
            P0 = X["Hips"] + D["Hips"] @ (s.h[up] - s.h["Hips"])
            U, Lw = s.bend(up, lo, ft, P0, at, g[6:9], 1)
            ik = [D["Hips"].transposed() @ U, U.transposed() @ Lw, Lw.transposed() @ F]
            fk = [blend(a, b, w) for a, b in zip(fk, ik)]
        for b, B in zip((up, lo, ft), fk):
            put(b, B)
        put("Toes" + n, rot(-min(38, max(0, g[5]) * .75) * w, 0, 0) if g and g[0] == "sole" else rot(0, 0, 0))

    def limb_arm(s, n, pose, D, X, Q, put):
        m = 1 if n == "_L" else -1
        cl, up, lo, hd = "Shoulder" + n, "UpperArm" + n, "LowerArm" + n, "Hand" + n
        r = {b: pose.get(b, (0, 0, 0)) for b in (up, lo, hd)}
        for b, f in (("UpperArm", s.fix["UpperArm"]), ("LowerArm", s.fix["LowerArm"])):
            a = r[b + n]
            in_ = min(a[1] * m, s.inward) * m if b == "UpperArm" else a[1]      # arms hang beside the hips, not in them
            r[b + n] = (a[0] + f[0], in_ + f[1] * m, a[2])
        C = D["Chest"]
        fk = [C @ rot(*r[up])]
        fk.append(fk[0] @ rot(*r[lo]))
        fk.append(s.easy_hand(n, fk[0], fk[1], r[hd]))
        g, w = pose.get("Grab" + n), pose.get("w:Grab" + n, 0.0)
        f0, p0, t0 = s.hand[n]
        lift = pose.get("Lift", (0, 0, 0))[0]
        clav = rot(0, -lift * m, 0)
        for turn in range(2):
            U, Lw, H = fk
            if w > 0:
                at, x, y, z, elbow, fingers, palm, thumb, grip = g[1:]
                B = D[at]
                k = s.k if at == "Root" else s.head if at == "Head" else s.arm
                goal = X[at] + B @ (Vector((x, y, z)) * k)
                aim = None
                if fingers or palm or thumb:
                    f, p, t = (None if v is None else B @ Vector(v) for v in (fingers, palm, thumb))
                    if f is None:
                        f = t.cross(p) if m > 0 else p.cross(t)
                    if p is None:
                        p = f.cross(t) * m
                    aim = frame3(p, f) @ frame3(p0, f0).transposed()
                if s.body and at == "Head" and aim:           # a big hand starts further back
                    goal -= aim @ s.hand[n][0] * s.palm * .75 - aim @ s.hand[n][1] * -.10 * s.palm
                if s.body and at != "Head":
                    goal = s.around(goal, X, D, at != "Root")
                if grip and aim:
                    goal -= aim @ (s.fist[n] - s.h[hd])
                    if s.body and at == "Root":
                        goal = s.around(goal, X, D, False)
                P0 = X["Chest"] + C @ (s.h[cl] - s.h["Chest"] + clav @ (s.h[up] - s.h[cl]))
                pole = B @ Vector(elbow)
                if aim:
                    aim, pole = s.comfort(n, up, lo, hd, P0, goal, pole, aim, grip and n == "_L" and (pose.get("Grab_R") or [0])[-1] is True)
                u, l = s.bend(up, lo, hd, P0, goal, pole, -1)
                aim = aim or s.easy_hand(n, u, l, r[hd])
                U, Lw, H = blend(U, u, w), blend(Lw, l, w), blend(H, aim, w)
            v = C.transposed() @ U @ (s.h[lo] - s.h[up]).normalized()
            clav = rot(0, -lift * m - 24 * m * max(0, min(1.25, v.z + .30)), -13 * m * max(0, -v.y - .15))
        Lw, H = s.wrist(n, Lw, H, not (w > 0 and g[9]))
        put(cl, clav)
        put(up, D[cl].transposed() @ U)
        put(lo, U.transposed() @ Lw)
        put(hd, Lw.transposed() @ H)
        s.curl(n, pose.get("Curl" + n, .16), put)


def usual():
    """The trunk that the poses were drawn for."""
    if not hasattr(usual, "it"):
        from body import Body
        usual.it = Body(.45).girth()
    return usual.it


def sample2(g, t, a):
    i, j = (max(-.25, min(1, t)) + .25) / 1.25 * 12, (a + math.pi) / TAU * 24
    i0, j0 = min(11, int(i)), int(j) % 24
    u, v = i - i0, j - int(j)
    row = lambda k: lerp(g[k][j0], g[k][(j0 + 1) % 24], v)
    return lerp(row(i0), row(i0 + 1), u)


def grip_point(wrist, knuckle, palm):
    return wrist.lerp(knuckle, .90) + palm * .024


def blend(a, b, w):
    return b if w >= 1 else a if w <= 0 else a.to_quaternion().slerp(b.to_quaternion(), w).to_matrix()


# ==================================================================== movement
def carried(kind, c=0.0):
    """Hands that have something better to do than swing: the pose, and which arms are left over."""
    from manners import HANDS, limbs
    one = {"strap": "_L", "pocket": "_L", "one_skirt": "_L", "one_back": "_L"}
    src = {"one_skirt": "skirt"}.get(kind, kind)
    if kind == "swing":
        return {}, ("_L", "_R")
    if kind == "wings":
        return {}, ()
    h = limbs(HANDS[src])
    if kind in one:
        return {b: r for b, r in h.items() if b.endswith("_L") and b[0] in "GC"}, ("_R",)
    return {b: r for b, r in h.items() if b[0] in "GC"}, ()


def load_steps(F, keys):
    """Make room for both legs before solving them. Otherwise a wide stride or a
    short shin leaves the heel hanging in midair at the instant of contact."""
    frames = len(keys) - 1
    need = []
    length = (F.thigh + F.shin) * .996    # knees still slightly bent under load
    for i, pose in keys[:-1]:
        h = F.h["Hips"]
        at = h + Vector(pose["loc"]) * F.k
        hips = rot(*pose["Hips"])
        down = 0
        for n in ("_L", "_R"):
            g = pose["Step" + n]
            if g[3] >= .11:
                continue
            offset = at + hips @ (F.h["UpperLeg" + n] - h) - F.foot_goal(n, g)[0]
            reach = math.sqrt(max(0, length ** 2 - offset.x ** 2 - offset.y ** 2))
            down = max(down, (offset.z - reach) * smooth(.11, .065, g[3]) / F.k)
        need.append(down)
    # Spread the weight over the approach and release, wrapping through frame zero.
    for i, pose in keys:
        down = max(d * smooth(.23, 0, min(abs(i - j), frames - abs(i - j)) / frames) for j, d in enumerate(need))
        x, y, z = pose["loc"]
        pose["loc"] = (x, y, z - down)
    return keys


def walk(F, frames=24, speed=1.45, swing=24, lift=.05, sway=.016, bob=.013, bounce=0.0, stoop=0, roll=1.0, width=.066, toes=3, arms=13, bent=-22, hand=7, nod=0,
         duty=.55, heel=-21, push=50, twist=1.0, carry="swing", hop=0.0, tip=0.0, sink=0.0, limp=0.0, tiltw=0.0, post=None):
    """One foot rolls heel to toe while the other swings; matched to the ground. The weight
    leads, the shoulders answer the hips, and forearm and hand come after the arm.

    frames: how long two steps take. stoop: bent forward. roll: how much hips and shoulders tip, twist: how much
    they turn against each other. toes: feet turned out. arms: held in, bent: at the elbow. heel, push: how the
    foot lands and leaves. hop: metres off the ground in every step. tip: never puts the heels down. limp: one
    side is slower than the other. carry: what the hands do meanwhile."""
    stride = speed * frames / 24
    duty = min(duty, .90 / stride)
    front = -.412 * duty * stride
    held, free = carried(carry)
    post = post or {}

    def foot(p):
        p %= 1
        if p < duty:
            y = front + stride * p
            pitch = heel * (1 - smooth(0, .10, p)) + push * smooth(duty * .50, duty + .035, p) ** 1.45
            return y, 0, max(tip, pitch) if tip else pitch
        t = (p - duty) / (1 - duty)
        # Match ground speed at both ends, including the little sweep back before the heel lands.
        y = front + stride * (p - smooth(0, 1, t))
        top = push * 1.06
        pitch = lerp(max(tip, push * .96), top, smooth(0, .22, t)) if t < .22 else lerp(top, max(tip, heel) if tip else heel, smooth(.22, .86, t))
        return y, lift * math.sin(math.pi * t) ** 1.35 * (.92 - .5 * t), pitch
    wave = lambda x: math.cos(TAU * x)
    keys = []
    for i in range(frames + 1):
        p = i / frames
        c, s = wave(p), math.sin(TAU * p)
        late, later = wave(p - .035), wave(p - .06)
        up = -math.cos(2 * TAU * (p - .06)) + bounce * .45 * math.cos(4 * TAU * (p - .02))
        air = hop * max(0, math.cos(2 * TAU * (p - duty * .5 - .02))) ** .8 if hop else 0
        drag = limp * math.sin(TAU * (p - .1))
        k = dict(loc=(sway * math.sin(TAU * (p - .06)), -.010, -.016 - sink + .72 * bob * up + air - .012 * drag + (.045 if tip else 0)),
                 Hips=(3 + stoop * .25 + .8 * math.cos(2 * TAU * (p - .02)), -3.2 * s * roll, -7.5 * c * twist), Spine=(1 + stoop * .35, 2.0 * s * roll, 5 * late * twist),
                 Chest=(1 + stoop * .40 - .9 * math.cos(2 * TAU * (p - .10)) + 2.5 * drag, 1.9 * s * roll, 8 * later * (.7 + .3 * roll) * twist),
                 Neck=(-1 - stoop * .3, 0, -4 * later * twist), Head=(-3 - stoop * .4 + (.9 + nod) * math.cos(2 * TAU * (p - .15)), (-.7 * roll + tiltw) * s, -4.5 * later * twist), **held)
        for b, r in post.items():
            if b in ("Neck", "Head", "Lift"):
                k[b] = tuple(x + y * .6 for x, y in zip(k.get(b, (0, 0, 0)), r))
        for n, q, m in (("_L", p, 1), ("_R", p + .5, -1)):
            y, z, pitch = foot(q)
            a, fore, wrist = wave(q - .02), wave(q - .09), wave(q - .17)
            k["Step" + n] = step(width, y, z + air, toes, pitch, (.05 + toes * .008, -1, 0))
            if n in free:
                k["UpperArm" + n] = (1 - stoop * .5 + swing * .73 * (a if a > 0 else a * .78), (arms - .7 - abs(a) * swing * .08) * m, 0)
                k["LowerArm" + n] = (bent * .62 - swing * .20 * (1 - fore), 0, (-13 + 4 * fore) * m)
                k["Hand" + n] = (4 - hand * .6 * wrist, hand * .65 * m * wave(q - .20), (6 + 4 * wrist) * m)
                k["Curl" + n] = .23 - .065 * wrist
        keys.append((i, P(**k)))
    return load_steps(F, keys)


def run(F, frames=16, stride=2.75, duty=.26, lean=0, swing=44, high=1.0, fold=-82, width=.055, spread=14, roll=1.0, carry="swing", heavy=1.0, sprint=False):
    """spread: arms in towards the body, or (below 0) away from it. heavy: how far the hips fall at every step."""
    reach = stride / 2.75
    duty = min(duty, .75 / stride)
    front = -.249 * reach ** .60
    held, free = carried(carry)
    # Heel folds up behind the seat, knee comes through first, then the lower leg
    # reaches out and starts pulling back before landing. Horizontal speed at both
    # joins equals the ground speed in the planted part of this stride.
    back = front + stride * duty
    # These are distances from the sole. Rolling over the ball already raises
    # the ankle, so the heel peaks *behind* the hip and descends before passing it.
    out = -front + .073 * reach
    drive = .045 if sprint else 0
    land = -3 if sprint else -7
    flight = Curve([0, .15, .29, .41, .54, .67, .78, .90, 1], [
        (back, 0, 52), (back + .126 * reach, .133 + drive, 75), (.54 * reach, .19 + drive, 81),
        (.36 * reach, .187 + drive, 70), (.126 * reach, .106 + drive, 45),
        (-.095 * reach, .058 + drive, 16), (-out * .76, .043 + drive * .68, 0),
        (-out, .043 + drive * .33, land), (front, 0, land)], False)
    flight.ms[0] = (stride * (1 - duty), .92, 134)
    flight.ms[-1] = (stride * (1 - duty), -.78, 0)

    def foot(p):
        p %= 1
        if p < duty:
            return front + stride * p, 0, land * (1 - smooth(0, duty * .29, p)) + 52 * smooth(.39, 1, p / duty) ** 1.45
        t = (p - duty) / (1 - duty)
        y, up, pitch = flight(t)
        return y, up * high, pitch
    wave = lambda x: math.cos(TAU * x)
    keys = []
    for i in range(frames + 1):
        p = i / frames
        c, s, late = wave(p + .075), math.sin(TAU * (p + .04)), wave(p + .035)
        load = math.cos(2 * TAU * (p - duty * .49))
        k = dict(loc=(.014 * s * roll, -.009, -.039 - .009 * (heavy - 1) - .031 * heavy * load),
                 Hips=(5 + lean * .32 + .95 * load, -2.5 * s * roll, -8 * c),
                 Spine=(3 + lean * .27, 1.6 * s * roll, 7 * c), Chest=(2 + lean * .23 - .85 * heavy * math.cos(2 * TAU * (p - .15)), 1.9 * s * roll, 10 * late),
                 Neck=(-3 - lean * .3, 0, -4 * late), Head=(-5 - lean * .4 + .95 * math.cos(2 * TAU * (p - .2)), -.6 * s, -5 * late), **held)
        for n, q, m in (("_L", p, 1), ("_R", p + .5, -1)):
            y, z, pitch = foot(q)
            a, fore = wave(q + .055), wave(q - .015)
            k["Step" + n] = step(width, y, z, 0, pitch, (.03, -1, 0))
            if carry == "wings":
                k["UpperArm" + n] = (6 + 5 * a, (-66 + 9 * s * m) * m, 0)
                k["LowerArm" + n] = (-9, 0, 0)
                k["Hand" + n] = (-12, 0, 60 * m)
                k["Curl" + n] = .02
            elif n in free:
                k["UpperArm" + n] = (1.5 + swing * .72 * a - lean * .37, (spread + 2.0 - 1.2 * a) * m, 0)
                k["LowerArm" + n] = (fold - 9 + 5 * fore, 0, (-25 + 4 * fore if spread > -30 else -8) * m)
                k["Hand" + n] = (6 - 5 * wave(q - .2), 6 * m * wave(q - .17), (8 if spread > -30 else 45) * m)
                k["Curl" + n] = .65 - .08 * wave(q - .22) if spread > -30 else .06
        keys.append((i, P(**k)))
    return load_steps(F, keys)


def paces(F, m):
    """Metres a second at which these feet do not slide, for the game."""
    w, r = m["walk"], m["run"]
    rf, rs = r.get("frames", 16), r.get("stride", 2.75)
    return dict(walk=w["speed"] * F.k, run=rs * 24 / rf * F.k, sprint=rs * 1.16 * 24 / max(9, rf - 2) * F.k)


# ==================================================================== the clips
def waltz(lead, frames=120, A=.19, S=.16):
    """A box step on the spot, six beats: one leads, the other does the same half a turn later,
    so two people facing each other always move together. The hands wait for the other's."""
    keys = []
    for i in range(0, frames + 1, 5):
        u = (i / frames + (0 if lead else .5)) % 1 * 6
        if i == frames:
            u = 0 if lead else 3
        e = lambda a, b: smooth(a, b, u)
        hop = lambda a: math.sin(math.pi * (u - a) / .9) if a < u < a + .9 else 0
        cx, cy = -S * (e(1, 2) - e(4, 5)) + S / 2, -A * (e(0, 1) - e(3, 4)) + A / 2
        v, way = u % 3, 1 if u < 3 else -1
        rise = smooth(.6, 1.7, v) * (1 - smooth(2.45, 3, v))
        k = dict(loc=(cx, cy, -.050 + .044 * rise), Hips=(0, 0, 3 * way * rise), Spine=(1, 3.2 * way * rise, -1.5 * way * rise), Chest=(-3 if lead else -5, 2.6 * way * rise, 0),
                 Neck=(1, 0, 0), Head=(7, 5, 5) if lead else (-4, 7, 9),
                 Step_L=step(.075 - S * (e(2, 2.9) - e(4, 4.9)) + S / 2, -A * (e(0, .9) - e(4, 4.9)) + A / 2, .030 * (hop(0) + hop(2) + hop(4)), 5, 20 * rise),
                 Step_R=step(.075 + S * (e(1, 1.9) - e(5, 5.9)) - S / 2, -A * (e(1, 1.9) - e(3, 3.9)) + A / 2, .030 * (hop(1) + hop(3) + hop(5)), 5, 20 * rise))
        if lead:            # her hand lies in his left one, his right one is on her back
            k.update(Grab_L=grab(.280, -.190, .085, elbow=(.55, .35, -1), fingers=(.30, -.62, .72), palm=(-.15, -.62, .72)), Curl_L=.30,
                     Grab_R=grab(.166, -.385, -.050, elbow=(1, -.1, -.45), fingers=(-.45, -.86, .12), palm=(-.86, .45, 0)), Curl_R=.24)
        else:               # and hers is on his shoulder
            k.update(Grab_R=grab(.346, -.185, .115, elbow=(.55, .35, -1), fingers=(.45, -.80, .14), palm=(.05, -.10, -1)), Curl_R=.34,
                     Grab_L=grab(.160, -.322, .222, elbow=(1, -.1, -.55), fingers=(-.05, -.97, -.10), palm=(0, .10, -1)), Curl_L=.26)
        keys.append((i, P(**k)))
    return keys


def stance(kind):
    """How somebody stands when nothing is happening. It says a lot about them."""
    w = dict(loc=(-.020, .004, -.010), Hips=(0, 3, 5), Spine=(0, -2.5, -2), Chest=(-1, -2, -2), Head=(1, 1.5, -1),
             Step_L=step(.128, -.050, 0, 13, 0, (.28, -1, 0)), Step_R=step(.080, .016, 0, 3),
             UpperArm_L=(-3, 13, 0), LowerArm_L=(-24, 0, -6), UpperArm_R=(5, -14, 0), LowerArm_R=(-15, 0, 4))
    more = {
        "loose": {},
        "strap": dict(Grab_L=grab(.092, -.158, .028, elbow=(.8, .25, -.9), fingers=(-.72, .10, .68), palm=(.1, 1, .1)), Curl_L=.72),
        "soft": dict(Hips=(0, 2, 3), Grab_L=grab(.030, -.170, -.215, elbow=(1, .55, -.1), fingers=(-.72, -.10, -.66), palm=(-.2, .9, -.3)), Curl_L=.22,
                     Grab_R=grab(.026, -.194, -.222, elbow=(1, .55, -.1), fingers=(-.72, -.06, -.66), palm=(-.2, .9, -.3)), Curl_R=.25),
        "clasp": dict(Hips=(0, 1, 2), Grab_L=grab(.034, -.176, -.196, elbow=(1, .45, -.35), fingers=(-.93, -.18, -.32), palm=(-.10, .90, .42)), Curl_L=.52,
                      Grab_R=grab(.030, -.208, -.186, elbow=(1, .45, -.35), fingers=(-.93, .10, -.34), palm=(-.10, .94, -.30)), Curl_R=.58),
        "proud": dict(Grab=grab(.172, -.055, -.155, elbow=(1, .35, .05), fingers=(-.35, -.70, -.55), palm=(-1, .1, 0)), Curl=.30, Chest=(-4, -2, -2), Head=(-3, 1.5, -1)),
        "fold": dict(Grab_L=grab(-.070, -.222, .040, elbow=(1, -.15, -.50), fingers=(-.86, .50, .10), palm=(.42, .90, 0)), Curl_L=.46,
                     Grab_R=grab(-.052, -.158, .004, elbow=(1, -.05, -.60), fingers=(-.90, .36, .24), palm=(.30, .95, .1)), Curl_R=.30),
        "behind": dict(Grab_L=grab(.035, .175, -.215, elbow=(1, .6, .1), fingers=(-.75, .05, -.62), palm=(0, 1, 0)), Curl_L=.35,
                       Grab_R=grab(.020, .195, -.200, elbow=(1, .6, .1), fingers=(-.75, .05, -.62), palm=(0, 1, 0)), Curl_R=.35, Chest=(-3, -2, -2)),
    }[kind]
    return {**w, **more}


def clips(F, kind="loose", who=""):
    H = lambda metres: F.drop(metres * F.k)
    S = stance(kind)
    import manners
    m = manners.of(who)
    exact = who in ("sym", "vima", "")
    plain = stance("loose") if exact else manners.standing(m, "hang")
    legs = {k: v for k, v in plain.items() if k in ("loc", "Hips", "Step_L", "Step_R")}
    lean = lambda k: k if exact else {b: add(m["post"][b], r) if b in TRUNK and b in m["post"] else r for b, r in k.items()}
    up = lambda **k: P(**{**plain, **lean(k)})      # standing at ease, doing something

    # Sitting on the ground with the knees up, arms resting across them.
    low = dict(loc=(0, .06, H(.112)), Hips=(-15, 0, 0), Spine=(15, 0, 0), Chest=(13, 0, 0), Neck=(-2, 0, 0), Head=(-9, 0, 0),
               Step_L=step(.100, -.400, 0, 6, 0, (.13, -1, .4)), Step_R=step(.118, -.445, 0, 9, 0, (.20, -1, .4)))
    ground = lambda **k: P(**{**low, **dict(Grab_L=grab(.010, -.420, .392, "Root", (1, .1, .25), fingers=(-.72, -.55, -.42), palm=(-.35, .35, -.85)), Curl_L=.30,
                                            Grab_R=grab(.032, -.446, .358, "Root", (1, .1, .25), fingers=(-.62, -.55, -.52), palm=(-.35, .35, -.85)), Curl_R=.34), **k})
    # Leaning back on the hands, one leg stretched out.
    lounge = lambda **k: P(**{**dict(loc=(0, -.02, H(.112)), Hips=(-27, 0, 0), Spine=(6, 0, 0), Chest=(7, 0, 0), Head=(4, 0, 0),
                                     Step_L=step(.110, -.440, 0, 8, 0, (.20, -1, .4)), Step_R=ankle(.120, -.770, .085, 16, -68, (.3, -.2, 1)),
                                     Grab=grab(.250, .285, .055, "Root", (.35, .9, .2), fingers=(.55, .80, -.12), palm=(0, -.1, -1)), Curl=.04), **k})
    # On a bench or a stool, 44 cm high.
    seat = lambda **k: P(**{**dict(loc=(0, .10, F.drop(.44 + F.bum)), Hips=(-5, 0, 0), Spine=(5, 0, 0), Chest=(3, 0, 0), Head=(-1, 0, 0), Step_L=step(.105, -.330, 0, 4), Step_R=step(.110, -.300, 0, 7),
                                   Grab=grab(.100, -.265, .608, "Root", (.8, .6, .1), fingers=(-.25, -.85, -.42), palm=(-.1, .1, -1)), Curl=.20), **k})
    # On one knee, reaching for the ground or the water.
    one_knee = dict(loc=(0, .03, F.drop(F.thigh + .052 * F.k)), Spine=(10, 0, 3), Chest=(9, 0, 2), Head=(2, 0, 0),
                    Step_L=step(.120, -.300, 0, 6, 0, (.22, -1, .3)), Step_R=ankle(.092, .425, .108, -4, 68, (0, -.8, -1)))
    kneel = lambda **k: P(**{**one_knee, **dict(Grab_L=grab(.115, -.330, .492, "Root", (.8, .5, 0), fingers=(-.45, -.75, -.40), palm=(-.1, 0, -1)), Curl_L=.22,
                                                Grab_R=grab(.060, -.420, .150, "Root", (.9, .5, .2), fingers=(.05, -.62, -.70), palm=(-.35, .45, -.55)), Curl_R=.20), **k})

    touch = lambda **k: P(**{**dict(loc=(0, .06, H(.300)), Hips=(14, 0, 0), Spine=(24, 0, 4), Chest=(22, -7, 10), Neck=(-9, 0, 0), Head=(-13, 0, -4),
                                    Step_L=step(.125, -.255, 0, 8, 0, (.34, -1, .3)), Step_R=ankle(.105, .160, .125, -2, 54, (.18, -1, -.4)),
                                    Grab_L=grab(.150, -.345, .445, "Root", (.9, .5, 0), fingers=(-.50, -.72, -.42), palm=(-.1, 0, -1)), Curl_L=.24,
                                    Grab_R=grab(.010, -.610, -.085, "Root", (.9, .4, .5), fingers=(-.10, -.99, -.03), palm=(0, 0, -1)), Curl_R=.03), **k})

    # Down on one knee, bent over something that lies in both hands.
    bent = lambda **k: P(**{**one_knee, **dict(Hips=(6, 0, 0), Spine=(16, 0, 0), Chest=(15, 0, 0), Neck=(8, 0, 0), Head=(14, 0, 0),
                                               Grab=grab(.092, -.428, .800, "Root", (.8, .5, -.2), fingers=(-.42, -.84, .34), palm=(-.30, -.05, .95)), Curl=.22), **k})
    # Something long and precious in the crook of the left arm.
    cradle = lambda **k: up(**{**dict(Grab_L=grab(-.050, -.250, -.120, elbow=(1, .35, -.55), fingers=(-.92, -.30, .20), palm=(.10, .30, .95)), Curl_L=.58,
                                      Grab_R=grab(.030, -.285, .020, elbow=(1, .15, -.75), fingers=(-.80, -.05, .60), palm=(.10, .98, .15)), Curl_R=.34, Head=(6, 3, 9), Chest=(-2, -1, 0)), **k})
    # Two of these, a hand's breadth apart, and their lips meet.
    kiss = lambda **k: up(**{**dict(Grab_L=grab(.092, -.300, .235, elbow=(.9, .2, -.8), fingers=(-.30, -.45, .84), palm=(-.92, .10, -.25)), Curl_L=.16,
                                    Grab_R=grab(.020, -.355, -.110, elbow=(1, .1, -.3), fingers=(-.86, .34, .12), palm=(0, 1, 0)), Curl_R=.16, Spine=(4, 0, 0), Chest=(1, 0, 0), Neck=(4, -8, 0), Head=(-3, 19, 0)), **k})

    # Something small in the right hand, on its way to the mouth and back.
    bite = lambda y, z, **k: up(**{**dict(Grab_R=grab(-.004, y, z, "Head", (.75, -.05, -1), fingers=(-.62, .22, .66), palm=(-.30, .92, -.20)), Curl_R=.40), **k})
    chew = lambda **k: up(**{**dict(Grab_R=grab(.060, -.265, -.235, "Head", (.8, .4, -.8), fingers=(-.45, -.45, .70), palm=(-.55, .60, .50)), Curl_R=.40), **k})

    def haft(x, y, z, a, apart=.30, side=1.0):
        """Both hands on a long handle: the right one at (x, y, z), the handle pointing along a."""
        a = Vector(a).normalized()
        q = Vector((x, y, z)) - a * apart
        return dict(Grab_R=grab(-x, y, z, "Root", (.9, .5, -.5), thumb=(-a.x, a.y, a.z), palm=(-side, .25, 0), grip=True),
                    Grab_L=grab(q.x, q.y, q.z, "Root", (.9, .5, -.5), thumb=tuple(a), palm=(-side, .25, 0), grip=True), Curl=.95)
    brace = dict(Step_L=step(.120, -.190, 0, 4), Step_R=step(.110, .130, 0, 16))
    wide = dict(Step_L=step(.150, -.080, 0, 8), Step_R=step(.150, .060, 0, 14))
    tool = lambda *a, **k: P(**{**brace, **haft(*a), **k})
    one = lambda x, y, z, thumb, palm=(-1, 0, 0), at="Root", elbow=(.9, .5, -.5): grab(x, y, z, at, elbow, thumb=thumb, palm=palm, grip=True)

    chin = grab(-.012, -.140, -.105, "Head", (.7, -.1, -1), fingers=(-.25, .30, .85), palm=(-.35, .75, -.25))
    under = grab(-.075, -.190, .010, elbow=(1, .1, -.7), fingers=(-.95, 0, .10), palm=(0, .55, .8))
    think = lambda **k: up(**{**dict(Grab_R=chin, Curl_R=.55, Grab_L=under, Curl_L=.25), **k})
    heart = grab(-.030, -.132, .060, elbow=(1, .1, -.8), fingers=(-.88, 0, .42), palm=(0, 1, .1))
    both = lambda x, y, z, **k: grab(x, y, z, elbow=(.8, .6, -.7), fingers=k.get("fingers", (-.15, -.95, .1)), palm=k.get("palm", (-.2, 0, 1)))
    sign = lambda **k: up(**{**dict(Grab=both(.11, -.27, .02, fingers=(-.35, -.75, .4), palm=(-.9, .2, 0)), Curl=.12), **k})
    leaf = lambda x, y, z: grab(x, y, z, elbow=(.9, .5, -.6), fingers=(-.45, -.62, .55), palm=(-.35, .75, .3))
    read = lambda **k: up(**{**dict(Grab_L=grab(.060, -.275, -.010, elbow=(.8, .5, -.7), fingers=(-.55, -.70, .30), palm=(-.45, .30, .85)), Curl_L=.38, Grab_R=leaf(.055, -.262, -.020), Curl_R=.20,
                                    Chest=(6, 0, 0), Neck=(4, 0, 0), Head=(14, 0, -2)), **k})
    shiver = lambda q: up(loc=(.0035 * q, 0, -.020), Hips=(4, 0, 0), Spine=(6, 0, 0), Chest=(8, 0, 1.0 * q), Neck=(4, 0, 0), Head=(9, .6 * q, -1.6 * q), UpperArm=(0, 0, 0), Curl=.30,
                          Grab_L=grab(-.078, -.206, .052 + .002 * q, elbow=(.9, -.15, -.62), fingers=(-.84, .52, .14), palm=(.44, .89, 0)),
                          Grab_R=grab(-.060, -.152, .012 - .002 * q, elbow=(.9, -.05, -.70), fingers=(-.88, .38, .28), palm=(.32, .94, .1)),
                          Step_L=step(.070, -.012, 0, 2, 0, (0, -1, 0)), Step_R=step(.070, .012, 0, 2, 0, (0, -1, 0)))
    lie = lambda **k: P(**{**dict(loc=(0, 0, H(.105)), Hips=(-90, 0, 0), Chest=(3, 0, 0), Neck=(6, 0, 0), Head=(8, 0, 0), UpperLeg=(0, -3, 0), LowerLeg=(2, 0, 0), Foot=(30, 0, 0),
                                  Grab_L=grab(.020, -.150, -.120, elbow=(1, .5, -.3), fingers=(-.85, .1, -.35), palm=(0, 1, 0)), Grab_R=grab(.060, -.140, -.040, elbow=(1, .5, -.3), fingers=(-.85, .1, -.2), palm=(0, 1, 0))), **k})
    tray = lambda **k: up(**{**dict(Grab=grab(.110, -.300, -.120, elbow=(.7, .8, -.7), fingers=(-.25, -.9, .15), palm=(-.35, 0, 1)), Curl=.30), **k})
    cup = dict(Grab_L=grab(.044, -.235, -.030, elbow=(1, .2, -.7), fingers=(-.55, -.75, .25), palm=(-1, .15, .1)), Grab_R=grab(.044, -.240, -.040, elbow=(1, .2, -.7), fingers=(-.55, -.75, .25), palm=(-1, .15, .1)), Curl=.42)
    mir = lambda **k: up(**{**dict(Grab=grab(.092, -.285, .015, elbow=(.8, .5, -.8), thumb=(-.10, -.35, .95), palm=(-1, -.15, 0)), Curl=.50, Head=(5, 0, 0)), **k})
    air = dict(UpperLeg_L=(-6, 2, 0), LowerLeg_L=(22, 0, 0), Foot_L=(26, 0, 0), UpperLeg_R=(6, 0, 0), LowerLeg_R=(12, 0, 0), Foot_R=(32, 0, 0))
    out = {
        # ------------------------------------------------------------ everyday
        # The weight goes slowly from one leg to the other and back, and everything above it answers.
        "idle_loop": [(0, P(**S)), (36, P(**nudge(S, Chest=(-1.6, 0, .6), Head=(.8, 0, 1.4), loc=(.003, 0, .003)))), (72, P(**nudge(S, Head=(-.6, .6, -1.6), loc=(.007, 0, 0)))),
                      (112, P(**nudge(S, Hips=(0, -5.2, -7), Spine=(0, 4.0, 3), Chest=(-1.2, 2.6, 2), Neck=(0, -.8, 0), Head=(.6, -2.6, 4), loc=(.040, .002, .002)))),
                      (150, P(**nudge(S, Hips=(0, -5.6, -7), Spine=(0, 4.2, 3), Chest=(.4, 2.8, 2), Neck=(0, -.8, 0), Head=(-1, -3.0, 6), loc=(.043, .002, -.001)))),
                      (190, P(**nudge(S, Hips=(0, -5.0, -6), Spine=(0, 3.8, 2.6), Chest=(-1.2, 2.4, 1.6), Head=(1, -2.2, 0), loc=(.039, .002, .002)))),
                      (232, P(**nudge(S, Chest=(-1.4, 0, -.4), Head=(.6, .4, -1.2), loc=(.002, 0, .003)))), (264, P(**S))],
        "walk_loop": walk(F, **m["walk"], post=m["post"]),
        "run_loop": run(F, **m["run"]),
        "sprint_loop": run(F, **{**m["run"], "frames": max(9, m["run"].get("frames", 16) - 2), "stride": m["run"].get("stride", 2.75) * 1.16, "duty": .23, "sprint": True, "lean": m["run"].get("lean", 0) + 9,
                                 "swing": m["run"].get("swing", 44) * 1.27, "high": m["run"].get("high", 1.0) * 1.12, "fold": m["run"].get("fold", -82) - 10}),
        # Off the ground: pushed off, gathered up, and already looking for the floor again.
        "jump": [(0, P(loc=(0, -.02, .02), Hips=(7, 0, -6), Spine=(3, 0, 5), Chest=(-5, -2, 8), Head=(-9, 2, -7), UpperArm_L=(-16, 5, 2), UpperArm_R=(-55, -4, 0), LowerArm=(-46, 0, 0), Curl=.35,
                       UpperLeg_L=(-20, 2, 0), LowerLeg_L=(34, 0, 0), Foot_L=(30, 0, 0), UpperLeg_R=(17, -2, 0), LowerLeg_R=(14, 0, 0), Foot_R=(46, 0, 0))),
                 (6, P(loc=(0, -.01, .05), Hips=(9, -3, -9), Spine=(6, 1, 8), Chest=(3, -3, 10), Head=(-10, 4, -9),
                       UpperArm_L=(11, -23, 0), UpperArm_R=(-48, 4, 0), LowerArm_L=(-28, 0, 0), LowerArm_R=(-52, 0, 0), Hand=(-10, 7, 12), Curl_L=.08, Curl_R=.29,
                       UpperLeg_L=(-58, 3, 0), LowerLeg_L=(84, 0, 0), Foot_L=(16, 0, 0), UpperLeg_R=(-6, -2, 0), LowerLeg_R=(62, 0, 0), Foot_R=(34, 0, 0))),
                 (12, P(loc=(0, .0, .02), Hips=(6, -1, -3), Spine=(7, 0, 3), Chest=(6, -2, 4), Head=(-4, 2, -4),
                        UpperArm_L=(12, -32, 0), UpperArm_R=(-10, 25, 0), LowerArm=(-32, 0, 0), Hand=(4, -9, 26), Curl=.08,
                       UpperLeg_L=(-40, 3, 0), LowerLeg_L=(40, 0, 0), Foot_L=(-4, 0, 0), UpperLeg_R=(-22, -2, 0), LowerLeg_R=(46, 0, 0), Foot_R=(12, 0, 0))),
                 (16, P(loc=(0, -.01, -.055), Hips=(6, 0, -3), Spine=(8, 0, 2), Chest=(7, 0, 4), Head=(-6, 0, -3), UpperArm=(8, -20, 0), LowerArm=(-30, 0, 0), Hand=(10, 2, 15), Curl=.15,
                        UpperLeg_L=(-39, 3, 0), LowerLeg_L=(38, 0, 0), Foot_L=(-9, 0, 0), UpperLeg_R=(-18, -2, 0), LowerLeg_R=(32, 0, 0), Foot_R=(1, 0, 0),
                        Step_L=step(.11, -.16, 0, 7, -4), Step_R=step(.10, .09, 0, 9, 9)))],
        # What people do when they have nothing to do.
        "glance": [(0, P(**S)), (14, P(**nudge(S, Chest=(0, 0, 7), Neck=(0, 0, 10), Head=(-3, 2, 24), loc=(.010, 0, 0)))), (40, P(**nudge(S, Chest=(0, 0, 8), Neck=(0, 0, 10), Head=(1, 3, 25), loc=(.011, 0, 0)))),
                   (58, P(**nudge(S, Chest=(0, 0, -7), Neck=(0, 0, -9), Head=(-2, -3, -20), loc=(.022, 0, -.002)))), (84, P(**nudge(S, Chest=(0, 0, -8), Neck=(0, 0, -9), Head=(-5, -4, -21), loc=(.022, 0, -.002)))), (104, P(**S))],
        "rock": [(0, P(**S)), (14, P(**nudge(S, Hips=(2, 0, 0), Chest=(-3, 0, 0), Head=(-3, 0, 0), loc=(0, -.020, .016), heel=16))), (24, P(**nudge(S, Hips=(2, 0, 0), Chest=(-3, 0, 0), Head=(-4, 2, 0), loc=(0, -.022, .018), heel=18))),
                 (36, P(**nudge(S, Hips=(-1, 0, 0), Chest=(2, 0, 0), Head=(2, 0, 0), loc=(0, .010, -.012)))), (50, P(**nudge(S, Hips=(2, 0, 0), Chest=(-3, 0, 0), Head=(-3, -2, 0), loc=(0, -.020, .016), heel=16))), (72, P(**S))],
        "scratch": [(0, up())] + [(t, up(Grab_R=grab(-.012 + .010 * q, -.140, -.105 + .012 * q, "Head", (.7, -.1, -1), fingers=(-.25, .30, .85), palm=(-.35, .75, -.25)), Curl_R=.50 + .16 * q, Head=(3 - 2 * q, 5, -4), Chest=(1, 0, 0), loc=(-.018, 0, -.006)))
                                                for t, q in ((13, 0), (18, 1), (23, 0), (28, 1), (33, 0), (40, 0))] + [(54, up())],
        "talk_loop": [(0, up(Grab_R=both(.13, -.25, -.06), Curl_R=.18)), (14, up(Grab_R=both(.17, -.29, .02), Curl_R=.10, Head=(3, 3, 4), Chest=(1, 0, 3))),
                      (30, up(Grab_R=both(.12, -.25, -.05), Curl_R=.20, Head=(-1, 0, -3))), (46, up(Grab_R=both(.15, -.28, .0), Grab_L=both(.15, -.27, -.03), Curl=.12, Head=(3, -4, 2), Chest=(0, 0, -3))),
                      (62, up(Grab_R=both(.12, -.25, -.06), Grab_L=both(.13, -.23, -.10), Curl=.18)), (84, up(Grab_R=both(.13, -.25, -.06), Curl_R=.18))],
        "sign_loop": [(0, sign()), (7, sign(Grab_R=both(.05, -.30, .16, fingers=(-.2, -.3, .95), palm=(0, -1, 0)), Curl_R=.0, Head=(-3, 5, 0))), (13, sign(Grab=both(.16, -.32, .07, palm=(0, -.4, 1)), Curl=.0, Head=(4, 0, 0), Chest=(3, 0, 0))),
                      (20, sign(Grab=both(.035, -.27, .05, fingers=(-.6, -.6, .4), palm=(-1, 0, 0)), Curl=.65)), (27, sign(Grab_L=both(.05, -.26, .02, palm=(0, 0, 1)), Grab_R=both(.03, -.29, .13, palm=(0, .3, -1)), Curl_L=.0, Curl_R=.35, Head=(0, -6, 5))),
                      (34, sign(Grab_R=grab(-.02, -.135, .05, elbow=(1, .1, -.8), fingers=(-.9, 0, .3), palm=(0, 1, 0)), Head=(3, 4, 0))), (42, sign(Grab=both(.15, -.30, .15, fingers=(0, -.4, .9), palm=(0, -1, .2)), Curl=.05, Head=(-5, 0, 0), Chest=(-3, 0, 0))),
                      (50, sign(Grab=both(.08, -.31, .02, fingers=(-.5, -.8, 0), palm=(0, 0, -1)), Curl=.3)), (58, sign())],
        "think_loop": [(0, think(Head=(7, 6, 6))), (54, think(Head=(-4, 8, -7), Chest=(-2, 0, 0))), (108, think(Head=(7, 6, 6)))],
        "shrug": [(0, up()), (8, up(Grab=grab(.255, -.180, -.020, elbow=(.5, .8, -.6), fingers=(.55, -.80, .2), palm=(.1, 0, 1)), Curl=.10, Chest=(-3, 0, 0), Head=(4, 9, 0), loc=(-.02, 0, .004))),
                  (22, up(Grab=grab(.250, -.180, -.025, elbow=(.5, .8, -.6), fingers=(.55, -.80, .2), palm=(.1, 0, 1)), Curl=.12, Chest=(-3, 0, 0), Head=(3, 8, 0), loc=(-.02, 0, .002))), (34, up())],
        "point": [(0, up()), (8, up(Grab_R=grab(.10, -.44, .16, elbow=(.8, .3, -.9), fingers=(0, -1, .05), palm=(-.7, 0, -.7)), Curl_R=POINT, Chest=(2, 0, 9), Head=(-1, 0, -5))),
                  (30, up(Grab_R=grab(.10, -.43, .155, elbow=(.8, .3, -.9), fingers=(0, -1, .05), palm=(-.7, 0, -.7)), Curl_R=POINT, Chest=(2, 0, 9), Head=(-1, 0, -5))), (42, up())],
        "wave": [(0, up()), (9, up(Grab_R=grab(.27, -.12, .40, elbow=(1, .2, -.7), fingers=(.30, -.1, .95), palm=(0, -1, 0)), Curl_R=.04, Head=(-3, 6, 0), Chest=(0, -3, 0))),
                 (15, up(Grab_R=grab(.17, -.14, .42, elbow=(1, .2, -.7), fingers=(-.28, -.1, .95), palm=(0, -1, 0)), Curl_R=.04, Head=(-3, 6, 0))), (21, up(Grab_R=grab(.27, -.12, .40, elbow=(1, .2, -.7), fingers=(.30, -.1, .95), palm=(0, -1, 0)), Curl_R=.04, Head=(-3, 6, 0))),
                 (27, up(Grab_R=grab(.18, -.14, .42, elbow=(1, .2, -.7), fingers=(-.25, -.1, .95), palm=(0, -1, 0)), Curl_R=.04, Head=(-3, 5, 0))), (40, up())],
        "nod": [(0, up()), (6, up(Head=(17, 0, 0), Neck=(4, 0, 0))), (12, up(Head=(-3, 0, 0))), (18, up(Head=(12, 0, 0))), (26, up())],
        "shake": [(0, up()), (6, up(Head=(3, 0, 24))), (13, up(Head=(3, 0, -24))), (20, up(Head=(3, 0, 18))), (28, up())],
        "bow": [(0, up()), (13, up(Hips=(14, 0, 0), Spine=(14, 0, 0), Chest=(10, 0, 0), Head=(12, 0, 0), Grab_R=heart, Curl_R=.12, loc=(0, .05, -.006))), (24, up(Hips=(14, 0, 0), Spine=(14, 0, 0), Chest=(10, 0, 0), Head=(12, 0, 0), Grab_R=heart, Curl_R=.12, loc=(0, .05, -.006))), (40, up())],
        "laugh_loop": [(0, up(Spine=(-3, 0, 0), Chest=(-6, 0, 0), Head=(-14, 4, 0), Grab_R=grab(-.02, -.145, -.09, elbow=(1, .2, -.5), fingers=(-.95, 0, -.1), palm=(0, 1, 0)), Curl_R=.25)), (6, up(Spine=(1, 0, 0), Chest=(0, 0, 0), Head=(-7, 4, 0), loc=(-.02, 0, -.016), Grab_R=grab(-.02, -.145, -.09, elbow=(1, .2, -.5), fingers=(-.95, 0, -.1), palm=(0, 1, 0)), Curl_R=.25)),
                       (12, up(Spine=(-3, 0, 0), Chest=(-6, 0, 0), Head=(-14, -3, 0), Grab_R=grab(-.02, -.145, -.09, elbow=(1, .2, -.5), fingers=(-.95, 0, -.1), palm=(0, 1, 0)), Curl_R=.25)), (18, up(Spine=(1, 0, 0), Chest=(0, 0, 0), Head=(-7, -3, 0), loc=(-.02, 0, -.016), Grab_R=grab(-.02, -.145, -.09, elbow=(1, .2, -.5), fingers=(-.95, 0, -.1), palm=(0, 1, 0)), Curl_R=.25)),
                       (24, up(Spine=(-3, 0, 0), Chest=(-6, 0, 0), Head=(-14, 4, 0), Grab_R=grab(-.02, -.145, -.09, elbow=(1, .2, -.5), fingers=(-.95, 0, -.1), palm=(0, 1, 0)), Curl_R=.25))],
        "sad_loop": [(0, up(Spine=(6, 0, 0), Chest=(9, 0, 0), Head=(20, 0, 3), UpperArm=(-6, 17, 0), LowerArm=(-10, 0, 0))), (50, up(Spine=(8, 0, 0), Chest=(10, 0, 0), Head=(23, 0, -2), UpperArm=(-8, 17, 0), LowerArm=(-10, 0, 0), loc=(-.02, 0, -.014))),
                     (100, up(Spine=(6, 0, 0), Chest=(9, 0, 0), Head=(20, 0, 3), UpperArm=(-6, 17, 0), LowerArm=(-10, 0, 0)))],
        "facepalm": [(0, up()), (9, up(Grab_R=grab(-.045, -.170, .050, "Head", (.8, -.2, -1), fingers=(-.45, .25, .85), palm=(0, 1, .1)), Curl_R=.12, Head=(16, 0, 0), Chest=(5, 0, 0))), (32, up(Grab_R=grab(-.045, -.170, .046, "Head", (.8, -.2, -1), fingers=(-.45, .25, .85), palm=(0, 1, .1)), Curl_R=.14, Head=(18, 0, 3), Chest=(6, 0, 0))), (46, up())],
        "stretch": [(0, up()), (16, up(Grab=grab(.09, -.02, .56, elbow=(1, .1, -.1), fingers=(-.3, .1, 1), palm=(0, -.6, .6)), Curl=.35, Chest=(-9, 0, 0), Spine=(-4, 0, 0), Head=(-12, 0, 0), loc=(-.01, 0, .003))),
                    (36, up(Grab=grab(.08, .01, .57, elbow=(1, .1, -.1), fingers=(-.3, .1, 1), palm=(0, -.6, .6)), Curl=.35, Chest=(-11, 5, 0), Spine=(-4, 4, 0), Head=(-10, 5, 0), loc=(-.01, 0, .003))), (56, up())],
        "sing_loop": [(0, up(Grab_R=heart, Curl_R=.15, Chest=(-4, 0, 0), Head=(-7, 5, 0))), (40, up(Grab_R=heart, Curl_R=.15, Grab_L=both(.20, -.26, .02), Curl_L=.08, Chest=(-7, 0, 2), Head=(-13, -5, 0), loc=(.004, 0, -.004))),
                      (80, up(Grab_R=heart, Curl_R=.15, Chest=(-4, 0, 0), Head=(-7, 5, 0)))],
        "clap_loop": [(0, up(Grab=grab(.095, -.270, .070, elbow=(.9, .3, -.7), fingers=(-.25, -.45, .85), palm=(-1, 0, .1)), Curl=.05, Head=(-2, 3, 0))), (5, up(Grab=grab(.022, -.275, .075, elbow=(.9, .3, -.7), fingers=(-.05, -.45, .88), palm=(-1, 0, .1)), Curl=.05, Head=(-1, 3, 0), loc=(-.02, 0, -.014))),
                      (10, up(Grab=grab(.095, -.270, .070, elbow=(.9, .3, -.7), fingers=(-.25, -.45, .85), palm=(-1, 0, .1)), Curl=.05, Head=(-2, 3, 0)))],
        # --------------------------------------------------------------- work
        "hoe": [(0, tool(-.05, -.30, 1.04, (.05, -.55, .84))), (9, tool(-.04, -.17, 1.60, (0, .62, .78), Spine=(-6, 0, 0), Chest=(-8, 0, 0), Head=(5, 0, 0), loc=(0, .035, .004))),
                (14, tool(-.03, -.545, .700, (0, -.56, -.83), Hips=(10, 0, 0), Spine=(17, 0, 0), Chest=(15, 0, 0), Head=(-12, 0, 0), loc=(0, -.03, -.095))),
                (20, tool(-.03, -.500, .730, (0, -.52, -.85), Hips=(10, 0, 0), Spine=(17, 0, 0), Chest=(16, 0, 0), Head=(-10, 0, 0), loc=(0, -.01, -.100))), (30, tool(-.05, -.30, 1.04, (.05, -.55, .84)))],
        "chop": [(0, tool(-.05, -.30, 1.06, (.1, -.5, .86))), (9, tool(-.15, -.04, 1.55, (-.28, .72, .64), Spine=(-3, 0, -12), Chest=(-5, 0, -18), Head=(3, 0, 26), loc=(-.03, .04, .0))),
                 (14, tool(-.01, -.525, .780, (.12, -.88, -.46), Hips=(10, 0, 4), Spine=(15, 0, 6), Chest=(13, 0, 8), Head=(-12, 0, -10), loc=(.02, -.03, -.100))),
                 (20, tool(-.01, -.515, .775, (.12, -.88, -.47), Hips=(10, 0, 4), Spine=(15, 0, 7), Chest=(14, 0, 8), Head=(-10, 0, -10), loc=(.02, -.02, -.105))), (31, tool(-.05, -.30, 1.06, (.1, -.5, .86)))],
        "water": [(0, up(Curl_R=.95)), (10, P(**{**brace, **dict(Grab_R=one(.09, -.330, .980, (0, -1, .05)), Curl_R=.95, Grab_L=grab(-.045, -.360, .915, "Root", (.9, .4, -.4), fingers=(-.75, -.45, .1), palm=(-.4, 0, .9)), Curl_L=.3, Spine=(5, 0, 0), Chest=(6, 0, 0), Head=(9, 0, 0))})),
                  (20, P(**{**brace, **dict(Grab_R=one(.14, -.370, 1.000, (0, -.80, -.60)), Curl_R=.95, Grab_L=grab(-.090, -.400, .900, "Root", (.9, .4, -.4), fingers=(-.75, -.45, .1), palm=(-.4, 0, .9)), Curl_L=.3, Spine=(8, 0, -4), Chest=(8, 0, -5), Head=(11, 0, 0))})),
                  (32, P(**{**brace, **dict(Grab_R=one(.02, -.370, 1.000, (0, -.80, -.60)), Curl_R=.95, Grab_L=grab(.030, -.400, .900, "Root", (.9, .4, -.4), fingers=(-.75, -.45, .1), palm=(-.4, 0, .9)), Curl_L=.3, Spine=(8, 0, 4), Chest=(8, 0, 5), Head=(11, 0, 0))})), (44, up(Curl_R=.95))],
        "pick": [(0, up()), (10, P(loc=(0, .055, H(.400)), Hips=(12, 0, 0), Spine=(15, 0, 0), Chest=(12, 0, 0), Head=(-4, 0, 0), Step_L=step(.115, -.120, 0, 8, 0, (.32, -1, 0)), Step_R=step(.105, .150, 0, 10, 46, (.34, -1, 0)),
                                   Grab=grab(.050, -.430, .110, "Root", (.8, .5, .3), fingers=(-.15, -.70, -.70), palm=(-.7, .5, -.4)), Curl=.20)),
                 (17, P(loc=(0, .055, H(.402)), Hips=(12, 0, 0), Spine=(14, 0, 0), Chest=(12, 0, 0), Head=(-3, 0, 0), Step_L=step(.115, -.120, 0, 8, 0, (.32, -1, 0)), Step_R=step(.105, .150, 0, 10, 46, (.34, -1, 0)),
                        Grab=grab(.040, -.410, .150, "Root", (.8, .5, .3), fingers=(-.15, -.70, -.70), palm=(-.7, .5, -.4)), Curl=.55)), (28, up(Grab=grab(.055, -.260, 1.11, "Root", (.8, .6, -.4), fingers=(-.3, -.85, .2), palm=(-.5, 0, .85)), Curl=.35, Head=(8, 0, 0))), (40, up())],
        "sow": [(0, tray(Curl_R=.5)), (8, up(Grab_L=grab(.060, -.230, -.080, elbow=(.8, .6, -.7), fingers=(-.6, -.7, .1), palm=(0, 0, 1)), Grab_R=one(.02, -.260, .00, (0, -.3, 1), at="Chest"), Curl_R=.6, Curl_L=.35, Head=(8, 0, 4))),
                (15, up(Grab_L=grab(.060, -.230, -.080, elbow=(.8, .6, -.7), fingers=(-.6, -.7, .1), palm=(0, 0, 1)), Grab_R=grab(.24, -.360, -.060, elbow=(.8, .5, -.6), fingers=(.3, -.85, -.3), palm=(-.2, -.2, -1)), Curl_R=.05, Curl_L=.35, Head=(9, 0, -6), Chest=(6, 0, -8))), (30, up())],
        "carry_loop": [(0, tray()), (40, tray(loc=(-.018, .004, -.014), Head=(3, 0, 1))), (80, tray())],
        "hammer_loop": [(0, P(**wide, Grab_R=one(.09, -.40, 1.03, (0, -.93, .28)), Grab_L=grab(.06, -.41, .985, "Root", fingers=(-.8, -.45, -.1), palm=(0, .1, -1)), Curl_R=.95, Curl_L=.35, Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(12, 0, 0))),
                        (12, P(**wide, Grab_R=one(.16, -.20, 1.44, (0, .25, .97)), Grab_L=grab(.06, -.41, .985, "Root", fingers=(-.8, -.45, -.1), palm=(0, .1, -1)), Curl_R=.95, Curl_L=.35, Spine=(3, 0, -4), Chest=(2, 0, -6), Head=(14, 0, 8))),
                        (17, P(**wide, Grab_R=one(.08, -.41, 1.015, (0, -.96, .22)), Grab_L=grab(.06, -.41, .985, "Root", fingers=(-.8, -.45, -.1), palm=(0, .1, -1)), Curl_R=.95, Curl_L=.35, Spine=(10, 0, 3), Chest=(7, 0, 3), Head=(11, 0, 0), loc=(0, 0, -.018))),
                        (32, P(**wide, Grab_R=one(.09, -.40, 1.03, (0, -.93, .28)), Grab_L=grab(.06, -.41, .985, "Root", fingers=(-.8, -.45, -.1), palm=(0, .1, -1)), Curl_R=.95, Curl_L=.35, Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(12, 0, 0)))],
        "knead_loop": [(0, P(**brace, Grab=grab(.075, -.330, 1.000, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Curl=.35, Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(10, 0, 0))),
                       (12, P(**brace, Grab_L=grab(.080, -.445, .985, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Grab_R=grab(.070, -.300, 1.010, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Curl=.35, Spine=(13, 0, -4), Chest=(8, 0, -4), Head=(8, 0, 3), loc=(0, -.03, -.012))),
                       (24, P(**brace, Grab=grab(.075, -.330, 1.000, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Curl=.35, Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(10, 0, 0))),
                       (36, P(**brace, Grab_R=grab(.080, -.445, .985, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Grab_L=grab(.070, -.300, 1.010, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Curl=.35, Spine=(13, 0, 4), Chest=(8, 0, 4), Head=(8, 0, -3), loc=(0, -.03, -.012))),
                       (48, P(**brace, Grab=grab(.075, -.330, 1.000, "Root", (.8, .6, .1), fingers=(-.15, -.88, -.42), palm=(-.1, -.3, -1)), Curl=.35, Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(10, 0, 0)))],
        "weave_loop": [(0, seat(Grab=both(.13, -.32, -.02, fingers=(-.2, -.95, .1), palm=(-.3, 0, -1)), Head=(9, 0, 0))), (15, seat(Grab_L=both(.20, -.33, .0, palm=(-.3, 0, -1)), Grab_R=both(-.02, -.33, -.02, palm=(-.3, 0, -1)), Curl_R=.5, Head=(9, 0, 7), Chest=(5, 0, 5))),
                       (30, seat(Grab=both(.13, -.32, -.02, fingers=(-.2, -.95, .1), palm=(-.3, 0, -1)), Head=(9, 0, 0))), (45, seat(Grab_R=both(.20, -.33, .0, palm=(-.3, 0, -1)), Grab_L=both(-.02, -.33, -.02, palm=(-.3, 0, -1)), Curl_L=.5, Head=(9, 0, -7), Chest=(5, 0, -5))),
                       (60, seat(Grab=both(.13, -.32, -.02, fingers=(-.2, -.95, .1), palm=(-.3, 0, -1)), Head=(9, 0, 0)))],
        "knit_loop": [(0, seat(Grab_L=both(.085, -.265, -.055, fingers=(-.6, -.7, .1), palm=(-.5, .1, -.8)), Grab_R=both(.085, -.265, -.055, fingers=(-.6, -.7, .1), palm=(-.5, .1, -.8)), Curl=.55, Head=(15, 0, 0), Chest=(8, 0, 0))),
                      (7, seat(Grab_L=both(.080, -.275, -.040, fingers=(-.6, -.7, .2), palm=(-.5, .1, -.8)), Grab_R=both(.100, -.260, -.065, fingers=(-.6, -.7, 0), palm=(-.5, .1, -.8)), Curl=.55, Head=(15, 0, 1), Chest=(8, 0, 0))),
                      (14, seat(Grab_L=both(.100, -.260, -.065, fingers=(-.6, -.7, 0), palm=(-.5, .1, -.8)), Grab_R=both(.080, -.275, -.040, fingers=(-.6, -.7, .2), palm=(-.5, .1, -.8)), Curl=.55, Head=(15, 0, -1), Chest=(8, 0, 0))),
                      (21, seat(Grab_L=both(.085, -.265, -.055, fingers=(-.6, -.7, .1), palm=(-.5, .1, -.8)), Grab_R=both(.085, -.265, -.055, fingers=(-.6, -.7, .1), palm=(-.5, .1, -.8)), Curl=.55, Head=(15, 0, 0), Chest=(8, 0, 0)))],
        "carve_loop": [(0, seat(Grab_L=grab(.050, -.250, -.175, elbow=(1, .4, -.4), fingers=(-.7, -.6, .1), palm=(-.3, .2, .9)), Curl_L=.4, Grab_R=one(.045, -.255, -.075, (-.5, -.8, .1), (0, .2, -1), at="Chest"), Curl_R=.9, Head=(17, 0, 0), Chest=(10, 0, 0))),
                       (11, seat(Grab_L=grab(.050, -.250, -.175, elbow=(1, .4, -.4), fingers=(-.7, -.6, .1), palm=(-.3, .2, .9)), Curl_L=.4, Grab_R=one(.030, -.345, -.090, (-.5, -.8, .1), (0, .2, -1), at="Chest"), Curl_R=.9, Head=(17, 0, 2), Chest=(12, 0, 3))),
                       (26, seat(Grab_L=grab(.050, -.250, -.175, elbow=(1, .4, -.4), fingers=(-.7, -.6, .1), palm=(-.3, .2, .9)), Curl_L=.4, Grab_R=one(.045, -.255, -.075, (-.5, -.8, .1), (0, .2, -1), at="Chest"), Curl_R=.9, Head=(17, 0, 0), Chest=(10, 0, 0)))],
        "sweep_loop": [(0, tool(-.07, -.200, 1.225, (.30, -.28, -.91), -.38, Chest=(5, 0, 5), Head=(8, 0, 5))), (17, tool(-.13, -.215, 1.215, (-.12, -.34, -.93), -.38, Chest=(7, 0, -8), Head=(8, 0, -7), loc=(-.03, 0, -.01))), (34, tool(-.07, -.200, 1.225, (.30, -.28, -.91), -.38, Chest=(5, 0, 5), Head=(8, 0, 5)))],
        # ----------------------------------------------------------- resting
        "sit_loop": [(0, seat()), (45, seat(Chest=(1, 0, 0), Head=(0, 0, 4))), (90, seat())],
        "ground_loop": [(0, ground()), (50, ground(Chest=(11.4, 0, 0), Head=(-8, 0, -3))), (100, ground())],
        "lounge_loop": [(0, lounge()), (55, lounge(Chest=(5, 0, 0), Head=(1, 3, 6))), (110, lounge())],
        "tea_loop": [(0, ground(**cup, Spine=(10, 0, 0), Chest=(8, 0, 0))), (50, ground(**cup, Spine=(10, 0, 0), Chest=(6.5, 0, 0), Head=(-6, 0, 3))), (100, ground(**cup, Spine=(10, 0, 0), Chest=(8, 0, 0)))],
        "write_loop": [(0, ground(Grab_L=grab(.075, -.290, .440, "Root", (1, .2, 0), fingers=(-.8, -.5, .1), palm=(-.2, .3, .9)), Grab_R=one(.030, -.300, .510, (.15, .35, .9), (-.4, -.3, -.8)), Curl_R=.75, Head=(12, 0, 0))),
                       (9, ground(Grab_L=grab(.075, -.290, .440, "Root", (1, .2, 0), fingers=(-.8, -.5, .1), palm=(-.2, .3, .9)), Grab_R=one(.012, -.305, .505, (.15, .35, .9), (-.4, -.3, -.8)), Curl_R=.75, Head=(12, 0, 2))),
                       (20, ground(Grab_L=grab(.075, -.290, .440, "Root", (1, .2, 0), fingers=(-.8, -.5, .1), palm=(-.2, .3, .9)), Grab_R=one(-.008, -.300, .510, (.15, .35, .9), (-.4, -.3, -.8)), Curl_R=.75, Head=(12, 0, 3))),
                       (30, ground(Grab_L=grab(.075, -.290, .440, "Root", (1, .2, 0), fingers=(-.8, -.5, .1), palm=(-.2, .3, .9)), Grab_R=one(.030, -.300, .510, (.15, .35, .9), (-.4, -.3, -.8)), Curl_R=.75, Head=(12, 0, 0)))],
        "lie_loop": [(0, lie()), (55, lie(Chest=(1.5, 0, 0))), (110, lie())],
        "kneel_loop": [(0, kneel()), (45, kneel(Chest=(8, 0, 2), Head=(3, 0, 2))), (90, kneel())],
        "feed_loop": [(0, kneel(Spine=(5, 0, 2), Chest=(4, 0, 5), Grab_R=grab(.085, -.525, .560, "Root", (.8, .4, -.7), fingers=(-.05, -.98, -.10), palm=(-.10, 0, 1)), Curl_R=.18, Head=(5, 0, -3))),
                      (45, kneel(Spine=(5, 0, 2), Chest=(3, 0, 5), Grab_R=grab(.085, -.528, .565, "Root", (.8, .4, -.7), fingers=(-.05, -.98, -.10), palm=(-.10, 0, 1)), Curl_R=.18, Head=(4, 0, -1))),
                      (90, kneel(Spine=(5, 0, 2), Chest=(4, 0, 5), Grab_R=grab(.085, -.525, .560, "Root", (.8, .4, -.7), fingers=(-.05, -.98, -.10), palm=(-.10, 0, 1)), Curl_R=.18, Head=(5, 0, -3)))],
        "pet_loop": [(0, kneel(Spine=(8, 0, 2), Chest=(6, 0, 4), Grab_R=grab(.060, -.500, .480, "Root", (.8, .5, -.2), fingers=(-.10, -.92, -.30), palm=(0, -.15, -1)), Curl_R=.18, Head=(10, 0, 0))),
                     (14, kneel(Spine=(8, 0, 2), Chest=(5, 0, 4), Grab_R=grab(.050, -.400, .455, "Root", (.8, .5, -.2), fingers=(-.10, -.88, -.42), palm=(0, -.25, -1)), Curl_R=.22, Head=(10, 0, 0))),
                     (30, kneel(Spine=(8, 0, 2), Chest=(6, 0, 4), Grab_R=grab(.060, -.500, .480, "Root", (.8, .5, -.2), fingers=(-.10, -.92, -.30), palm=(0, -.15, -1)), Curl_R=.18, Head=(10, 0, 0)))],
        # Right down on one heel, one hand laid flat on the water, the other on the knee.
        "touch_loop": [(0, touch()), (50, touch(Chest=(23.5, -7, 10), Head=(-11, 0, -4), Curl_R=.06)), (100, touch())],
        # ------------------------------------------------------------- moments
        "read_loop": [(0, read()), (48, read(Chest=(4, 0, 0), Head=(13, 0, -4))), (66, read(Head=(13, 0, 3), Grab_R=leaf(-.030, -.262, .010), Curl_R=.35)), (76, read(Head=(12, 0, 5), Grab_R=leaf(.060, -.275, .045), Curl_R=.35)), (86, read(Head=(14, 0, 5))), (120, read())],
        "shiver_loop": [(f, shiver((-1, 1)[f // 2 % 2] * (1 if f % 24 < 14 else .35))) for f in range(0, 48, 2)] + [(48, shiver(-1))],
        "offer_loop": [(0, up(Grab=both(.050, -.330, -.010), Curl=.26, Head=(5, 0, 0), Spine=(3, 0, 0))), (36, up(Grab=both(.050, -.340, -.004), Curl=.26, Head=(3, 0, 0), Spine=(4, 0, 0))), (72, up(Grab=both(.050, -.330, -.010), Curl=.26, Head=(5, 0, 0), Spine=(3, 0, 0)))],
        "eat": [(0, up()), (11, bite(-.235, -.085, Head=(2, 0, 0))), (16, bite(-.205, -.080, Head=(9, 0, 0), Neck=(5, 0, 0), Chest=(1, 0, 0))), (21, bite(-.215, -.085, Head=(3, 0, 3), Neck=(2, 0, 0))),
                (31, chew(Head=(-1, 2, 3))), (38, chew(Head=(3, -1, 0))), (45, chew(Head=(0, 2, -2))), (52, chew(Head=(3, 0, 1))), (66, up())],
        "shield": [(0, up()), (4, up(Grab_R=grab(.02, -.250, .055, "Head", (1, -.2, -.6), fingers=(-.75, 0, .65), palm=(0, -1, 0)), Grab_L=grab(.10, -.300, .15, elbow=(1, .1, -.6), fingers=(-.2, -.35, .9), palm=(0, -1, 0)), Curl=.05, Chest=(-9, 0, 0), Spine=(-6, 0, 0), Head=(12, 0, 14), Step_R=step(.110, .230, 0, 14, 24), loc=(0, .07, -.045))),
                   (34, up(Grab_R=grab(.02, -.245, .050, "Head", (1, -.2, -.6), fingers=(-.75, 0, .65), palm=(0, -1, 0)), Grab_L=grab(.10, -.295, .14, elbow=(1, .1, -.6), fingers=(-.2, -.35, .9), palm=(0, -1, 0)), Curl=.08, Chest=(-7, 0, 0), Spine=(-5, 0, 0), Head=(10, 0, 12), Step_R=step(.110, .230, 0, 14, 20), loc=(0, .06, -.040))), (52, up(Head=(4, 0, 0)))],
        "cheer": [(0, up()), (6, P(**wide, UpperArm=(20, 20, 0), LowerArm=(-60, 0, 0), Curl=.8, loc=(0, 0, -.11), Spine=(10, 0, 0))), (12, P(Step=step(.10, .0, .10, 4, 38), Grab=grab(.20, -.05, .52, elbow=(1, .1, -.2), fingers=(.15, 0, 1), palm=(-.4, -1, 0)), Curl=.75, Head=(-10, 0, 0), Chest=(-6, 0, 0), loc=(0, 0, .13))),
                  (19, P(**wide, Grab=grab(.20, -.08, .47, elbow=(1, .1, -.2), fingers=(.15, 0, 1), palm=(-.4, -1, 0)), Curl=.75, Head=(-7, 0, 0), loc=(0, 0, -.07))), (25, P(Step=step(.10, .0, .06, 4, 34), Grab=grab(.20, -.05, .52, elbow=(1, .1, -.2), fingers=(.15, 0, 1), palm=(-.4, -1, 0)), Curl=.75, Head=(-10, 0, 0), loc=(0, 0, .085))),
                  (31, P(**wide, loc=(0, 0, -.05))), (42, up())],
        "dance_loop": [(0, P(Step_L=step(.15, -.03, .07, 10, 30), Step_R=step(.07, .02, 0, 8), loc=(-.045, 0, -.02), Hips=(0, 7, 8), Chest=(0, -10, -4), Head=(0, 8, 0), Grab_L=grab(.27, -.12, .22, elbow=(.7, .5, -.7), fingers=(.5, -.2, .8), palm=(0, -.7, .5)), Grab_R=grab(.17, -.17, -.12, elbow=(1, .5, -.2), fingers=(-.4, -.7, -.3), palm=(-1, 0, 0)))),
                       (8, P(Step=step(.09, 0, 0, 8), loc=(0, 0, -.045), Grab=grab(.22, -.17, .06, elbow=(1, .5, -.5), fingers=(.2, -.7, .5), palm=(-.6, 0, .5)))),
                       (16, flip(P(Step_L=step(.15, -.03, .07, 10, 30), Step_R=step(.07, .02, 0, 8), loc=(-.045, 0, -.02), Hips=(0, 7, 8), Chest=(0, -10, -4), Head=(0, 8, 0), Grab_L=grab(.27, -.12, .22, elbow=(.7, .5, -.7), fingers=(.5, -.2, .8), palm=(0, -.7, .5)), Grab_R=grab(.17, -.17, -.12, elbow=(1, .5, -.2), fingers=(-.4, -.7, -.3), palm=(-1, 0, 0))))),
                       (24, P(Step=step(.09, 0, 0, 8), loc=(0, 0, -.045), Grab=grab(.22, -.17, .06, elbow=(1, .5, -.5), fingers=(.2, -.7, .5), palm=(-.6, 0, .5)))),
                       (32, P(Step_L=step(.15, -.03, .07, 10, 30), Step_R=step(.07, .02, 0, 8), loc=(-.045, 0, -.02), Hips=(0, 7, 8), Chest=(0, -10, -4), Head=(0, 8, 0), Grab_L=grab(.27, -.12, .22, elbow=(.7, .5, -.7), fingers=(.5, -.2, .8), palm=(0, -.7, .5)), Grab_R=grab(.17, -.17, -.12, elbow=(1, .5, -.2), fingers=(-.4, -.7, -.3), palm=(-1, 0, 0))))],
        "waltz_loop": waltz(True), "follow_loop": waltz(False),
        "embrace_loop": [(0, up(Grab_L=grab(-.02, -.335, .115, elbow=(1, -.2, -.3), fingers=(-.88, .30, .25), palm=(0, 1, 0)), Grab_R=grab(-.01, -.330, -.030, elbow=(1, -.2, -.3), fingers=(-.88, .30, .05), palm=(0, 1, 0)), Curl=.14, Spine=(4, 0, 0), Head=(7, 9, 10))),
                         (55, up(Grab_L=grab(-.02, -.330, .115, elbow=(1, -.2, -.3), fingers=(-.88, .30, .25), palm=(0, 1, 0)), Grab_R=grab(-.01, -.325, -.030, elbow=(1, -.2, -.3), fingers=(-.88, .30, .05), palm=(0, 1, 0)), Curl=.16, Spine=(5, 0, 0), Head=(9, 10, 10), loc=(-.018, 0, -.013))),
                         (110, up(Grab_L=grab(-.02, -.335, .115, elbow=(1, -.2, -.3), fingers=(-.88, .30, .25), palm=(0, 1, 0)), Grab_R=grab(-.01, -.330, -.030, elbow=(1, -.2, -.3), fingers=(-.88, .30, .05), palm=(0, 1, 0)), Curl=.14, Spine=(4, 0, 0), Head=(7, 9, 10)))],
        "cradle_loop": [(0, cradle()), (50, cradle(Chest=(-3.6, -1, 0), Head=(8, 3, 11), loc=(-.018, .004, -.012))), (100, cradle())],
        "petal_loop": [(0, bent()), (45, bent(Chest=(16, 0, 0), Head=(13.4, 0, 0))), (90, bent())],
        "raise_loop": [(0, up(Grab=grab(.300, -.250, .130, elbow=(.95, .25, -.75), fingers=(.34, -.42, .84), palm=(-.22, -.62, .75)), Curl=.10, Chest=(-4, 0, 0), Head=(-5, 0, 0))),
                       (55, up(Grab=grab(.312, -.256, .158, elbow=(.95, .25, -.75), fingers=(.38, -.40, .83), palm=(-.24, -.60, .76)), Curl=.08, Chest=(-5.5, 1, 0), Head=(-6, 2, 0), loc=(0, 0, .004))),
                       (110, up(Grab=grab(.300, -.250, .130, elbow=(.95, .25, -.75), fingers=(.34, -.42, .84), palm=(-.22, -.62, .75)), Curl=.10, Chest=(-4, 0, 0), Head=(-5, 0, 0)))],
        "kiss_loop": [(0, kiss()), (60, kiss(Spine=(4.6, 0, 0), loc=(-.019, .003, -.012), Head=(-3.4, 19.6, 0))), (120, kiss())],
        "reach_loop": [(0, up(Grab_R=grab(.060, -.400, .235, elbow=(.8, .2, -1), fingers=(-.12, -.90, .35), palm=(-.92, -.1, .1)), Curl_R=.12, Spine=(2, 0, 2), Chest=(1, 0, 5), Head=(1, -4, 0))), (45, up(Grab_R=grab(.060, -.410, .240, elbow=(.8, .2, -1), fingers=(-.12, -.90, .35), palm=(-.92, -.1, .1)), Curl_R=.10, Spine=(3, 0, 2), Chest=(1, 0, 5), Head=(2, -5, 0))),
                       (90, up(Grab_R=grab(.060, -.400, .235, elbow=(.8, .2, -1), fingers=(-.12, -.90, .35), palm=(-.92, -.1, .1)), Curl_R=.12, Spine=(2, 0, 2), Chest=(1, 0, 5), Head=(1, -4, 0)))],
        "hands_loop": [(0, up(Grab=grab(.085, -.330, -.120, elbow=(.8, .5, -.7), fingers=(-.15, -.92, -.1), palm=(-.35, .1, .9)), Curl=.42, Head=(4, 0, 0))), (50, up(Grab=grab(.085, -.334, -.115, elbow=(.8, .5, -.7), fingers=(-.15, -.92, -.1), palm=(-.35, .1, .9)), Curl=.44, Head=(2, 2, 0), Chest=(-2, -2, -2))), (100, up(Grab=grab(.085, -.330, -.120, elbow=(.8, .5, -.7), fingers=(-.15, -.92, -.1), palm=(-.35, .1, .9)), Curl=.42, Head=(4, 0, 0)))],
        "wish_loop": [(0, up(Grab=grab(.028, -.205, .040, elbow=(1, .2, -.8), fingers=(-.10, -.25, .95), palm=(-1, 0, 0)), Curl=.10, Head=(8, 0, 0))), (50, up(Grab=grab(.028, -.205, .046, elbow=(1, .2, -.8), fingers=(-.10, -.25, .95), palm=(-1, 0, 0)), Curl=.10, Head=(6, 0, 0), Chest=(-2.5, -2, -2))), (100, up(Grab=grab(.028, -.205, .040, elbow=(1, .2, -.8), fingers=(-.10, -.25, .95), palm=(-1, 0, 0)), Curl=.10, Head=(8, 0, 0)))],
        "mirror_loop": [(0, mir()), (45, mir(Head=(3, 0, 3), Chest=(-2.5, -2, -2))), (90, mir())],
        "float_loop": [(0, P(**air, Grab=grab(.225, -.120, -.170, elbow=(.7, .8, -.4), fingers=(.25, -.55, -.75), palm=(-.6, -.2, -.6)), Curl=.10, Head=(3, 0, 0), loc=(0, 0, -.018))), (50, P(**{**air, "UpperLeg_L": (-3, 2, 0), "LowerLeg_L": (28, 0, 0)}, Grab=grab(.250, -.130, -.130, elbow=(.7, .8, -.4), fingers=(.35, -.55, -.65), palm=(-.6, -.2, -.6)), Curl=.06, Chest=(-2, 0, 0), loc=(0, 0, .022))),
                       (100, P(**air, Grab=grab(.225, -.120, -.170, elbow=(.7, .8, -.4), fingers=(.25, -.55, -.75), palm=(-.6, -.2, -.6)), Curl=.10, Head=(3, 0, 0), loc=(0, 0, -.018)))],
    }
    return manners.personal(F, who, out)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def nudge(S, heel=0, **by):
    """The same stance, a little different. heel lifts both heels off the floor."""
    out = {**S, **{b: add(S.get(b, (0, 0, 0)), v) for b, v in by.items()}}
    if heel:
        for n in ("Step_L", "Step_R"):
            g = S[n]
            out[n] = (*g[:5], g[5] + heel, *g[6:])
    return out


# ============================================================ what makes it alive
GESTURES = {"shrug": 1.0, "point": 1.0, "wave": .9, "nod": .8, "shake": .7, "bow": .7, "facepalm": 1.0, "stretch": .8, "shield": .6, "cheer": .6, "scratch": .7, "glance": .5}
PAIRED = ("waltz_loop", "follow_loop", "kiss_loop", "embrace_loop")
BY_THE_STEP = ("walk_loop", "run_loop", "sprint_loop", "jump")
LATE = {"Spine": .5, "Chest": 1.1, "Neck": 1.9, "Head": 2.6}      # frames after the hips
MOVES = TRUNK + ["loc"]


def lively(name, keys, how=1.0):
    """Nobody just starts to move. Before a gesture the body goes a little the other way, it gets
    there with a little too much swing, and then it settles."""
    k = GESTURES.get(name, .5 if name.startswith("fid") else 0) * how
    if not k or len(keys) < 3:
        return keys
    (t0, p0), (t1, p1), (t2, _) = keys[:3]
    off = lambda p, q, by: {b: tuple(x + (y - x) * by for x, y in zip(p.get(b, (0, 0, 0)), q.get(b, (0, 0, 0)))) for b in MOVES if b in p or b in q}
    out = [keys[0]]
    if t1 - t0 >= 6:
        out.append((t0 + round((t1 - t0) * .32), {**p0, **off(p0, p1, -.20 * k)}))
    if t2 - t1 >= 8:
        out += [(t1, {**p1, **off(p0, p1, 1 + .16 * k)}), (t1 + 5, p1)]
    else:
        out.append(keys[1])
    out += keys[2:]
    (ta, pa), (tb, pb) = out[-2:]
    if tb - ta >= 11:                       # and on the way back it goes past the middle, once
        out.insert(-1, (tb - 4, {**pb, **off(pa, pb, 1 + .10 * k)}))
    return out


# ================================================================ in between
def slopes(ts, vs, loop):
    """Tangents that never overshoot a key (what Blender calls auto-clamped)."""
    n = len(ts)
    d = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
    out = []
    for i in range(n):
        a = d[i - 1] if i else (d[-1] if loop else 0)
        b = d[i] if i < n - 1 else (d[0] if loop else 0)
        out.append(0.0 if a * b <= 0 else 2 * a * b / (a + b))
    return out


class Curve:
    def __init__(s, ts, vs, loop):
        s.ts, s.vs = ts, [tuple(map(float, v)) for v in vs]
        s.ms = list(zip(*(slopes(ts, [v[j] for v in s.vs], loop) for j in range(len(s.vs[0])))))

    def __call__(s, t):
        i = max(0, min(len(s.ts) - 2, next((k for k in range(len(s.ts)) if s.ts[k] > t), len(s.ts)) - 1))
        h = s.ts[i + 1] - s.ts[i]
        u = max(0, min(1, (t - s.ts[i]) / h))
        a, b, c, d = 2 * u ** 3 - 3 * u ** 2 + 1, (u ** 3 - 2 * u ** 2 + u) * h, -2 * u ** 3 + 3 * u ** 2, (u ** 3 - u ** 2) * h
        return tuple(a * p + b * m + c * q + d * n for p, m, q, n in zip(s.vs[i], s.ms[i], s.vs[i + 1], s.ms[i + 1]))


def tween(F, keys, loop, late=0.0, gesture=False):
    """Turn key poses into one pose per frame. Goals are blended as places, not
    as angles, so a foot on the floor stays on the floor in between. A movement begins in
    the hips and arrives in the head: that is what `late` is for."""
    ts = [t for t, _ in keys]
    ps = [p for _, p in keys]
    for p in ps:                              # legs stand unless they were posed by angle
        for n in ("_L", "_R"):
            if "Step" + n not in p and not any(b + n in p for b in ("UpperLeg", "LowerLeg", "Foot")):
                g = step(*[v / F.k for v in F.h["Foot_L"][:2]])
                p["Step" + n] = g if n == "_L" else mirror(g)
    cv = {}
    for b in TRUNK + ["loc", "Lift"] + [x + n for x in LIMBS for n in ("_L", "_R")]:
        if any(b in p for p in ps):
            cv[b] = Curve(ts, [p.get(b, (0, 0, 0)) for p in ps], loop)
    goals = {}
    for b in ("Step_L", "Step_R", "Grab_L", "Grab_R"):
        have = [p.get(b) for p in ps]
        if not any(have):
            continue
        near = [g or have[min((j for j in range(len(ps)) if have[j]), key=lambda j: abs(ts[j] - ts[i]))] for i, g in enumerate(have)]
        kinds = {g[:2] if g[0] == "grab" else g[0] for g in near}
        if len(kinds) > 1 and b[0] == "G":
            raise ValueError(f"{b}: a hand cannot change what it is measured from within a clip: {kinds}")
        flat = [numbers(g) for g in near]
        size = {len(f) for f in flat}
        if len(size) > 1:
            raise ValueError(f"{b}: aim the hand the same way in every key of a clip")
        goals[b] = (near, Curve(ts, flat, loop), Curve(ts, [(1.0 if g else 0.0,) for g in have], loop))
    five = lambda c: tuple(c) if isinstance(c, (tuple, list)) else (c,) * 5
    curl = {n: Curve(ts, [five(p.get("Curl" + n, .16)) for p in ps], loop) for n in ("_L", "_R")}
    for f in range(int(ts[0]), int(ts[-1]) + 1):
        def delayed(frames):
            t = f - frames * late
            return ts[0] + (t - ts[0]) % (ts[-1] - ts[0]) if loop else max(ts[0], t)
        out = {b: c(delayed(LATE.get(b, 0))) for b, c in cv.items()}
        for b, (near, c, w) in goals.items():
            t = delayed(.7) if gesture and b.startswith("Grab") else f
            i = min(range(len(ts)), key=lambda j: abs(ts[j] - t))
            out[b] = rebuild(near[i], c(t))
            out["w:" + b] = w(t)[0]
        for n, c in curl.items():
            # One finger leads the others into a conversational pose. Leave anything
            # gripping an object or another person precisely on its original keys.
            out["Curl" + n] = tuple(c(delayed(d))[i] for i, d in enumerate((1.6, 1.3, 1, .7, 1.8))) if gesture else c(f)
        yield f, out


def numbers(g):
    if g[0] != "grab":
        return g[1:]
    return (*g[2:5], *g[5], *(x for v in g[6:9] if v is not None for x in v))


def rebuild(g, v):
    if g[0] != "grab":
        return (g[0], *v)
    it = iter(v[6:])
    return (*g[:2], *v[:3], tuple(v[3:6]), *(None if q is None else (next(it), next(it), next(it)) for q in g[6:9]), g[9])


COUPLE = ("waltz_loop", "follow_loop")      # made to fit one another, for Sym and Vima only


def make_all(rig, stand="loose", only=None, couple=False, who="", body=None):
    F = Figure(rig, body, exact=couple)
    import manners
    m = manners.of(who)
    soft = m["life"][0]
    rig.animation_data_create()
    names = [b.name for b in rig.pose.bones]
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    for name, keys in clips(F, stand, who).items():
        if only and name.replace("_loop", "") not in only or name in COUPLE and not couple:
            continue
        loop = name.endswith("_loop")
        rows, places, F.strain = {}, [], (0, 0)
        late = 0.0 if name in PAIRED + BY_THE_STEP else .6 + .6 * m["life"][1]
        gesture = name in GESTURES or name.startswith(("talk", "fid"))
        for f, pose in tween(F, lively(name, keys, soft), loop, late, gesture):
            Q, loc = F.solve(pose)
            places.append((f, F.rest["Hips"].transposed() @ loc))
            for b, B in Q.items():
                R = F.rest[b]
                q = (R.transposed() @ B @ R).to_quaternion()
                r = rows.setdefault(b, [])
                if r and r[-1][1].dot(q) < 0:
                    q.negate()
                r.append((f, q))
        if os.environ.get("HANDS"):
            print("STRAIN", who, name, *(round(x) for x in F.strain))
        act = bpy.data.actions.new(name)
        act.use_fake_user = True
        slot = act.slots.new(id_type="OBJECT", name="Rig")
        bag = act.layers.new("Layer").strips.new(type="KEYFRAME").channelbag(slot, ensure=True)

        def write(path, i, pts, group):
            fc = bag.fcurves.new(path, index=i, group_name=group)
            fc.keyframe_points.add(len(pts))
            fc.keyframe_points.foreach_set("co", [x for p in pts for x in p])
            fc.keyframe_points.foreach_set("interpolation", [1] * len(pts))
            fc.update()
        for b, r in rows.items():
            for i in range(4):
                write(f'pose.bones["{b}"].rotation_quaternion', i, [(f, q[i]) for f, q in r], b)
        for i in range(3):
            write('pose.bones["Hips"].location', i, [(f, p[i]) for f, p in places], "Hips")
        rig.animation_data.action = act
        rig.animation_data.action_slot = slot
    if "idle_loop" in bpy.data.actions:
        rig.animation_data.action = bpy.data.actions["idle_loop"]
        rig.animation_data.action_slot = bpy.data.actions["idle_loop"].slots[0]
    if who:                                   # what the game has to know about the way they move
        told = dict(paces(F, m), soft=m["life"][0], slow=m["life"][1], sway=m["life"][2], tempo=m["tempo"], fidgets=[f"fid{i + 1}" for i in range(len(m["fid"]))])
        with open(os.path.join(ROOT, "assets", "models", "people", who + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump({k: round(v, 3) if isinstance(v, float) else v for k, v in told.items()}, f, indent=1)
