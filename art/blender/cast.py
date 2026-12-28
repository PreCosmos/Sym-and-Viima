"""The people of the village, and five of the unseen, who have looks of their own for the day somebody can see them."""
from garments import *

dn = lambda k, x, y, z: Vector((x, y, z)) * k


def nape(H, el=-34, L=.055, n=13, lift=.016, w=.021, kick=.016, seed=0):
    """Short hair at the back and sides."""
    r, k = H.rnd, H.k
    for lay in range(3):
        for i in range(n - lay):
            a = lerp(70, 290, (i + .5 * (lay % 2)) / (n - lay - .5))
            pts = H.flow(a, el + lay * 24 + r.uniform(-4, 4), lift + .008 * lay, steps=4, arc=r.uniform(-.08, .08))
            d, e = aim(a, 0), pts[-1]
            q = r.uniform(.5, 1.2) * kick
            pts += [e + (d * q * .4 + Vector((0, 0, -L * .55))) * k, e + (d * q + Vector((r.uniform(-.012, .012), 0, -L * r.uniform(.85, 1.1)))) * k]
            H.lock(pts, w * r.uniform(.88, 1.1), .010, n=18, root=.45, taper=2.4, twist=r.uniform(-18, 18))


# ----------------------------------------------------------------------- Maya
def hair_maya(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 21, whorl=(0, 74))
    H.cap(3)
    at = hd.o + dn(k, 0, .128, -.050)
    silver = lambda a: .55 if abs(abs(a) - 34) < 9 else H.rnd.uniform(-.10, .10)
    swept(H, aim(180, -14), at, n=25, lift=.020, tint=silver)
    bun(H, at + dn(k, 0, .030, -.006), .050 * k, (0, 1, -.25), strands=5)
    bangs(H, "swept", .82)
    m0 = len(s.hair.v)
    a, b = at + dn(k, -.075, .040, .030), at + dn(k, .080, .030, -.034)
    s.hair.tube([a, a.lerp(b, .5), b], [.0052, .0044, .0026], "#8a5a34", 8, 10, "leather", ws={"Head": 1})
    s.hair.ball(a, (.0085,) * 3, "#5f9a8a", 12, 8, mat="metal", w={"Head": 1})
    solid(s.hair, m0)
    for m in (1, -1):                             # two strands that never stay up
        for j, (x, L, w) in enumerate(((.080, .150, .0085), (.094, .110, .0065))):
            p = [hd.out(aim(m * 14, 74), .010), hd.at(m * x * .72, .100, .022), hd.at(m * x, .045, .026), hd.o + dn(k, m * (x + .022), -.066, -.03), hd.o + dn(k, m * (x + .018), -.070, -.03 - L)]
            H.lock(p, w, .005, n=26, root=.5, taper=2.2, twist=m * 24, tone=.35 if j else 0)


def wear_maya(s):
    f = Fit(s)
    w, nk = f.waist, f.nk
    sage, deep = "#86a27c", "#4d6a50"
    sh = f.shirt(sleeve=1.0, neck=.052)
    robe = f.skirt(w + .012, .135, .205, lambda p, n: mix("#f2e6cd", "#dcc8a4", smooth(w, .15, p.z)), folds=(11, .045), petti=.15)
    for r in robe.loops():
        if robe.v[r[0]].z < .4:
            trim(s.body, robe, r, .026, "#c98f5a", f.sw, "trim_wave", repeat=.070)
    vest = f.coat(lambda p, n: mix(sage, "#769270", smooth(nk.z, w, p.z)), deep, lambda z: lerp(.034, .060, smooth(w + .08, nk.z - .02, z)), w + .004, under=sh)
    sh.emit(s.body, "#f6ecd6", s.b.tucked(s.near, vest.bvh()), soft_n=2, back=False)
    f.cuffs(sh, 1.0, "#e9dcbf")
    f.tails(w + .020, .215, 24, .262, lambda p, n: mix("#769270", "#5f8064", smooth(w, .25, p.z)), deep, over=(robe,))
    f.belt(w + .004, "#49604f", high=.066, fat=.0085, buckle=None, mat="cloth")
    f.belt(w + .004, "#a9743f", high=.014, fat=.0120, buckle="#e2b04a")
    f.bottle(9, "#7fc4b0")
    f.bottle(12, "#d98f6a", size=.9)
    f.herbs(-9, ("#7fae5c", "#a5c674", "#6f9c58", "#b7a0d8", "#93b86a"))
    f.pouch(-16, "#8d5f3c")
    f.shawl(["#7c5272", "#8a5c7c", "#8a5c7c", "#7c5272", "#7c5272", "#c99a6a", "#7c5272"], wide=.235, drop=.185, point=.55, edge="#d8b27a")
    boots(s, .235, "#8a6246", "#4a362e", "#ad8560", straps=False)
    f.trousers(.235, "#4c4038", room=.0, grow=.01, up=s.b.J["knee_L"].z + .100)     # stockings, for when the skirt swings
    f.hide(arms=1.0)


# --------------------------------------------------------------------- Father
def hair_father(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 33, whorl=(8, 66))
    H.cap(8)
    r = H.rnd
    nape(H, el=-36, L=.036, w=.022, kick=.008)
    for lay in range(2):                          # brushed back with wet hands, this morning
        for i in range(13 - lay * 2):
            a = lerp(-64, 64, i / (12 - lay * 2))
            d0, to = aim(a, hairline(a) - 5 + lay * 14), aim(180 - a * .35, 44)
            pts = [hd.out(slerp(d0, to, j / 5 * .72), lerp(.006, .030 + .006 * lay, math.sin(min(1, j / 5 * 1.6) * math.pi / 2))) for j in range(6)]
            pts.append(pts[-1] + (aim(180 - a * .5, 0) * .012 + Vector((0, 0, -.016))) * k)
            H.lock(pts, .022, .012, n=24, root=.22 if lay == 0 else .6, taper=3.2, twist=r.uniform(-10, 10), tone=.24 if abs(a) > 50 else None)
    for x, tip, w in ((-.018, (-.050, .034), .0135), (.006, (-.014, .040), .0110), (.036, (.062, .030), .0120)):
        H.lock([hd.out(aim(x * 420, 64), .014), hd.at(x * 1.3, .108, .030), hd.at((x + tip[0]) / 2 * 1.2, .070, .034), hd.at(tip[0], tip[1], .016)], w, .009, n=20, root=.5, taper=2.2, twist=r.uniform(-20, 20))
    for m in (1, -1):
        for i, (a, el, L) in enumerate(((64, -6, .040), (76, -10, .036), (56, 6, .040))):
            pts = H.flow(m * a, el, .018, steps=4)
            H.lock(pts + [pts[-1] + Vector((m * .002, .004, -L)) * k], .017, .008, n=16, root=.5, taper=2.6, tone=.12)
    beard(s, H, .084, 1.1)


def wear_father(s):
    f = Fit(s)
    w, low = f.waist, s.b.J["knee_L"].z - .100
    f.trousers(low, "#54504f", "#403c3d")
    sh = f.shirt(sleeve=.60, neck=.050, dip=.030, loose=.009, wide=.014, puff=.006, grow=.05)
    sh.emit(s.body, lambda p, n: mix("#b4553c", "#994331", smooth(f.nk.z, w, p.z)), s.near, soft_n=2, back=False)
    f.cuffs(sh, .60, "#a34a35", wide=.022, fat=1.8)
    f.apron(lambda p, n: mix("#a87850", "#8f6240", smooth(f.nk.z, .5, p.z)), f.nk.z - .125, .50, f.wx * 1.02, bib=.088, pocket="#9c6c46", edge="#6d4630")
    f.belt(w - .004, "#5a3c2c", high=.030)
    boots(s, low, "#5f4334", "#35281f", "#7d5a43", straps=False)
    f.hide(arms=.60)


# ------------------------------------------------------------------------ Ilo
def hair_ilo(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 47, whorl=(20, 72))
    H.cap(-4)
    r = H.rnd
    nape(H, el=-30, L=.048, w=.024, kick=.034)
    for i in range(12):                           # cut by an uncle, with a bowl, in poor light
        a = lerp(-74, 74, i / 11)
        end = lerp(-2, -14, abs(a) / 74) + r.uniform(-5, 5)
        pts = [hd.out(slerp(H.whorl, aim(a, 50), j / 3), lerp(.010, .028, j / 3)) for j in range(4)] + [hd.out(aim(a, 24), .036), hd.out(aim(a + r.uniform(-4, 4), end), .022)]
        H.lock(pts, .0215, .011, n=22, root=.45, taper=2.4, twist=r.uniform(-20, 20))
    for i in range(16):
        a = 360 * i / 16 + r.uniform(-11, 11)
        pts = H.flow(a, r.uniform(14, 34), .032, steps=4, arc=r.uniform(-.2, .2))
        d, o = (pts[-1] - pts[-2]).normalized(), aim(a, 0)
        pts += [pts[-1] + (d * .018 + o * .010 + Z * .004) * k, pts[-1] + (d * .030 + o * r.uniform(.020, .034) + Z * r.uniform(.002, .020)) * k]
        H.lock(pts, r.uniform(.015, .019), .010, n=20, root=.42, taper=2.0, twist=r.uniform(-30, 30))
    w = hd.out(H.whorl, .012)
    for dx, dy, h in ((-.034, -.006, .044), (.026, .020, .052), (.004, -.030, .034), (.040, -.012, .030)):
        H.lock([w, w + dn(k, dx * .3, dy * .3, h * .6), w + dn(k, dx, dy, h), w + dn(k, dx * 2, dy * 1.8, h * .85)], .0100, .007, n=14, root=.7, taper=2.0)


def wear_ilo(s):
    f = Fit(s)
    J, w, k = s.b.J, f.waist, f.k
    boot = J["ankle_L"].z + .070
    f.shorts(J["knee_L"].z + .035, "#7a5a44", room=.026)
    sh = f.shirt(sleeve=.36, neck=.040, dip=.03, loose=.014, wide=.022, puff=.012, tight=False, grow=.05)
    ochre = lambda p, n: mix("#e2a53c", "#cf8c30", smooth(f.nk.z, w - .2, p.z))
    sh.emit(s.body, ochre, s.near, soft_n=2)
    f.cuffs(sh, .355, "#f3cd7c", wide=.013, fat=1.5)
    sk = f.skirt(w + .004, w - .150, f.wx + .070, ochre, folds=(9, .05), chains=6, over=(f.worn[0],), frames=22)
    for r in sk.loops():
        if sk.v[r[0]].z < w - .08:
            trim(s.body, sk, r, .013, "#fbe6b4", f.sw, "trim_plain", repeat=.024, smooth_n=2)
    f.belt(w - .002, "#c9a878", high=.016, fat=.0080, buckle=None, mat="wool")
    f.pouch(-11, "#7f9a5c", size=.85, flap="#a4bd78")
    f.scarf("#c9453c", tails=((.026, .000, -.085, .017), (.004, -.006, -.060, .014)), fat=.95, stripes="#f3dcae")
    boots(s, boot, "#8d5a3a", "#4a3328", "#b9855a", straps=False)
    f.hide(arms=.36, legs=J["knee_L"].z + .055)
    # a wooden whistle on a string
    c = f.nk + Vector((-.012, 0, 0))
    p = f.hug(f.outer(), Vector((-.020, -.1, J["chest"].z - .012)), .006)
    m0 = len(s.body.v)
    s.body.cyl(p, .0062, .040, "#a8693c", 10, mat="leather", w={"Chest": 1}, rot=(0, 24, 0))
    solid(s.body, m0)


# ----------------------------------------------------------------------- Thea
def hair_thea(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 52, whorl=(0, 88))
    H.cap(4)
    top = hd.o + dn(k, 0, .046, .160)
    swept(H, aim(180, 66), top, n=25, lift=.030, w=.023)
    bun(H, top + dn(k, 0, .012, .030), .062 * k, (0, .25, 1), strands=6, turns=1.0, w=.50)
    path = [top + dn(k, .066 * math.cos(a), .012 + .066 * math.sin(a), -.006) for a in [TAU * i / 16 for i in range(17)]]
    braid(H, path, .0125 * k, .0125 * k, 26)
    for m in (1, -1):
        H.lock([hd.out(aim(m * 60, 26), .018), hd.out(aim(m * 70, 4), .024), hd.o + dn(k, m * .118, -.036, -.070), hd.o + dn(k, m * .108, -.044, -.098)], .008, .006, n=20, root=.5, taper=2.2, twist=30 * m)
    bangs(H, "swept", .62, -1)
    glasses(s, .0415)


def wear_thea(s):
    f = Fit(s)
    w = f.waist
    sh = f.shirt(sleeve=1.0, neck=.050, loose=.012, wide=.022)
    sh.emit(s.body, "#efe6da", s.near, soft_n=2, back=False)
    f.cuffs(sh, 1.0, "#d9c6b4")
    wine = lambda p, n: mix("#8a3f52", "#6d2f45", smooth(w, .1, p.z))
    sk = f.skirt(w + .020, .040, .255, wine, folds=(15, .05), petti=.19)
    for r in sk.loops():
        if sk.v[r[0]].z < .3:
            trim(s.body, sk, r, .030, "#d9a765", f.sw, "trim_diamond", repeat=.070)
    f.belt(w + .016, "#5d2a3e", high=.034, fat=.0075, buckle=None, mat="cloth")
    ink, sky = "#3d4a7c", "#5f74ad"
    f.shawl([ink, ink, sky, ink, ink, "#e6c98a", ink, sky, ink, ink], wide=.232, drop=.190, point=.70, edge="#e6c98a", frames=36)
    boots(s, .155 * f.k + .02, "#6d4a42", "#3d2c28", "#8d655a", straps=False)
    f.trousers(.155 * f.k + .02, "#4a3436", room=.0, grow=.01, up=s.b.J["knee_L"].z + .100)     # stockings, for when the skirt swings
    f.hide(arms=1.0)


# ----------------------------------------------------------------------- Doro
def hair_doro(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 61, whorl=(0, 80))
    H.cap(4, off=.040)
    r = H.rnd
    pts = []
    n = 300
    for i in range(n):                            # a cloud of curls
        z = 1 - 2 * (i + .5) / n
        a = math.degrees(i * 2.399963) % 360
        el = math.degrees(math.asin(z))
        if el < hairline(a) + (3 if abs((a + 180) % 360 - 180) < 84 else 0):
            continue
        d = aim(a, el)
        L = lerp(.030, .052, smooth(-40, 50, el)) * r.uniform(.86, 1.12)
        pts.append((hd.out(d, L), hd.o + d * .02 * k))
    curls(H, pts, .030)
    # a folded cloth keeps it out of the dough
    n0 = [hd.out(aim(a, lerp(38, -8, smooth(20, 118, abs(a)))), .030 + .036 * smooth(26, 80, abs(a))) for a in range(-176, 181, 11)]
    strap(s.hair, n0, .0185 * k, .0035, "#e8893c", lambda p: {"Head": 1}, lambda p: (p - hd.o).normalized(), "wool", 80)


def wear_doro(s):
    f = Fit(s)
    w = f.waist
    low = s.b.J["knee_L"].z - .160
    f.trousers(low, "#6a5148", "#54403a", room=.022)
    sh = f.shirt(sleeve=.52, neck=.048, dip=.024, loose=.012, wide=.018, puff=.004)
    sh.emit(s.body, lambda p, n: mix("#d9795c", "#c4654c", smooth(f.nk.z, w, p.z)), s.near, soft_n=2, back=False)
    f.cuffs(sh, .52, "#f0b79c", wide=.020, fat=1.7)
    f.apron(lambda p, n: mix("#f1e4cb", "#e2cfa9", smooth(f.nk.z, .45, p.z)), f.nk.z - .105, .43, f.wx * 1.06, bib=.100, off=.016, pocket="#f6ecd8", edge="#e8893c")
    f.belt(w - .004, "#e8893c", high=.026, buckle=None, mat="wool")
    f.scarf("#f2d479", tails=((.024, -.004, -.045, .012), (-.022, -.004, -.042, .012)), fat=.80)
    boots(s, low, "#8a6a50", "#4e3a2c", "#a88668", straps=False)
    f.hide(arms=.52)


# ----------------------------------------------------------------------- Kass
def hair_kass(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 72, whorl=(-20, 70))
    H.cap(2)
    r = H.rnd
    base = hd.o + dn(k, 0, .126, -.060)
    s.chains["HairT"] = ("Head", [base + dn(k, 0, .014, -.01), base + dn(k, .01, .040, -.110), base + dn(k, .02, .046, -.220), base + dn(k, .02, .044, -.320)])
    swept(H, aim(180, -22), base, n=25, lift=.018)
    H.weights = follow(s, "HairT")
    bundle(H, [base, base + dn(k, 0, .036, -.04), base + dn(k, .01, .048, -.14), base + dn(k, .02, .046, -.25), base + dn(k, .02, .050, -.335)], n=13, spread=.028, w=.017)
    H.weights = lambda p: {"Head": 1}
    gold(s.hair, base + dn(k, 0, .010, -.012), .020 * k, .006 * k, (0, .8, -.6), {"Head": 1}, "#b98a3c")
    F = lambda q: [hd.at(x, z, d) if z < .118 else hd.out(aim(x * 420, lerp(52, 76, smooth(.118, .145, z))), d) for x, z, d in q]
    for q, w in ((((-.020, .143, .012), (-.050, .112, .030), (-.080, .060, .032), (-.092, .006, .026), (-.080, -.052, .017)), .0165),
                 (((-.012, .143, .014), (-.030, .114, .034), (-.056, .072, .038), (-.070, .026, .030), (-.062, -.016, .018)), .0140),
                 (((.010, .143, .012), (.050, .112, .026), (.090, .066, .028), (.106, .010, .024), (.110, -.052, .016)), .0150)):
        H.lock(F(q), w, .009, n=24, root=.45, taper=2.4, twist=r.uniform(-14, 14))
    for x, L in ((-.010, .042), (.010, .042), (0, .052), (-.019, .028), (.019, .028)):      # goatee, much regretted by his mother
        p = hd.at(x, -.1045, .003)
        H.lock([p, p + dn(k, x * .1, -.010, -L * .5), p + dn(k, -x * .5, -.006, -L)], .0075, .006, n=12, root=.8, taper=2.0)
    for m in (1, -1):
        H.lock([hd.at(m * .004, -.0665, .005), hd.at(m * .022, -.0705, .008), hd.at(m * .040, -.0640, .007)], .0042, .004, n=12, root=.8, taper=2.0)
    # the hat has seen more of the world than most people
    c = hd.o + dn(k, 0, .014, .098)
    tip = Matrix.Rotation(RAD(-7), 3, "X") @ Matrix.Rotation(RAD(5), 3, "Y")
    felt, rib = "#4c3a4e", "#c99a3c"
    prof = [(.121, -.004), (.124, .026), (.119, .062), (.104, .092), (.076, .100), (.040, .092), (.0, .090)]
    m0 = len(s.hair.v)

    def ring(rad, z, wob=0.0, n=48):
        return [c + tip @ dn(k, math.sin(a) * rad * (1 + wob * .10 * math.cos(2 * a)), -math.cos(a) * rad * 1.10, z + wob * (.030 * math.cos(2 * a + math.pi) + .010 * math.sin(3 * a))) for a in [TAU * i / n for i in range(n)]]
    s.hair.rings([ring(q, z) for q, z in prof], felt, "wool", True, True, {"Head": 1})
    brim = [(.118, .004, 0), (.160, .000, .3), (.205, .002, .8), (.232, .008, 1.1), (.236, .003, 1.1), (.205, -.006, .8), (.160, -.008, .3), (.118, -.006, 0)]
    s.hair.rings([ring(q, z, wb) for q, z, wb in brim], felt, "wool", False, False, {"Head": 1})
    s.hair.rings([ring(.1255, .000), ring(.1285, .004), ring(.1280, .026), ring(.1250, .030)], rib, "wool", False, False, {"Head": 1})
    solid(s.hair, m0)
    m0 = len(s.hair.v)
    a = c + tip @ dn(k, .122, .010, .018)
    for i, (x, y, z, col) in enumerate(((.060, .090, .110, "#5fb0a4"), (.074, .066, .074, "#e07a3c"))):
        s.hair.blade([a, a + dn(k, x * .5, y * .35, z * .7), a + dn(k, x, y, z), a + dn(k, x * 1.1, y * 1.6, z * 1.02)], [.004, .013, .014, .002], col, mat="cloth", up=(1, -.4, 0), w={"Head": 1}, fold=.2)
    solid(s.hair, m0)


def wear_kass(s):
    f = Fit(s)
    J, w, nk = s.b.J, f.waist, f.nk
    low = J["knee_L"].z - .085
    navy, deep, goldc = "#3c4f7a", "#2b3a5e", "#d9a545"
    f.trousers(low, "#7d6a58", "#665546", room=.0, grow=.02)
    sh = f.shirt(sleeve=.05, neck=.050, tight=False, grow=.04)
    gap = lambda z: lerp(.030, .070, smooth(w + .05, nk.z - .02, z))
    f.coat(lambda p, n: mix(navy, deep, .4 * smooth(nk.z, w, p.z)), goldc, gap, w + .004, sleeve=.98, off=.0230, band="trim_diamond", band_w=.0180, repeat=.046, wide=.004, under=sh, inner="#a8513e")
    sh.emit(s.body, "#f3e8d2", s.near, soft_n=2, back=False)
    f.tails(w + .020, low + .012, 24, .300, lambda p, n: mix(navy, deep, smooth(w, .25, p.z)), goldc, band="trim_diamond", band_w=.0180, repeat=.046, folds=(9, .045), inner="#a8513e", over=(f.worn[0],), gap=.024)
    f.belt(w + .004, "#8a5a34", high=.040, fat=.0110)
    for i, c, z in ((9, "#a8683c", 1.0), (15, "#6f8a5a", .85), (-9, "#8c3f3c", .95), (-15, "#a8683c", 1.1), (-22, "#54708a", .8)):
        f.pouch(i, c, size=z)
    f.scarf("#b8503c", tails=((.030, .000, -.130, .021), (-.012, -.004, -.105, .019)), fat=1.12, stripes="#f0c26a")
    boots(s, low, "#6d4a38", "#36271f", "#94694c")
    f.hide(arms=1.0)


# ---------------------------------------------------------------------- Petra
def hair_petra(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 83, whorl=(0, 84))
    H.cap(3)
    base = hd.o + dn(k, 0, .112, .108)
    s.chains["HairT"] = ("Head", [base + dn(k, 0, .016, .010), base + dn(k, 0, .100, .010), base + dn(k, 0, .140, -.085), base + dn(k, 0, .140, -.190)])
    swept(H, aim(180, 42), base, n=25, lift=.016, w=.020)
    H.weights = follow(s, "HairT")
    bundle(H, [base, base + dn(k, 0, .048, .026), base + dn(k, 0, .108, -.004), base + dn(k, 0, .142, -.090), base + dn(k, 0, .138, -.215)], n=17, spread=.036, w=.019, jag=.10, tip=.5)
    H.weights = lambda p: {"Head": 1}
    gold(s.hair, base + dn(k, 0, .014, .008), .023 * k, .0085 * k, (0, 1, .35), {"Head": 1}, "#4f8f8a", mat="wool")
    r = H.rnd
    for x, tip, w in ((.030, (.048, .020), .0110), (.018, (.022, .034), .0085), (-.026, (-.060, .012), .0120)):
        H.lock([hd.out(aim(x * 500, 70), .014), hd.at(x * 1.2, .100, .028), hd.at(tip[0] * 1.05, .062, .030), hd.at(tip[0], tip[1], .018)], w, .007, n=18, root=.5, taper=2.1, twist=r.uniform(-20, 20))
    for m in (1, -1):
        H.lock([hd.out(aim(m * 62, 30), .010), hd.out(aim(m * 72, 6), .018), hd.o + dn(k, m * .114, -.034, -.080)], .0085, .006, n=18, root=.5, taper=2.2)


def wear_petra(s):
    f = Fit(s)
    J, w, nk = s.b.J, f.waist, f.nk
    low = J["knee_L"].z - .070
    f.trousers(low, "#5a5560", "#45404c", room=.020)
    sh = f.shirt(sleeve=.20, neck=.054, dip=.040, loose=.0125, wide=.010, puff=.004, tight=False, grow=.02)
    sh.emit(s.body, lambda p, n: mix("#d8cfc0", "#bfb4a4", smooth(nk.z, w, p.z)), s.near, soft_n=2)
    f.cuffs(sh, .205, "#c2b6a4", wide=.013, fat=1.4)
    f.apron(lambda p, n: mix("#7a4a34", "#5f3828", smooth(nk.z, .5, p.z)), nk.z - .110, .44, f.wx * 1.03, bib=.082, pocket="#8a5840", edge="#3f2820")
    f.belt(w - .004, "#3f2f28", high=.046, fat=.0075)
    f.pouch(-13, "#6d4a34")
    f.scarf("#c03f3a", tails=((.034, .002, -.055, .016), (-.030, .002, -.050, .015)), fat=.9)
    for n in ("_L", "_R"):                        # thick leather gloves, tucked up the forearm
        c, d = f.on_arm(n, .90)
        wrap(s.body, [s.b.tree], c, d, [(-.004, -.030), (.0055, -.030), (.0075, -.022), (.0110, .038), (.0130, .046), (.0060, .048), (-.004, .040)], "#8d6040", {"LowerArm" + n: 1}, "leather", 36, miss=.03, calm=6, far=.075)
    boots(s, low, "#4f3c34", "#2b211d", "#6d5346")
    f.hide(arms=.20)


# ----------------------------------------------------------------------- Rhea
def hair_rhea(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 94, whorl=(6, 78))
    H.cap(3)
    r = H.rnd
    base = hd.o + dn(k, .070, .100, -.085)
    line = [base, hd.o + dn(k, .112, .060, -.150), hd.o + dn(k, .116, -.040, -.230), hd.o + dn(k, .104, -.100, -.340), hd.o + dn(k, .098, -.110, -.470), hd.o + dn(k, .094, -.106, -.560)]
    s.chains["HairT"] = ("Head", [line[0], line[2], line[3], line[4], line[5]])
    swept(H, aim(142, -24), base, n=25, lift=.020)
    H.weights = follow(s, "HairT")
    braid(H, line, .026 * k, .013 * k, 17, H.weights, tie="#4fa08c")
    e = line[-1]
    bundle(H, [e, e + dn(k, 0, 0, -.03), e + dn(k, 0, .004, -.075)], n=7, spread=.012, w=.010, jag=.08)
    H.weights = lambda p: {"Head": 1}
    F = lambda q: [hd.at(x, z, d) if z < .118 else hd.out(aim(x * 500, lerp(52, 78, smooth(.118, .145, z))), d) for x, z, d in q]
    for x, tx, tz, w in ((-.070, -.092, -.020, .0175), (-.046, -.066, .004, .0185), (-.020, -.034, .014, .0180), (.006, .002, .018, .0175), (.032, .038, .012, .0180), (.056, .072, .000, .0185), (.076, .096, -.026, .0170)):
        H.lock(F(((x * .35, .144, .012), (x * .8, .112, .028), (x, .072, .032), ((x + tx) / 2, .034, .030), (tx, tz, .017))), w, .009, n=22, root=.45, taper=2.6, twist=r.uniform(-10, 10))
    for m in (1, -1):
        H.lock([hd.out(aim(m * 66, 24), .014), hd.out(aim(m * 74, 0), .022), hd.o + dn(k, m * .118, -.044, -.080), hd.o + dn(k, m * .106, -.056, -.135)], .0100, .007, n=22, root=.5, taper=2.2, twist=m * 24)
    # thistle flower behind one ear
    c = hd.out(aim(-70, 22), .021)
    d = (c - hd.o).normalized()
    u = d.cross(Z).normalized()
    v = d.cross(u)
    m0 = len(s.hair.v)
    for i in range(9):
        a = TAU * i / 9
        q = u * math.cos(a) + v * math.sin(a)
        s.hair.blade([c, c + (q * .016 + d * .006) * k, c + (q * .030 + d * .004) * k], [.004, .0095, .002], "#e8f0ff" if i % 2 else "#9fb8f0", mat="cloth", up=d, w={"Head": 1})
    s.hair.ball(c + d * .006, (.0075,) * 3, "#f2c14e", 10, 7, mat="wool", w={"Head": 1})
    solid(s.hair, m0)


def wear_rhea(s):
    f = Fit(s)
    w, nk = f.waist, f.nk
    sh = f.shirt(sleeve=1.0, neck=.048, wide=.024)
    sh.emit(s.body, "#eef0e6", s.near, soft_n=2, back=False)
    f.cuffs(sh, 1.0, "#4fa08c")
    mustard = lambda p, n: mix("#dba43c", "#c28428", smooth(w, .2, p.z))
    sk = f.skirt(w + .020, .175, .270, mustard, folds=(14, .05), petti=.20)
    for r in sk.loops():
        if sk.v[r[0]].z < w - .2:
            trim(s.body, sk, r, .040, "#3f7f74", f.sw, "trim_wave", repeat=.090)
    f.belt(w + .012, "#3f7f74", high=.040, fat=.0080, buckle=None, mat="cloth", far=.150)
    a, b, c, d, e = "#3f7f74", "#f3e6c8", "#d9643c", "#dba43c", "#6a4a86"
    f.shawl([a, a, b, c, c, b, a, a, d, a, e, e, b, e, a, a, d, c], wide=.236, drop=.195, point=.85, edge=b, frames=36, bend=.7)
    boots(s, s.b.J["knee_L"].z - .150, "#7d5540", "#40302a", "#a57a5c", straps=False)
    f.trousers(s.b.J["knee_L"].z - .150, "#4a4a52", room=.0, grow=.01, up=s.b.J["knee_L"].z + .100)     # stockings, for when the skirt swings
    f.hide(arms=1.0)


# ------------------------------------------------------------------ the unseen
def hair_sava(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 105, whorl=(0, 80))
    H.cap(3)
    bangs(H, "curtain", .72)
    o, r = hd.o, H.rnd
    for n, x in (("HairB", 0), ("HairL", .09), ("HairR", -.09)):
        s.chains[n] = ("Head", [o + dn(k, x, .110, -.03), o + dn(k, x * 1.15, .150, -.24), o + dn(k, x * 1.2, .170, -.50), o + dn(k, x * 1.1, .200, -.78), o + dn(k, x, .240, -1.02)])
    swept(H, aim(180, 10), o + dn(k, 0, .135, .020), n=23, lift=.018, layers=1)
    for i in range(17):
        x = lerp(-.115, .115, i / 16)
        H.weights = follow(s, "HairB" if abs(x) < .045 else "HairL" if x > 0 else "HairR")
        L = r.uniform(.88, 1.04) - abs(x) * 1.2
        ph = r.uniform(0, 6)
        pts = [hd.out(aim(180 - x * 620, 26), .018), o + dn(k, x, .128, -.05)]
        pts += [o + dn(k, x * (1.1 - .3 * t) + .016 * math.sin(t * 5 + ph), .140 + .10 * t * t + .010 * math.sin(t * 4 + ph), -.05 - L * t) for t in (.2, .4, .6, .8, 1)]
        H.lock(pts, .024, .010, n=34, root=.5, taper=3.4, twist=r.uniform(-14, 14))
    H.weights = lambda p: {"Head": 1}
    brow = lambda a: aim(a, 27 - 9 * math.cos(RAD(a)))                 # a circlet, or the memory of one
    ring = [hd.out(brow(a), .0125 + .010 * smooth(60, 120, abs((a + 180) % 360 - 180))) for a in range(0, 360, 9)]
    m0 = len(s.hair.v)
    s.hair.tube(ring + [ring[0]], [.0036 * k, .0036 * k], "#f6c64c", 8, 90, "metal", ws={"Head": 1})
    for a in (-36, -18, 0, 18, 36):
        c = hd.out(brow(a), .0125)
        s.hair.tube([c, c + dn(k, 0, -.003, .020 + .022 * math.cos(RAD(a * 2.2)))], [.0046 * k, .0004], "#f6c64c", 6, 4, "metal", ws={"Head": 1})
    s.hair.ball(hd.out(brow(0), .017), (.0062 * k, .0045 * k, .0075 * k), "#bfe0ff", 12, 8, mat="metal", w={"Head": 1})
    solid(s.hair, m0)


DAWN = lambda hi, lo, z0, z1: lambda p, n: mix(hi, lo, smooth(z0, z1, p.z))       # the cloth of Elun: morning at the top, water at the hem


def wear_sava(s):
    f = Fit(s)
    w, nk = f.waist, f.nk
    sh = f.shirt(sleeve=.40, neck=.070, tight=False, grow=.02, loose=.012)
    sh.emit(s.body, "#fbf4e6", s.near, soft_n=2)
    f.bells(.30, .050, .125, .070, DAWN("#fbf4e6", "#b9b6e2", nk.z - .10, w - .16), "#fdf6e4", drop=.10, folds=5)
    sk = f.skirt(w + .020, lambda a: lerp(-.010, .012, .5 + .5 * math.cos(a)), .400, DAWN("#f7eee0", "#9da2d8", w - .10, .02), folds=(11, .06), petti=.27, frames=34)
    for r in sk.loops():
        if sk.v[r[0]].z < .3:
            trim(s.body, sk, r, .046, "#fdf6e4", f.sw, "trim_sun", repeat=.092)
    f.belt(w + .012, "#6f6aa8", high=.060, fat=.0080, buckle=None, mat="cloth")
    f.belt(w + .012, "#e6b545", high=.012, fat=.0115, buckle="#f2c14e", mat="metal")
    f.shawl(["#fff8ea", "#fff3dc", "#f6dfc4", "#e8c6c4", "#c9b4d6", "#a9a6d8"], wide=.24, drop=.15, point=.4, edge="#e6b545")
    f.hide(arms=.40)


def hair_nim(s):
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 116, whorl=(-16, 74))
    H.cap(-2)
    r = H.rnd
    for i in range(34):                           # hair that has never heard of gravity
        a = 360 * i / 34 + r.uniform(-6, 6)
        front = abs((a + 180) % 360 - 180) < 42
        el = r.uniform(4, 22) if front else r.uniform(-34, 6)
        pts = H.flow(a, el, .024, steps=4, arc=r.uniform(-.2, .2))
        d, o, e = (pts[-1] - pts[-2]).normalized(), aim(a, 0), pts[-1]
        if front:
            continue
        pts += [e + (d * .026 + o * .010) * k, e + (d * .044 + o * .034) * k, e + (d * .046 + o * .062 + Z * .012) * k]
        H.lock(pts, r.uniform(.016, .020), .009, n=26, root=.45, taper=1.9, twist=r.uniform(-24, 24))
    bangs(H, "spiky", .92)
    for i in range(14):
        pts = H.flow(360 * i / 14 + r.uniform(-9, 9), r.uniform(26, 44), .032, steps=4, arc=r.uniform(-.2, .2))
        d, o = (pts[-1] - pts[-2]).normalized(), aim(360 * i / 14, 0)
        pts += [pts[-1] + (d * .020 + o * .014) * k, pts[-1] + (d * .026 + o * .034 + Z * .014) * k]
        H.lock(pts, r.uniform(.012, .015), .008, n=20, root=.42, taper=1.9, twist=r.uniform(-24, 24))
    w = hd.out(H.whorl, .012)
    for dx, dy, h in ((-.040, .004, .070), (.034, .014, .062)):      # two that are listening
        H.lock([w, w + dn(k, dx * .3, dy, h * .6), w + dn(k, dx, dy, h), w + dn(k, dx * 2.0, dy * 1.6, h * .80)], .0085, .006, n=16, root=.7, taper=1.9)


def J_(s, under):
    return s.b.J["hips"].z - under * s.b.h


def wear_nim(s):
    f = Fit(s)
    w = f.waist
    sh = f.shirt(sleeve=.34, neck=.036, dip=.03, tight=False, grow=.05, loose=.013)
    sh.emit(s.body, "#fbf7ee", s.near, soft_n=2)
    f.cuffs(sh, .335, "#8ed2d8", wide=.014, fat=1.5)
    sk = f.skirt(w + .012, lambda a: w - .300 - .070 * math.cos(a * 5), .300, DAWN("#fbf4e8", "#86cfe0", w - .04, w - .36), folds=(10, .08), petti=.2)
    for r in sk.loops():
        if sk.v[r[0]].z < w - .1:
            trim(s.body, sk, r, .020, "#fdf6e4", f.sw, "trim_sun", repeat=.050, smooth_n=2)
    f.belt(w + .006, "#e6b545", high=.030, fat=.0080, buckle=None, mat="cloth")
    for m in (1, -1):
        c = f.axis(w) + Vector((m * .02, f.wy + .02, 0))
        strap(s.body, [c, c + Vector((m * .07, .08, -.10)), c + Vector((m * .05, .15, -.26)), c + Vector((m * .11, .22, -.44))], [.010, .018, .020, .004], .0016, "#f2cf7a", f.sw, (0, 1, .3), "cloth", 30)
    f.hide(arms=.34, legs=J_(s, .10), feet=False)


def hair_oru(s):
    """Combed. He has had somebody to comb it for, for forty-one years."""
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 127, whorl=(26, 74))
    H.cap(7)
    r = H.rnd
    nape(H, el=-38, L=.026, w=.021, kick=.004)
    part = 26                                     # the parting, on his left
    for lay in range(2):
        for i in range(14 - lay * 2):
            a = lerp(-68, 66, i / (13 - lay * 2))
            over = a < part
            d0 = aim(a, hairline(a) - 3 + lay * 13)
            to = aim(-104 if over else 112, 34 if over else 40)
            up = aim(part - 4 if over else part + 6, 74)
            pts = [hd.out(slerp(slerp(d0, up, min(1, j / 5 * 1.3)), to, smooth(.30, 1, j / 5) * .72), lerp(.005, .021 + .005 * lay, math.sin(min(1, j / 5 * 1.7) * math.pi / 2))) for j in range(6)]
            pts.append(pts[-1] + (to * .006 + Vector((0, 0, -.007))) * k)
            H.lock(pts, .021, .010, n=24, root=.28 if lay == 0 else .6, taper=3.4, twist=r.uniform(-6, 6))
    for m in (1, -1):
        for a, el, L in ((66, -8, .026), (78, -12, .024), (57, 4, .028)):
            pts = H.flow(m * a, el, .014, steps=4)
            H.lock(pts + [pts[-1] + Vector((m * .001, .003, -L)) * k], .015, .007, n=16, root=.5, taper=2.8)
        for j, (x, z, dz, w) in enumerate(((.005, -.0660, -.008, .0048), (.008, -.0685, -.013, .0050), (.011, -.0650, -.004, .0042))):      # a moustache with manners
            H.lock([hd.at(m * x, z, .006), hd.at(m * (x + .020), z - .002 + dz * .2, .013), hd.at(m * (x + .040), z + dz, .010), hd.at(m * (x + .052), z + dz + .006, .009)], w, .006, n=14, root=.8, taper=2.0)
    bangs(H, "swept", .50)
    for i in range(7):
        x = lerp(-.016, .016, i / 6)
        p = hd.at(x, -.1035, .003)
        H.lock([p, p + dn(k, x * .2, -.010, -.016), p + dn(k, -x * .5, -.008, -.036 + abs(x) * .5)], .0080, .006, n=12, root=.8, taper=2.2)


def wear_oru(s):
    f = Fit(s)
    J, w, nk = s.b.J, f.waist, f.nk
    low = J["knee_L"].z - .150
    dove, dusk, goldc = "#cfd8ec", "#8f9ccb", "#fdf6e4"
    f.trousers(low, "#8a86ac", "#6f6c94", room=.0, grow=.02)
    sh = f.shirt(sleeve=.05, neck=.052, tight=False, grow=.04)
    gap = lambda z: lerp(.034, .060, smooth(w + .05, nk.z - .02, z))
    f.coat(DAWN(dove, dusk, nk.z, w - .05), goldc, gap, w + .004, sleeve=.98, off=.0185, band="trim_sun", band_w=.0170, repeat=.050, wide=.006, under=sh, inner="#f3dfb4")
    sh.emit(s.body, "#fbf4e6", s.near, soft_n=2, back=False)
    f.tails(w + .020, low + .060, 20, .245, DAWN("#aab4da", "#8088c0", w, .3), goldc, band="trim_sun", band_w=.0170, repeat=.050, folds=(9, .04), inner="#f3dfb4", over=(f.worn[0],), gap=.020)
    f.belt(w + .004, "#6f6aa8", high=.030, fat=.0100, buckle="#f2c14e", mat="cloth")
    f.scarf("#e8b9a6", tails=((.026, .000, -.105, .019), (-.014, -.004, -.085, .017)), fat=1.0, stripes="#fbf0dc")
    boots(s, low, "#a9a2c4", "#5d587c", "#c4bedb", straps=False)
    f.hide(arms=1.0)
    # a sprig of lavender in his buttonhole, which nobody has ever seen him pick
    q = f.hug(f.outer(), Vector((.062, -.1, J["chest"].z + .034)), .008)
    m0 = len(s.body.v)
    for dx, L in ((-.008, .040), (.000, .052), (.009, .043)):
        e = q + Vector((dx * 1.6, -.008, L))
        s.body.tube([q + Vector((0, 0, -.018)), q, e], [.0011, .0011, .0009], "#7f9a5c", 5, 6, "cloth", ws={"Chest": 1})
        for j in range(5):
            p = q.lerp(e, .45 + .14 * j)
            s.body.ball(p, (.0042 - .0004 * j,) * 3, "#9a7ac8" if j % 2 else "#b79ae0", 7, 5, mat="cloth", w={"Chest": 1})
    solid(s.body, m0)


def hair_bel(s):
    """Cut straight, at chin height, by somebody who cares about straight."""
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 138, whorl=(0, 80))
    H.cap(0)
    o, r = hd.o, H.rnd
    for lay in range(3):
        n = 25 - lay * 2
        for i in range(n):
            a = lerp(52, 308, (i + .5 * (lay % 2)) / (n - 1 + .5 * (lay % 2)))
            back = smooth(60, 150, abs((a + 180) % 360 - 180))
            pts = H.flow(a, -6 + 8 * lay, .026 + .009 * lay, steps=4)
            d = aim(a, 0)
            R = lerp(.112, .122, back) + .006 * lay
            c = o + dn(k, 0, lerp(-.004, .012, back), 0)
            for z, q in ((-.050, 1.03), (-.092, 1.02), (-.122 - .010 * back, .93)):
                pts.append(c + Vector((d.x * R * q, d.y * R * q * 1.02, z)) * k)
            H.lock(pts, r.uniform(.0205, .0240), .010, n=26, root=.42, taper=5.0, twist=r.uniform(-6, 6))
    F = lambda q: [hd.at(x, z, d) if z < .118 else hd.out(aim(x * 500, lerp(52, 78, smooth(.118, .145, z))), d) for x, z, d in q]
    for lay in range(2):                          # the fringe, with a ruler
        for i in range(11 - lay):
            x = lerp(-.084, .084, (i + .5 * lay) / 10)
            H.lock(F(((x * .35, .146, .012 + .006 * lay), (x * .8, .114, .028 + .006 * lay), (x, .070, .031 + .005 * lay), (x * 1.03, .030, .027), (x * 1.04, .004, .019))), .0135, .008, n=22, root=.45, taper=5.5, twist=r.uniform(-5, 5))
    for m in (1, -1):                             # two long plaits, for the wind
        line = [hd.out(aim(m * 74, 2), .020), o + dn(k, m * .122, -.034, -.090), o + dn(k, m * .116, -.066, -.200), o + dn(k, m * .108, -.082, -.310), o + dn(k, m * .104, -.080, -.400)]
        name = "HairL" if m > 0 else "HairR"
        s.chains[name] = ("Head", line)
        H.weights = follow(s, name)
        braid(H, line, .0125 * k, .0085 * k, 19, H.weights, tie="#e6b545")
        e = line[-1]
        bundle(H, [e, e + dn(k, 0, 0, -.02), e + dn(k, 0, .002, -.050)], n=5, spread=.008, w=.008, jag=.06)
        H.weights = lambda p: {"Head": 1}
    gold(s.hair, o + dn(k, 0, .006, .086), .118 * k, .0030 * k, (0, -.20, 1), {"Head": 1})
    m0 = len(s.hair.v)
    s.hair.ball(hd.at(0, .092, .038), (.0085 * k, .006 * k, .011 * k), "#f6cf62", 12, 8, mat="metal", w={"Head": 1})
    solid(s.hair, m0)


def wear_bel(s):
    f = Fit(s)
    w, nk = f.waist, f.nk
    sh = f.shirt(sleeve=.21, neck=.062, tight=False, grow=.02, loose=.0085, wide=.008, puff=.003)
    sh.emit(s.body, DAWN("#fdf3ea", "#f3c9c6", nk.z, w), s.near, soft_n=2)
    f.bells(.52, .040, .118, .060, DAWN("#fbeee6", "#e59fae", w + .20, w - .16), "#fdf6e4", drop=.08, folds=6)
    sk = f.skirt(w + .016, lambda a: .165 - .110 * math.cos(a - .5), .330, DAWN("#f6d3cc", "#c98bb2", w - .06, .08), folds=(13, .055), petti=.22, frames=32)
    for r in sk.loops():
        if sk.v[r[0]].z < w - .2:
            trim(s.body, sk, r, .036, "#fdf6e4", f.sw, "trim_sun", repeat=.080)
    f.belt(w + .010, "#7a4f8c", high=.074, fat=.0080, buckle=None, mat="cloth")
    f.belt(w + .010, "#e6b545", high=.012, fat=.0115, buckle="#f2c14e", mat="metal")
    boots(s, .175, "#e8c9b8", "#8f6a78", "#f6dfd0", straps=False)
    f.trousers(.175, "#a07f92", room=.0, grow=.01, up=s.b.J["knee_L"].z + .100)     # stockings, for when the skirt swings
    f.hide(arms=.21)


def hair_hask(s):
    """None on top. It all went into the beard."""
    hd, k = s.h, s.h.k
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], 149, whorl=(0, 80))
    r = H.rnd
    beard(s, H, .120, 1.35)
    for m in (1, -1):
        for a, el, L in ((66, -14, .050), (76, -20, .044), (58, -4, .048)):
            H.lock([hd.out(aim(m * a, el + 12), .004), hd.out(aim(m * a, el), .012), hd.out(aim(m * a, el), .012) + Vector((m * .002, -.004, -L)) * k], .017, .009, n=16, root=.7, taper=2.6)
    for x, L, y in ((-.034, .110, -.020), (.034, .110, -.020), (0, .150, -.030)):           # three plaits, three rings
        a = hd.at(x, -.100, .010) + dn(k, 0, -.006, -.040)
        line = [a, a + dn(k, x * .12, -.022, -L * .5), a + dn(k, x * .10, y - .040, -L)]
        braid(H, line, .0170 * k, .0115 * k, 8, None, tie=None)
        gold(s.hair, line[-1], .0125 * k, .0050 * k, (0, 0, 1), {"Head": 1})
        bundle(H, [line[-1], line[-1] + dn(k, 0, -.005, -.014), line[-1] + dn(k, 0, -.006, -.032)], n=5, spread=.008, w=.008, jag=.05)
    for m in (1, -1):
        gold(s.hair, hd.out(aim(m * 88, -16), .010), .0140 * k, .0026 * k, (0, 1, .1), {"Head": 1})


def wear_hask(s):
    f = Fit(s)
    J, w, nk = s.b.J, f.waist, f.nk
    f.trousers(.120, "#e9f0e6", "#8fc4bd", room=.006, grow=.0)
    sh = f.shirt(sleeve=.21, neck=.040, dip=.040, tight=False, grow=.03, loose=.012, wide=.010, puff=.004)
    sh.emit(s.body, DAWN("#fbf6e8", "#c9e4dc", nk.z, w), s.near, soft_n=2)
    sk = f.skirt(w + .006, w - .330, f.wx + .135, DAWN("#d6eae0", "#6fb0ac", w - .02, w - .34), folds=(9, .05), chains=6, over=(f.worn[0],), frames=24)
    for r in sk.loops():
        if sk.v[r[0]].z < w - .1:
            trim(s.body, sk, r, .030, "#fdf6e4", f.sw, "trim_sun", repeat=.070, smooth_n=2)
    f.belt(w + .004, "#d98a4a", high=.080, fat=.0095, buckle=None, mat="cloth")
    f.belt(w + .004, "#e6b545", high=.014, fat=.0135, buckle="#f2c14e", mat="metal")
    f.shawl(["#fff8ea", "#fbf0dc", "#cfe6dc", "#9fd0c8", "#7fbdb8"], wide=.250, drop=.120, point=.5, edge="#e6b545", bend=.8)
    for n in ("_L", "_R"):
        c, d = f.on_arm(n, .36)
        gold(s.body, c, .0560 * f.k, .0055, d, {"UpperArm" + n: 1})
        c, d = f.on_arm(n, .90)
        wrap(s.body, [s.b.tree], c, d, [(-.004, -.026), (.0050, -.026), (.0065, -.018), (.0065, .018), (.0050, .026), (-.004, .026)], "#e6b545", {"LowerArm" + n: 1}, "metal", 36, miss=.03, calm=6, far=.075)
    boots(s, .135, "#c9a884", "#6d5346", "#e0c4a0", straps=False)
    f.hide(arms=.21)


VILLAGERS = {
    "maya": dict(body=dict(room=0.075, male=.30, height=1.035, leg=1.06, torso=1.02, slim=.88, shoulders=.95, chest=.92, waist=.90, hips=.96, neck_len=1.18, hand=1.02, fore=.95),
        head=0.925, face=dict(jaw=.93, chin=.015, wide=.92, cheeks=1.1, bones=1.0, crown=.98), skin="#ecc6a5", flush="#d98a68", hair="#57525e", hair_tip="#b5afbd", brow="#5d5762",
                 brows=dict(thick=.85, arch=.9), eye=(.0465, -.0185, .0350), rosy=.4, style=hair_maya, wear=wear_maya, stand="clasp"),
    "father": dict(body=dict(male=1.0, height=1.075, leg=.95, torso=1.06, belly=.42, slim=1.10, shoulders=1.30, chest=1.18, deep=1.20, waist=1.12, hips=1.02, upper=1.22, fore=1.36, calf=1.08, hand=1.24, foot=1.16, neck=.064, traps=.7),
        head=1.000, face=dict(jaw=1.20, chin=.012, wide=1.05, nose=1.6, square=1.0, tip=1.5, crown=.97), skin="#edbf98", flush="#d9805c", hair="#6a5048", hair_tip="#a3897a",
                   brow="#5d453e", brows=dict(thick=1.7, arch=.2), eye=(.0475, -.0180, .0310), rosy=.6, style=hair_father, wear=wear_father, stand="loose"),
    "ilo": dict(body=dict(male=.5, height=.700, leg=.86, torso=.98, arm=.95, slim=.86, shoulders=.84, chest=.92, waist=1.06, hips=.92, belly=.22, hand=1.12, foot=1.28, neck_len=.80, neck=.036),
        head=0.965, face=dict(jaw=.98, chin=-.008, wide=1.08, nose=.7, cheeks=1.6, full=.9, crown=1.05, tip=1.2), skin="#fbdac0", flush="#ee8d6d", hair="#bd8c44", hair_tip="#f2d592",
                brow="#9a6f38", brows=dict(thick=.9, arch=.6), eye=(.0475, -.0215, .0445), rosy=1.3, freckles="#cf8a5c", style=hair_ilo, wear=wear_ilo, stand="proud"),
    "thea": dict(body=dict(room=0.1, male=.10, height=.845, leg=.84, torso=.95, arm=.98, belly=.55, slim=.98, shoulders=.90, chest=1.06, waist=1.22, hips=1.22, seat=1.15, bust=.55, neck_len=.70, hand=1.04, foot=1.02),
        head=0.955, face=dict(jaw=1.06, chin=.000, wide=1.05, nose=1.35, cheeks=1.8, full=1.1, tip=1.5, crown=.97), skin="#f4d2ba", flush="#e58f78", hair="#dcd6dc", hair_tip="#ffffff",
                 brow="#bdb4bb", brows=dict(thick=.8, arch=1.0), eye=(.0465, -.0195, .0325), rosy=1.1, style=hair_thea, wear=wear_thea, stand="clasp"),
    "doro": dict(body=dict(room=0.06, male=.35, height=.965, leg=.89, torso=1.02, belly=.80, slim=1.18, shoulders=1.10, chest=1.18, deep=1.18, waist=1.34, hips=1.30, seat=1.25, bust=1.0, upper=1.26, fore=1.18, thigh=1.16, calf=1.12, hand=1.10, foot=1.06, neck_len=.80, neck=.056),
        head=0.985, face=dict(jaw=1.12, chin=-.002, wide=1.09, nose=1.05, cheeks=2.0, full=1.4, tip=1.35, crown=.99), skin="#b87850", flush="#a04c30", hair="#38241f", hair_tip="#80503a",
                 brow="#33211d", brows=dict(thick=1.25, arch=1.0), eye=(.0480, -.0185, .0385), rosy=1.0, style=hair_doro, wear=wear_doro, stand="proud"),
    "kass": dict(body=dict(room=0.07, male=.95, height=1.110, leg=1.13, torso=.97, arm=1.08, slim=.78, shoulders=.84, chest=.86, deep=.86, waist=.86, hips=.86, neck_len=1.30, neck=.041, hand=1.10, foot=1.12),
        head=0.930, face=dict(jaw=.90, chin=.022, wide=.88, nose=2.0, bones=1.1, crown=.96, tip=.95), skin="#dfae86", flush="#c97850", hair="#2f2d40", hair_tip="#5d5c88", brow="#2f2d40",
                 brows=dict(thick=1.1, arch=1.3), eye=(.0465, -.0175, .0330), rosy=.3, style=hair_kass, wear=wear_kass, stand="behind"),
    "petra": dict(body=dict(male=.55, height=1.010, leg=.98, torso=1.0, slim=1.12, shoulders=1.32, chest=1.14, deep=1.06, waist=.98, hips=.94, upper=1.42, fore=1.36, thigh=1.10, calf=1.08, hand=1.16, foot=1.08, bust=.35, neck=.055, traps=.45),
        head=0.925, face=dict(jaw=1.08, chin=.006, wide=.98, square=.75, nose=1.05, bones=.5), skin="#8f5b3e", flush="#7a3426", hair="#9c3a2c", hair_tip="#e07a42", brow="#7a2f26",
                  brows=dict(thick=1.1, arch=.8), eye=(.0465, -.0180, .0360), rosy=.6, style=hair_petra, wear=wear_petra, stand="fold"),
    "rhea": dict(body=dict(room=0.09, male=.0, height=.935, leg=1.00, torso=.94, slim=.96, shoulders=.86, chest=.92, waist=.92, hips=1.20, seat=1.18, thigh=1.12, bust=.30, neck_len=1.04, hand=.96),
        head=0.935, face=dict(jaw=.92, chin=-.002, wide=1.01, nose=.8, cheeks=1.5, full=.6), skin="#f4ceac", flush="#e58a68", hair="#a96a36", hair_tip="#e9bb70", brow="#8d5a30",
                 brows=dict(thick=.85, arch=1.2), eye=(.0470, -.0185, .0410), rosy=.9, style=hair_rhea, wear=wear_rhea, stand="clasp"),
    "sava": dict(body=dict(room=0.085, male=.35, height=1.150, leg=1.12, torso=1.04, arm=1.05, slim=.80, shoulders=.93, chest=.88, deep=.88, waist=.80, hips=.88, neck_len=1.45, neck=.040, hand=1.06),
        head=0.920, face=dict(jaw=.88, chin=.018, wide=.90, bones=1.0, crown=1.0, tall=1.12), skin="#a9745a", flush="#8f4a38", hair="#dfe4f4", hair_tip="#ffffff", brow="#eceff8",
                 brows=dict(thick=.95, arch=1.1), eye=(.0465, -.0180, .0350), rosy=.4, style=hair_sava, wear=wear_sava, stand="soft"),
    "nim": dict(body=dict(male=.2, height=.790, leg=1.04, torso=.88, slim=.74, shoulders=.76, chest=.84, waist=.88, hips=.84, neck_len=1.05, neck=.033, room=.085, arm=1.04, hand=1.0, foot=1.05),
        head=0.960, face=dict(jaw=.88, chin=.004, wide=1.04, nose=.7, crown=1.08, cheeks=1.2), skin="#f8dac4", flush="#ee9478", hair="#6fc4d6", hair_tip="#e2fbff", brow="#5aa8ba",
                brows=dict(thick=.9, arch=1.2), eye=(.0470, -.0200, .0440), rosy=1.2, style=hair_nim, wear=wear_nim, stand="loose"),
    "oru": dict(body=dict(room=0.07, male=1.0, height=1.000, leg=1.04, torso=.95, arm=1.06, slim=.80, shoulders=.92, chest=.90, deep=.90, waist=.98, hips=.90, belly=.18, neck_len=1.15, neck=.042, hand=1.18, foot=1.12),
        head=0.950, face=dict(jaw=.98, chin=.012, wide=.94, nose=1.8, cheeks=.9, bones=.9, tip=1.25, crown=1.03), skin="#dcae8a", flush="#c97a5a", hair="#e6e4ee", hair_tip="#ffffff", brow="#dcd9e4",
                brows=dict(thick=1.35, arch=.7), eye=(.0465, -.0180, .0325), rosy=.8, style=hair_oru, wear=wear_oru, stand="behind"),
    "bel": dict(body=dict(room=0.085, male=.0, height=1.055, leg=1.10, torso=.97, slim=.96, shoulders=.98, chest=1.00, waist=.82, hips=1.18, seat=1.15, thigh=1.10, bust=.75, neck_len=1.22, hand=.96),
        head=0.915, face=dict(jaw=.90, chin=.008, wide=.95, nose=.9, bones=.7), skin="#c98f6a", flush="#b0583c", hair="#8d6fc0", hair_tip="#e9cdf2", brow="#74589f",
                brows=dict(thick=.85, arch=1.3), eye=(.0470, -.0185, .0395), rosy=.7, style=hair_bel, wear=wear_bel, stand="clasp"),
    "hask": dict(body=dict(room=0.08, male=1.0, height=1.165, leg=.90, torso=1.12, arm=1.04, belly=.72, slim=1.24, shoulders=1.42, chest=1.30, deep=1.34, waist=1.26, hips=1.24, upper=1.36, fore=1.34, thigh=1.12, calf=1.14, hand=1.34, foot=1.24, neck=.074, traps=1.2),
        head=1.010, face=dict(jaw=1.18, chin=.004, wide=1.08, nose=1.5, cheeks=1.6, square=.7, full=.6, tip=1.6, crown=.96), skin="#7f5038", flush="#6f2c1e", hair="#d8c8a4", hair_tip="#fff6dc", brow="#cdbb94",
                 brows=dict(thick=1.5, arch=.8), eye=(.0480, -.0180, .0320), rosy=.8, style=hair_hask, wear=wear_hask, stand="proud"),
}
