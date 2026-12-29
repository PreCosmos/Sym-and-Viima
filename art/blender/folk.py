"""The people of Upper Lane and Lower Green. art/folk_looks.py says what each of them looks like;
here is how a hairdo or a coat is made from those few words."""
import os
import sys

from cast import *
from hairstyles import CUTS

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import folk_looks as looks

HEAD1 = lambda p: {"Head": 1}


# ================================================================= hairdos
def fall(s, H, L, wave=.010, n=15, layers=2):
    """Long hair down the back: five tresses side by side, each on a row of bones, and every lock hangs on the two nearest."""
    hd, k, o, r = s.h, s.h.k, s.h.o, H.rnd
    names = [("HairM", -.104), ("HairR", -.056), ("HairB", 0), ("HairL", .056), ("HairN", .104)]
    for nm, x in names:
        y = .122 - 2.2 * x * x
        s.chains[nm] = ("Head", [o + dn(k, x, y, -.02)] + [o + dn(k, x * (1 - .06 * t), y + .012 * t, -.02 - L * t) for t in (.22, .44, .66, .84, 1)])
    on = {nm: follow(s, nm) for nm, _ in names}

    def shared(p):
        u = (p.x - o.x) / k
        i = max(0, min(len(names) - 2, next((j for j in range(len(names) - 1) if u < names[j + 1][1]), len(names) - 2)))
        t = smooth(names[i][1], names[i + 1][1], u)
        a, b = on[names[i][0]](p), on[names[i + 1][0]](p)
        return top4({q: a.get(q, 0) * (1 - t) + b.get(q, 0) * t for q in {*a, *b}})
    for lay in range(layers):
        for i in range(n - lay * 3):
            a = lerp(94, 266, (i + .5 * lay) / (n - lay * 3 - 1 + .5 * lay))
            H.weights = shared
            pts = H.flow(a, 12, .017 + lay * .013, steps=4)
            long, ph = L * r.uniform(.88, 1.05) * (1 - .14 * lay), r.uniform(0, 6)
            x0, y0 = pts[-1].x, pts[-1].y
            for j in range(1, 7):
                t = j / 6
                pts.append(Vector((x0 * lerp(1, .88, t) + math.sin(t * 5.5 + ph) * wave, lerp(y0, o.y + (.122 + .012 * lay) * k, smooth(0, .55, t)) + math.sin(t * 4 + ph) * wave * .5, o.z + .010 * k - long * t * k)))
            H.lock(pts, .029 - .003 * lay, .011, n=32, root=.42, taper=3.4, twist=r.uniform(-14, 14))
    H.weights = HEAD1
    for m in (1, -1):                              # and a lock in front of each ear, which hangs too
        nm, l0 = "HairE" if m > 0 else "HairF", min(L, .30)
        s.chains[nm] = ("Head", [o + dn(k, m * .118, -.042, -.050)] + [o + dn(k, m * (.120 - .012 * t), -.042 - .016 * t, -.050 - l0 * t) for t in (.33, .67, 1)])
        H.weights = follow(s, nm)
        for a, y, l_, w in ((64, -.050, min(L, .30), .0135), (76, -.030, min(L, .22), .0115)):
            pts = [hd.out(aim(m * a * .5, 52), .020), hd.out(aim(m * a, 16), .022), o + dn(k, m * .118, y, -.050)]
            pts += [o + dn(k, m * (.120 - .012 * t + wave * math.sin(t * 5 + a)), y - .018 * t, -.050 - l_ * t) for t in (.35, .7, 1)]
            H.lock(pts, w, .008, n=26, root=.5, taper=2.4, twist=m * 16)
    H.weights = HEAD1


def bobbed(s, H, L, flip=-.012):
    """Down to the chin all the way round, tips turned in (or out)."""
    k, r = s.h.k, H.rnd
    for lay in range(3):
        n = 19 - lay * 3
        for i in range(n):
            a = lerp(62, 298, (i + .5 * (lay % 2)) / (n - .5))
            pts = H.flow(a, -4 + lay * 13, .018 + .008 * lay, steps=4)
            d, e, l_ = aim(a, 0), pts[-1], L * r.uniform(.92, 1.06) * (1 - .12 * lay)
            pts += [e + (d * .006 + Vector((0, 0, -l_ * .5))) * k, e + (d * flip * (1 if lay else 1.4) + Vector((0, 0, -l_))) * k]
            H.lock(pts, .024, .011, n=22, root=.45, taper=4.2, twist=r.uniform(-8, 8))


def crown_locks(s, H, n=15, el=22, L=.040, w=.021, back=False):
    """What covers the top of the head: locks from the whorl outwards."""
    k, r = s.h.k, H.rnd
    for i in range(n):
        a = 360 * (i + .5) / n + r.uniform(-6, 6)
        f = abs((a + 180) % 360 - 180)
        if f < 50 and not back:
            continue
        pts = H.flow(a, el + r.uniform(-6, 6), .030, steps=4, arc=r.uniform(-.12, .12))
        d = aim(a, 0)
        pts.append(pts[-1] + (d * .010 + Vector((0, 0, -L))) * k)
        H.lock(pts, w * r.uniform(.9, 1.1), .010, n=20, root=.42, taper=2.4, twist=r.uniform(-18, 18))


def tail(s, H, name, base, path, n=14, spread=.030, w=.018, tie="#e2b04a", tip=.45, axis=(0, 1, -.2)):
    s.chains[name] = ("Head", [path[0]] + [path[min(len(path) - 1, j)] for j in (1, 2, 3)][:3])
    H.weights = follow(s, name)
    bundle(H, [base] + path, n=n, spread=spread, w=w, jag=.09, tip=tip)
    H.weights = HEAD1
    gold(s.hair, base.lerp(path[0], .5), .020 * s.h.k, .0085 * s.h.k, axis, {"Head": 1}, tie, mat="wool")


def do_hair(s):
    d, hd, k = s.sp["do"], s.h, s.h.k
    o = hd.o
    part = CUTS[s.name].part if s.name in CUTS else 10
    H = Hair(s.hair, hd, s.sp["hair"], s.sp["hair_tip"], s.sp["seed"], whorl=d.get("whorl", (part, 76)))
    r, kind, tie = H.rnd, d["kind"], d.get("tie", "#e2b04a")
    tint = (lambda a: .62 if abs(abs(a) - 26) < 8 else None) if d.get("streak") else None
    if kind != "bald":
        H.cap(d.get("line", 3) + (2 if kind in ("short", "bob", "long") else 0))
    if d.get("hood"):                                # under a hood there is only a fringe
        kind = "hood"
    if kind == "short":
        L, kick = d.get("L", .045), d.get("kick", .014)
        nape(H, el=-36, L=L, w=.023, kick=kick)
        crown_locks(s, H, L=L * .8)
        for m in (1, -1):
            for a, el in ((60, 4), (72, -8), (52, 14)):
                pts = H.flow(m * a, el, .022, steps=4)
                H.lock(pts + [pts[-1] + Vector((m * (.002 + kick * .4), -.003, -L)) * k], .018, .009, n=18, root=.45, taper=2.4, twist=m * 10)
        if not d.get("bangs"):                       # combed back, or gone a little
            for i in range(11):
                a = lerp(-58, 58, i / 10)
                d0, to = aim(a, hairline(a) - 2), aim(180 - a * .4, 46)
                H.lock([hd.out(slerp(d0, to, j / 5 * .7), lerp(.005, .028, math.sin(min(1, j / 5 * 1.6) * math.pi / 2))) for j in range(6)], .021, .011, n=22, root=.24, taper=3.2, twist=r.uniform(-8, 8))
    elif kind == "swept_back":
        nape(H, el=-34, L=.060, w=.022, kick=.010)
        for lay in range(2):
            for i in range(15 - lay * 2):
                a = lerp(-82, 82, i / (14 - lay * 2))
                d0, to = aim(a, hairline(a) - 2 + lay * 14), aim(180 - a * .35, 30)
                pts = [hd.out(slerp(d0, to, j / 5 * .82), lerp(.005, .032 + .006 * lay, math.sin(min(1, j / 5 * 1.6) * math.pi / 2))) for j in range(6)]
                H.lock(pts + [pts[-1] + Vector((0, .010, -.030)) * k], .022, .012, n=26, root=.24 if lay == 0 else .6, taper=3.0, twist=r.uniform(-10, 10))
    elif kind == "bob":
        bobbed(s, H, d.get("L", .08))
        crown_locks(s, H, n=13, el=26, L=.030, w=.023)
    elif kind == "long":
        L = d.get("L", .4)
        if L > .2:
            fall(s, H, L, d.get("wave", .010))
        else:
            nape(H, el=-34, L=L, w=.024, kick=.020)
            crown_locks(s, H, n=15, el=8, L=L * .55, w=.023)
        crown_locks(s, H, n=13, el=24, L=.045, w=.026)
        if not d.get("bangs"):
            for i in range(11):
                a = lerp(-58, 58, i / 10)
                H.lock([hd.out(slerp(aim(a, hairline(a) - 2), aim(180 - a * .4, 46), j / 5 * .7), lerp(.005, .028, math.sin(min(1, j / 5 * 1.6) * math.pi / 2))) for j in range(6)], .021, .011, n=22, root=.24, taper=3.2)
    elif kind == "pony":
        low, x = d.get("low"), d.get("side", 0)
        base = o + (dn(k, 0, .124, -.066) if low else dn(k, x, .108, .100))
        swept(H, aim(180 - x * 300, -20 if low else 40), base, n=25, lift=.020, tint=tint)
        path = [base + dn(k, 0, .030, -.030), base + dn(k, 0, .046, -.13), base + dn(k, 0, .044, -.23), base + dn(k, 0, .046, -.32)] if low else \
            [base + dn(k, x * .4, .050, .026), base + dn(k, x, .108, -.030), base + dn(k, x * 1.2, .130, -.140), base + dn(k, x * 1.2, .130, -.260)]
        tail(s, H, "HairT", base, path, n=16, spread=.034, tie=tie, axis=(0, 1, -.8) if low else (0, 1, .4))
    elif kind == "twins":
        L = d.get("L", .22)
        for m, nm in ((1, "HairL"), (-1, "HairR")):
            base = o + dn(k, m * .112, .040, .062 if d.get("high") else -.040)
            swept(H, aim(m * 112, 26 if d.get("high") else -16), base, n=14, lift=.020, span=(2, 122) if m > 0 else (-122, -2), back=(122, 182) if m > 0 else (178, 238))
            tail(s, H, nm, base, [base + dn(k, m * .040, .006, .004), base + dn(k, m * .076, .012, -L * .36), base + dn(k, m * .078, .012, -L * .72), base + dn(k, m * .066, .008, -L * 1.1)], n=12, spread=.032, tie=tie, axis=(1, .1, 0))
            for q in (.7, -.7):                       # a bow
                a = base + dn(k, m * .018, -.006, .004)
                s.hair.blade([a, a + dn(k, m * .010, -.030 * q, .030 * abs(q)), a + dn(k, m * .014, -.060 * q, .016)], [.006, .017, .012], tie, mat="cloth", up=(m, 0, .2), w={"Head": 1}, fold=.2)
    elif kind in ("low_bun", "top_bun"):
        top = kind == "top_bun"
        at = o + (dn(k, 0, .070, .150) if top else dn(k, 0, .128, -.052))
        swept(H, aim(180, 62 if top else -14), at, n=25, lift=.022, tint=tint)
        bun(H, at + (dn(k, 0, .010, .024) if top else dn(k, 0, .028, -.006)), (.056 if top else .052) * k, (0, .25, 1) if top else (0, 1, -.25), strands=5)
        if d.get("comb"):
            c = at + (dn(k, 0, -.030, .030) if top else dn(k, 0, .014, .048))
            s.hair.tube([c + dn(k, x, .010 - abs(x) * .2, .004 - abs(x) * .1) for x in (-.040, 0, .040)], [.0050 * k, .0072 * k, .0050 * k], d["comb"], 8, 10, "metal", ws={"Head": 1})
    elif kind == "buns_two":
        for m in (1, -1):
            at = o + dn(k, m * .082, .034, .122)
            swept(H, aim(m * 104, 48), at, n=14, lift=.020, span=(2, 122) if m > 0 else (-122, -2), back=(122, 182) if m > 0 else (178, 238))
            bun(H, at + dn(k, m * .016, 0, .022), .046 * k, (m * .7, .1, 1), strands=5)
            gold(s.hair, at + dn(k, m * .006, 0, .004), .030 * k, .0060 * k, (m * .7, .1, 1), {"Head": 1}, tie, mat="wool")
    elif kind in ("braids_two", "braid_side"):
        L = d.get("L", .30)
        sides = ((1, "HairL"), (-1, "HairR")) if kind == "braids_two" else ((1, "HairT"),)
        for m, nm in sides:
            base = o + dn(k, m * .108, .024, -.082)
            one = len(sides) == 1
            swept(H, aim(m * 104, -26), base, n=25 if one else 14, lift=.020, **(dict(via=aim(178, 4)) if one else dict(span=(2, 122) if m > 0 else (-122, -2), back=(122, 182) if m > 0 else (178, 238))))
            line = [base, o + dn(k, m * .126, -.040, -.135), o + dn(k, m * .122, -.108, -.195), o + dn(k, m * .108, -.138, -.200 - L * .5), o + dn(k, m * .098, -.142, -.200 - L)]
            s.chains[nm] = ("Head", [line[0], line[2], line[3], line[4]])
            H.weights = follow(s, nm)
            braid(H, line, .022 * k, .013 * k, int(sum((b - a).length for a, b in zip(line, line[1:])) / (.0235 * k)), H.weights, tie=tie)
            e = line[-1]
            bundle(H, [e, e + dn(k, 0, 0, -.026), e + dn(k, 0, .004, -.062)], n=7, spread=.011, w=.0095, jag=.08)
            H.weights = HEAD1
    elif kind == "crown":                            # a plait all the way round
        top = o + dn(k, 0, .060, .140)
        swept(H, aim(180, 62), top, n=25, lift=.020, w=.022)
        ring = [hd.out(aim(a, lerp(46, 18, smooth(20, 160, abs((a + 180) % 360 - 180)))), .050) for a in range(0, 361, 18)]
        braid(H, ring, .0235 * k, .0235 * k, 30)
        bun(H, top + dn(k, 0, 0, -.002), .040 * k, (0, .3, 1), strands=4)
    elif kind in ("curly", "locs"):
        pts, size, n = [], d.get("size", .75), 260
        for i in range(n):
            z = 1 - 2 * (i + .5) / n
            a, el = math.degrees(i * 2.399963) % 360, math.degrees(math.asin(z))
            if el < hairline(a) + (3 if abs((a + 180) % 360 - 180) < 84 else 0):
                continue
            v = aim(a, el)
            pts.append((a, el, hd.out(v, lerp(.022, .052, smooth(-40, 50, el)) * size * r.uniform(.86, 1.12)), o + v * .02 * k))
        if kind == "curly":
            curls(H, [(o + (p - o) * .90, c) for _, _, p, c in pts[::2]], .034 * (.75 + .25 * size))      # so that no sky shows between them
            curls(H, [(p, c) for _, _, p, c in pts], .030 * (.75 + .25 * size))
        else:
            L = d.get("L", .12)
            for i in range(40):
                a = 360 * i / 40 + r.uniform(-4, 4)
                f = abs((a + 180) % 360 - 180)
                if f < 46:
                    continue
                q = H.flow(a, lerp(20, -14, smooth(60, 130, f)) + 16 * (i % 2), .026, steps=4)
                v = aim(a, 0)
                q += [q[-1] + (v * .012 + Vector((0, 0, -L * .5))) * k, q[-1] + (v * .014 + Vector((0, 0, -L * r.uniform(.85, 1.1)))) * k]
                H.lock(q, .0105, .0100, n=24, root=.8, taper=7, twist=60)
    if kind == "bald" and d.get("fringe"):           # what is left goes round the back like a horseshoe
        for i in range(24):
            a = lerp(84, 276, i / 23)
            p = hd.out(aim(a, -8 + r.uniform(-4, 6)), .006)
            v = aim(a, 0)
            H.lock([p, p + (v * .024 + Vector((0, 0, .006))) * k, p + (v * .046 + Vector((0, 0, -.012 + .02 * (i % 2)))) * k], .0170, .012, n=12, root=.7, taper=2.0, twist=r.uniform(-30, 30))
    if s.name not in CUTS and d.get("bangs"):
        bangs(H, d["bangs"], d.get("long2", d.get("long", .9)), d.get("m", 1))
        if H.fine:                                   # a few loose hairs in between, or the forehead looks bare
            bangs(H, "wispy", .9, 1, .010)
    if s.name not in CUTS and kind in ("pony", "low_bun", "top_bun", "buns_two", "crown", "braid_side", "braids_two"):
        for m in (1, -1):                              # what comes loose in front of the ears
            L = r.uniform(.05, .11)
            H.lock([hd.out(aim(m * 60, 30), .012), hd.out(aim(m * 70, 6), .020), o + dn(k, m * .117, -.036, -.055), o + dn(k, m * .110, -.044, -.055 - L)], .0095, .007, n=20, root=.5, taper=2.2, twist=m * 22)
    if d.get("beard"):
        beard(s, H, *d["beard"])
    if d.get("tash"):
        z = d["tash"]
        for m in (1, -1):
            for x, y, dz in ((.004, -.0660, -.004), (.008, -.0690, -.012)):
                H.lock([hd.at(m * x, y, .006), hd.at(m * (x + .022 * z), y - .003 + dz * .3, .013), hd.at(m * (x + .042 * z), y + dz * .4 + .004, .010), hd.at(m * (x + .052 * z), y + .010, .008)], .0062 * min(z, 1.2), .006, n=14, root=.7, taper=1.9, beard=True)
    extras(s, H, d)


HATS = {   # radius and height of the crown, then the brim: radius, height, how much it waves
    "cap": ([(.128, -.006), (.136, .030), (.130, .066), (.104, .092), (.060, .104), (0, .106)], None),
    "straw": ([(.126, -.004), (.128, .030), (.120, .066), (.096, .084), (.050, .092), (0, .094)], [(.122, .006, 0), (.180, .006, .3), (.246, -.004, .7), (.252, -.010, .7), (.180, -.004, .3), (.122, -.006, 0)]),
    "bucket": ([(.128, -.006), (.128, .036), (.116, .076), (.080, .088), (0, .090)], [(.124, .006, 0), (.156, -.012, .1), (.190, -.040, .2), (.192, -.048, .2), (.156, -.022, .1), (.124, -.006, 0)]),
    "tricorn": ([(.126, -.004), (.128, .028), (.120, .060), (.086, .078), (0, .082)], [(.122, .006, 0), (.170, .020, .2), (.215, .072, 1), (.219, .070, 1), (.172, .010, .2), (.122, -.006, 0)]),
}


def hat(s, kind, felt, rib):
    k = s.h.k
    k *= 1.07                                        # over the hair, not in it
    c, tilt = s.h.o + dn(k, 0, .010, .094), Matrix.Rotation(RAD(-6), 3, "X") @ Matrix.Rotation(RAD(4), 3, "Y")
    crown_, brim = HATS[kind]
    m0 = len(s.hair.v)
    three = kind == "tricorn"

    def ring(rad, z, wob=0.0, n=54):
        out = []
        for a in [TAU * i / n for i in range(n)]:
            w = wob * ((.5 - .5 * math.cos(3 * (a + math.pi))) if three else (.5 + .5 * math.cos(2 * a + math.pi)))
            q = rad * (1 - (.22 * w if three else 0))
            out.append(c + tilt @ dn(k, math.sin(a) * q, -math.cos(a) * q * 1.08, z * (w if three and wob >= 1 else 1) + (0 if three else .018 * w)))
        return out
    mat = "wool"
    s.hair.rings([ring(q, z) for q, z in crown_], felt, mat, True, True, {"Head": 1})
    if brim:
        s.hair.rings([ring(q, z, w) for q, z, w in brim], felt, mat, False, False, {"Head": 1})
    else:                                              # a peak
        peak = [[c + tilt @ dn(k, math.sin(a) * q, -math.cos(a) * q * 1.08, z) for a in np.linspace(-1.05, 1.05, 15)] for q, z in ((.130, .004), (.172, -.006), (.192, -.018), (.170, -.012), (.130, -.004))]
        s.hair.rings([p + p[::-1][:1] for p in peak], shade(felt, .8), mat, False, False, {"Head": 1})
    q = crown_[0][0]
    s.hair.rings([ring(q + .006, .000), ring(q + .010, .004), ring(q + .009, .026), ring(q + .005, .030)], rib, mat, False, False, {"Head": 1})
    if three:
        gold(s.hair, c + tilt @ dn(k, 0, -.150, .030), .013 * k, .005 * k, (0, 1, 0), {"Head": 1}, rib)
    solid(s.hair, m0)


def flower(s, c, col, size=1.0, heart="#f2c14e"):
    k = s.h.k
    d = (c - s.h.o).normalized()
    u = d.cross(Z).normalized()
    v = d.cross(u)
    for i in range(6):
        a = TAU * i / 6
        q = u * math.cos(a) + v * math.sin(a)
        s.hair.blade([c, c + (q * .015 + d * .006) * k * size, c + (q * .028 + d * .003) * k * size], [.004 * size, .0105 * size, .003 * size], col, mat="cloth", up=d, w={"Head": 1})
    s.hair.ball(c + d * .006 * size, (.0070 * size,) * 3, heart, 10, 7, mat="wool", w={"Head": 1})


def extras(s, H, d):
    hd, k, o = s.h, s.h.k, s.h.o
    m0 = len(s.hair.v)
    if d.get("flowers"):
        for i, col in enumerate(d["flowers"]):
            flower(s, hd.out(aim(-58 - i * 17, 40 - abs(i - 1) * 9), .058), col, 1.25 - .15 * i)
    if d.get("ribbon"):
        c = hd.out(aim(-34, 62), .036)
        for m in (1, -1):
            s.hair.blade([c, c + dn(k, m * .030, -.006, .026), c + dn(k, m * .058, 0, .006)], [.006, .022, .016], d["ribbon"], mat="cloth", up=(0, -1, .5), w={"Head": 1}, fold=.2)
            s.hair.blade([c, c + dn(k, m * .016, -.010, -.028), c + dn(k, m * .026, -.004, -.060)], [.005, .010, .009], d["ribbon"], mat="cloth", up=(0, -1, .2), w={"Head": 1}, fold=.1)
        s.hair.ball(c, (.010 * k,) * 3, shade(d["ribbon"], .85), 10, 7, mat="cloth", w={"Head": 1})
    if d.get("band"):
        up = .006 if d["kind"] not in ("crown", "top_bun") else -.002       # put up, the hair lies flatter
        ring = [hd.out(aim(a, lerp(44, -6, smooth(16, 128, abs(a)))), up + lerp(.030, .048, smooth(20, 60, abs(a))) - .024 * smooth(90, 140, abs(a))) for a in range(-180, 181, 12)]
        strap(s.hair, ring, .0165 * k, .0035, d["band"], HEAD1, lambda p: (p - o).normalized(), "wool", 80)
    if d.get("star"):
        for a, el, z in ((-46, 40, 1.0), (-58, 30, .7), (-38, 30, .55)):
            c = hd.out(aim(a, el), .038)
            n = (c - o).normalized()
            u = n.cross(Z).normalized()
            v = n.cross(u)
            pts = [c + (u * math.sin(TAU * i / 10) - v * math.cos(TAU * i / 10)) * (.020 if i % 2 == 0 else .0085) * z * k + n * .003 for i in range(10)]
            mid = s.hair.vert(c + n * .008, "#ffe28a", {"Head": 1}, n)
            ids = [s.hair.vert(p, "#f6c64c", {"Head": 1}, n) for p in pts]
            for i in range(10):
                q = (mid, ids[i], ids[(i + 1) % 10])
                e = (s.hair.v[q[1]] - s.hair.v[q[0]]).cross(s.hair.v[q[2]] - s.hair.v[q[0]])
                s.hair.face(q if e.dot(n) > 0 else q[::-1], "metal")
    if d.get("pencil"):
        a = hd.out(aim(-78, 14), .026)
        b, e = a + dn(k, -.004, -.062, .014), a + dn(k, .004, .050, -.004)
        s.hair.tube([b, a, e], [.0044, .0044, .0044], "#e8a03c", 6, 6, "cloth", ws={"Head": 1})
        s.hair.tube([b + (b - a) * .22, b], [.0004, .0042], "#5a4034", 6, 2, "cloth", ws={"Head": 1})
    if d.get("goggles"):
        col = d["goggles"]
        lift = 34
        bare = d["kind"] == "bald"
        ring = [hd.out(aim(a, lerp(lift, 10, smooth(20, 150, abs(a)))), .006 if bare else .024 if abs(a) < 30 else .034) for a in range(-180, 181, 12)]
        strap(s.hair, ring, .0100 * k, .0030, "#6a4a34", HEAD1, lambda p: (p - o).normalized(), "leather", 80)
        for m in (1, -1):
            c = hd.out(aim(m * 17, lift), .016 if d["kind"] == "bald" else .036)
            ax = (c - o).normalized()
            gold(s.hair, c, .026 * k, .0070 * k, ax, {"Head": 1}, col)
            s.hair.ball(c - ax * .002, (.023 * k, .023 * k, .012 * k), "#bfe6ee", 14, 8, mat="metal", w={"Head": 1}, rot=(math.degrees(math.asin(ax.z)), 0, math.degrees(math.atan2(ax.x, -ax.y))))
    if d.get("hat"):
        hat(s, *d["hat"])
    if d.get("hood"):                                # a dragon, obviously
        col, belly_ = d["hood"]
        rows = []
        for i in range(12):
            el = lerp(88, -44, i / 11)
            rows.append([hd.out(aim(a, max(el, lerp(38, -46, smooth(30, 84, abs((a + 180) % 360 - 180))))), .046 + .006 * math.sin(RAD(a * 3))) for a in range(0, 360, 9)])
        s.hair.rings([r[::-1] for r in rows], col, "wool", False, True, {"Head": 1})
        for i, el in enumerate((66, 88, 112, 138, 160)):
            a, e = (0, el) if el < 90 else (180, 180 - el)
            p = hd.out(aim(a, e), .044)
            q = (p - o).normalized()
            s.hair.blade([p + X * .0, p + q * .020 * k, p + q * .042 * k + Y * .010], [.020, .015, .001], belly_, mat="wool", up=X, w={"Head": 1}, fold=.5)
        for m in (1, -1):
            c = hd.out(aim(m * 34, 56), .046)
            s.hair.ball(c, (.019 * k,) * 3, "#fffaf0", 12, 8, mat="cloth", w={"Head": 1})
            s.hair.ball(c + aim(m * 14, 40) * .014 * k, (.009 * k,) * 3, "#2f2a34", 10, 7, mat="cloth", w={"Head": 1})
            c = hd.out(aim(m * 62, 62), .040)
            v = (c - o).normalized()
            s.hair.tube([c, c + v * .030 * k, c + v * .052 * k + Vector((m * .006, .012, .010))], [.013 * k, .009 * k, .001], belly_, 8, 6, "wool", ws={"Head": 1})
    if len(s.hair.v) > m0:
        solid(s.hair, m0)
    if d.get("glasses"):
        glasses(s, .0415, d["glasses"])


# ================================================================= clothes
def fastening(f, cloth, gap, accent, lace, sleeves):
    """Two rows of brass buttons, or lacing threaded through the front panels."""
    tree = cloth.bvh()
    weight = f.near if sleeves else lambda p: f.b.weight_on("trunk", p)
    m0 = len(f.mb.v)
    rows = []
    for i in range(4):
        z = lerp(f.waist + .052, f.nk.z - .134, i / 3)
        x = gap(z) + (.021 if lace else .033)
        hits = [tree.ray_cast(Vector((sign * x, -1, z)), Y, 1 + f.y0)[0] for sign in (-1, 1)]
        if any(p is None for p in hits):
            continue
        rows.append([p - Y * .006 for p in hits])
        for p in rows[-1]:
            r = .0065 if lace else .009
            f.mb.ball(p, (r, .004, r), "#efb957", 10, 6, mat="metal", w=weight(p))
            f.mb.ball(p - Y * .004, (r * .54, .0018, r * .54), shade(accent, .66) if lace else "#ffe095", 8, 5, mat="metal", w=weight(p))
    solid(f.mb, m0)
    if lace:
        for lower, upper in zip(rows, rows[1:]):
            for i in (0, 1):
                a, b = lower[i], upper[1 - i]
                mid = a.lerp(b, .5) - Y * (.012 + i * .005)
                strap(f.mb, [a - Y * .003, mid, b - Y * .003], .0036, .0016, accent, weight, -Y, "cloth", 12)


def bow(f, skirt, colour, trim_colour, k):
    """Folded loops at the back and loose ends lying over the skirt."""
    q = f.round(32, .017)
    hips = {"Hips": 1}
    tree = skirt.bvh()
    for m in (-1, 1):
        d = X * m
        loop = [q, q + (d * .052 + Z * .031 + Y * .020) * k,
                q + (d * .091 + Z * .017) * k, q + (d * .059 - Z * .006 + Y * .027) * k, q]
        strap(f.mb, loop, [v * k for v in (.012, .022, .027, .020, .012)], .002, colour, lambda p: hips, Y, "cloth", 24)
        pts = [q]
        for i in range(1, 8):
            x = m * k * (.028 + .006 * i)
            z = q.z - i * k * (.025 if m > 0 else .019)
            p = tree.ray_cast(Vector((x, .6, z)), -Y, .6 - f.y0)[0]
            if p is not None:
                pts.append(p + Y * .014)
        if len(pts) > 2:
            strap(f.mb, pts, [k * v for v in (.013, .020, .023)], .002, colour, f.sw, Y, "cloth", 24)
    m0 = len(f.mb.v)
    f.mb.ball(q + Y * .012, (.021 * k, .018 * k, .023 * k), trim_colour, 12, 8, mat="cloth", w=hips)
    solid(f.mb, m0)


def arm_guards(f, sides, leather, edge):
    """Tapered leather guards, tied at the wrist, on a craftsperson's working arm."""
    for name, n in (("left", "_L"), ("right", "_R")):
        if sides not in (name, "both"):
            continue
        c, d = f.on_arm(n, .856)
        w = {"LowerArm" + n: 1}
        profile = [(-.004, -.048), (.005, -.048), (.007, -.043), (.006, -.035), (.010, .041), (.012, .049), (.009, .055), (-.004, .055)]
        wrap(f.mb, [f.b.tree], c, d, profile, lambda p: edge if abs((p - c).dot(d)) > .038 else leather,
             w, "leather", 36, miss=.032, far=.075)


def do_wear(s):
    o, f = s.sp["fit"], Fit(s)
    J, w, nk = s.b.J, f.waist, f.nk
    kz, az = J["knee_L"].z, J["ankle_L"].z
    top = {"low": az + .070, "mid": lerp(az, kz, .52), "tall": kz - .075}[o["boots"][0]]
    blend_ = lambda c, z0, z1: (lambda p, n: mix(c, shade(c, .84), smooth(z0, z1, p.z)))
    sleeve = o["shirt"][1]
    band = "trim_" + o.get("motif", "plain")
    cuff = o.get("turnback", .015)
    hem, bare = None, True
    if o.get("trousers"):
        f.trousers(top, o["trousers"][0], room=o.get("room", .018))
        bare = False
    elif o.get("hose"):
        f.trousers(top, o["hose"], room=.0, grow=.01, up=kz + .100 if o.get("shorts") else lerp(kz, w, .42) if o.get("skirt") and o["skirt"][2] > .25 else 9.0)
        bare = False
    elif o.get("skirt"):                             # whoever walks shows some leg between the hem and the boots
        f.trousers(top, shade(o["skirt"][1], .62), room=.0, grow=.01, up=kz + .100)
        bare = False
    if o.get("shorts"):
        f.shorts(kz + .040, o["shorts"], room=.026)
    coat, vest = o.get("coat"), None if o.get("shawl") else o.get("vest")
    open_ = coat or vest
    sh = f.shirt(sleeve=.05 if coat else sleeve, neck=.050, dip=.026 if not o.get("scarf") else .010, loose=.011,
                 wide=.018 if sleeve > .5 else .012, puff=.002 if vest else .008 if not o.get("skirt") else .004,
                 tight=.5 < sleeve and not coat, grow=.05, gather=o.get("gather", 0))
    if not open_:
        sh.emit(s.body, blend_(o["shirt"][0], nk.z, w), s.near, soft_n=2, back=False)
    if not coat:
        f.cuffs(sh, min(sleeve, 1.0), o["shirt"][2], wide=cuff, fat=1.5)
    if o.get("skirt"):
        c0, c1, hem_, tr = o["skirt"]
        hem = lerp(az, w, hem_ * .62 + .02)
        flare = o.get("flare", .075)
        def edge_height(a):
            petals = o.get("petals", 0)
            scallop = .022 * (1 - math.cos(a * petals))
            return hem + scallop + o.get("train", 0) * (.5 + .5 * math.cos(a))
        wide = max(.188, f.round_hips + flare)
        sk = f.skirt(w + .010, edge_height, wide, lambda p, n: mix(c0, c1, smooth(w, hem, p.z)),
                     folds=(o.get("pleats", 12), .032 + .29 * flare), petti=wide * .70 if hem_ < .5 else None,
                     over=(f.worn[0],) if not bare else (), frames=26)
        for r in sk.loops():
            if sk.v[r[0]].z < w - .08:
                trim(s.body, sk, r, .020 + .095 * flare, tr, f.sw, band, repeat=.069, smooth_n=2, edge=shade(c1, .73))
    if open_:
        gap = lambda z: lerp(.020 if o.get("lace") else .032, .060, smooth(w + .06, nk.z - .02, z))
        if coat:
            ve = f.coat(blend_(coat[0], nk.z, w), coat[1], gap, w + .004, sleeve=.98, off=.0230, band=band, wide=.006, under=sh, inner=shade(coat[1], .9))
            f.cuffs(ve, .98, coat[1], wide=cuff, mat=band, fat=1.35)
        else:
            ve = f.coat(blend_(vest[0], nk.z, w), vest[1], gap, w + .004, off=.0200, under=sh, band=band)
        sh.emit(s.body, o["shirt"][0], s.near if coat else s.b.tucked(s.near, ve.bvh()), soft_n=2, back=False)
        if o.get("brass") or o.get("lace"):
            fastening(f, ve, gap, open_[1], o.get("lace"), coat)
        if coat and coat[2] > .35:
            f.tails(w + .018, lerp(az, w, 1 - coat[2]), o.get("tail_open", 26), f.round_hips + o.get("tail_extra", .115),
                    blend_(coat[0], w, kz), coat[1], band=band, folds=(9, .04), inner=shade(coat[1], .9), over=(f.worn[0],) if not bare else (), gap=.020)
    if o.get("apron"):
        c, edge = o["apron"]
        f.apron(blend_(c, nk.z, kz), nk.z - .110, max(kz + .02, (hem or 0) + .07), f.wx * 1.03, bib=o.get("bib", .082),
                off=.018, pocket=shade(c, .87), edge=edge, curve=o.get("curve", 0))
    if o.get("guard"):
        arm_guards(f, o["guard"], o["belt"], o["shirt"][2])
    if o.get("braces"):
        t1 = f.outer(skin=False)
        # clear of the folds of the shirt
        for m in (1, -1):
            pts = [f.hug(t1, Vector((m * .062, -.3, w + .02)), .004)]
            for deg in (60, 25, 0, -30, -62):
                v = Vector((0, -math.sin(RAD(deg)), math.cos(RAD(deg))))
                c = Vector((m * lerp(.066, .044, smooth(60, -62, deg)), nk.y, nk.z - .075 * f.k))
                h = t1.ray_cast(c + v * .25, -v, .25)[0]
                pts.append((h or c + v * .08) + v * .004)
            pts.append(f.hug(t1, Vector((m * -.045, f.y0 + .1, w + .02)), .004))
            strap(s.body, f.ride(t1, pts, .0120), .0120, .0032, o["braces"], s.near, lambda p: Vector((0, p.y - f.y0, .06 if p.z < nk.z - .02 else .2)).normalized(), "leather", 60)
    if o.get("sash"):
        f.belt(w + .002, o["belt"], high=o["sash"], fat=.0085, mat=band, buckle=None)
        if o.get("petals") and not coat and not o.get("apron"):
            bow(f, sk, o["belt"], o["skirt"][3], f.k)
    else:
        f.belt(w + .002, o["belt"], high=.032 * f.k, fat=.0085)
    if o.get("pouch"):
        f.pouch(-13, o["pouch"])
        if s.sp["seed"] % 2:
            f.pouch(12, shade(o["pouch"], .85), size=.85)
    if o.get("shawl"):
        a, b, c = o["shawl"]
        f.shawl([a, a, b, a, c, a], wide=.232, drop=.180, point=.55, edge=c)
    if o.get("scarf"):
        k = o.get("scarf_size", .88)
        f.scarf(o["scarf"], tails=((.031 * k, -.006, -.086 * k, .017 * k), (-.024 * k, -.004, -.058 * k, .015 * k)), fat=k, stripes=o.get("stripe"))
    boots(s, top, o["boots"][1], shade(o["boots"][1], .55), shade(o["boots"][1], 1.25), straps=o["boots"][0] == "tall")
    if not bare:
        legs = True
    elif hem and hem > top + .01:
        legs = hem + .05
    elif o.get("shorts"):
        legs = kz + .058
    else:
        legs = True
    f.hide(arms=.98 if coat else min(sleeve, 1.0), legs=legs)


def person(n, p):
    body = {**looks.BODIES[p["b"]], **p["tweak"]}
    if p["fit"].get("skirt") and p["fit"]["skirt"][2] < .4:
        body.setdefault("room", .075)
    x, z = .0467, -.0190
    return dict(body=body, head=looks.HEADS[p["b"]], face=dict(looks.FACES[p["b"]]), skin=p["skin"], flush=looks.FLUSH[p["skin"]], hair=p["hair"][0], hair_tip=p["hair"][1],
                brow=shade(p["hair"][0], .82) if sum(rgb(p["hair"][0])) < 2.2 else shade(p["hair"][0], .78), brows=dict(thick=p.get("brow", 1.0), arch=.9 if p["lids"] != "sad" else 1.6), eye=(x, z, looks.EYE[p["b"]]), rosy=p.get("rosy", .8),
                **({"freckles": p["freckles"]} if p.get("freckles") else {}), style=do_hair, wear=do_wear, stand="loose", clips=looks.CLIPS, do=p["do"], fit=p["fit"], seed=200 + looks.ORDER.index(n) * 7)


FOLK = {n: person(n, p) for n, p in looks.FOLK.items()}
