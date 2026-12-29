"""Portrait directions shared by the head sculptor and the expression painter.

The columns set eye spacing and height relative to the skull (mm), lid width,
almond taper, outer corner rise, brow arch, brow tail slope (mm), mouth half
width (mm), smile depth and the leading corner. The last colour is the inner
ring of the iris. The twins share green eyes and smile on opposite sides.
"""
from typing import NamedTuple


class Portrait(NamedTuple):
    spacing: float
    height: float
    width: float
    taper: float
    rise: float
    arch: float
    tail: float
    mouth: float
    smile: float
    lead: float
    ring: str


FACES = {
    "maya":     Portrait(-1.5,  1, .655, .75, .082, 1.27, -2, 27, .107, -.017, "#89d1d6"),
    "father":   Portrait( 1,    2, .624, .60, .013,  .28,  1, 33, .117,  .023, "#c79a47"),
    "ilo":      Portrait( 1.2, -1, .672, .16, .109,  .73,  2, 26, .215,  .057, "#60d6ef"),
    "thea":     Portrait(-1,    0, .650, .80,-.076, 1.43, -4, 27, .136, -.035, "#e29abb"),
    "doro":     Portrait( 1.4, -1, .658, .39, .142, 1.20,  2, 33, .214,  .036, "#ffd274"),
    "kass":     Portrait(-1,    3, .683, .96, .236,  .67,  6, 27, .075, -.067, "#76e0b0"),
    "petra":    Portrait(-1.6,  1, .647, .83, .195,  .64,  4, 30, .130,  .045, "#ef6740"),
    "rhea":     Portrait( .7,  -1, .684, .59, .168, 1.17,  1, 28, .179, -.023, "#c5e65a"),
    "sava":     Portrait( .6,   2, .679, .89, .159, 1.47,  0, 27, .096, -.024, "#b7abe9"),
    "nim":      Portrait( 1.5, -2, .663, .23, .171, 1.13,  2, 25, .228,  .044, "#f1f8a5"),
    "oru":      Portrait(-.5,   1, .658, .68,-.037,  .31, -3, 29, .094,  .030, "#ace7fa"),
    "bel":      Portrait( 1.1,  0, .677, .86, .214, 1.65,  2, 28, .162, -.058, "#ffb473"),
    "hask":     Portrait(-1.6,  0, .635, .52, .026,  .46,  0, 35, .162,  .019, "#ff893e"),
    # The inn, the school and the shops.
    "odile":    Portrait(-1,    1, .680, .89, .216, 1.57,  3, 31, .178, -.050, "#fbd267"),
    "bram":     Portrait( 1,    0, .650, .54,-.055,  .66, -4, 34, .194,  .032, "#74ded3"),
    "tamsin":   Portrait(-.8,  -1, .689, .46, .187, 1.09,  4, 29, .227,  .068, "#ff8142"),
    "wren":     Portrait(-2.2,  1, .635, .64, .090, 1.36, -2, 24, .117, -.025, "#c4abf8"),
    "col":      Portrait( 1,    3, .659, .93, .092,  .22,  1, 32, .055,  .022, "#c8bc61"),
    "fenn":     Portrait(-.4,  -1, .642, .37, .125,  .52,  2, 31, .188, -.056, "#72eac8"),
    "agda":     Portrait( 1.2, -1, .615, .61,-.070, 1.72, -3, 26, .146,  .021, "#82cbe0"),
    "garrick":  Portrait(-1.1,  0, .673, .94,-.103, 1.25, -5, 28, .034, -.029, "#e3c997"),
    "lunet":    Portrait( 1.4, -2, .664, .25, .070, 1.17, -1, 24, .179, -.025, "#8ddbf8"),
    "osk":      Portrait( 1,    1, .629, .39,-.029,  .67, -2, 35, .192,  .022, "#ffba62"),
    "mirren":   Portrait(-.1,   0, .671, .57, .126, 1.43, -1, 30, .170, -.028, "#f4ce81"),
    "tobin":    Portrait(-.9,  -1, .637, .29, .185,  .61,  4, 29, .226, -.074, "#dbe83c"),
    "oona":     Portrait( 1.1,  0, .657, .50, .155, 1.59,  1, 28, .208,  .029, "#ffbd83"),
    "hollis":   Portrait(-2,    2, .644, .84, .070,  .34,  2, 31, .092, -.031, "#b5d5a5"),
    "saskia":   Portrait(-.6,   2, .686, .96, .261,  .78,  5, 32, .145,  .047, "#7ed7ae"),
    "pim":      Portrait( 1.6, -2, .625, .13, .047,  .71, -1, 23, .225,  .042, "#c2ee83"),
    "sunniva":  Portrait( 1.2,  3, .661, .86, .185, 1.61,  3, 29, .087, -.047, "#68cbee"),
    "anselm":   Portrait(-1.5,  2, .663, .78,-.056,  .77, -4, 28, .121,  .014, "#eca467"),
    "linnea":   Portrait( .6,   0, .679, .67, .108, 1.33, -1, 27, .146, -.031, "#cff49a"),
    "ottoline": Portrait(-1.1,  2, .690, .95, .134, 1.86,  2, 26, .074,  .016, "#f4bca3"),
    "corvin":   Portrait(-1.8,  0, .666, .80,-.042,  .56, -3, 30, .093,  .060, "#f2af60"),
    "juno":     Portrait( .9,  -1, .657, .43, .204, 1.22,  3, 30, .210, -.070, "#ffe875"),
    "matthis":  Portrait( .4,   2, .660, .79,-.063,  .48, -3, 29, .130,  .030, "#abf6e5"),
    # Lower Green and the observatory.
    "berit":    Portrait(-1.3,  1, .652, .67, .129,  .83,  2, 33, .193,  .034, "#78d2ea"),
    "aldo":     Portrait( 1,    0, .612, .47,-.096, 1.13, -5, 35, .152, -.062, "#e5ba53"),
    "nessa":    Portrait(-.5,   0, .654, .81, .232, 1.25,  4, 28, .168,  .046, "#dbe96e"),
    "nico":     Portrait(-.5,   1, .654, .72, .069,  .74, -1, 29, .089, -.046, "#dbe96e"),
    "wim":      Portrait( 1.4, -1, .601, .49, .008, 1.50, -2, 27, .119,  .039, "#d5d69c"),
    "fabian":   Portrait(-.8,   2, .695, .91, .225, 1.59,  4, 29, .141, -.072, "#ff8146"),
    "edda":     Portrait(-1.5,  1, .643, .92, .112,  .93,  1, 25, .059,  .017, "#e8d381"),
    "joss":     Portrait( .4,   0, .652, .65,-.088,  .42, -4, 32, .101,  .051, "#9cd6b0"),
    "marit":    Portrait( 1.3, -1, .674, .47, .116, 1.38,  0, 32, .201, -.033, "#ffbf78"),
    "calla":    Portrait( .7,   1, .690, .83, .096, 1.68, -2, 26, .104,  .019, "#dfbafa"),
    "idris":    Portrait(-1.4,  0, .667, .53, .096,  .69,  1, 31, .167,  .055, "#e4d66f"),
    "rook":     Portrait( .7,  -1, .681, .74, .203,  .52,  5, 30, .182, -.079, "#ffc045"),
}
