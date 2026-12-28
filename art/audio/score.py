"""The music of a year: twenty-eight pieces that all grow out of four notes.

    A  D  E  A      a question. Up a fourth, up a step, up a fourth: open at the top.
    A  E  D  A      the answer. The same notes, on their way home.

And one bell, always the same A, that means yes. Where she cannot answer, there is a
gap where the bell would be.

    python -I art/audio/score.py                    everything (a few minutes)
    python -I art/audio/score.py autumn rain        only these
    python -I art/audio/score.py --look             reads the notes without playing them
"""
import json
import multiprocessing
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

import mix
from band import CACHE, RATE
from notation import Song

OUT = os.path.join(CACHE, "music")

# --- the tunes ----------------------------------------------------------------------------------

LOVE_A = """A4:1 D5 E5 A5~ | A5:2 G5:.5 F#5 E5:1 | F#5:2 D5:1 B4 | A4:3 r:1 |
            B4:1 D5 E5 B5 | A5:2 F#5:1 E5 | G5:1.5 F#5:.5 E5:1 D5 | E5:3 r:1"""
LOVE_A2 = """A4:1 D5 E5 A5~ | A5:2 G5:.5 F#5 E5:1 | F#5:2 D5:1 B4 | A4:3 r:1 |
            B4:1 D5 E5 B5~ | B5:1 A5 F#5 E5 | G5:1.5 F#5:.5 E5:1 C#5 | D5:3 r:1"""
LOVE_B = """F#5:1.5 G5:.5 A5:2 | D6:1.5 C#6:.5 A5:2 | B5:1.5 A5:.5 G5:1 F#5 | E5:3 F#5:.5 G5 |
            A5:1.5 B5:.5 A5:1 F#5 | D5:1.5 E5:.5 F#5:2 | G5:1 E5 C#5 E5 | D5:3 r:1"""
LOVE_UNDER = """B3:2 D4 | A3:2 D4 | D4:2 B3 | E4:2 C#4 | D4:2 B3 | A3:2 D4 | G4:2 E4 | F#4:3 r:1"""
LOVE_HORN = """B3:2 D4 | A3:2 D4 | D4:2 B3 | C#4:2 A3 | D4:2 B3 | A3:2 D4 | B3:2 C#4 | D4:3 r:1"""
LOVE = {
    "A": "Gadd9 | D/F# | Bm7 | F#m7 | Gmaj7 | D/F# | Em7 | A7sus4 A",
    "A2": "Gadd9 | D/F# | Bm7 | F#m7 | Gmaj7 | D/F# | Em7 A7 | D",
    "B": "Bm7 | D/A | G | A | D/F# | Bm7 | Em7 A7 | D",
}

AUTUMN_A = """A4:.5 D5 E5 A5:1.5 F#5:1 | G5:.5 F#5 E5:1 D5 B4 | A4:.5 D5 E5 F#5:1.5 E5:.5 D5 | E5:3 r:1 |
              A4:.5 D5 E5 A5:1.5 B5:.5 A5 | G5:1 F#5:.5 G5 A5:1 D5 | F#5:1 E5 D5:.5 E5 C#5:1 | D5:3 r:1"""
AUTUMN_UNDER = """F#4:.5 A4 B4 D5:1.5 D5:1 | B4:.5 A4 G4:1 B4 G4 | F#4:.5 A4 B4 D5:1.5 C#5:.5 B4 | C#5:3 r:1 |
              F#4:.5 A4 B4 F#5:1.5 G5:.5 F#5 | D5:1 D5:.5 E5 D5:1 B4 | A4:1 G4 F#4:.5 G4 E4:1 | F#4:3 r:1"""
AUTUMN_B = """B4:1 D5 F#5:1.5 E5:.5 | C#5:1 E5:.5 D5 C#5:1 A4 | B4:1 D5 G5:1.5 F#5:.5 | E5:3 F#5:.5 G5 |
              A5:1.5 G5:.5 F#5:1 D5 | B5:1.5 A5:.5 G5:1 E5 | F#5:1 G5:.5 F#5 E5:1 D5 | C#5:2 E5:1 r"""
AUTUMN_C = """E5:1.5 G5:.5 E5:1 C5 | D5:1.5 E5:.5 D5:1 B4 | C5:1 E5 G5 A5 | F#5:3 r:1 |
              E5:1.5 G5:.5 E5:1 C5 | D5:1.5 E5:.5 G5:1 D5 | B4:1 E5 G5 F#5 | E5:2 C#5:1 r"""
AUTUMN = {
    "in": "D | Gadd9 | D | A7sus4",
    "A": "D | G | Bm7 | A | D | G | Em7 A7 | D",
    "B": "Bm7 | F#m7 | G | A | D/F# | Em7 | A7sus4 | A7",
    "C": "C | G/B | C | D | C | G/B | Em7 | A7",
    "out": "G | D",
}

WINTER_A = """F#5:2 B5:1 A5 | F#5:3 E5:1 | D5:2 E5:1 F#5 | E5:3 r:1 |
              F#5:2 B5:1 C#6 | D6:2 A5:1 B5 | G5:2 F#5:1 E5 | F#5:3 r:1"""
WINTER_A2 = """F#5:2 B5:1 A5 | F#5:3 E5:1 | D5:2 E5:1 F#5 | E5:3 r:1 |
              F#5:2 B5:1 C#6 | D6:2 A5:1 B5 | G5:1 F#5 E5 C#5 | B4:3 r:1"""
WINTER_B = """D5:1 G5 B5:2 | A5:1.5 G5:.5 E5:2 | C#5:1 F#5 A5:2 | F#5:1.5 E5:.5 D5:2 |
              B4:1 D5 G5 F#5 | F#5:2 A5 | G5:1 F#5 E5 D5 | C#5:3 r:1"""

SPRING_A = """D5:1 G5 A5 | D6:2 B5:1 | C6:1 B5 A5 | B5:2 G5:1 | E5:1 G5 A5 | C6:2 A5:1 | B5:1 A5 G5 | A5:3 |
              D5:1 G5 A5 | D6:2 E6:1 | D6:1 C6 B5 | A5:2 E5:1 | G5:1 F#5 G5 | B5:1 A5 F#5 | G5:3 | r:3"""
SPRING_B = """E5:1.5 F#5:.5 G5:1 | B5:2 A5:1 | G5:1.5 A5:.5 B5:1 | C6:2 G5:1 | A5:1.5 G5:.5 F#5:1 | A5:2 D5:1 | G5:1.5 A5:.5 B5:1 | D6:3 |
              E5:1.5 F#5:.5 G5:1 | B5:2 D6:1 | C6:1.5 B5:.5 A5:1 | G5:2 E5:1 | F#5:1 G5 A5 | C6:2 B5:1 | A5:3 | r:3"""
SPRING_C = """G3:1 E3 C4 | B3:1 G3 D3 | A3:.5 B3 C4:1 E4 | D4:2 B3:1 | G3:1 E3 C4 | D4:1 B3 G3 | A3:1 C#4 E4 | D4:2 F#3:1 |
              G3:1 E3 C4 | B3:1 G3 D3 | A3:.5 B3 C4:1 A3 | B3:2 G3:1 | C4:1 A3 E3 | F#3:1 A3 C4 | B3:1 G3 D3 | D3:2 r:1"""
SPRING = {
    "in": "G | G | C/G | C/G",
    "A": "G | G | Am7 | G/B | C | C | D7sus4 | D7 | G | Em7 | C | Am7 | G/D | D7 | G | G",
    "B": "Em | Em | C | C | D | D | G/B | G/B | Em | Em7 | Am7 | Am7 | D7 | D7 | D7sus4 | D7",
    "C": "C | G/B | Am7 | G | C | G/B | A7 | D7 | C | G/B | Am7 | Em | Am7 | D7 | G | D7",
}

SUMMER_A = """E4:.5 A4 B4 E5:1.5 C#5:1 | B4:.5 C#5 B4 A4:1.5 F#4:1 | E4:.5 A4 B4 C#5:1.5 B4:.5 A4 | B4:3 r:1 |
              E4:.5 A4 B4 E5:1.5 F#5:1 | E5:.5 C#5 B4 A4:1.5 F#4:1 | A4:1 C#5 B4:1.5 G#4:.5 | A4:3 r:1"""
SUMMER_B = """F#5:1.5 E5:.5 D5:1 C#5 | E5:2 C#5:1 A4 | D5:1.5 C#5:.5 B4:1 A4 | B4:3 r:1 |
              F#5:1.5 G#5:.5 A5:1 F#5 | E5:1.5 C#5:.5 A4:2 | B4:1 C#5 D5 F#5 | E5:3 r:1"""
SUMMER_C = """C#5:1 r:.5 A4 C#5 E5:1.5 | G#4:1 r:.5 E4 G#4 B4:1.5 | A4:.5 B4 D5:1 F#5:1.5 E5:.5 | C#5:3 r:1 |
              A4:1 r:.5 C#5 E5 A5:1.5 | G#5:1 E5 C#5 B4 | D5:1.5 C#5:.5 B4:1 F#4 | G#4:2 B4:1 r"""
SUMMER = {
    "in": "A | D/A | A | E7sus4",
    "A": "A | D | F#m7 | E | A | D | Bm7 E7 | A",
    "B": "D | A/C# | Bm7 | E | D | A/C# | Bm7 | E7sus4 E7",
    "C": "F#m7 | C#m7 | D | A | F#m7 | C#m7 | Bm7 | E7",
}


# --- the pieces -------------------------------------------------------------------------------------

# The question and the answer again, in three uneven steps, 3 and 3 and 2. This is what the valley's feet do all year.
RIFF = "A4:1.5 D5 E5:1 | A5:1.5 E5 D5:1 | B4:1.5 D5 E5:1 | A5:1.5 G5 E5:1"
RIFF_CHORDS = "D | D | G | A7sus4"
LOW, MUTED = "HDrumL_Hit_v3|HDrumL_Hit_v2", "HDrumL_HitMuted_v3|HDrumL_HitMuted_v2"
SMALL = "HDrumS_Hit_v3|HDrumS_HitMuted_v3"


def drums(s, bar, bars, loud=1.0, small=True, dyn=None):
    """Three, three and two, on skin."""
    s.part("framedrum", -5.5, 0.05, 0.28, name=f"big drum {bar}").hits(bar, bars, "X . . x . . x .", LOW, vel=0.55 * loud, dyn=dyn)
    if small:
        s.part("framedrum", -10, 0.4, 0.3, name=f"small drum {bar}").hits(bar, bars, ". o x . o x . x", SMALL, vel=0.45 * loud, dyn=dyn)


def title():
    """Before anybody has asked anything."""
    s = Song("title", 68, hall="hall", wet=1.1, target=-16.5)
    s.form("in A A2 B A2 B^ A2^ out", {**LOVE, "in": "Gadd9 | D/F# | Gadd9 | A7sus4", "out": "Gadd9 | D/F# | Gadd9 | Dadd9"})
    a, b, m, c, m2, c2, out = s.at("A"), s.at("A2"), s.at("B"), s.at("A2", 1), s.at("B^"), s.at("A2^"), s.at("out")
    for bar in (b, m, c, out):
        s.ease(bar - 1, 1, 0.88)
    s.ease(c2 - 1, 1, 0.74)
    s.part("ocarina", 0, -0.1, 0.55).line(a, LOVE_A, 0.55).line(out, "r:4 | r:4 | A4:1 D5 E5 A5~ | A5:4", 0.45)
    s.part("flute", 0, 0.15, 0.5).line(b, LOVE_A2, 0.55).line(c, LOVE_A2, 0.58, up=12).line(c2, LOVE_A2, 0.62, up=14)
    s.part("piano", -3, -0.05, 0.4).line(c, LOVE_A2, 0.5).arp(m2, 16, "0 3 4 5 6 5 4 3", lo=38, vel=0.5, ring=2)
    v = s.part("violins", 1.5, -0.35, 0.45, width=1).line(m, LOVE_B, 0.62).line(c, "r:4 | r:2 D5:1 E5 | F#5:2 A5 | A5:3 r:1 | r:4 | r:2 D5:1 F#5 | B5:2 A5 | F#5:3 r:1", 0.5).line(m2, LOVE_B, 0.72, up=2).line(c2, LOVE_A2, 0.82, up=2)
    v.tone(out, 0, "A5", 8, 0.35)
    s.part("violas", -2, 0.1, 0.46, name="violas sing", width=1).line(m2, LOVE_B, 0.6, up=-10).line(c2, LOVE_A2, 0.72, up=-10)
    s.part("cellos", -2, 0.35, 0.4, name="cellos above").line(m, LOVE_B, 0.55, up=-24).line(c, LOVE_UNDER, 0.52).line(m2, LOVE_B, 0.6, up=-22).line(c2, LOVE_UNDER, 0.62, up=2)
    s.part("violas", -6, 0.2, 0.4).line(b, LOVE_UNDER, 0.5).pad(m, 32, 55, 74, 3, 0.45, dyn=[(0, 0.8), (16, 1.0), (24, 1.25)])
    s.part("horn", -2.5, 0.4, 0.55).line(m, LOVE_HORN, 0.45).line(m2, LOVE_HORN, 0.58, up=2).line(c2, LOVE_HORN, 0.66, up=2)
    s.part("harp", -4, 0.3, 0.45).arp(0, out, "0 2 3 4 5 4 3 2", lo=38, vel=0.45, ring=2.2, dyn=[(0, 0.8), (12, 1), (28, 1.15), (52, 1.25)]) \
        .arp(out, 3, "0 2 3 4 5 6 7 8", lo=38, vel=0.4, ring=3).gliss(out + 3, 0, 38, 86, 1.6, 0.4, (2, 4, 6, 9)).gliss(c2 - 1, 2.5, 45, 90, 1.5, 0.5, (4, 6, 8, 11))
    s.part("air", -9, 0, 0.6).pad(0, s.bars, 55, 76, 3, 0.5, dyn=[(0, 0.7), (20, 1.1), (56, 0.8)])
    s.part("cellos", -6, 0.3, 0.35, name="cellos below").bass(a, 48, "R - - - - - - -", lo=38, vel=0.45, dyn=[(0, 0.6), (8, 0.8), (16, 1.1), (48, 1.3)])
    s.part("bass", -6.5, 0.25, 0.25).bass(m, 16, "R - - - - - - -", lo=28, vel=0.5).bass(m2, 16, "R - - R - - 5 -", lo=28, vel=0.56)
    drums(s, m2, 16, 0.9, dyn=[(0, 0.6), (8, 1.15)])
    s.part("timpani", -7, 0.1, 0.5).sound(m2 - 1, 0, "Timpani1_Roll_v3", 0.4).sound(c2 - 1, 0, "Timpani1_Roll_v5", 0.48)
    s.part("cymbal", -8, 0, 0.55).sound(m2, 0, "cresc_2s", 0.42).sound(c2, 0, "cresc_4s", 0.55)
    s.part("glockenspiel", -12, -0.5, 0.7).line(b, "r:4 | r:4 | r:4 | r:1 A5:.5 C#6 E6:2 | r:4 | r:4 | r:4 | r:1 F#5:.5 A5 D6:2", 0.35) \
        .line(c2, "r:4 | r:1 A5:.5 D6 F#6:2 | r:4 | r:1 C#6:.5 E6 A6:2 | r:4 | r:1 D6:.5 F#6 A6:2 | r:4 | r:1 A5:.5 D6 F#6:2", 0.38, up=2)
    bell = s.part("chimes", -4, 0.45, 0.9)
    for bar, beat in ((3, 2), (a + 7, 3), (out + 2, 2)):
        bell.tone(bar, beat, "A5", 4, 0.55)
    return s


def autumn():
    """The trees are showing off, and there is a great deal of digging to do."""
    s = Song("autumn", 104, hall="room", wet=0.95, target=-16.5)
    s.form("riff riff A A B riff C A B^ A^ out", {**AUTUMN, "riff": RIFF_CHORDS, "out": "G | D/F# | G | A7sus4"})
    A, b, r, c, b2, a2, out = s.sections["A"], s.at("B"), s.sections["riff"], s.at("C"), s.at("B^"), s.at("A^"), s.at("out")
    s.ease(a2 - 1, 1, 0.84)
    s.ease(out + 2, 2, 0.9)
    pick = s.part("strumstick", -1.5, -0.45, 0.28)
    for bar in r:
        pick.line(bar, RIFF, 0.6)
    pick.arp(A[0], 24, "0 2 3 4 3 2 4 3", lo=50, vel=0.46, ring=1.0).arp(c, 32, "0 2 3 4 3 2 4 3", lo=50, vel=0.46, ring=1.0).line(out, "G4:1.5 B4 D5:1 | A5:1.5 F#5 D5:1 | B4:1.5 D5 E5:1 | A5:1.5 G5 E5:1", 0.55)
    s.part("recorder_tenor", 0, -0.15, 0.4).line(A[0], AUTUMN_A, 0.6).line(A[2], AUTUMN_A, 0.62)
    s.part("flute", 0, 0.2, 0.42).line(A[1], AUTUMN_A, 0.58).line(r[2], RIFF, 0.5, up=12).line(A[2], AUTUMN_A, 0.6, up=12).line(a2, AUTUMN_A, 0.64, up=14)
    s.part("clarinet", -1.5, 0.35, 0.36).line(A[1], AUTUMN_UNDER, 0.5).line(b, AUTUMN_B, 0.62).line(A[2], AUTUMN_UNDER, 0.5).line(a2, AUTUMN_UNDER, 0.58, up=2)
    s.part("fiddle", 0.5, -0.35, 0.34).line(A[1], AUTUMN_A, 0.56).line(r[2], RIFF, 0.58).line(b2, AUTUMN_B, 0.66, up=2).line(a2, AUTUMN_A, 0.7, up=2)
    s.part("oboe", -0.5, 0.1, 0.42).line(c, AUTUMN_C, 0.58)
    s.part("cellos", -2, 0.3, 0.4, name="cello sings").line(c, "C4:3 G3:1 | B3:3 G3:1 | E4:2 C4 | A3:3 r:1 | C4:3 E4:1 | D4:3 B3:1 | G3:2 B3 | C#4:3 r:1", 0.5)
    s.part("horn", -2, 0.45, 0.5).line(b2, "F#4:3 D4:1 | E4:3 C#4:1 | D4:3 B3:1 | C#4:4 | D4:3 F#4:1 | E4:3 B3:1 | D4:4 | C#4:4", 0.56, up=-10) \
        .line(a2, "F#4:3 A4:1 | B4:3 G4:1 | F#4:2 D4 | E4:4 | A4:3 F#4:1 | G4:3 B4:1 | G4:2 C#4 | D4:4", 0.62, up=-10)
    s.part("violins", -2.5, -0.4, 0.44, width=1).pad(c, 8, 62, 79, 2, 0.4).line(b2, "D5:4 | C#5:4 | B4:2 D5 | E5:4 | F#5:4 | G5:2 E5 | F#5:2 E5 | E5:4", 0.56, up=2).line(a2, AUTUMN_A, 0.62, up=2)
    s.part("harp", -7, 0.5, 0.4).arp(A[0], out - A[0], "0 . 2 . 3+4 . 2 .", lo=43, vel=0.45, ring=1.6).gliss(a2 - 1, 2, 45, 88, 2, 0.45)
    s.part("bass_pizz", -2.5, 0.05, 0.2).bass(r[1], s.bars - r[1], "R . . 5 . . 8 .", lo=28, vel=0.6, ring=1.2)
    s.part("cellos_pizz", -5, 0.25, 0.28).bass(b2, 16, "R . . R . . 5 .", lo=38, vel=0.55, ring=1)
    drums(s, r[1], 28 + 4, dyn=[(0, 0.7), (4, 0.85), (12, 1.0)])
    drums(s, A[2], 24, 1.1)
    s.part("shaker", -14, -0.6, 0.25).hits(A[1], 20, "o x o x o x o x", "Mid_ShakerHighFaster", vel=0.42).hits(A[2], 24, "o x o x o x o x", "Mid_ShakerHighFaster", vel=0.46)
    s.part("claps", -13, -0.2, 0.34).hits(r[2], 4, "x . . x . . x .", "Clap_rr[1-5]", vel=0.42).hits(a2, 8, ". . . x . . x .", "Clap_rr[1-5]", vel=0.46)
    s.part("tambourine", -13, 0.6, 0.35).hits(A[1], 8, ". . x . . . x .", "Tamb1_Hit_v2", vel=0.38).hits(b2, 16, ". x . x . x . x", "Tamb1_Hit_v2|Tamb1_Shake", vel=0.42)
    s.part("violas", -7, 0.3, 0.42).pad(b, 8, 52, 70, 3, 0.42).pad(c, 16, 52, 70, 3, 0.45).pad(b2, 16, 52, 72, 3, 0.5)
    s.part("cymbal", -11, 0, 0.5).sound(a2, 0, "cresc_2s", 0.45)
    s.part("glockenspiel", -12, -0.4, 0.55).line(A[1], "r:4 | r:4 | r:4 | r:1 E6:.5 A6 C#6 E6 A5:1 | r:4 | r:4 | r:4 | r:1 A5:.5 D6 F#6:2", 0.35) \
        .line(a2, "r:4 | r:4 | r:4 | r:1 E6:.5 A6 C#6 E6 A5:1 | r:4 | r:4 | r:4 | r:1 A5:.5 D6 F#6:2", 0.38, up=2)
    return s


def winter():
    """Dark means no. It also means that it is winter."""
    s = Song("winter", 66, hall="hall", wet=1.2, target=-17.0)
    s.form("riff A A2 B riff A2 B^ A2^ out", {
        "riff": "Bm9 | Gmaj7 | Bm9 | F#m7", "A": "Bm9 | Gmaj7 | D | Asus4 A | Bm7 | Gmaj9 | Em7 | F#m7",
        "A2": "Bm9 | Gmaj7 | D | Asus4 A | Bm7 | Gmaj9 | Em7 F#7 | Bm", "B": "G | A | F#m7 | Bm7 | G | D/F# | Em7 | F#7sus4 F#7", "out": "Bm9 | Gmaj7 | Bm9 | Bm9"})
    r, a, b, m, c, m2, c2, out = s.sections["riff"], s.at("A"), s.at("A2"), s.at("B"), s.at("A2", 1), s.at("B^"), s.at("A2^"), s.at("out")
    for bar in (b, m, out):
        s.ease(bar - 1, 1, 0.87)
    s.ease(c2 - 1, 1, 0.76)
    frost = "F#5:1.5 B5 C#6:1 | F#6:1.5 D6 B5:1 | F#5:1.5 B5 C#6:1 | E6:1.5 C#6 A5:1"
    box = s.part("glockenspiel", -7, 0.45, 0.75, name="music box").line(r[0], frost, 0.42).line(r[1], frost, 0.45).line(out, "F#5:1.5 B5 C#6:1 | F#6:1.5 D6 B5:1 | F#5:1.5 B5 C#6:1 | F#6:4", 0.36)
    for bar in (c, c2):
        box.line(bar, "r:4 | r:1 D6:.5 F#6 B6:2 | r:4 | r:1 C#6:.5 E6 A6:2 | r:4 | r:1 D6:.5 A6 B6:2 | r:4 | r:4", 0.34, up=2 if bar == c2 else 0)
    s.part("piano", 0.5, -0.05, 0.45, name="right hand").line(a, WINTER_A, 0.54).line(b, WINTER_A2, 0.57).line(c, WINTER_A2, 0.56).line(c2, WINTER_A2, 0.66, up=2)
    s.part("piano", -5, 0.05, 0.4, name="left hand").arp(0, s.bars - 2, "0 . 2 3 4 . 3 .", lo=35, vel=0.42, ring=3.5, dyn=[(0, 0.8), (18, 1.1), (40, 1.35), (52, 0.8)]).arp(s.bars - 2, 2, "0 2 3 4 5 6 . .", lo=35, vel=0.36, ring=4)
    s.part("violins", 1, -0.35, 0.5, width=1).line(m, WINTER_B, 0.52).line(m2, WINTER_B, 0.68, up=2).line(c2, WINTER_A2, 0.74, up=2)
    s.part("violas", -2.5, 0.1, 0.5, name="violas sing", width=1).line(m2, WINTER_B, 0.56, up=-10).line(c2, WINTER_A2, 0.62, up=-10)
    s.part("cellos", -0.5, 0.35, 0.46, name="cello").line(c, "D4:3 F#4:1 | B3:3 D4:1 | F#4:2 A3 | E4:3 r:1 | D4:3 F#4:1 | D4:2 B3 | G3:2 A#3 | B3:3 r:1", 0.55).line(c2, "D4:3 F#4:1 | B3:3 D4:1 | F#4:2 A3 | E4:3 r:1 | D4:3 F#4:1 | D4:2 B3 | G3:2 A#3 | B3:3 r:1", 0.62, up=2)
    s.part("vibraphone_bowed", -5, 0.4, 0.7).line(b, WINTER_A2, 0.4)
    s.part("violas", -8, 0.25, 0.5).pad(b, 36, 54, 72, 3, 0.36, dyn=[(0, 0.8), (8, 1.15), (20, 1.0), (28, 1.35)])
    s.part("cellos", -7, 0.4, 0.45, name="cellos below").bass(b, 36, "R - - - - - - -", lo=35, vel=0.4, dyn=[(0, 0.8), (28, 1.3)])
    s.part("bass", -7, 0.2, 0.3).bass(m2, 16, "R - - R - - 5 -", lo=28, vel=0.5)
    s.part("horn", -3, 0.45, 0.6).line(m2, "B3:4 | C#4:4 | A3:4 | D4:4 | B3:4 | A3:4 | G3:4 | F#3:4", 0.52, up=2).line(c2, "F#3:4 | G3:4 | A3:4 | A3:4 | B3:4 | B3:4 | G3:2 F#3 | F#3:3 r:1", 0.55, up=2)
    s.part("air", -10, 0, 0.7).pad(0, s.bars, 59, 78, 3, 0.5)
    s.part("glasses", -8, -0.5, 0.8).line(a, "r:4 | r:2 F#5:2 | r:4 | r:2 E6:2 | r:4 | r:4 | r:4 | r:1 C#6 F#5:2", 0.45).line(m, "r:4 | r:4 | r:4 | r:2 F#5:2 | r:4 | r:4 | r:4 | r:2 C#6:2", 0.4)
    s.part("sleighbells", -15, 0.6, 0.5).hits(r[1], 28, "x . o . x . o .", "sleighbell2_hit_2|Sleighbells_Hit", vel=0.34, dyn=[(0, 0.7), (12, 1.0), (20, 1.3)])
    drums(s, m2, 16, 0.75, small=False, dyn=[(0, 0.7), (8, 1.15)])
    s.part("timpani", -7, 0.1, 0.5).sound(c2 - 1, 0, "Timpani1_Roll_v5", 0.45)
    s.part("cymbal", -9, 0, 0.55).sound(c2, 0, "cresc_4s", 0.5)
    return s


def spring():
    """Everything is shouting yellow."""
    s = Song("spring", 156, beats=3, hall="room", wet=0.95, target=-16.5)
    s.form("in A A B C jig A B^ A^ out", {**SPRING, "in": "G | G | C/G | D7", "jig": "G | C | G/B | D7 | G | C | D7 | G", "out": "C | D7 | G | D7"})
    A, b, c, j, b2, a2, out = s.sections["A"], s.at("B"), s.at("C"), s.at("jig"), s.at("B^"), s.at("A^"), s.at("out")
    s.ease(j - 1, 1, 0.85)
    s.ease(a2 - 1, 1, 0.75)
    skip = "D5:.5 G5 A5 D6 B5 G5 | E5:.5 G5 C6 B5 A5 G5 | D5:.5 G5 A5 D6 B5 G5 | A5:1 F#5:.5 E5 D5:1 | D5:.5 G5 A5 D6 B5 G5 | E5:.5 G5 C6 E6 D6 C6 | B5:.5 A5 F#5 A5 D5 F#5 | G5:2 r:1"
    s.part("fiddle", 0, -0.3, 0.32).line(j, skip, 0.66).line(b2, SPRING_B, 0.6, up=2).line(a2, SPRING_A, 0.68, up=2)
    s.part("clarinet", 0, 0.15, 0.36).line(A[0], SPRING_A, 0.6).line(A[2], SPRING_A, 0.58).line(a2, SPRING_A, 0.56, up=-10)
    s.part("flute", 0, -0.2, 0.42).line(A[1], SPRING_A, 0.58).line(A[2], SPRING_A, 0.62).line(j, skip, 0.52).line(a2, SPRING_A, 0.66, up=2) \
        .line(c, "r:3 | r:3 | r:3 | r:1 D6:.5 B5 G5:1 | r:3 | r:3 | r:3 | r:1 F#5:.5 A5 D6:1 | r:3 | r:3 | r:3 | r:1 E6:.5 B5 G5:1 | r:3 | r:3 | r:3 | F#5:.5 G5 A5 B5 C6 C#6", 0.5)
    s.part("oboe", -0.5, 0.3, 0.42).line(b, SPRING_B, 0.55).line(b2, SPRING_B, 0.55, up=2)
    s.part("harp", -8, -0.2, 0.42).arp(A[1], 32, "0 . 3 . 4 .", lo=43, vel=0.4, ring=2).arp(A[2], 48, "0 . 3 . 4 .", lo=43, vel=0.42, ring=2).gliss(a2 - 1, 0.5, 45, 90, 2.4, 0.45)
    s.part("marimba", -3, -0.4, 0.34).line(b, SPRING_B, 0.55, up=-12).arp(c, 16, ". 3+5 4+6", 1, lo=43, vel=0.42, ring=0.8).arp(j, 8, "0 3 4 0 3 4", lo=48, vel=0.5, ring=0.7)
    s.part("bassoon", 0, 0.05, 0.3).line(c, SPRING_C, 0.62, leg=0.8)
    s.part("kalimba", -4, 0.45, 0.36).arp(0, c, "0 2 3 4 3 2", lo=59, vel=0.5, ring=1.2).arp(A[2], 16, "0 2 3 4 3 2", lo=59, vel=0.5, ring=1.2).arp(a2, 20, "0 2 3 4 3 2", lo=59, vel=0.5, ring=1.2)
    s.part("strumstick", -5, -0.55, 0.26).strum(j, 8, "D . d u d u", lo=50, vel=0.5).strum(b2, 32, "D . d u d u", lo=50, vel=0.48)
    s.part("bass_pizz", -2.5, 0, 0.2).bass(A[0], s.bars - A[0], "R . . 5 . .", 1, lo=31, vel=0.6, ring=1.2)
    s.part("cellos_pizz", -5, 0.25, 0.28).bass(b2, 32, "R . 5", 1, lo=38, vel=0.52, ring=0.9)
    s.part("violas_pizz", -7, 0.4, 0.3).arp(A[1], 32, ". 3+4 3+5", 1, lo=43, vel=0.45, ring=0.6).arp(A[2], 48, ". 3+4 3+5", 1, lo=43, vel=0.45, ring=0.6)
    s.part("violins", -4, -0.45, 0.42, width=1).pad(b, 16, 62, 79, 2, 0.4).pad(A[2], 16, 62, 79, 2, 0.42).pad(b2, 32, 62, 81, 3, 0.5)
    s.part("horn", -3, 0.5, 0.5).line(a2, "D4:3 | B3:3 | C4:3 | D4:3 | E4:3 | C4:3 | D4:3 | C4:3 | B3:3 | G3:3 | E4:3 | C4:3 | D4:3 | C4:3 | B3:3~ | B3:3", 0.58, up=-10)
    s.part("framedrum", -7, 0.1, 0.28).hits(A[1], 32, "X . o x . o", MUTED, vel=0.48).hits(j, 56, "X . o x o o", LOW, vel=0.52)
    s.part("claps", -14, -0.2, 0.34).hits(j, 8, "x . . x . x", "Clap_rr[1-5]", vel=0.42).hits(a2, 16, ". . . . . . x . . x . .", "Clap_rr[1-5]", vel=0.42)
    s.part("tambourine", -14, 0.6, 0.35).hits(b2, 32, ". . x . . x", "Tamb1_Hit_v2|Tamb1_Shake", vel=0.4)
    s.part("triangle", -16, 0.6, 0.4).hits(A[0], s.bars - 8, "x . . . . .", "Triangle1_Hit", 1, vel=0.35)
    s.part("shaker", -15, -0.6, 0.25).hits(A[1], 32, "x o o", "Mid_ShakerHighFaster", 1, vel=0.4).hits(A[2], 48, "x o o", "Mid_ShakerHighFaster", 1, vel=0.42)
    knock = s.part("woodblock", -14, 0.7, 0.45, name="woodpecker")
    for bar in (A[1] + 15, b + 7, c + 15, A[2] + 15, a2 + 15):
        for i in range(5):
            knock.sound(bar, 1 + i * 0.2, "wood_click_pp", 0.45 - 0.05 * i)
    s.part("glockenspiel", -12, -0.5, 0.5).line(a2, "r:3 | r:2 D6:1 | r:3 | r:2 D6:1 | r:3 | r:2 E6:1 | r:3 | r:1 F#6 D6 | r:3 | r:2 G6:1 | r:3 | r:2 C6:1 | r:3 | r:3 | r:1 B5:.5 D6 G6:1 | r:3", 0.38, up=2)
    return s


def summer():
    """Too hot to hoe."""
    s = Song("summer", 94, hall="room", wet=0.8, swing=0.08, target=-16.5)
    s.form("riff riff A A B C riff A B^ A^ out", {**SUMMER, "riff": "A | D/A | A | E7sus4", "out": "D | A/C# | D | E7sus4"})
    r, A, b, c, b2, a2, out = s.sections["riff"], s.sections["A"], s.at("B"), s.at("C"), s.at("B^"), s.at("A^"), s.at("out")
    s.ease(a2 - 1, 1, 0.88)
    lazy = "E4:1.5 A4 B4:1 | r:.5 F#5 E5 D5 B4:1 A4 | E4:1.5 A4 B4:1 | r:.5 E5 D5 B4 A4:1 E4"
    s.part("marimba", -1, 0.4, 0.32).line(r[0], lazy, 0.56).line(r[1], lazy, 0.6).line(r[2], lazy, 0.62).arp(A[1], 8, ". 3 4 . 5 4 . 3", lo=45, vel=0.42, ring=0.8).arp(b2, 16, ". 3 4 . 5 4 . 3", lo=45, vel=0.46, ring=0.8).line(out, "F#4:1.5 A4 D5:1 | r:.5 E5 C#5 A4 E4:2 | F#4:1.5 A4 D5:1 | r:.5 E5 D5 B4 A4:1 E4", 0.55)
    s.part("harmonica", 0.5, -0.2, 0.36, hi=3600).line(A[0], SUMMER_A, 0.56).line(A[2], SUMMER_A, 0.6).line(a2, SUMMER_A, 0.66, up=2)
    s.part("clarinet", -0.5, 0.25, 0.36).line(A[1], SUMMER_A, 0.58, up=12).line(A[2], "C#4:3 E4:1 | D4:3 r:1 | C#4:3 E4:1 | G#4:3 r:1 | C#4:3 E4:1 | F#4:3 D4:1 | D4:2 G#4 | E4:3 r:1", 0.46).line(a2, "C#4:3 E4:1 | D4:3 r:1 | C#4:3 E4:1 | G#4:3 r:1 | C#4:3 E4:1 | F#4:3 D4:1 | D4:2 G#4 | E4:3 r:1", 0.5, up=2)
    s.part("ocarina", 0, 0.05, 0.42).line(b, SUMMER_B, 0.56)
    s.part("flute", -1, 0.05, 0.42).line(r[2], lazy, 0.5, up=12)
    s.part("fiddle", -1, -0.4, 0.34).line(b2, SUMMER_B, 0.62, up=2).line(a2, SUMMER_A, 0.62, up=14)
    s.part("vibraphone", 0, 0.3, 0.4).line(c, SUMMER_C, 0.55).arp(b, 8, "3+4+5 - - - . . 3+4 -", lo=45, vel=0.32, ring=2).arp(A[2], 24, "3+4+5 - - - . . 3+4 -", lo=45, vel=0.30, ring=2)
    s.part("strumstick", -3, -0.45, 0.26).strum(r[1], s.bars - r[1], "D . d u . u d u", lo=50, vel=0.5)
    s.part("bass_pizz", -2, 0.05, 0.16).bass(r[1], s.bars - r[1], "R - . 5 R . 5 8", lo=28, vel=0.6)
    s.part("cajon", -5, 0.1, 0.2).hits(r[1], s.bars - r[1], "X . . . x . x .", "Cajon_hit3_mp|Cajon_hit3_p", vel=0.55).hits(r[1], s.bars - r[1], ". . x o . o x o", "Cajon_hit1|Cajon_hit2_pp", vel=0.5)
    s.part("shaker", -13, 0.6, 0.2).hits(A[1], s.bars - A[1], "o x o x o x o x", "Mid_ShakerLowFaster", vel=0.42)
    s.part("violas", -9, 0.35, 0.4).pad(b, 16, 54, 71, 3, 0.38).pad(b2, 16, 54, 73, 3, 0.44)
    s.part("violins", -6, -0.5, 0.42, width=1).pad(a2, 8, 66, 82, 2, 0.44)
    s.part("claps", -14, -0.3, 0.36).hits(r[2], 12, ". . x . . . x .", "Clap_rr[1-5]", vel=0.36).hits(a2, 8, ". . x . . . x x", "Clap_rr[1-5]", vel=0.4)
    return s


# --- the village: whoever comes near somebody's door hears who lives there ----------------------------------

def bakery():
    """Doro has been up since three. So has the dough."""
    s = Song("bakery", 126, hall="room", wet=0.8, swing=0.08, target=-17.0)
    s.form("in A A B A C B A", {"in": "C | C | F | G7", "A": "C | F | G7 | C | Am7 | D7 | G7 | C", "B": "F | C/E | Dm7 G7 | C | F | C/E | D7 | G7", "C": "Am | E7 | Am | E7 | F | C/E | D7 | G7"})
    A, B, c = s.sections["A"], s.sections["B"], s.at("C")
    tune = """G4:.5 C5 D5 G5:1 E5:.5 D5 C5 | A4:.5 C5 F5:1 A5:.5 G5 F5:1 | B4:.5 D5 F5 D5 G5:1 F5 | E5:1 C5' r:2 |
              C5:.5 E5 A5:1 G5:.5 E5 C5:1 | D5:.5 F#5 A5 F#5 C6:1 A5 | G5:.5 F5 D5 B4 G4:1 B4 | C5:2 r"""
    wide = """A5:1.5 G5:.5 F5:1 C5 | G5:1.5 F5:.5 E5:1 C5 | D5:1 F5 B4 D5 | E5:3 r:1 | A5:1.5 G5:.5 F5:1 A5 | G5:1 E5 C5 E5 | D5:1 F#5 A5 C6 | B5:2 G5:1 r"""
    crumbs = """A3:1 C4 E4 C4 | B3:1 G#3 E3:2 | A3:1 C4 E4 A3 | G#3:1 B3 E3:2 | F3:1 A3 C4 A3 | G3:1 C4 E3:2 | F#3:1 A3 D3 F#3 | G3:1 B3 D4 r"""
    s.part("clarinet", 0, 0.2, 0.34).line(A[0], tune, 0.6, leg=0.85).line(A[2], tune, 0.62, leg=0.85).line(A[3], tune, 0.64, leg=0.85)
    s.part("flute", -1, -0.25, 0.38).line(A[1], tune, 0.58, up=12, leg=0.85).line(A[3], tune, 0.6, up=12, leg=0.85).line(c, "r:4 | r:2 E6:.5 B5 G#5 B5 | r:4 | r:2 G#5:.5 B5 E6:1 | r:4 | r:2 G5:.5 C6 E6:1 | r:4 | G5:.5 A5 B5 C6 D6:1 r", 0.5)
    s.part("oboe", 0, 0.35, 0.38).line(B[0], wide, 0.56).line(B[1], wide, 0.58)
    s.part("violins", -2, -0.4, 0.4, width=1).line(B[1], wide, 0.56)
    s.part("bassoon", -1, 0.05, 0.26).bass(0, 28, "R . . . 5 . . .", lo=41, vel=0.6, ring=0.7).line(c, crumbs, 0.66, leg=0.75).bass(c + 8, 16, "R . . . 5 . . .", lo=41, vel=0.6, ring=0.7)
    s.part("bass_pizz", -3, 0, 0.18).bass(0, s.bars, "R . . . 5 . . .", lo=31, vel=0.56, ring=0.9)
    s.part("violas_pizz", -5, 0.45, 0.26).arp(0, s.bars, ". . 3+4 . . . 3+5 .", lo=45, vel=0.48, ring=0.5)
    s.part("kalimba", -6, -0.5, 0.34).arp(A[1], 16, "0 3 4 3 5 3 4 3", lo=59, vel=0.46, ring=0.8).arp(B[1], 16, "0 3 4 3 5 3 4 3", lo=59, vel=0.46, ring=0.8)
    s.part("woodblock", -15, 0.5, 0.26, name="spoon").hits(0, s.bars, ". . x . . x x .", "wood_click_mp", vel=0.4)
    s.part("framedrum", -9, 0.1, 0.24, name="dough").hits(A[0], s.bars - A[0], "X . . . x . . .", MUTED, vel=0.5)
    s.part("claps", -15, -0.2, 0.3, name="flour").hits(B[1], 16, ". . x . . . x .", "Clap_rr[1-5]", vel=0.38)
    s.part("triangle", -15, 0.6, 0.36).hits(A[1], 40, "x . . . . . . .", "Triangle1_Hit", vel=0.36)
    return s


def forge():
    """Seven strokes to a horseshoe. Petra has tried it with eight."""
    s = Song("forge", 138, beats=3.5, hall="room", wet=1.0, target=-16.5)
    s.form("in in A A B A B C A A", {"in": "Dm | Dm | C | Dm", "A": "Dm | Dm | C | Dm | Bb | C | Dm | A7sus4", "B": "F | C | Gm7 | A | F | C | Bb | A", "C": "Bb | Bb | F/A | F/A | Gm7 | Gm7 | A | A"})
    A, B, c, i = s.sections["A"], s.sections["B"], s.at("C"), s.sections["in"]
    tune = "A4:1 D5 E5:1.5 | A5:2 G5:.5 F5:1 | E5:1 G5 C5:1.5 | D5:3 r:.5 | D5:1 F5 Bb5:1.5 | A5:.5 G5 E5:1 C5:1.5 | F5:1 E5 D5:1.5 | E5:3 r:.5"
    bold = "C5:2 F5:1.5 | E5:1 D5 C5:1.5 | Bb4:1 D5 G5:1.5 | E5:3 r:.5 | C5:1 F5 A5:1.5 | G5:1 E5 C5:1.5 | D5:1 F5 Bb5:1.5 | A5:3 r:.5"
    glow = "F5:3.5~ | F5:2 D5:1.5 | C5:3.5~ | C5:2 A4:1.5 | D5:3.5~ | D5:2 Bb4:1.5 | C#5:3.5~ | C#5:3 r:.5"
    s.part("fiddle", 0, -0.3, 0.32).line(A[0], tune, 0.62).line(A[1], tune, 0.64).line(B[0], bold, 0.62).line(A[2], tune, 0.66).line(B[1], bold, 0.66).line(A[3], tune, 0.66).line(A[4], tune, 0.7)
    s.part("violas", -0.5, 0.4, 0.44, name="violas sing", width=1).line(B[0], bold, 0.6, up=-12).line(B[1], bold, 0.66, up=-12)
    s.part("horn", -1, 0.4, 0.5).line(A[3], "D4:3.5~ | D4:3.5 | C4:3.5 | D4:3.5 | D4:3.5 | E4:3.5 | D4:3.5 | E4:3 r:.5", 0.55, up=-12).line(A[4], "F4:3.5 | D4:3.5 | E4:3.5 | F4:3.5 | F4:3.5 | E4:3.5 | F4:3.5 | E4:3 r:.5", 0.6, up=-12)
    s.part("violins", -1, -0.45, 0.44, width=1).line(c, glow, 0.52).line(A[4], tune, 0.6, up=0)
    s.part("clarinet", -1.5, 0.3, 0.34).line(A[1], tune, 0.54, up=-12).line(A[2], tune, 0.54)
    s.part("cellos", 0, 0.25, 0.3, name="cellos dig").arp(0, c, "0 . 0 . 2 . 2", lo=38, vel=0.58, ring=0.45).arp(c + 8, 16, "0 . 0 . 2 . 2", lo=38, vel=0.62, ring=0.45).bass(c, 8, "R - - - - - -", lo=38, vel=0.46)
    s.part("violas", -5, 0.15, 0.32).arp(A[1], 24, "3 3 4 3 4 3 4", lo=43, vel=0.46, ring=0.4).pad(c, 8, 53, 70, 3, 0.44).arp(A[3], 16, "3 3 4 3 4 3 4", lo=43, vel=0.5, ring=0.4)
    s.part("strumstick", -4, -0.5, 0.26).strum(A[0], 40, "D . d . D . u", lo=50, vel=0.52).strum(A[3], 16, "D . d . D . u", lo=50, vel=0.54)
    s.part("bass_pizz", -3, 0, 0.18).bass(i[1], s.bars - i[1], "R . . . 5 . .", lo=28, vel=0.62, ring=0.9)
    s.part("framedrum", -4.5, 0.05, 0.28, name="bellows").hits(i[1], c - i[1], "X . o . x . o", LOW, vel=0.56).hits(c, 8, "X . . . . . .", LOW, vel=0.44).hits(A[3], 16, "X . o . x . x", LOW, vel=0.6)
    anvil = s.part("triangle", -8, 0.55, 0.5, name="anvil")
    anvil.hits(0, c, "x . . . x . x", "Triangle1_Hit", vel=0.5, semis=-11).hits(c, 8, "x . . . . . .", "Triangle1_Hit", vel=0.42, semis=-11).hits(A[3], 16, "x . . . x . x", "Triangle1_Hit", vel=0.52, semis=-11)
    s.part("claps", -15, -0.25, 0.34).hits(B[1], 8, ". . . . x . x", "Clap_rr[1-5]", vel=0.42).hits(A[4], 8, ". . . . x . x", "Clap_rr[1-5]", vel=0.44)
    s.part("timpani", -9, 0.1, 0.45).sound(A[3] - 1, 0, "Timpani1_Roll_v3", 0.42)
    return s


def weaver():
    """Rhea says it with her hands. Nothing in here breathes: everything is plucked or struck."""
    s = Song("weaver", 112, beats=3, hall="hall", wet=0.8, target=-17.5)
    s.form("in A A B A C B A", {"in": "A | B/A | A | B/A", "A": "A | B/A | A | B/A | F#m7 | D | E | A", "B": "D | E | C#m7 | F#m7 | Bm7 | E | A | E7", "C": "F#m7 | C#m7 | D | A/C# | Bm7 | F#m7 | D | E7"})
    A, B, c = s.sections["A"], s.sections["B"], s.at("C")
    tune = "E5:1 A5 B5 | D#5:1.5 F#5:.5 B4:1 | E5:1 A5 C#6 | B5:3 | A5:1 F#5 C#5 | D5:1 F#5 A5 | G#5:1.5 F#5:.5 E5:1 | E5:2 r:1"
    fine = "F#5:1 A5 D6 | B5:2 G#5:1 | G#5:1 E5 C#5 | A5:3 | B4:1 D5 F#5 | G#5:1 F#5 E5 | C#5:1.5 D5:.5 E5:1 | D5:2 r:1"
    slow = "A4:2 C#5:1 | E5:2 G#4:1 | F#5:2 D5:1 | E5:2 C#5:1 | D5:2 F#5:1 | C#5:2 A4:1 | F#5:1 E5 D5 | B4:2 r:1"
    s.part("vibraphone", 0, -0.2, 0.42).line(A[0], tune, 0.56).line(A[1], tune, 0.54).line(B[0], fine, 0.58).line(A[3], tune, 0.58)
    s.part("marimba", -1, 0.25, 0.34).line(A[1], tune, 0.56, up=-12).line(A[2], tune, 0.6).line(B[1], fine, 0.6).line(A[3], tune, 0.58, up=-12)
    s.part("piano", -1, 0.05, 0.4).line(c, slow, 0.5).line(B[1], fine, 0.5)
    s.part("kalimba", -3, 0.5, 0.36, name="warp").arp(0, s.bars, "0 . 3 . 4 .", 0.5, lo=57, vel=0.5, ring=0.9)
    s.part("harp", -3, -0.5, 0.4, name="weft").arp(A[0], s.bars - A[0], ". 3 . 5 . 4", 0.5, lo=45, vel=0.5, ring=1.2)
    s.part("violas_pizz", -6, 0.4, 0.3).arp(A[1], s.bars - A[1], ". 3+4 3+5", 1, lo=45, vel=0.44, ring=0.5)
    s.part("violins_pizz", -5, -0.35, 0.34).arp(A[2], 32, "3 4 5 6 5 4", 0.5, lo=52, vel=0.42, ring=0.4)
    s.part("cellos_pizz", -3, 0.15, 0.26).bass(A[0], s.bars - A[0], "R . . . 5 .", 0.5, lo=38, vel=0.54, ring=1)
    s.part("woodblock", -15, 0.55, 0.28, name="loom").hits(0, s.bars, "x . . . o .", "wood_click_mp", 0.5, vel=0.42).hits(0, s.bars, ". . . x . .", "wood_click3_vl1", 0.5, vel=0.4)
    s.part("shaker", -13, -0.6, 0.26, name="shuttle").hits(A[0], s.bars - A[0], "x o o x o o", "Mid_ShakerLowFaster", 0.5, vel=0.4)
    s.part("framedrum", -11, 0.05, 0.26).hits(A[2], 32, "X . . x . .", MUTED, 0.5, vel=0.42)
    s.part("glockenspiel", -12, 0.3, 0.55).line(A[3], "r:3 | r:1 B5:.5 D#6 F#6:1 | r:3 | r:1 F#5:.5 B5 D#6:1 | r:3 | r:1 A5:.5 D6 F#6:1 | r:3 | r:1 E6:.5 C#6 A5:1", 0.36)
    return s


def wagon():
    """Everything must go. Kass has said so for eleven years."""
    s = Song("wagon", 116, hall="room", wet=0.8, swing=0.10, target=-16.5)
    s.form("in A A B A C B A", {"in": "Am | Am | Dm | E7", "A": "Am | Am | Dm | E7 | Am | F | Bm7b5 E7 | Am", "B": "C | G | Am | E7 | F | C/E | Dm7 | E7", "C": "Dm | Am | E7 | Am | Dm | Am | F | E7"})
    A, B, c = s.sections["A"], s.sections["B"], s.at("C")
    tune = """E5:.5 A5 B5 C6:1 B5:.5 A5:1 | E5:1.5 D#5:.5 E5:2 | D5:.5 F5 A5 F5 D5:1 F5 | E5:1.5 D5:.5 B4:1 G#4 |
              A4:.5 C5 E5 A5:1.5 G5:1 | F5:1 A5 C5 F5 | D5:.5 F5 B5:1 G#5:.5 F5 E5:1 | A5:3 r:1"""
    sell = "G5:1.5 E5:.5 C5:1 E5 | D5:1.5 B4:.5 G4:1 B4 | C5:.5 D5 E5:1 A5 G5 | G#5:3 r:1 | A5:1.5 G5:.5 F5:1 C5 | G5:1.5 F5:.5 E5:1 C5 | D5:1 F5 A5 F5 | E5:2 G#4:1 B4"
    wink = "D4:.5 F4 A4 D4 F4:1 D4 | C4:.5 E4 A4 C4 E4:1 C4 | B3:.5 D4 G#4 B3 D4:1 E4 | A3:2 E3:1 r | D4:.5 F4 A4 D4 F4:1 D4 | C4:.5 E4 A4 C4 E4:1 A3 | F3:1 A3 C4 A3 | E3:2 G#3:1 r"
    s.part("fiddle", 0, -0.3, 0.32).line(A[0], tune, 0.64).line(A[2], tune, 0.66).line(B[1], sell, 0.66).line(A[3], tune, 0.7)
    s.part("clarinet", 0, 0.3, 0.34).line(A[1], tune, 0.6).line(B[0], sell, 0.6).line(A[3], tune, 0.56, up=-12)
    s.part("harmonica", -3, 0.1, 0.34, hi=3600).line(B[1], sell, 0.52).pad(A[1], 8, 57, 72, 2, 0.40)
    s.part("bassoon", 0, 0.05, 0.28).line(c, wink, 0.64, leg=0.7)
    s.part("flute", -2, -0.1, 0.4).line(c, "r:4 | r:2 E5:.5 A5 C6:1 | r:4 | r:2 C6:.5 B5 A5:1 | r:4 | r:2 E5:.5 A5 C6:1 | r:4 | G#5:.5 A5 B5 D6 E6:1 r", 0.54)
    s.part("strumstick", -2.5, -0.5, 0.26).strum(0, s.bars, ". . D . . u D u", lo=50, vel=0.52)
    s.part("violas_pizz", -6, 0.45, 0.26).arp(A[1], s.bars - A[1], ". . 3+4 . . . 3+5 .", lo=45, vel=0.46, ring=0.5)
    s.part("bass_pizz", -1.5, 0, 0.18).bass(0, s.bars, "R . . R 5 . R .", lo=28, vel=0.62, ring=0.9)
    s.part("cajon", -5, 0.1, 0.2).hits(A[0], s.bars - A[0], "X . . x . . x .", "Cajon_hit3_mp|Cajon_hit3_p", vel=0.55).hits(A[0], s.bars - A[0], ". o x . o x . o", "Cajon_hit1|Cajon_hit2_pp", vel=0.48)
    s.part("tambourine", -12, 0.6, 0.32, name="coins").hits(A[1], s.bars - A[1], ". . x . . . x x", "Tamb1_Hit_v2|Tamb1_Shake", vel=0.4)
    s.part("claps", -14, -0.2, 0.32).hits(B[1], 16, ". . . x . . x .", "Clap_rr[1-5]", vel=0.42)
    s.part("violins", -5, -0.4, 0.4, width=1).pad(B[1], 16, 62, 79, 2, 0.46)
    return s


def cottage():
    """Two cups. The little box asks, and somebody lower down answers."""
    s = Song("cottage", 100, beats=3, hall="hall", wet=1.0, target=-18.0)
    s.form("in A A B A B A out", {"in": "F | Dm7 | Bbmaj7 | C7", "A": "F | Dm7 | Bbmaj7 | C7 | F/A | Bbmaj7 | Gm7 | C7 | F | Dm7 | Bbmaj7 | C7 | F/A | Bbmaj7 | C7 | F",
                                    "B": "Dm7 | Am7 | Bbmaj7 | F/A | Gm7 | Dm7 | Bbmaj7 | C7sus4", "out": "Bbmaj7 | F/A | Gm7 | C7sus4"})
    A, B, out = s.sections["A"], s.sections["B"], s.at("out")
    for bar in (B[0], B[1], A[3], out):
        s.ease(bar - 1, 1, 0.84)
    asks = "C5:1 F5 G5 | C6:3 | r:3 | r:3 | C5:1 F5 A5 | D6:2 C6:1 | r:3 | r:3 | C5:1 F5 G5 | C6:3 | r:3 | r:3 | C5:1 F5 A5 | Bb5:2 A5:1 | G5:1.5 E5:.5 C5:1 | F5:3"
    says = "r:3 | r:3 | D4:1 Bb3 F3 | G3:3 | r:3 | r:3 | D4:1 Bb3 G3 | E3:3 | r:3 | r:3 | D4:1 Bb3 F3 | G3:3 | r:3 | r:3 | r:3 | A3:3"
    heart = "D4:2 F4:1 | E4:2 C4:1 | D4:1 C4 Bb3 | A3:3 | Bb3:1 D4 G4 | F4:2 D4:1 | D4:1 C4 Bb3 | C4:3"
    s.part("glockenspiel", 0, -0.35, 0.6, name="little box").line(A[0], asks, 0.44).line(A[1], asks, 0.46).line(A[2], asks, 0.44).line(A[3], asks, 0.44)
    s.part("piano", -2, -0.1, 0.4).line(A[1], asks, 0.46).line(A[3], asks, 0.5).arp(0, s.bars, "0 3 4", 1, lo=41, vel=0.38, ring=1.8)
    s.part("cellos", 0.5, 0.35, 0.44, name="cello").line(A[0], says, 0.5).line(A[1], says, 0.54).line(B[0], heart, 0.58).line(A[2], says, 0.54).line(B[1], heart, 0.6).line(A[3], says, 0.58)
    s.part("violins", -2, -0.4, 0.48, width=1).line(B[1], "F5:3 | E5:3 | F5:2 D5:1 | C5:3 | D5:3 | A5:3 | F5:2 D5:1 | F5:3", 0.48).pad(A[3], 16, 64, 80, 2, 0.36)
    s.part("harp", -5, 0.45, 0.45).arp(A[1], s.bars - A[1], "0 . 3 . 4 .", lo=41, vel=0.4, ring=1.8)
    s.part("violas", -8, 0.2, 0.44).pad(B[0], s.bars - B[0], 53, 70, 3, 0.36)
    s.part("cellos_pizz", -6, 0.2, 0.3).bass(A[1], s.bars - A[1], "R . .", 1, lo=36, vel=0.46, ring=1.6)
    s.part("woodblock", -16, 0.5, 0.35, name="rocking chair").hits(0, s.bars, "x . . o . .", "wood_click_pp", 1, vel=0.36)
    return s


def home():
    """There's soup. He'd never say anything else, but there is always soup."""
    s = Song("home", 80, hall="room", wet=1.05, target=-17.5)
    s.form("in A A B A B A out", {"in": "G | C/G", "A": "G | C | G/B | D | Em7 | C | Am7 D7 | G", "B": "Em | Bm7 | C | G/B | Am7 | Em7 | C | D7sus4 D7", "out": "C | G/B | Am7 | D7sus4"})
    A, B, out = s.sections["A"], s.sections["B"], s.at("out")
    for bar in (B[0], B[1], out):
        s.ease(bar - 1, 1, 0.88)
    tune = "D4:1 G4 A4 D5~ | D5:1 C5:.5 B4 G4:2 | B4:1.5 A4:.5 G4:1 D4 | A4:3 r:1 | G4:1 B4 D5 E5~ | E5:1 D5:.5 C5 A4:2 | C5:1 B4:.5 A4 F#4:1 A4 | G4:3 r:1"
    work = "G4:2 B4 | A4:1.5 F#4:.5 D4:2 | E4:1 G4 C5 E5 | D5:3 r:1 | C5:1.5 B4:.5 A4:1 E4 | G4:1 B4 E5 D5 | C5:1 E5 G4 C5 | A4:3 r:1"
    s.part("cellos", 0.5, 0.2, 0.42, name="cello").line(A[0], tune, 0.58, up=-12).line(A[2], tune, 0.6, up=-12).line(B[1], work, 0.58, up=-12)
    s.part("horn", -1, 0.4, 0.5).line(B[0], work, 0.52, up=-12).line(A[3], tune, 0.56, up=-12)
    s.part("harmonica", -0.5, -0.25, 0.36, hi=3600).line(A[1], tune, 0.54)
    s.part("fiddle", -1, -0.35, 0.34).line(A[2], tune, 0.54).line(A[3], tune, 0.6, up=12).line(B[1], work, 0.56)
    s.part("clarinet", -2.5, 0.3, 0.38).line(A[1], "B3:3 D4:1 | E4:3 r:1 | D4:3 B3:1 | F#4:3 r:1 | G3:3 B3:1 | C4:3 E4:1 | C4:2 A3 | B3:3 r:1", 0.46).line(A[3], "B3:3 D4:1 | E4:3 r:1 | D4:3 B3:1 | F#4:3 r:1 | G3:3 B3:1 | C4:3 E4:1 | C4:2 A3 | B3:3 r:1", 0.48)
    s.part("strumstick", -2.5, -0.5, 0.28).arp(0, s.bars, "0 2 3 4 3 4 3 2", lo=50, vel=0.5, ring=1.2)
    s.part("harp", -7, 0.5, 0.4).arp(A[1], s.bars - A[1], "0 . 3 . 4 . 3 .", lo=43, vel=0.4, ring=1.8)
    s.part("bass_pizz", -3, 0, 0.2).bass(A[0], s.bars - A[0], "R - - . 5 - R .", lo=28, vel=0.56, ring=1.5)
    s.part("woodblock", -14, 0.45, 0.32, name="hammer").hits(A[0], s.bars - A[0] - 4, ". . x . . . x o", "wood_click3_vl1|wood_click_mp", vel=0.4)
    s.part("framedrum", -9, 0.05, 0.26).hits(A[1], s.bars - A[1], "X . . . x . o .", MUTED, vel=0.46)
    s.part("violas", -7, 0.3, 0.42).pad(B[0], s.bars - B[0], 52, 70, 3, 0.38)
    s.part("violins", -6, -0.45, 0.44, width=1).pad(B[1], 16, 62, 79, 2, 0.4)
    return s


def lake():
    """She answers. One bell: yes."""
    s = Song("lake", 66, hall="lake", wet=1.1)
    s.form("in Q A2 R B out", {**LOVE, "in": "Gmaj9 | Dadd9/F# | Gmaj9 | A7sus4", "Q": "Gadd9 | D/F# | Gadd9 | D/F# | Em7 | Bm7 | Gmaj7 | A7sus4",
                               "R": "Gadd9 | D/F# | Em7 | Bm7 | Gadd9 | D/F# | Gmaj7 | A7sus4", "out": "Gadd9 | Dadd9"})
    q, a, r, b, out = s.at("Q"), s.at("A2"), s.at("R"), s.at("B"), s.at("out")
    for bar in (a, r, out):
        s.ease(bar - 1, 1, 0.9)
    s.part("recorder_tenor", 0, -0.2, 0.55).line(q, "A4:1 D5 E5 A5~ | A5:3 r:1 | r:4 | r:4 | B4:1 D5 E5 B5~ | B5:3 r:1 | r:4 | r:4", 0.55) \
        .line(r, "A4:1 D5 E5 A5 | r:4 | B4:1 D5 G5 B5 | r:4 | A4:1 D5 G5 A5 | r:4 | B4:1 D5 G5 F#5 | E5:3 r:1", 0.52).line(out, "A4:1 D5 E5 A5~ | A5:4", 0.42)
    s.part("vibraphone", -1, 0.35, 0.65).line(r, "r:4 | A5:1 E5 D5 A4 | r:4 | B5:1 F#5 D5 B4 | r:4 | A5:1 F#5 D5 A4 | G5:1 F#5 D5 B4 | C#5:3 r:1", 0.5)
    s.part("flute", 0, 0.1, 0.55).line(a, LOVE_A2, 0.52)
    s.part("violins", -0.5, -0.4, 0.5, width=1).line(b, LOVE_B, 0.52)
    s.part("cellos", -4, 0.35, 0.45).line(b, LOVE_B, 0.45, up=-24)
    s.part("harp", -3.5, 0.25, 0.5).arp(0, s.bars - 1, "0 2 3 4 5 4 3 2", lo=38, vel=0.45, ring=2.4, dyn=[(0, 0.8), (12, 1.0), (28, 1.12), (36, 0.8)]).gliss(s.bars - 1, 0, 50, 86, 1.8, 0.35, (2, 4, 6, 9)).gliss(r + 7, 1, 57, 88, 2.2, 0.36, (2, 4, 7, 9))
    s.part("air", -7, 0, 0.6).pad(0, s.bars, 55, 76, 3, 0.55)
    s.part("violas", -9, 0.25, 0.5).pad(a, 8, 54, 71, 3, 0.36).pad(b, 8, 54, 71, 3, 0.4)
    s.part("bass", -10, 0.2, 0.3).bass(a, 24, "R - - - - - - -", lo=28, vel=0.42)
    bell = s.part("chimes", -2.5, 0.4, 0.9)
    for bar, beat, v in ((3, 2, 0.4), (q + 2, 0, 0.6), (q + 6, 0, 0.6), (a + 7, 3, 0.4), (out + 1, 2, 0.5)):
        bell.tone(bar, beat, "A5", 4, v)
    s.part("oceandrum", -19, 0, 0.3, width=1).sound(0, 0, "Sus_1", 0.4).sound(16, 0, "Sus_1", 0.4)
    return s


def lake_grey():
    """The same water without the sun. He asks. There is a gap where the bell would be."""
    s = Song("lake_grey", 60, hall="lake", wet=1.1)
    s.form("in Q A Q out", {"in": "Bm9 | Gmaj7 | Bm9 | F#m7", "Q": "Bm9 | Gmaj7 | Em9 | F#m7 | Bm9 | Gmaj7 | Em9 | F#7sus4",
                            "A": "Em9 | Bm/D | Gmaj7 | D/F# | Em7 | Bm7 | C#m7b5 | F#7sus4 F#7", "out": "Em9 | Em9 | Bm9 | Bm9"})
    q, a, r, out = s.at("Q"), s.at("A"), s.at("Q", 1), s.at("out")
    ask = "F#4:1 B4 C#5 F#5~ | F#5:3 r:1 | r:4 | r:4 | F#4:1 B4 C#5 E5~ | E5:3 r:1 | r:4 | r:4"
    s.part("recorder_tenor", 0, -0.2, 0.6).line(q, ask, 0.5).line(out, "F#4:1 B4 C#5 F#5~ | F#5:4 | r:4 | r:4", 0.4)
    s.part("clarinet", -0.5, 0.2, 0.5).line(r, ask, 0.48)
    s.part("cellos", 0, 0.3, 0.45, name="cello").line(a, """F#3:1 B3 C#4 F#4~ | F#4:2 E4:.5 D4 C#4:1 | D4:2 B3:1 G3 | F#3:3 r:1 |
        G3:1 B3 C#4 G4~ | G4:1 F#4 D4 B3 | E4:1.5 D4:.5 C#4:1 B3 | C#4:3 r:1""", 0.52)
    h = s.part("harp", -4, 0.25, 0.55)
    for bar in range(s.bars):                                   # in the third bar of every question he stops and listens
        listening = any(at + k == bar for at in (q, r) for k in (2, 6)) or bar >= s.bars - 2
        h.arp(bar, 1, "0 2 3 4 . . . ." if listening else "0 2 3 4 5 4 3 2", lo=35, vel=0.40, ring=3.0 if listening else 2.2)
    s.part("violins", -7, -0.4, 0.55, width=1).pad(a, 8, 62, 78, 2, 0.34)
    s.part("violas", -8, 0.35, 0.5).pad(q, 24, 54, 71, 3, 0.34).pad(out, 4, 54, 71, 3, 0.3)
    s.part("air", -8, 0, 0.7).pad(0, s.bars, 54, 74, 3, 0.55)
    s.part("bass", -11, 0.2, 0.3).bass(q, 24, "R - - - - - - -", lo=28, vel=0.38)
    s.part("oceandrum", -18, 0, 0.3, width=1).sound(0, 0, "Sus_1", 0.4).sound(15, 0, "Sus_1", 0.4)
    return s


NIGHT_A = """C5:2 F5:1 | A5:2 G5:1 | F5:2 D5:1 | C5:3 | D5:2 G5:1 | Bb5:2 A5:1 | G5:3 | r:3 |
             C5:2 F5:1 | A5:2 G5:1 | F5:2 D5:1 | C5:3 | Bb4:1 D5 F5 | A5:1.5 G5:.5 E5:1 | F5:3 | r:3"""
NIGHT_B = """A5:2 Bb5:1 | C6:2 A5:1 | Bb5:2 A5:1 | G5:3 | E5:2 G5:1 | F5:2 D5:1 | G5:1 F5 D5 | F5:3 |
             D5:2 F5:1 | A5:2 D5:1 | C5:2 E5:1 | F5:3 | D5:1 F5 Bb5 | A5:1 G5 E5 | F5:3 | r:3"""


def night():
    """Crickets, mostly."""
    s = Song("night", 76, beats=3, hall="hall", wet=1.15)
    s.form("in A B A out", {
        "in": "F | Bbmaj7/F | F | C7sus4", "A": "F | Fmaj7 | Bbmaj7 | F/A | Gm7 | Gm7 | C7sus4 | C7 | F | Fmaj7 | Bbmaj7 | F/A | Bbmaj7 | C7 | F | F",
        "B": "Dm7 | Dm7 | Gm7 | C7 | Am7 | Dm7 | Gm7 | C7sus4 | Bbmaj7 | Bbmaj7 | Am7 | Dm7 | Gm7 | C7 | F | C7", "out": "Bbmaj7/F | F | Bbmaj7/F | F"})
    A, b, out = s.sections["A"], s.at("B"), s.at("out")
    for bar in (b, A[1], out):
        s.ease(bar - 1, 1, 0.82)
    s.part("piano", 0, -0.05, 0.42, name="right hand").line(A[0], NIGHT_A, 0.5).line(A[1], NIGHT_A, 0.52)
    s.part("piano", -5.5, 0.08, 0.38, name="left hand").arp(0, s.bars - 1, "0 2 3 4 3 2", lo=36, vel=0.38, ring=2.4).arp(s.bars - 1, 1, "0 2 3 4 5 6", lo=36, vel=0.32, ring=3)
    s.part("clarinet", 0, 0.2, 0.45).line(b, NIGHT_B, 0.46)
    s.part("violins", -5, -0.4, 0.5, width=1).line(A[1], NIGHT_A, 0.4)
    s.part("violas", -9, 0.3, 0.5).pad(b, 32, 52, 70, 3, 0.34)
    s.part("cellos", -8, 0.4, 0.42).bass(b, 32, "R - -", 1, lo=36, vel=0.4)
    s.part("air", -10, 0, 0.6).pad(0, s.bars, 53, 74, 3, 0.5)
    s.part("glockenspiel", -15, 0.5, 0.75, name="stars").line(A[0], "r:3 | r:3 | r:3 | r:1 F6:.5 A6 C6:1 | r:3 | r:3 | r:3 | r:1 E6:.5 G6 C6:1 | r:3 | r:3 | r:3 | r:1 C6:.5 F6 A6:1 | r:3 | r:3 | r:3 | r:1 A5:.5 C6 F6:1", 0.3)
    s.part("glasses", -12, -0.5, 0.8).line(A[1], "r:3 | r:3 | r:3 | F5:3 | r:3 | r:3 | r:3 | E5:3 | r:3 | r:3 | r:3 | C6:3 | r:3 | r:3 | r:3 | F5:3", 0.4)
    return s


RAIN_A = """E5:3 D5:.5 C5 | C5:2 A4 | G4:1 C5 E5 G5 | D5:3 r:1 | E5:3 D5:.5 E5 | C5:2 A5 | G5:1 F5 D5 A4 | B4:3 r:1"""
RAIN_B = """C5:1 F5 A5:2 | G5:3 E5:1 | A5:1 G5 F5 D5 | E5:3 r:1 | C5:1 F5 A5 C6 | B5:2 G5 | A5:1 G5 E5 C5 | D5:2 B4:1 r"""


def rain():
    """Small round holes in the lake."""
    s = Song("rain", 76, hall="hall", wet=0.95)
    s.form("in A A B A out", {"in": "Am9 | Fmaj7 | Am9 | Fmaj7", "A": "Am9 | Fmaj7 | C/E | G | Am7 | Fmaj7 | Dm7 | Esus4 E",
                              "B": "Fmaj7 | C/E | Dm7 | Am7 | F | G | Am | E7", "out": "Am9 | Fmaj7 | Am9 | Am9"})
    A, b, out = s.sections["A"], s.at("B"), s.at("out")
    s.ease(A[2] - 1, 1, 0.86)
    s.part("clarinet", 0, 0.15, 0.42).line(A[0], RAIN_A, 0.52).line(A[2], RAIN_A, 0.5)
    s.part("violins", 0, -0.35, 0.45, width=1).line(A[1], RAIN_A, 0.52).line(A[2], RAIN_A, 0.52)
    s.part("oboe", 0, 0.3, 0.45).line(b, RAIN_B, 0.5)
    s.part("piano", -4, -0.05, 0.36).arp(0, s.bars - 1, "0 2 3 4 5 4 3 2", lo=40, vel=0.42, ring=1.8, dyn=[(0, 0.8), (12, 1), (24, 1.1), (36, 0.8)]).arp(s.bars - 1, 1, "0 2 3 4 5 6 . .", lo=40, vel=0.34, ring=4)
    drops = s.part("harp", -9, 0.5, 0.5, name="drops")
    rng = np.random.default_rng(12)
    for bar in range(s.bars - 1):
        for at in rng.choice(np.arange(0, 4, 0.25), 3, replace=False):
            c = s.chord(bar * 4 + at)[2]
            drops.tone(bar, float(at), int(rng.choice([m for m in c.tones(64, 9) if m <= 92])), 1.2, float(rng.uniform(0.22, 0.42)))
    s.part("violas_pizz", -10, 0.3, 0.35).arp(A[1], 24, ". . 3+4 . . . 3+5 .", lo=45, vel=0.4, ring=0.6)
    s.part("bass_pizz", -6, 0, 0.22).bass(A[0], 32, "R - - - . . 5 .", lo=33, vel=0.48, ring=1.8)
    s.part("violas", -9, 0.35, 0.45).pad(A[1], 24, 52, 69, 3, 0.36)
    s.part("cellos", -9, 0.25, 0.4).bass(b, 16, "R - - - - - - -", lo=36, vel=0.4)
    s.part("air", -11, 0, 0.6).pad(0, s.bars, 55, 74, 3, 0.5)
    return s


def cave():
    """It has been humming one note for a very long time and is pleased with it."""
    s = Song("cave", 48, hall="cave", wet=1.3, target=-20.0, bright=0.5)
    s.form("a b a c a", {"a": "Dm9 | Dm9 | Bbmaj7/D | Bbmaj7/D", "b": "Gm9/D | Gm9/D | Dm9 | Dm9", "c": "Bbmaj7 | C6 | Gm9 | A7sus4"})
    s.part("air", 0, 0, 0.7).pad(0, s.bars, 45, 66, 4, 0.55)
    s.part("cellos", -3, 0.2, 0.6, attack=0.8).bass(0, s.bars, "R - - - - - - -", lo=38, vel=0.32)
    s.part("bass", -5, -0.1, 0.5, attack=0.8).bass(4, 12, "R - - - - - - -", lo=28, vel=0.35)
    s.part("vibraphone_bowed", -2, 0.35, 0.9).line(0, "r:4 | r:4 | A4:2 D5 | E5:2 A5~ | A5:4 | r:4 | r:4 | r:4", 0.42).line(12, "r:4 | D5:2 E5 | r:4 | A4:4 | r:4 | r:4 | A5:2 E5 | D5:4", 0.4)
    s.part("glasses", -6, -0.4, 0.9).line(6, "r:4 | A5:4 | r:4 | r:4 | r:4 | F5:4 | r:4 | D6:4 | r:4 | r:4 | r:4 | r:4", 0.4)
    s.part("tubular", -9, 0.1, 0.9).tone(0, 0, "D3", 8, 0.35).tone(8, 0, "D3", 8, 0.3).tone(16, 0, "D3", 8, 0.35)
    drip = s.part("kalimba", -10, 0.5, 1.0, name="drips")
    rng = np.random.default_rng(3)
    at = 1.0
    while at < s.bars * 4 - 4:
        c = s.chord(at)[2]
        m = int(rng.choice([m for m in c.tones(62, 9) if m <= 86]))
        drip._add(at, 1, m, float(rng.uniform(0.25, 0.5)))
        if rng.random() < 0.4:
            drip._add(at + 0.31, 1, m, 0.2)
        at += float(rng.choice([1.5, 2.25, 3.0, 3.75, 5.0]))
    return s


LANTERN_A = """D5:2 G5:1 A5:2 B5:1 | D6:3 B5 | C6:2 B5:1 A5:2 G5:1 | A5:5 r:1 | D5:2 G5:1 A5:2 B5:1 | E6:3 D6 | C6:2 A5:1 B5:2 F#5:1 | G5:5 r:1"""
LANTERN_B = """B5:3 D6 | C6:2 B5:1 A5:3 | A5:3 C6 | B5:2 A5:1 G5:3 | G5:2 A5:1 B5:2 G5:1 | A5:2 B5:1 C6:3 | B5:2 A5:1 G5:2 F#5:1 | A5:5 r:1"""
LANTERN_C = """G5:2 F#5:1 E5:3 | F#5:2 E5:1 D5:3 | E5:2 G5:1 C6:3 | B5:5 r:1 | C6:2 B5:1 A5:3 | B5:2 A5:1 G5:3 | E5:2 G5:1 A5:2 G5:1 | F#5:5 r:1"""


def lantern():
    """Everybody brings a light for somebody who isn't there."""
    s = Song("lantern", 192, beats=6, hall="hall", wet=0.95)
    s.form("in A A B A C C B A out", {"in": "G | G | C/G | G", "A": "G | G | C | D | G | Em | Am7 D7 | G", "B": "Em | Am7 | D7 | G | C | Am7 | D7sus4 D7 | D",
                                      "C": "Em | D | C | G/B | Am7 | Em | C | D", "out": "C | G | C/G | G"})
    A, B, C, out = s.sections["A"], s.sections["B"], s.sections["C"], s.at("out")
    s.ease(C[0] - 1, 1, 0.85)
    s.ease(out + 2, 2, 0.8)
    s.part("recorder_soprano", -0.5, 0.2, 0.42, hi=7000).line(A[1], LANTERN_A, 0.5).line(A[3], LANTERN_A, 0.52)
    s.part("fiddle", 0, -0.25, 0.36).line(A[0], LANTERN_A, 0.52, up=-12).line(B[0], LANTERN_B, 0.56).line(B[1], LANTERN_B, 0.58).line(A[3], LANTERN_A, 0.56)
    s.part("clarinet", 0, 0.3, 0.4).line(C[0], LANTERN_C, 0.5, up=-12).line(A[2], LANTERN_A, 0.52)
    s.part("cellos", -1, 0.35, 0.4, name="cello").line(C[1], LANTERN_C, 0.52, up=-24)
    s.part("violins", -2, -0.4, 0.45, width=1).line(C[1], LANTERN_C, 0.42)
    s.part("strumstick", -5, -0.5, 0.26).arp(0, C[0], "0 2 3 4 3 2", 1, lo=50, vel=0.48, ring=2).arp(C[0], 16, "0 . 3 . 4 .", 1, lo=50, vel=0.4, ring=3).arp(B[1], 18, "0 2 3 4 3 2", 1, lo=50, vel=0.48, ring=2).arp(out + 2, 1, "0 2 3 4 5 6", 1, lo=50, vel=0.36, ring=5).arp(out + 3, 1, "0 - - - - -", 1, lo=50, vel=0.34, ring=6)
    s.part("harp", -6, 0.45, 0.42).arp(C[0], 16, "0 2 3 4 5 4", 1, lo=43, vel=0.42, ring=3).gliss(out + 3, 0, 43, 86, 4, 0.35, (7, 9, 11, 2))
    s.part("bass_pizz", -4.5, 0, 0.2).bass(A[0], s.bars - 6, "R - - 5 - -", 1, lo=31, vel=0.52)
    s.part("framedrum", -8, 0.1, 0.3).hits(A[1], 24, "X . o x . o", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", 1, vel=0.45).hits(B[1], 16, "X . o x o o", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", 1, vel=0.48)
    s.part("tambourine", -16, 0.6, 0.35).hits(B[0], 16, ". . . x . .", "Tamb1_Hit_v2", 1, vel=0.35).hits(B[1], 16, ". . . x . .", "Tamb1_Hit_v2", 1, vel=0.4)
    s.part("violas", -9, 0.3, 0.45).pad(B[0], 16, 55, 71, 3, 0.38).pad(C[0], 32, 55, 71, 3, 0.38)
    s.part("horn", -9, 0.4, 0.5).pad(B[1], 16, 48, 62, 2, 0.36)
    s.part("chimes", -9, 0.45, 0.8).tone(3, 3, "D5", 6, 0.4).tone(C[1] + 7, 3, "D5", 6, 0.4).tone(out + 3, 0, "G5", 6, 0.4)
    return s


def healer():
    """Page sixty-one."""
    s = Song("healer", 70, hall="hall", wet=1.0)
    s.form("in A B A B out", {"in": "Dm9 | Bbmaj7 | Dm9 | C", "A": "Dm9 | C/E | F | Bbmaj7 | Gm7 | F/A | Bbmaj7 | C7sus4 C7",
                              "B": "F | Dm7 | Bb | C | Am7 | Dm7 | Gm7 C7 | F", "out": "Bbmaj7 | F/A | Gm7 | Fadd9"})
    a, b, a2, b2, out = s.at("A"), s.at("B"), s.at("A", 1), s.at("B", 1), s.at("out")
    for bar in (b, a2, b2, out):
        s.ease(bar - 1, 1, 0.87)
    first = """A3:1 D4 E4 A4~ | A4:1 G4:1.5 F4:.5 E4:1 | F4:2 C4 | D4:3 r:1 | D4:1 F4 G4 Bb4 | A4:2 F4 | D4:1.5 E4:.5 F4:1 D4 | G4:3 r:1"""
    second = """C4:1 F4 G4 C5 | A4:2 F4 | Bb4:1.5 A4:.5 G4:1 F4 | G4:3 A4:1 | C5:2 G4:1 A4 | F4:2 A4 | G4:1 Bb4 A4:.5 G4 E4:1 | F4:3 r:1"""
    s.part("cellos", 0, 0.15, 0.42, name="cello").line(a, first, 0.55).line(b, second, 0.58).line(b2, second, 0.5)
    s.part("violins", 0, -0.35, 0.48, width=1).line(b2, second, 0.56, up=12)
    s.part("piano", 0, -0.1, 0.4, name="piano sings").line(a2, first, 0.5, up=12)
    s.part("piano", -4.5, -0.05, 0.36).arp(0, s.bars - 1, "0 2 3 4 3 4 3 2", lo=41, vel=0.40, ring=2.2, dyn=[(0, 0.8), (12, 1), (28, 1.15), (36, 0.75)]).arp(s.bars - 1, 1, "0 2 3 4 5 6 . .", lo=41, vel=0.32, ring=4)
    s.part("oboe", -3, 0.35, 0.5).line(a2, "r:4 | r:4 | r:2 A4:1 C5 | D5:3 r:1 | r:4 | r:4 | r:2 D5:1 F5 | E5:3 r:1", 0.45)
    s.part("violas", -8.5, 0.35, 0.45).pad(b, 24, 53, 69, 3, 0.36)
    s.part("bass", -9, 0.2, 0.25).bass(b, 24, "R - - - - - - -", lo=28, vel=0.42)
    s.part("air", -11, 0, 0.6).pad(0, s.bars, 53, 72, 3, 0.5)
    return s


BLOSSOM_A = """A4:.5 D5 E5 F#5 A5:1 | F#5:1 A5 F#5 | G5:.5 A5 B5:1 G5 | F#5:1 D5:2 | E5:.5 F#5 G5:1 E5 | C#5:1 E5 A5 | F#5:.5 G5 F#5 E5 D5:1 | E5:2 A4:1 |
               A4:.5 D5 E5 F#5 A5:1 | F#5:1 A5 F#5 | G5:.5 A5 B5:1 G5 | F#5:1 D5:2 | E5:.5 F#5 G5:1 B5 | A5:1 G5 C#5 | D5:2 r:1 | r:3"""
BLOSSOM_B = """D6:1.5 C#6:.5 B5:1 | B5:1 G5 B5 | A5:1.5 G5:.5 F#5:1 | D5:1 F#5 A5 | G5:1.5 F#5:.5 E5:1 | C#5:1 E5 G5 | F#5:1 A5 D6 | A5:2 r:1 |
               D6:1.5 C#6:.5 B5:1 | B5:1 D6 B5 | A5:1.5 B5:.5 A5:1 | F#5:1 D5 F#5 | E5:1 G5 B5 | A5:1 G5 E5 | D5:2 r:1 | r:3"""
BLOSSOM_C = """B4:1 D5 F#5 | E5:1.5 D5:.5 B4:1 | C#5:1 A4 C#5 | F#4:3 | B4:1 D5 G5 | F#5:1.5 E5:.5 D5:1 | E5:1 G5 E5 | C#5:3 |
               B4:1 D5 F#5 | B5:1.5 A5:.5 F#5:1 | A5:1 F#5 C#5 | A4:3 | B4:1 D5 G5 | E5:1 C#5 G4 | D5:2 r:1 | A4:.5 B4 C#5 D5 E5:1"""


def blossom():
    """Neither do I. And I'm leaving tomorrow."""
    s = Song("blossom", 184, beats=3, hall="room", wet=0.95)
    s.form("in A A B A C A B A out", {"in": "D | D | D | A7", "A": "D | D | G | D | Em7 | A7 | D | A7 | D | D | G | D | Em7 | A7 | D | D",
                                      "B": "G | G | D | D | A7 | A7 | D | D | G | G | D | Bm7 | Em7 | A7 | D | A7",
                                      "C": "Bm | Bm | F#m | F#m | G | D/F# | Em7 | F#7 | Bm | Bm | F#m | F#m | G | A7 | D | A7", "out": "G | A7 | D | D"})
    A, B, c, out = s.sections["A"], s.sections["B"], s.at("C"), s.at("out")
    s.ease(A[3] - 1, 1, 0.8)
    s.part("fiddle", 0, -0.2, 0.34).line(A[0], BLOSSOM_A, 0.6).line(A[1], BLOSSOM_A, 0.6).line(B[0], BLOSSOM_B, 0.62).line(A[3], BLOSSOM_A, 0.62).line(B[1], BLOSSOM_B, 0.64).line(A[4], BLOSSOM_A, 0.66).line(out, "r:1 B5 G5 | E5:1 C#5 E5 | D5:3 | D5:1 r:2", 0.6)
    s.part("clarinet", -1.5, 0.3, 0.34).line(A[2], BLOSSOM_A, 0.58).line(c, BLOSSOM_C, 0.58).line(A[4], BLOSSOM_A, 0.5, up=-12)
    s.part("flute", -2, 0.15, 0.4).line(A[1], BLOSSOM_A, 0.5, up=12).line(B[1], BLOSSOM_B, 0.52).line(A[4], BLOSSOM_A, 0.55, up=12)
    s.part("strumstick", -5, -0.5, 0.25).strum(0, s.bars - 1, "D u u", 1, lo=50, n=4, vel=0.46).strum(s.bars - 1, 1, "D - -", 1, lo=50, vel=0.5)
    s.part("bass_pizz", -3.5, 0, 0.18).bass(0, s.bars, "R . . 5 . .", 1, lo=33, vel=0.56, ring=1.3)
    s.part("violas_pizz", -9, 0.45, 0.28).arp(A[1], s.bars - A[1] - 1, ". 3+4 3+5", 1, lo=43, vel=0.42, ring=0.6)
    s.part("framedrum", -8.5, 0.1, 0.28).hits(A[1], 48, "X . o", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", 1, vel=0.46).hits(A[3], 48, "X . o", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", 1, vel=0.5)
    s.part("tambourine", -15, 0.6, 0.32).hits(B[0], 32, ". x x", "Tamb1_Hit_v2|Tamb1_Shake", 1, vel=0.36).hits(A[3], 48, ". x x", "Tamb1_Hit_v2|Tamb1_Shake", 1, vel=0.38)
    s.part("claps", -13, -0.2, 0.36).hits(B[1], 32, "x . . . . . x . x . . .", "Clap_rr[1-5]", 1, vel=0.34)
    s.part("violins", -8, -0.45, 0.42).pad(c, 16, 62, 78, 2, 0.4).pad(B[1], 32, 62, 78, 2, 0.4)
    s.part("cellos", -8, 0.35, 0.36).bass(c, 16, "R - -", 1, lo=38, vel=0.44)
    s.part("triangle", -17, 0.5, 0.35).hits(c, 16, "x . . . . .", "Triangle1_Hit_v2", 1, vel=0.35)
    return s


def waltz():
    """All right. Nobody knows. That makes it easier."""
    s = Song("waltz", 96, beats=3, hall="lake", wet=1.1, target=-17.5, tail=5.5, loop=False)
    s.form("in A B out", {"in": "D", "A": "Gadd9 | D/F# | Em7 | Bm7 | Gmaj7 | Em7 | D/F# | A7sus4", "B": "Gadd9 | D/F# | F#m7 | Gmaj7 | D/A | A7", "out": "Dadd9 | Dadd9"})
    a, b, out = s.at("A"), s.at("B"), s.at("out")
    s.ease(b - 1, 1, 0.86)
    s.ease(out - 2, 2, 0.74)
    s.part("recorder_tenor", 0, -0.25, 0.5).line(a, "A4:1 D5 E5 | A5:3 | G5:1 F#5 E5 | F#5:2 D5:1", 0.54).line(b, "r:3 | A4:3 | C#5:3 | D5:3 | A4:2 D5:1 | C#5:3", 0.42).line(out, "A4:3 | r:3", 0.42)
    s.part("flute", -0.5, 0.25, 0.5).line(a, "r:3 | r:1 F#5 D5 | r:3 | r:1 B4 D5 | B4:1 D5 E5 | B5:3 | A5:1 F#5 E5 | E5:3", 0.5).line(b, "A4:1 D5 E5 | A5:2 D6:1 | C#6:1 B5 A5 | B5:2 G5:1 | F#5:1 E5 D5 | G5:1 E5 C#5", 0.5).line(out, "D5:3 | r:3", 0.42)
    s.part("violins", -1, -0.4, 0.48, width=1).line(b, "A4:1 D5 E5 | A5:2 D6:1 | C#6:1 B5 A5 | B5:2 G5:1 | F#5:1 E5 D5 | G5:1 E5 C#5", 0.6, dyn=[(0, 0.85), (2, 1.15), (6, 0.8)]).line(out, "D5:3 | r:3", 0.4)
    s.part("cellos", -3, 0.35, 0.44).line(a, "r:3 | r:3 | r:3 | r:3 | B2:3 | E3:3 | F#3:3 | A3:2 G3:1", 0.42).line(b, "B3:3 | A3:2 F#3:1 | A3:3 | G3:2 B3:1 | A3:3 | G3:3", 0.5).line(out, "F#3:3 | r:3", 0.4)
    s.part("violas", -8, 0.2, 0.45).pad(a + 4, 4, 54, 71, 3, 0.34).pad(b, 7, 54, 71, 3, 0.42)
    s.part("harp", -2.5, 0.2, 0.42).arp(0, s.bars - 2, "0 2+3 3+4", 1, lo=43, vel=0.44, ring=1.8, dyn=[(0, 0.85), (9, 1.05), (12, 1.15), (15, 0.8)]).gliss(b - 1, 1, 57, 86, 2, 0.32, (2, 4, 7, 9)).gliss(out, 0, 50, 86, 2.4, 0.3, (2, 4, 6, 9))
    s.part("bass_pizz", -6, 0, 0.2).bass(a, 14, "R . .", 1, lo=33, vel=0.5, ring=1.6)
    s.part("air", -9, 0, 0.6).pad(0, s.bars, 55, 76, 3, 0.5)
    s.part("chimes", -2.5, 0.4, 0.9).tone(a + 7, 2, "A5", 3, 0.36).tone(out + 1, 0, "A5", 5, 0.55)
    return s


def sunflower():
    """The longest night. One man, one candle, and somebody at the garden wall."""
    s = Song("sunflower", 58, hall="hall", wet=1.1)
    s.form("in A A2 B A2 out", {**LOVE, "in": "Gadd9 | Dadd9/F#", "out": "Gadd9 | D/F# | Gadd9 | Dadd9"}, up=-7)
    a, b, m, c, out = s.at("A"), s.at("A2"), s.at("B"), s.at("A2", 1), s.at("out")
    for bar in (b, m, c, out):
        s.ease(bar - 1, 1, 0.84)
    s.part("cellos", 0, 0.15, 0.42, name="cello").line(a, LOVE_A, 0.55, up=-19).line(c, LOVE_A2, 0.5, up=-19).line(out, "A4:1 D5 E5 A5~ | A5:4 | r:4 | r:4", 0.42, up=-19)
    s.part("violas", 0, 0.3, 0.45).line(b, LOVE_A2, 0.52, up=-7)
    s.part("violins", 0, -0.35, 0.48, width=1).line(m, LOVE_B, 0.58, up=-7).line(c, LOVE_A2, 0.62, up=5)
    s.part("horn", -5, 0.4, 0.55).line(m, LOVE_HORN, 0.42, up=-7).line(c, LOVE_HORN, 0.45, up=-7)
    s.part("harp", -5, 0.3, 0.45).arp(b, 24, "0 2 3 4 5 4 3 2", lo=43, vel=0.40, ring=2.4, dyn=[(0, 0.8), (16, 1.1)]).arp(out, 4, "0 2 3 4 5 - - -", lo=43, vel=0.32, ring=3)
    s.part("air", -9, 0, 0.6).pad(0, s.bars, 52, 72, 3, 0.55, dyn=[(0, 0.7), (18, 1.1), (34, 0.75)])
    s.part("violas", -8, 0.4, 0.45, name="violas below").pad(m, 16, 50, 67, 3, 0.4)
    s.part("bass", -9, 0.2, 0.25).bass(b, 24, "R - - - - - - -", lo=28, vel=0.42, dyn=[(0, 0.7), (16, 1.1)])
    s.part("glockenspiel", -15, -0.5, 0.8, name="stars").line(c, "r:4 | r:1 D6:.5 G6 B5:2 | r:4 | r:1 E6:.5 F#6 B5:2 | r:4 | r:1 D6:.5 G6 B5:2 | r:4 | r:1 B5:.5 D6 G6:2", 0.3)
    s.part("cymbal", -14, 0, 0.5).sound(c, 0, "cresc_4s", 0.4)
    return s


def sun():
    """Over the hill, past the mountains, straight to one flower."""
    s = Song("sun", 72, hall="hall", wet=1.1, target=-16.5)
    s.form("a b c d", {"a": "Dsus2 | Dsus2 | Gadd9/D | Gadd9/D | Dsus2 | Dsus2 | A7sus4 | A7sus4", "b": "Bm7 | Bm7 | Gmaj7 | Gmaj7 | D/F# | D/F# | A7sus4 | A7sus4",
                       "c": "Bm7 | F#m7 | Gmaj7 | D/F# | Em7 | D/F# | Gmaj7 | A7sus4", "d": "Gadd9 | Gadd9 | A7sus4 | A7sus4 | Gadd9 | Gadd9 | A7sus4 | A7sus4"})
    a, b, c, d = s.at("a"), s.at("b"), s.at("c"), s.at("d")
    s.loop_bar = d
    rise = [(0, 0.55), (8, 0.8), (16, 1.0), (23.5, 1.35), (24, 0.75), (32, 0.8)]
    s.part("harp", -2.5, 0.3, 0.45).arp(0, 32, "3 4 5 6 5 4", lo=45, vel=0.45, ring=1.8, dyn=rise)
    s.part("air", -5, 0, 0.6).pad(0, 32, 55, 78, 4, 0.55, dyn=rise)
    s.part("violins_trem", -6, -0.35, 0.5, width=1).pad(b, 24, 66, 83, 2, 0.42, dyn=[(0, 0.7), (15.5, 1.35), (16, 0.7), (24, 0.75)])
    s.part("violins", 0, -0.3, 0.48, width=1).line(b, "A4:4~ | A4:4 | D5:4~ | D5:4 | E5:4~ | E5:4 | A5:4~ | A5:4", 0.45).line(c, "D5:2 F#5 | A5:2 E5 | F#5:2 B5 | A5:2 F#5 | G5:2 B5 | A5:2 D6 | B5:2 D6 | E6:4", 0.6, dyn=[(0, 0.9), (8, 1.25)]) \
        .line(d, "D6:4~ | D6:4 | r:4 | r:4 | A4:1 D5 E5 A5~ | A5:4 | r:4 | r:4", 0.38)
    s.part("horn", -3, 0.4, 0.55).line(c, "F#3:4 | A3:4 | D3:4 | F#3:4 | G3:4 | A3:4 | B3:4 | A3:4", 0.5, dyn=[(0, 0.8), (8, 1.3)])
    s.part("cellos", -4, 0.35, 0.4).bass(a, 24, "R - - - - - - -", lo=38, vel=0.45, dyn=rise).bass(d, 8, "R - - - - - - -", lo=38, vel=0.34)
    s.part("violas", -6, 0.25, 0.45).pad(b, 24, 52, 70, 3, 0.4, dyn=[(0, 0.7), (15.5, 1.3), (16, 0.7), (24, 0.75)])
    s.part("bass", -7, 0.2, 0.25).bass(c, 8, "R - - - R - - -", lo=28, vel=0.5, dyn=[(0, 0.8), (8, 1.3)])
    s.part("framedrum", -9, 0, 0.4, name="heart").hits(d, 8, "x o . . . . . .", "HDrumL_HitMuted_v3", vel=0.42, semis=-4)
    s.part("timpani", -9, 0.1, 0.5).sound(c + 6, 0, "Timpani1_Roll_v3", 0.42)
    s.part("cymbal", -9, 0, 0.5, once=True).sound(d, 0, "cresc_7.5s", 0.5)
    s.part("marktree", -14, 0.4, 0.7, once=True).sound(d, 0, "windchimes_slowDesc1", 0.45)
    s.part("glasses", -8, -0.4, 0.85).line(d, "A5:4 | r:4 | r:4 | r:4 | r:4 | D6:4 | r:4 | r:4", 0.4)
    return s


def seen():
    """There you are."""
    s = Song("seen", 63, hall="lake", wet=1.1, target=-16.5)
    s.form("a b t", {"a": "Gadd9/D | Gadd9/D", "b": "Gadd9 | A | Bm7 | D/F# | Gmaj7 | A7sus4", "t": "Dadd9 | Gmaj7/D | Dadd9 | Gmaj7/D | Bm7 | Gmaj7 | D/F# | A7sus4"})
    a, b, t = s.at("a"), s.at("b"), s.at("t")
    s.loop_bar = t
    s.part("marktree", -9, 0.3, 0.8, once=True).sound(a, 0, "windchimes_slowAsc1", 0.5).sound(t, 0, "windchimes_desc1", 0.5)
    s.part("harp", -1.5, 0.3, 0.5).arp(a, 2, "3 4 5 6 7 8 9 10", 0.25, lo=50, vel=0.36, ring=2).arp(b, 6, "0 2 3 4 5 6 5 4", 0.25, lo=43, vel=0.45, ring=1.6, dyn=[(0, 0.8), (6, 1.3)]) \
        .gliss(t - 1, 2, 45, 90, 2, 0.5, (2, 4, 7, 9)).arp(t, 8, "0 2 3 4 5 4 3 2", lo=38, vel=0.45, ring=2.4)
    s.part("violins_trem", -5, -0.3, 0.55, width=1).pad(a, 8, 69, 86, 2, 0.40, dyn=[(0, 0.6), (8, 1.4)])
    s.part("violins", 0, -0.35, 0.5, width=1).line(b, "A4:1 D5 E5 A5 | A4:1 C#5 E5 A5 | B4:1 D5 F#5 B5 | A4:1 D5 F#5 A5 | B4:1 D5 G5 B5 | D5:1 E5 A5 D6", 0.55, dyn=[(0, 0.8), (6, 1.3)]) \
        .line(t, "D6:4~ | D6:2 B5 | A5:4~ | A5:2 F#5 | D5:1 F#5 B5:2 | A5:1 G5 F#5 G5 | A5:4 | E5:3 r:1", 0.6)
    call = "A3:1 D4 E4 A4~ | A4:3 r:1 | A4:1 E4 D4 A3~ | A3:3 r:1 | r:4 | r:4 | A3:1 D4 E4 A4~ | A4:3 r:1"
    s.part("cellos", 0, 0.2, 0.55, name="cellos above").line(t, call, 0.6)
    s.part("horn", -2.5, 0.4, 0.6).line(t, call, 0.58, up=-12)
    s.part("flute", -3, 0.15, 0.6).line(t, "r:4 | r:4 | r:4 | r:4 | F#5:2 D6 | B5:2 D6 | A5:4 | r:4", 0.5)
    s.part("cellos", -4, 0.35, 0.45).bass(b, 14, "R - - - - - - -", lo=38, vel=0.5, dyn=[(0, 0.7), (6, 1.25), (7, 1)])
    s.part("bass", -6, 0.2, 0.3).bass(b, 14, "R - - - - - - -", lo=28, vel=0.5, dyn=[(0, 0.6), (6, 1.3), (7, 1)])
    s.part("violas", -5, 0.25, 0.5).pad(b, 14, 54, 72, 3, 0.45, dyn=[(0, 0.7), (6, 1.25), (7, 1)])
    s.part("air", -5, 0, 0.7).pad(a, 16, 57, 81, 4, 0.55, dyn=[(0, 0.7), (8, 1.2), (12, 1)])
    s.part("glasses", -6, -0.4, 0.9).line(a, "A5:4 | D6:4", 0.45).line(t, "r:4 | D6:4 | r:4 | A5:4 | r:4 | r:4 | r:4 | r:4", 0.4)
    s.part("timpani", -8, 0.1, 0.5).sound(b + 4, 0, "Timpani1_Roll_v5", 0.42)
    s.part("cymbal", -7, 0, 0.55, once=True).sound(t, 0, "cresc_7.5s", 0.55)
    s.part("chimes", -3, 0.45, 0.9).tone(t, 0, "A5", 6, 0.6).tone(t + 4, 0, "A5", 6, 0.4)
    s.part("glockenspiel", -11, -0.45, 0.8).line(t, "r:1 A5:.5 D6 E6:1 A6 | r:4 | r:1 A6:.5 E6 D6:1 A5 | r:4 | r:4 | r:4 | r:1 A5:.5 D6 E6:1 A6 | r:4", 0.35)
    return s


def together():
    """I know."""
    s = Song("together", 62, hall="hall", wet=1.1, target=-16.0)
    s.form("in A A2 B A2 out", {**LOVE, "in": "Gadd9 | A7sus4", "out": "Gadd9 | D/F# | Gadd9 | Dadd9"})
    a, b, m, c, out = s.at("A"), s.at("A2"), s.at("B"), s.at("A2", 1), s.at("out")
    for bar in (b, m, out):
        s.ease(bar - 1, 1, 0.86)
    s.ease(c - 1, 1, 0.76)
    s.part("piano", 0, -0.1, 0.4, name="piano sings").line(a, LOVE_A, 0.55)
    s.part("cellos", 0, 0.2, 0.42, name="cello").line(b, LOVE_A2, 0.56, up=-12).line(m, LOVE_B, 0.55, up=-24).line(c, LOVE_UNDER, 0.55)
    s.part("violins", 1, -0.35, 0.48, width=1).line(b, "r:4 | r:2 D5:1 E5 | F#5:2 A5 | A5:3 r:1 | r:4 | r:2 D5:1 F#5 | B5:2 A5 | F#5:3 r:1", 0.48).line(m, LOVE_B, 0.66).line(c, LOVE_A2, 0.76).line(out, "A5:1 E5 D5 A4~ | A4:4 | r:4 | r:4", 0.45)
    s.part("violas", -3, 0.1, 0.48, name="violas below", width=1).line(c, LOVE_A2, 0.7, up=-12)
    s.part("flute", -3, 0.15, 0.5).line(c, LOVE_A2, 0.6, up=12)
    s.part("horn", -3, 0.4, 0.55).line(m, LOVE_HORN, 0.5).line(c, LOVE_HORN, 0.58)
    s.part("piano", -5, 0.05, 0.36).arp(0, s.bars - 1, "0 2 3 4 5 4 3 2", lo=38, vel=0.42, ring=2.2, dyn=[(0, 0.75), (10, 0.9), (18, 1.1), (26, 1.3), (34, 0.75)]).arp(s.bars - 1, 1, "0 2 3 4 5 6 7 .", lo=38, vel=0.34, ring=4)
    s.part("harp", -7, 0.4, 0.45).arp(m, 16, "0 2 3 4 5 6 5 4 3 4 5 6 7 6 5 4", 0.25, lo=43, vel=0.40, ring=1.5).gliss(c - 1, 3, 45, 88, 1, 0.45, (2, 4, 6, 9))
    s.part("violas", -7, 0.3, 0.45).pad(b, 24, 53, 71, 3, 0.42, dyn=[(0, 0.8), (8, 1.05), (16, 1.3)])
    s.part("bass", -6, 0.2, 0.25).bass(b, 24, "R - - - - - - -", lo=28, vel=0.5, dyn=[(0, 0.7), (8, 1), (16, 1.3)])
    s.part("air", -9, 0, 0.6).pad(0, s.bars, 55, 76, 3, 0.5)
    s.part("timpani", -9, 0.1, 0.5).sound(c - 1, 0, "Timpani1_Roll_v5", 0.4)
    s.part("cymbal", -8, 0, 0.55).sound(c, 0, "cresc_4s", 0.5)
    s.part("chimes", -5, 0.45, 0.9).tone(a + 7, 3, "A5", 4, 0.4).tone(out + 2, 0, "A5", 6, 0.55)
    s.part("glockenspiel", -13, -0.45, 0.7).line(c, "r:4 | r:1 A5:.5 D6 F#6:2 | r:4 | r:1 C#6:.5 E6 A6:2 | r:4 | r:1 D6:.5 F#6 A6:2 | r:4 | r:1 A5:.5 D6 F#6:2", 0.35)
    return s


def universe():
    """There was a good deal of machinery behind it. None of it squeaked."""
    s = Song("universe", 96, hall="cave", wet=0.75, target=-17.5)
    s.form("in A A B A out", {"in": "Cm | Cm | Ab | G7", "A": "Cm | Ab | Em | B7 | Cm | Ab | Fm | G7", "B": "Ab | Ab | Db | Db | B | B | Fm | G7", "out": "Ab | Ab | Cm | Cm"})
    A, b, out = s.sections["A"], s.at("B"), s.at("out")
    tune = """C4:1 G4 r:.5 G4 F4 Eb4 | C4:1 Eb4 Ab4:2 | G4:1 B4 r:.5 B4 A4 G4 | F#4:3 r:1 | C4:1 G4 r:.5 G4 F4 Eb4 | C4:1 Eb4 Ab4:1.5 G4:.5 | F4:1 Ab4 C5 Ab4 | G4:3 r:1"""
    wide = """Eb5:2 C5:1 Eb5 | Ab5:3 G5:1 | F5:2 Db5:1 F5 | Ab5:4 | F#5:2 D#5:1 F#5 | B5:3 A#5:1 | Ab5:2 F5:1 C5 | D5:3 r:1"""
    s.part("bassoon", 0, 0.15, 0.3).line(A[0], tune, 0.6, leg=0.85).line(A[2], tune, 0.6, leg=0.85)
    s.part("clarinet", 0, -0.2, 0.34).line(A[1], tune, 0.58, up=12, leg=0.9).line(A[2], tune, 0.5, up=12, leg=0.9)
    s.part("organ", -4, 0, 0.5).pad(0, 4, 48, 67, 3, 0.45).pad(b, 8, 48, 71, 4, 0.55).pad(A[2], 8, 48, 67, 3, 0.45).pad(out, 4, 48, 67, 3, 0.4)
    s.part("organ", -5, 0.05, 0.45, name="pedals").bass(b, 8, "R - - - - - - -", lo=36, vel=0.5)
    s.part("glasses", 0, -0.35, 0.7).line(b, wide, 0.55)
    s.part("violins_trem", -7, 0.35, 0.5, width=1).pad(b, 8, 63, 80, 2, 0.42)
    s.part("glockenspiel", -8, 0.45, 0.45, name="clockwork").arp(0, s.bars - 1, "4 6 5 6 4 6 5 7", lo=55, vel=0.38, ring=0.6)
    s.part("vibraphone", -9, -0.45, 0.45, name="more clockwork").arp(A[1], 24, "3 . 5 . 4 . 5 .", 0.75, lo=48, vel=0.38, ring=1)
    s.part("woodblock", -10, 0.5, 0.3, name="tick").hits(0, s.bars, "x . . . x . . .", "wood_click3_vl1", vel=0.4).hits(0, s.bars, ". . o . . . o .", "wood_click_mp", vel=0.36)
    s.part("bass_pizz", -4, 0, 0.25).bass(A[0], 32, "R . . 5 . . R .", lo=31, vel=0.52, ring=0.9)
    s.part("triangle", -15, -0.6, 0.5).hits(A[0], 32, "x . . . . . . .", "Triangle1_Hit_v2", vel=0.36)
    s.part("tubular", -9, 0.2, 0.8).tone(0, 0, "C4", 8, 0.4).tone(b, 0, "Ab3", 8, 0.4).tone(out + 2, 0, "C4", 8, 0.4)
    return s


def morning():
    """Everybody."""
    s = Song("morning", 84, hall="hall", wet=0.9)
    s.form("in A B A2 L out", {**AUTUMN, "L": LOVE["A2"], "A2": AUTUMN["A"], "in": "D | Gadd9", "out": "Gadd9 | D/F# | Gadd9 | Dadd9"}, up=5)
    a, b, a2, m, out = s.at("A"), s.at("B"), s.at("A2"), s.at("L"), s.at("out")
    s.ease(m - 1, 1, 0.88)
    s.ease(out + 2, 2, 0.84)
    s.part("clarinet", 0, 0.2, 0.4).line(a, AUTUMN_A, 0.56, up=5).line(a2, AUTUMN_UNDER, 0.48, up=5)
    s.part("oboe", -0.5, 0.35, 0.44).line(b, AUTUMN_B, 0.55, up=-7)
    s.part("flute", 0, -0.1, 0.45).line(a2, AUTUMN_A, 0.58, up=5).line(b, "r:4 | r:4 | r:4 | r:1 A5:.5 B5 A5:1 r | r:4 | r:4 | r:4 | r:1 E5:.5 A5 C#6:1 r", 0.45, up=5)
    s.part("violins", 0.5, -0.35, 0.46, width=1).line(a2, "r:4 | B4:2 G4 | A4:2 D5 | C#5:3 r:1 | F#4:2 A4 | B4:2 D5 | B4:2 C#5 | D5:3 r:1", 0.45, up=5).line(m, LOVE_A2, 0.62, up=5).line(out, "A4:1 E4 D4 A3~ | A3:4 | r:4 | r:4", 0.42, up=5)
    s.part("cellos", -2, 0.3, 0.4, name="cellos above").line(m, LOVE_A2, 0.5, up=-19)
    s.part("strumstick", -6, -0.5, 0.26).arp(0, m, "0 2 3 4 3 2 4 3", lo=55, vel=0.46, ring=1).strum(m, 8, "D . d . d . d u", lo=55, vel=0.42)
    s.part("harp", -6, 0.45, 0.42).arp(0, s.bars - 1, "0 2 3 4 5 4 3 2", lo=43, vel=0.40, ring=2).gliss(s.bars - 1, 0, 43, 88, 2, 0.35, (7, 9, 11, 2))
    s.part("bass_pizz", -5, 0, 0.2).bass(a, 24, "R - - - 5 - R .", lo=31, vel=0.52)
    s.part("bass", -8, 0.1, 0.25).bass(m, 8, "R - - - R - - -", lo=28, vel=0.48)
    s.part("violas", -8, 0.3, 0.44).pad(b, 24, 53, 71, 3, 0.4)
    s.part("horn", -7, 0.4, 0.5).pad(a2, 16, 48, 62, 2, 0.4)
    s.part("framedrum", -11, 0.1, 0.3).hits(a2, 16, "X . . o . o x .", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", vel=0.42)
    s.part("glockenspiel", -13, -0.4, 0.55).line(m, "r:4 | r:1 A5:.5 D6 F#6:2 | r:4 | r:1 A5:.5 C#6 E6:2 | r:4 | r:1 A5:.5 D6 F#6:2 | r:4 | r:1 A5:.5 D6 F#6:2", 0.35, up=-7)
    s.part("air", -11, 0, 0.6).pad(0, s.bars, 55, 74, 3, 0.5)
    s.part("cymbal", -13, 0, 0.5).sound(m, 0, "cresc_2s", 0.4)
    return s


def question():
    """Two people in a garden. He asks something, and this time she can simply say it."""
    s = Song("question", 56, hall="hall", wet=1.1, target=-18.5)
    s.form("in A A2 B A2 out", {**LOVE, "in": "Gadd9 | D/F#", "out": "Gadd9 | D/F# | Gadd9 | D/F# | Gadd9 | Dadd9"})
    a, b, m, c, out = s.at("A"), s.at("A2"), s.at("B"), s.at("A2", 1), s.at("out")
    for bar in (b, m, c, out):
        s.ease(bar - 1, 1, 0.82)
    s.part("piano", 0, -0.08, 0.42, name="right hand").line(a, LOVE_A, 0.48).line(b, LOVE_A2, 0.5).line(c, LOVE_A2, 0.52).line(out, "A4:1 D5 E5 A5~ | A5:4 | r:4 | r:4 | A5:1 E5 D5 A4 | D5:4", 0.42)
    s.part("piano", -5, 0.08, 0.38, name="left hand").arp(0, s.bars - 1, "0 2 3 4 5 4 3 2", lo=38, vel=0.36, ring=2.4, dyn=[(0, 0.85), (18, 1.05), (26, 1.05), (36, 0.8)]).arp(s.bars - 1, 1, "0 2 3 4 5 6 7 8", lo=38, vel=0.3, ring=4)
    s.part("violins", -1, -0.35, 0.52, width=1).line(m, LOVE_B, 0.44, up=-12).line(c, "D5:4 | D5:2 C#5 | D5:4 | C#5:3 r:1 | D5:4 | D5:2 A4 | B4:2 A4 | F#4:3 r:1", 0.36)
    s.part("violas", -8, 0.35, 0.5).pad(b, 24, 53, 69, 3, 0.34)
    s.part("cellos", -8, 0.3, 0.42).bass(b, 24, "R - - - - - - -", lo=38, vel=0.36)
    s.part("harp", -9, 0.45, 0.5).arp(m, 16, "0 . 3 . 5 . 4 .", lo=45, vel=0.36, ring=2.5)
    s.part("air", -10, 0, 0.6).pad(0, s.bars, 55, 74, 3, 0.5)
    bell = s.part("chimes", -6, 0.4, 0.9)
    for bar, beat in ((a + 7, 3), (c + 7, 3), (out + 2, 0)):
        bell.tone(bar, beat, "A5", 5, 0.42)
    return s


# --- the credits remember the whole year --------------------------------------------------------------------

def _asked_again():
    s = Song("credits asked", 66, hall="lake", wet=1.0).form("Q", {"Q": "Gadd9 | D/F# | Gadd9 | A7sus4"})
    s.ease(3, 1, 0.9)
    s.part("ocarina", 0, -0.1, 0.6).line(0, "A4:1 D5 E5 A5~ | A5:4 | r:4 | r:4", 0.5)
    s.part("harp", -4, 0.3, 0.5).arp(0, 4, "0 2 3 4 5 4 3 2", lo=38, vel=0.42, ring=2.4)
    s.part("air", -6, 0, 0.6).pad(0, 4, 55, 76, 3, 0.5)
    s.part("chimes", -2, 0.4, 0.9).tone(2, 0, "A5", 5, 0.55)
    s.part("violas", -8, 0.25, 0.5).pad(2, 2, 54, 71, 3, 0.36, dyn=[(0, 0.6), (2, 1.2)])
    return s


def _autumn_again():
    s = Song("credits autumn", 94, hall="hall", wet=0.8).form("A", {"A": AUTUMN["A"]})
    s.part("fiddle", 0, -0.3, 0.34).line(0, AUTUMN_A, 0.6)
    s.part("flute", -1, 0.2, 0.42).line(0, AUTUMN_A, 0.55, up=12)
    s.part("clarinet", -3, 0.35, 0.36).line(0, AUTUMN_UNDER, 0.5)
    s.part("strumstick", -5, -0.45, 0.28).arp(0, 8, "0 2 3 4 3 2 4 3", lo=50, vel=0.5, ring=1.0)
    s.part("bass_pizz", -4, 0, 0.2).bass(0, 8, "R - - - 5 - R .", lo=33, vel=0.55)
    s.part("framedrum", -9, 0.1, 0.3).hits(0, 8, "X . . o . o x .", "HDrumL_Hit_v3|HDrumL_HitMuted_v3", vel=0.45)
    s.part("violas", -8, 0.3, 0.42).pad(0, 8, 52, 70, 3, 0.42)
    return s


def _winter_again():
    s = Song("credits winter", 60, hall="hall", wet=1.1).form("A", {"A": "Bm9 | Gmaj7 | D | Asus4 A | Bm7 | Gmaj9 | Em7 A7 | D7sus4 D7"})
    s.part("piano", 0, 0, 0.45).line(0, WINTER_A.replace("G5:2 F#5:1 E5 | F#5:3 r:1", "G5:2 E5:1 C#5 | D5:3 r:1"), 0.52)
    s.part("piano", -5, 0.05, 0.4, name="left hand").arp(0, 8, "0 . 2 3 4 . 3 .", lo=35, vel=0.42, ring=3.5)
    s.part("vibraphone_bowed", -5, 0.4, 0.7).line(0, "F#4:4 | B4:4 | A4:4 | C#5:4 | D5:4 | D5:4 | B4:2 C#5 | C5:4", 0.4)
    s.part("violas", -8, 0.25, 0.5).pad(0, 8, 54, 71, 3, 0.36)
    s.part("cellos", -8, 0.4, 0.45).bass(0, 8, "R - - - - - - -", lo=35, vel=0.4)
    return s


def _spring_again():
    s = Song("credits spring", 138, beats=3, hall="hall", wet=0.8).form("A", {"A": SPRING["A"][:-4] + "| E7"})
    s.part("clarinet", 0, 0.15, 0.36).line(0, SPRING_A, 0.58)
    s.part("flute", -1, -0.2, 0.42).line(0, SPRING_A, 0.55, up=0)
    s.part("kalimba", -5, 0.45, 0.36).arp(0, 16, "0 2 3 4 3 2", lo=59, vel=0.5, ring=1.2)
    s.part("bass_pizz", -4, 0, 0.2).bass(0, 16, "R . . 5 . .", 1, lo=31, vel=0.55, ring=1.2)
    s.part("violas_pizz", -8, 0.4, 0.3).arp(0, 16, ". 3+4 3+5", 1, lo=43, vel=0.42, ring=0.6)
    s.part("violins", -9, -0.45, 0.42).pad(0, 16, 62, 79, 2, 0.4)
    s.part("triangle", -16, 0.6, 0.4).hits(0, 16, "x . . . . .", "Triangle1_Hit_v2", 1, vel=0.35)
    return s


def _summer_again():
    s = Song("credits summer", 82, hall="hall", wet=0.75, swing=0.07).form("A", {"A": SUMMER["A"][:-1] + "A7sus4"})
    s.part("harmonica", 0, -0.2, 0.36, hi=3600).line(0, SUMMER_A, 0.56)
    s.part("recorder_soprano", -2, 0.2, 0.42, hi=7000).line(0, SUMMER_A, 0.5, up=12)
    s.part("strumstick", -4, -0.45, 0.26).strum(0, 8, "D . d u . u d u", lo=50, vel=0.46)
    s.part("bass_pizz", -3.5, 0.05, 0.16).bass(0, 8, "R - . 5 R . 5 .", lo=33, vel=0.55)
    s.part("cajon", -8, 0.1, 0.2).hits(0, 8, "X . . . x . x .", "Cajon_hit3_mp|Cajon_hit3_p", vel=0.5)
    s.part("violas", -9, 0.35, 0.4).pad(0, 8, 54, 71, 3, 0.36)
    return s


def _question_again():
    s = Song("credits question", 60, hall="lake", wet=1.0).form("Q", {"Q": "Gadd9 | D/F# | Gadd9 | D/F# | Em7 | A7sus4"})
    s.part("recorder_tenor", 0, -0.2, 0.55).line(0, "A4:1 D5 E5 A5~ | A5:3 r:1 | r:4 | r:4 | B4:1 D5 E5 A5~ | A5:3 r:1", 0.52)
    s.part("harp", -4, 0.25, 0.5).arp(0, 6, "0 2 3 4 5 4 3 2", lo=38, vel=0.42, ring=2.4).gliss(5, 2, 45, 88, 2, 0.45, (2, 4, 7, 9))
    s.part("air", -6, 0, 0.6).pad(0, 6, 55, 76, 3, 0.55)
    s.part("chimes", -2, 0.4, 0.9).tone(2, 0, "A5", 4, 0.6)
    s.part("violins_trem", -8, -0.3, 0.5, width=1).pad(4, 2, 66, 83, 2, 0.4, dyn=[(0, 0.7), (2, 1.3)])
    s.part("timpani", -9, 0.1, 0.5).sound(4, 0, "Timpani1_Roll_v5", 0.4)
    return s


def _together_again():
    s = Song("credits together", 62, hall="hall", wet=1.1).form("B A2 out", {**LOVE, "out": "Gadd9 | D/F# | Gadd9 | D/F# | Dadd9 | Dadd9"})
    m, c, out = s.at("B"), s.at("A2"), s.at("out")
    s.ease(c - 1, 1, 0.78)
    s.ease(out - 1, 1, 0.8)
    s.part("violins", 1, -0.35, 0.48, width=1).line(m, LOVE_B, 0.68).line(c, LOVE_A2, 0.76)
    s.part("violas", -3, 0.1, 0.48, name="violas below", width=1).line(c, LOVE_A2, 0.7, up=-12)
    s.part("cellos", -1, 0.25, 0.42, name="cellos above").line(m, LOVE_B, 0.58, up=-24).line(c, LOVE_UNDER, 0.55)
    s.part("horn", -3, 0.4, 0.55).line(m, LOVE_HORN, 0.5).line(c, LOVE_HORN, 0.58)
    s.part("flute", -3, 0.15, 0.5).line(c, LOVE_A2, 0.6, up=12)
    s.part("harp", -5, 0.4, 0.45).arp(m, 16, "0 2 3 4 5 6 5 4 3 4 5 6 7 6 5 4", 0.25, lo=43, vel=0.42, ring=1.5).arp(out, 4, "0 2 3 4 5 4 3 2", lo=38, vel=0.36, ring=2.5).gliss(out + 4, 0, 38, 90, 2.5, 0.35, (2, 4, 6, 9))
    s.part("violas", -6, 0.3, 0.45).pad(m, 16, 53, 71, 3, 0.45, dyn=[(0, 0.9), (8, 1.25)]).pad(out, 6, 53, 71, 3, 0.32)
    s.part("bass", -5, 0.2, 0.25).bass(m, 16, "R - - - R - - -", lo=28, vel=0.5, dyn=[(0, 0.9), (8, 1.25)])
    s.part("timpani", -8, 0.1, 0.5).sound(c - 1, 0, "Timpani1_Roll_v5", 0.42)
    s.part("cymbal", -7, 0, 0.55).sound(m, 0, "cresc_2s", 0.45).sound(c, 0, "cresc_4s", 0.5)
    s.part("ocarina", 0, -0.1, 0.6).line(out, "A4:1 D5 E5 A5~ | A5:4 | r:4 | r:4 | r:4 | r:4", 0.45)
    s.part("air", -8, 0, 0.6).pad(m, 22, 55, 76, 3, 0.5)
    s.part("chimes", 0, 0.4, 0.9).tone(out + 2, 2, "A5", 8, 0.6)
    return s


def _credits():
    """One movement after the other, each ringing on into the next."""
    parts = [_asked_again(), _autumn_again(), _winter_again(), _spring_again(), _summer_again(), _question_again(), _together_again()]
    at, out = 0.0, np.zeros((int(260 * RATE), 2), np.float32)
    report = []
    for s in parts:
        x = s.render()
        x *= 10 ** (((-20.5 if "winter" in s.name or "question" in s.name or "asked" in s.name else -17.5 if "together" in s.name else -19.0) - mix.loudness(x)) / 20)
        i = int(at * RATE)
        out[i: i + len(x)] += x
        at += s.seconds
        report += s.report
    end = int((at + 6.0) * RATE)
    y = mix.master(out[:end], -16.5)
    k = int(3 * RATE)
    y[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None] ** 2
    return y, 0.0, report


PIECES = {f.__name__: f for f in (title, autumn, winter, spring, summer, bakery, forge, weaver, wagon, cottage, home, lake, lake_grey, night, rain, cave, lantern, healer, blossom, waltz, sunflower, sun, seen, together, universe, morning, question)}


def write(name, y, again):
    os.makedirs(OUT, exist_ok=True)
    pcm = np.clip(np.round(y * 32767), -32768, 32767).astype("<i2")
    np.save(os.path.join(OUT, name + ".npy"), pcm)
    with open(os.path.join(OUT, name + ".json"), "w") as f:
        json.dump({"again": round(float(again), 5), "seconds": round(len(y) / RATE, 3)}, f)


def play(name):
    t = time.time()
    if name == "credits":
        y, again, report = _credits()
        clashes = []
    else:
        s = PIECES[name]()
        clashes = s.clashes()
        y, again = s.finish()
        report = s.report
    write(name, y, again)
    return name, len(y) / RATE, again, mix.loudness(y), float(np.abs(y).max()), report, clashes, time.time() - t


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")] or list(PIECES) + ["credits"]
    if "--look" in sys.argv:
        for n in names:
            for s in ([PIECES[n]()] if n in PIECES else [_asked_again(), _autumn_again(), _winter_again(), _spring_again(), _summer_again(), _question_again(), _together_again()]):
                print(f"{s.name:18s} {s.bars:3d} bars {s.seconds:6.1f} s  {sum(len(p.events) for p in s.parts):5d} notes", *s.clashes(), sep="\n      " if s.clashes() else " ")
        return
    names.sort(key=lambda n: n != "credits")
    with multiprocessing.Pool(min(9, len(names))) as pool:
        for name, seconds, again, lufs, peak, report, clashes, took in pool.imap_unordered(play, names):
            print(f"{name:10s} {seconds:6.1f} s  again from {again:5.1f}  {lufs:6.1f} LUFS  peak {peak:.2f}  ({took:.0f} s)")
            for c in clashes:
                print("     ", c)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
