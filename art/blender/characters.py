"""Everyone in the valley. Each person is a body mix, a head, a hairstyle, and a
function that sews their clothes."""
import sys
import time

import anims
from body import *
from cloth import *
from hair import *
from hairstyles import portrait_hair
from head import *
from lib import *
from sdf import *

sys.path.insert(0, os.path.join(ROOT, "art"))
from visages import FACES as PORTRAIT_DETAILS


def drawn(name, sp):
    """Translate the cast's proportions into the valley's drawn style before fitting clothes and hair."""
    sp = {**sp, "body": dict(sp.get("body", {})), "face": dict(sp.get("face", {}))}
    b, f = sp["body"], sp["face"]
    calm = lambda d, k, by, plus=0.0, one=1.0: d.__setitem__(k, one + (d.get(k, one) - one) * by + plus)
    # Keep the span of a smith's shoulders and the slope of a scholar's.
    # Use the same proportions for the skin, the garment patterns and the rig.
    calm(b, "slim", 1.0, -.035), calm(b, "shoulders", .97, -.025), calm(b, "hand", .78, -.075), calm(b, "foot", .7, -.03)
    calm(b, "neck_len", .82, -.11), calm(b, "fore", .86), calm(b, "upper", .9), calm(b, "traps", .75, 0, 0)
    if "neck" in b:
        b["neck"] *= .90
    f.update(PORTRAITS.get(name, {}))
    calm(f, "jaw", .96, -.025), calm(f, "wide", .9), calm(f, "nose", .67, -.18), calm(f, "tip", .85)
    calm(f, "chin", .9, -.002, 0), calm(f, "bones", .73, 0, 0), calm(f, "square", .86, 0, 0), calm(f, "full", .85, .06, 0)
    sp["head"] = sp.get("head", 1.0) * lerp(1.19, 1.115, smooth(.65, .96, b.get("height", 1.0)))
    # Keep a sclera-width of space between the eyes, even on a narrow skull.
    # Smaller eyes on adults, with the largest, roundest shapes reserved for the children.
    x, z, size = sp.get("eye", (EYE_X, EYE_Z, EYE_S))
    sp["eye"] = ((x - .002) * lerp(1, f["wide"], .62), z - .002, .0405 + (size - EYE_S) * .84)
    mz, ms = sp.get("mouth", (-.0815, .0235))
    sp["mouth"] = (mz - f["chin"] * .52, ms * lerp(1.10, 1.26, f["square"]))
    sp["rosy"] = .28 + sp.get("rosy", 1) * .81
    if name in PORTRAIT_DETAILS:
        p = PORTRAIT_DETAILS[name]
        x, z, size = sp["eye"]
        sp["eye"] = (x + .001 * p.spacing, z + .001 * p.height, size)
        sp["brows"] = dict(sp.get("brows", {}), arch=p.arch, tail=p.tail * .001,
                           length=.99 + (p.width - .65) * 1.6, lead=p.lead)
        sp["mouth"] = (sp["mouth"][0] + p.height * .00058, p.mouth * .001)
        # Give the lower face some of the weight of the chin and the smile.
        # These affect the surface used by the hair and spectacle fittings too.
        f["jaw"] += .0028 * (p.mouth - 29)
        f["cheeks"] = f.get("cheeks", 1.0) * (.80 + p.smile * 1.64)
        f["socket"] = .62 + .90 * p.taper
        f["bridge"] = .85 + .15 * p.taper + .08 * p.height
        f["lip"] = sp["mouth"]
        sp.pop("freckles", None)  # painted individually on the expression sheet
    return sp


class Person:
    def __init__(s, name, sp):
        sp = drawn(name, sp)
        s.name, s.sp = name, sp
        s.b = Body(name=name, **sp.get("body", {}))
        k = sp.get("head", 1.0)
        f = sp.get("face", {})
        z = s.b.chin_z + sp.get("neck", -.006) * s.b.h + (.1305 + f.get("chin", 0)) * k
        s.h = Head((0, s.b.J["head"].y - .012, z), k, eye=sp["eye"], **f)
        s.skin = sp["skin"]
        s.body, s.hair, s.face, s.brows = (MB(n) for n in ("Body", "Hair", "Face", "Brows"))
        s.w = Wardrobe(s.b)
        s.chains = {}
        s.covered = []          # fn(p, vertex sets) -> True where clothes hide the skin

    def J(s, n):
        return s.b.J[n]

    def rig(s):
        o, k = s.h.o, s.h.k
        bx, bz = s.h.brow_at
        brows = {"Brow_L": s.h.at(bx, bz), "Brow_R": s.h.at(-bx, bz)}
        rig = s.b.rig(o.z + .145 * k, s.chains, brows)
        rig.data["head"] = k / .945
        return rig

    def near(s, p):
        return s.b.weight_at(p)

    def skirt_w(s, waist, names, reach=.22, legs=.35):
        """Weights for hanging cloth: hips at the top, then its own swinging bones."""
        J = s.b.J
        pts = {n: s.chains[n][1] for n in names}

        def w(p):
            t = smooth(waist, waist - reach, p.z)
            if t <= .001:
                return s.near(p)
            d = sorted(((Vector((p.x, p.y, 0)) - Vector((c[-1].x, c[-1].y, 0))).length, n) for n, c in pts.items())
            a, b = d[0], d[1]
            m = a[0] / (a[0] + b[0] + 1e-6)
            out = {"Hips": 1 - t}
            for n, share in ((a[1], 1 - m), (b[1], m)):
                c = pts[n]
                for i in range(len(c) - 1):
                    z0, z1 = c[i].z, c[i + 1].z
                    up = 1 if i == 0 else smooth(z0 + .10, z0 - .04, p.z)
                    dn = 1 if i == len(c) - 2 else 1 - smooth(z1 + .10, z1 - .04, p.z)
                    k = f"{n}{i + 1}"
                    out[k] = out.get(k, 0) + t * share * up * dn
            return top4(out)
        return w

    def finish(s, rig, blend=False, tick=print):
        sp, h = s.sp, s.h
        hide = s.covered
        skin, warm = rgb(s.skin), sp.get("flush", "#e8836b")
        J = s.b.J

        def keep(i):
            vs = s.b.vsets[i]
            if vs & (HEAD_SETS - {46}) or (vs & HEAD_SETS and NECK not in vs):
                return False
            p = Vector(s.b.v[i])
            return not any(f(p, vs) for f in hide)

        def tone(i, p):
            c = skin
            for n in ("_L", "_R"):
                for j, r, a in (("tip", .030, .34), ("knuckle", .022, .20), ("elbow", .040, .22), ("knee", .050, .18), ("toe", .045, .28)):
                    c = mix(c, warm, a * math.exp(-((p - J[j + n]).length / r) ** 2))
            return c
        s.b.skin(s.body, keep, tone)
        h.loft(s.face, skin, 92, 104, {"Head": 1}, "face_" + s.name)
        blush = sp.get("blush", warm)
        for i in range(len(s.face.v)):              # paint warmth straight onto the skin
            q = (s.face.v[i] - h.o) / h.k
            if q.y > .02:
                continue
            c = s.face.c[i]
            ax = abs(q.x)
            if s.name in PORTRAIT_DETAILS:
                # The cheek follows the lower lid. A thin warm plane under the
                # eye socket keeps the contour when the head turns into shade.
                p = PORTRAIT_DETAILS[s.name]
                x, z, radius = h.eye
                c = mix(c, blush, .36 * sp["rosy"] * bump(ax, q.z, x + .017, z - .032, .027, .011 + p.smile * .017))
                c = mix(c, shade(skin, .68), .26 * h.socket * bump(ax, q.z, x, z + radius * .44, .026, .009))
                c = mix(c, blush, .10 * bump(ax, q.z, .008, h.nose_z + .001, .027, .009))
            else:
                c = mix(c, blush, .40 * sp["rosy"] * bump(ax, q.z, .062, -.051, .027, .014))
            c = mix(c, blush, .28 * bump(ax, q.z, 0, h.nose_z, .011, .008))
            c = mix(c, blush, .26 * bump(ax, q.z, 0, sp["mouth"][0] - .006, .016, .006))
            c = mix(c, shade(skin, .58), .65 * bump(ax, q.z, .0046 * h.tip, h.nose_z - .007, .0034, .0020))
            if sp.get("freckles"):
                f = max(bump(q.x, q.z, x, z, .0034, .0030) for x, z in FRECKLES)
                c = mix(c, sp["freckles"], .75 * f)
            s.face.c[i] = c
        ears(s.body, h, s.b.v, s.b.faces, s.b.sets, mix(skin, warm, .12), sp.get("ear", .76))
        bc = sp.get("brow", shade(sp["hair"], .85))
        for k in (1, -1):
            h.brow(s.brows, k, bc, **sp.get("brows", {}))
        tick("head")
        shade_map(h, s.hair, os.path.join(ROOT, "assets", "textures", "faces", s.name + "_shade.png"))
        ex, ez, es = sp.get("eye", (EYE_X, EYE_Z, EYE_S))
        with open(os.path.join(ROOT, "assets", "textures", "faces", s.name + ".json"), "w", newline="\n") as f:
            f.write('{"eye": [%.4f, %.4f, %.4f], "mouth": [0.0, %.4f, %.4f]}\n' % (ex, ez, es, *sp.get("mouth", (MOUTH_Z, MOUTH_S))))
        tick("fringe shadow")
        parts = [s.body, s.hair, s.face, s.brows]
        bake_ao(parts, calm={"Body": 4, "Hair": 1, "Face": -1, "Brows": -1})
        tick("occlusion")
        obs = []
        fine = s.hair.__dict__.get("fine")
        if fine:                                     # every single hair is as dark as the lock it lies on
            fine.ao = [s.hair.ao[i] for i in fine.source]
        crumbs(parts)
        if fine:
            parts.append(fine)
        for m in parts:
            check(m)
            ob = m.build()
            ob.parent = rig
            mod = ob.modifiers.new("Armature", "ARMATURE")
            mod.object = rig
            obs.append(ob)
        tick("mesh")
        anims.make_all(rig, sp.get("stand", "loose"), couple=s.name in ("sym", "vima"), who=s.name, body=s.b, only=os.environ.get("CLIPS", "").split() or sp.get("clips"))
        tick("animation")
        export(s.name, [rig] + obs, anims=True, sub="people", save_blend=blend)
        tick("export")


FRECKLES = [(m * x, z) for m in (1, -1) for x, z in ((.030, -.050), (.041, -.056), (.052, -.050), (.062, -.057), (.036, -.063), (.048, -.066), (.020, -.055), (.058, -.045))] + [(.004, -.046), (-.007, -.052)]


def crumbs(parts):
    """Scraps of cloth that touch nothing: sweep them up."""
    from mathutils.kdtree import KDTree
    pieces = []
    for m in parts:
        up = list(range(len(m.v)))

        def root(i):
            while up[i] != i:
                up[i] = up[up[i]]
                i = up[i]
            return i
        for f in m.f:
            a = root(f[0][0])
            for i in f[0][1:]:
                up[root(i)] = a
        got = {}
        for f in m.f:
            got.setdefault(root(f[0][0]), set()).update(f[0])
        pieces += [(m, ids) for ids in got.values()]
    tree = KDTree(sum(len(i) for _, i in pieces))
    owner = []
    for k, (m, ids) in enumerate(pieces):
        for i in ids:
            tree.insert(m.v[i], len(owner))
            owner.append(k)
    tree.balance()
    for k, (m, ids) in enumerate(pieces):
        if len(ids) < 200 and all(owner[i] == k for v in list(ids)[:6] for _, i, d in tree.find_range(m.v[v], .02)):
            m.f = [f for f in m.f if f[0][0] not in ids]
            print(f"[crumbs] {m.name}: {len(ids)} points")


def check(m):
    """Report faces that point away from their own shading normals."""
    bad, tot = {}, {}
    for idx, mat, _ in m.f:
        a, b, c = (m.v[i] for i in idx[:3])
        n = (b - a).cross(c - a)
        if n.length < 1e-10 or not m.n[idx[0]]:
            continue
        tot[mat] = tot.get(mat, 0) + 1
        if n.dot(m.n[idx[0]] + m.n[idx[1]] + m.n[idx[2]]) < 0:
            bad[mat] = bad.get(mat, 0) + 1
    for k, v in bad.items():
        if v > tot[k] * (.45 if k == "hair" else .20):
            print(f"[check] {m.name}/{k}: {v} of {tot[k]} faces look inside out")


# ================================================================== hairstyles
def hair_vima(s):
    hd, k = s.h, s.h.k
    o = hd.o
    back = [o + Vector(p) * k for p in ((0, .122, -.03), (0, .142, -.17), (0, .150, -.33), (0, .152, -.50), (0, .150, -.68))]
    s.chains["HairB"] = ("Head", back)
    for n, m in (("HairL", 1), ("HairR", -1)):
        s.chains[n] = ("Head", [o + Vector((x * m, y, z)) * k for x, y, z in ((.112, -.030, -.03), (.112, -.062, -.15), (.110, -.108, -.27), (.112, -.128, -.41))])
        s.chains[n + "B"] = ("Head", [o + Vector((x * m, y, z)) * k for x, y, z in ((.085, .095, -.03), (.100, .126, -.17), (.108, .136, -.33), (.106, .138, -.50), (.098, .136, -.66))])
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 5, whorl=(12, 81))
    H.cap(0)
    r = H.rnd

    def chain(names):
        def w(p):
            q = (p - o) / k
            t = smooth(.0, -.075, q.z)
            if t <= 0:
                return {"Head": 1}
            cs = [(n, s.chains[n][1]) for n in names]
            d = sorted((abs(p.x - c[2].x), n, c) for n, c in cs)
            tot = d[0][0] + (d[1][0] if len(d) > 1 else 1) + 1e-6
            out = {"Head": 1 - t}
            for (dist, n, c), share in zip(d[:2], (1 - d[0][0] / tot, d[0][0] / tot) if len(d) > 1 else (1,)):
                for i in range(len(c) - 1):
                    up = 1 if i == 0 else smooth(c[i].z + .06, c[i].z - .03, p.z)
                    dn = 1 if i == len(c) - 2 else 1 - smooth(c[i + 1].z + .06, c[i + 1].z - .03, p.z)
                    out[f"{n}{i + 1}"] = out.get(f"{n}{i + 1}", 0) + t * share * up * dn
            return top4(out)
        return w
    # A long, loose S through the fall. Neighbouring locks share the bend,
    # but separate again at the tips. Keep the two outside chains independent.
    H.weights = chain(["HairB", "HairLB", "HairRB"])
    for lay in range(2):
        n = 15 if lay == 0 else 12
        for i in range(n):
            a = lerp(98, 262, (i + .5 * lay) / (n - 1 + .5 * lay))
            side = (a - 180) / 82
            pts = H.flow(a, 4, .017 + lay * .013, steps=7)
            L = (.74 - .12 * abs(side)) * (1 - .13 * lay) + r.uniform(-.045, .045)
            x0, y0 = pts[-1].x, pts[-1].y
            wav, ph = r.uniform(.008, .016), 3.6 * side + r.uniform(-.42, .42) + lay * 1.15
            for j in range(1, 15):
                t = j / 14
                bend = smooth(0, .27, t)
                x = x0 * (1 + .10 * math.sin(t * 5.3) - .08 * t)
                x += k * bend * (.014 * math.sin(8.7 * t) + wav * math.sin(t * 12.5 + ph))
                # Sweep around the ear before clearing the shoulder. An abrupt
                # depth clamp at the first sample makes a shelf in profile.
                y = lerp(y0, o.y + (.150 + lay * .014) * k, smooth(-.01, .265, t))
                y += k * bend * (.013 * math.sin(t * 10 + ph * .6) + .014 * t)
                pts.append(Vector((x, y, o.z + .010 * k - L * t)))
            H.lock(pts, .028 - .004 * lay, .011, n=48, root=.40, taper=3.15, twist=r.uniform(-36, 36),
                   tone=r.uniform(-.12, .015) + lay * .105)
            if lay and i % 2:
                # Moonlit hairs lying proud of the darker mass.
                fine = [p + Vector((.006 * math.sin(j * .76 + ph), .012, .002)) * k for j, p in enumerate(pts)]
                H.lock(fine, .0048, .002, n=48, root=.26, taper=2.8, tone=.15, bare=True)
    # The loose front locks turn in towards the jaw, then spread over the dress.
    for m, nm in ((1, "HairL"), (-1, "HairR")):
        H.weights = chain([nm])
        for i, (x, y, L, w, ph) in enumerate(((.110, -.064, .405, .015, .40), (.124, -.049, .46, .013, 1.1),
                                              (.098, -.079, .31, .010, -.33), (.127, -.041, .34, .010, 2.4),
                                              (.105, -.081, .218, .008, -.89), (.099, -.090, .38, .004, .63),
                                              (.130, -.058, .29, .0035, 1.48))):
            ph += .95 if m < 0 else .0
            L *= 1 + .085 * m * math.sin(i + .6)
            pts = [hd.out(aim(m * 6, 72), .016), hd.out(aim(m * 38, 48), .024),
                   hd.out(aim(m * (59 + i * 1.5), 14), .020), o + Vector((m * (x + .009), y + .009, -.036)) * k]
            for j in range(1, 13):
                t = j / 12
                a = t * (7.4 + L * 8) + ph
                wave = (.009 + .009 * t) * math.sin(a) * smooth(0, .26, t)
                dx = x - .013 * t + .008 * math.cos(t * 3.7) + wave
                dy = y - .079 * smooth(.0, .57, t) + .010 * math.cos(a)
                dy += .026 * (1 - smooth(.035, .165, L * t))
                pts.append(o + Vector((m * dx, dy, -.036 - L * t)) * k)
            H.lock(pts, w, w * .49, n=48, root=.42, taper=2.5, twist=m * (48 if i % 2 else -42),
                   tone=(-.04, .02, .10, -.04, .065, .185, .135)[i], bare=i >= 5)
        # A finer, unbraided tendril curls forward just below the cheekbone.
        def q(x, y, z):
            return o + Vector((m * x, y, z)) * k
        curl = [hd.out(aim(m * 37, 46), .023), hd.out(aim(m * 51, 24), .028),
                q(.112, -.068, -.018), q(.107, -.073, -.066), q(.094, -.081, -.112),
                q(.091, -.099, -.150), q(.109, -.110, -.165 - m * .016)]
        H.lock(curl, .006, .003, n=32, root=.22, twist=m * 54, taper=2.15, tone=.10)
        H.lock([p + Vector((-m * .005, -.002, 0)) * k for p in curl[:-1]], .0025, .0014,
               n=31, root=.14, twist=-m * 30, taper=2.0, tone=.18, bare=True)
    H.weights = lambda p: {"Head": 1}
    # crown: long locks from the parting, covering the top
    for m in (1, -1):
        for i in range(7):
            a = lerp(49, 158, i / 6)
            st = hd.out(aim(m * lerp(4, 170, i / 6), lerp(66, 80, i / 6)), .010).__sub__(hd.o)
            pts = H.flow(m * a, lerp(-2, -10, i / 6), .024, start=st.normalized(), steps=5)
            pts.append(pts[-1] + Vector((0, 0, -.045)) * k)
            H.lock(pts, .027, .010, n=26, root=.35, taper=3.0, twist=m * (18 - i * 5))
    # An off-centre part. Leave daylight above the outer lashes, with a
    # single loose curl crossing back over the part between the brows.
    def fringe(root, high, mid, bend, tip, width, twist, lift=.0, tone=None):
        pts = [hd.out(aim(root * 390, 78), .002), hd.at(root, .119, .018 + lift),
               hd.at(*high, .034 + lift), hd.at(*mid, .032 + lift),
               hd.at(*bend, .025 + lift), hd.at(*tip, .014 + lift)]
        H.lock(pts, width, width * .44, n=32, root=.28, taper=2.6, twist=twist, tone=tone)

    fringe(-.045, (-.076, .092), (-.098, .049), (-.105, -.005), (-.095, -.076), .016, -30)
    fringe(-.031, (-.062, .090), (-.084, .054), (-.094, .013), (-.084, -.042), .019, 22)
    fringe(-.017, (-.043, .091), (-.066, .059), (-.087, .035), (-.106, -.008), .022, 17)
    fringe(-.004, (-.023, .087), (-.047, .057), (-.072, .039), (-.092, .009), .021, -18)
    fringe(.010, (-.002, .087), (-.019, .058), (-.040, .038), (-.067, .022), .018, 19, .003)
    fringe(.018, (.020, .088), (.015, .059), (.004, .024), (-.012, -.012), .010, 16, .002)
    fringe(.031, (.045, .087), (.060, .059), (.082, .039), (.098, -.002), .022, -21)
    fringe(.044, (.071, .090), (.086, .050), (.091, .009), (.085, -.044), .019, 23)
    fringe(.056, (.088, .085), (.101, .038), (.104, -.018), (.088, -.074), .012, -26)
    fringe(.024, (.037, .085), (.045, .054), (.060, .030), (.077, .012), .009, -28, .009, .09)
    fringe(.012, (.002, .087), (-.008, .048), (-.026, .023), (-.051, .009), .0045, 28, .012, .13)
    fringe(.018, (.028, .077), (.022, .051), (.015, .022), (.012, -.004), .003, -21, .009, .17)
    fringe(-.006, (-.029, .099), (-.068, .066), (-.092, .034), (-.101, -.013), .006, 33, .013, .12)
    # Fine, lifted ribbons break up the part and pick up the sky.
    for m in (-1, 1):
        for i in range(6):
            root = aim(12 + m * i * 6, 79 - 1.4 * i)
            pts = H.flow(m * (47 + 11 * i), 8 + 1.7 * i, .033, start=root, steps=7, arc=m * .10)
            pts = [p + (p - o).normalized() * k * .010 * math.sin(j * math.pi / 7) for j, p in enumerate(pts)]
            H.lock(pts, .0034 + .0005 * (i % 3), .0015, n=30, root=.16, taper=2.2, tone=.12, bare=True)
    for i in range(8):        # flyaways
        m = 1 if i % 2 else -1
        pts = H.flow(m * (60 + i * 13), r.uniform(-4, 6), r.uniform(.026, .031), steps=5)
        pts += [pts[-1] + Vector((m * .014, .004, -.045)) * k, pts[-1] + Vector((m * .030, .006, -.080)) * k]
        H.lock(pts, .0040, .0028, n=24, taper=1.8)
    # two thin braids meeting at the back, held by a gold ring
    for m in (1, -1):
        # Rest on top of the second layer of hair, then tuck under the clasp.
        path = [hd.out(aim(m * a, e), lift) for a, e, lift in
                ((53, 34, .044), (78, 28, .043), (111, 21, .044), (140, 15, .047),
                 (159, 13, .049), (175, 12, .046))]
        n_ = 34
        path = catmull(path, n_)
        for i, p in enumerate(path[:-1]):          # plaited: strands cross left, right, left
            d = (path[i + 1] - p).normalized()
            nor = (p - hd.o).normalized()
            up = nor.cross(d).normalized()
            g = -1 if i % 2 else 1
            size = lerp(1.07, .94, i / n_)
            q = p + up * (.0034 * g * k)
            axis = (d + up * -.75 * g).normalized()
            n0 = len(s.hair.v)
            col = mix(s.sp["hair"], s.sp["hair_tip"], .51 + .29 * (i % 2))
            s.hair.tube([q - axis * .0078 * k * size, q, q + axis * .0078 * k * size], [(.0022 * k, .0018 * k), (.0058 * k * size, .0046 * k), (.0022 * k, .0018 * k)], col, 9, 6, "hair_core", up=nor, ws={"Head": 1})
            H.tuft(q - axis * .0084 * k * size, q + axis * .0084 * k * size, up, nor, .0061 * k * size, .0050 * k, {"Head": 1}, n0 + (len(s.hair.v) - n0) // 2)
            for v in range(n0, len(s.hair.v)):
                e = s.hair.v[v] - q
                s.hair.n[v] = (e - axis * e.dot(axis) + nor * .003).normalized()
                s.hair.uv[v] = (i * .37 + e.dot(up) * 30, .5)
    c = hd.out(aim(180, 12), .054)
    gold(s.hair, c, .019 * k, .0034 * k, Y, {"Head": 1}, "#f8c763")
    vima_pin(s, c, Y, .012)
    vima_pin(s, hd.out(aim(-41, 28), .054), aim(-37, 24), .019)
    # Two gold leaves stitch the pin into the start of the plait.
    start = len(s.hair.v)
    for a, el, length in ((-48, 34, .010), (-53, 31, .007)):
        p = hd.out(aim(a, el), .052)
        side = aim(a, 0).cross(Z)
        d = (side + Z * (.55 if el == 34 else -.24)).normalized() * length * k
        s.hair.tube([p - d, p, p + d], [.0007, length * .35, .0003], "#ffcf72",
                    9, 6, "metal", flat=.38, up=aim(a, el), ws={"Head": 1})
    solid(s.hair, start)


def vima_pin(s, c, normal, radius):
    """A small gold sun holding the plait, echoing the clasp at the waist."""
    mb, k, fixed = s.hair, s.h.k, {"Head": 1}
    across = normal.cross(Z).normalized()
    up = across.cross(normal).normalized()
    r = radius * k
    first = len(mb.v)
    for i in range(10):
        a = TAU * i / 10 + .14
        d = up * math.cos(a) + across * math.sin(a)
        e = d.cross(normal)
        tip = .73 if i % 2 else 1.0
        mb.tube([c + r * d * .14, c + r * (d * .49 + e * .06 + normal * .08), c + r * d * tip],
                [(r*.08, r*.055), (r*.141, r*.077), (r*.012, r*.014)],
                "#ffe39b" if i % 2 else "#eda642", 8, 6, "metal", up=normal, ws=fixed)
    mb.ball(c + normal * r * .12, r * .31, "#a9532b", 20, 10, mat="metal", w=fixed)
    mb.ball(c + normal * r * .25 + up * r * .08, r * .185, "#ffcb5c", 16, 8, mat="metal", w=fixed)
    solid(mb, first)
    gold(mb, c + normal * r * .22, r * .294, r * .06, normal, fixed, "#fff0aa")


def hair_sym(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 11, whorl=(-14, 70))
    H.cap(-2)
    r = H.rnd
    # nape and back, longest at the bottom, tips kicking out
    for lay, (n, el, lift, L, w) in enumerate(((13, -34, .016, .060, .022), (12, -8, .026, .066, .024), (10, 18, .034, .066, .024))):
        for i in range(n):
            a = lerp(74, 286, (i + .5 * (lay % 2)) / (n - .5))
            pts = H.flow(a, el + r.uniform(-5, 5), lift, steps=4, arc=r.uniform(-.10, .10))
            d = aim(a, 0)
            kick = r.uniform(.002, .014)
            e = pts[-1]
            pts += [e + (d * kick * .5 + Vector((0, 0, -L * .55))) * k, e + (d * (kick * 1.5) + Vector((r.uniform(-.018, .018), 0, -L * r.uniform(.8, 1.15)))) * k]
            H.lock(pts, w * r.uniform(.88, 1.1), .010, n=20, root=.40, taper=2.3, twist=r.uniform(-22, 22))
    # sides over the ears
    for m in (1, -1):
        for i, (a, el, L) in enumerate(((66, -4, .066), (80, -8, .060), (56, 6, .070))):
            pts = H.flow(m * a, el, .024 + .004 * i, steps=4)
            e, d = pts[-1], aim(m * a, 0)
            pts += [e + (d * .006 + Vector((0, -.004, -L * .55))) * k, e + (d * .012 + Vector((m * -.006, -.012, -L))) * k]
            H.lock(pts, .019, .009, n=20, root=.4, taper=2.3, twist=m * 14)
    # Side part. Two fans sweep away from one another, then curl in at the
    # temples. The long centre lock falls between the brows, clear of the eyes.
    def sweep(x, arch, bend, tip, width, twist, lift=.0, tone=None):
        root = hd.out(aim(x * 350, 78), -.002)
        p = [root, hd.at(x, .118, .018 + lift), hd.at(*arch, .035 + lift),
             hd.at(*bend, .029 + lift), hd.at(*tip, .014 + lift)]
        H.lock(p, width, width * .50, n=26, root=.26, taper=2.7, twist=twist, tone=tone)

    sweep(-.045, (-.085, .072), (-.100, .010), (-.089, -.062), .018, -25)
    sweep(-.027, (-.067, .079), (-.089, .035), (-.109, -.010), .022, 19)
    sweep(-.012, (-.048, .084), (-.065, .035), (-.084, -.018), .020, -22)
    sweep(.001, (-.025, .078), (-.046, .044), (-.076, .005), .026, 18)
    sweep(.019, (-.002, .088), (-.014, .041), (-.034, .012), .023, -12, .005)
    sweep(.023, (.019, .085), (.013, .041), (-.009, -.017), .019, 24)
    sweep(.031, (.045, .088), (.065, .050), (.079, -.016), .023, -21)
    sweep(.044, (.076, .074), (.090, .024), (.086, -.053), .021, 16)
    sweep(.052, (.086, .071), (.104, .035), (.110, -.012), .016, -10)
    # Fine, lifted locks with warm edges break the heavy shapes at the hairline.
    sweep(.016, (-.003, .079), (-.036, .042), (-.071, .018), .008, 22, .016, .13)
    sweep(.025, (.026, .083), (.023, .039), (.004, -.006), .007, -15, .012, .075)
    sweep(.032, (.063, .095), (.078, .048), (.101, .012), .009, 25, .011, .10)
    sweep(-.023, (-.059, .082), (-.087, .040), (-.095, -.022), .008, -19, .013, .08)
    # crown tufts, and the one that never lies down
    for i in range(15):
        a = 45 + 270 * i / 14 + r.uniform(-7, 7)
        pts = H.flow(a, r.uniform(20, 34), .030, steps=4, arc=r.uniform(-.16, .16))
        d = (pts[-1] - pts[-2]).normalized()
        out = aim(a, 0)
        pts += [pts[-1] + (d * .020 + out * r.uniform(.002, .008)) * k, pts[-1] + (d * r.uniform(.034, .046) + out * r.uniform(.010, .022)) * k]
        H.lock(pts, r.uniform(.0150, .0195), .010, n=22, root=.40, taper=2.1, twist=r.uniform(-28, 28))
    w = hd.out(aim(151, 81), .009)
    for dx, dy, h_, wd in ((-.030, -.006, .048, .0105), (.015, .016, .035, .007), (-.018, -.015, .037, .006)):
        H.lock([w, w + Vector((dx * .25, dy * .2, h_ * .62)) * k, w + Vector((dx, dy, h_)) * k, w + Vector((dx * 2.1, dy * 1.5, h_ * .72)) * k], wd, .007, n=16, root=.45, taper=1.65)


def gold(mb, c, r, t, axis, w, col="#f2c14e", segs=26, mat="metal"):
    """A plain metal ring."""
    axis = Vector(axis).normalized()
    u = axis.cross(Z if abs(axis.z) < .9 else X).normalized()
    v = axis.cross(u)
    n0 = len(mb.v)
    rows = []
    for i in range(segs):
        a = TAU * i / segs
        d = u * math.cos(a) + v * math.sin(a)
        rows.append([mb.vert(Vector(c) + d * r + (d * math.cos(b) + axis * math.sin(b)) * t, col, w, (d * math.cos(b) + axis * math.sin(b)))
                     for b in [TAU * j / 8 for j in range(8)]])
    for i in range(segs):
        for j in range(8):
            q = (rows[i][j], rows[(i + 1) % segs][j], rows[(i + 1) % segs][(j + 1) % 8], rows[i][(j + 1) % 8])
            a, b, c_ = (mb.v[x] for x in q[:3])
            mb.face(q if (b - a).cross(c_ - a).dot(mb.n[q[0]]) > 0 else q[::-1], mat)
    mb.custom_normals = True


def solid(mb, m0, mat=None, w=None):
    """Give plain shapes (boxes, balls) added since vertex m0 their own normals."""
    acc = {}
    start = next((i for i, f in enumerate(mb.f) if min(f[0]) >= m0), len(mb.f))
    for idx, _, soft in mb.f[start:]:
        a, b, c = (mb.v[i] for i in idx[:3])
        n = (b - a).cross(c - a)
        for i in idx:
            acc[i] = acc.get(i, Vector()) + n
    for i in range(m0, len(mb.v)):
        n = acc.get(i, Z)
        mb.n[i] = n.normalized() if n.length > 1e-12 else Z.copy()
        p = mb.v[i]
        mb.uv[i], mb.uv2[i] = (p.x, p.y), (p.z, 0)


# ===================================================================== clothes
def wear_vima(s):
    b, J, W, mb = s.b, s.b.J, s.w, s.body
    ivory, butter, dawn = "#fff8ea", "#ffe6b0", "#f8b67c"
    near = s.near
    waist = J["spine"].z + .040
    pit = min(p[2] for p, x in zip(b.v, b.vsets) if CHEST in x and DELTOID in x)
    ring = [p for p, x in zip(b.v, b.vsets) if abs(p[2] - waist) < .012 and not x & ARM]
    y0 = (max(p[1] for p in ring) + min(p[1] for p in ring)) / 2
    wx, wy = max(p[0] for p in ring), (max(p[1] for p in ring) - min(p[1] for p in ring)) / 2
    axis = lambda z: Vector((0, y0, z))
    turn = lambda a: Vector((math.sin(a), -math.cos(a), 0))

    def neckline(p):
        ax = abs(p.x)
        if p.y < y0:
            top = J["neck"].z - .064 - .022 * smooth(.030, .0, ax)
        else:
            top = J["neck"].z - .085
        return lerp(top, pit - .010, smooth(.066, .112, ax))

    # bodice
    top = W.cut({CHEST, WAIST, DELTOID}, lambda p, n: p + n * .0055, keep=lambda p: waist - .035 < p.z < neckline(p) + .016 and abs(p.x) < .150, relax=3)
    top.relax(.4)

    def to_line(p):
        for _ in range(3):
            q = Vector((p.x, p.y, neckline(p)))
            hit, n, _, _ = b.tree.find_nearest(q)
            p = hit + n * .0058
        return p
    for i, p in enumerate(top.v):
        d = neckline(p) - p.z
        if d < .040:
            q = Vector((p.x, p.y, neckline(p) - .040 * max(0, (d + .018) / .058)))
            hit, n, _, _ = b.tree.find_nearest(q)
            top.v[i] = hit + n * .0058
    top.snap(lambda p: p.z > waist + .05, to_line)
    top.relax(.25)
    top.emit(mb, lambda p, n: mix(ivory, butter, smooth(J["chest"].z + .06, waist, p.z) * .8), near, soft_n=2)
    tv = top.bvh()
    pts = [tv.ray_cast(Vector((0, -1, lerp(neckline(Vector((0, -.1, 0))) - .012, waist + .02, i / 7))), Y, 2)[0] + Vector((0, -.0016, 0)) for i in range(8)]
    strap(mb, pts, .0120, .0012, "#fff0cf", near, (0, -1, 0), "trim_sun", 30, uvrep=.034)
    for x in (.046, -.046):            # two seams that shape the waist
        pts = [tv.ray_cast(Vector((x * lerp(1.25, .72, i / 7), -1, lerp(J["chest"].z + .072, waist + .02, i / 7))), Y, 2)[0] + Vector((0, -.0008, 0)) for i in range(8)]
        strap(mb, pts, .0011, .0010, "#e3b867", near, (0, -1, 0), "cloth", 24)
    for r in top.loops():
        if sum(top.v[i].z for i in r) / len(r) > waist + .03:
            trim(mb, top, r, .0145, "#fff3d6", near, "trim_sun", repeat=.036, smooth_n=6)

    # the long skirt: falls over a hidden petticoat, shorter in front
    hem = lambda a: lerp(.285, .070, .5 - .5 * math.cos(a))
    petti = W.sheet(26, 72, lambda t, a: axis(lerp(waist - .01, .05, t)) + turn(a) * lerp(wx * .9, .215, t ** .75) * (1 + .075 * math.cos(9 * a) * smooth(.1, .5, t)))
    under = W.sheet(64, 126, lambda t, a: axis(lerp(waist, hem(a), t)) + Vector((math.sin(a) * lerp(wx + .006, .345, t ** .85), -math.cos(a) * lerp(wy + .006, .330, t ** .85), 0))
                    * (1 + .045 * math.sin(a * 13 + math.sin(a * 3) * 1.4) * smooth(0, .5, t)))
    under = W.drape(under, lambda p: smooth(waist - .035, waist - .010, p.z), frames=30, stiff=9, bend=.30, mass=.20, extra=(petti,), gravity=.8)
    ut = under.bvh()
    names = []
    for i, a in enumerate((0, 45, 90, 135, 180, 225, 270, 315)):
        d = turn(math.radians(a))
        pts = []
        for z in (waist - .06, waist - .28, waist - .52, hem(math.radians(a)) + .02):
            h = ut.ray_cast(axis(z) + d * .8, -d, .8)[0]
            pts.append(h or axis(z) + d * .2)
        s.chains[f"Skirt{chr(65 + i)}"] = ("Hips", pts)
        names.append(f"Skirt{chr(65 + i)}")
    sw = s.skirt_w(waist - .02, names)

    def dusk(p, n=None):
        t = smooth(waist - .10, .12, p.z)
        return mix(mix(ivory, "#ffeabb", smooth(0, .55, t)), dawn, smooth(.45, 1.0, t))
    under.emit(mb, dusk, sw, soft_n=3)
    for r in under.loops():
        if under.v[r[0]].z < waist - .2:
            trim(mb, under, r, .032, "#fff0cf", sw, "trim_sun", repeat=.084)

    # two rings of petals over it, like the flower she has never held
    def petals(count, phase, L, wide, flare, lift, c0, c1):
        for i in range(count):
            a0 = TAU * (i + phase) / count
            vary = 1 + .06 * math.sin(i * 2.4)

            def at(t, u):
                w = wide * (lerp(.66, 1, smooth(0, .42, t)) if t < .42 else max(0.0, 1 - ((t - .42) / .58) ** 2.3) ** .72)
                z = waist + .006 - L * vary * t + .020 * smooth(.72, 1, t) ** 2
                r = lerp(wx + .010, wx + flare, t ** .85)
                a = a0 + u * w / r
                d = turn(a)
                h = ut.ray_cast(axis(z) + d * .8, -d, .8)[0]
                r = max(r, (h - axis(z)).length + .004 if h else 0) + lift
                r += .012 * (1 - u * u) - .006 * math.exp(-(u / .16) ** 2) * smooth(0, .2, t) + .034 * smooth(.62, 1, t) ** 1.6
                return axis(z) + Vector((d.x * r, d.y * r * lerp(wy / wx, 1, smooth(0, .35, t)), 0))
            sh = W.sheet(20, 10, at, closed=False)
            sh.relax(.5)
            sh.relax(.5)
            tone = 1 + .055 * math.sin(i * 3.7 + phase * 5)

            def tint(p, n, a0=a0, tone=tone):       # deep at the root, a soft vein down the middle
                t = smooth(waist, waist - L * .85, p.z)
                a = math.atan2(p.x, -(p.y - y0)) - a0
                a = abs((a + math.pi) % TAU - math.pi)
                col = mix(mix(c0, "#d9652f", smooth(.35, 0, t) * .75), c1, t)
                return shade(col, tone * (1 - .13 * math.exp(-(a / .055) ** 2) * smooth(1, .6, t) - .07 * smooth(.10, .32, a) * (1 - t)))
            sh.emit(mb, tint, sw, soft_n=1, thick=.0034, inner=mix(c0, "#c9632f", .4))
            for r in sh.loops():
                trim(mb, sh, r, .0052, mix(c1, "#fff6d8", .55), sw, lift=.0022, smooth_n=1)
    petals(9, .5, .47, .078, .115, .003, "#e07f38", "#f6b845")
    petals(9, .0, .335, .072, .090, .012, "#ee9a3c", "#ffd66e")

    # bell sleeves that start below the shoulder
    for n, sg in (("_L", 1), ("_R", -1)):
        sh, el, wr = J["shoulder" + n], J["elbow" + n], J["wrist" + n]
        a0 = sh.lerp(el, .36)
        d1 = (wr - el).normalized()
        path = catmull([a0, el, wr, wr + d1 * .030], 60)
        cut = [0]
        for p, q in zip(path, path[1:]):
            cut.append(cut[-1] + (q - p).length)
        te = min(range(61), key=lambda i: (path[i] - el).length) / 60

        def at(t, a):
            i = min(int(t * 60), 59)
            c = path[i].lerp(path[i + 1], t * 60 - i)
            d = (path[min(i + 2, 60)] - path[max(i - 1, 0)]).normalized()
            u = d.cross(Y).normalized()
            q = u.cross(d).normalized()
            r = lerp(.0405, .0435, smooth(0, .3, t)) + .050 * smooth(.40, 1, t) ** 1.35
            r *= 1 + .150 * smooth(.35, 1, t) * math.sin(a * 7 + 1.3 * math.sin(a * 2)) + .035 * smooth(.16, .03, t) * math.sin(a * 17)
            o = u * math.cos(a) + q * math.sin(a)
            return c + o * r - Z * .050 * smooth(.5, 1, t) * (.35 + .65 * max(0, -o.z + .3))
        sl = W.sheet(38, 56, at)
        if (sl.v[sl.f[0][1]] - sl.v[sl.f[0][0]]).cross(sl.v[sl.f[0][2]] - sl.v[sl.f[0][0]]).dot(sl.v[sl.f[0][0]] - path[0]) < 0:
            sl.f = [q[::-1] for q in sl.f]
        ws = []
        for i in range(39):
            k = smooth(te - .13, te + .13, i / 38)
            ws += [{"UpperArm" + n: 1 - k, "LowerArm" + n: k}] * 56
        wt = sl.bvh()

        def arm_w(p, a0=a0, el=el, wr=wr, n=n):
            k = smooth(-.055, .055, (p - el).dot((wr - a0).normalized()))
            return {"UpperArm" + n: 1 - k, "LowerArm" + n: k}
        sl.emit(mb, lambda p, n_: mix(ivory, "#ffd9a2", smooth(el.z - .02, wr.z - .03, p.z)), ws, soft_n=2)
        for r in sl.loops():
            c = sum((sl.v[i] for i in r), Vector()) / len(r)
            if (c - a0).length < .08:
                trim(mb, sl, r, .0150, "#fff3d6", arm_w, "trim_sun", repeat=.036)
            else:
                trim(mb, sl, r, .0230, "#fff0cf", arm_w, "trim_sun", repeat=.060)

    # sash, cords, brooch, bow
    trees = [b.tree, top.bvh()]
    c = axis(waist + .006)
    cord = lambda r: [(r + r * math.cos(t), r * math.sin(t)) for t in [TAU * i / 8 for i in range(8)]]
    wrap(mb, trees, c, Z, [(-.004, -.031), (.012, -.030), (.0135, -.010), (.0115, .010), (.0120, .029), (-.004, .030)], "#e2744a", near, "cloth", 60, far=.15)
    R, dirs = wrap(mb, trees, c + Z * .030, Z, [(o + .006, u) for o, u in cord(.0036)], "#f0b93e", near, "metal", 60, far=.15)
    wrap(mb, trees, c - Z * .031, Z, [(o + .010, u) for o, u in cord(.0042)], "#f0b93e", near, "metal", 60, far=.15)
    br = c + dirs[0] * (R[0] + .017)
    hip = {"Spine": .6, "Hips": .4}
    m0 = len(mb.v)
    mb.ball(br, (.0135, .0065, .0135), "#b9532f", 18, 9, mat="metal", w=hip)
    for i in range(12):
        a = TAU * i / 12
        d = Vector((math.sin(a), 0, math.cos(a)))
        mb.tube([br + d * .012, br + d * .021, br + d * .029], [(.0048, .002), (.0052, .002), (.0004, .0006)], "#f6c64c", 7, 4, "metal", up=Y, ws={"Spine": .6, "Hips": .4})
    solid(mb, m0)
    by = y0 + wy + .020
    for x, L, out in ((-.030, .50, -.02), (.022, .42, .03)):
        pts = [Vector((x, by, waist)), Vector((x * 1.4, by + .050, waist - L * .30)), Vector((x * 1.7 + out * .4, by + .105, waist - L * .65)), Vector((x * 2.0 + out, by + .140, waist - L))]
        for q in pts[1:]:
            h = ut.ray_cast(Vector((q.x, 1, q.z)), -Y, 1)[0]
            if h:
                q.y = max(q.y, h.y + .022)
        strap(mb, pts, [.010, .019, .022, .026], .0020, "#e2744a", sw, (0, 1, .2), "cloth", 26)
    for k in (1, -1):
        c0 = Vector((-.004, by + .004, waist + .004))
        strap(mb, [c0, c0 + Vector((.036 * k, .026, .026)), c0 + Vector((.074 * k, .024, .014)), c0 + Vector((.056 * k, .014, -.016)), c0], [.008, .019, .022, .017, .008], .0020, "#ee8a55", hip.copy and (lambda p: hip), (0, .3, 1), "cloth", 28)
    m0 = len(mb.v)
    mb.ball((-.004, by + .010, waist + .004), (.013, .011, .016), "#e2744a", 14, 9, mat="cloth", w=hip)
    solid(mb, m0)

    # a small round mirror on a fine chain
    nk = J["neck"]
    c = Vector((0, nk.y, nk.z + .012))
    # Keep the pendant above the embroidered edge. Fit the bottom of the
    # chain and the mirror to the same chest surface and skin them together.
    R, dirs = wrap(mb, [b.tree], c, (0, -.61, 1), [(o + .0026, u) for o, u in cord(.0013)], "#f0b93e", near, "metal", 72, far=.16, calm=4)
    hook = c + dirs[0] * (R[0] + .004)
    c = hook - Z * .015
    skin = b.tree.ray_cast(c - Y * .2, Y, .24)[0]
    if skin is not None:
        c.y = min(c.y, skin.y - .008)
    w = near(hook)
    gold(mb, hook - Z * .001, .0037, .0012, -Y, w)
    gold(mb, c, .0125, .0019, (0, -1, .35), w)
    m0 = len(mb.v)
    mb.ball(c, (.0118, .0024, .0118), "#d0eeff", 24, 10, mat="metal", w=w, rot=(-19, 0, 0))
    solid(mb, m0)
    for n in ("_L", "_R"):
        wrap(mb, [b.tree], J["ankle" + n] + Vector((0, .004, .022)), (0, -.12, 1), [(o + .0002, u) for o, u in cord(.0024)], "#f0b93e", {"LowerLeg" + n: .7, "Foot" + n: .3}, "metal", 30, miss=.03, far=.055)
    s.covered += [lambda p, v: bool(v & {CHEST, WAIST, THIGH, DELTOID}) and p.z < neckline(p) - .014 and abs(p.x) < .118 and not v & {UPPER},
                  lambda p, v: bool(v & {CALF}) and p.z > .40]


def wear_sym(s):
    b, J, W, mb = s.b, s.b.J, s.w, s.body
    linen, teal, deep, brown = "#f7eedb", "#41737c", "#2b4f5b", "#6f5548"
    near = s.near
    waist = J["spine"].z + .006
    boot = J["knee_L"].z - .080
    ring = [p for p, x in zip(b.v, b.vsets) if abs(p[2] - waist) < .012 and not x & ARM]
    y0 = (max(p[1] for p in ring) + min(p[1] for p in ring)) / 2
    axis = lambda z: Vector((0, y0, z))

    # trousers, roomy, tucked into the boots
    tr = W.cut({THIGH, CALF, WAIST}, lambda p, n: p + n * (.010 + .016 * smooth(boot - .02, boot + .10, p.z) * smooth(waist, waist - .12, p.z)), keep=lambda p: boot - .05 < p.z < waist + .012, relax=3)
    tr = W.drape(tr, lambda p: max(smooth(waist - .05, waist - .01, p.z), smooth(boot + .03, boot, p.z)), frames=26, stiff=12, bend=.8, grow=.075)
    tr.emit(mb, lambda p, n: mix(brown, "#5a433a", smooth(boot + .22, boot, p.z)), near, soft_n=2, back=False)

    # shirt
    def loose(p, n):
        ax = abs(p.x)
        t = smooth(J["shoulder_L"].x, J["elbow_L"].x, ax)
        cuff = smooth(.07, .015, (Vector((ax, p.y, p.z)) - J["wrist_L"]).length)
        puff = .010 * smooth(waist, waist + .04, p.z) * smooth(waist + .13, waist + .05, p.z) * (ax < .15)
        return p + n * (lerp(.0095 + .019 * t, .0045, cuff) + puff)
    sh = W.cut({CHEST, WAIST, DELTOID, UPPER, FORE, NECK}, loose, keep=lambda p: abs(p.x) > .18 or waist - .035 < p.z < J["neck"].z + .050, relax=3)
    ends = [(J["wrist" + n], (J["elbow" + n] - J["wrist" + n]).normalized()) for n in ("_L", "_R")]
    nk = J["neck"]

    def pin_shirt(p):
        k = smooth(nk.z + .000, nk.z + .024, p.z) if abs(p.x) < .09 else 0
        for w_, d in ends:
            if (p - w_).length < .10:
                k = max(k, smooth(.045, .026, (p - w_).dot(d)))
        return max(k, smooth(waist + .006, waist - .016, p.z) if abs(p.x) < .17 else 0)
    sh = W.drape(sh, pin_shirt, frames=34, stiff=10, bend=.45, grow=.085, mass=.2)

    # an open waistcoat
    vtop = lambda p: J["neck"].z + .030
    gap = lambda z: lerp(.026, .052, smooth(waist + .10, nk.z - .02, z)) + .016 * smooth(waist + .060, waist + .012, z)
    vhem = lambda p: waist + .021 - .014 * smooth(.020, .060, abs(p.x)) * smooth(.120, .060, abs(p.x)) * (p.y < y0)
    ve = W.cut({CHEST, WAIST, DELTOID}, lambda p, n: p + n * .0225, relax=4,
               keep=lambda p: vhem(p) - .010 < p.z < vtop(p) and abs(p.x) < J["shoulder_L"].x + .014 and not (p.y < y0 and abs(p.x) < gap(p.z) - .008))
    ve.relax(.5)
    vt0 = b.tree

    def edge(p):
        x = math.copysign(gap(p.z), p.x)
        h = vt0.ray_cast(Vector((x, -1, p.z)), Y, 2)[0]
        return Vector((x, h.y - .0225, p.z)) if h else p
    ve.snap(lambda p: p.y < y0 and abs(p.x) < gap(p.z) + .034 and p.z > waist + .022, edge)
    ve.snap(lambda p: p.z < waist + .030, lambda p: Vector((p.x, p.y, vhem(p))))
    ve.relax(.4)
    ve.relax(.3)
    cover = ve.bvh()
    sh.limit(b.tree, lambda p: lerp(.0110, .0050, smooth(.55, .80, abs(p.x) / J["shoulder_L"].x)) if cover.find_nearest(p)[3] < .036 and abs(p.x) < J["shoulder_L"].x + .008 else None)       # closest at the ribs, where the arms rub
    sh.limit(b.tree, lambda p: .0050 if p.z > nk.z - .012 and Vector((p.x, p.y - nk.y, 0)).length < .088 else None)       # tucked under the neckerchief
    sh.emit(mb, lambda p, n: linen, b.tucked(near, cover), soft_n=2, back=False)
    ve.part, ribs = ["trunk"] * len(ve.v), lambda p: b.weight_on("trunk", p)       # stays where the ribs are, whatever the arms do
    ve.emit(mb, lambda p, n: mix(teal, "#386570", smooth(nk.z, waist, p.z)), ribs, soft_n=2, thick=.0042, inner="#d9b98a")
    for r in ve.loops():
        trim(mb, ve, r, .0165, deep, ribs, "trim_leaf", repeat=.052, lift=.0034, smooth_n=5)
    st = sh.bvh()
    skin_of = lambda x, z, tree=None: ((tree or st).ray_cast(Vector((x, -1, z)), Y, 2)[0] or Vector((x, y0 - .1, z)))
    # button band down the shirt
    pts = [skin_of(0, lerp(nk.z - .045, waist, i / 7)) + Vector((0, -.0018, 0)) for i in range(8)]
    strap(mb, pts, .0105, .0016, "#efe2c6", near, (0, -1, 0), "cloth", 24)
    m0 = len(mb.v)
    for i in range(4):
        q = skin_of(0, lerp(nk.z - .075, waist + .045, i / 3)) + Vector((0, -.0052, 0))
        mb.ball(q, (.0050, .0022, .0050), "#8a5a3a", 12, 6, mat="leather", w=near(q))
    # toggle that holds the waistcoat
    zt = J["chest"].z + .015
    a_, b_ = (skin_of(k * (gap(zt) + .004), zt, cover) + Vector((0, -.004, 0)) for k in (1, -1))
    mid = (a_ + b_) / 2 + Vector((0, -.004, -.004))
    solid(mb, m0)
    strap(mb, [a_, mid, b_], .0030, .0022, "#a9713f", ribs, (0, -1, 0), "leather", 12)
    m0 = len(mb.v)
    for q in (a_, b_):
        mb.ball(q + Vector((0, -.003, 0)), (.0085, .0050, .0085), "#e0a94a", 14, 7, mat="metal", w=ribs(q))
    solid(mb, m0)
    # cuffs
    for n in ("_L", "_R"):
        d = (J["elbow" + n] - J["wrist" + n]).normalized()
        wrap(mb, [st, b.tree], J["wrist" + n] + d * .022, d, [(-.002, -.018), (.0035, -.018), (.0050, -.014), (.0050, .012), (.0030, .017), (-.004, .017)], "#efe2c6", {"LowerArm" + n: 1}, "cloth", 36, miss=.03, calm=6, far=.062)
    # the patch
    el = J["elbow_L"] + Vector((.010, .040, .002))
    hit = min(sh.v, key=lambda p: (p - el).length)
    patch = [f for f in sh.f if (sum((sh.v[i] for i in f), Vector()) / 4 - hit).length < .034]
    used = sorted({i for f in patch for i in f})
    m = {i: k for k, i in enumerate(used)}
    nn = sh.normals()
    pt = Sheet([sh.v[i] + nn[i] * .0030 for i in used], [[m[i] for i in f] for f in patch])
    pt.relax(.5)
    pt.emit(mb, "#dc8a3e", near, "wool", soft_n=2, thick=.0024)
    for r in pt.loops():
        trim(mb, pt, r, .0085, "#dc8a3e", near, "trim_plain", repeat=.017, lift=.0016, smooth_n=5)

    # shirt tails, hanging loose under the belt
    tail = waist - .185
    ring = [p for p in sh.v if abs(p.z - waist) < .010 and abs(p.x) < .18]
    rx, ry = max(p.x for p in ring) + .002, (max(p.y for p in ring) - min(p.y for p in ring)) / 2 + .002
    ta = W.sheet(24, 110, lambda t, a: axis(lerp(waist - .016, tail + .030 * abs(math.sin(a)) ** 3, t)) + Vector((math.sin(a) * lerp(rx, rx + .066, t ** .8), -math.cos(a) * lerp(ry, ry + .064, t ** .8), 0))
                 * (1 + .040 * math.sin(a * 11 + math.sin(a * 3) * 1.5) * smooth(0, .6, t)))
    ta = W.drape(ta, lambda p: smooth(waist - .044, waist - .026, p.z), frames=26, stiff=10, bend=.6, mass=.2, extra=(tr,))
    tb = ta.bvh()
    trouser = tr.bvh()

    def sw(p):                          # too short to swing by itself: it rides on the trousers, and hangs across between the legs
        q = trouser.find_nearest(p)[0] or p
        k = .5 + .5 * smooth(0, .055, abs(p.x))
        out = {}
        for x, share in ((q.x, k), (-q.x, 1 - k)):
            for n, v in near(Vector((x, q.y, q.z - (.085 if p.y < y0 else .02) * smooth(waist - .03, waist - .10, p.z)))).items():
                out[n] = out.get(n, 0) + v * share
        return top4(out)
    ta.emit(mb, lambda p, n: mix(linen, "#ecdcbd", smooth(waist - .06, tail, p.z)), sw, soft_n=3)
    for r in ta.loops():
        if ta.v[r[0]].z < waist - .08:
            trim(mb, ta, r, .013, "#efe2c6", sw, "trim_plain", repeat=.030, lift=.0026, smooth_n=4)

    # belt, buckle, pouch, and the notebook with the songs nobody knows about
    trees = [st, tr.bvh(), b.tree, tb]
    c = axis(waist - .008)
    R, dirs = wrap(mb, trees, c, Z, band(.036, .0060), "#70432e", near, "leather", 64, far=.185)
    spot = lambda i, off=0.0: c + dirs[i % 64] * (R[i % 64] + off)
    q = spot(0, .0075)
    m0 = len(mb.v)
    for x, z, sx, sz in ((0, .020, .046, .0062), (0, -.020, .046, .0062), (.020, 0, .0062, .046), (-.020, 0, .0062, .046), (.004, 0, .036, .005)):
        mb.box(q + Vector((x, 0, z)), (sx, .007, sz), "#e2b04a", bevel=.002, mat="metal", w={"Hips": .6, "Spine": .4})
    solid(mb, m0)
    side = 1 if dirs[8].x > 0 else -1
    q = spot(8 * side, .029) - Z * .034
    ang = math.degrees(math.atan2(q.x, -(q.y - y0)))
    hipw = {"Hips": .8, "UpperLeg_L": .2}
    po = Soft(.0048, .010)
    po.slab(q, (.028, .019, .032), "#8d5735", r=.013, rot=(0, 0, ang), taper=(.86, .9))
    po.egg(q - Z * .008, (.028, .023, .024), "#8d5735", rot=(0, 0, ang))
    po.build(mb, "leather", hipw)
    po = Soft(.0048, .006)
    po.slab(q + Z * .019 + dirs[8 * side] * .003, (.031, .021, .016), "#a56c40", r=.009, rot=(0, 0, ang))
    po.build(mb, "leather", hipw)
    m0 = len(mb.v)
    mb.ball(q + Z * .010 + dirs[8 * side] * .0235, (.0055, .0055, .0055), "#e2b04a", 12, 7, mat="metal", w=hipw)
    k = 27 * side
    q = spot(k, .024) - Z * .038
    ang = math.degrees(math.atan2(q.x, -(q.y - y0)))
    mb.box(q, (.060, .020, .082), "#8c3f3c", (0, 6, ang), bevel=.003, mat="leather", w={"Hips": 1})
    mb.box(q + Z * .003, (.056, .0150, .083), "#f4e9cf", (0, 6, ang), bevel=.001, mat="cloth", w={"Hips": 1})
    mb.box(q, (.0615, .0215, .007), "#e2b04a", (0, 6, ang), bevel=.002, mat="leather", w={"Hips": 1})
    solid(mb, m0)

    # satchel: strap over the left shoulder, bag on the right hip
    allv, allf = [], []
    for g in (ve, sh, ta):
        allf += [tuple(i + len(allv) for i in f) for f in g.f]
        allv += [tuple(p) for p in g.v]
    outer = BVHTree.FromPolygons(allv, allf)

    def hug(p, off):
        ctr = Vector((0, y0, p.z))
        d = (p - ctr).normalized()
        h = outer.ray_cast(ctr + d * .20, -d, .20)[0]
        return (h or ctr + d * .13) + d * off
    hx = max(abs(p.x) for p in ta.v if abs(p.z - waist + .10) < .02 and p.x < 0)
    core = Vector((.080, .006, nk.z - .075))

    def over(deg):                      # a point on top of the shoulder, seen from inside it
        d = Vector((0, -math.sin(math.radians(deg)), math.cos(math.radians(deg))))
        h = outer.ray_cast(core + d * .20, -d, .20)[0]
        return (h or core + d * .08) + d * .0088
    line = ((.080, nk.z - .030), (.066, nk.z - .075), (.042, nk.z - .130), (.008, nk.z - .190))
    low = ((-22, .115), (-42, .068), (-60, .026), (-74, -.012))
    front, rear = ([over(k) for k in ((0, 28, 52) if dy < 0 else (0, -28, -52))] + [hug(Vector((x, y0 + dy, z)), .0088) for x, z in line]
                   + [hug(Vector((math.sin(math.radians(a)) * .1, y0 + math.copysign(math.cos(math.radians(a)) * .1, dy), waist + z)), .0050) for a, z in low] for dy in (-.1, .1))
    for path in (front, rear):          # leather does not follow every wrinkle
        for _ in range(2):
            path[1:-1] = [(path[i - 1] + path[i] * 2 + path[i + 1]) / 4 for i in range(1, len(path) - 1)]
        for i in range(4, len(path)):
            q = hug(path[i], .0084)
            if (q - axis(q.z)).length > (path[i] - axis(path[i].z)).length:
                path[i] = q
        fine = catmull(path[:6], 26)    # over the shoulder every step has to lie on top
        for i, p in enumerate(fine):
            o = Vector((p.x, core.y, core.z - .02))
            d = Vector((0, p.y - o.y, p.z - o.z))
            far, d = d.length, d.normalized()
            h = outer.ray_cast(o + d * .20, -d, .20)[0]
            if h and (h - o).length + .0084 > far:
                fine[i] = h + d * .0084
        path[:6] = fine
    bag = Vector((-(hx + .036), y0 - .004, waist - .118))
    def slung(p):                       # it lies on the waistcoat, so it goes where the waistcoat goes
        k = smooth(waist - .02, waist + .05, p.z)
        w = {n: v * (1 - k) for n, v in near(p).items()}
        for n, v in ribs(p).items():
            w[n] = w.get(n, 0) + v * k
        return {n: v for n, v in w.items() if v > .001}
    for pts, dy in ((front, -.045), (rear, .045)):
        strap(mb, pts + [bag + Vector((.012, dy, .085)), bag + Vector((.004, dy * 1.2, .040))], .0115, .0030, "#9c6338", slung, lambda p: Vector((p.x * smooth(nk.z, nk.z - .10, p.z), p.y - y0, lerp(.10, .16, smooth(nk.z - .10, nk.z, p.z)))).normalized(), "leather", 96)
    bw = {"Hips": .8, "UpperLeg_R": .2}
    sb = Soft(.0058, .016)
    sb.slab(bag, (.026, .078, .058), "#a4683a", r=.018, taper=(.80, .95))
    sb.egg(bag + Vector((-.006, 0, -.014)), (.034, .070, .044), "#a4683a")
    sb.build(mb, "leather", bw)
    sb = Soft(.0052, .010)
    sb.slab(bag + Vector((-.008, 0, .030)), (.028, .083, .034), "#c08650", r=.013, rot=(0, 7, 0))
    sb.egg(bag + Vector((-.026, 0, .002)), (.010, .046, .026), "#c08650", k=.012)
    sb.build(mb, "leather", bw)
    m0 = len(mb.v)
    mb.box(bag + Vector((-.039, 0, -.004)), (.006, .022, .050), "#7d4c2c", (0, 4, 0), bevel=.002, mat="leather", w=bw)
    mb.box(bag + Vector((-.0425, 0, -.014)), (.004, .017, .015), "#e2b04a", (0, 4, 0), bevel=.0015, mat="metal", w=bw)
    for i, (cc, y, z) in enumerate((("#7fae5c", -.058, .060), ("#9cc26a", -.046, .068), ("#6f9c58", -.036, .056), ("#8a7bc0", -.050, .074), ("#a493d6", -.040, .078))):
        p0 = bag + Vector((.004, y, .040))
        mb.blade([p0, p0 + Vector((-.004, y * .06, z * .6)), p0 + Vector((-.012, y * .25 - .004 * i, z))], [.0026, .0085 if i < 3 else .0045, .0010], cc, mat="cloth", up=(1, .2, 0), w=bw)
    solid(mb, m0)

    # neckerchief, tied by someone in a hurry
    sc = Soft(.0046, .012)
    n_ = 18
    lp, rad = [], []
    for i in range(n_ + 1):
        a = TAU * i / n_
        f = max(0, math.cos(a)) ** 1.5
        lp.append(Vector((math.sin(a) * .070, nk.y - .002 - math.cos(a) * .067, nk.z + .031 - .036 * f - .004 * math.cos(2 * a))))
        rad.append(.0225 + .0065 * f + .002 * math.sin(a * 3))
    sc.limb(lp, rad, "#df7c35", n=36)
    kn = Vector((.010, nk.y - .096, nk.z - .012))
    sc.egg(kn, (.0165, .0135, .0150), "#cf6a2b", k=.006)
    sc.limb([kn, kn + Vector((.016, -.012, -.026)), kn + Vector((.026, -.006, -.062))], [.009, .0155, .0060], "#df7c35", k=.006, squash=((.3, 1, 0), .42))
    sc.limb([kn, kn + Vector((-.014, -.012, -.022)), kn + Vector((-.026, -.004, -.050))], [.009, .0145, .0060], "#e58941", k=.006, squash=((-.3, 1, 0), .42))
    sc.warp = lambda q: .0022 * np.sin(np.arctan2(q[..., 0], -(q[..., 1] - nk.y)) * 9 + q[..., 2] * 150) * (q[..., 2] > nk.z - .02)
    sc.build(mb, "wool", lambda p: {"Chest": 1} if p.z < nk.z - .02 else {"Chest": .75, "Neck": .25})

    # The same sprig as the one in his bag, set in brass at the knot.
    pin = kn - Y * .014
    gold(mb, pin, .014, .0018, -Y, {"Chest": 1}, "#f7c75a")
    m0 = len(mb.v)
    mb.ball(pin, (.013, .0035, .013), "#204855", 16, 8, mat="metal", w={"Chest": 1})
    for dx, dz in ((-.008, .005), (.003, .010), (.009, .000)):
        base = pin - Y * .004 - Z * .006
        end = pin - Y * .004 + Vector((dx, 0, dz))
        mb.blade([base, base.lerp(end, .55) - Y * .001, end], [.0007, .0032, .0002], "#ffe491", mat="metal", up=-Y, w={"Chest": 1}, fold=.3)
    solid(mb, m0)
    boots(s, boot, "#84523a", "#46302a", "#b07c50")
    hide = nk.z - .030
    s.covered += [lambda p, v: bool(v & {CHEST, WAIST, THIGH, CALF, ANKLE, DELTOID, UPPER}) and p.z < hide, lambda p, v: bool(v & {CHEST, DELTOID, UPPER}),
                  lambda p, v: bool(v & FEET), lambda p, v: bool(v & {FORE}) and (p - J["wrist_L" if p.x > 0 else "wrist_R"]).length > .030]


def boots(s, top, col, sole, cuff, straps=True):
    """Soft leather boots modelled around each leg."""
    b, J, mb = s.b, s.b.J, s.body
    fs = s.sp.get("body", {}).get("foot", 1.0)
    for n, sg in (("_L", 1), ("_R", -1)):
        A, B, T = J["ankle" + n], J["ball" + n], J["toe" + n]
        cs, rs = [], []
        for i in range(6):
            # Even a child's shoe needs a downward shaft or the cuff turns inside out.
            z = lerp(top, min(.125, top - .026), i / 5)
            q = np.array([p for p, x in zip(b.v, b.vsets) if x & {CALF, ANKLE} and p[0] * sg > 0 and abs(p[2] - z) < .016])
            m = q.mean(0)
            cs.append(Vector((float(m[0]), float(m[1]), z)))
            rs.append(float(np.hypot(q[:, 0] - m[0], q[:, 1] - m[1]).mean()) + lerp(.016, .012, i / 5))
        f = Soft(.0062, .030)
        f.limb(cs, rs, col)
        f.limb([cs[-1], (A.x, A.y + .010, .070)], [rs[-1], .042 * fs], col)
        f.egg((A.x, A.y + .024, .044), (.038 * fs, .040 * fs, .044), col)
        f.limb([(A.x, A.y + .004, .074), (lerp(A.x, B.x, .5), lerp(A.y, B.y, .5), .062), (B.x, B.y, .046)], [.041 * fs, .037 * fs, .039 * fs], col)
        f.egg((T.x - .004 * sg, T.y + .034, .038 * fs ** .5), (.0425 * fs, .056 * fs, .036 * fs ** .5), col)
        f.slab((A.x, A.y - .05, -.086), (.2, .3, .1), None, op="-", k=.006, r=.002)
        f.slab((cs[0].x, cs[0].y, top + .095), (.2, .2, .1), None, op="-", k=.004, r=.002)
        f.warp = lambda q, A=A: .0030 * np.sin(q[..., 2] * 230 + q[..., 0] * 40) * np.exp(-((q[..., 2] - .118) / .035) ** 2) * (q[..., 1] < A.y + .02)
        f.paint.append(lambda P, N, C: blend(C, shade(col, .74), ramp(P[:, 2], .075, .015) * .8))
        P, F, _ = f.build(mb, "leather", s.near)
        tree = BVHTree.FromPolygons([tuple(map(float, p)) for p in P], [tuple(int(i) for i in q) for q in F])
        low = [(float(p[0]), float(p[1])) for p in P if p[2] < .040]
        ring = resample(convex(sorted(set((round(x, 4), round(y, 4)) for x, y in low))), 44)
        cx, cy = sum(p[0] for p in ring) / 44, sum(p[1] for p in ring) / 44
        heel = lambda y: smooth(A.y - .012, A.y + .004, y)
        rows = [[Vector((cx + (x - cx) * k, cy + (y - cy) * k, z + (.004 * (1 - heel(y)) if z == 0 else 0))) for x, y in ring] for z, k in ((0, .95), (.004, 1.015), (.017, 1.035), (.023, 1.0), (.023, .90))]
        m0 = len(mb.v)
        y0, y1 = B.y + .025, B.y - .015
        mb.rings(rows, [sole, sole, shade(sole, 1.08), cuff, col], "leather", True, True, lambda p, i=0: {"Toes" + n: smooth(y0, y1, p.y), "Foot" + n: 1 - smooth(y0, y1, p.y)})
        solid(mb, m0)
        up = (cs[0] - cs[1]).normalized()
        depth = min(1.0, (top - A.z) / .16)
        profile = [(-.004, -.030), (.0075, -.030), (.0120, -.022), (.0135, .008), (.0110, .022), (.0040, .026), (-.0080, .018), (-.0140, -.004)]
        wrap(mb, [tree], cs[0] - up * (.024 * depth), up, [(o, z * depth) for o, z in profile], cuff, {"LowerLeg" + n: 1}, "leather", 44, far=.095)
        if not straps:
            # Follow the actual curved instep. Each lace keeps the weights of
            # the leather underneath when the wearer rises onto their toes.
            def on_boot(u, t):
                p = A.lerp(B, t)
                p.x += u * .017 * fs
                p.z = .19
                return tree.ray_cast(p, -Z, .18)[0]
            m0 = len(mb.v)
            for u in (-1, 1):
                for t in (.48, .65):
                    pts = [on_boot(u * (1 - 2 * a), t + .17 * a) for a in (0, .25, .5, .75, 1)]
                    if all(p is not None for p in pts):
                        mb.tube([p + Z * (.003 + u * .001) for p in pts], [.0024] * 5, cuff, 6, 8, "leather", ws=lambda p, i: s.near(p))
            solid(mb, m0)
        if straps:
            for z, tilt in ((.112, .22), (.188, .10)):
                i = min(range(6), key=lambda i: abs(cs[i].z - z))
                c = Vector((cs[i].x, cs[i].y, z))
                R, dirs = wrap(mb, [tree], c, (0, -tilt, 1), band(.015, .0036), shade(col, .66), s.near, "leather", 40, miss=.04, far=.085)
                k = min(range(40), key=lambda k: -dirs[k].x * sg + abs(dirs[k].y + .35))
                q = c + dirs[k] * (R[k] + .004)
                m0 = len(mb.v)
                mb.box(q, (.019, .006, .019), "#e2b04a", (0, 0, math.degrees(math.atan2(dirs[k].x, -dirs[k].y))), bevel=.002, mat="metal", w=s.near(q))
                solid(mb, m0)


def convex(p):
    def half(pts):
        h = []
        for q in pts:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (q[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (q[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(q)
        return h[:-1]
    return half(p) + half(p[::-1])


def resample(poly, n):
    d = [0]
    q = poly + poly[:1]
    for a, b in zip(q, q[1:]):
        d.append(d[-1] + math.dist(a, b))
    out = []
    for i in range(n):
        t = d[-1] * i / n
        k = next(j for j in range(len(d) - 1) if d[j] <= t <= d[j + 1])
        u = (t - d[k]) / ((d[k + 1] - d[k]) or 1)
        out.append((lerp(q[k][0], q[k + 1][0], u), lerp(q[k][1], q[k + 1][1], u)))
    return out


CAST = {
    "vima": dict(body=dict(male=0.0, leg=1.06, slim=.88), head=.915,
                 face=dict(jaw=.958, chin=.006, cheeks=1.13, wide=.945, full=.18, bones=.54, square=.09, nose=.99, tip=.89),
                 skin="#ffe1d1", flush="#ed8a7c", blush="#f58681", rosy=.82, hair="#493a62", hair_tip="#b69ace",
                 brow="#50334e", brows=dict(thick=.91, arch=.98, length=1.04), eye=(.0463, -.0185, .0403), mouth=(-.0815, .0277),
                 style=hair_vima, wear=wear_vima, stand="soft"),
    "sym": dict(body=dict(male=.62, leg=1.045, height=.985, slim=.93), head=.937, face=dict(jaw=1.005, nose=1.04, chin=.006, wide=.962, bones=.32, square=.20, cheeks=1.1, tip=.94),
                skin="#ffdfca", flush="#e9876a", hair="#492c30", hair_tip="#ae6543", brow="#55302a", brows=dict(thick=1.04, arch=.74, length=1.00),
                eye=(.0465, -.0180, .0405), mouth=(-.0810, .0285), rosy=1.14,
                style=hair_sym, wear=wear_sym, stand="strap"),
}


def everyone():
    from cast import VILLAGERS
    from folk import FOLK
    return {**CAST, **VILLAGERS, **FOLK}


def build(name):
    reset()
    tick = Clock(name)
    s = Person(name, everyone()[name])
    # Clothes and hair may add swinging bones, so they are laid out before the rig,
    # but they need body weights, which need the rig. Weigh the bare body first.
    tmp = s.b.rig(s.h.o.z + .145 * s.h.k)
    bpy.data.objects.remove(tmp)
    tick("body")
    s.sp["style"](s)
    portrait_hair(s)
    tick("hair")
    s.sp["wear"](s)
    tick("clothes")
    rig = s.rig()
    s.finish(rig, blend=True, tick=tick)


class Clock:
    def __init__(s, name):
        s.name, s.t = name, time.time()

    def __call__(s, what):
        print(f"[time] {s.name} {what}: {time.time() - s.t:.1f} s")
        s.t = time.time()


def build_all(only=None):
    for n in everyone():
        if not only or n in only:
            build(n)
