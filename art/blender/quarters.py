"""Upper Lane and Lower Green: thirteen houses for thirty-five people.

Every one has the same places, so that a timetable can count on them: door, seat and seat_2 (a bench at the
front), work and work_2 (where the trade is), yard and yard_2 (where one stands about). Some have more."""
from village import *

IRON, ROPE, PAPER = "#4a4048", "#d9c08a", "#fbf2da"


def ring_pts(r_, n, z=0.0, a0=0.0):
    return [Vector((math.cos(a0 + TAU * i / n) * r_, math.sin(a0 + TAU * i / n) * r_, z)) for i in range(n)]


def about(s, x=1.3, y=None, W=4.4, col=OAK, L=1.9):
    """The bench at the front, with room for two."""
    y = -W / 2 - .62 if y is None else y
    s.put(bench(s.r, L, col), (x, y, 0), solid=(L / 2, .28, .6))
    s.mark("seat", (x - .46, y - .07, .44))
    s.mark("seat_2", (x + .46, y - .07, .44))


def places(s, **at):
    for n, p in at.items():
        s.mark(n, (p[0], p[1], 0), p[2] if len(p) > 2 else 0)


def tub(kinds, r=random, rad=.34):
    """Half a barrel with too many flowers in it."""
    m = MB("tub")
    m.add(barrel(r, OAK, h=.40, rad=rad))
    greens(m, (0, 0, .47), rad * 1.05, 26, r, .19)
    blossoms(m, (0, 0, .60), (rad * 1.0, rad * 1.0, .16), 26, kinds, r, .055)
    return m


def cone(s, rad, z0, z1, cols, moss=.1, at=(0, 0), step=.34):
    """A pointed roof on a round house."""
    r, c = s.r, Vector((at[0], at[1], 0))
    s.m.lathe([(rad, z0 - .05), (rad * .5, lerp(z0, z1, .52)), (.03, z1 - .03)], shade(cols[0], .6), 28, c=c, cap0=True, cap1=False)
    rows = round(math.hypot(rad, z1 - z0) / step)
    f = lambda t: (lerp(rad * 1.02, .02, t) - .10 * math.sin(t * math.pi), lerp(z0, z1, t))
    for k in range(rows):
        t0, t1 = k / rows, min(1, (k + 1.45) / rows)
        n = max(6, round(TAU * f(t0)[0] / .38))
        for i in range(n):
            a, w = TAU * (i + .5 * (k % 2)) / n, TAU / n * .47
            (r0, h0), (r1, h1) = f(t0), f(t1)
            col = shade(r.choice(cols), r.uniform(.86, 1.10))
            if r.random() < moss:
                col = mix(col, "#7f9a4e", r.uniform(.3, .8))
            P = lambda b, q, h, l: c + Vector((math.cos(b) * (q + l), math.sin(b) * (q + l), h + l * .6))
            pts = [P(a - w, r1, h1, .01), P(a + w, r1, h1, .01), P(a + w, r0, h0 + .06, .05), P(a + w * .6, r0, h0 - .02, .05), P(a - w * .6, r0, h0 - .02, .05), P(a - w, r0, h0 + .06, .05)]
            o = Vector((math.cos(a), math.sin(a), .5))
            if (pts[1] - pts[0]).cross(pts[3] - pts[0]).dot(o) < 0:
                pts = pts[::-1]
            s.t.face([s.t.vert(p, col) for p in pts], "toon_plain", False)
    n = 8
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n
        q = lambda t, e: c + Vector((math.cos(e) * f(t)[0], math.sin(e) * f(t)[0], f(t)[1]))
        s.lid(q(0, a), q(0, b), q(.95, b), q(.95, a))
    s.roofs.append([round(v, 3) for v in (at[0], -at[1], rad * .8, rad * .8, 0, z1, 0)])


def roundwall(s, prof, col, base=None, n=26):
    """A tower. prof: (radius, height) from the ground up."""
    s.m.lathe(prof, col, n, mat="wall", cap0=False, cap1=False)
    if base:
        for k in range(2):
            m_ = 22
            for i in range(m_):
                a = TAU * (i + .5 * k) / m_
                pebble(s.m, (math.cos(a) * (prof[0][0] + .02), math.sin(a) * (prof[0][0] + .02), .14 + .26 * k), (.24, .24, .17), s.r.choice(STONE), s.r, segs=7, rows=5)
    s.wall(0, 0, prof[0][0] * .93, prof[0][0] * .93, prof[-1][1])
    s.wall(0, 0, prof[0][0] * .93, prof[0][0] * .93, prof[-1][1], 45)


def on_round(rad, deg, z):
    """A frame on a round wall; 0 is the front."""
    a = RAD(deg)
    return xf((math.sin(a) * rad, -math.cos(a) * rad, z), (0, 0, deg))


def plank_table(s, at, yaw=0, L=1.5, W=.7, h=.76, col=PALEWOOD):
    s.put(table(s.r, L, W, h, col), (at[0], at[1], 0), yaw, solid=(L / 2, W / 2, h))
    return lambda x, y, z=0: (at[0] + x * math.cos(RAD(yaw)) - y * math.sin(RAD(yaw)), at[1] + x * math.sin(RAD(yaw)) + y * math.cos(RAD(yaw)), h + z)


def start(name, seed, L, W, H, rise, door_x=-1.2, door_col="#5f8a86", shut="#4f8a86", box=("red", "white"), timber=DARKOAK, chim=(-.3, .6), win=True, **k):
    s = Site(name, seed)
    rf, M = s.house(L, W, H, rise, timber=timber, **k)
    F = lambda side, u, z: face_at(M, side, L, W, u, z)
    r = s.r
    door(s.m, F("F", door_x, .34), col=door_col, frame=timber, r=r)
    s.mark("door", (door_x, -W / 2 - .75, .1))
    s.lamp(door_x - .80, -W / 2 - .10, 1.95, .26)
    if win:
        window(s.m, F("F", door_x + 2.5, 1.55), 1.05, .95, col=timber, shutters=shut, box=box, r=r, cross=(2, 1))
        for side, u in (("L", 0), ("R", 0)):
            window(s.m, F(side, u, 1.55), .85, .92, col=timber, shutters=shut, box=box, r=r)
            window(s.m, F(side, u, H + .95), .55, .6, col=timber, r=r)
        window(s.m, F("B", 1.3, 1.6), .8, .9, col=timber, shutters=shut, r=r)
    if chim:
        s.mark("smoke", chimney(s.m, chim[0] * L, chim[1], H + rise * .45, H + rise + .75, r))
    return s, rf, M, F


def inn():
    """The Second Supper. There is always one."""
    L, W, H = 8.4, 5.2, 2.75
    s, rf, M, F = start("inn", 101, L, W, H, 3.0, door_x=-.6, door_col="#a83a4a", shut="#a83a4a", box=("red", "gold"), wall="#fbe6c4", tiles=("#a8483c", "#b85a44", "#8f3a34", "#c46a4c"), moss=.12, posts=(-2.4, 1.9), knees=(0, 2), chim=(-.38, .7))
    r = s.r
    window(s.m, F("F", -3.1, 1.55), 1.0, .95, shutters="#a83a4a", box=("gold", "white"), r=r, cross=(2, 1))
    s.lamp(.35, -W / 2 - .10, 1.95, .26)
    s.hang("spoon", -2.0, -4.6)
    about(s, 3.0, W=W)
    # tables under a string of lights
    for i, (x, y) in enumerate(((2.3, -5.0), (5.2, -4.6))):
        t = plank_table(s, (x, y), 4 - 9 * i, 1.7, .72)
        for k, (u, v) in enumerate(((-.45, .1), (.42, -.12), (.05, .16))):
            s.put(cup(r.choice(("#e8dcc8", "#c8d8e6", "#e6b8a8"))), t(u, v), yaw=r.uniform(0, 360))
        s.put(loaf(r), t(-.05, -.12), yaw=20)
        for q in (-1, 1):
            c = (x, y + q * .72)
            s.put(bench(r, 1.6, back=False), (c[0], c[1], 0), solid=(.8, .16, .5))
        s.mark("table_%s" % "ab"[i], (x - .35, y - .72, .44), 180)
        s.mark("table_%s2" % "ab"[i], (x + .35, y - .72, .44), 180)
    ends = [(.6, -6.0), (3.9, -6.2), (6.9, -5.7), (6.6, -2.4)]
    for x, y in ends:
        post(s.m, x, y, 0, 2.7, .10, DARKOAK, r)
        s.wall(x, y, .08, .08, 2.4)
    for (x0, y0), (x1, y1) in zip(ends, ends[1:]):
        line = [Vector((lerp(x0, x1, t), lerp(y0, y1, t), 2.62 - .30 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 11)]
        s.m.tube(line, [.008, .008], IRON, 5, 10)
        for i in range(1, 10, 2):
            s.m.ball(line[i] - Z * .07, (.050, .050, .062), "#ffdf94", 9, 7, mat="lamp")
    # the pot in which everything ends up
    k = MB("kettle")
    for i in range(3):
        a = TAU * i / 3 + .4
        beam(k, (math.cos(a) * .62, math.sin(a) * .62, 0), (0, 0, 1.55), .05, .05, IRON, mat="toon", r=r)
    k.tube([(0, 0, 1.5), (0, 0, .86)], [.012, .012], IRON, 5)
    k.lathe([(.05, .32), (.25, .38), (.33, .56), (.28, .74), (.32, .78), (.32, .80), (.26, .79), (.25, .72)], "#5b5866", 16, cap1=False)
    k.cyl((0, 0, .71), .26, .004, "#d98a3c", 14, mat="toon_plain")
    for i in range(7):
        a = TAU * i / 7
        beam(k, (math.cos(a) * .34, math.sin(a) * .34, .04), (math.cos(a) * .04, math.sin(a) * .04, .16), .08, .08, "#7a5a44", r=r, rings=1)
        pebble(k, (math.cos(a + .4) * .48, math.sin(a + .4) * .48, .05), (.12, .12, .10), r.choice(STONE), r, segs=7, rows=5)
    s.put(k, (-4.0, -4.2, 0), solid=(.5, .5, 1.0))
    s.mark("fire", (-4.0, -4.2, .25))
    for x, y, f in ((-5.0, -1.6, None), (-5.0, -.8, "#7a3a5a"), (-5.15, .1, None)):
        s.put(barrel(r, fill=f), (x, y, 0), solid=(.34, .34))
    s.put(crate(r, fill=("#c9503c", "#e2a34a")), (-4.9, -2.5, 0), 8, solid=(.33, .33, .5))
    places(s, work=(-4.0, -3.45, 0), work_2=(.6, -3.7, 0), yard=(-1.9, -3.7, -10), yard_2=(.9, -7.0, 180), song=(4.0, -7.1, 180))
    s.finish()


def school():
    """Twenty hooks for coats, four coats."""
    L, W, H = 6.4, 4.8, 2.6
    s, rf, M, F = start("school", 103, L, W, H, 2.7, door_col="#5d5a92", shut="#5d5a92", box=("blue", "white"), wall="#f6efdc", tiles=("#5f7a9a", "#6f8aaa", "#50698a", "#7f9ab6"), posts=(.6,), chim=(-.34, .6))
    r = s.r
    b = MB("turret")                               # the bell that Col rings
    for x in (-.42, .42):
        for y in (-.42, .42):
            post(b, x, y, -.7, 1.0, .11, PALEWOOD, r)
    b.box((0, 0, -.25), (1.05, 1.05, .8), "#f6efdc", bevel=.02, mat="wall")
    b.add(bell_("#e2b04a", 4.2), xf((0, 0, .72)))
    q = Site("q", 5)
    cone(q, .78, .98, 2.1, ("#5f7a9a", "#6f8aaa", "#50698a"), 0)
    b.add(q.m)
    b.add(q.t)
    b.ball((0, 0, 2.16), (.07, .07, .09), "#e2b04a", 10, 7)
    s.put(b, (1.5, 0, H + 2.7 - .05))
    about(s, 1.5, W=W)
    e = MB("easel")                                # lessons are outside whenever the weather can be talked into it
    for x in (-.55, .55):
        beam(e, (x, -.05, 0), (x * .7, .10, 1.75), .06, .06, OAK, r=r)
    beam(e, (0, .62, 0), (0, .12, 1.7), .06, .06, OAK, r=r)
    e.box((0, .02, 1.15), (1.35, .05, .85), "#33504a", (-6, 0, 0), .01)
    for z in (.70, 1.60):
        beam(e, (-.72, 0, z), (.72, 0, z), .07, .07, OAK, r=r)
    for i, w in enumerate((.7, .9, .45)):
        e.box((-.1 + .06 * i, -.030 + .02 * i, 1.38 - i * .17), (w, .004, .022), "#f3efe2", (-6, 0, 0), .001, mat="toon_plain")
    s.put(e, (4.6, -2.6, 0), -24, solid=(.7, .3, 1.7))
    for i in range(4):
        s.put(stool(r, h=.34), (3.5 + (i % 2) * .95 - .3 * (i // 2), -4.4 - .75 * (i // 2), 0), solid=(.17, .17, .4))
    s.put(tub(("gold", "blue"), r), (-2.6, -3.0, 0), solid=(.34, .34, .5))
    for i in range(5):                             # what he has swept together, what the crow is waiting for
        greens(s.m, (-3.9 + .24 * i, -3.7 - .1 * (i % 2), .10), .22, 9, r, .17)
    s.hang("book", -3.0, -4.7)
    places(s, work=(3.85, -3.2, -20), work_2=(-3.4, -4.4, 160), yard=(-.4, -4.0, 0), yard_2=(2.2, -4.9, 120), pupil=(3.2, -4.4, 160), pupil_2=(4.45, -5.6, 170))
    s.finish()


def post_house():
    """Letters in, letters out, Agda in between."""
    L, W, H = 5.6, 4.4, 2.5
    s, rf, M, F = start("post_house", 107, L, W, H, 2.4, door_col="#2f5f8a", shut="#2f5f8a", box=("gold", "white"), wall="#fdf0d2", tiles=("#d98f3c", "#e2a34a", "#c87c34", "#ecb45e"), moss=.08, posts=(.5,), chim=(.34, .6))
    r = s.r
    awning(s, (1.3, -W / 2 - .04, 2.35), 2.6, 1.25, .45, ("#2f5f8a", "#fbf2da"), r)
    t = plank_table(s, (1.3, -3.0), 0, 2.0, .55, .92, OAK)
    m = MB("scales")
    m.lathe([(.12, 0), (.10, .03), (.02, .05), (.02, .30)], "#e2b04a", 12)
    beam(m, (-.20, 0, .29), (.20, 0, .29), .02, .02, "#e2b04a", mat="metal", r=r)
    for x in (-.2, .2):
        m.tube([(x, 0, .29), (x, 0, .16)], [.004, .004], IRON, 4)
        m.lathe([(.01, .13), (.09, .15), (.09, .16)], "#e2b04a", 12, c=(x, 0, 0), cap1=False)
    s.put(m, t(.6, 0))
    for i in range(7):
        s.m.box(t(-.6 + .09 * i, .03 * (i % 3), .02 + .012 * i), (.24, .16, .012), r.choice((PAPER, "#f3e0b8", "#e8eef6", "#f6d8c0")), (0, 0, r.uniform(-30, 30)), .002, mat="toon_plain")
    p = MB("pillar")                               # the only red thing in the lane, so nobody can say they missed it
    p.lathe([(.30, 0), (.30, .10), (.24, .13), (.24, 1.05), (.31, 1.08), (.31, 1.16), (.20, 1.27), (.03, 1.32)], "#c93f3a", 20)
    p.box((0, -.235, .92), (.24, .03, .045), "#3a2c30", bevel=.005)
    p.box((0, -.240, .66), (.18, .01, .20), PAPER, bevel=.003, mat="toon_plain")
    s.put(p, (-3.0, -3.3, 0), 12, solid=(.30, .30, 1.3))
    for x, y, z, k in ((3.6, -2.5, 0, 1.0), (4.15, -2.35, 0, .8), (3.75, -2.5, .46, .7), (3.7, -1.7, 0, .9)):
        c = MB("parcel")
        c.box((0, 0, .22), (.55, .45, .42), r.choice(("#c99a5a", "#d9b07a")), bevel=.015)
        c.box((0, 0, .22), (.56, .04, .43), "#c93f3a", bevel=.004)
        c.box((0, 0, .22), (.04, .46, .43), "#c93f3a", bevel=.004)
        s.put(c, (x, y, z), r.uniform(-20, 20), k, solid=(.28 * k, .24 * k, .5) if z == 0 else None)
    s.put(bench(r, 1.9), (-3.35, -.4, 0), -90, solid=(.95, .28, .6))
    s.mark("seat", (-3.42, .06, .44), -90)
    s.mark("seat_2", (-3.42, -.86, .44), -90)
    s.hang("letter", 3.1, -4.3)
    places(s, work=(1.3, -2.48, 0), work_2=(2.4, -3.75, 30), yard=(-1.6, -4.0, 0), yard_2=(.2, -4.3, 0))
    s.finish()


def mill():
    """It says no three times before it turns. So does Garrick."""
    s = Site("mill", 109)
    r = s.r
    roundwall(s, [(2.7, 0), (2.66, .5), (2.35, 3.0), (2.05, 5.6)], "#f8efdc", True)
    cone(s, 2.45, 5.5, 8.0, ("#8a5a3c", "#9a6a48", "#7a4c34"), .15)
    door(s.m, on_round(2.62, 0, .12), col="#5a7ab0", r=r)
    s.mark("door", (0, -3.35, .1))
    s.lamp(-.85, -2.52, 2.0, .26)
    for d, z in ((55, 1.6), (-62, 1.6), (180, 1.8)):
        window(s.m, on_round(2.50, d, z), .7, .8, shutters="#5a7ab0", box=("white", "blue"), r=r)
    for d in (0, 120, -120):
        window(s.m, on_round(2.24, d, 3.9), .6, .7, shutters="#5a7ab0" if d else None, r=r)
    s.m.cyl((0, -1.95, 5.5), .17, .95, DARKOAK, 12, mat="wood", rot=(90, 0, 0))
    s.mark("sails", (0, -3.0, 5.5))
    s.put(bench(r, 1.9), (2.55, -2.35, 0), 42, solid=(.95, .28, .6))
    a = RAD(42)
    for i, k in ((0, -.46), (1, .46)):
        s.mark("seat" + "_2" * i, (2.55 + k * math.cos(a) + .07 * math.sin(a), -2.35 + k * math.sin(a) - .07 * math.cos(a), .44), 42)
    for x, y, y_ in ((-2.6, -2.7, 10), (-3.1, -2.25, 60), (-2.75, -2.35, -20)):
        s.put(sack(r, open_=y_ == 10), (x, y, 0), y_, 1.15, solid=(.26, .26, .6))
    c = MB("cart")
    for y in (-.5, .5):
        c.add(wheel(.48, 8, OAK, r), xf((0, y, .48)))
    c.box((.1, 0, .62), (1.5, .82, .10), PALEWOOD, bevel=.012, mat="wood")
    for y in (-.38, .38):
        beam(c, (-.65, y, .78), (.85, y, .78), .05, .22, PALEWOOD, r=r)
        beam(c, (.8, y, .62), (1.9, y * .8, .40), .06, .07, OAK, r=r)
    for x in (-.4, .1, .5):
        c.add(sack(r, open_=False), xf((x, 0, .67), (0, 0, 90), .95))
    s.put(c, (-4.4, -.8, 0), 70, solid=(.9, .6, 1.0))
    s.put(tub(("white", "blue"), r), (1.2, -3.1, 0), solid=(.34, .34, .5))
    s.hang("wheat", -1.7, -4.6)
    places(s, work=(-2.3, -3.4, 200), work_2=(-3.9, -2.9, 210), yard=(1.4, -4.6, 0), yard_2=(3.9, -3.9, 30), sky=(.2, -5.8, 150))
    s.finish()


def mill_sails():
    """Turns in the XZ plane, axis at the origin; the game does the turning."""
    s = Site("mill_sails", 111)
    r = s.r
    s.m.cyl((0, .10, 0), .24, .34, DARKOAK, 14, mat="wood", rot=(90, 0, 0), bevel=.03)
    for i in range(4):
        m = MB("sail")
        beam(m, (0, 0, 0), (0, 0, 4.1), .13, .11, OAK, up=Y, r=r)
        for k in range(8):
            z = .9 + k * .43
            beam(m, (-.10, .01, z), (.88, .03, z), .045, .04, PALEWOOD, up=Y, r=r, rings=1)
        beam(m, (.86, .03, .85), (.86, .03, 3.98), .05, .04, PALEWOOD, up=Y, r=r)
        for k in range(7):
            z0, z1 = .9 + k * .43, .9 + (k + 1) * .43
            for o, y in ((-1, -.028), (1, -.012)):
                quad(m, (.06, y, z0), (.84, y + .02, z0), (.84, y + .02 + .05 * (k % 2), z1), (.06, y, z1), "#fdf6e6" if k % 3 else "#a9cdf2", "toon", (0, o, 0))
        s.m.add(m, xf((0, 0, 0), (0, 45 + 90 * i, 0)))
    s.finish(ground=False)


def fiddle(col="#b8602c", k=1.0):
    m = MB("fiddle")
    pts = [(.0, -.20), (.10, -.18), (.125, -.10), (.075, -.01), (.10, .08), (.06, .15), (0, .16)]
    poly = [(x * k, z * k) for x, z in pts] + [(-x * k, z * k) for x, z in pts[-2:0:-1]]
    m.prism(poly, .055 * k, col, lambda x, y, d: (x, d, y), mat="wood", side=shade(col, .7))
    m.box((0, -.035 * k, .30 * k), (.030 * k, .022 * k, .34 * k), "#3a2620", bevel=.004)
    m.ball((0, -.035 * k, .48 * k), (.022 * k, .03 * k, .03 * k), "#3a2620", 8, 6)
    for x in (-.012, -.004, .004, .012):
        m.tube([(x * k, -.050 * k, -.13 * k), (x * k, -.050 * k, .44 * k)], [.0012, .0012], "#f6ecd0", 4)
    return m


def music():
    """One plays, one sings, and the cat next door has moved."""
    L, W, H = 6.2, 4.6, 2.6
    s, rf, M, F = start("music", 113, L, W, H, 3.3, door_col="#7a4a92", shut="#7fc8c0", box=("red", "white"), wall="#fbe9ee", timber="#6a4058", tiles=("#b8708a", "#c8849c", "#a45e7a", "#d69aae"), moss=.05, posts=(.6,), chim=(-.34, .6))
    r = s.r
    about(s, 1.5, W=W)
    for i, (x, c) in enumerate(((-2.75, "#b8602c"), (.10, "#8f4a28"))):
        s.put(fiddle(c, 1.25), (x, -W / 2 - .06, 1.75), tilt=(0, r.uniform(-6, 6)))
    d = MB("stage")                                # round, one step up, dreaded
    d.cyl((0, 0, 0), 1.35, .18, PALEWOOD, 26, mat="wood", bevel=.03)
    for i in range(9):
        x = lerp(-1.1, 1.1, i / 8)
        q = math.sqrt(max(0, 1.30 ** 2 - (abs(x) + .12) ** 2))
        beam(d, (x, -q, .175), (x, q, .175), .24, .03, PALEWOOD, r=r, rings=2)
    s.put(d, (4.6, -3.4, 0))
    for a in (-60, 0, 60, 120, 180):
        b = RAD(a)
        s.put(pot("#c8703f", .13, .19, plant=["red", "white"], r=r), (4.6 + math.cos(b) * 1.5, -3.4 + math.sin(b) * 1.5, 0))
    n = MB("stand")
    n.tube([(0, 0, .02), (0, 0, 1.05)], [.018, .014], IRON, 8)
    for i in range(3):
        a = TAU * i / 3
        n.tube([(0, 0, .18), (math.cos(a) * .24, math.sin(a) * .24, 0)], [.012, .012], IRON, 6)
    n.box((0, 0, 1.15), (.46, .02, .32), IRON, (-24, 0, 0), .004)
    n.box((0, -.018, 1.16), (.40, .006, .27), PAPER, (-24, 0, 0), .002, mat="toon_plain")
    s.put(n, (3.6, -4.2, 0), 150, solid=(.12, .12, 1))
    t = plank_table(s, (-4.3, -1.4), 90, 1.6, .66, .82, OAK)
    s.put(fiddle("#d9a05c"), t(-.2, 0, .04), 30, tilt=(-90, 0))
    for i in range(4):
        s.m.box(t(.35 + .08 * i, -.1 + .06 * i, .015), (.03, .26, .02), ("#e2bd86", "#8a5d3f")[i % 2], (0, 0, 12 * i), .003, mat="wood")
    s.hang("note", -2.9, -4.4, col="#6a4058")
    s.mark("stage", (4.6, -3.4, .18), 0)
    places(s, work=(-3.60, -1.4, -90), work_2=(3.0, -5.0, 160), yard=(-1.0, -4.1, 0), yard_2=(1.6, -4.6, 60))
    s.finish()


def library():
    """The reading room. Talking is allowed. Ottoline would only prefer not."""
    L, W, H = 6.6, 4.8, 2.7
    s, rf, M, F = start("library", 127, L, W, H, 2.6, door_x=-1.4, door_col="#6a4f92", shut="#6a4f92", box=("blue", "gold"), wall="#efe6f0", timber="#4f4458", tiles=("#6a5a8a", "#7a6a9a", "#5c4c7a"), moss=.18, posts=(.4,), chim=(.36, .7))
    r = s.r
    about(s, 1.6, W=W, col="#6d5a4a")
    c = MB("case")                                 # books that may come out when it is dry
    c.box((0, .12, .85), (1.7, .05, 1.7), DARKOAK, bevel=.01, mat="wood")
    for x in (-.85, .85):
        c.box((x, 0, .85), (.06, .32, 1.7), DARKOAK, bevel=.01, mat="wood")
    for k in range(5):
        z = .06 + k * .40
        c.box((0, 0, z), (1.7, .32, .05), DARKOAK, bevel=.008, mat="wood")
        x = -.78
        while k < 4 and x < .74:
            w, h = r.uniform(.035, .075), r.uniform(.22, .32)
            if r.random() > .10:
                c.box((x + w / 2, -.02, z + .03 + h / 2), (w * .94, .20, h), r.choice(("#8c3b3b", "#3f6a7a", "#c98f3c", "#5f7a4a", "#6a4f92", "#d9c79a", "#a85a6a")), (0, r.uniform(-3, 3), 0), .004)
            x += w
    rl = Roof(1.9, .55, 1.80, .28, .12, .18, .01, .1)
    a, tl = MB("a"), MB("b")
    shingles(a, tl, rl, ["#6a5a8a", "#7a6a9a"], r, step=.18, wide=.25, wood="#4f4458")
    c.add(a)
    c.add(tl)
    s.put(c, (4.6, -1.0, 0), -90, solid=(.9, .25, 2))
    p = MB("press")                                # Corvin's half: loud
    for x in (-.48, .48):
        beam(p, (x, 0, 0), (x, 0, 1.75), .15, .17, DARKOAK, r=r)
    for z in (.62, 1.70):
        beam(p, (-.62, 0, z), (.62, 0, z), .16, .20, DARKOAK, r=r)
    p.box((0, -.1, .74), (.72, 1.1, .08), "#8d8a96", bevel=.01)
    p.box((0, -.35, .79), (.56, .42, .012), PAPER, bevel=.002, mat="toon_plain")
    p.cyl((0, 0, .98), .055, .72, IRON, 10)
    p.box((0, 0, .96), (.56, .42, .10), "#6a5a5a", bevel=.012)
    beam(p, (0, 0, 1.36), (.75, -.35, 1.40), .05, .05, PALEWOOD, r=r)
    s.put(p, (-4.6, -1.5, 0), 90, solid=(.62, .6, 1.8))
    for i in range(5):
        s.m.box((-4.6 + r.uniform(-.03, .03), .1 + r.uniform(-.03, .03), .03 + .05 * i), (.5, .6, .05), PAPER if i % 2 else "#efe4c8", (0, 0, r.uniform(-6, 6)), .004, mat="toon_plain")
    line = [Vector((-3.4 - 1.9 * t, -3.3, 2.0 - .1 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 9)]
    for x in (-3.4, -5.3):
        post(s.m, x, -3.3, 0, 2.1, .09, OAK, r)
        s.wall(x, -3.3, .08, .08, 2)
    s.m.tube(line, [.006, .006], ROPE, 5, 8)
    for i in range(1, 8, 2):                       # tomorrow's paper, drying
        for o in (-1, 1):
            quad(s.m, line[i] + Vector((-.17, .004 * o, 0)), line[i] + Vector((.17, .004 * o, 0)), line[i] + Vector((.17, .004 * o, -.46)), line[i] + Vector((-.17, .004 * o, -.46)), PAPER, "toon_plain", (0, o, 0))
        for k in range(4):
            s.m.box(line[i] + Vector((0, -.012, -.08 - .09 * k)), (.24, .003, .03 if k == 0 else .012), "#4a4452", bevel=.0005, mat="toon_plain")
    s.hang("book", .3, -4.4, col="#4f4458")
    places(s, work=(3.95, -1.0, 90), work_2=(-3.75, -1.7, -90), yard=(-1.6, -4.2, 0), yard_2=(2.4, -4.4, -20))
    s.finish()


def clock_face(s, F, rad, hands=(300, 60)):
    m = MB("clock")
    m.cyl((0, -.02, 0), rad, .08, DARKOAK, 28, mat="wood", rot=(90, 0, 0), bevel=.02)
    m.cyl((0, -.10, 0), rad * .88, .012, "#fbf2da", 28, mat="toon_plain", rot=(90, 0, 0))
    for i in range(12):
        a = TAU * i / 12
        m.box((math.sin(a) * rad * .74, -.118, math.cos(a) * rad * .74), (rad * .05, .008, rad * (.16 if i % 3 == 0 else .09)), "#4a3a34", (0, math.degrees(a), 0), .002, mat="toon_plain")
    for a, l, w in ((hands[0], .44, .055), (hands[1], .64, .038)):
        a = RAD(a)
        beam(m, (0, -.125, 0), (math.sin(a) * rad * l, -.125, math.cos(a) * rad * l), rad * w * 2, .012, "#8c3550", up=Y, mat="toon_plain", r=s.r, rings=1, wob=0)
    m.ball((0, -.13, 0), (rad * .07,) * 3, "#e2b04a", 8, 6)
    s.m.add(m, F)


def tailor():
    """Needle and clock. One of them is early, the other is worth waiting for."""
    L, W, H = 6.0, 4.6, 2.6
    s, rf, M, F = start("tailor", 131, L, W, H, 3.0, door_col="#c0487a", shut="#6fc0b0", box=("red", "blue"), wall="#fdf2e0", timber="#5a3a4a", tiles=("#4f8a86", "#5f9a94", "#437a78"), moss=.08, posts=(.55,), chim=(.36, .6))
    r = s.r
    clock_face(s, F("L", 0, H + .35), .62)
    g = xf((-1.2, -W / 2 - .15, 0))
    pr = Roof(1.7, 1.5, 3.0, 1.2, .20, .22, .02, .16)       # a gable of its own for the biggest clock
    a, tl = MB("a"), MB("b")
    shingles(a, tl, pr, ["#4f8a86", "#5f9a94"], r, step=.24, wide=.28, wood="#5a3a4a")
    R90 = xf((-1.2, -W / 2 + .10, 0), (0, 0, 90))
    s.m.add(a, R90)
    s.t.add(tl, R90)
    s.m.box((-1.2, -W / 2 - .02, 2.92), (1.05, .9, .95), "#fdf2e0", bevel=.02, mat="wall")
    clock_face(s, xf((-1.2, -W / 2 - .50, 3.05)), .50, (120, 0))
    awning(s, (1.5, -W / 2 - .04, 2.35), 2.4, 1.1, .4, ("#c0487a", "#fdf2e0", "#6fc0b0", "#fdf2e0"), r)
    about(s, 1.5, W=W)
    d = MB("dummy")                                # Augustin. Never complains about a fitting
    d.tube([(0, 0, 0), (0, 0, .85)], [.03, .03], OAK, 8)
    for i in range(3):
        a = TAU * i / 3
        beam(d, (0, 0, .12), (math.cos(a) * .28, math.sin(a) * .28, .02), .05, .05, OAK, r=r, rings=1)
    d.lathe([(.10, .82), (.19, .90), (.15, 1.08), (.20, 1.30), (.17, 1.42), (.06, 1.48), (.055, 1.56), (.02, 1.58)], "#e2c8a0", 18)
    d.lathe([(.215, .72), (.205, .92), (.165, 1.08), (.215, 1.30), (.185, 1.43), (.075, 1.47)], "#c0487a", 18, cap0=False, cap1=False)
    for z in (.95, 1.08, 1.21, 1.34):
        d.ball((0, -.215 + .03 * (z < 1.2), z), (.014,) * 3, "#f2d27a", 7, 5)
    s.put(d, (3.7, -2.7, 0), 15, solid=(.2, .2, 1.6))
    for i, c in enumerate(("#c9503c", "#dba43c", "#3f7f74", "#6a4a86", "#5f8fc0")):
        s.m.cyl((-3.6, -1.7 + .02 * i, .13 + .20 * (i // 2) + .0 * i), .10, .9, c, 12, rot=(0, 90, 90)) if False else s.m.tube([(-3.95 + .22 * i, -2.6, .02), (-3.95 + .22 * i, -2.45, .95)], [.085, .085], c, 12)
    s.wall(-3.5, -2.55, .55, .15, .9)
    t = plank_table(s, (4.3, -.6), -90, 1.5, .62, .84, OAK)
    for i, (u, v) in enumerate(((-.45, 0), (0, .06), (.45, -.04))):
        k = MB("clocklet")
        k.box((0, 0, .11), (.17, .11, .22), ("#8a5d3f", "#a8683c", "#5f4031")[i], bevel=.012, mat="wood")
        k.cyl((0, -.056, .13), .062, .006, "#fbf2da", 14, mat="toon_plain", rot=(90, 0, 0))
        k.ball((0, 0, .245), (.022,) * 3, "#e2b04a", 8, 6)
        s.put(k, t(u, v), 90)
    s.hang("needle", -2.9, -4.4, col="#5a3a4a")
    places(s, work=(3.0, -3.4, 30), work_2=(3.62, -.6, 90), yard=(-.6, -4.2, 0), yard_2=(1.6, -4.6, 0))
    s.finish()


def tower():
    """Four floors, one telescope, three people who are never awake at the same time."""
    s = Site("tower", 137)
    r = s.r
    roundwall(s, [(2.35, 0), (2.30, .5), (2.05, 3.2), (2.0, 6.4), (2.35, 6.9), (2.35, 7.5)], "#e6e4f0", True)
    for i in range(22):
        a = TAU * i / 22
        s.m.box((math.cos(a) * 2.32, math.sin(a) * 2.32, 7.62), (.18, .30, .34), "#5d5a80", (0, 0, math.degrees(a)), .02)
    cone(s, 2.0, 7.5, 9.7, ("#3c4290", "#4a50a0", "#2f3478"), 0)
    for i, a in enumerate(range(0, 360, 45)):       # a few stars on the roof, for practice
        b = RAD(a + 20)
        q = lerp(1.7, .6, (i % 3) / 2.5)
        z = lerp(9.7, 7.5, q / 2.0) + .16
        s.m.ball((math.cos(b) * q, math.sin(b) * q, z), (.06, .06, .06), "#ffe28a", 7, 5, mat="lamp")
    s.m.ball((0, 0, 9.85), (.13, .13, .17), "#f2d27a", 10, 8)
    e = MB("eye")
    e.tube([(0, .3, -.2), (0, -1.1, .75)], [.20, .20], "#e2b04a", 14)
    e.tube([(0, -1.05, .72), (0, -1.35, .92)], [.25, .25], "#c98f2e", 14)
    e.cyl((0, -1.36, .93), .20, .01, "#bfe6ee", 14, rot=(55, 0, 0), mat="metal")
    s.put(e, (0, -1.8, 8.05))
    door(s.m, on_round(2.28, 0, .12), col="#3c4290", r=r)
    s.mark("door", (0, -3.0, .1))
    s.lamp(-.85, -2.15, 2.0, .26)
    for d, z in ((62, 1.6), (-68, 1.7), (180, 1.7), (0, 3.6), (120, 3.6), (-120, 3.6), (50, 5.4), (-60, 5.4)):
        window(s.m, on_round(2.17 if z < 2 else 2.02, d, z), .62, .82, col="#5d5a80", shutters="#3c4290" if z < 2 else None, box=("blue", "white") if z < 2 else None, r=r)
    s.put(ladder(5.2, r=r), (1.7, 2.4, 0), 200, tilt=(10, 0))
    t = plank_table(s, (3.6, -2.0), -60, 1.7, .85)
    m = MB("map")
    m.box((0, 0, .008), (1.2, .62, .006), "#efdfb4", bevel=.001, mat="toon_plain")
    m.box((-.2, .05, .013), (.34, .22, .003), "#7fc0c8", bevel=.001, mat="toon_plain")
    for i in range(12):
        m.ball((r.uniform(-.55, .55), r.uniform(-.27, .27), .014), (.022, .022, .006), "#6f9a4e", 6, 4)
    s.put(m, t(0, 0), -60)
    s.put(cup(), t(.65, .25))
    b = MB("brush")                                # Rook's
    b.tube([(0, 0, 0), (0, 0, 1.7)], [.018, .018], OAK, 6)
    for i in range(26):
        a, q = i * 2.4, (i % 3 - 1) * .5
        b.tube([(0, 0, 1.72), (math.cos(a) * .24, math.sin(a) * .24, 1.75 + .1 * q)], [.008, .003], "#2f2a34", 4)
    s.put(b, (-2.4, -1.9, 0), tilt=(-10, 8))
    s.put(bench(r, 1.9), (-3.0, -2.5, 0), -38, solid=(.95, .28, .6))
    a = RAD(-38)
    for i, k in ((0, -.46), (1, .46)):
        s.mark("seat" + "_2" * i, (-3.0 + k * math.cos(a) + .07 * math.sin(a), -2.5 + k * math.sin(a) - .07 * math.cos(a), .44), -38)
    s.hang("star", 1.6, -4.2, col="#5d5a80")
    places(s, work=(3.05, -2.95, 120), work_2=(-1.5, -3.6, 0), yard=(.3, -4.8, 0), yard_2=(-3.4, -4.4, 60))
    s.finish()


def farm():
    """Everything on it has a name, except the farm."""
    L, W, H = 8.0, 5.4, 2.7
    s, rf, M, F = start("farm", 139, L, W, H, 3.0, door_x=-1.6, door_col="#4a6fa0", shut="#f7ecd2", box=("red", "gold"), wall="#c86a50", timber="#f3e6cc", roof="thatch", posts=(.2, 2.2), chim=(-.36, .7), ox=.55, oy=.62)
    r = s.r
    about(s, 1.4, W=W)
    for x, y, a in ((4.9, -1.6, 20), (5.6, -.7, -15), (5.2, -1.2, 5)):      # hay
        b = MB("hay")
        z = .30 if a != 5 else .88
        b.box((0, 0, z), (1.05, .62, .58), "#e2bd5c", bevel=.05)
        for q in (-.26, .26):
            b.box((q, 0, z), (.03, .64, .60), "#a8783c", bevel=.005)
        for i in range(40):
            p = Vector((r.uniform(-.5, .5), r.choice((-.32, .32)), z + r.uniform(-.26, .28)))
            b.tube([p, p + Vector((r.uniform(-.09, .09), .06 * (1 if p.y > 0 else -1), r.uniform(-.06, .06)))], [.006, .002], "#f3dc95", 4)
        s.put(b, (x, y, 0), a, solid=(.55, .34, 1.2) if a != 5 else None)
    for i in range(5):                             # pumpkins that did not win anything
        p = Soft(.02, .02)
        k = r.uniform(.15, .24)
        p.egg((0, 0, k * .8), (k, k, k * .8), "#e2823c")
        q = MB("p")
        p.build(q, "toon")
        q.tube([(0, 0, k * 1.5), (.02, 0, k * 1.9)], [.022, .014], "#6f7a3c", 6)
        s.put(q, (-4.6 + .5 * (i % 3), -2.7 - .5 * (i // 3), 0))
    s.wall(-4.1, -2.9, .7, .45, .4)
    c = MB("scare")                                # Bernard
    beam(c, (0, 0, 0), (0, 0, 1.75), .08, .08, OAK, r=r)
    beam(c, (-.75, 0, 1.30), (.75, 0, 1.30), .07, .07, OAK, r=r)
    c.lathe([(.26, .72), (.22, 1.0), (.25, 1.34), (.08, 1.42)], "#5f8fc0", 14, cap0=False)
    for x in (-1, 1):
        c.tube([(x * .18, 0, 1.30), (x * .72, 0, 1.27)], [.10, .085], "#5f8fc0", 10)
        for i in range(6):
            c.tube([(x * .70, 0, 1.27), (x * .86, r.uniform(-.07, .07), 1.2 + r.uniform(-.08, .1))], [.008, .003], "#f3dc95", 4)
    c.ball((0, 0, 1.62), (.17, .16, .18), "#ecd6a8", 14, 10)
    for x in (-.06, .06):
        c.ball((x, -.150, 1.65), (.018, .01, .024), "#3a2c30", 7, 5)
    c.tube([(-.06, -.150, 1.56), (0, -.160, 1.54), (.06, -.150, 1.56)], [.006, .006], "#8c3b3b", 5, 6)
    c.lathe([(.32, 1.72), (.33, 1.74), (.18, 1.77), (.15, 1.95), (.02, 1.98)], "#d9a24a", 16)
    s.put(c, (-5.8, -3.6, 0), 24, solid=(.2, .2, 1.8))
    s.put(bed(r, 1.2, 2.2, ("gold", "red")), (-5.6, -.4, 0), solid=(.6, 1.1, .4))
    t = plank_table(s, (4.6, -4.2), 12, 1.6, .7)
    s.put(basket(r, .22, .18, fill=("#fbf2e2", "#f0dcc0", "#e6c8a0"), n=11), t(-.4, 0))
    s.put(basket(r, .22, .18, fill=("#c9503c", "#8fae4a")), t(.35, .05))
    o = MB("engine")                               # one of Wim's. Nobody knows. He is close to knowing
    o.add(wheel(.34, 6, OAK, r), xf((0, -.18, .75)))
    o.cyl((0, .15, .2), .17, .6, "#c98a3c", 14, mat="metal")
    o.tube([(0, .15, .8), (.2, .15, 1.1), (.42, 0, .95), (.40, -.2, .4)], [.035, .035, .03, .05], "#c98a3c", 9, 14, mat="metal")
    o.add(bell_("#e2b04a", 1.8), xf((-.25, .1, 1.15)))
    beam(o, (-.4, .1, 0), (-.25, .1, 1.3), .05, .05, OAK, r=r)
    for x in (-.35, .35):
        beam(o, (x, -.3, .2), (x, .4, .2), .08, .4, OAK, r=r)
    s.put(o, (2.9, -3.9, 0), -10, solid=(.5, .4, 1.2))
    places(s, work=(-4.6, -3.75, 180), work_2=(4.4, -3.55, 0), yard=(-1.3, -4.4, 0), yard_2=(.6, -4.9, 30), engine=(2.75, -4.75, 170), field=(-5.4, -4.9, 150), hay=(5.0, -2.5, 20))
    s.finish()


def frog(col="#6f9f4e", k=1.0):
    s = Soft(.012, .02)
    s.egg((0, .02, .055), (.07, .085, .055), col)
    s.egg((0, -.05, .080), (.062, .052, .042), col)
    for x in (-1, 1):
        s.egg((x * .036, -.055, .118), (.020, .020, .020), col)
        s.egg((x * .075, .045, .035), (.030, .050, .032), col)
        s.egg((x * .055, -.055, .015), (.018, .032, .013), col)
    m = MB("frog")
    s.build(m, "toon")
    for x in (-1, 1):
        m.ball((x * .038, -.072, .122), (.009, .006, .011), "#2f2a34", 6, 5)
    q = MB("f")
    q.add(m, xf((0, 0, 0), scale=k))
    return q


def pottery():
    """Bowls that wanted to be frogs, and bottles that caught some light."""
    L, W, H = 5.8, 4.4, 2.45
    s, rf, M, F = start("pottery", 149, L, W, H, 2.4, door_col="#d9793c", shut="#6fae6a", box=("gold", "red"), wall="#f6dcc0", tiles=("#6fa07a", "#7fb088", "#5f8f6a"), moss=.2, posts=(.5,), chim=(.36, .6))
    r = s.r
    about(s, 1.5, W=W)
    k = Soft(.05, .05)                             # the kiln, which has opinions
    k.egg((0, 0, .55), (.95, .95, 1.0), "#b86a48")
    k.slab((0, 0, -1.0), (2, 2, 1.0), None, op="-", k=.01, r=.002)
    k.slab((0, -.95, .28), (.30, .62, .30), None, op="-", k=.03, r=.12)

    def brick(P, N, C):
        a = np.arctan2(P[:, 1], P[:, 0])
        row = np.floor(P[:, 2] / .13)
        j = np.minimum(np.abs((P[:, 2] / .13) % 1 - .5), np.abs((a * 6 + row * .5) % 1 - .5) * 1.3)
        return blend(blend(C, "#8f4a34", .4 * ((row * 7 + np.floor(a * 6 + row * .5) * 3) % 5 < 2)), "#e2b896", .7 * (j > .44))
    k.paint.append(brick)
    q = MB("kiln")
    k.build(q, "toon")
    q.ball((0, -.45, .24), (.24, .14, .20), "#ffb24a", 10, 8, mat="lamp")
    q.lathe([(.20, 1.45), (.17, 2.1), (.21, 2.12), (.21, 2.2), (.12, 2.2)], "#a85a3c", 12, cap1=False)
    s.put(q, (4.6, -1.2, 0), -25, solid=(.95, .95, 1.6))
    s.mark("fire", (4.4, -1.8, .4))
    for i, z in enumerate((.42, .92, 1.42)):       # shelves on the left: hers on top, his where the sun gets at them
        beam(s.m, (-3.15, -1.9, z), (-3.15, 1.6, z), .36, .05, PALEWOOD, r=r)
        for j in range(8):
            y = -1.7 + j * .42
            if i == 1:
                m = MB("bottle")
                h, c = r.uniform(.20, .32), r.choice(("#7fd0d8", "#a9e0b0", "#f2b8a0", "#c8b4f0", "#f6e08a"))
                m.lathe([(.05, 0), (.062, .02), (.062, h * .55), (.020, h * .78), (.020, h), (.028, h + .01)], c, 12, mat="metal")
                s.put(m, (-3.15, y, z + .025))
            elif (i + j) % 3 == 0:
                s.put(frog(r.choice(("#6f9f4e", "#8fbf5a", "#c98a4c", "#5f9a8a"))), (-3.15, y, z + .025), -90 + r.uniform(-20, 20), 1.25)
            else:
                s.put(bowl(r, r.choice(("#c8703f", "#8fb0c8", "#e2c08a", "#7f9f66"))), (-3.15, y, z + .025), scale=r.uniform(.6, .85))
    for y in (-1.95, 1.65):
        beam(s.m, (-3.15, y, 0), (-3.15, y, 1.75), .34, .06, OAK, up=X, r=r)
    s.wall(-3.15, -.15, .20, 1.85, 1.6)
    w = MB("throw")
    w.cyl((0, 0, .1), .30, .08, STONE[2], 18, bevel=.02)
    w.cyl((0, 0, .15), .04, .50, OAK, 8, mat="wood")
    w.cyl((0, 0, .66), .20, .05, PALEWOOD, 18, mat="wood", bevel=.01)
    w.lathe([(.08, .71), (.13, .78), (.12, .92), (.14, .96), (.12, .96), (.10, .82)], "#b0745a", 16, cap1=False)
    s.put(w, (3.0, -3.7, 0), solid=(.3, .3, .9))
    s.put(stool(r), (3.0, -4.35, 0), solid=(.15, .15, .4))
    s.mark("wheel", (3.0, -4.35, .44), 180)
    for x, y, z in ((-1.95, -2.6, 0), (.35, -2.75, 0), (2.7, -2.6, .0)):
        s.put(frog("#7fae5a", 2.3), (x, y, z), r.uniform(-30, 30))
    s.hang("frog", -2.9, -4.3)
    places(s, work=(4.0, -2.75, 160), work_2=(-3.95, -.2, 90), yard=(-1.2, -4.0, 0), yard_2=(1.2, -4.3, 20))
    s.finish()


def joinery():
    """Eleven things that are nearly finished, and one boat."""
    L, W, H = 6.0, 4.6, 2.5
    s, rf, M, F = start("joinery", 151, L, W, H, 2.5, door_col="#e07a3c", shut="#e07a3c", box=("white", "red"), wall="#e8dcc0", tiles=("#8a7a5a", "#9a8a68", "#7a6a4c"), moss=.3, posts=(.5,), chim=(-.36, .6))
    r = s.r
    about(s, 1.5, W=W)
    b = MB("boat")                                 # keel, ribs, and more hope than planks
    n = 11
    rib = lambda x: (.86 * (1 - abs(x) ** 2.6), .16 + .34 * abs(x) ** 3)
    for i in range(n):
        x = lerp(-.86, .86, i / (n - 1))
        w, z0 = rib(x)
        arc = [Vector((x * 2.1, math.sin(t) * w, z0 + .78 * (1 - math.cos(t)) * (1.0 + .25 * abs(x)))) for t in np.linspace(-1.35, 1.35, 13)]
        b.tube(arc, [.030, .030], PALEWOOD, 6, 12, mat="wood")
    beam(b, (-1.9, 0, .20), (1.9, 0, .20), .10, .12, OAK, r=r)
    for x in (-1, 1):
        b.tube([(x * 1.85, 0, .22), (x * 2.12, 0, .55), (x * 2.2, 0, 1.25)], [.055, .05, .045], OAK, 7, 8, mat="wood")
    for k, (t0, t1) in enumerate(((.12, .40), (.42, .70), (.72, 1.0))):
        for sg in (-1, 1):
            if (k, sg) == (2, -1) or k == 1 and sg == -1:
                continue
            P = []
            for i in range(17):
                x = lerp(-.94, .94, i / 16)
                w, z0 = rib(x)
                P.append([Vector((x * 2.1, sg * math.sin(t) * (w + .03), z0 + .78 * (1 - math.cos(t)) * (1 + .25 * abs(x)) - .02)) for t in (t0 * 1.35, t1 * 1.35)])
            for p, q in zip(P, P[1:]):
                o = Vector((0, sg, -.3))
                quad(b, p[0], q[0], q[1], p[1], shade("#d9a868", 1 - .06 * k), "wood", o)
                quad(b, *[v - o * .02 for v in (p[0], q[0], q[1], p[1])], "#b8884e", "wood", -o)
    for x in (-1.1, 1.1):
        beam(b, (x, -.55, .10), (x, .55, .10), .16, .20, DARKOAK, r=r)
    s.put(b, (5.6, -2.4, 0), 78, solid=(2.1, .8, 1.3))
    t = plank_table(s, (-4.2, -1.5), 90, 1.8, .7, .84, OAK)
    beam(s.m, t(-.7, 0, .06), t(.8, .1, .06), .20, .05, PALEWOOD, r=r)
    d = MB("dragon")                               # Pim's. It pulls along
    q = Soft(.015, .02)
    q.limb([(-.30, 0, .22), (0, 0, .26), (.22, 0, .24), (.36, 0, .40)], [.05, .12, .09, .06], "#6fae5c")
    q.egg((.42, 0, .44), (.11, .075, .07), "#6fae5c")
    q.build(d, "toon")
    for i in range(5):
        x = -.24 + i * .13
        d.prism([(-.04, 0), (.04, 0), (0, .08)], .02, "#f2d27a", lambda a, c, e, x=x: (x + a, e, .33 + c + .02 * math.sin(i)))
    for x in (-.18, .18):
        for y in (-.13, .13):
            d.cyl((x, y - .02, .09), .09, .04, "#e07a3c", 14, rot=(-90, 0, 0), mat="wood")
    for y in (-.05, .05):
        d.ball((.46, y * 1.25, .48), (.016,) * 3, "#2f2a34", 6, 5)
    s.put(d, (.1, -4.4, 0), 200, 1.1)
    for i in range(6):
        beam(s.m, (-3.45 + .09 * i, .5, .02), (-3.35 + .05 * i, 1.9, 2.1 - .1 * i), .16, .04, shade(PALEWOOD, r.uniform(.85, 1.1)), up=X, r=r)
    s.put(woodpile(3, .6, r), (-2.2, 2.75, 0), solid=(.6, .3))
    for i in range(24):
        a = r.uniform(0, TAU)
        c = Vector((-4.0 + math.cos(a) * r.uniform(.2, 1.1), -2.7 + math.sin(a) * r.uniform(.1, .7), .02))
        s.m.tube([c, c + Vector((.04, .02, .03)), c + Vector((.07, -.01, .005))], [.014, .012, .006], "#f0d7a4", 4, 5)
    s.hang("saw", -2.8, -4.3)
    places(s, work=(-3.45, -1.5, -90), work_2=(4.2, -3.0, 80), yard=(-1.1, -4.4, 0), yard_2=(1.7, -4.4, 0), play=(.1, -5.3, 180))
    s.finish()


def skep(r=random):
    m = MB("skep")
    prof = [(.30, 0)]
    for k in range(9):
        z = .05 + k * .055
        q = .31 * math.sqrt(max(.02, 1 - (max(0, z - .10) / .46) ** 2))
        prof += [(q + .016, z), (q, z + .028)]
    m.lathe(prof + [(.02, .57)], "#e2b45c", 18)
    m.ball((0, -.30, .10), (.055, .03, .04), "#5a3a28", 8, 6)
    return m


def apiary():
    """Knock on the door, but tell the bees first."""
    L, W, H = 5.8, 4.4, 2.4
    s, rf, M, F = start("apiary", 157, L, W, H, 2.6, door_col="#f2c14e", shut="#d98f2c", box=("gold", "white"), wall="#fdf4d6", roof="thatch", straw="#ecc765", posts=(.5,), chim=(.34, .5), ox=.55, oy=.62)
    r = s.r
    about(s, 1.4, W=W)
    for i, (x, y) in enumerate(((-4.0, -3.0), (-4.9, -2.3), (-5.4, -1.2), (-5.5, 0), (-5.1, 1.2))):
        b = MB("stand")
        b.box((0, 0, .42), (.8, .7, .06), PALEWOOD, bevel=.01, mat="wood")
        for u in (-.32, .32):
            for v in (-.27, .27):
                beam(b, (u, v, .40), (u * 1.1, v * 1.1, 0), .06, .06, OAK, r=r, rings=1)
        b.add(skep(r), xf((0, 0, .45)))
        s.put(b, (x, y, 0), 40 + 12 * i, solid=(.42, .38, 1.0))
    for i, (x, y, k) in enumerate(((-3.7, 0, ("blue", "white")), (-3.7, -1.4, ("gold", "red")), (4.0, .9, ("red", "white")))):
        s.put(bed(r, 1.0, 1.2, k), (x, y, 0), solid=(.5, .6, .4))
    awning(s, (4.3, -1.0, 2.3), 2.4, 1.2, .4, ("#f2a8bc", "#fdf4e6"), r)        # Oona sells flowers and sneezes
    for x in (3.15, 5.45):
        post(s.m, x, -.95, 0, 2.35, .11, OAK, r)
        post(s.m, x, -2.15, 0, 1.95, .09, OAK, r)
        s.wall(x, -.95, .08, .08, 2)
        s.wall(x, -2.15, .08, .08, 2)
    for k, (y, h) in enumerate(((-1.35, .85), (-1.85, .48))):
        s.m.box((4.3, y, h / 2), (2.1, .46, h), shade(PALEWOOD, .95), bevel=.02, mat="wood")
        for i in range(6):
            s.put(pot(r.choice(("#c8703f", "#8fa0a8", "#e2c08a")), .13, .19, plant=[r.choice(("red", "gold", "blue", "white"))], r=r), (3.48 + i * .33, y, h), scale=r.uniform(.9, 1.15))
    s.wall(4.3, -1.6, 1.1, .48, .8)
    j = plank_table(s, (.0, -4.9), 0, 1.2, .55, .7)
    for i in range(5):
        s.put(jar("#f0a82e"), j(-.42 + i * .20, .05 * (i % 2)), scale=1.5)
    s.hang("bee", -2.6, -4.2)
    places(s, work=(-4.6, -3.7, 215), work_2=(4.3, -2.95, 180), yard=(-1.2, -4.2, 0), yard_2=(1.9, -4.6, 0), hives=(-4.55, -.6, -90))
    s.finish()


def hull():
    """The Patient Anna, bottom up, and drier than she ever was."""
    s = Site("hull", 163)
    r = s.r
    n, A = 24, 15
    half = lambda x: 2.35 * (1 - abs(x) ** 3.2) + .06
    high = lambda x: 3.25 - .55 * abs(x) ** 2.2
    P = []
    for i in range(n + 1):
        x = lerp(-1, 1, i / n)
        row = []
        for j in range(A + 1):
            t = lerp(-1, 1, j / A)
            row.append(Vector((x * 4.3, half(x) * math.copysign(abs(t) ** .62, t) * 1.0, high(x) * (1 - abs(t) ** 2.6))))
        P.append(row)
    paint = ("#3f6f8a", "#4a7d98", "#38657e")
    for i in range(n):
        for j in range(A):
            q = (P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1])
            c = sum(q, Vector()) / 4
            o = Vector((c.x * .15, c.y, c.z - .6))
            low = c.z < 1.15
            quad(s.m, *q, shade("#f3ead6" if low else paint[(j * 5) % 3], r.uniform(.94, 1.05)), "wood", o)
    for j in range(1, A):                          # where one plank lies on the next
        line = [P[i][j] + (P[i][j] - Vector((P[i][j].x, 0, .6))).normalized() * .012 for i in range(n + 1)]
        s.m.tube(line, [.020, .020], "#2f5266" if abs(j - A / 2) < A * .36 else "#c9b68f", 5, 40)
    keel = [Vector((x * 4.34, 0, high(x) + .10)) for x in np.linspace(-1, 1, 13)]
    for a, b in zip(keel, keel[1:]):
        beam(s.m, a, b, .16, .26, DARKOAK, r=r, rings=1)
    for x in (-1, 1):
        beam(s.m, (x * 4.34, 0, 0), (x * 4.42, 0, high(1) + .18), .16, .22, DARKOAK, up=X, r=r)
    s.wall(0, 0, 3.7, 1.95, 3.2)
    for i in range(7):
        for sg in (-1, 1):
            x0, x1 = lerp(-.9, .9, i / 7), lerp(-.9, .9, (i + 1) / 7)
            s.lid((x0 * 4.3, 0, high(x0)), (x1 * 4.3, 0, high(x1)), (x1 * 4.3, sg * half(x1), 1.2), (x0 * 4.3, sg * half(x0), 1.2))
    s.roofs.append([0, 0, 3.7, 1.9, 0, 3.2, 0])
    for sg, u in ((1, 0),):                        # a front door where the cabin windows were
        q = xf((-.9, -2.5, 0), (0, 0, 90))
        pr = Roof(1.5, 1.7, 2.35, .95, .22, .24, .02, .16)
        a, tl = MB("a"), MB("b")
        shingles(a, tl, pr, ["#c9503c", "#b84434"], r, step=.22, wide=.28)
        s.m.box((-.9, -2.35, 1.22), (1.55, 1.3, 2.44), "#f3ead6", bevel=.02, mat="wall")
        s.m.add(a, q)
        s.t.add(tl, q)
        s.wall(-.9, -2.35, .8, .68, 2.6)
    door(s.m, xf((-.9, -3.02, .10)), col="#c9503c", r=r)
    s.mark("door", (-.9, -3.75, .1))
    s.lamp(-1.75, -2.55, 1.95, .26)
    for x in (.75, 1.75, 2.7):                     # portholes
        y = -half(x / 4.3) * .985
        m = MB("port")
        m.lathe([(.24, 0), (.30, .03), (.30, .08), (.22, .09)], "#e2b04a", 18, cap0=False, cap1=False, mat="metal")
        m.cyl((0, 0, .02), .23, .02, "#ffd98a", 18, mat="lamp")
        s.m.add(m, xf((x, y, 1.25), (78, 0, (x - 1.2) * 9)))
    s.put(bench(r, 1.9), (1.9, -3.05, 0), 6, solid=(.95, .28, .6))
    s.mark("seat", (1.44, -3.16, .44), 6)
    s.mark("seat_2", (2.36, -3.07, .44), 6)
    for x in (4.6, 7.0):                           # Marit's line. She knows whose is whose
        post(s.m, x, -2.6, 0, 2.05, .10, OAK, r)
        s.wall(x, -2.6, .08, .08, 2)
    line = [Vector((lerp(4.6, 7.0, t), -2.6, 1.97 - .12 * math.sin(t * math.pi))) for t in np.linspace(0, 1, 11)]
    s.m.tube(line, [.007, .007], ROPE, 5, 10)
    for i, c in enumerate(("#fbf2e2", "#a9cdf2", "#f2b8a8")):
        hanging(s.m, line, .08 + .30 * i, .32 + .30 * i, r.uniform(.6, .9), c, r, None)
    w = MB("wash")
    w.add(barrel(r, OAK, "#dff2f6", h=.55, rad=.42))
    for i in range(16):
        a, q = i * 2.4, .30 * math.sqrt(i / 16)
        w.ball((math.cos(a) * q, math.sin(a) * q, .56), (r.uniform(.05, .10),) * 3, "#ffffff", 8, 6)
    s.put(w, (4.3, -4.0, 0), solid=(.45, .45, .7))
    k = MB("anchor")
    k.tube([(0, 0, 0), (0, 0, 1.15)], [.05, .04], IRON, 8)
    k.tube([(-.48, 0, .36), (-.30, 0, .08), (0, 0, -.02), (.30, 0, .08), (.48, 0, .36)], [.03, .05, .06, .05, .03], IRON, 8, 14)
    beam(k, (-.32, 0, .95), (.32, 0, .95), .07, .07, OAK, r=r)
    k.tube([(math.cos(a) * .10, 0, 1.25 + math.sin(a) * .10) for a in np.linspace(0, TAU, 13)], [.018, .018], IRON, 6, 20)
    s.put(k, (-3.4, -2.75, .02), 10, tilt=(-14, 6), solid=(.4, .2, 1))
    f = MB("rods")
    for i in range(3):
        f.tube([(.12 * i, 0, 0), (.16 * i - .1, .35, 2.6)], [.016, .005], ("#c79a68", "#8a5d3f", "#d9b87a")[i], 6)
    s.put(f, (-3.0, -2.15, 0))
    s.put(basket(r, .2, .3), (-2.5, -3.2, 0))
    m = MB("mast")                                 # so that the captain knows where the wind is
    beam(m, (0, 0, 0), (0, 0, 5.4), .13, .13, OAK, r=r, taper=.6)
    for i in range(6):
        z0, z1 = 5.25 - .11 * i, 5.25 - .11 * (i + 1)
        for o in (-1, 1):
            quad(m, (.06, .01 * o, z0), (.95, .01 * o + .06, z0 - .05), (.95, .01 * o + .06, z1 - .05), (.06, .01 * o, z1), "#a8343c" if i % 2 else "#fbf4e4", "toon", (0, o, 0))
    s.put(m, (-4.9, -3.3, 0), solid=(.12, .12, 3))
    s.hang("anchor", .7, -5.0)
    places(s, work=(4.3, -4.75, 180), work_2=(5.8, -3.3, 180), yard=(-1.4, -4.7, 0), yard_2=(2.4, -4.8, 0), deck=(-4.3, -4.2, 30))
    s.finish()


EMBLEMS = {   # shapes on a sign, as (points, colour); more on top as the list goes on
    "spoon": [([(-.02, -.15), (.02, -.15), (.02, .03), (.07, .07), (.07, .13), (0, .17), (-.07, .13), (-.07, .07), (-.02, .03)], "#8a5d3f")],
    "book": [([(-.18, -.09), (0, -.12), (.18, -.09), (.18, .11), (0, .08), (-.18, .11)], "#8c3b3b"), ([(-.15, -.06), (-.01, -.09), (-.01, .07), (-.15, .10)], "#fbf2da"), ([(.01, -.09), (.15, -.06), (.15, .10), (.01, .07)], "#fbf2da")],
    "letter": [([(-.18, -.11), (.18, -.11), (.18, .11), (-.18, .11)], "#fbf2da"), ([(-.18, .11), (0, -.02), (.18, .11)], "#d9c79a"), ([(-.03, -.04), (.03, -.04), (.03, .02), (-.03, .02)], "#c93f3a")],
    "wheat": [([(-.01, -.16), (.01, -.16), (.01, .1), (-.01, .1)], "#a8783c")] + [([(0, y), (sg * .09, y + .03), (sg * .08, y + .08), (0, y + .05)][::sg], "#e2b04a") for y in (-.08, -.01, .06) for sg in (1, -1)],
    "note": [([(.03, -.09), (.055, -.09), (.055, .15), (.03, .15)], "#4a2c50"), ([(-.08, -.14), (.03, -.14), (.055, -.09), (.03, -.05), (-.05, -.05), (-.09, -.09)], "#4a2c50"), ([(.055, .15), (.055, .08), (.13, .02), (.13, .08)], "#4a2c50")],
    "needle": [([(-.15, -.12), (.13, .10), (.10, .13), (-.16, -.11)], "#8d8a96"), ([(.02, -.13), (.14, -.13), (.14, -.02), (.02, -.02)], "#c0487a")],
    "star": [([(math.sin(TAU * i / 10) * (.16 if i % 2 == 0 else .065), math.cos(TAU * i / 10) * (.16 if i % 2 == 0 else .065)) for i in range(10)][::-1], "#e2b04a")],
    "frog": [([(-.13, -.10), (.13, -.10), (.15, 0), (.09, .06), (-.09, .06), (-.15, 0)], "#6f9f4e"), ([(-.10, .04), (-.03, .04), (-.03, .12), (-.10, .12)], "#8fbf5a"), ([(.03, .04), (.10, .04), (.10, .12), (.03, .12)], "#8fbf5a"), ([(-.08, -.05), (.08, -.05), (.05, -.07), (-.05, -.07)], "#3a4a2c")],
    "saw": [([(-.17, -.06), (.08, -.06), (.08, .05), (-.17, 0)], "#8d8a96"), ([(.08, -.08), (.17, -.08), (.17, .07), (.08, .07)], "#a8683c")],
    "bee": [([(-.12, -.05), (-.05, -.09), (.05, -.09), (.12, -.04), (.12, .02), (.05, .06), (-.05, .06), (-.12, .02)], "#f2c14e"), ([(-.05, -.09), (-.01, -.09), (-.01, .06), (-.05, .06)], "#4a3428"), ([(.04, -.09), (.08, -.07), (.08, .045), (.04, .06)], "#4a3428"), ([(-.03, .05), (.03, .05), (.08, .15), (.0, .16)], "#dff2f6")],
    "anchor": [([(-.015, -.13), (.015, -.13), (.015, .13), (-.015, .13)], "#4a4048"), ([(-.12, -.03), (-.09, -.09), (0, -.14), (.09, -.09), (.12, -.03), (.06, -.07), (0, -.09), (-.06, -.07)], "#4a4048"), ([(-.07, .07), (.07, .07), (.07, .095), (-.07, .095)], "#4a4048")],
}

def rowboat():
    """The finished one. It fits the lake exactly."""
    s = Site("rowboat", 167)
    n, A = 18, 10
    P = []
    for i in range(n + 1):
        x = lerp(-1, 1, i / n)
        w, z0 = .72 * (1 - abs(x) ** 2.8) + .02, .06 + .30 * abs(x) ** 3
        P.append([Vector((x * 1.9, math.sin(t) * w, z0 + .52 * (1 - math.cos(t)) * (1 + .3 * abs(x)))) for t in np.linspace(-1.35, 1.35, A + 1)])
    for i in range(n):
        for j in range(A):
            q = (P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1])
            c = sum(q, Vector()) / 4
            o = Vector((c.x * .1, c.y, c.z - .7))
            quad(s.m, *q, "#fbf4e4" if j in (0, 1, A - 2, A - 1) else "#4f8fa8", "wood", o)
            quad(s.m, *[v - o.normalized() * .03 for v in q], "#c99a5e", "wood", -o)
    for j in (0, A):
        s.m.tube([P[i][j] for i in range(n + 1)], [.035, .035], DARKOAK, 7, 30, mat="wood")
    for x in (-.7, .5):
        beam(s.m, (x, -.62, .36), (x, .62, .36), .26, .05, PALEWOOD, r=s.r)
    for y in (-1, 1):
        beam(s.m, (-.9, y * .25, .44), (1.5, y * .45, .52), .05, .05, OAK, r=s.r)
        s.m.box((-1.05, y * .24, .43), (.42, .15, .03), OAK, bevel=.01, mat="wood")
    s.wall(0, 0, 1.7, .6, .6)
    s.finish()


def cherry_bench():
    """What Hollis makes out of a very good plank. No nails."""
    s = Site("cherry_bench", 171)
    s.put(bench(s.r, 1.5, "#b5623c"), (0, 0, 0), solid=(.75, .28, .6))
    s.finish()


ALL = {f.__name__: f for f in (rowboat, cherry_bench, inn, school, post_house, mill, mill_sails, music, library, tailor, tower, farm, pottery, joinery, apiary, hull)}
