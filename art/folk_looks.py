"""What the people of Upper Lane and Lower Green look like: nothing but data.

art/blender/folk.py sews them, art/make_faces.py paints their eyes, art/blender/manners.py makes them move.
Who they are and what they do all day is in scripts/core/folk.gd, what they say in dialogue/folk_*.dlg.
"""

# --------------------------------------------------------------------- bodies to start from
BODIES = {
    "lad": dict(male=.8, height=1.03, leg=1.05, slim=.88, shoulders=.98, chest=.94, waist=.90, hips=.90),
    "tall": dict(male=.95, height=1.09, leg=1.10, slim=.82, shoulders=.92, chest=.90, waist=.88, hips=.88, neck_len=1.2, neck=.042),
    "man": dict(male=1.0, height=1.05, leg=1.0, slim=.98, shoulders=1.10, chest=1.05, waist=1.0, hips=.96, belly=.15),
    "bear": dict(male=1.0, height=1.13, leg=.96, torso=1.06, slim=1.16, shoulders=1.34, chest=1.22, deep=1.16, waist=1.10, hips=1.05, upper=1.30, fore=1.28, hand=1.22, foot=1.14, neck=.064, traps=.8),
    "round": dict(male=.9, height=.98, leg=.90, torso=1.03, belly=.85, slim=1.14, shoulders=1.08, chest=1.14, deep=1.16, waist=1.32, hips=1.18, hand=1.1, foot=1.08, neck=.056),
    "elder": dict(male=.95, height=.94, leg=.96, torso=.96, slim=.84, shoulders=.90, chest=.90, waist=1.0, hips=.92, belly=.25, hand=1.12, foot=1.10, neck=.043),
    "lass": dict(male=0, height=.97, leg=1.05, slim=.90, shoulders=.88, chest=.92, waist=.84, hips=1.02, bust=.35, hand=.95),
    "lady": dict(male=0, height=1.02, leg=1.07, slim=.92, shoulders=.92, chest=.96, waist=.84, hips=1.10, seat=1.08, bust=.60, neck_len=1.12),
    "strong": dict(male=.35, height=1.09, leg=1.03, slim=1.08, shoulders=1.18, chest=1.10, waist=1.0, hips=1.10, upper=1.24, fore=1.20, bust=.70, hand=1.10),
    "plump": dict(male=.1, height=.95, leg=.92, slim=1.12, shoulders=1.0, chest=1.10, waist=1.22, hips=1.30, seat=1.22, bust=.95, belly=.5, thigh=1.12),
    "gran": dict(male=.1, height=.88, leg=.90, torso=.95, belly=.35, slim=.94, shoulders=.88, chest=1.0, waist=1.12, hips=1.14, bust=.5, neck_len=.8),
    "teen": dict(male=.4, height=.92, leg=1.06, torso=.94, slim=.82, shoulders=.86, chest=.88, waist=.90, hips=.92),
    "kid": dict(male=.4, height=.76, leg=.92, torso=.95, slim=.84, shoulders=.82, chest=.90, waist=1.0, hips=.92, belly=.14, hand=1.08, foot=1.18, neck=.036, neck_len=.85),
    "tot": dict(male=.4, height=.60, leg=.80, torso=1.0, arm=.92, slim=.90, shoulders=.82, chest=.94, waist=1.14, hips=.98, belly=.35, hand=1.12, foot=1.28, neck=.036, neck_len=.70),
}
HEADS = {"lad": .945, "tall": .935, "man": .955, "bear": .985, "round": .985, "elder": .950, "lass": .930, "lady": .920, "strong": .935, "plump": .950, "gran": .955, "teen": .945, "kid": .960, "tot": .985}
FACES = {
    "lad": dict(jaw=.97, chin=.006, wide=.97), "tall": dict(jaw=.92, chin=.014, wide=.93, nose=1.4), "man": dict(jaw=1.08, chin=.008, wide=1.0, nose=1.4, square=.5),
    "bear": dict(jaw=1.16, chin=.008, wide=1.05, nose=1.5, square=.8), "round": dict(jaw=1.12, chin=0, wide=1.08, nose=1.4, cheeks=1.8, full=1.0), "elder": dict(jaw=.98, chin=.010, wide=.95, nose=1.7, cheeks=.9),
    "lass": dict(jaw=.93, chin=0, wide=1.0, nose=.8, cheeks=1.4, full=.5), "lady": dict(jaw=.92, chin=.006, wide=.96, nose=.9, cheeks=1.1), "strong": dict(jaw=1.04, chin=.006, wide=.99, nose=1.0, square=.4),
    "plump": dict(jaw=1.05, chin=-.002, wide=1.06, nose=1.0, cheeks=1.9, full=1.2), "gran": dict(jaw=1.02, chin=0, wide=1.03, nose=1.3, cheeks=1.7, full=.9),
    "teen": dict(jaw=.94, chin=.002, wide=1.0, nose=.8, cheeks=1.3, full=.4), "kid": dict(jaw=.96, chin=-.006, wide=1.06, nose=.7, cheeks=1.6, full=.8), "tot": dict(jaw=.98, chin=-.010, wide=1.10, nose=.6, cheeks=1.9, full=1.1),
}
EYE = {"kid": .0440, "tot": .0460, "teen": .0415, "lass": .0410, "lady": .0390, "lad": .0375, "tall": .0345, "man": .0335, "bear": .0325, "round": .0340, "elder": .0325, "strong": .0370, "plump": .0385, "gran": .0330}

PALE, FAIR, SAND, OLIVE, TAN, BROWN, UMBER = "#fde0cd", "#f6d2b4", "#edc29c", "#dcae84", "#c08a62", "#946042", "#74492f"
FLUSH = {PALE: "#ee8f7a", FAIR: "#e58a6a", SAND: "#dc8260", OLIVE: "#c97752", TAN: "#a85c3c", BROWN: "#7c3a26", UMBER: "#662a1c"}
LINE = {PALE: "#cc8a74", FAIR: "#c98a6c", SAND: "#bd7c5a", OLIVE: "#a86c4c", TAN: "#8a5236", BROWN: "#623422", UMBER: "#4c2618"}

# --------------------------------------------------------------------- the people
# eye: iris, dark, glow.  lids: (style of the eye).  hair: colour, tips.  do: hairdo.  fit: clothes.
# In fit, lengths are metres. flare adds to the radius at the hips, train lifts
# the front of a skirt, gather adds fullness to a sleeve. tail_open is in degrees.
# moves: legs, three things to do with the hands, how they walk, how they sit, how quick they are.
F = dict
FOLK = {
    # ---- The Second Supper, the inn
    "odile": F(b="lady", tweak=F(height=1.04, shoulders=1.06, waist=.98, leg=1.01, hips=1.16, fore=1.07), skin=OLIVE, hair=("#7a2f3c", "#c9606a"), eye=("#c9803a", "#5a2a14", "#ffd890"), lids="sharp", brow=1.0,
               do=F(kind="low_bun", bangs="curtain", long=.9, comb="#e2b04a"),
               fit=F(shirt=("#f7e8d0", .55, "#d9a765"), skirt=("#8c3550", "#6d2742", .34, "#e6c07a"), vest=("#3f4a6c", "#e2b04a"), belt="#5a2f34", boots=("low", "#6d4038"), shawl=None, pouch="#a8683c",
                     flare=.105, pleats=14, train=.048, motif="leaf", sash=.054, lace=True),
               moves=F(legs="jaunty", stand=("one_hip", "apron", "fold"), carry="swing", speed=1.35, sit="side", tempo=.98, twist=1.4, roll=1.8, fid=("dust", "tap", "sway", "brow", "look"))),
    "bram": F(b="round", tweak=F(height=1.01, shoulders=1.16, fore=1.14, leg=.94, neck_len=.91), skin=FAIR, hair=("#c98a3c", "#f0c878"), eye=("#5f8fb8", "#27466a", "#cdeaff"), lids="soft", brow=1.4, rosy=1.3,
              do=F(kind="short", L=.030, bangs="wispy", long=.6, beard=(.040, .8)),
              fit=F(shirt=("#fbf3e2", .62, "#e8dcc4"), trousers=("#6a5a78", "low"), apron=("#e9a58c", "#b8604c"), belt="#b8604c", boots=("low", "#7d5a43"), scarf="#d9584c",
                    room=.025, bib=.108, curve=.048, turnback=.022, scarf_size=1.06, stripe="#ffe2ad"),
              moves=F(legs="planted", stand=("belly", "apron", "heavy"), speed=1.10, sit="belly", tempo=1.12, sway=.044, roll=2.3, bent=-48, fid=("smell", "brow", "sky", "hands", "yawn"))),
    "tamsin": F(b="teen", tweak=F(height=.957, male=0, torso=1.0, hips=1.0, calf=1.06), skin=OLIVE, hair=("#b23a5a", "#ff9aa8"), eye=("#e0a03a", "#6a3414", "#ffe89a"), lids="bright", brow=.9,
                do=F(kind="pony", bangs="spiky", long=1.0, tie="#f2c14e", side=.035),
                fit=F(shirt=("#fff2dc", .34, "#f2c14e"), skirt=("#e2723c", "#c4502f", .62, "#ffe0a0"), vest=("#5a3350", "#f2c14e"), hose="#4a3348", belt="#8a4a34", boots=("mid", "#7a4434"), scarf="#4fa59a",
                      flare=.139, pleats=9, train=.065, motif="sun", sash=.044, scarf_size=1.02, stripe="#e8f8c5"),
                moves=F(legs="loose", stand=("easy", "back", "pockets"), speed=1.60, sit="ankle", tempo=.84, bounce=1.2, bob=.024, swing=32, twist=1.5, fid=("tap", "kick", "sky", "balance", "bounce"))),
    # ---- the school
    "wren": F(b="lady", tweak=F(height=.94, bust=.35, hips=.98, shoulders=.91, neck_len=1.17), skin=PALE, hair=("#5b4636", "#a98a66"), eye=("#7a6ac0", "#33285e", "#dcd2ff"), lids="calm", brow=.8,
              do=F(kind="top_bun", bangs="swept", long=.95, m=-1, pencil=True, glasses="#4a3a4e"),
              fit=F(shirt=("#fdf6ea", 1.0, "#d8c2e0"), skirt=("#5d5a92", "#44406f", .20, "#d9c4ea"), vest=("#8f7fb8", "#efe2c6"), belt="#44406f", boots=("low", "#5a4650"), scarf="#e9b0b8",
                    flare=.073, pleats=16, motif="diamond", turnback=.025, lace=True, scarf_size=.79),
              moves=F(legs="close", stand=("clasp", "chest", "one_back"), carry="clasp", speed=1.35, sit="lap", tempo=.95, bob=.006, sway=.007, fid=("glasses", "sleeve", "count", "look", "hands"))),
    "col": F(b="elder", tweak=F(height=1.03, belly=.1, shoulders=1.08, arm=1.04, calf=.96), skin=SAND, hair=("#8f8a86", "#d9d4cc"), eye=("#6f9a6a", "#2e4a2c", "#d6f0c0"), lids="old", brow=1.5,
             do=F(kind="short", L=.034, bangs=None, line=9, tash=1.2, hat=("cap", "#5f6f52", "#3f4c38")),
             fit=F(shirt=("#d9d2bc", .98, "#b8ae92"), trousers=("#5f6a58", "tall"), vest=("#8a6a42", "#5a4228"), belt="#5a4228", boots=("tall", "#4f3f34"), pouch="#8a5a38",
                   room=.011, motif="leaf", turnback=.026, brass=True),
             moves=F(legs="third", stand=("one_back", "belt", "wrist"), speed=1.12, sit="knees", tempo=1.2, stoop=8, limp=.25, swing=12, fid=("sky", "shade", "hat", "ache", "listen"))),
    # ---- the post office
    "fenn": F(b="lad", tweak=F(height=.995, slim=.84, leg=1.11, torso=.95, calf=1.16, thigh=1.08), skin=FAIR, hair=("#e0762c", "#ffbe6a"), eye=("#3fa0c8", "#174a6e", "#c0f4ff"), lids="bright", brow=1.1, freckles="#c9764a",
              do=F(kind="short", L=.052, kick=.040, bangs="spiky", long=.95, hat=("cap", "#2f5f8a", "#f2c14e")),
              fit=F(shirt=("#fbf0da", .98, "#2f5f8a"), shorts="#3c5a7c", vest=("#3f78a8", "#f2c14e"), hose="#f0e2c8", belt="#8a5a34", boots=("mid", "#8a5a38"), pouch="#b87a44", scarf="#f2c14e",
                    motif="wave", turnback=.019, scarf_size=1.05, stripe="#fff4dd", brass=True),
              moves=F(legs="stride", stand=("belt", "hang", "proud"), speed=1.85, sit="stool", tempo=.72, swing=40, bob=.026, bounce=1.3, frames=19, lean=6, fid=("bounce", "pouch", "look", "kick", "tug"))),
    "agda": F(b="gran", tweak=F(height=.93, slim=.92, shoulders=.93, hips=1.19, arm=.97), skin=PALE, hair=("#c8c0d2", "#f6f0ff"), eye=("#4f86a8", "#1f405c", "#c6ecff"), lids="old", brow=.9,
              do=F(kind="crown", bangs="parted", long=.75),
              fit=F(shirt=("#f3e9f2", 1.0, "#a88ab4"), skirt=("#3f6a78", "#2f5060", .13, "#d8c88a"), vest=("#345a6a", "#d8c88a"), belt="#2a4450", boots=("low", "#4a4048"), shawl=("#c9b4dc", "#a88ab4", "#8f74a0"),
                    flare=.102, pleats=13, motif="leaf", sash=.046, turnback=.021),
              moves=F(legs="even", stand=("sleeves", "clasp", "shawl"), carry="sleeves", speed=.95, sit="lap", tempo=1.15, bob=.004, fid=("smell", "listen", "sleeve", "count", "hands"))),
    # ---- the windmill
    "garrick": F(b="tall", tweak=F(height=1.065, shoulders=1.0, leg=1.04, torso=1.08, arm=1.05, hand=1.08), skin=PALE, hair=("#3c3f52", "#7a809c"), eye=("#8a92a8", "#383e54", "#e2e8f8"), lids="sad", brow=1.5,
                 do=F(kind="swept_back", bangs="curtain", long=1.15, sideburns=True),
                 fit=F(shirt=("#e6e2da", .98, "#c4beb4"), trousers=("#5a5a66", "mid"), coat=("#8a8690", "#5c5a68", .42), belt="#4a4450", boots=("mid", "#4f474c"), scarf="#7c8fb0",
                       room=.026, motif="wave", tail_open=18, tail_extra=.081, scarf_size=1.24, turnback=.024),
                 moves=F(legs="even", stand=("pockets", "hang", "one_back"), speed=1.05, sit="knees", tempo=1.35, stoop=12, swing=10, nod=2, bob=.008, fid=("sky", "yawn", "shade", "ache", "look"))),
    "lunet": F(b="kid", tweak=F(male=0, height=.804, leg=.94, arm=.95, hand=1.05), skin=PALE, hair=("#8fb8e6", "#e6f6ff"), eye=("#6a86e0", "#28346e", "#d6e2ff"), lids="round", brow=.8,
               do=F(kind="twins", bangs="wispy", long=.95, tie="#ffffff", high=True, L=.22),
               fit=F(shirt=("#ffffff", .32, "#8fb8e6"), skirt=("#a9cdf2", "#7fa6d8", .70, "#ffffff"), hose="#eef2fa", belt="#6a86c0", boots=("low", "#6f7898"), scarf="#f2a0b4",
                     flare=.093, pleats=9, petals=6, motif="wave", sash=.035, gather=.025, scarf_size=.72),
               moves=F(legs="tips", stand=("wings", "behind", "braid"), speed=1.45, sit="swing", tempo=.86, tip=14, bob=.022, bounce=1.0, swing=22, hand=18, fid=("twirl", "sky", "balance", "sway", "bounce"))),
    "osk": F(b="bear", tweak=F(height=1.105, leg=.98, waist=1.16, calf=1.10, neck_len=.88), skin=TAN, hair=("#3a2a24", "#7a5a44"), eye=("#8a6a3c", "#3a2814", "#f2d490"), lids="soft", brow=1.4, rosy=1.2,
             do=F(kind="short", L=.036, bangs="spiky", long=.62),
             fit=F(shirt=("#f0e4cc", .30, "#d9c49c"), trousers=("#7a6450", "mid"), braces="#8f4a3a", belt="#6a4434", boots=("mid", "#6a4a38"),
                   room=.028, turnback=.024, guard="both"),
             moves=F(legs="planted", stand=("elbow", "wrist", "heavy"), speed=1.20, sit="wide", tempo=1.18, sway=.040, roll=1.5, width=.11, stoop=4, fid=("crouch", "hands", "smell", "hands", "sway"))),
    # ---- the bee garden
    "mirren": F(b="plump", tweak=F(height=.97, hips=1.16, shoulders=.94, arm=.96, torso=1.05), skin=SAND, hair=("#e2a83c", "#ffe9a0"), eye=("#a8702c", "#4a2a10", "#ffd984"), lids="calm", brow=1.0, rosy=1.2, freckles="#c08050",
                do=F(kind="braid_side", bangs="swept", long=.95, hat=("straw", "#ecd08a", "#d98f2c")),
                fit=F(shirt=("#fffaea", .98, "#f2d27a"), skirt=("#f2c14e", "#d99a2c", .28, "#7a4a24"), apron=("#fff3d6", "#d99a2c"), belt="#7a4a24", boots=("tall", "#8a6240"),
                      flare=.097, pleats=10, motif="diamond", sash=.045, bib=.094, curve=.027, gather=.025),
                moves=F(legs="loose", stand=("soft", "elbow", "present"), speed=1.10, sit="lap", tempo=1.22, bob=.010, sway=.026, swing=14, fid=("listen", "smell", "hands", "sky", "sway"))),
    "tobin": F(b="kid", tweak=F(height=.887, leg=.97, slim=.91, shoulders=.90, fore=1.08), skin=SAND, hair=("#f0b83c", "#fff0a8"), eye=("#5a9a4a", "#244a20", "#d4f4a8"), lids="bright", brow=1.2, freckles="#c08050",
               do=F(kind="short", L=.050, kick=.036, bangs="swept", long=1.0, m=-1),
               fit=F(shirt=("#6f9ac0", .34, "#e6efe8"), shorts="#8a6240", vest=("#4a3a34", "#f2c14e"), belt="#5a3a28", boots=("low", "#6d4a34"), pouch="#b07a3c",
                     motif="sun", turnback=.012, brass=True),
               moves=F(legs="jaunty", stand=("pockets", "fold", "back"), speed=1.65, sit="ankle", tempo=.78, swing=34, bounce=.9, twist=1.4, stoop=-4, fid=("kick", "balance", "tug", "knuckles", "look"))),
    "oona": F(b="lass", tweak=F(height=.93, leg=1.02, hips=1.11, calf=1.10, arm=.97), skin=BROWN, hair=("#4a2c50", "#c080c8"), eye=("#c86aa8", "#5a1f50", "#ffd0ee"), lids="bright", brow=.9, rosy=1.2,
              do=F(kind="curly", size=.92, bangs=None, flowers=("#ffd0e0", "#fff2b8", "#c8b4f4")),
              fit=F(shirt=("#fff6ee", .36, "#f29ab4"), skirt=("#f2a8bc", "#e07a9a", .42, "#fff2b8"), apron=("#cfe6b8", "#6f9a5a"), hose=None, belt="#6f9a5a", boots=("mid", "#8a5a48"),
                    flare=.123, pleats=12, petals=6, motif="leaf", sash=.049, bib=.070, curve=.058, gather=.033),
              moves=F(legs="toe", stand=("wrist", "skirt", "chest"), speed=1.45, sit="side", tempo=.86, bob=.020, bounce=1.0, hand=20, fid=("smell", "braid", "twirl", "sleeve", "sway"))),
    # ---- the joinery and the boat behind it
    "hollis": F(b="man", tweak=F(height=1.0, belly=0, slim=.94, shoulders=1.14, hand=1.10, fore=1.21, arm=1.03), skin=TAN, hair=("#6a4a30", "#b08a5a"), eye=("#5f8a7a", "#24443c", "#c8f0dc"), lids="calm", brow=1.2,
                do=F(kind="short", L=.044, bangs="parted", long=.95, pencil=True, stubble=True),
                fit=F(shirt=("#7fa07a", .62, "#5f7f5c"), trousers=("#8a704e", "mid"), apron=("#c9a066", "#7a5432"), belt="#5f4028", boots=("mid", "#6a4a34"), pouch="#7a5432",
                      room=.012, bib=.070, curve=.018, turnback=.021, guard="right"),
                moves=F(legs="stride", stand=("belt", "one_hip", "elbow"), speed=1.40, sit="wide", tempo=1.0, swing=22, nod=1, fid=("count", "dust", "crouch", "look", "tap"))),
    "saskia": F(b="strong", tweak=F(height=1.035, upper=1.11, shoulders=1.21, hips=.99, calf=1.08), skin=BROWN, hair=("#22304a", "#5a86b8"), eye=("#3f9a94", "#154a4a", "#b8fff0"), lids="sharp", brow=1.1,
                do=F(kind="braids_two", bangs=None, L=.30, tie="#e07a3c", band="#e07a3c"),
                fit=F(shirt=("#f4ead6", .32, "#3c6a8a"), trousers=("#3c5a7c", "tall"), vest=("#e07a3c", "#fff0d0"), belt="#4a3428", boots=("tall", "#5a4034"), pouch="#7a5a3c",
                      room=.013, motif="wave", turnback=.021, brass=True, guard="both"),
                moves=F(legs="planted", stand=("proud", "fold", "one_hip"), speed=1.55, sit="wide", tempo=.88, sway=.036, roll=1.7, swing=26, fid=("roll", "shade", "flex", "knuckles", "sky"))),
    "pim": F(b="tot", tweak=F(torso=1.02, calf=1.07), skin=TAN, hair=("#3c4a6a", "#7aa0d0"), eye=("#50a890", "#1c5048", "#c8fff0"), lids="round", brow=.9, rosy=1.4,
             do=F(kind="short", L=.036, kick=.030, bangs="straight", long=.72, hood=("#6fae5c", "#f2d27a")),
             fit=F(shirt=("#6fae5c", .98, "#f2d27a"), shorts="#5a8f4c", belt="#f2d27a", boots=("low", "#8a5a3c"), scarf="#f2d27a",
                   turnback=.012, scarf_size=.64, gather=.012),
             moves=F(legs="pigeon", stand=("proud", "wings", "chest"), speed=1.35, sit="swing", tempo=.70, hop=.045, lift=.12, swing=40, bob=.012, duty=.52, carry="wings", fid=("bounce", "crouch", "twirl", "flex", "count"))),
    "sunniva": F(b="gran", tweak=F(height=1.08, shoulders=1.14, belly=.1, waist=1.02, slim=.96, upper=1.15, leg=.99, torso=1.02), skin=TAN, hair=("#e8e4ea", "#ffffff"), eye=("#4a90d0", "#1a3f70", "#c8f0ff"), lids="sharp", brow=1.2,
                 do=F(kind="pony", low=True, bangs="swept", long=.9, tie="#c03f3a", hat=("tricorn", "#2c3650", "#e2b04a")),
                 fit=F(shirt=("#fbf4e4", 1.0, "#ffffff"), trousers=("#4a4350", "tall"), coat=("#a8343c", "#e2b04a", .55), belt="#3a2c28", boots=("tall", "#3a2c2a"), scarf="#f4efe2",
                       room=.011, motif="wave", tail_open=33, tail_extra=.151, turnback=.032, scarf_size=1.10, brass=True),
                 moves=F(legs="stride", stand=("behind", "belt", "proud"), speed=1.35, sit="wide", tempo=1.05, sway=.050, roll=2.6, width=.12, stoop=-5, swing=18, fid=("shade", "rock", "look", "knuckles", "sky"))),
    # ---- the music house
    "anselm": F(b="elder", tweak=F(height=1.06, slim=.94, belly=0, neck_len=1.12, torso=1.09, arm=1.04), skin=BROWN, hair=("#d8d2dc", "#ffffff"), eye=("#a8743c", "#42240e", "#ffd894"), lids="old", brow=1.2,
                do=F(kind="long", L=.13, bangs=None, line=8, beard=(.055, .7), glasses="#d9b45a"),
                fit=F(shirt=("#f7efe0", 1.0, "#c9a45a"), trousers=("#4f3f5a", "low"), coat=("#5f3f74", "#d9b45a", .46), belt="#3f2c4c", boots=("low", "#4a3438"), scarf="#e6dcc8",
                      room=.009, motif="leaf", tail_open=23, tail_extra=.089, turnback=.025, brass=True),
                moves=F(legs="third", stand=("wrist", "one_back", "present"), speed=1.10, sit="ankle", tempo=1.18, bob=.010, nod=3, swing=14, fid=("listen", "tap", "hands", "sleeve", "sky"))),
    "linnea": F(b="lass", tweak=F(height=1.01, leg=1.105, torso=.97, calf=1.14, hand=1.02, neck_len=1.16), skin=PALE, hair=("#f4a8bc", "#fff0f4"), eye=("#5ab0a0", "#1c5450", "#ccfff2"), lids="bright", brow=.8, rosy=1.2,
                do=F(kind="long", L=.40, wave=.018, bangs="curtain", long2=1.0, ribbon="#7fd0c4"),
                fit=F(shirt=("#ffffff", .36, "#7fd0c4"), skirt=("#bfe8e0", "#7fc8c0", .48, "#ffffff"), vest=("#f2b8c8", "#ffffff"), hose="#fdf0ee", belt="#e88aa4", boots=("low", "#d9849c"),
                      flare=.157, pleats=14, petals=7, train=.048, motif="leaf", sash=.052, gather=.035, lace=True),
                moves=F(legs="toe", stand=("soft", "braid", "chest"), speed=1.35, sit="side", tempo=.98, push=60, toes=14, width=.012, bob=.016, bounce=.8, hand=24, tip=8, fid=("twirl", "sway", "swish", "hands", "balance"))),
    # ---- the reading room and its press
    "ottoline": F(b="lady", tweak=F(height=1.04, slim=.88, hips=.94, shoulders=.96, neck_len=1.22), skin=UMBER, hair=("#5a5568", "#b8b0cc"), eye=("#9a7ad0", "#3c2468", "#e8d8ff"), lids="old", brow=.9,
                  do=F(kind="low_bun", bangs=None, line=6, streak=True, glasses="#e2b04a", comb="#7fd0c4"),
                  fit=F(shirt=("#efe4f2", 1.0, "#8a6ab0"), skirt=("#4a3a6a", "#33284e", .11, "#c9a8e6"), vest=("#6a4f92", "#c9a8e6"), belt="#33284e", boots=("low", "#3a2c3c"), shawl=("#33284e", "#7f62a8", "#b498d8"),
                        flare=.064, pleats=10, motif="diamond", sash=.064, turnback=.027),
                  moves=F(legs="close", stand=("sleeves", "shawl", "clasp"), carry="clasp", speed=1.00, sit="lap", tempo=1.2, lift=.022, bob=.003, sway=.006, fid=("glasses", "listen", "look", "sleeve", "brow"))),
    "corvin": F(b="lad", tweak=F(height=1.03, leg=.98, torso=1.07, slim=.88, fore=1.13, hand=1.08), skin=PALE, hair=("#1f2230", "#4a5478"), eye=("#c05a4a", "#4c1a1c", "#ffc0a8"), lids="tired", brow=1.0,
                do=F(kind="short", L=.050, bangs="swept", long=1.12, pencil=True),
                fit=F(shirt=("#f4f0e8", .60, "#2c2c38"), trousers=("#3a3c4c", "low"), apron=("#6a6c78", "#2c2c38"), belt="#2c2c38", boots=("low", "#33303a"), scarf="#c05a4a",
                      room=.009, bib=.074, curve=.012, turnback=.019, scarf_size=.79),
                moves=F(legs="stride", stand=("elbow", "pocket", "fold"), speed=1.65, sit="stool", tempo=.74, swing=26, lean=5, stoop=6, fid=("look", "tap", "yawn", "count", "brow"))),
    # ---- the pottery
    "juno": F(b="lass", tweak=F(height=.97, upper=1.12, fore=1.18, shoulders=1.0, waist=.94, hips=1.13, leg=.97), skin=OLIVE, hair=("#3f7a5a", "#a4e0a0"), eye=("#d08a4a", "#54290f", "#ffdca0"), lids="bright", brow=1.0, freckles="#a86a44",
              do=F(kind="buns_two", bangs="spiky", long=.92, tie="#f2c14e"),
              fit=F(shirt=("#e8f0d4", .34, "#7fae6a"), trousers=("#6a5a50", "mid"), apron=("#d98a5c", "#94502f"), belt="#94502f", boots=("mid", "#7a5442"), scarf="#f2d27a",
                    room=.026, bib=.093, curve=.037, guard="left", scarf_size=.83),
              moves=F(legs="pigeon", stand=("apron", "hang", "one_hip"), speed=1.50, sit="stool", tempo=.80, bounce=.9, bob=.020, swing=28, hop=.012, fid=("crouch", "dust", "bounce", "brow", "hands"))),
    "matthis": F(b="tall", tweak=F(height=1.08, slim=.99, shoulders=1.03, upper=1.06, hand=1.11, waist=.96), skin=FAIR, hair=("#a8b8d8", "#f0f6ff"), eye=("#6ac0d8", "#20586e", "#dcffff"), lids="soft", brow=.9, rosy=1.6,
                 do=F(kind="bob", L=.085, bangs="curtain", long=1.05),
                 fit=F(shirt=("#eef4f6", .60, "#7fa8c0"), trousers=("#4f6478", "low"), apron=("#6a7f92", "#3a4c5c"), belt="#3a4c5c", boots=("low", "#4f4a50"), scarf="#f0b8a0",
                       room=.015, bib=.081, curve=.015, guard="both", turnback=.021, scarf_size=.97),
                 moves=F(legs="close", stand=("elbow", "wrist", "sleeves"), speed=1.15, sit="knees", tempo=1.10, stoop=7, swing=9, sway=.008, hand=4, fid=("sleeve", "hands", "hands", "look", "smell"))),
    # ---- the farm on Lower Green
    "berit": F(b="strong", tweak=F(height=1.02, hips=1.14, waist=1.12, leg=.96, belly=.24, calf=1.16), skin=FAIR, hair=("#d8a050", "#fbe0a0"), eye=("#4f8fc8", "#1c4068", "#c8ecff"), lids="calm", brow=1.2, rosy=1.3,
               do=F(kind="crown", bangs="parted", long=.9, band="#c0503c"),
               fit=F(shirt=("#fdf4e0", .58, "#c0503c"), skirt=("#4a6fa0", "#36547c", .30, "#f2d8a0"), apron=("#f7ecd2", "#c0503c"), belt="#7a3a2c", boots=("tall", "#5f4634"),
                     flare=.094, pleats=11, motif="wave", bib=.098, curve=.035, turnback=.022),
               moves=F(legs="planted", stand=("proud", "elbow", "heavy"), speed=1.55, sit="wide", tempo=1.0, sway=.034, roll=1.6, swing=24, width=.10, fid=("shade", "sky", "roll", "brow", "dust"))),
    "aldo": F(b="round", tweak=F(height=.946, belly=.92, neck_len=.82, shoulders=1.01, arm=1.05), skin=OLIVE, hair=("#5a4438", "#a08470"), eye=("#8a9a3c", "#3a4414", "#eef4a0"), lids="soft", brow=1.5, rosy=1.3,
              do=F(kind="bald", tash=1.5, hat=("straw", "#e0c078", "#5a8f4c")),
              fit=F(shirt=("#e6b04a", .60, "#c48a2c"), trousers=("#5f7a4c", "tall"), braces="#7a4a30", belt="#7a4a30", boots=("tall", "#6a4c38"), scarf="#c0503c",
                    room=.029, turnback=.023, scarf_size=1.04, stripe="#fff0a8"),
              moves=F(legs="planted", stand=("belly", "belt", "pockets"), speed=1.05, sit="belly", tempo=1.05, sway=.050, roll=2.8, width=.12, stoop=-7, fid=("moustache", "rock", "hat", "tap", "look"))),
    "nessa": F(b="teen", tweak=F(male=0, height=.92, shoulders=.94, calf=1.14, thigh=1.08, upper=1.09), skin=FAIR, hair=("#d06a3c", "#ffb880"), eye=("#4fa86a", "#1a4c2c", "#ccffc8"), lids="sharp", brow=1.0, freckles="#c06a40",
               do=F(kind="braids_two", bangs="swept", long=.95, L=.24, tie="#4a8fc0"),
               fit=F(shirt=("#eaf2f6", .34, "#4a8fc0"), trousers=("#7a5a44", "mid"), vest=("#4a8fc0", "#ffffff"), belt="#5a3a2c", boots=("mid", "#7a5038"),
                     room=.010, motif="wave", turnback=.017, guard="left"),
               moves=F(legs="jaunty", stand=("fold", "one_hip", "proud"), speed=1.65, sit="ankle", tempo=.76, swing=30, twist=1.2, roll=1.4, fid=("brow", "count", "kick", "knuckles", "look"))),
    "nico": F(b="teen", tweak=F(height=.946, male=.7, torso=.99, leg=1.02, arm=1.05, hand=1.08), skin=FAIR, hair=("#d06a3c", "#ffb880"), eye=("#4fa86a", "#1a4c2c", "#ccffc8"), lids="tired", brow=1.1, freckles="#c06a40",
              do=F(kind="short", L=.054, kick=.022, bangs="swept", long=1.1, m=-1),
              fit=F(shirt=("#f6eee0", .34, "#c0843c"), trousers=("#5a6a7a", "mid"), vest=("#c0843c", "#fff2d8"), belt="#5a3a2c", boots=("mid", "#6a4a3c"),
                    room=.024, motif="leaf", gather=.026, brass=True),
              moves=F(legs="loose", stand=("pockets", "back", "hang"), speed=1.25, sit="ankle", tempo=1.12, swing=16, stoop=5, bob=.012, nod=1.5, fid=("yawn", "kick", "sky", "hands", "rock"))),
    "wim": F(b="elder", tweak=F(height=.903, belly=.35, shoulders=.85, neck_len=.90, leg=.90, hips=.98), skin=PALE, hair=("#f2eee6", "#ffffff"), eye=("#7aa0b8", "#304c60", "#e0f4ff"), lids="old", brow=1.8, rosy=1.4,
             do=F(kind="bald", fringe=True, beard=(.110, 1.15), goggles="#c98a3c"),
             fit=F(shirt=("#e8dcc0", .98, "#b08a50"), trousers=("#7a6a5a", "low"), vest=("#a85a3c", "#f2c14e"), belt="#5a4030", boots=("low", "#8a6a58"), pouch="#a87a44",
                   room=.020, motif="sun", turnback=.024, brass=True),
             moves=F(legs="third", stand=("one_back", "belly", "belt"), speed=.80, sit="knees", tempo=1.12, stoop=20, bob=.005, lift=.016, duty=.70, swing=6, post=16, fid=("beard_", "yawn", "glasses", "ache", "count"))),
    # ---- needle and clock
    "fabian": F(b="tall", tweak=F(height=.985, waist=.87, shoulders=1.06, leg=1.15, arm=1.05, hand=1.07), skin=UMBER, hair=("#2a1c2c", "#6a3a6c"), eye=("#e0b03c", "#5c3410", "#fff0a0"), lids="sharp", brow=1.1,
                do=F(kind="curly", size=.62, bangs=None, tash=.7),
                fit=F(shirt=("#fff8ea", 1.0, "#ffffff"), trousers=("#5a2a50", "low"), coat=("#c0487a", "#f2d27a", .40), belt="#3f1c38", boots=("low", "#2f1f2c"), scarf="#6fc0b0",
                      room=.006, motif="diamond", tail_open=38, tail_extra=.190, turnback=.030, scarf_size=1.06, brass=True),
                moves=F(legs="jaunty", stand=("one_hip", "present", "belt"), speed=1.45, sit="ankle", tempo=.86, twist=1.8, roll=1.6, width=.010, hand=22, toes=16, push=54, fid=("sleeve", "swish", "twirl", "moustache", "look"))),
    "edda": F(b="gran", tweak=F(height=.926, slim=.84, hips=.94, belly=0, waist=.95, torso=1.02, leg=.96), skin=SAND, hair=("#6a7a8c", "#ccd8e4"), eye=("#c0983c", "#4c3410", "#fff0b0"), lids="calm", brow=1.0,
              do=F(kind="bob", L=.070, bangs="straight", long=.85, goggles="#b8883c"),
              fit=F(shirt=("#f2efe6", 1.0, "#4f6478"), trousers=("#3f4c5c", "low"), vest=("#4f6478", "#d9b45a"), belt="#5a4430", boots=("low", "#3c3438"), pouch="#8a6438",
                    room=.006, motif="diamond", turnback=.020, lace=True),
              moves=F(legs="even", stand=("wrist", "behind", "sleeves"), speed=1.30, sit="lap", tempo=.92, bob=.004, sway=.004, swing=16, twist=.3, frames=20, fid=("count", "listen", "pouch", "glasses", "tap"))),
    # ---- the house that was a hull
    "joss": F(b="man", tweak=F(height=1.02, belly=.42, hips=1.05, waist=1.12, shoulders=1.06, leg=.94), skin=TAN, hair=("#7a6a4a", "#c8b484"), eye=("#4f8a9a", "#1c4450", "#c4f0f4"), lids="soft", brow=1.3,
              do=F(kind="short", L=.060, bangs="wispy", long=.9, beard=(.036, .7), hat=("bucket", "#7a8a5a", "#d9b45a")),
              fit=F(shirt=("#d8e4dc", .98, "#8fae9c"), trousers=("#6a7a6a", "tall"), vest=("#a8904c", "#5f4c28"), belt="#5f4c28", boots=("tall", "#4a4a3c"), pouch="#8a7a4c",
                    room=.022, motif="wave", gather=.028, turnback=.024, brass=True),
              moves=F(legs="loose", stand=("easy", "pocket", "back"), speed=1.00, sit="ankle", tempo=1.35, swing=14, sway=.030, bob=.012, nod=1.5, stoop=-3, fid=("shade", "sky", "yawn", "rock", "kick"))),
    "marit": F(b="plump", tweak=F(height=.955, hips=1.12, waist=1.03, belly=.34, leg=1.02, fore=1.14), skin=TAN, hair=("#3c6a78", "#98d8dc"), eye=("#b07a3c", "#48280e", "#ffdc98"), lids="bright", brow=1.1, rosy=1.2,
               do=F(kind="top_bun", bangs="swept", long=.95, band="#f29a8a"),
               fit=F(shirt=("#f8f4ec", .56, "#f29a8a"), skirt=("#5fa0a8", "#437c86", .33, "#f8f4ec"), apron=("#ffffff", "#f29a8a"), belt="#437c86", boots=("mid", "#6a5450"),
                     flare=.110, pleats=8, motif="wave", bib=.092, curve=.054, sash=.054, turnback=.024),
               moves=F(legs="jaunty", stand=("one_hip", "elbow", "apron"), speed=1.40, sit="side", tempo=.80, sway=.040, roll=2.2, bounce=.7, hand=16, fid=("listen", "look", "dust", "tap", "hands"))),
    # ---- the star tower
    "calla": F(b="lady", tweak=F(height=1.02, slim=.86, hips=.95, bust=.4, torso=1.07, shoulders=.90), skin=BROWN, hair=("#2c2f6a", "#8a7ae0"), eye=("#a8b4f8", "#30348a", "#ffffff"), lids="sleepy", brow=.8,
               do=F(kind="long", L=.52, wave=.012, bangs="straight", long2=.98, star=True),
               fit=F(shirt=("#e8e8fa", 1.0, "#8a8ad8"), skirt=("#2f3470", "#1f2250", .13, "#f2d27a"), coat=("#3c4290", "#f2d27a", .30), belt="#f2d27a", boots=("low", "#2c2848"), shawl=None,
                     flare=.136, pleats=14, petals=7, train=.042, motif="sun", sash=.064, turnback=.028, lace=True),
               moves=F(legs="close", stand=("shawl", "elbow", "soft"), speed=.95, sit="knees", tempo=1.45, bob=.006, sway=.020, swing=8, nod=3, tiltw=3, fid=("yawn", "sky", "yawn", "sway", "look"))),
    "idris": F(b="lad", tweak=F(height=1.02, shoulders=1.06, arm=1.06, waist=.97, calf=1.14), skin=UMBER, hair=("#3a241c", "#8a5a3c"), eye=("#6fae7a", "#1f4c30", "#d8ffd0"), lids="bright", brow=1.1,
               do=F(kind="locs", L=.13, bangs="parted", long=.9, band="#e2a03c"),
               fit=F(shirt=("#f4e4c4", .60, "#a87a44"), trousers=("#8a7a58", "tall"), vest=("#5a8a6a", "#f2d27a"), belt="#6a4a30", boots=("tall", "#7a5638"), pouch="#c08a4c", scarf="#d8683c",
                     room=.016, motif="sun", turnback=.021, scarf_size=1.0, stripe="#ffe6aa", guard="right"),
               moves=F(legs="stride", stand=("chest", "one_back", "belt"), speed=1.50, sit="stool", tempo=.94, swing=26, twist=1.3, tiltw=2, bob=.018, fid=("shade", "count", "look", "crouch", "pouch"))),
    "rook": F(b="lad", tweak=F(height=.936, slim=.92, leg=.99, fore=1.15, upper=1.18, shoulders=1.04), skin=SAND, hair=("#4a4a5a", "#9aa0b8"), eye=("#e08a3c", "#5c2c10", "#ffe098"), lids="sharp", brow=1.2,
              do=F(kind="short", L=.058, kick=.046, bangs="spiky", long=1.08, m=-1, whorl=(24, 68)),
              fit=F(shirt=("#5a5a6a", .98, "#3a3a48"), trousers=("#3a3a48", "tall"), vest=("#7a5a4a", "#2c2a34"), belt="#8a5a34", boots=("tall", "#2c2a30"), scarf="#d9483c", pouch="#5a4a3c",
                    room=.008, motif="diamond", scarf_size=1.12, turnback=.023, brass=True),
              moves=F(legs="toe", stand=("pockets", "fold", "easy"), speed=1.55, sit="stool", tempo=.82, lift=.080, width=.020, swing=18, bob=.010, stoop=3, hand=8, fid=("balance", "crouch", "sky", "shade", "knuckles"))),
}
ORDER = list(FOLK)
CLIPS = """idle walk run talk talk2 talk3 idle2 idle3 fid1 fid2 fid3 fid4 fid5 sit knit carve weave ground write read think knead hammer sweep carry sing clap laugh sad
nod shake shrug wave point bow cheer glance facepalm scratch stretch eat pet feed kneel hands offer tea dance touch pick lounge raise jump reach shiver rock sign wish""".split()

# --------------------------------------------------------------------- eyes
LIDS = {   # lift, open, width, outer, lash, wing, crease, lower, flick, bags, tilt
    "bright": F(lift=.56, open=.49, width=.65, outer=.12, lash=.90, wing=.55, crease=.8, lower=.7, flick=2),
    "round": F(lift=.60, open=.56, width=.66, outer=.06, lash=.75, wing=.25, crease=.6, lower=.6, flick=1),
    "calm": F(lift=.46, open=.42, width=.64, outer=.10, lash=.85, wing=.45, crease=1.0, lower=.7, flick=2),
    "soft": F(lift=.47, open=.41, width=.62, outer=-.01, inner=-.05, lash=.72, wing=.20, crease=.9, lower=.6, flick=1),
    "sharp": F(lift=.46, open=.40, width=.66, outer=.23, lash=1.0, wing=.75, crease=1.0, lower=.7, tilt=.03, flick=2),
    "sad": F(lift=.40, open=.38, width=.61, outer=-.04, inner=-.02, lash=.80, wing=.20, crease=1.2, lower=.8, bags=1, flick=0, smile=(.40, .05)),
    "tired": F(lift=.42, open=.40, width=.63, outer=.06, lash=.85, wing=.35, crease=1.2, lower=.9, bags=1, flick=0),
    "sleepy": F(lift=.34, open=.42, width=.66, outer=.08, lash=1.05, wing=.80, crease=1.3, lower=.9, bags=1, flick=3),
    "old": F(lift=.38, open=.35, width=.60, outer=.04, lash=.72, wing=.25, crease=1.3, lower=.8, bags=1, flick=1),
}


def styles(Style):
    """Name: (eye, iris) for make_faces.py."""
    import colorsys

    def dark(h, k):
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        a, l, s = colorsys.rgb_to_hls(r, g, b)
        return "#%02x%02x%02x" % tuple(round(v * 255) for v in colorsys.hls_to_rgb(a, l * k, s * .8))
    return {n: (Style(**{**LIDS[p["lids"]], **p.get("lids_own", {}), "ink": dark(p["hair"][0], .32) if n not in ("agda", "wim", "sunniva", "anselm", "matthis", "lunet", "linnea") else "#34283a", "warm": dark(LINE[p["skin"]], .78), "skin": LINE[p["skin"]]}),
                dict(col=p["eye"][0], deep=p["eye"][1], glow=p["eye"][2])) for n, p in FOLK.items()}
