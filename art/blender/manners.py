"""How everybody in the valley moves. anims.py knows how a body bends; this file knows who it belongs to.

Nobody shares a walk, a way of standing, or a shrug. For each person there is
  post    how they carry themselves: added to everything they do on their feet
  legs    how they stand                       (LEGS)
  stand   what they do with their hands while nothing happens: three habits, the first most often (HANDS)
  walk    see walk() in anims.py               run  see run()
  tempo   how long a gesture takes them, against other people
  left    they do with the left hand what others do with the right
  talk    three ways of saying something, each a string of hand shapes (SHAPES)
  own     which version of each gesture is theirs (GESTURES below: "shrug" can be big, small, one, hm ...)
  fid     what they do when they are bored     (FIDGETS)
  life    for the game: how soft they are, how deep they breathe, how much their weight swings
"""
import random

from anims import PINCH, POINT, P, ankle, flip, grab, other, step
from lib import *

# ------------------------------------------------------------------- standing
LEGS = {
    "loose": dict(loc=(-.020, .004, -.010), Hips=(0, 3, 5), Step_L=step(.128, -.050, 0, 13, 0, (.28, -1, 0)), Step_R=step(.080, .016, 0, 3)),
    "even": dict(loc=(0, 0, -.008), Hips=(0, 0, 0), Step_L=step(.082, -.010, 0, 6), Step_R=step(.082, .010, 0, 6)),
    "close": dict(loc=(0, 0, -.006), Hips=(0, 0, 2), Step_L=step(.052, -.006, 0, 5), Step_R=step(.052, .012, 0, 7)),
    "planted": dict(loc=(0, 0, -.026), Hips=(0, 0, 0), Step_L=step(.165, -.020, 0, 17, 0, (.35, -1, 0)), Step_R=step(.165, .020, 0, 17, 0, (.35, -1, 0))),
    "jaunty": dict(loc=(-.046, .010, -.016), Hips=(-2, 6, 9), Step_L=step(.165, -.150, 0, 26, 0, (.40, -1, 0)), Step_R=step(.062, .030, 0, 8)),
    "toe": dict(loc=(-.034, .006, -.012), Hips=(0, 4.5, 8), Step_L=step(.060, -.115, .0, 9, 34, (-.05, -1, 0)), Step_R=step(.064, .020, 0, 10)),
    "pigeon": dict(loc=(0, .004, -.012), Hips=(1, 0, 0), Step_L=step(.078, -.010, 0, -9, 0, (-.05, -1, 0)), Step_R=step(.078, .004, 0, -12, 0, (-.08, -1, 0))),
    "tips": dict(loc=(0, -.012, .030), Hips=(1, 0, 3), Step_L=step(.060, -.030, 0, 4, 32), Step_R=step(.060, .030, 0, 8, 32)),
    "third": dict(loc=(-.010, 0, -.006), Hips=(0, 1, 9), Step_L=step(.050, -.070, 0, 24), Step_R=step(.058, .035, 0, 30)),
    "stride": dict(loc=(0, .020, -.022), Hips=(0, 0, 10), Step_L=step(.100, -.150, 0, 8), Step_R=step(.110, .120, 0, 24, 0, (.35, -1, 0))),
}


def _g(x, y, z, elbow, fingers, palm, at="Chest"):
    return grab(x, y, z, at, elbow, fingers=fingers, palm=palm)


BEHIND = dict(Grab_L=_g(.035, .175, -.215, (1, .6, .1), (-.75, .05, -.62), (0, 1, 0)), Curl_L=.35, Grab_R=_g(.020, .195, -.200, (1, .6, .1), (-.75, .05, -.62), (0, 1, 0)), Curl_R=.35)
HIP = _g(.172, -.055, -.155, (1, .35, .05), (-.35, -.70, -.55), (-1, .1, 0))
UNDER = _g(-.075, -.190, .010, (1, .1, -.7), (-.95, 0, .10), (0, .55, .8))
HEART = _g(.022, -.134, .046, (1, .1, -.8), (-.80, .06, .58), (.08, 1, -.05))
HANG = dict(UpperArm=(1, 12, 0), LowerArm=(-19, 0, 0), Curl=.20)
HANDS = {
    "hang": HANG,
    "heavy": dict(UpperArm=(-2, 2, 0), LowerArm=(-26, 0, 0), Curl=.42),                         # arms that have lifted things all their life
    "easy": dict(UpperArm_L=(5, -11, 0), LowerArm_L=(-17, 0, 3), Curl_L=.24, UpperArm_R=(1, -9, 0), LowerArm_R=(-12, 0, -2), Curl_R=.20),
    "strap": dict(Grab_L=_g(.092, -.158, .028, (.8, .25, -.9), (-.72, .10, .68), (.1, 1, .1)), Curl_L=.72, UpperArm_R=(5, -14, 0), LowerArm_R=(-15, 0, 4)),
    "soft": dict(Grab_L=_g(.030, -.170, -.215, (1, .55, -.1), (-.72, -.10, -.66), (-.2, .9, -.3)), Curl_L=.22, Grab_R=_g(.026, -.194, -.222, (1, .55, -.1), (-.72, -.06, -.66), (-.2, .9, -.3)), Curl_R=.25),
    "clasp": dict(Grab_L=_g(.034, -.176, -.196, (1, .45, -.35), (-.93, -.18, -.32), (-.10, .90, .42)), Curl_L=.52, Grab_R=_g(.030, -.208, -.186, (1, .45, -.35), (-.93, .10, -.34), (-.10, .94, -.30)), Curl_R=.58),
    "proud": dict(Grab=HIP, Curl=.30),
    "one_hip": dict(Grab_L=HIP, Curl_L=.30, UpperArm_R=(3, -9, 0), LowerArm_R=(-16, 0, 0), Curl_R=.22),
    "fold": dict(Grab_L=_g(-.040, -.222, .030, (1, -.15, -.50), (-.80, .58, .10), (.55, .82, 0)), Curl_L=.62, Grab_R=_g(-.026, -.158, -.004, (1, -.05, -.60), (-.88, .44, .16), (.38, .92, .1)), Curl_R=.42),
    "behind": BEHIND,
    "belt": dict(Grab=_g(.150, -.112, -.188, (1, .55, .05), (-.62, -.22, -.74), (-.40, .90, .1)), Curl=.42),
    "pocket": dict(Grab_L=_g(.158, -.050, -.262, (.8, .9, -.2), (-.10, -.42, -.88), (-.88, .4, 0)), Curl_L=.55, UpperArm_R=(4, -11, 0), LowerArm_R=(-14, 0, 0), Curl_R=.22),
    "pockets": dict(Grab=_g(.158, -.050, -.262, (.8, .9, -.2), (-.10, -.42, -.88), (-.88, .4, 0)), Curl=.55),
    "sleeves": dict(Grab_L=_g(-.052, -.238, -.080, (1, .2, -.45), (-.98, .12, .05), (.05, 1, -.1)), Curl_L=.20, Grab_R=_g(-.044, -.200, -.104, (1, .25, -.45), (-.98, .12, .05), (.05, 1, -.1)), Curl_R=.20),
    "shawl": dict(Grab_R=_g(.012, -.168, .040, (1, .1, -.9), (-.62, .10, .75), (-.2, 1, 0)), Curl_R=.80, Grab_L=_g(-.030, -.205, -.120, (1, .25, -.5), (-.95, .05, .05), (0, 1, .1)), Curl_L=.30),
    "elbow": dict(Grab_L=_g(-.132, -.150, -.110, (1, .2, -.4), (-.92, .30, -.1), (.1, 1, 0)), Curl_L=.45, UpperArm_R=(-4, -10, 0), LowerArm_R=(-20, 0, 4), Curl_R=.2),
    "apron": dict(Grab_L=_g(.052, -.198, -.232, (1, .5, -.2), (-.55, -.35, -.75), (-.25, .95, -.2)), Curl_L=.55, Grab_R=_g(.044, -.214, -.216, (1, .5, -.2), (-.62, -.30, -.70), (-.25, .95, -.2)), Curl_R=.55),
    "belly": dict(Grab_L=_g(.060, -.205, -.165, (1, .5, -.15), (-.92, .05, -.18), (-.12, 1, 0)), Curl_L=.22, Grab_R=_g(.048, -.216, -.118, (1, .5, -.15), (-.92, .05, .08), (-.12, 1, 0)), Curl_R=.22),
    "skirt": dict(Grab=_g(.205, -.075, -.285, (.75, .8, -.2), (-.05, -.25, -.96), (-1, 0, 0)), Curl=.80),
    "back": dict(Grab=_g(.112, .108, -.175, (1, .55, .15), (-.55, .35, -.55), (-.3, -.95, 0)), Curl=.18),
    "one_back": dict(Grab_L=_g(.092, .120, -.180, (1, .55, .15), (-.60, .30, -.50), (-.3, -.95, 0)), Curl_L=.18, UpperArm_R=(-5, 2, 0), LowerArm_R=(-28, 0, 0), Curl_R=.3),
    "wrist": dict(Grab_L=_g(.026, -.190, -.170, (1, .45, -.3), (-.90, -.10, -.40), (-.1, .95, .2)), Curl_L=.60, Grab_R=_g(-.018, -.176, -.150, (1, .35, -.3), (-.80, -.05, -.58), (0, 1, -.2)), Curl_R=.35),
    "braid": dict(Grab_R=_g(.080, -.205, -.010, (.9, .3, -.9), (-.45, -.25, .85), (-.80, .55, -.1)), Curl_R=.62, Grab_L=_g(-.072, -.220, -.065, (1, .15, -.6), (-.85, -.05, .50), (-.10, 1, .1)), Curl_L=.55),
    "wings": dict(UpperArm=(8, -14, 0), LowerArm=(-22, 0, 0), Hand=(-30, 0, 62), Curl=.05),            # held away, as if the air were water
    "chest": dict(Grab_R=HEART, Curl_R=.14, UpperArm_L=(1, 12, 0), LowerArm_L=(-22, 0, 0)),
    "present": dict(Grab_R=_g(.125, -.225, -.060, (.8, .6, -.6), (.10, -.95, .15), (-.1, .05, 1)), Curl_R=.12, Grab_L=_g(.034, -.176, -.170, (1, .45, -.35), (-.93, -.15, -.10), (-.10, .95, .2)), Curl_L=.35),
}
TRUNK0 = {"Hips": (0, 0, 0), "Spine": (0, 0, 0), "Chest": (0, 0, 0), "Neck": (0, 0, 0), "Head": (0, 0, 0), "loc": (0, 0, 0)}


def plus(*ds):
    """Poses on top of one another: angles of the trunk add up, limbs are replaced."""
    out = {}
    for d in ds:
        for b, r in d.items():
            if b in TRUNK0 or b == "Lift":
                a = out.get(b, (0, 0, 0))
                out[b] = tuple(x + y for x, y in zip(a, r))
            else:
                out[b] = r
    return out


def limbs(d):
    """Angles of arms are written once for both sides, so the right one has to be turned round."""
    out = {}
    for b, r in d.items():
        if b in ("UpperArm", "LowerArm", "Hand"):
            out[b + "_L"], out[b + "_R"] = r, other(b, r)
        elif b in ("Grab", "Step", "Curl"):
            out[b + "_L"] = out[b + "_R"] = r
        else:
            out[b] = r
    return out


# ------------------------------------------------------------------- talking
O = lambda x, y, z, f=(-.15, -.95, .1), p=(-.2, 0, 1): _g(x, y, z, (.8, .6, -.7), f, p)
SHAPES = {
    "rest": {},
    "open": dict(Grab_R=O(.17, -.29, .02), Curl_R=.10, Chest=(1, 0, 3)),
    "low": dict(Grab_R=O(.15, -.24, -.10), Curl_R=.16, Head=(2, 2, 0)),
    "chop": dict(Grab_R=O(.10, -.32, -.02, (-.05, -.98, .15), (-1, 0, 0)), Curl_R=.04, Head=(5, 0, 0), Chest=(3, 0, 0)),
    "lifted": dict(Grab_R=O(.12, -.27, .12, (-.05, -.80, .60), (-1, 0, 0)), Curl_R=.04, Head=(-2, 0, 0)),
    "pinch": dict(Grab_R=O(.09, -.29, .11, (-.25, -.60, .75), (-.55, -.75, .2)), Curl_R=PINCH, Head=(3, 3, 0)),
    "heart": dict(Grab_R=HEART, Curl_R=.14, Head=(2, 4, 0)),
    "wide": dict(Grab=O(.27, -.22, .03, (.42, -.86, .20), (-.1, -.1, 1)), Curl=.06, Chest=(-3, 0, 0), Head=(-3, 0, 0)),
    "huge": dict(Grab=O(.34, -.12, .20, (.60, -.45, .65), (-.2, -.8, .5)), Curl=.02, Chest=(-6, 0, 0), Head=(-7, 0, 0)),
    "ball": dict(Grab=O(.115, -.285, .04, (-.12, -.90, .35), (-1, 0, .2)), Curl=.16, Head=(4, 0, 0)),
    "count": dict(Grab_L=O(.055, -.255, -.020, (-.55, -.80, .1), (-.1, .1, 1)), Curl_L=.12, Grab_R=O(.020, -.285, .045, (-.60, -.45, -.62), (-.2, .4, -1)), Curl_R=(.10, .80, .88, .90, .6), Head=(9, 0, 4)),
    "finger": dict(Grab_R=O(.125, -.235, .175, (-.12, -.22, 1), (-.2, -1, 0)), Curl_R=POINT, Head=(0, -4, 3)),
    "away": dict(Grab_R=O(.27, -.24, .10, (.50, -.62, .58), (.1, -1, .1)), Curl_R=.08, Head=(-2, 0, -9), Chest=(0, 0, -5)),
    "hip": dict(Grab_L=HIP, Curl_L=.30, Grab_R=O(.16, -.28, .0), Curl_R=.10),
    "hips": dict(Grab=HIP, Curl=.30, Chest=(-3, 0, 0)),
    "yes": dict(Head=(8, 0, 0)),
    "side": dict(Head=(1, 8, 5), Chest=(0, 2, 0)),
    "lean": dict(Spine=(6, 0, 0), Chest=(5, 0, 0), Head=(-6, 0, 0), Grab_R=O(.10, -.30, -.04), Curl_R=.14),
    "back": dict(Spine=(-3, 0, 0), Chest=(-5, 0, 0), Head=(3, 0, 0)),
    "clasped": HANDS["clasp"], "folded": HANDS["fold"], "belly": HANDS["belly"], "apron": HANDS["apron"], "behind": BEHIND, "sleeved": HANDS["sleeves"],
    "shawl": HANDS["shawl"], "present": dict(HANDS["present"], Head=(1, 4, 0)), "pocket": HANDS["pocket"],
    "pat": dict(Grab_R=O(.14, -.31, .02, (-.05, -.98, .0), (0, 0, -1)), Curl_R=.10, Head=(3, 0, 0)),
    "up": dict(Grab_R=O(.16, -.17, .30, (.10, -.25, .96), (-.7, -.6, 0)), Curl_R=.12, Head=(-10, 3, 0), Chest=(-4, 0, 0)),
}

# ------------------------------------------------------------------ gestures
HD = lambda x, y, z, f, p, e=(.75, -.1, -1): _g(x, y, z, e, f, p, "Head")
CHIN = HD(.055, -.128, -.168, (-.72, .10, .66), (-.30, .80, .45), (.7, -.1, -1))
CHIN2 = HD(.050, -.136, -.196, (-.74, .06, .62), (-.30, .80, .45), (.7, -.1, -1))
LIPS = HD(.052, -.140, -.142, (-.62, .16, .76), (-.45, .82, .30), (.8, -.1, -1))
LIPS2 = HD(.050, -.142, -.134, (-.62, .16, .76), (-.45, .82, .30), (.8, -.1, -1))
BROW = HD(.055, -.165, .060, (-.78, .12, .55), (0, .35, -1), (1, -.1, -.6))
MOUTH = HD(.046, -.150, -.128, (-.72, .14, .68), (-.25, .95, .20), (.8, -.1, -1))
SKULL = HD(.085, .030, .090, (-.60, .35, .70), (-.80, .1, -.5), (1, .3, -.2))
NAPE = HD(.050, .135, -.060, (-.90, .15, -.2), (0, -1, .1), (1, -.2, .3))
TOP = dict(Grab=_g(.09, -.02, .56, (1, .1, -.1), (-.3, .1, 1), (0, -.6, .6)), Curl=.35)
HIGH = _g(.27, -.12, .40, (1, .2, -.7), (.30, -.1, .95), (0, -1, 0))
HIGH2 = _g(.17, -.14, .42, (1, .2, -.7), (-.28, -.1, .95), (0, -1, 0))
LOWWAVE = _g(.175, -.200, .100, (.8, .6, -1), (.18, -.25, .95), (-.1, -1, 0))
LOWWAVE2 = _g(.150, -.205, .105, (.8, .6, -1), (-.22, -.25, .92), (-.1, -1, 0))
FISTS = _g(.115, -.215, .080, (.9, .5, -.8), (-.1, -.35, .93), (-.9, .3, 0))
HUGE = _g(.36, -.06, .36, (.8, .4, -.5), (.62, -.15, .78), (-.1, -.9, .4))
CROSS = dict(Grab_L=_g(-.052, -.178, .050, (1, -.05, -.75), (-.72, .52, .46), (.45, .88, 0)), Grab_R=_g(-.044, -.214, .016, (1, -.05, -.75), (-.72, .52, .46), (.45, .88, 0)), Curl=.42)
PALMS = _g(.024, -.205, .030, (1, .2, -.8), (-.08, -.25, .96), (-1, 0, 0))


def gestures(up, F):
    """name -> version -> keys. `up` is this person at ease, with changes on top."""
    H = lambda metres: F.drop(metres * F.k)
    s2 = lambda *pairs: [(t, up(**k)) for t, k in pairs]
    rep = lambda a, b, times, t0, dt: [(t0 + dt * i, up(**(a if i % 2 == 0 else b))) for i in range(times)]
    both = lambda x, y, z, f, p: O(x, y, z, f, p)
    curtsy = dict(Step_L=step(.062, -.050, 0, 14, 0, (.30, -1, 0)), Step_R=step(-.030, .170, 0, 6, 44, (.55, -1, 0)), loc=(.006, .020, -.120))
    hop = lambda z, heel=36: dict(Step=step(.09, 0, max(0, z - .045), 5, heel), loc=(0, 0, z))
    return {
        "shrug": {
            "big": s2((0, {}), (9, dict(Grab=both(.300, -.175, .035, (.62, -.70, .35), (.05, -.1, 1)), Curl=.05, Lift=(13, 0, 0), Chest=(-4, 0, 0), Head=(5, 11, 0), loc=(-.02, 0, .006))),
                      (26, dict(Grab=both(.292, -.180, .025, (.62, -.70, .32), (.05, -.1, 1)), Curl=.07, Lift=(11, 0, 0), Chest=(-4, 0, 0), Head=(3, 10, 0))), (31, dict(UpperArm=(0, 4, 0), LowerArm=(-20, 0, 0), Curl=.3, loc=(0, 0, -.012))), (40, {})),
            "small": s2((0, {}), (8, dict(Lift=(12, 0, 0), Head=(3, 9, -4), Hand=(-14, 0, -50), Curl=.08)), (20, dict(Lift=(10, 0, 0), Head=(3, 9, -6), Hand=(-12, 0, -48), Curl=.05)), (30, {})),
            "one": s2((0, {}), (9, dict(Grab_R=both(.245, -.200, .010, (.50, -.82, .25), (.1, 0, 1)), Curl_R=.06, Lift=(7, 0, 0), Head=(2, -9, 6), Chest=(-1, -3, -4))), (24, dict(Grab_R=both(.240, -.200, .0, (.50, -.82, .25), (.1, 0, 1)), Curl_R=.08, Lift=(6, 0, 0), Head=(1, -8, 7), Chest=(-1, -3, -4))), (36, {})),
            "hm": s2((0, {}), (12, dict(Lift=(5, 0, 0), Head=(-5, 5, 0), Chest=(-2, 0, 0))), (24, dict(Head=(9, 3, 0), Lift=(-2, 0, 0), Chest=(1, 0, 0))), (40, {})),
            "drop": s2((0, {}), (7, dict(Lift=(17, 0, 0), UpperArm=(-10, -26, 0), LowerArm=(-34, 0, 0), Hand=(-18, 0, -50), Curl=.04, Head=(-4, 0, 0), loc=(0, -.01, .024), Step=step(.080, 0, 0, -6, 22))),
                       (14, dict(Lift=(17, 0, 0), UpperArm=(-10, -26, 0), LowerArm=(-34, 0, 0), Hand=(-18, 0, -50), Curl=.04, Head=(-3, 8, 0), loc=(0, -.01, .022), Step=step(.080, 0, 0, -6, 20))), (19, dict(UpperArm=(4, 14, 0), LowerArm=(-6, 0, 0), Spine=(8, 0, 0), Chest=(8, 0, 0), Head=(12, 0, 0), Lift=(-5, 0, 0), loc=(0, 0, -.03))), (32, {})),
            "sleeves": s2((0, {}), (14, dict(Grab=both(.150, -.260, -.020, (.10, -.95, .10), (-.1, .05, 1)), Curl=.08, Head=(4, 7, 0), Lift=(4, 0, 0))), (30, dict(Grab=both(.156, -.262, -.026, (.14, -.95, .06), (-.1, .05, 1)), Curl=.08, Head=(6, 7, 0))), (46, {})),
        },
        "wave": {
            "high": s2((0, {})) + rep(dict(Grab_R=HIGH, Curl_R=.04, Head=(-3, 6, 0), Chest=(0, -3, 0)), dict(Grab_R=HIGH2, Curl_R=.04, Head=(-3, 5, 0), Chest=(0, -4, 0)), 5, 9, 5) + s2((40, {})),
            "both": s2((0, {}), (5, dict(loc=(0, 0, -.09), UpperArm=(20, 14, 0), Curl=.4))) + [(t, up(**{**hop(z), **dict(Grab_L=HIGH if i % 2 else HIGH2, Grab_R=HIGH2 if i % 2 else HIGH, Curl=.0, Head=(-8, 5 if i % 2 else -5, 0))})) for i, (t, z) in enumerate(((10, .09), (15, .0), (20, .08), (25, .0), (30, .05)))] + s2((40, {})),
            "small": s2((0, {}), (9, dict(Grab_R=LOWWAVE, Curl_R=.05, Head=(2, 8, 0)))) + rep(dict(Grab_R=LOWWAVE, Curl_R=.45, Head=(2, 8, 0)), dict(Grab_R=LOWWAVE, Curl_R=.05, Head=(2, 8, 0)), 5, 14, 4) + s2((42, {})),
            "royal": s2((0, {}), (14, dict(Grab_R=_g(.200, -.170, .230, (.9, .4, -.9), (.05, -.12, 1), (-.75, -.65, 0)), Curl_R=.12, Head=(-2, 3, 0))), (26, dict(Grab_R=_g(.200, -.170, .235, (.9, .4, -.9), (.05, -.12, 1), (.30, -.95, 0)), Curl_R=.12, Head=(-2, 4, 0))),
                        (38, dict(Grab_R=_g(.200, -.170, .230, (.9, .4, -.9), (.05, -.12, 1), (-.75, -.65, 0)), Curl_R=.12, Head=(-1, 3, 0))), (54, {})),
            "salute": s2((0, {}), (9, dict(Grab_R=HD(.128, -.105, .080, (-.70, .05, .70), (-.35, -.6, -.6), (1, .1, -.5)), Curl_R=.35, Head=(3, 0, 4))), (15, dict(Grab_R=HD(.128, -.110, .080, (-.70, .05, .70), (-.35, -.6, -.6), (1, .1, -.5)), Curl_R=.35, Head=(3, 0, 4))),
                         (20, dict(Grab_R=HD(.190, -.300, .085, (.10, -.60, .80), (-.35, -.8, .1), (1, .1, -.5)), Curl_R=.35, Head=(-3, 0, 0))), (34, {})),
            "hat": s2((0, {}), (11, dict(Grab_R=HD(.070, -.185, .125, (-.75, .15, .55), (.1, .6, -.8), (1, 0, -.5)), Curl_R=.55, Head=(10, 0, 4))), (20, dict(Grab_R=HD(.070, -.185, .110, (-.75, .15, .55), (.1, .6, -.8), (1, 0, -.5)), Curl_R=.55, Head=(17, 0, 6), Spine=(4, 0, 0), Hips=(3, 0, 0))),
                      (30, dict(Grab_R=HD(.230, -.300, .140, (.55, -.45, .70), (-.3, -.3, .9), (1, 0, -.5)), Curl_R=.10, Head=(-5, -4, 0), Chest=(-3, 0, -5))), (46, {})),
            "flap": s2((0, {})) + rep(dict(Grab_R=O(.25, -.30, .10, (.05, -.50, .86), (0, -.85, -.5)), Curl_R=.03, Head=(-2, -4, 0), loc=(.01, 0, 0)), dict(Grab_R=O(.25, -.33, .05, (.05, -.98, .10), (0, -.1, -1)), Curl_R=.12, Head=(2, -4, 0), loc=(.01, 0, -.006)), 6, 8, 4) + s2((40, {})),
            "raise": s2((0, {}), (13, dict(Grab_R=_g(.215, -.180, .240, (.9, .4, -.9), (.10, -.10, 1), (-.1, -1, 0)), Curl_R=.08, Head=(-3, 0, 0))), (30, dict(Grab_R=_g(.215, -.180, .245, (.9, .4, -.9), (.10, -.10, 1), (-.1, -1, 0)), Curl_R=.10, Head=(4, 0, 0))), (46, {})),
        },
        "point": {
            "arm": s2((0, {}), (8, dict(Grab_R=grab(.10, -.44, .16, elbow=(.8, .3, -.9), fingers=(0, -1, .05), palm=(-.7, 0, -.7)), Curl_R=POINT, Chest=(2, 0, 9), Head=(-1, 0, -5))), (30, dict(Grab_R=grab(.10, -.43, .155, elbow=(.8, .3, -.9), fingers=(0, -1, .05), palm=(-.7, 0, -.7)), Curl_R=POINT, Chest=(2, 0, 9), Head=(-1, 0, -5))), (42, {})),
            "palm": s2((0, {}), (13, dict(Grab_R=O(.170, -.385, .060, (.10, -.98, .15), (-.35, 0, .94)), Curl_R=.08, Chest=(2, 0, 7), Head=(0, 4, -3))), (34, dict(Grab_R=O(.176, -.390, .064, (.12, -.98, .15), (-.35, 0, .94)), Curl_R=.08, Chest=(2, 0, 7), Head=(1, 4, -3))), (50, {})),
            "both": s2((0, {})) + [(t, up(**{**hop(z, h), **dict(Grab=O(.075, -.42, .17 + z, (-.05, -1, .05), (-.7, 0, -.7)), Curl=POINT, Spine=(5, 0, 0), Head=(-6, 0, 0))})) for t, z, h in ((6, .0, 0), (11, .06, 34), (16, -.03, 0), (21, .05, 30), (26, -.02, 0))] + s2((38, {})),
            "chin": s2((0, {}), (10, dict(Head=(-13, 4, 9), Neck=(-4, 0, 3), Chest=(-2, 0, 3))), (26, dict(Head=(-12, 4, 10), Neck=(-4, 0, 3), Chest=(-2, 0, 3))), (38, {})),
            "sweep": s2((0, {}), (8, dict(Grab_R=O(.00, -.250, .060, (-.75, -.60, .2), (-.3, .5, .8)), Curl_R=.1, Chest=(2, 0, 10), Head=(2, 0, 4))), (20, dict(Grab_R=_g(.330, -.300, .200, (.8, .3, -.8), (.55, -.75, .35), (-.2, -.1, 1)), Curl_R=.04, Chest=(-4, -3, -10), Head=(-5, -4, -12))),
                        (36, dict(Grab_R=_g(.330, -.300, .195, (.8, .3, -.8), (.55, -.75, .35), (-.2, -.1, 1)), Curl_R=.05, Chest=(-4, -3, -10), Head=(-3, -4, -4))), (52, {})),
            "jab": s2((0, {}), (6, dict(Grab_R=O(.105, -.250, .080, (0, -.95, .25), (-.8, 0, -.5)), Curl_R=POINT, Chest=(0, 0, -5))), (11, dict(Grab_R=O(.085, -.400, .070, (0, -1, 0), (-.8, 0, -.5)), Curl_R=POINT, Chest=(4, 0, 8), Head=(4, 0, -4))), (16, dict(Grab_R=O(.095, -.330, .080, (0, -.98, .1), (-.8, 0, -.5)), Curl_R=POINT, Chest=(1, 0, 3))),
                      (21, dict(Grab_R=O(.085, -.405, .065, (0, -1, 0), (-.8, 0, -.5)), Curl_R=POINT, Chest=(5, 0, 8), Head=(5, 0, -4))), (34, {})),
        },
        "nod": {
            "twice": s2((0, {}), (6, dict(Head=(17, 0, 0), Neck=(4, 0, 0))), (12, dict(Head=(-3, 0, 0))), (18, dict(Head=(12, 0, 0))), (26, {})),
            "slow": s2((0, {}), (14, dict(Head=(16, 3, 0), Neck=(6, 0, 0), Chest=(2, 0, 0))), (22, dict(Head=(16, 3, 0), Neck=(6, 0, 0), Chest=(2, 0, 0))), (42, {})),
            "quick": s2((0, {})) + [(4 + 4 * i, up(Head=(14 - i if i % 2 == 0 else -6, 0, 0), Neck=(3 if i % 2 == 0 else -2, 0, 0), loc=(0, 0, -.010 if i % 2 == 0 else .004))) for i in range(7)] + s2((36, {})),
            "once": s2((0, {}), (5, dict(Head=(-7, 0, 0))), (11, dict(Head=(13, 0, 0), Neck=(3, 0, 0))), (24, {})),
            "body": s2((0, {}), (9, dict(Head=(12, 0, 0), Chest=(5, 0, 0), Spine=(4, 0, 0), loc=(0, 0, -.012))), (17, dict(Head=(-4, 0, 0), Chest=(-3, 0, 0))), (26, dict(Head=(12, 4, 0), Chest=(5, 0, 0), Spine=(3, 0, 0), loc=(0, 0, -.010))), (38, {})),
            "tilt": s2((0, {}), (10, dict(Head=(8, 11, 0), Neck=(2, 3, 0))), (20, dict(Head=(10, 12, 0), Neck=(3, 3, 0))), (34, {})),
        },
        "shake": {
            "plain": s2((0, {}), (6, dict(Head=(3, 0, 24))), (13, dict(Head=(3, 0, -24))), (20, dict(Head=(3, 0, 18))), (28, {})),
            "slow": s2((0, {}), (12, dict(Head=(9, 3, 17), Neck=(3, 0, 5))), (26, dict(Head=(10, 3, -17), Neck=(3, 0, -5))), (38, dict(Head=(11, 2, 10), Neck=(3, 0, 3))), (54, {})),
            "body": s2((0, {})) + [(4 + 4 * i, up(Head=(2, 0, 32 * m), Chest=(0, 0, -9 * m), UpperArm=(0, -6, 0), LowerArm=(-20, 0, 0), Curl=.5)) for i, m in enumerate((1, -1, 1, -1, 1, -.6))] + s2((34, {})),
            "finger": s2((0, {})) + [(8 + 5 * i, up(Grab_R=O(.125 + .030 * m, -.250, .165, (-.10 + .30 * m, -.25, .95), (-.1, -1, 0)), Curl_R=POINT, Head=(4, 0, -9 * m), Chest=(3, 0, 0))) for i, m in enumerate((1, -1, 1, -1, .5))] + s2((42, {})),
            "hand": s2((0, {}), (8, dict(Grab_R=O(.040, -.300, .060, (-.45, -.60, .65), (.1, -1, .1)), Curl_R=.05, Head=(0, 0, 14))), (18, dict(Grab_R=O(.230, -.300, .040, (.25, -.75, .55), (.1, -1, 0)), Curl_R=.05, Head=(2, 0, -15), Chest=(-2, 0, -4))), (34, {})),
        },
        "bow": {
            "heart": s2((0, {}), (13, dict(Hips=(14, 0, 0), Spine=(14, 0, 0), Chest=(10, 0, 0), Head=(12, 0, 0), Grab_R=HEART, Curl_R=.12, loc=(0, .05, -.006))), (24, dict(Hips=(14, 0, 0), Spine=(14, 0, 0), Chest=(10, 0, 0), Head=(12, 0, 0), Grab_R=HEART, Curl_R=.12, loc=(0, .05, -.006))), (40, {})),
            "curtsy": s2((0, {}), (12, {**HANDS["skirt"], **curtsy, "Spine": (4, 0, 0), "Head": (12, 5, 0)}), (24, {**HANDS["skirt"], **curtsy, "loc": (.006, .020, -.140), "Spine": (5, 0, 0), "Head": (15, 6, 0)}), (42, {})),
            "flourish": s2((0, {}), (9, dict(Grab_R=_g(.300, -.200, .230, (1, .2, -.5), (.40, -.30, .85), (-.2, -.6, .7)), Curl_R=.08, Chest=(-4, 0, -6))), (22, dict(Hips=(20, 0, 0), Spine=(17, 0, 0), Chest=(12, 0, 6), Head=(6, 0, 0), Grab_R=_g(-.060, -.210, -.060, (1, .1, -.5), (-.90, .10, -.2), (0, .9, .4)), Curl_R=.12, Grab_L=_g(.330, .120, .060, (.7, .7, .2), (.70, .50, .2), (0, 0, 1)), Curl_L=.05,
                                                                 Step_L=step(.110, -.230, 0, 12, -18), Step_R=step(.090, .070, 0, 26, 0, (.45, -1, 0)), loc=(0, .080, -.085))),
                          (34, dict(Hips=(21, 0, 0), Spine=(17, 0, 0), Chest=(12, 0, 6), Head=(2, 0, 0), Grab_R=_g(-.060, -.210, -.060, (1, .1, -.5), (-.90, .10, -.2), (0, .9, .4)), Curl_R=.12, Grab_L=_g(.330, .120, .080, (.7, .7, .2), (.70, .50, .2), (0, 0, 1)), Curl_L=.05, Step_L=step(.110, -.230, 0, 12, -18), Step_R=step(.090, .070, 0, 26, 0, (.45, -1, 0)), loc=(0, .080, -.090))), (54, {})),
            "stiff": s2((0, {}), (9, dict(Hips=(9, 0, 0), Spine=(7, 0, 0), Head=(9, 0, 0), UpperArm=(12, 10, 0), LowerArm=(-8, 0, 0), Curl=.6, loc=(0, .025, 0))), (15, dict(Hips=(9, 0, 0), Spine=(7, 0, 0), Head=(9, 0, 0), UpperArm=(12, 10, 0), LowerArm=(-8, 0, 0), Curl=.6, loc=(0, .025, 0))), (26, {})),
            "deep": s2((0, {}), (9, dict(Hips=(30, 0, 0), Spine=(24, 0, 0), Chest=(18, 0, 0), Head=(16, 0, 0), UpperArm=(34, 8, 0), LowerArm=(-4, 0, 0), Curl=.05, loc=(0, .10, -.02))), (18, dict(Hips=(30, 0, 0), Spine=(24, 0, 0), Chest=(18, 0, 0), Head=(8, 0, 0), UpperArm=(38, 8, 0), LowerArm=(-4, 0, 0), Curl=.05, loc=(0, .10, -.02))), (30, {})),
            "palms": s2((0, {}), (16, dict(Grab=PALMS, Curl=.05, Hips=(6, 0, 0), Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(15, 0, 0), loc=(0, .02, -.006))), (32, dict(Grab=PALMS, Curl=.05, Hips=(7, 0, 0), Spine=(8, 0, 0), Chest=(5, 0, 0), Head=(17, 0, 0), loc=(0, .02, -.006))), (54, {})),
        },
        "laugh_loop": {
            "hand": [(t, up(Spine=(-3 * k, 0, 0), Chest=(-6 * k, 0, 0), Head=(-7 - 7 * k, 4 - i, 0), loc=(0, 0, -.014 * (1 - k)), Grab_R=MOUTH, Curl_R=.22)) for i, (t, k) in enumerate(((0, 1), (6, 0), (12, 1), (18, 0), (24, 1)))][:-1] + [(24, up(Spine=(-3, 0, 0), Chest=(-6, 0, 0), Head=(-14, 4, 0), Grab_R=MOUTH, Curl_R=.22))],
            "belly": [(t, up(**HANDS["belly"], Spine=(-5 + 4 * k, 0, 0), Chest=(-8 + 7 * k, 0, 0), Head=(-20 + 9 * k, 0, 0), Lift=(7 * k, 0, 0), loc=(0, .02, -.03 * k))) for t, k in ((0, 0), (7, 1), (14, 0), (21, 1), (28, 0))],
            "knee": [(t, up(Hips=(16, 0, 0), Spine=(17, 0, 0), Chest=(12 - 6 * k, 0, 0), Head=(-4 - 14 * k, 0, 6), loc=(0, .06, -.075 - .015 * k), Step=step(.120, 0, 0, 10), Grab_R=grab(.100, -.215 - .02 * k, .560 + .110 * k, "Root", (.9, .4, 0), fingers=(-.20, -.80, -.55), palm=(-.1, .2, -1)), Curl_R=.06,
                              Grab_L=grab(.115, -.200, .580, "Root", (.9, .4, 0), fingers=(-.30, -.75, -.55), palm=(-.1, .2, -1)), Curl_L=.20)) for t, k in ((0, 0), (6, 1), (11, 0), (17, 1), (22, 0), (34, .3), (42, 0))],
            "silent": [(t, up(Lift=(6 * k, 0, 0), Chest=(2 + 2 * k, 0, 0), Head=(11 + 3 * k, 0, 4), loc=(0, 0, -.006 * k))) for t, k in ((0, 0), (4, 1), (8, 0), (12, 1), (16, 0), (20, 1), (24, 0), (40, 0))],
            "back": [(t, up(Grab=SKULL, Curl=.20, Spine=(-5, 0, 0), Chest=(-9 + 6 * k, 0, 4 * m), Head=(-16 + 7 * k, 5 * m, 0), loc=(.012 * m, .01, -.018 * k))) for t, k, m in ((0, 0, 1), (5, 1, 0), (10, 0, -1), (15, 1, 0), (20, 0, 1))],
            "clap": [(t, up(Grab=_g(x, -.255, .040, (.9, .3, -.7), (-.10, -.60, .80), (-1, 0, .1)), Curl=.06, Spine=(3 - 8 * k, 0, 0), Chest=(2 - 8 * k, 0, 0), Head=(2 - 16 * k, 5 * k, 0), loc=(0, 0, -.018 * (1 - k)))) for t, x, k in ((0, .022, 0), (6, .105, .5), (11, .022, .7), (18, .120, 1), (30, .022, 0))],
            "low": [(t, up(**HANDS["behind"], Chest=(-3 + 2 * k, 0, 0), Lift=(4 * k, 0, 0), Head=(2 + 5 * k, 7, 0), loc=(0, 0, -.006 * k))) for t, k in ((0, 0), (6, 1), (12, 0), (18, 1), (24, 0), (44, 0))],
        },
        "sad_loop": {
            "hang": s2((0, dict(Spine=(6, 0, 0), Chest=(9, 0, 0), Head=(20, 0, 3), Lift=(-6, 0, 0), UpperArm=(-6, 17, 0), LowerArm=(-10, 0, 0))), (50, dict(Spine=(8, 0, 0), Chest=(10, 0, 0), Head=(23, 0, -2), Lift=(-7, 0, 0), UpperArm=(-8, 17, 0), LowerArm=(-10, 0, 0), loc=(-.02, 0, -.014))), (100, dict(Spine=(6, 0, 0), Chest=(9, 0, 0), Head=(20, 0, 3), Lift=(-6, 0, 0), UpperArm=(-6, 17, 0), LowerArm=(-10, 0, 0)))),
            "hug": s2((0, dict(CROSS, Spine=(6, 0, 0), Chest=(8, 0, 0), Head=(17, 5, 0), Lift=(4, 0, 0))), (48, dict(CROSS, Spine=(7, 0, 0), Chest=(10, 0, 0), Head=(19, 7, -4), Lift=(6, 0, 0), loc=(-.012, 0, -.006))), (96, dict(CROSS, Spine=(6, 0, 0), Chest=(8, 0, 0), Head=(17, 5, 0), Lift=(4, 0, 0)))),
            "shawl": s2((0, dict(HANDS["shawl"], Chest=(7, 0, 0), Head=(18, 0, 6))), (56, dict(HANDS["shawl"], Chest=(9, 0, 0), Head=(20, 0, -3), loc=(0, 0, -.006))), (112, dict(HANDS["shawl"], Chest=(7, 0, 0), Head=(18, 0, 6)))),
            "eyes": s2((0, dict(Grab_R=HD(-.012, -.158, -.018, (-.80, .10, .55), (0, 1, .1)), Curl_R=.30, Grab_L=UNDER, Curl_L=.3, Chest=(9, 0, 0), Head=(17, 0, 0))), (18, dict(Grab_R=HD(.026, -.156, -.020, (-.80, .10, .55), (0, 1, .1)), Curl_R=.34, Grab_L=UNDER, Curl_L=.3, Chest=(10, 0, 0), Lift=(4, 0, 0), Head=(18, 0, 2))),
                       (40, dict(Grab_R=HD(-.010, -.158, -.018, (-.80, .10, .55), (0, 1, .1)), Curl_R=.30, Grab_L=UNDER, Curl_L=.3, Chest=(9, 0, 0), Head=(16, 0, -2))), (84, dict(Grab_R=HD(-.012, -.158, -.018, (-.80, .10, .55), (0, 1, .1)), Curl_R=.30, Grab_L=UNDER, Curl_L=.3, Chest=(9, 0, 0), Head=(17, 0, 0)))),
            "away": s2((0, dict(HANDS["behind"], Spine=(3, 0, 0), Chest=(4, 0, 9), Head=(9, 0, 26))), (60, dict(HANDS["behind"], Spine=(3, 0, 0), Chest=(6, 0, 9), Head=(13, 0, 24), Lift=(-3, 0, 0), loc=(.010, 0, -.004))), (120, dict(HANDS["behind"], Spine=(3, 0, 0), Chest=(4, 0, 9), Head=(9, 0, 26)))),
            "fists": s2((0, dict(UpperArm=(4, 8, 0), LowerArm=(-10, 0, 0), Curl=.95, Lift=(9, 0, 0), Chest=(5, 0, 0), Head=(19, 0, 0))), (40, dict(UpperArm=(5, 8, 0), LowerArm=(-10, 0, 0), Curl=1.0, Lift=(12, 0, 0), Chest=(7, 0, 0), Head=(22, 0, 3))), (80, dict(UpperArm=(4, 8, 0), LowerArm=(-10, 0, 0), Curl=.95, Lift=(9, 0, 0), Chest=(5, 0, 0), Head=(19, 0, 0)))),
        },
        "facepalm": {
            "palm": s2((0, {}), (9, dict(Grab_R=HD(-.045, -.170, .050, (-.45, .25, .85), (0, 1, .1), (.8, -.2, -1)), Curl_R=.12, Head=(16, 0, 0), Chest=(5, 0, 0))), (32, dict(Grab_R=HD(-.045, -.170, .046, (-.45, .25, .85), (0, 1, .1), (.8, -.2, -1)), Curl_R=.14, Head=(18, 0, 3), Chest=(6, 0, 0))), (46, {})),
            "both": s2((0, {}), (9, dict(Grab=HD(.040, -.178, -.030, (-.20, .20, .95), (-.15, 1, .1), (1, -.1, -.8)), Curl=.10, Head=(12, 0, 0), Chest=(6, 0, 0), Lift=(6, 0, 0))), (32, dict(Grab=HD(.040, -.178, -.036, (-.20, .20, .95), (-.15, 1, .1), (1, -.1, -.8)), Curl=.12, Head=(17, 0, 0), Chest=(8, 0, 0), Lift=(4, 0, 0))), (46, {})),
            "bridge": s2((0, {}), (12, dict(Grab_R=HD(-.004, -.168, -.028, (-.30, .35, .88), (-.55, .80, 0)), Curl_R=PINCH, Head=(13, 0, 0), Lift=(3, 0, 0))), (36, dict(Grab_R=HD(-.004, -.168, -.032, (-.30, .35, .88), (-.55, .80, 0)), Curl_R=PINCH, Head=(15, 0, -4), Lift=(-3, 0, 0), Chest=(4, 0, 0))), (52, {})),
            "sky": s2((0, {}), (9, dict(Head=(-24, 0, 0), Neck=(-6, 0, 0), Chest=(-7, 0, 0), UpperArm=(-4, 2, 0), LowerArm=(-8, 0, 0), Hand=(-16, 0, -55), Curl=.10)), (26, dict(Head=(-25, 0, 5), Neck=(-6, 0, 0), Chest=(-7, 0, 0), UpperArm=(-4, 2, 0), LowerArm=(-8, 0, 0), Hand=(-16, 0, -55), Curl=.10)), (42, {})),
            "hands_up": s2((0, {}), (7, dict(Grab=SKULL, Curl=.15, Head=(6, 0, 0), Chest=(4, 0, 0))), (15, dict(Grab=SKULL, Curl=.25, Head=(9, 0, 9), Chest=(5, 0, 0))), (23, dict(Grab=SKULL, Curl=.25, Head=(9, 0, -9), Chest=(5, 0, 0))), (38, {})),
        },
        "stretch": {
            "high": s2((0, {}), (16, {**TOP, **dict(Chest=(-9, 0, 0), Spine=(-4, 0, 0), Head=(-12, 0, 0), loc=(-.01, 0, .003))}), (36, dict(Grab=_g(.08, .01, .57, (1, .1, -.1), (-.3, .1, 1), (0, -.6, .6)), Curl=.35, Chest=(-11, 5, 0), Spine=(-4, 4, 0), Head=(-10, 5, 0), loc=(-.01, 0, .003))), (56, {})),
            "back": s2((0, {}), (18, dict(HANDS["back"], Spine=(-9, 0, 0), Chest=(-12, 0, 0), Head=(-9, 0, 0), Hips=(6, 0, 0), loc=(0, -.05, 0))), (40, dict(HANDS["back"], Spine=(-11, 0, 0), Chest=(-13, 0, 0), Head=(-12, 0, 4), Hips=(7, 0, 0), loc=(0, -.055, 0))), (64, {})),
            "roll": s2((0, {}), (10, dict(Lift=(13, 0, 0), UpperArm=(-10, 0, 0), LowerArm=(-30, 0, 0), Curl=.8, Chest=(5, 0, 0))), (20, dict(Lift=(8, 0, 0), UpperArm=(26, -4, 0), LowerArm=(-34, 0, 0), Curl=.8, Chest=(-9, 0, 0), Head=(-4, 0, 0))), (30, dict(Lift=(-5, 0, 0), UpperArm=(8, 6, 0), LowerArm=(-24, 0, 0), Curl=.5)), (38, dict(Head=(3, 19, 0), Neck=(0, 6, 0))), (48, dict(Head=(3, -19, 0), Neck=(0, -6, 0))), (60, {})),
            "side": s2((0, {}), (15, dict(Grab_R=_g(-.02, -.03, .57, (1, .1, -.1), (-.6, .1, .8), (-.4, -.3, -.6)), Curl_R=.1, Grab_L=HIP, Curl_L=.3, Chest=(-2, 13, 0), Spine=(0, 9, 0), Head=(0, 9, 0), loc=(-.02, 0, 0))), (28, dict(Grab_R=_g(-.04, -.03, .565, (1, .1, -.1), (-.6, .1, .8), (-.4, -.3, -.6)), Curl_R=.1, Grab_L=HIP, Curl_L=.3, Chest=(-2, 16, 0), Spine=(0, 10, 0), Head=(0, 10, 0), loc=(-.024, 0, 0))), (48, {})),
            "yawn": s2((0, {}), (14, dict(Grab_R=MOUTH, Curl_R=.35, Head=(-12, 0, 0), Chest=(-6, 0, 0), Lift=(7, 0, 0), Grab_L=_g(.300, .020, .300, (.8, .5, -.3), (.40, .10, .9), (0, -1, 0)), Curl_L=.55)), (32, dict(Grab_R=MOUTH, Curl_R=.35, Head=(-16, 0, 4), Chest=(-9, 0, 0), Lift=(8, 0, 0), Grab_L=_g(.330, .040, .350, (.8, .5, -.3), (.45, .10, .9), (0, -1, 0)), Curl_L=.35)), (56, {})),
            "tips": s2((0, {}), (14, {**TOP, **dict(Step=step(.060, 0, 0, 5, 40), loc=(0, -.02, .062), Chest=(-8, 0, 0), Head=(-20, 0, 0))}), (30, {**TOP, **dict(Step=step(.060, 0, 0, 5, 44), loc=(0, -.02, .068), Chest=(-10, 0, 0), Head=(-22, 0, 0))}), (48, {})),
        },
        "scratch": {
            "nose": s2((0, {})) + [(t, up(Grab_R=HD(-.012 + .010 * q, -.140, -.105 + .012 * q, (-.25, .30, .85), (-.35, .75, -.25), (.7, -.1, -1)), Curl_R=.50 + .16 * q, Head=(3 - 2 * q, 5, -4))) for t, q in ((13, 0), (18, 1), (23, 0), (28, 1), (33, 0), (40, 0))] + s2((54, {})),
            "skull": s2((0, {})) + [(t, up(Grab_R=HD(.085, .030 + .014 * q, .090 + .010 * q, (-.60, .35, .70), (-.80, .1, -.5), (1, .3, -.2)), Curl_R=.35 + .2 * q, Head=(6, -7, -4), Chest=(1, 0, 0))) for t, q in ((12, 0), (16, 1), (20, 0), (24, 1), (28, 0), (32, 1), (38, 0))] + s2((52, {})),
            "nape": s2((0, {})) + [(t, up(Grab_R=HD(.050, .135, -.060 + .012 * q, (-.90, .15, -.2), (0, -1, .1), (1, -.2, .3)), Curl_R=.25 + .15 * q, Head=(11, 5, 0), Chest=(3, 0, 0))) for t, q in ((13, 0), (20, 1), (27, 0), (34, 1), (42, 0))] + s2((58, {})),
            "beard": s2((0, {})) + [(t, up(Grab_R=CHIN2 if q else CHIN, Curl_R=.35 + .35 * q, Head=(4 - 3 * q, 4, 0))) for t, q in ((13, 0), (24, 1), (32, 0), (43, 1), (48, .8))] + s2((64, {})),
            "belly": s2((0, {})) + [(t, up(Grab_R=_g(.030 + .040 * q, -.215, -.120, (1, .5, -.2), (-.92, .05, .0), (-.1, 1, 0)), Curl_R=.35, Chest=(-4, 0, 0), Head=(4, 0, 0))) for t, q in ((12, 0), (20, 1), (28, 0), (36, 1), (44, 0))] + s2((58, {})),
            "ear": s2((0, {})) + [(t, up(Grab_R=HD(.128, -.030, -.020 + .010 * q, (-.35, .30, .88), (-1, .1, 0), (1, .2, -.8)), Curl_R=.58, Head=(2, -9 - 2 * q, 0))) for t, q in ((12, 0), (16, 1), (20, 0), (24, 1), (30, 0))] + s2((44, {})),
        },
        "cheer": {
            "jump": None,                       # the one in anims.py
            "pump": s2((0, {}), (7, dict(Grab_R=O(.120, -.150, -.060, (-.1, -.6, .8), (-.9, .2, 0)), Curl_R=.95, loc=(0, 0, -.05), Chest=(5, 0, -6))), (13, dict(Grab_R=_g(.130, -.150, .440, (.9, .2, -.6), (0, -.1, 1), (-.7, -.6, 0)), Curl_R=.95, loc=(0, 0, .010), Chest=(-5, 0, 6), Head=(-8, 0, 0))), (19, dict(Grab_R=O(.120, -.190, .080, (-.1, -.4, .9), (-.9, .2, 0)), Curl_R=.95, loc=(0, 0, -.035), Chest=(3, 0, -2))),
                       (25, dict(Grab_R=_g(.130, -.150, .430, (.9, .2, -.6), (0, -.1, 1), (-.7, -.6, 0)), Curl_R=.95, Chest=(-5, 0, 6), Head=(-8, 0, 0))), (42, {})),
            "arms": s2((0, {}), (9, dict(loc=(0, 0, -.05), UpperArm=(16, 6, 0), Curl=.5, Spine=(7, 0, 0))), (19, dict(Grab=HUGE, Curl=.05, Chest=(-9, 0, 0), Head=(-13, 0, 0), loc=(0, -.01, .010))), (38, dict(Grab=HUGE, Curl=.05, Chest=(-10, 0, 0), Head=(-15, 4, 0), loc=(0, -.01, .010))), (56, {})),
            "clap": s2((0, {})) + [(6 + 5 * i, up(**{**hop(.035 * (i % 2 == 0), 26 * (i % 2 == 0)), **dict(Grab=_g(.022 if i % 2 == 0 else .120, -.250, .090, (1, .3, -.6), (-.05, -.45, .9), (-1, 0, 0)), Curl=.05, Head=(-8, 5 - 2 * i, 0))})) for i in range(6)] + s2((46, {})),
            "fists": s2((0, {})) + [(6 + 4 * i, up(**{**hop(.030 if i % 2 else 0, 30 if i % 2 else 0), **dict(Grab=FISTS, Curl=.95, Lift=(12 if i % 2 else 4, 0, 0), Head=(-4, 0, 0))})) for i in range(6)] + s2((38, {})),
            "spin": s2((0, {})) + [(6 + 5 * i, up(**{**hop(.09 if i % 2 else -.03, 40 if i % 2 else 0), **dict(Grab_L=HIGH if i % 2 else FISTS, Grab_R=FISTS if i % 2 else HIGH, Curl=.4, Head=(-8, 6 if i % 2 else -6, 0), Chest=(-3, 0, 12 if i % 2 else -12))})) for i in range(6)] + s2((44, {})),
            "quiet": s2((0, {}), (12, dict(Grab=PALMS, Curl=.35, Head=(-6, 4, 0), Lift=(5, 0, 0), loc=(0, 0, .004))), (32, dict(Grab=PALMS, Curl=.40, Head=(-9, 5, 0), Chest=(-4, 0, 0), Lift=(3, 0, 0), loc=(0, 0, .004))), (50, {})),
        },
        "clap_loop": {
            "front": None,
            "big": [(t, up(Grab=_g(x, -.300, -.015, (1, .3, -.5), (-.05, -.85, .50), (-1, 0, 0)), Curl=.05, Head=(-4 + 6 * k, 0, 0), Chest=(-4 + 6 * k, 0, 0), Lift=(4 * k, 0, 0), loc=(0, 0, -.018 * k))) for t, x, k in ((0, .210, 0), (6, .024, 1), (12, .210, 0))],
            "high": [(t, up(Grab=_g(x, -.240, .120, (1, .3, -.7), (-.05, -.45, .88), (-1, 0, 0)), Curl=.03, Head=(-6, 5 * m, 0), loc=(.016 * m, 0, -.012 * (x < .05)))) for t, x, m in ((0, .100, 1), (4, .022, 1), (8, .100, 0), (12, .022, -1), (16, .100, 1))],
            "slow": [(t, up(Grab_L=O(.045, -.265, -.010, (-.45, -.80, .2), (-.2, .1, 1)), Curl_L=.10, Grab_R=O(.040, -.280, z, (-.45, -.75, .1), (0, .1, -1)), Curl_R=.08, Head=(3, 3, 0), Chest=(-1, 0, 0))) for t, z in ((0, .120), (7, .022), (16, .120))],
            "hands": [(t, up(Grab=_g(.200, -.170, .270, (1, .3, -.8), (.05, -.12, 1), p), Curl=.03, Head=(-5, 4, 0), Lift=(4, 0, 0))) for t, p in ((0, (-.6, -.8, 0)), (4, (.4, -.9, 0)), (8, (-.6, -.8, 0)), (12, (.4, -.9, 0)), (16, (-.6, -.8, 0)))],       # as deaf people applaud
        },
        "think_loop": {
            "chin": s2((0, dict(Grab_R=CHIN, Curl_R=.55, Grab_L=UNDER, Curl_L=.25, Head=(7, 6, 6))), (54, dict(Grab_R=CHIN, Curl_R=.55, Grab_L=UNDER, Curl_L=.25, Head=(-4, 8, -7), Chest=(-2, 0, 0))), (108, dict(Grab_R=CHIN, Curl_R=.55, Grab_L=UNDER, Curl_L=.25, Head=(7, 6, 6)))),
            "beard": [(t, up(Grab_R=CHIN2 if q else CHIN, Curl_R=.35 + .3 * q, Grab_L=HANDS["behind"]["Grab_L"], Curl_L=.3, Head=(-3 + 4 * q, 4, a), Chest=(-2, 0, 0))) for t, q, a in ((0, 0, 5), (24, 1, 5), (40, 0, -4), (64, 1, -6), (84, 0, 0), (110, 0, 5))],
            "folded": [(t, up(**HANDS["fold"], Head=(h, 5, a), Chest=(-3, 0, 0), loc=(x, 0, 0))) for t, h, a, x in ((0, 10, 0, 0), (40, 7, 9, .016), (80, -8, 3, .010), (120, 10, 0, 0))],
            "lips": s2((0, dict(Grab_R=LIPS, Curl_R=.66, Head=(-9, 9, 5))), (38, dict(Grab_R=LIPS2, Curl_R=.60, Head=(-12, 10, -6))), (50, dict(Grab_R=LIPS, Curl_R=.70, Head=(-6, 9, 2))), (90, dict(Grab_R=LIPS, Curl_R=.66, Head=(-9, 9, 5)))),
            "behind": [(t, up(**BEHIND, Head=(h, 0, a), Chest=(-2, 0, 0), Hips=(0, 0, 0), loc=(0, y, 0))) for t, h, a, y in ((0, 9, 3, .010), (40, 12, -4, -.014), (80, -10, 0, .004), (120, 9, 3, .010))],
            "skull": [(t, up(Grab_R=HD(.085, .030 + .012 * q, .090, (-.60, .35, .70), (-.80, .1, -.5), (1, .3, -.2)), Curl_R=.35 + .2 * q, Grab_L=HIP, Curl_L=.3, Head=(6, -8, -3))) for t, q in ((0, 0), (5, 1), (10, 0), (15, 1), (20, 0), (70, 0))],
            "temple": s2((0, dict(Grab_R=HD(.105, -.105, .010, (-.40, .35, .85), (-.95, .2, 0), (1, 0, -.9)), Curl_R=.62, Grab_L=UNDER, Curl_L=.3, Head=(4, -7, 0))), (46, dict(Grab_R=HD(.105, -.105, .014, (-.40, .35, .85), (-.95, .2, 0), (1, 0, -.9)), Curl_R=.56, Grab_L=UNDER, Curl_L=.3, Head=(1, -9, 7))), (92, dict(Grab_R=HD(.105, -.105, .010, (-.40, .35, .85), (-.95, .2, 0), (1, 0, -.9)), Curl_R=.62, Grab_L=UNDER, Curl_L=.3, Head=(4, -7, 0)))),
        },
        "sing_loop": {
            "heart": None,
            "sway": [(t, up(**HANDS["clasp"], loc=(.030 * m, 0, 0), Hips=(0, -3 * m, 0), Chest=(-4, 5 * m, 0), Head=(-8, 7 * m, 0))) for t, m in ((0, 1), (30, -1), (60, 1))],
            "opera": s2((0, dict(Grab=O(.24, -.24, .08, (.35, -.75, .55), (-.2, -.2, 1)), Curl=.06, Chest=(-5, 0, 0), Head=(-9, 0, 0))), (36, dict(Grab=HUGE, Curl=.04, Chest=(-9, 0, 4), Head=(-17, 5, 0))), (76, dict(Grab=O(.24, -.24, .08, (.35, -.75, .55), (-.2, -.2, 1)), Curl=.06, Chest=(-5, 0, 0), Head=(-9, 0, 0)))),
            "tap": [(t, up(**HANDS["belt"], Step_L=step(.120, -.070, 0, 16, -16 * k), Head=(-3 + 7 * k, 4, 0), Chest=(-2, 0, 0))) for t, k in ((0, 0), (6, 1), (12, 0), (18, 1), (24, 0))],
        },
        "dance_loop": {
            "groove": None,
            "sway": [(t, up(**HANDS["skirt"], **{"Step_L": step(.07, 0, .035 * (m < 0), 8, 24 * (m < 0)), "Step_R": step(.07, 0, .035 * (m > 0), 8, 24 * (m > 0))}, loc=(.055 * m, 0, -.012), Hips=(0, -6 * m, 14 * m), Chest=(-3, 6 * m, -6 * m), Head=(-3, 8 * m, 0))) for t, m in ((0, 1), (11, 0), (20, -1), (31, 0), (40, 1))],
            "stomp": [(t, up(**HANDS["proud"], Step_L=step(.13, -.02, .16 * (m > 0), 14, 0, (.6, -1, 0)), Step_R=step(.13, -.02, .16 * (m < 0), 14, 0, (.6, -1, 0)), loc=(-.05 * m, 0, -.035), Chest=(2, -4 * m, 0), Head=(4 * abs(m), 5 * m, 0))) for t, m in ((0, 1), (6, 0), (12, -1), (18, 0), (24, 1))],
            "jig": [(t, up(**{**dict(Grab=HIP, Curl=.3), "Step_L": step(.08, -.30 if m > 0 else 0, .20 if m > 0 else 0, 8, -10 if m > 0 else 30 * (h > 0)), "Step_R": step(.08, -.30 if m < 0 else 0, .20 if m < 0 else 0, 8, -10 if m < 0 else 30 * (h > 0)), "loc": (-.04 * m, .02, h), "Chest": (-3, 0, 7 * m), "Head": (-4, -4 * m, 0)})) for t, m, h in ((0, 1, .035), (4, 0, -.04), (8, -1, .035), (12, 0, -.04), (16, 1, .035))],
            "arms": [(t, up(Grab_L=HIGH if m > 0 else O(.24, -.20, -.02, (.4, -.7, .3), (-.3, 0, 1)), Grab_R=HIGH if m < 0 else O(.24, -.20, -.02, (.4, -.7, .3), (-.3, 0, 1)), Curl=.08, Step=step(.075, 0, 0, 6, 20 * abs(m)), loc=(.035 * m, 0, .010 * abs(m) - .02), Hips=(0, -5 * m, -10 * m), Chest=(-4, 5 * m, 8 * m), Head=(-6, 8 * m, 6 * m))) for t, m in ((0, 1), (14, 0), (28, -1), (42, 0), (56, 1))],
            "bounce": [(t, up(**{**hop(z, 34 if z > 0 else 0), **dict(UpperArm=(-10 * m, -40, 0), LowerArm=(-62, 0, 0), Curl=.6, Head=(-3, 9 * m, 0), Chest=(0, 0, 14 * m), Hips=(0, 0, -8 * m))})) for t, z, m in ((0, .07, 1), (5, -.05, 0), (10, .07, -1), (15, -.05, 0), (20, .07, 1))],
            "nodding": [(t, up(**HANDS["fold"], Head=(9 * k, 0, 0), loc=(.012 * m, 0, -.012 * k), Hips=(0, -2 * m, 0), Step_L=step(.120, -.050, 0, 13, -13 * (1 - k)))) for t, k, m in ((0, 0, 1), (6, 1, 1), (12, 0, 0), (18, 1, -1), (24, 0, 0), (30, 1, 1), (36, 0, 1))],
        },
    }


def fidgets(up, F):
    """Small things that people do for nobody."""
    s2 = lambda *pairs: [(t, up(**k)) for t, k in pairs]
    turn = lambda a, **k: dict(k, Chest=(0, 0, a * .22), Neck=(0, 0, a * .25), Head=(-2, 0, a * .55))
    heels = lambda z: dict(Step=step(.080, 0, 0, 6, 34 * z), loc=(0, -.018 * z, .040 * z))
    return {
        "look": s2((0, {}), (14, turn(44)), (40, turn(46)), (58, turn(-38)), (84, turn(-40)), (104, {})),
        "shade": s2((0, {}), (13, dict(turn(24), Grab_R=BROW, Curl_R=.06)), (34, dict(turn(26), Grab_R=BROW, Curl_R=.06)), (60, dict(turn(-26), Grab_R=BROW, Curl_R=.06)), (78, dict(turn(-28), Grab_R=BROW, Curl_R=.06)), (96, {})),
        "rock": s2((0, {}), (13, dict(heels(1), **BEHIND)), (24, dict(heels(1.1), **BEHIND, Head=(-5, 3, 0))), (36, dict(BEHIND, loc=(0, .016, -.008), Step=step(.080, 0, 0, 6, -12))), (50, dict(heels(1), **BEHIND)), (72, {})),
        "dust": s2((0, {})) + [(9 + 5 * i, up(Grab_L=O(.030 + .012 * m, -.270, -.020 + .045 * m, (-.25, -.85, .4), (-1, .1, .1)), Grab_R=O(.030, -.275, -.020 - .045 * m, (-.25, -.85, .4), (-1, .1, .1)), Curl=.05, Head=(13, 0, 0))) for i, m in enumerate((1, -1, 1, -1, 1))] + s2((36, dict(Grab=O(.16, -.27, -.05, (.1, -.95, .1), (-.2, 0, 1)), Curl=.05, Head=(10, 0, 0))), (52, {})),
        "glasses": s2((0, {}), (12, dict(Grab_R=HD(.010, -.185, -.030, (-.15, .30, .95), (-.60, .75, 0)), Curl_R=PINCH, Head=(6, 0, 0))), (20, dict(Grab_R=HD(.010, -.185, -.018, (-.15, .30, .95), (-.60, .75, 0)), Curl_R=PINCH, Head=(-3, 0, 0), Neck=(5, 0, 0))), (30, dict(Head=(-6, 0, 5), Neck=(8, 0, 0), Chest=(5, 0, 0))), (52, dict(Head=(-6, 0, -5), Neck=(8, 0, 0), Chest=(5, 0, 0))), (68, {})),
        "roll": s2((0, {}), (10, dict(Lift=(13, 0, 0), Chest=(4, 0, 0))), (20, dict(Lift=(7, 0, 0), UpperArm=(16, 4, 0), Chest=(-7, 0, 0))), (30, dict(Lift=(-6, 0, 0))), (40, dict(Head=(2, 19, 0), Neck=(0, 6, 0))), (54, dict(Head=(2, -19, 0), Neck=(0, -6, 0))), (70, {})),
        "knuckles": s2((0, {}), (12, dict(Grab_L=O(.022, -.250, .000, (-.95, -.15, .1), (-.1, .9, .3)), Grab_R=O(.034, -.262, .010, (-.60, -.60, .5), (-.6, .7, 0)), Curl_L=.85, Curl_R=.70, Head=(9, 0, 0))), (19, dict(Grab_L=O(.022, -.270, .010, (-.95, -.15, .1), (-.1, .9, .3)), Grab_R=O(.034, -.282, .020, (-.60, -.60, .5), (-.6, .7, 0)), Curl_L=1, Curl_R=.85, Head=(7, 5, 0), Lift=(6, 0, 0))), (34, dict(Curl=.05, UpperArm=(0, 0, 0), LowerArm=(-34, 0, 0), Hand=(-10, 0, 30))), (48, {})),
        "tug": s2((0, {}), (12, dict(Grab=O(.045, -.165, .135, (-.45, -.05, .88), (-.4, .9, 0)), Curl=.72, Head=(-5, 0, 0))), (18, dict(Grab=O(.055, -.180, .115, (-.45, -.05, .88), (-.4, .9, 0)), Curl=.80, Head=(-7, 4, 5))), (26, dict(Grab=O(.045, -.168, .135, (-.45, -.05, .88), (-.4, .9, 0)), Curl=.75, Head=(-4, -4, -5))), (42, {})),
        "hat": s2((0, {}), (12, dict(Grab_R=HD(.070, -.185, .125, (-.75, .15, .55), (.1, .6, -.8), (1, 0, -.5)), Curl_R=.55, Head=(7, 0, 0))), (22, dict(Grab_R=HD(.090, -.170, .120, (-.75, .15, .55), (.1, .6, -.8), (1, 0, -.5)), Curl_R=.55, Head=(4, -5, 6))), (34, dict(Grab_R=HD(.070, -.185, .125, (-.75, .15, .55), (.1, .6, -.8), (1, 0, -.5)), Curl_R=.55, Head=(5, 3, 0))), (50, {})),
        "moustache": s2((0, {}), (12, dict(Grab_R=HD(.028, -.155, -.075, (-.35, .30, .88), (-.70, .60, -.1)), Curl_R=PINCH, Head=(-3, 5, 0))), (22, dict(Grab_R=HD(.060, -.150, -.062, (-.20, .30, .92), (-.80, .45, -.1)), Curl_R=PINCH, Head=(-5, 6, 3))), (32, dict(Grab_R=HD(.030, -.155, -.075, (-.35, .30, .88), (-.70, .60, -.1)), Curl_R=PINCH, Head=(-3, 5, 0))), (42, dict(Grab_R=HD(.062, -.150, -.060, (-.20, .30, .92), (-.80, .45, -.1)), Curl_R=PINCH, Head=(-5, 7, 4))), (58, {})),
        "brow": s2((0, {}), (12, dict(Grab_R=HD(.095, -.165, .050, (-.90, .15, .3), (.1, .55, -.8), (1, 0, -.6)), Curl_R=.35, Head=(3, 0, 6))), (24, dict(Grab_R=HD(-.020, -.175, .055, (-.90, .15, .3), (.1, .55, -.8), (1, 0, -.6)), Curl_R=.35, Head=(0, 0, -8), Chest=(-3, 0, 0))), (33, dict(UpperArm=(-6, 2, 0), LowerArm=(-22, 0, 0), Curl=.05, Lift=(-5, 0, 0), Head=(3, 0, 0))), (46, {})),
        "kick": s2((0, {}), (9, dict(Step_L=step(.085, .160, .060, 6, 40), Head=(20, 0, 4), loc=(-.045, .010, -.012), UpperArm=(0, 2, 0))), (14, dict(Step_L=step(.075, -.300, .070, 6, -8), Head=(17, 0, 4), loc=(-.045, .020, -.004), Chest=(-3, 0, -6), UpperArm=(4, -6, 0))), (22, dict(Step_L=step(.080, -.200, .030, 6, 0), Head=(4, 0, 5), loc=(-.040, .010, -.004))), (32, dict(Head=(-4, 0, 6))), (56, {})),
        "tap": s2((0, {})) + [(6 + 6 * i, up(Step_L=step(.120, -.070, 0, 15, -20 * (i % 2)), Head=(3, 6, 7), loc=(-.026, .004, -.010))) for i in range(8)] + s2((62, {})),
        "balance": s2((0, {}), (12, dict(Step_L=step(.060, -.090, .200, 6, 10, (.3, -1, 0)), UpperArm=(0, -52, 0), LowerArm=(-8, 0, 0), Curl=.02, loc=(-.064, 0, 0), Chest=(0, 4, 0), Head=(9, 0, 0))), (24, dict(Step_L=step(.075, -.110, .220, 6, 10, (.3, -1, 0)), UpperArm_L=(0, -40, 0), UpperArm_R=(0, 64, 0), Curl=.02, loc=(-.060, 0, -.006), Chest=(0, -8, 0), Head=(4, 7, 0))),
                      (36, dict(Step_L=step(.060, -.090, .200, 6, 10, (.3, -1, 0)), UpperArm_L=(0, -62, 0), UpperArm_R=(0, 42, 0), Curl=.02, loc=(-.066, 0, 0), Chest=(0, 8, 0), Head=(4, -7, 0))), (46, dict(Step_L=step(.120, -.060, 0, 8), loc=(.01, 0, -.035))), (60, {})),
        "count": s2((0, {}), (12, SHAPES["count"]), (20, dict(SHAPES["count"], Curl_R=(.22, .80, .88, .90, .6))), (28, SHAPES["count"]), (36, dict(SHAPES["count"], Curl_R=(.22, .80, .88, .90, .6))), (44, SHAPES["count"]), (56, dict(Head=(-9, 6, 5))), (74, {})),
        "pouch": s2((0, {}), (13, dict(Grab_R=_g(.150, -.110, -.245, (1, .5, 0), (-.35, -.30, -.88), (-.75, .65, 0)), Curl_R=.35, Head=(20, 0, -14), Chest=(4, 0, -5))), (22, dict(Grab_R=_g(.150, -.115, -.225, (1, .5, 0), (-.35, -.30, -.88), (-.75, .65, 0)), Curl_R=.60, Head=(21, 0, -15), Chest=(4, 0, -5))), (31, dict(Grab_R=_g(.150, -.110, -.245, (1, .5, 0), (-.35, -.30, -.88), (-.75, .65, 0)), Curl_R=.20, Head=(20, 0, -14), Chest=(4, 0, -5))), (46, {})),
        "braid": s2((0, {}), (13, dict(HANDS["braid"], Head=(9, 8, 6))), (26, dict(HANDS["braid"], Curl_R=.4, Head=(11, 9, 8))), (39, dict(HANDS["braid"], Curl_R=.7, Head=(8, 8, 6))), (52, dict(HANDS["braid"], Curl_R=.4, Head=(10, 9, 4))), (70, {})),
        "swish": s2((0, {})) + [(12 + 11 * i, up(**HANDS["skirt"], Hips=(0, 0, 19 * m), Chest=(0, 0, -8 * m), Head=(9, 5 * m, -4 * m), loc=(.012 * m, 0, -.006))) for i, m in enumerate((1, -1, 1, -1))] + s2((62, {})),
        "ache": s2((0, {}), (18, dict(HANDS["back"], Spine=(-7, 0, 0), Chest=(-9, 0, 0), Head=(-6, 0, 0), Hips=(4, 0, 0), loc=(0, -.035, 0))), (42, dict(HANDS["back"], Spine=(-9, 0, 0), Chest=(-10, 0, 0), Head=(-9, 0, 5), Hips=(5, 0, 0), loc=(0, -.040, 0))), (66, {})),
        "sky": s2((0, {}), (22, dict(Head=(-19, 3, 4), Neck=(-6, 0, 0), Chest=(-5, 0, 0))), (66, dict(Head=(-20, -3, -8), Neck=(-6, 0, 0), Chest=(-6, 0, 0), loc=(.010, 0, 0))), (96, {})),
        "sway": [(t, up(**HANDS["clasp"], loc=(.030 * m, 0, 0), Hips=(0, -3.5 * m, 5 * m), Chest=(-2, 5 * m, -3 * m), Head=(-3, 7 * m, 0))) if m else (t, up()) for t, m in ((0, 0), (16, 1), (38, -1), (60, 1), (82, -1), (104, 0))],
        "listen": s2((0, {}), (13, dict(Grab_R=HD(.120, -.010, -.010, (-.15, .10, 1), (-.35, -.9, 0), (1, .2, -.8)), Curl_R=.22, Head=(3, 10, 14), Chest=(4, 3, 4))), (44, dict(Grab_R=HD(.120, -.010, -.010, (-.15, .10, 1), (-.35, -.9, 0), (1, .2, -.8)), Curl_R=.22, Head=(0, 12, 19), Chest=(5, 3, 5))), (62, {})),
        "smell": s2((0, {}), (18, dict(Head=(-9, 0, 0), Chest=(-8, 0, 0), Lift=(6, 0, 0))), (34, dict(Head=(-11, 4, 0), Chest=(-9, 0, 0), Lift=(7, 0, 0))), (54, dict(Head=(5, 3, 0), Chest=(2, 0, 0), Lift=(-3, 0, 0))), (74, {})),
        "flex": s2((0, {}), (12, dict(Grab_R=_g(.215, -.120, .200, (1, .1, -.35), (-.35, .05, .93), (-.6, .8, 0)), Curl_R=1, Head=(4, 0, -24))), (22, dict(Grab_R=_g(.200, -.110, .215, (1, .1, -.35), (-.45, .05, .88), (-.6, .8, 0)), Curl_R=1, Head=(6, 0, -26), Lift=(4, 0, 0))), (32, dict(Grab_R=_g(.215, -.120, .200, (1, .1, -.35), (-.35, .05, .93), (-.6, .8, 0)), Curl_R=1, Head=(4, 0, -24))), (48, {})),
        "sleeve": s2((0, {}), (12, dict(Grab_L=O(.060, -.270, -.030, (-.55, -.80, .2), (-.5, .2, .8)), Curl_L=.3, Grab_R=O(-.110, -.245, -.050, (-.6, -.6, -.2), (-.2, .5, -.8)), Curl_R=.7, Head=(16, 0, 8))), (22, dict(Grab_L=O(.060, -.270, -.030, (-.55, -.80, .2), (-.5, .2, .8)), Curl_L=.3, Grab_R=O(-.150, -.205, -.070, (-.6, -.6, -.2), (-.2, .5, -.8)), Curl_R=.75, Head=(15, 0, 10))), (40, {})),
        "twirl": [(0, up())] + [(8 + 7 * i, up(Step=step(.045, 0, 0, 5, 42), loc=(.020 * math.sin(i * 1.57), .020 * math.cos(i * 1.57), .055), UpperArm=(0, -34, 0), LowerArm=(-24, 0, 0), Curl=.03, Hips=(0, 0, 26 * math.sin(i * 1.57)), Chest=(-3, 0, 20 * math.sin(i * 1.57 + .8)), Head=(-7, 7 * math.cos(i * 1.57), 14 * math.sin(i * 1.57 + 1.4)))) for i in range(9)] + [(80, up())],
        "bounce": s2((0, {})) + [(5 + 5 * i, up(**heels(1.0 if i % 2 else 0), UpperArm=(0, -8 if i % 2 else 8, 0), LowerArm=(-24, 0, 0), Curl=.4, Head=(-3, 5 * (i % 4 - 1.5), 0))) for i in range(8)] + s2((52, {})),
        "crouch": s2((0, {}), (14, dict(loc=(0, .05, F.drop(.36 * F.k)), Hips=(14, 0, 0), Spine=(16, 0, 0), Chest=(8, 0, 0), Head=(6, 0, 0), Step=step(.120, -.02, 0, 14, 30, (.40, -1, 0)), Grab=grab(.110, -.330, .330, "Root", (.9, .3, 0), fingers=(-.40, -.75, -.4), palm=(-.2, .1, -1)), Curl=.25)),
                    (52, dict(loc=(0, .05, F.drop(.35 * F.k)), Hips=(14, 0, 0), Spine=(17, 0, 0), Chest=(9, 0, 0), Head=(9, 7, 12), Step=step(.120, -.02, 0, 14, 30, (.40, -1, 0)), Grab=grab(.110, -.330, .325, "Root", (.9, .3, 0), fingers=(-.40, -.75, -.4), palm=(-.2, .1, -1)), Curl=.25)), (70, {})),
        "sign": s2((0, {}), (9, dict(Grab=O(.11, -.27, .04, (-.35, -.75, .4), (-.9, .2, 0)), Curl=.1, Head=(5, 0, 0))), (16, dict(Grab_L=O(.05, -.26, .0, (-.3, -.9, .1), (0, 0, 1)), Grab_R=O(.03, -.28, .10, (-.3, -.8, .3), (0, .3, -1)), Curl_L=.0, Curl_R=.35, Head=(6, 4, 0))), (24, dict(Grab=O(.17, -.30, .08, (0, -.6, .8), (0, -.6, .8)), Curl=.0, Head=(-3, -4, 0))), (32, dict(Grab=O(.05, -.27, .03, (-.6, -.6, .4), (-1, 0, 0)), Curl=.6, Head=(3, 0, 0))), (48, {})),
        "yawn": s2((0, {}), (16, dict(Grab_R=MOUTH, Curl_R=.3, Head=(-11, 0, 0), Chest=(-6, 0, 0), Lift=(7, 0, 0))), (36, dict(Grab_R=MOUTH, Curl_R=.3, Head=(-14, 0, 3), Chest=(-8, 0, 0), Lift=(8, 0, 0))), (50, dict(Head=(8, 0, 0), Chest=(4, 0, 0), Lift=(-4, 0, 0))), (68, {})),
        "hands": s2((0, {}), (16, dict(Grab=O(.085, -.285, .0, (-.15, -.92, .25), (-.35, .1, .9)), Curl=.25, Head=(17, 0, 0))), (32, dict(Grab=O(.085, -.285, .0, (-.15, -.92, .25), (.2, -.1, -1)), Curl=.10, Head=(17, 0, 3))), (50, dict(Grab=O(.085, -.285, .0, (-.15, -.92, .25), (-.35, .1, .9)), Curl=.50, Head=(15, 0, 0))), (68, {})),
    }


# --------------------------------------------------------------------- sitting
def sitting(F, kind):
    """On a bench 44 cm high, whatever the length of one's legs."""
    k = F.k
    high = .44 + F.bum                                     # hip joints above the floor
    reach = high - F.shin - .03 * k
    up = max(0.0, (reach - F.h["Foot_L"].z) / k)            # short legs dangle
    st = lambda x, y, yaw=5, pitch=0, z=0.0, knee=(.16, -1, 0): step(x, y, up + z, yaw, pitch, knee)
    lap = lambda x, y, z, f, p: grab(x, y * 1.0, (high + .085 * k) / k + z, "Root", (.8, .6, .1), fingers=f, palm=p)
    base = dict(loc=(0, .10, F.drop(high)), Hips=(-5, 0, 0), Spine=(5, 0, 0), Chest=(3, 0, 0), Head=(-1, 0, 0), Step_L=st(.105, -.330, 4), Step_R=st(.110, -.300, 7))
    ON = ((-.25, -.85, -.42), (-.1, .1, -1))
    s = lambda **d: P(**{**base, **limbs(d)})
    two = lambda a, b, n=90: [(0, a), (n // 2, b), (n, a)]
    if kind == "wide":            # forearms on thighs, hands hanging between the knees
        q = dict(Hips=(6, 0, 0), Spine=(13, 0, 0), Chest=(9, 0, 0), Head=(-13, 0, 0), Step_L=st(.200, -.300, 20, 0, 0, (.55, -1, 0)), Step_R=st(.200, -.280, 20, 0, 0, (.55, -1, 0)),
                 Grab_L=lap(.055, -.330, .035, (-.70, -.45, -.50), (-.2, .7, -.6)), Grab_R=lap(.040, -.350, .015, (-.70, -.45, -.50), (-.2, .7, -.6)), Curl=.42)
        return two(s(**q), s(**{**q, "Head": (-9, 0, 8), "Chest": (7.5, 0, 0)}), 120)
    if kind == "lap":             # upright, ankles crossed, hands in the lap
        q = dict(Hips=(-2, 0, 0), Spine=(2, 0, 0), Chest=(-1, 0, 0), Head=(2, 3, 0), Step_L=st(.010, -.315, 4), Step_R=st(.034, -.385, 14, 12), Grab_L=lap(.030, -.190, .030, (-.90, -.30, -.1), (0, .1, 1)), Grab_R=lap(.026, -.200, .055, (-.90, -.30, -.1), (0, .2, -1)), Curl=.25)
        return two(s(**q), s(**{**q, "Head": (4, 5, -5), "Chest": (-2, 0, 0)}), 110)
    if kind == "ankle":           # one ankle on the other knee, leaning back on an arm
        z = (high + .02 * k) / k
        q = dict(Hips=(-13, 0, 0), Spine=(2, 0, 0), Chest=(2, 0, -5), Head=(6, 0, 6), Step_L=st(.120, -.330, 8), Step_R=ankle(-.065, -.300, z + .070, 62, 0, (1, -.35, .15)),
                 Grab_L=grab(.260, .170, high / k - .070, "Root", (.6, .9, .1), fingers=(.55, .30, -.6), palm=(0, 0, -1)), Curl_L=.08, Grab_R=lap(.150, -.260, .120, (-.55, -.80, -.1), (-.2, .1, -1)), Curl_R=.25)
        return two(s(**q), s(**{**q, "Head": (3, 4, -7), "Step_R": ankle(-.065, -.302, z + .076, 66, -8, (1, -.35, .15))}), 80)
    if kind == "swing":           # legs that do not reach the floor, and know it
        keys = []
        for t, m in ((0, 1), (12, 0), (24, -1), (36, 0), (48, 1)):
            keys.append((t, s(Hips=(3, 0, 0), Spine=(4, 0, 0), Chest=(2, 3 * m, 0), Head=(-5, 5 * m, 3 * m), Step_L=st(.080, -.330 - .120 * m, 4, 8 - 20 * m, .055 + .025 * m), Step_R=st(.080, -.330 + .120 * m, 4, 8 + 20 * m, .055 - .025 * m),
                            Grab=grab(.155, -.050, high / k - .010, "Root", (.6, .9, .1), fingers=(-.05, -.80, -.55), palm=(0, 0, -1)), Curl=.30)))
        return keys
    if kind == "knees":           # both hands on the knees, back straight
        q = dict(Hips=(1, 0, 0), Spine=(3, 0, 0), Chest=(1, 0, 0), Head=(-3, 0, 0), Step_L=st(.140, -.290, 10, 0, 0, (.3, -1, 0)), Step_R=st(.140, -.285, 10, 0, 0, (.3, -1, 0)), Grab=lap(.135, -.300, .020, (-.10, -.85, -.50), (-.1, .1, -1)), Curl=.30)
        return two(s(**q), s(**{**q, "Head": (1, 4, 6), "Chest": (-1, 0, 0)}), 100)
    if kind == "belly":           # leaning back, hands on what lunch was
        q = dict(HANDS["belly"], Hips=(-15, 0, 0), Spine=(5, 0, 0), Chest=(4, 0, 0), Head=(5, 0, 0), Step_L=st(.170, -.420, 18, -14), Step_R=st(.150, -.350, 14))
        return two(s(**q), s(**{**q, "Chest": (1.5, 0, 0), "Head": (8, 0, 5)}), 130)
    if kind == "stool":           # turned sideways, a hand on one knee, an elbow out
        q = dict(Hips=(-3, 0, 9), Spine=(4, 0, -3), Chest=(0, 0, -5), Head=(-2, -3, -3), Step_L=st(.130, -.340, 10), Step_R=st(.150, -.150, 22, 34, 0, (.45, -1, 0)), Grab_L=lap(.130, -.300, .020, (-.20, -.85, -.45), (-.1, .1, -1)), Curl_L=.3, Grab_R=HIP, Curl_R=.35)
        return two(s(**q), s(**{**q, "Head": (1, -4, 9), "Chest": (-2, 0, -4)}), 96)
    if kind == "side":            # knees together, slanted, hands on one another
        q = dict(Hips=(-2, 0, -9), Spine=(2, 2, 4), Chest=(-1, 2, 5), Head=(1, 6, 3), Step_L=st(-.030, -.350, -6), Step_R=st(.130, -.340, 18, 10), Grab_L=lap(.030, -.215, .050, (-.85, -.40, -.2), (0, .1, -1)), Grab_R=lap(.050, -.200, .030, (-.85, -.40, -.2), (0, .1, -1)), Curl=.20)
        return two(s(**q), s(**{**q, "Head": (-3, 8, -4), "Chest": (-2.4, 3, 5)}), 104)
    q = dict(Grab=lap(.100, -.265, .025, *ON), Curl=.20)
    return two(s(**q), s(**{**q, "Chest": (1, 0, 0), "Head": (0, 0, 4)}))


# ================================================================== the people
W = dict
MANNERS = {
    # Never quite still. One thumb under the strap, the other hand always about to say something.
    "sym": W(post={}, legs="loose", stand=("easy", "pocket", "strap"), tempo=1.0, sit="stool", life=(1.0, 1.0, 1.0),
             walk=W(speed=1.45, frames=24, swing=27, lift=.056, bob=.016, bounce=.5, sway=.018),
             run=W(), talk=("open rest finger open yes", "strap_ wide side low open", "count count heart rest"),
             own=W(shrug="one", nod="twice", laugh="back", sad="hang", think="chin", stretch="high", scratch="nose", cheer="jump", clap="front", facepalm="palm"), fid=("look", "kick", "tug", "balance", "sky")),
    # Weighs nothing and is curious about everything. Walks as if the ground might wake up.
    "vima": W(post={}, legs="loose", stand=("soft", "braid", "wings"), tempo=1.12, sit="side", life=(1.25, .8, 1.3),
              walk=W(speed=1.30, frames=26, swing=13, lift=.046, sway=.022, bob=.014, roll=1.0, width=.040, toes=6, heel=6, push=56, arms=5, bent=-18, hand=14, nod=1),
              run=W(frames=17, stride=2.7, swing=22, fold=-30, high=1.15, spread=-34, lean=-3), talk=("rest heart low side", "ball open wide side", "lifted rest heart up"),
              own=W(shrug="sleeves", wave="small", point="palm", nod="tilt", bow="curtsy", laugh="hand", sad="hug", think="behind", facepalm="both", stretch="side", scratch="ear", cheer="fists", clap="high", sing="heart", dance="arms"), fid=("sky", "sway", "twirl", "smell", "hands")),
    # Upright, unhurried, hands folded. Saves movement for when it is needed.
    "maya": W(post=W(Chest=(-2, 0, 0), Head=(2, 0, 0)), legs="close", stand=("clasp", "sleeves", "chest"), tempo=1.18, sit="lap", life=(.85, .8, .7),
              walk=W(speed=1.25, frames=27, swing=0, lift=.034, bob=.007, sway=.008, roll=.55, width=.042, toes=6, carry="clasp", stoop=-1),
              run=W(frames=16, stride=2.5, swing=26, high=.72, lean=-4, carry="skirt"), talk=("clasped present yes rest", "clasped pinch side clasped", "sleeved present lean clasped"),
              own=W(shrug="sleeves", wave="raise", point="palm", nod="slow", shake="slow", bow="palms", laugh="hand", sad="shawl", think="temple", facepalm="bridge", stretch="side", scratch="ear", cheer="quiet", clap="slow", sing="sway", dance="sway"), fid=("smell", "sleeve", "pouch", "sky", "sway")),
    # Everything he has ever carried is still on his shoulders. Moves once, and means it.
    "father": W(post=W(Spine=(2, 0, 0), Chest=(5, 0, 0), Neck=(3, 0, 0), Head=(-4, 0, 0), Lift=(-3, 0, 0)), legs="planted", stand=("heavy", "belt", "one_back"), tempo=1.32, sit="wide", life=(.7, 1.25, .75),
                walk=W(speed=1.15, frames=31, swing=12, lift=.034, sway=.034, bob=.017, roll=1.4, width=.100, toes=13, arms=0, bent=-30, stoop=6, heel=-12, push=36, twist=.55, limp=.35),
                run=W(frames=18, stride=2.45, swing=28, high=.62, fold=-66, lean=5, width=.095, spread=4, roll=1.8, heavy=1.5), talk=("rest low rest yes", "back rest pat rest", "yes rest side rest"),
                own=W(shrug="hm", wave="raise", point="chin", nod="once", shake="slow", bow="stiff", laugh="silent", sad="eyes", think="beard", facepalm="bridge", stretch="back", scratch="nape", cheer="pump", clap="slow", sing="tap", dance="nodding"), fid=("ache", "hands", "beard_", "dust", "look")),
    # Eight, and late for something. Does not walk if skipping is possible.
    "ilo": W(post=W(Chest=(-3, 0, 0), Head=(-4, 0, 0)), legs="pigeon", stand=("proud", "behind", "pockets"), tempo=.76, sit="swing", life=(1.35, .8, 1.5),
             walk=W(speed=1.75, frames=21, swing=46, lift=.150, bob=.012, bounce=.4, roll=1.0, stoop=-3, width=.060, arms=2, bent=-34, duty=.50, hop=.060, twist=1.3, hand=16, push=60),
             run=W(frames=12, stride=2.15, swing=0, high=1.25, carry="wings", lean=8, roll=2.2), talk=("finger huge yes both_ open", "count count count wide", "lean lean finger up"),
             own=W(shrug="drop", wave="both", point="both", nod="quick", shake="body", bow="deep", laugh="back", sad="fists", think="lips", facepalm="hands_up", stretch="tips", scratch="skull", cheer="spin", clap="high", sing="opera", dance="bounce"), fid=("bounce", "balance", "crouch", "kick", "count")),
    # Bent like a branch, quick like a bird. Feet stay near the floor; hands do the travelling.
    "thea": W(post=W(Hips=(5, 0, 0), Spine=(11, 0, 0), Chest=(12, 0, 0), Neck=(-4, 0, 0), Head=(-14, 0, 0), loc=(0, .035, -.030)), legs="close", stand=("shawl", "one_back", "belly"), tempo=1.10, sit="knees", life=(.75, 1.0, .9),
              walk=W(speed=.78, frames=21, swing=0, lift=.012, bob=.005, sway=.020, stoop=26, roll=.8, width=.056, toes=12, duty=.70, heel=-3, push=20, carry="one_back", nod=2.5, sink=.030),
              run=W(frames=13, stride=1.35, swing=0, high=.38, lean=16, carry="skirt"), talk=("shawl finger yes shawl", "pat pat side heart", "shawl lean finger away"),
              own=W(shrug="small", wave="flap", point="jab", nod="body", shake="finger", bow="heart", laugh="knee", sad="shawl", think="temple", facepalm="palm", stretch="back", scratch="ear", cheer="fists", clap="front", sing="sway", dance="sway"), fid=("glasses", "listen", "ache", "hands", "smell")),
    # Rolls along like a loaf on a table. Elbows out, everything warm, everything big.
    "doro": W(post=W(Spine=(-4, 0, 0), Chest=(-4, 0, 0), Head=(5, 0, 0)), legs="planted", stand=("proud", "apron", "belly"), tempo=.95, sit="belly", life=(1.45, 1.35, 1.1),
              walk=W(speed=1.20, frames=20, swing=17, lift=.032, sway=.046, bob=.015, bounce=.4, roll=2.6, width=.100, toes=16, arms=-22, bent=-58, stoop=-6, push=36, heel=-10, twist=1.5, hand=10),
              run=W(frames=13, stride=1.85, swing=20, high=.60, fold=-108, lean=-6, width=.085, spread=-16, roll=2.4), talk=("hips wide hip pat yes", "apron huge heart open", "chop chop hip away"),
              own=W(shrug="big", wave="flap", point="jab", nod="body", shake="finger", bow="heart", laugh="belly", sad="eyes", think="skull", facepalm="both", stretch="yawn", scratch="nose", cheer="clap", clap="big", sing="opera", dance="stomp"), fid=("brow", "dust", "yawn", "smell", "tap")),
    # All leg and no hurry. Leans on things that are not there.
    "kass": W(post=W(Hips=(-3, 0, 0), Spine=(-4, 0, 0), Chest=(3, 0, 0), Neck=(3, 0, 0), Head=(-2, 3, 0)), legs="jaunty", stand=("pocket", "belt", "fold"), tempo=1.02, left=True, sit="ankle", life=(1.3, 1.0, 1.35),
              walk=W(speed=1.55, frames=25, swing=24, lift=.060, sway=.036, bob=.022, bounce=.8, roll=2.0, width=.042, stoop=-8, toes=17, carry="pocket", hand=20, twist=1.4, nod=2, bent=-12),
              run=W(frames=18, stride=3.3, swing=34, high=.95, lean=-7, fold=-50, spread=-6, roll=1.5), talk=("wide pocket present away", "ball pinch huge side", "heart wide up rest"),
              own=W(shrug="big", wave="hat", point="sweep", nod="tilt", shake="hand", bow="flourish", laugh="knee", sad="away", think="chin", facepalm="sky", stretch="yawn", scratch="nape", cheer="arms", clap="slow", sing="opera", dance="jig"), fid=("hat", "moustache", "pouch", "shade", "tap")),
    # Short distances, straight lines. Puts each foot down as if to test the floor.
    "petra": W(post=W(Chest=(-3, 0, 0), Neck=(2, 0, 0), Head=(3, 0, 0), Lift=(-2, 0, 0)), legs="planted", stand=("fold", "proud", "heavy"), tempo=.84, left=True, sit="wide", life=(.6, 1.0, .6),
               walk=W(speed=1.45, frames=22, swing=22, lift=.062, sway=.030, bob=.020, roll=1.2, width=.092, toes=11, arms=-6, bent=-34, stoop=3, heel=-26, push=34, twist=.9, hand=0),
               run=W(frames=14, stride=2.6, swing=50, high=.85, fold=-96, lean=7, width=.075, spread=2, roll=1.2), talk=("folded yes folded chop", "chop folded back folded", "hips finger yes hips"),
               own=W(shrug="hm", wave="salute", point="arm", nod="once", shake="hand", bow="stiff", laugh="silent", sad="fists", think="folded", facepalm="bridge", stretch="roll", scratch="nape", cheer="pump", clap="slow", sing="tap", dance="nodding"), fid=("roll", "knuckles", "flex", "brow", "dust")),
    # Speaks with all of herself. Walks to a tune nobody else can hear, and neither can she.
    "rhea": W(post=W(Chest=(-2, 0, 0), Head=(0, 3, 0)), legs="toe", stand=("one_hip", "braid", "skirt"), tempo=.88, sit="side", life=(1.3, 1.0, 1.4),
              walk=W(speed=1.40, frames=21, swing=30, lift=.066, sway=.030, bob=.024, bounce=1.1, roll=2.0, width=.040, toes=5, arms=-9, bent=-26, hand=24, twist=1.5, push=58, tiltw=3),
              run=W(frames=14, stride=2.3, swing=30, high=1.05, carry="one_skirt", lean=0, roll=1.8), talk=("rest wide pinch ball", "count huge heart side", "lifted finger wide yes"),
              own=W(shrug="big", wave="high", point="sweep", nod="quick", shake="hand", bow="curtsy", laugh="clap", sad="hug", think="lips", facepalm="sky", stretch="side", scratch="ear", cheer="clap", clap="hands", sing="sway", dance="arms"), fid=("sign", "swish", "braid", "twirl", "hands")),
    # Four hundred years of good posture. Seems to be moved rather than to move.
    "sava": W(post=W(Chest=(-4, 0, 0), Neck=(-1, 0, 0), Head=(4, 0, 0)), legs="even", stand=("sleeves", "present", "clasp"), tempo=1.42, sit="lap", life=(.55, .7, .45),
              walk=W(speed=1.10, frames=19, swing=0, lift=.014, bob=.002, sway=.003, roll=.12, width=.036, duty=.66, heel=-4, push=22, carry="sleeves", twist=.25, stoop=-3),
              run=W(frames=13, stride=1.9, swing=0, high=.45, lean=-6, carry="skirt", roll=.4), talk=("sleeved present yes sleeved", "present up present sleeved", "clasped side heart clasped"),
              own=W(shrug="sleeves", wave="royal", point="palm", nod="slow", shake="slow", bow="palms", laugh="low", sad="away", think="behind", facepalm="bridge", stretch="side", scratch="ear", cheer="quiet", clap="slow", sing="heart", dance="arms"), fid=("sky", "look", "hands", "smell", "sway")),
    # On tiptoe since birth. The air holds half the weight, and Nim forgets which half.
    "nim": W(post=W(Chest=(-2, 0, 0), Head=(-3, 0, 0)), legs="tips", stand=("wings", "behind", "wrist"), tempo=.80, left=True, sit="swing", life=(1.7, .75, 1.8),
             walk=W(speed=1.35, frames=22, swing=8, lift=.110, bob=.020, bounce=.6, sway=.012, roll=.8, width=.030, tip=30, heel=30, push=62, arms=-40, bent=-10, hand=26, duty=.54, hop=.030, nod=3, tiltw=4),
             run=W(frames=15, stride=2.7, swing=16, high=1.2, spread=-62, fold=-16, lean=4, roll=1.6), talk=("huge side lifted rest", "wide up wide yes", "lean pinch lean huge"),
             own=W(shrug="drop", wave="both", point="both", nod="quick", shake="body", bow="deep", laugh="hand", sad="hug", think="skull", facepalm="hands_up", stretch="tips", scratch="skull", cheer="spin", clap="high", sing="opera", dance="bounce"), fid=("twirl", "balance", "bounce", "crouch", "sky")),
    # Hands behind his back, counting his steps. Stops to look at things.
    "oru": W(post=W(Spine=(3, 0, 0), Chest=(5, 0, 0), Neck=(4, 0, 0), Head=(-5, 0, 0)), legs="third", stand=("behind", "wrist", "chest"), tempo=1.25, sit="knees", life=(.8, .9, .8),
             walk=W(speed=1.05, frames=28, swing=0, lift=.040, bob=.009, sway=.014, roll=.7, stoop=10, width=.058, toes=19, carry="behind", heel=-28, push=34, nod=3.5, twist=.5, duty=.64),
             run=W(frames=16, stride=2.15, swing=22, high=.70, fold=-74, lean=9, width=.06), talk=("behind side behind yes", "pinch lifted rest behind", "heart low heart rest"),
             own=W(shrug="small", wave="small", point="palm", nod="slow", shake="slow", bow="heart", laugh="low", sad="away", think="behind", facepalm="palm", stretch="back", scratch="beard", cheer="quiet", clap="slow", sing="sway", dance="nodding"), fid=("rock", "moustache", "sleeve", "listen", "sky")),
    # Knows exactly how that skirt falls. One hip arrives before the other.
    "bel": W(post=W(Spine=(-2, 0, 0), Chest=(-5, 0, 0), Head=(3, 3, 0)), legs="toe", stand=("skirt", "one_hip", "soft"), tempo=1.12, sit="side", life=(1.05, 1.0, 1.1),
             walk=W(speed=1.30, frames=26, swing=20, lift=.044, bob=.011, sway=.030, roll=2.7, width=.008, stoop=-5, toes=7, carry="one_skirt", hand=20, twist=1.7, push=54, arms=-2),
             run=W(frames=15, stride=2.45, swing=0, high=.85, lean=-7, carry="skirt", roll=1.8), talk=("hip away side hip", "heart present up rest", "wide pinch hip yes"),
             own=W(shrug="one", wave="royal", point="sweep", nod="tilt", shake="finger", bow="curtsy", laugh="low", sad="hug", think="folded", facepalm="sky", stretch="side", scratch="nape", cheer="arms", clap="high", sing="opera", dance="sway"), fid=("swish", "braid", "sway", "sleeve", "look")),
    # A hill that has decided to come along. Everything arrives a moment later than he does.
    "hask": W(post=W(Hips=(-3, 0, 0), Spine=(-6, 0, 0), Chest=(-3, 0, 0), Neck=(3, 0, 0), Head=(5, 0, 0)), legs="planted", stand=("belly", "proud", "belt"), tempo=1.30, sit="belly", life=(1.1, 1.6, .9),
              walk=W(speed=1.30, frames=33, swing=15, lift=.042, sway=.052, bob=.020, roll=2.0, width=.130, toes=21, arms=-14, bent=-28, stoop=-8, heel=-18, push=36, twist=1.1, hand=6),
              run=W(frames=20, stride=2.75, swing=26, high=.60, fold=-60, lean=-4, width=.125, spread=-12, roll=2.6, heavy=1.9), talk=("belly wide belly yes", "huge back heart pat", "hips open wide side"),
              own=W(shrug="big", wave="high", point="arm", nod="body", shake="slow", bow="heart", laugh="belly", sad="hang", think="beard", facepalm="sky", stretch="yawn", scratch="belly", cheer="arms", clap="big", sing="opera", dance="stomp"), fid=("beard_", "rock", "yawn", "tap", "sky")),
}
for _s in SHAPES.values():                      # hands that talk are never flat
    for _c in ("Curl", "Curl_L", "Curl_R"):
        if _c in _s and not isinstance(_s[_c], tuple) and _s[_c] < .14:
            _s[_c] = .14
SHAPES["both_"] = SHAPES["ball"]
SHAPES["strap_"] = HANDS["strap"]


def _looks():
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    import folk_looks
    return folk_looks


OWN = dict(shrug="one sleeves hm drop small big", nod="twice tilt slow once quick body", laugh="back hand silent knee belly clap low", sad="hang hug eyes fists away", think="chin behind temple lips skull folded",
           stretch="high side back tips yawn roll", scratch="nose ear nape skull", cheer="jump fists quiet pump spin clap arms", clap="front high slow big hands", facepalm="palm both bridge hands_up sky",
           wave="small raise both flap salute high royal", point="palm chin both jab sweep arm", bow="curtsy palms stiff deep heart flourish", shake="slow body finger hand", sing="heart sway tap opera", dance="arms sway nodding bounce stomp jig")
SAYS = ("rest open low chop lifted pinch heart wide huge ball count finger away hip yes side lean pat up both_ present").split()


def folk(who):
    """Whoever is described in art/folk_looks.py: their own walk, stance and fidgets are written down there, the rest is
    dealt out so that no two neighbours in the list get the same card."""
    L = _looks()
    m, i = L.FOLK[who]["moves"], L.ORDER.index(who)
    quick, big = m["tempo"] < .95, m.get("bounce", 0) + m.get("roll", 0) * .4 > 1.0
    r = random.Random(who)
    walk = {k: v for k, v in m.items() if k in ("speed", "frames", "swing", "lift", "sway", "bob", "bounce", "stoop", "roll", "width", "toes", "arms", "bent", "hand", "nod", "duty", "push", "twist", "carry", "hop", "tip", "limp", "tiltw")}
    walk.setdefault("frames", max(18, round(31 - walk["speed"] * 5.5 + (m["tempo"] - 1) * 4)))
    walk.setdefault("swing", 12 + walk["speed"] * 9)
    walk.setdefault("toes", r.choice((3, 7, 11, 15)))
    if walk.get("carry", "swing") != "swing":
        walk["swing"] = 0
    talk = []
    for k in range(3):
        first = r.sample(SAYS, 4 + quick)
        talk.append(" ".join(first))
    own = {}
    for k, (g, kinds) in enumerate(OWN.items()):
        kinds = kinds.split()
        own[g] = kinds[(i * (1 + k % 3) + k + (i // len(kinds))) % len(kinds)]
    if L.FOLK[who]["b"] in ("lad", "tall", "man", "bear", "round", "elder") and own["bow"] == "curtsy":
        own["bow"] = "stiff"
    post = W(Chest=(m.get("post", 0) * .6 - 2, 0, 0), Spine=(m.get("post", 0) * .5, 0, 0), Head=(-m.get("post", 0) * .7 + 1, r.choice((-2, 0, 2)), 0))
    return W(post=post, legs=m["legs"], stand=m["stand"], tempo=m["tempo"], left=i % 5 == 2, sit=m["sit"], life=(1.3 if big else .95, 1.0 + (m["tempo"] - 1) * .8, 1.25 if big else .85), walk=W(**walk),
             run=W(frames=max(12, round(walk["frames"] * .66)), stride=1.75 + walk["speed"] * .65, swing=20 + walk["speed"] * 12, high=.65 + .2 * quick + .12 * big, lean=r.choice((0, 3, 6)), roll=1 + .6 * big),
             talk=tuple(talk), own=W(**own), fid=m["fid"])


def of(who):
    if who not in MANNERS and who in _looks().FOLK:
        MANNERS[who] = folk(who)
    return MANNERS.get(who, MANNERS["sym"])


def standing(m, hands):
    """A whole stance: posture, legs, hands."""
    w = plus(LEGS[m["legs"]], dict(Spine=(0, -m.get("cocked", 1) * LEGS[m["legs"]]["Hips"][1] * .8, -LEGS[m["legs"]]["Hips"][2] * .4), Chest=(-1, -LEGS[m["legs"]]["Hips"][1] * .6, -LEGS[m["legs"]]["Hips"][2] * .4), Head=(1, LEGS[m["legs"]]["Hips"][1] * .5, 0)), m["post"])
    w.update(limbs(HANDS[hands]))
    return w


def personal(F, who, out, seed=7):
    """Replaces what everybody has in common by what is theirs alone."""
    m = of(who)
    rnd = random.Random(who)
    ease = standing(m, "hang" if m["stand"][0] != "heavy" else "heavy")
    TR = ("Hips", "Spine", "Chest", "Neck", "Head", "loc", "Lift")

    def up(**k):
        k = limbs(k)
        a = dict(ease)
        if any(b in k for b in ("Step_L", "Step_R")):               # they said where the feet go
            for b in ("loc", "Hips"):
                a[b] = m["post"].get(b, (0, 0, 0))
        for b, r in k.items():
            a[b] = tuple(x + y for x, y in zip(a.get(b, (0, 0, 0)), r)) if b in TR else r
        return P(**a)
    left = m.get("left", False)
    side = (lambda keys: [(t, flip(p)) for t, p in keys]) if left else (lambda keys: keys)
    slow = lambda keys, k=1.0: [(round(t * m["tempo"] * k), p) for t, p in keys]
    own = m["own"]
    for name, kinds in gestures(up, F).items():
        want = own.get(name.replace("_loop", ""), next(iter(kinds)))
        keys = kinds.get(want)
        if keys:
            keys = slow(keys)
            # A gesture that starts on one side and ends at rest has to rest the way its owner does.
            out[name] = [(t, flip(p) if left and 0 < i < len(keys) - 1 else p) for i, (t, p) in enumerate(keys)] if not name.endswith("_loop") else side(keys)
        elif name in ("cheer",):
            out[name] = slow(out[name])
    small = fidgets(up, F)
    beard = gestures(up, F)["scratch"]["beard"]
    for i, f in enumerate(m["fid"]):
        keys = slow(beard if f == "beard_" else small[f])
        out[f"fid{i + 1}"] = [(t, flip(p) if left and 0 < j < len(keys) - 1 else p) for j, (t, p) in enumerate(keys)]

    # Three ways to stand. The weight wanders, and no two people let it wander alike.
    for i, h in enumerate(m["stand"]):
        s = standing(m, h)
        cock = LEGS[m["legs"]]["Hips"][1]
        n, sw = m["life"][2], .5 + .5 * m["life"][1]
        keys, t = [(0, P(**s))], 0
        for j in range(4 + i % 2):
            t += round(rnd.uniform(38, 62) / (.6 + .4 * n))
            w = (rnd.uniform(.5, 1.0) if j % 2 else rnd.uniform(-.2, .25)) * n
            a = rnd.uniform(-1, 1)
            keys.append((t, P(**plus(s, dict(loc=(.034 * w, rnd.uniform(-.004, .004), .003 * a), Hips=(0, -(3.4 + cock) * w, -5 * w), Spine=(0, 2.6 * w, 2 * w), Chest=(-1.2 * sw * (j % 2), 1.8 * w, 1.6 * w),
                                               Head=(rnd.uniform(-3, 3), -2 * w + rnd.uniform(-2, 2), rnd.uniform(-9, 9) * min(1.3, n)))))))
        t += round(48 / (.6 + .4 * n))
        keys.append((t, P(**s)))
        out[("idle_loop", "idle2_loop", "idle3_loop")[i]] = side(keys)

    # Three ways to talk.
    rest = {b: r for b, r in limbs(HANDS[m["stand"][0]]).items()} if m["stand"][0] in ("clasp", "sleeves", "behind", "fold", "belly", "shawl") else {}
    for i, words in enumerate(m["talk"]):
        keys, t = [], 0
        for j, w in enumerate(words.split()):
            sh = dict(rest, **limbs(SHAPES[w])) if w in ("rest", "yes", "side", "back") else SHAPES[w]
            keys.append((t, up(**sh)))
            t += round(rnd.uniform(11, 15) * m["tempo"])
            keys.append((t, up(**{**limbs(sh), "Head": tuple(a + b for a, b in zip(sh.get("Head", (0, 0, 0)), (rnd.uniform(-1, 5), rnd.uniform(-4, 4), rnd.uniform(-7, 7))))})))      # and it stays there for a word
            t += round(rnd.uniform(8, 13) * m["tempo"])
        keys.append((t, keys[0][1]))
        out[("talk_loop", "talk2_loop", "talk3_loop")[i]] = side(keys)
    if who != "vima":
        out["sit_loop"] = side(sitting(F, m["sit"]))
    out.pop("glance", None), out.pop("rock", None)            # fid1 to fid5 took their place
    out["glance"] = slow(small["look"])
    out["rock"] = slow(small["rock"])
    return out
