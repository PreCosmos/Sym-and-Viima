"""How music is written down here.

A melody is text: "A4:1 D5 E5 A5~ | A5:2 G5:.5 F#5 E5:1". A number after the colon is a
length in beats; without one a note is as long as the one before it. `r` is a rest, `~` ties
a note to the next, `!` leans on it, `'` cuts it short. A bar line in the wrong place
is an error, so nobody can lose a beat without being told.

Harmony is text as well: "Gadd9 | D/F# | Em7 A7 | D", one or more chords to a bar.
Everything that accompanies (arpeggios, strings, basses, strumming) reads it from there.
"""
import itertools
import re

import numpy as np

import mix
from band import HELD, RATE, STEPS, Air, Instrument, hash_, midi

QUALITY = {
    "": (0, 4, 7), "m": (0, 3, 7), "5": (0, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10),
    "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "add9": (0, 4, 7, 14), "madd9": (0, 3, 7, 14), "maj9": (0, 4, 7, 11, 14),
    "m9": (0, 3, 7, 10, 14), "9": (0, 4, 7, 10, 14), "sus4": (0, 5, 7), "sus2": (0, 2, 7), "7sus4": (0, 5, 7, 10),
    "m7b5": (0, 3, 6, 10), "dim": (0, 3, 6), "aug": (0, 4, 8),
}


class Chord:
    def __init__(s, name, up=0):
        m = re.fullmatch(r"([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?", name)
        if not m or m[2] not in QUALITY:
            raise ValueError(f"what chord is '{name}'?")
        s.name = name
        s.root = (pc(m[1]) + up) % 12
        s.bass = (pc(m[3]) + up) % 12 if m[3] else s.root
        s.pcs = [(s.root + i) % 12 for i in QUALITY[m[2]]]

    def tones(s, lo, count=12):
        """The bass note at or above lo, and then all chord notes above it, going up."""
        low = lo + (s.bass - lo) % 12
        out = [low]
        m = low + 1
        while len(out) < count:
            if m % 12 in s.pcs:
                out.append(m)
            m += 1
        return out


def pc(name):
    return (STEPS[name[0]] + {"#": 1, "b": -1, "": 0}[name[1:]]) % 12


def voicing(chord, lo, hi, n, before):
    """n notes for a chord that are easy to reach from the notes before."""
    pool = [m for m in range(lo, hi + 1) if m % 12 in chord.pcs]
    best, least = None, 1e9
    third = chord.pcs[1]
    for v in itertools.combinations(pool, n):
        gaps = [b - a for a, b in zip(v, v[1:])]
        cost = sum(6.0 for g in gaps if g < 2) + sum((g - 9) * 0.8 for g in gaps if g > 9) + (3.0 if gaps and gaps[0] < 4 and v[0] < 55 else 0)
        have = {m % 12 for m in v}
        cost += 5.0 * (third not in have) + 3.0 * len([p for p in chord.pcs[2:] if p not in have]) * (len(chord.pcs) <= n)
        cost += 2.0 * len([p for p in chord.pcs[3:] if p not in have])
        cost += 1.5 * (sum(1 for m in v if m % 12 == third) > 1)
        if before:
            cost += sum(abs(a - b) for a, b in zip(v, before)) * 0.75
        else:
            cost += abs(sum(v) / n - (lo + hi) / 2) * 0.5
        if cost < least:
            best, least = v, cost
    return best


class Song:
    def __init__(s, name, bpm, beats=4, hall="hall", wet=1.0, target=-17.0, tail=6.5, swing=0.0, loop=True, press=True, bright=1.5):
        s.name, s.beats, s.hall, s.wet, s.target, s.tail = name, beats, hall, wet, target, tail
        s.swing, s.loop, s.press, s.bright = swing, loop, press, bright
        s.points = [(0.0, float(bpm))]
        s.parts = []
        s.harmony = []                      # (from beat, to beat, Chord)
        s.sections = {}
        s.bars = 0
        s.loop_bar = 0                      # after the first time it starts again from here
        s._clock = None

    # --- form -------------------------------------------------------------------------

    def form(s, order, chords, up=0):
        """order: "in A A B out"; chords: what each of them stands on. "A^" is A, a whole step higher."""
        for name in order.split():
            s.sections.setdefault(name, []).append(s.bars)
            lift = 2 * name.count("^")
            for bar in chords[name.rstrip("^")].split("|"):
                names = bar.split()
                size = s.beats / len(names)
                for i, c in enumerate(names):
                    at = s.bars * s.beats + i * size
                    s.harmony.append((at, at + size, Chord(c, up + lift)))
                s.bars += 1
        return s

    def at(s, name, k=0):
        return s.sections[name][k]

    def chord(s, beat):
        for a, b, c in s.harmony:
            if a - 1e-6 <= beat < b - 1e-6:
                return a, b, c
        return s.harmony[-1]

    # --- time ---------------------------------------------------------------------------

    def tempo(s, bar, bpm):
        """From the last point to this one the tempo changes steadily."""
        s.points.append((bar * s.beats, float(bpm)))

    def ease(s, bar, bars=1, by=0.86):
        """Takes its time towards the end of a phrase and then goes on as before."""
        now = float(np.interp(bar * s.beats, *zip(*sorted(s.points))))
        s.tempo(bar, now)
        s.tempo(bar + bars - 0.02, now * by)
        s.tempo(bar + bars, now)

    def time(s, beat):
        if s._clock is None:
            x = np.arange(0, (s.bars + 8) * s.beats + 1, 1 / 32)
            v = np.interp(x, *zip(*sorted(s.points)))
            s._clock = (x, np.concatenate([[0.0], np.cumsum(60.0 / v[:-1] / 32)]))
        if s.swing and abs(beat % 1 - 0.5) < 1e-3:
            beat += s.swing
        return float(np.interp(beat, *s._clock))

    @property
    def seconds(s):
        return s.time(s.bars * s.beats)

    def part(s, inst, db=0.0, pan=0.0, send=0.35, **how):
        p = Part(s, inst, db, pan, send, **how)
        s.parts.append(p)
        return p

    # --- sound ----------------------------------------------------------------------------

    def render(s, loop=False):
        """With `loop` the end rings on over the first bars of the next time round."""
        n = int((s.seconds + s.tail) * RATE)
        again = (s.loop_bar * s.beats, s.seconds - s.time(s.loop_bar * s.beats)) if loop else None
        dry, wet = np.zeros((n, 2), np.float32), np.zeros((n, 2), np.float32)
        s.report = []
        for p in s.parts:
            if not p.events:
                continue
            x = p.render(n, again)
            level = mix.loudness(x)
            x *= 10 ** ((-20.0 + p.db - level) / 20)
            x = mix.place(x, p.pan, p.width)
            s.report.append((p.name, len(p.events), min(e["m"] for e in p.events), max(e["m"] for e in p.events), p.db))
            dry += x
            wet += x * p.send
        return dry + mix.reverb(wet, s.hall) * s.wet

    def finish(s):
        """(sound, seconds from where it starts again)"""
        y = mix.master(s.render(s.loop), s.target, ((9000, s.bright),), s.press)
        if s.loop:
            j = len(y) - int((s.seconds - s.time(s.loop_bar * s.beats)) * RATE)
            k = int(0.05 * RATE)
            t = np.linspace(0, np.pi / 2, k, dtype=np.float32)[:, None]
            y[-k:] = y[-k:] * np.cos(t) ** 2 + y[j - k: j] * np.sin(t) ** 2
            return y, j / RATE
        k = int(2.5 * RATE)
        y[-k:] *= np.linspace(1, 0, k, dtype=np.float32)[:, None] ** 2
        return y, 0.0

    # --- a second pair of eyes ---------------------------------------------------------------

    def clashes(s):
        """Everything one would hear as a wrong note: long notes a semitone above a chord note, two tunes
        that rub against each other, and notes that are too far from any recording to sound like themselves."""
        out = []
        tunes = [(p, e) for p in s.parts for e in p.events if e.get("tune")]
        for p, e in tunes:
            c = s.chord(e["beat"])[2]
            k = e["m"] % 12
            if e["dur"] >= 0.99 and k not in c.pcs and k != c.bass and any((k - q) % 12 == 1 for q in c.pcs):
                out.append(f"{p.name} bar {int(e['beat'] // s.beats) + 1}: {e['m']} on {c.name}")
        tunes.sort(key=lambda t: t[1]["beat"])
        for i, (p, e) in enumerate(tunes):
            for q, f in tunes[i + 1:]:
                if f["beat"] >= e["beat"] + e["dur"] - 0.01:
                    break
                both = min(e["beat"] + e["dur"], f["beat"] + f["dur"]) - f["beat"]
                c = s.chord(f["beat"])[2]
                if p is not q and both >= 0.74 and abs(e["m"] - f["m"]) in (1, 13) and not (e["m"] % 12 in c.pcs and f["m"] % 12 in c.pcs):
                    out.append(f"{p.name} {e['m']} against {q.name} {f['m']} in bar {int(f['beat'] // s.beats) + 1} ({c.name})")
        for p in s.parts:
            if p.inst == "air" or not any("which" not in e for e in p.events):
                continue
            roots = [d["root"] for d in Instrument(p.inst).tuned]
            far = {e["m"] for e in p.events if "which" not in e and min(abs(r - e["m"]) for r in roots) > 3.2}
            if far:
                out.append(f"{p.name}: no recording near {sorted(far)}")
        return out


class Part:
    def __init__(s, song, inst, db, pan, send, lo=0, hi=0, human=1.0, width=0.8, cents=4.0, name=None, attack=0.0, release=None, seed=0, once=False):
        s.song, s.inst, s.db, s.pan, s.send = song, inst, db, pan, send
        s.lo, s.hi, s.human, s.width, s.cents = lo, hi, human, width, cents
        s.name = name or inst
        s.attack, s.release, s.seed, s.once = attack, release, seed, once      # once: not when the piece starts again
        s.held = inst in HELD or inst == "air"
        s.events = []
        s.rng = np.random.default_rng(hash_(song.name + s.name) + len(song.parts))
        s._before = None

    def _add(s, beat, dur, m, vel, **more):
        s.events.append({"beat": beat, "dur": dur, "m": m, "vel": float(np.clip(vel, 0.05, 1.0)), "late": 0.0, **more})

    def _accent(s, beat):
        k = beat % s.song.beats
        if k < 0.01:
            return 1.07
        if s.song.beats == 4 and abs(k - 2) < 0.01:
            return 1.02
        return 1.0 if abs(k - round(k)) < 0.01 else 0.93

    # --- tunes ------------------------------------------------------------------------------------

    def line(s, bar, text, vel=0.6, up=0, leg=1.0, swell=0.14, dyn=None):
        """A melody. It is phrased the way one would sing it: up to the middle, and away."""
        beat0 = bar * s.song.beats
        beat, dur, notes, tied = beat0, 1.0, [], False
        for k, piece in enumerate(text.replace("\n", " ").split("|")):
            for w in piece.split():
                m = re.fullmatch(r"(r|[A-G][#b]?\d)(?::([\d.]+))?([~!']*)", w)
                if not m:
                    raise ValueError(f"{s.song.name}, {s.name}: what is '{w}'?")
                if m[2]:
                    dur = float(m[2])
                if m[1] != "r":
                    p = midi(m[1]) + up
                    if tied and notes and notes[-1][2] == p:
                        notes[-1][1] += dur
                    else:
                        notes.append([beat, dur * (0.5 if "'" in m[3] else 1.0), p, 1.18 if "!" in m[3] else 1.0])
                    tied = "~" in m[3]
                beat += dur
            if piece.strip() and abs(beat - beat0 - (k + 1) * s.song.beats) > 1e-6:
                raise ValueError(f"{s.song.name}, {s.name}: bar {bar + k + 1} ('{piece.strip()}') does not add up ({beat - beat0 - k * s.song.beats} beats)")
        phrases, now = [], []
        for n in notes:
            if now and n[0] - (now[-1][0] + now[-1][1]) > 0.4:
                phrases.append(now)
                now = []
            now.append(n)
        phrases.append(now)
        for ph in phrases:
            a, b = ph[0][0], ph[-1][0] + 0.01
            mean = sum(n[2] for n in ph) / max(1, len(ph))
            for i, (at, d, p, lean) in enumerate(ph):
                t = (at - a) / max(b - a, 1.0)
                v = vel * lean * (0.93 + 0.14 * np.sin(np.pi * min(1.0, t * 1.1))) * (1 + 0.006 * (p - mean)) * s._accent(at)
                if dyn:
                    v *= np.interp((at - beat0) / s.song.beats, *zip(*dyn))
                same = i + 1 < len(ph) and ph[i + 1][2] == p
                s._add(at, d * (0.90 if same else leg), p, v, tune=True, swell=swell if d >= 1 else 0.0)
        return s

    # --- everything that goes along with them --------------------------------------------------------

    def _steps(s, bar, bars, pattern, step):
        """Goes through a pattern, bar after bar, and yields (beat, word, how long until the next word)."""
        words = pattern.split() if " " in pattern else list(pattern)
        n = len(words)
        span = n * step
        total = bars * s.song.beats
        i = 0
        while i * step < total - 1e-6:
            w = words[i % n]
            if w not in (".", "-"):
                j = i + 1
                while words[j % n] == "-" and j * step < total:
                    j += 1
                yield bar * s.song.beats + i * step, w, (j - i) * step, (i * step) % span
            i += 1

    def _level(s, beat, bar, vel, dyn):
        return vel * (np.interp(beat / s.song.beats - bar, *zip(*dyn)) if dyn else 1.0) * s.rng.uniform(0.93, 1.07)

    def arp(s, bar, bars, pattern, step=0.5, lo=45, vel=0.5, ring=1.5, dyn=None):
        """Numbers are chord notes counted from the bass (0). They ring on, but not into the next chord."""
        for beat, w, gap, _ in s._steps(bar, bars, pattern, step):
            a, b, c = s.song.chord(beat)
            for k in w.split("+"):
                s._add(beat, min(max(gap, ring), b - beat + 0.12), c.tones(lo)[int(k)], s._level(beat, bar, vel, dyn) * s._accent(beat) * (1.05 if k == "0" else 1.0))
        return s

    def pad(s, bar, bars, lo, hi, n=3, vel=0.42, dyn=None, leg=1.0):
        """Long chords; nobody moves further than they have to."""
        for a, b, c in s.song.harmony:
            if bar * s.song.beats - 1e-6 <= a < (bar + bars) * s.song.beats - 1e-6:
                v = voicing(c, lo, hi, n, s._before)
                s._before = v
                for m in v:
                    last = s.events and next((e for e in reversed(s.events) if e["m"] == m and abs(e["beat"] + e["dur"] - a) < 0.02 and e.get("pad")), None)
                    if last and last["dur"] < s.song.beats * 1.9:         # who has the same note again holds on to it
                        last["dur"] += b - a
                    else:
                        s._add(a, (b - a) * leg, m, s._level(a, bar, vel, dyn), pad=True, swell=0.10)
        return s

    def bass(s, bar, bars, pattern, step=0.5, lo=33, vel=0.55, dyn=None, ring=None):
        """R root (what the chord stands on), 5 fifth, 3 third, 8 octave."""
        for beat, w, gap, _ in s._steps(bar, bars, pattern, step):
            a, b, c = s.song.chord(beat)
            low = lo + (c.bass - lo) % 12
            up = {"R": 0, "8": 12, "5": (c.pcs[2 if len(c.pcs) > 2 else 1] - c.bass) % 12, "3": (c.pcs[1] - c.bass) % 12}[w]
            if w == "5" and low + up > lo + 11:
                up -= 12
            m = low + up
            s._add(beat, min(ring or gap, b - beat), m if m >= 28 else m + 12, s._level(beat, bar, vel, dyn) * s._accent(beat))
        return s

    def strum(s, bar, bars, pattern, step=0.5, lo=50, n=4, vel=0.5, dyn=None):
        """D a strong stroke down, d a soft one, u one back up."""
        for beat, w, gap, _ in s._steps(bar, bars, pattern, step):
            a, b, c = s.song.chord(beat)
            notes = c.tones(lo, 7)
            pick = [notes[i] for i in ([0, 2, 3, 4, 5, 6][:n] if w in "Dd" else [2, 3, 4, 5, 6][: n - 1])]
            if w == "u":
                pick = pick[::-1]
            v = s._level(beat, bar, vel, dyn) * {"D": 1.08, "d": 0.86, "u": 0.74}[w]
            for i, m in enumerate(pick):
                s._add(beat, min(gap + 0.4, b - beat + 0.1), m, v * (1 - 0.05 * i))
                s.events[-1]["late"] = i * (0.017 if w in "Dd" else 0.012)
        return s

    def hits(s, bar, bars, pattern, which, step=0.5, vel=0.5, semis=0.0, dyn=None):
        """X strong, x as usual, o soft."""
        for beat, w, gap, _ in s._steps(bar, bars, pattern, step):
            s._add(beat, gap, 60, s._level(beat, bar, vel, dyn) * {"X": 1.25, "x": 1.0, "o": 0.68}[w], which=which, semis=semis)
        return s

    def tone(s, bar, beat, note, dur, vel=0.6):
        s._add(bar * s.song.beats + beat, dur, midi(note) if isinstance(note, str) else note, vel)
        return s

    def sound(s, bar, beat, which, vel=0.5, semis=0.0):
        s._add(bar * s.song.beats + beat, 1.0, 60, vel, which=which, semis=semis)
        return s

    def gliss(s, bar, beat, lo, hi, beats, vel=0.4, scale=None):
        """A hand drawn across the harp."""
        c = s.song.chord(bar * s.song.beats + beat)[2]
        keys = [m for m in range(min(lo, hi), max(lo, hi) + 1) if m % 12 in (scale or c.pcs)]
        if lo > hi:
            keys.reverse()
        for i, m in enumerate(keys):
            t = i / max(1, len(keys) - 1)
            s._add(bar * s.song.beats + beat + beats * t ** 0.9, 1.6, m, vel * (0.7 + 0.5 * t))
        return s

    def render(s, n, again=None):
        song = s.song
        inst = Air(seed=s.seed) if s.inst == "air" else Instrument(s.inst, s.seed)
        out = np.zeros((n, 2), np.float32)
        drift, last = 0.0, -1.0
        for e in sorted(s.events, key=lambda e: (e["beat"], e["late"])):
            if e["beat"] != last:                                   # people who start together, start together
                drift = float(np.clip(s.rng.normal(0, 0.0065 * s.human), -0.016, 0.016))
                last = e["beat"]
            t = song.time(e["beat"]) + drift + e["late"]
            if "which" in e:
                y, lead = inst.hit(e["which"], e["vel"], e["semis"]), 0.0
                if "cresc" in e["which"]:                           # a swell is over when it is loudest
                    lead = float(np.argmax(np.abs(y).max(1))) / RATE
            else:
                sec = song.time(e["beat"] + e["dur"]) - song.time(e["beat"])
                cents = float(s.rng.normal(0, s.cents)) if e.get("tune") and s.held else 0.0
                y, lead = inst.note(e["m"], sec, e["vel"], cents, attack=s.attack, release=s.release, swell=e.get("swell", 0.0))
            for at in [t] + ([t + again[1]] if again and e["beat"] >= again[0] - 1e-6 and not s.once else []):
                i = int((at - lead) * RATE)
                z = y[-i:] if i < 0 else y
                i = max(i, 0)
                k = min(len(z), n - i)
                if k > 0:
                    out[i: i + k] += z[:k]
        return mix.tone(out, s.lo, s.hi) if s.lo or s.hi else out
