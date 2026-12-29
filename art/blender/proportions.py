"""Individual contours laid over the cast's existing heights and builds.

The measurements are in the unscaled body's space. Changing a person's height
therefore carries their shoulders, elbows and knees along with it. These are
landmark displacements and local changes in fullness, not joint rotations.
"""
from typing import NamedTuple


class Contour(NamedTuple):
    span: int = 0        # each shoulder out, in mm
    rise: int = 0        # end of clavicle up, in mm
    roll: int = 0        # shoulder girdle forward, in mm
    ribs: int = 0        # percentages of local width, from here to hips
    waist: int = 0
    hips: int = 0
    knee: int = 0        # knee up, in mm. Hip and ankle stay put
    upper: int = 0       # percentages of radius at the belly of each muscle
    fore: int = 0
    calf: int = 0
    palm: int = 0        # percentage of breadth across the knuckles


#                                 shoulders          trunk          knee      limbs       palm
#                              span rise roll    rib waist hip            upper fore calf
CONTOURS = {
    # The village square
    "maya":     Contour(  8,  -5,   5,     1,  -3,   3,    13,    -3,   3,  -5,   -3),
    "father":   Contour(  8,  14,   8,     6,  -2,  -2,    -9,     5,  12,   2,    8),
    "ilo":      Contour( 10,   6,   1,     3,   5,  -1,     9,     3,  -3,   6,    2),
    "thea":     Contour(  4, -10,  14,     2,   4,   5,   -13,    -5,  -3,  -6,   -2),
    "doro":     Contour( 18,   2,   3,     6,   4,   3,    -5,     8,  12,   5,    7),
    "kass":     Contour( -5,  -9,  -6,    -2,  -5,   2,    22,    -5,  -3,  -1,   -4),
    "petra":    Contour( 20,  17,   5,     9,  -3,   1,     4,    11,  13,   8,   10),
    "rhea":     Contour( 13,  -6,   3,     5,   2,   8,    -8,     3,   6,   2,   -3),
    # The Invi. Their outer contours still have to read through the veil.
    "sava":     Contour(  4, -11,  -5,    -3,   3,   1,    19,    -4,  -6,  -3,   -6),
    "nim":      Contour(  6,   7,   3,     3,  -1,  -3,    15,     1,  -3,   8,    1),
    "oru":      Contour( -6, -13,  12,    -1,   6,   2,    -4,    -6,  -4,  -5,   -1),
    "bel":      Contour( 11,   5,  -6,     2,   2,   5,    11,     1,   3,   2,   -4),
    "hask":     Contour( -3,  13,   3,     4,   2,   4,   -19,     6,   3,   7,    7),
    # Inn, school, post office
    "odile":    Contour( 19,  12,  -8,     9,   1,   4,    -8,     4,   7,  -2,    2),
    "bram":     Contour( -6, -10,  12,     3,   5,   5,   -16,     8,   4,   6,    9),
    "tamsin":   Contour( 12,   8,   1,     3,   2,   1,    17,    -3,   2,   9,   -2),
    "wren":     Contour(  6, -11,   9,     2,   7,  -1,    -6,    -4,  -3,   1,   -4),
    "col":      Contour( 10,  15,  -9,     5,  -1,  -4,    -9,    -3,   6,  -7,    3),
    "fenn":     Contour(  4,   3,   5,     5,  -4,  -1,    24,    -4,   1,  14,   -1),
    "agda":     Contour( 12,  -9,  10,     2,   3,   6,   -12,    -3,   4,   2,    2),
    # The mill and the bee garden
    "garrick":  Contour( -9, -15,  15,    -3,   3,  -3,   -20,    -4,   8,  -3,    3),
    "lunet":    Contour(  8,  -4,   3,     1,   2,   2,    12,     3,   1,   4,   -3),
    "osk":      Contour( 12,   9,  14,     9,  -2,  -3,   -15,    11,   9,   9,    8),
    "mirren":   Contour(  9, -12,   5,     3,   6,   7,    -7,     8,   2,   5,    4),
    "tobin":    Contour( 14,  10,  -5,     7,   3,  -2,    -4,     5,   3,  10,    5),
    "oona":     Contour( 10,  -7,  -3,     2,  -1,   8,    10,     5,   3,   7,   -5),
    # The joinery and the boat
    "hollis":   Contour( -3,  -6,  11,     3,  -3,   1,     6,     6,  15,  -2,    9),
    "saskia":   Contour( 17,  13,  -5,     7,   4,   4,    -6,    11,  10,   8,    7),
    "pim":      Contour( 15,   1,  -3,     6,   5,   4,   -11,     9,   7,   6,    5),
    "sunniva":  Contour( 24,  17, -11,    10,   4,  -3,     2,     7,   8,   5,    2),
    # Music house, library and press
    "anselm":   Contour( -4,  -8,   9,    -2,   5,   4,    11,    -4,   3,  -6,   -5),
    "linnea":   Contour( 17,   5,  -9,     4,  -3,   3,    21,     4,  -1,  14,   -4),
    "ottoline": Contour(  9,   3,  -4,     1,   7,   3,    14,    -2,  -4,  -2,   -2),
    "corvin":   Contour( -5, -12,  13,    -2,  -1,  -4,   -17,    -5,   8,   4,    3),
    # The pottery and the farm
    "juno":     Contour( 23,   7,   8,     9,   5,   6,    -9,     8,  14,   3,    9),
    "matthis":  Contour(  6, -14,  15,     6,   1,  -1,    14,     5,   9,  -5,   -2),
    "berit":    Contour( 19,  11,   3,     9,   7,   5,   -12,     9,  10,  11,    8),
    "aldo":     Contour( -5,   2,  -8,     1,   3,   8,   -19,     4,   7,   8,    5),
    "nessa":    Contour( 18,  10,  -5,     6,   1,   2,    12,     6,   5,  12,    1),
    "nico":     Contour(  3,  -9,   7,     2,   4,   3,    -2,     1,  -1,   3,   -2),
    "wim":      Contour( -4, -14,  16,    -3,   7,   3,   -11,    -6,  -2,  -4,    4),
    # Needle, clock, the hull and the star tower
    "fabian":   Contour( 15,  16, -10,     7,  -4,  -2,    20,     2,  -3,   3,   -5),
    "edda":     Contour(  8,   3,   4,     1,   2,  -2,    -8,    -4,   3,  -4,   -2),
    "joss":     Contour(  9, -13,  10,     4,   6,   5,    -7,     5,   6,   5,    6),
    "marit":    Contour( 18,   6,   2,     6,   4,   2,    13,     6,  12,   4,    5),
    "calla":    Contour( 12,  -9,   6,     4,   2,   3,     7,    -4,  -1,  -3,   -5),
    "idris":    Contour(  9,  -4,   3,     6,  -1,   2,    15,     2,   5,  10,    1),
    "rook":     Contour( 12,  11,   8,     8,  -5,  -2,    -9,    13,  14,   9,    6),
}
