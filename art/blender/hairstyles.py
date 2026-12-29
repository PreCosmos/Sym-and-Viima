"""Portrait locks. All measurements are millimetres on the unscaled head.

The broad silhouette (plaits, ponytail, nape, etc.) is built by the costume's
hair routine. Here each fringe is drawn by its tips. Hair starts on the side
of the part nearest each tip, so the part stays open when seen from above.
"""
import math
from typing import NamedTuple

from hair import Hair, Vector


class Cut(NamedTuple):
    part: int               # x at the parting, positive towards their left
    tips: tuple             # (x, height) across the forehead
    temples: tuple          # length below centre on either side, flare at ends
    finish: str             # direction, section shape and texture
    tuft: tuple = ()        # optional loose crown lock (reach, lift)


CUTS = {
    # The first villagers already have sculpted silhouettes. Keep their distinct
    # contours, including Bel's level fringe, Sava's circlet and Kass's wide brim.
    "maya": Cut(-31, ((-88, 8), (-67, 38), (-42, 59), (1, 21), (33, 32), (65, 20), (89, -4)), (76, 128, -9), "wave"),
    "father": Cut(14, ((-91, 28), (-72, 47), (-33, 56), (82, 36)), (60, 53, -3), "brush"),
    "ilo": Cut(15, (), (48, 69, 24), "choppy"),
    "thea": Cut(40, ((-88, 13), (-64, 34), (-29, 42), (1, 55), (54, 59), (78, 35)), (74, 57, -5), "roll"),
    "doro": Cut(0, (), (117, 92, 12), "coil"),
    "kass": Cut(-10, (), (122, 64, 9), "flick"),
    "petra": Cut(-26, ((-87, 6), (-76, 31), (42, 47), (71, 34), (93, 1)), (66, 109, 16), "flick", (-36, 31)),
    "rhea": Cut(-8, (), (87, 151, -10), "wave"),
    "sava": Cut(0, ((-94, -21), (-75, 29), (-56, 49), (49, 54), (68, 34), (92, -15)), (146, 133, 2), "silk"),
    "nim": Cut(18, ((-94, -11), (-76, 24), (-46, 45), (-17, 16), (8, 41), (32, 24), (60, 38), (88, 0)), (68, 84, 34), "choppy", (57, 55)),
    "oru": Cut(42, ((-88, 22), (-61, 43), (-36, 49), (4, 56), (30, 63), (79, 45)), (75, 69, -8), "roll"),
    "bel": Cut(0, (), (135, 120, -4), "blunt"),
    "hask": Cut(0, (), (74, 83, -5), "beard"),

    # Upper Lane and Lower Green
    "odile": Cut(-12, ((-93, -23), (-75, 13), (-53, 38), (-33, 50), (22, 43), (56, 26), (82, 4), (95, -19)), (142, 111, -12), "wave"),
    "bram": Cut(-24, ((-83, 25), (-61, 48), (-19, 61), (19, 43), (44, 58), (69, 38), (90, 14)), (43, 62, 3), "brush", (49, 38)),
    "tamsin": Cut(28, ((-94, -10), (-80, 14), (-48, 39), (-24, 21), (7, 37), (25, 16), (52, 33), (84, 6)), (131, 76, 21), "choppy", (-57, 46)),
    "wren": Cut(47, ((-88, 19), (-58, 34), (-35, 29), (-3, 43), (22, 56), (61, 60), (85, 26)), (117, 46, -9), "silk"),
    "col": Cut(-42, ((-88, 22), (-71, 45), (33, 55), (71, 40), (91, 17)), (78, 72, -3), "brush"),
    "fenn": Cut(-16, ((-91, -8), (-72, 14), (-40, 35), (-25, 19), (7, 28), (32, 41), (46, 19), (74, 29), (94, -16)), (91, 64, 29), "choppy"),
    "agda": Cut(4, ((-91, -3), (-72, 26), (-40, 45), (-15, 57), (26, 53), (55, 39), (81, 18)), (92, 103, 1), "roll"),
    "garrick": Cut(23, ((-90, 14), (-66, 34), (-39, 43), (-19, 31), (49, 54), (74, 39), (92, 4)), (92, 77, -10), "brush", (-68, 42)),
    "lunet": Cut(-6, ((-90, -8), (-62, 22), (-48, 38), (-23, 27), (-2, 15), (22, 29), (51, 40), (71, 18), (90, -5)), (112, 141, 13), "flick", (37, 54)),
    "osk": Cut(-37, ((-78, 39), (-44, 51), (-11, 33), (16, 51), (49, 40), (78, 29)), (37, 48, 8), "choppy", (64, 60)),
    "mirren": Cut(-49, ((-89, 11), (-70, 32), (-32, 51), (-12, 39), (21, 20), (51, 29), (74, 12), (90, -22)), (133, 81, -7), "wave"),
    "tobin": Cut(39, ((-92, 3), (-63, 24), (-33, 20), (-17, 39), (16, 30), (52, 53), (79, 18)), (79, 47, 22), "flick", (-74, 39)),
    "oona": Cut(-20, ((-75, 31), (-55, 46), (5, 29), (22, 43), (66, 27)), (136, 121, 21), "coil"),
    "hollis": Cut(11, ((-85, 5), (-61, 36), (-37, 30), (-9, 47), (28, 54), (53, 36), (84, 19)), (73, 51, 2), "roll"),
    "saskia": Cut(-4, ((-88, 2), (-74, 27), (-54, 50), (63, 41), (80, 23), (94, -9)), (127, 95, 4), "flick"),
    "pim": Cut(18, ((-81, 20), (-59, 27), (-32, 34), (-8, 30), (12, 41), (33, 33), (58, 36), (83, 16)), (0, 0, 0), "blunt"),
    "sunniva": Cut(-36, ((-89, 9), (-63, 33), (-8, 52), (20, 33), (38, 40), (68, 22), (89, -1)), (80, 131, 10), "roll"),
    "anselm": Cut(31, ((-90, 13), (-73, 38), (-50, 56), (66, 60), (86, 33)), (116, 95, -11), "brush"),
    "linnea": Cut(8, ((-94, -15), (-76, 8), (-49, 28), (-21, 35), (14, 53), (47, 36), (72, 23), (93, -28)), (146, 121, 12), "wave"),
    "ottoline": Cut(-52, ((-88, 31), (-69, 53), (-14, 60), (23, 48), (56, 42), (83, 22)), (49, 86, -6), "roll"),
    "corvin": Cut(-48, ((-86, 21), (-61, 43), (-33, 55), (2, 41), (28, 21), (53, 31), (78, 10), (94, -13)), (87, 54, 10), "silk", (69, 34)),
    "juno": Cut(3, ((-95, -12), (-67, 15), (-44, 35), (-26, 22), (2, 41), (17, 15), (38, 34), (61, 22), (90, -7)), (83, 124, 26), "choppy"),
    "matthis": Cut(-21, ((-97, -25), (-84, -2), (-65, 29), (-51, 42), (2, 31), (28, 23), (59, 33), (82, 12), (96, -16)), (139, 103, -14), "silk"),
    "berit": Cut(20, ((-93, -10), (-76, 20), (-54, 30), (-27, 38), (2, 52), (37, 50), (63, 29), (88, 1)), (110, 75, 14), "wave"),
    "aldo": Cut(0, (), (45, 54, 14), "whisker"),
    "nessa": Cut(-32, ((-90, 5), (-60, 28), (-44, 41), (-8, 25), (17, 35), (49, 21), (73, 16), (88, -2)), (119, 89, -5), "silk", (48, 43)),
    "nico": Cut(53, ((-94, -20), (-81, 0), (-51, 20), (-27, 30), (-3, 17), (23, 32), (38, 50), (70, 35), (91, 4)), (86, 51, 17), "flick", (-83, 45)),
    "wim": Cut(0, (), (91, 82, 20), "whisker"),
    "fabian": Cut(29, ((-74, 32), (-45, 44), (-23, 27), (42, 54), (69, 37)), (69, 88, 9), "coil"),
    "edda": Cut(-16, ((-90, 6), (-71, 23), (-50, 29), (-29, 27), (-8, 31), (12, 28), (32, 31), (52, 29), (73, 20), (89, 2)), (96, 114, -15), "blunt"),
    "joss": Cut(7, ((-96, -18), (-68, 15), (-42, 39), (-13, 27), (14, 45), (45, 23), (69, 33), (91, 5)), (69, 93, 16), "flick"),
    "marit": Cut(-41, ((-90, 4), (-69, 30), (-50, 46), (-16, 44), (8, 29), (39, 32), (63, 18), (91, -15)), (79, 149, 9), "wave"),
    "calla": Cut(0, ((-94, -12), (-77, 12), (-55, 19), (-32, 23), (-10, 25), (10, 25), (32, 24), (55, 20), (76, 13), (93, -8)), (149, 143, -9), "blunt"),
    "idris": Cut(-13, ((-92, 2), (-73, 29), (-51, 41), (-31, 33), (16, 46), (37, 28), (60, 39), (80, 18), (95, -7)), (116, 135, 6), "loc"),
    "rook": Cut(32, ((-96, -14), (-79, 14), (-49, 29), (-24, 17), (2, 34), (29, 24), (49, 45), (70, 22), (94, -6)), (99, 72, 31), "choppy", (-72, 66)),
}


# half width, depth, taper, lateral bend, lift
SECTIONS = {
    "wave": (18, 9, 2.8, 11, 34),
    "roll": (20, 10, 3.4, -12, 39),
    "choppy": (15, 9, 2.1, 13, 36),
    "blunt": (15, 8, 5.2, 1, 30),
    "brush": (17, 9, 2.4, -9, 38),
    "silk": (19, 8, 3.0, 5, 33),
    "flick": (16, 8, 2.5, 15, 35),
    "loc": (10, 10, 8.0, 5, 31),
    "coil": (12, 10, 3.0, 16, 43),
}


def fringe(H, cut, covered, streak):
    width, depth, taper, bend, lift = SECTIONS[cut.finish]
    if covered:
        lift = 25
    face = lambda x, z, d: H.face(x * .001, z * .001, d * .001)
    for i, (x, z) in enumerate(cut.tips):
        side = 1 if x > cut.part else -1
        # A long sweep starts closer to the part than a straight-cut fringe.
        pull = .09 if cut.finish == "blunt" else .44
        root = x + (cut.part - x) * pull
        turn = side * bend * (.6 if i % 2 else 1)
        if cut.finish == "choppy" and i % 2:
            turn *= -1
        d = lift + (i % 3 - 1) * 3
        pts = [H.on(root * .66, 70, .010),
               face(root * .82, 110, d * .82),
               face(.58 * root + .42 * x - turn * .65, 75 + z * .15, d),
               face(.17 * root + .83 * x + turn * .42, 42 + z * .48, d * .95),
               face(x, z, 17)]
        if cut.finish == "coil":
            pts.insert(-1, face(x + side * 11, z + 9, d))
        tone = .45 if streak and i == 2 else None
        H.lock(pts, width * (.00091 if i % 2 else .00104), depth * .001,
               n=24, root=.51, taper=taper, twist=turn * 1.7, tone=tone)
        if i % 2 == 0 and cut.finish not in ("loc", "blunt"):
            # A lighter, independently curling edge to the broad stroke.
            end = face(x - side * 8, z + 8, 19)
            H.lock([pts[1], pts[2] + Vector((side * .005, -.008, .002)) * H.k,
                    pts[3] + Vector((side * .003, -.011, 0)) * H.k, end],
                   .004, .003, n=16, root=.4, taper=2.1, twist=-turn, tone=.13)


def temples(H, cut, glasses):
    left, right, flare = cut.temples
    for side, length in ((-1, left), (1, right)):
        if not length:
            continue
        def point(x, y, z):
            return H.o + Vector((side * x, y, z)) * (.001 * H.k)

        if cut.finish in ("beard", "whisker"):
            # Follow the cheek up into the ear without growing a new hairline.
            for j in range(3):
                a = 64 + 6 * j
                p = H.on(side * a, -6, .010)
                H.lock([H.on(side * a, 2, .002), p, point(120 + j * 3, -43 + j * 10, -length * .6),
                        point(109 + flare + 6 * j, -48 + 11 * j, -length + 9 * j)],
                       .009, .006, n=14, twist=side * 27, beard=True)
            continue
        width, depth, taper, bend, lift = SECTIONS[cut.finish]
        for j in range(2):
            a = (71 if glasses else 56) + j * 12
            start = [H.on(side * (a - 12), 44, .012), H.on(side * a, 21, .023),
                     H.on(side * (a + 3), 3, .027)]
            span = length * (1 if j == 0 else .69)
            radius = 121 + j * 10
            y = (-42 if glasses else -72) + 17 * j
            if cut.finish == "coil":
                for step in range(13):
                    u = step / 12
                    angle = u * math.tau * (1.1 + span * .004) + j
                    start.append(point(radius + flare * .65 + 14 * math.sin(angle),
                                       y - 12 * math.cos(angle), -u * span))
            else:
                wave = 9 if cut.finish == "wave" else 0
                start.extend([point(radius + wave, y, -span * .30),
                              point(radius - wave + flare * .16, y - wave, -span * .68),
                              point(radius - 6 + flare, y + 6, -span)])
            H.lock(start, min(width * .00068, .012) * (1 if j == 0 else .67), depth * .00076,
                   n=32 if cut.finish == "coil" else 20, root=.5, taper=taper, twist=side * (19 + bend))
            if j == 0 and length > 85 and cut.finish not in ("coil", "loc"):
                H.lock([start[1], start[2], point(radius - 5, y - 9, -span * .40),
                        point(radius - 14 + flare, y - 3, -span * .89)], .003, .002, n=14, tone=.10)


def portrait_hair(s):
    cut = CUTS.get(s.name)
    if cut is None:
        return
    d = s.sp.get("do", {})
    seed = sum((i + 1) * ord(c) for i, c in enumerate(s.name))
    H = Hair(s.hair, s.h, s.sp["hair"], s.sp["hair_tip"], seed=seed)
    if cut.tips:
        fringe(H, cut, d.get("hat") or d.get("hood"), d.get("streak") or s.name == "maya")
    temples(H, cut, d.get("glasses") or d.get("pencil") or s.name == "thea")
    if cut.tuft:
        reach, rise = cut.tuft
        root = H.on(cut.part * .8, 74, .012)
        for j in range(3):
            dx = reach * (1 - j * .19)
            dz = rise * (1 - j * .12)
            dy = j * 14 - 10
            H.lock([root + Vector((x, y, z)) * (.001 * H.k)
                    for x, y, z in ((0, 0, 0), (dx * .18, dy * .4, dz * .66),
                                    (dx * .60, dy, dz), (dx, dy * 1.6, dz * (.64 + j * .16)))],
                   .010 - j * .002, .005, n=16, root=.6, taper=2.1, twist=dx * .45)
