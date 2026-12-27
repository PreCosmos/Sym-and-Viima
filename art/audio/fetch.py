"""Fetches the recorded instruments that the music is played on, and the recordings that
the noises are made from.

    python -I art/audio/fetch.py                 everything
    python -I art/audio/fetch.py harp steps      only these

You only need this to render the music and the noises again. All of it is in the public
domain (CC0). The instruments are VSCO 2 Community Edition and the Versilian Community
Sample Library, recorded by Versilian Studios and friends (about 1 GB, art/.cache/samples).
The noises come from OpenGameArt (art/.cache/foley); who recorded what is written below.
"""
import concurrent.futures as cf
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
TO = os.path.join(os.path.dirname(HERE), ".cache", "samples")
NOISES = os.path.join(os.path.dirname(HERE), ".cache", "foley")
VSCO, VCSL = "VSCO-2-CE", "VCSL"

# our name: (library, folder, which files)
WANTED = {
    "violins": (VSCO, "Strings/Violin Section/susVib", r"."),
    "violas": (VSCO, "Strings/Viola Section/susvib", r"."),
    "cellos": (VSCO, "Strings/Cello Section/susvib", r"_v[13]_1"),
    "bass": (VSCO, "Strings/Solo Contrabass/SusVib", r"_v1_"),
    "violins_trem": (VSCO, "Strings/Violin Section/Trem", r"_v1"),
    "violas_trem": (VSCO, "Strings/Viola Section/trem", r"_v1_"),
    "violins_pizz": (VSCO, "Strings/Violin Section/Pizz", r"_v1_"),
    "violas_pizz": (VSCO, "Strings/Viola Section/pizz", r"_v1_"),
    "cellos_pizz": (VSCO, "Strings/Cello Section/pizzT", r"_v1_"),
    "bass_pizz": (VSCO, "Strings/Solo Contrabass/Pizz", r"_v1_"),
    "fiddle": (VSCO, "Strings/Solo Violin/Arco Vib", r"."),
    "flute": (VSCO, "Woodwinds/Flute/susvib", r"."),
    "oboe": (VSCO, "Woodwinds/Oboe/Vib", r"_v1_"),
    "clarinet": (VSCO, "Woodwinds/Clarinet/susLong", r"_v[12]_"),
    "horn": (VSCO, "Brass/F Horn/sus", r"_v[12]_"),
    "bassoon": (VSCO, "Woodwinds/Bassoon/vib", r"_v2_1"),
    "harp": (VCSL, "Chordophones/Composite Chordophones/Folk Harp", r"."),
    "strumstick": (VCSL, "Chordophones/Composite Chordophones/Strumstick/Finger", r"_Main_.*_vl[12]_"),
    "chimes": (VCSL, "Idiophones/Struck Idiophones/Hand Chimes", r"."),
    "kalimba": (VCSL, "Idiophones/Plucked Idiophones/Kalimba, Kenya", r"."),
    "marimba": (VCSL, "Idiophones/Struck Idiophones/Marimba", r"_(med|soft)_"),
    "glockenspiel": (VCSL, "Idiophones/Struck Idiophones/Glockenspiel", r"_(medium|soft)_"),
    "vibraphone": (VCSL, "Idiophones/Struck Idiophones/Vibraphone/Soft Mallets", r"_v1_"),
    "vibraphone_bowed": (VCSL, "Idiophones/Struck Idiophones/Vibraphone/Bowed", r"."),
    "glasses": (VCSL, "Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow", r"."),
    "tubular": (VCSL, "Idiophones/Struck Idiophones/Tubular Bells 1", r"_p+_"),
    "piano": (VCSL, "Chordophones/Zithers/Upright Piano, Knight/Sustains", r"_vl1_"),
    "organ": (VCSL, "Aerophones/Edge-blown Aerophones/Renaissance Organ/8'", r"."),
    "ocarina": (VCSL, "Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/SusVib", r"."),
    "recorder_tenor": (VCSL, "Aerophones/Edge-blown Aerophones/Baroque Tenor Recorder/SusVib", r"."),
    "recorder_alto": (VCSL, "Aerophones/Edge-blown Aerophones/Baroque Alto Recorder/SusVib", r"."),
    "recorder_soprano": (VCSL, "Aerophones/Edge-blown Aerophones/Baroque Soprano Recorder/Sustain", r"."),
    "harmonica": (VCSL, "Aerophones/Free Aerophones/Harmonica-Hohner-Super64/Sustains/Vib", r"."),
    "psaltery": (VCSL, "Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow", r"."),
    "framedrum": (VCSL, "Membranophones/Struck Membranophones/Frame Drum", r"."),
    "shaker": (VCSL, "Idiophones/Struck Idiophones/Shaker, Small", r"."),
    "tambourine": (VCSL, "Idiophones/Struck Idiophones/Tambourine 1", r"."),
    "cajon": (VCSL, "Idiophones/Struck Idiophones/Cajon", r"_(mp|pp|p)_"),
    "sleighbells": (VCSL, "Idiophones/Struck Idiophones/Sleigh Bells", r"."),
    "triangle": (VCSL, "Idiophones/Struck Idiophones/Triangles", r"Triangle1_Hit"),
    "marktree": (VCSL, "Idiophones/Struck Idiophones/Mark Trees/Legacy", r"."),
    "cymbal": (VCSL, "Idiophones/Struck Idiophones/Suspended Cymbal 1", r"cresc|_hit_(pp|mp)1|roll_mp1_nloop"),
    "claps": (VCSL, "Idiophones/Struck Idiophones/Claps", r"."),
    "woodblock": (VCSL, "Idiophones/Struck Idiophones/Woodblock", r"."),
    "timpani": (VCSL, "Membranophones/Struck Membranophones/Timpani 1/Roll", r"."),
    "oceandrum": (VCSL, "Membranophones/Other Membranophones/Ocean Drum", r"."),
}

OGA = "https://opengameart.org/sites/default/files/"

# our name: (who made it, the page it is on, files)
FOLEY = {
    "rpg": ("Kenney", "50-rpg-sound-effects", ["RPGsounds_Kenney.zip"]),
    "steps": ("TinyWorlds", "different-steps-on-wood-stone-leaves-gravel-and-mud", ["%5Bkdd%5DDifferentSteps_0.zip"]),
    "things": ("rubberduck", "100-cc0-sfx", ["100-CC0-SFX_0.zip"]),
    "things2": ("rubberduck", "100-cc0-sfx-2", ["sfx_100_v2.zip"]),
    "wood": ("rubberduck", "100-cc0-metal-and-wood-sfx", ["100-CC0-wood-metal-SFX.zip"]),
    "water": ("rubberduck", "40-cc0-water-splash-slime-sfx", ["water-splash-slime-sfx.zip"]),
    "adventure": ("rubberduck", "80-cc0-rpg-sfx", ["80-CC0-RPG-SFX_0.zip"]),
    "birds": ("AJ_0", "birdcricketfrog-and-mosquito-sounds", ["birdsCrickets.zip"]),
    "crickets": ("wolfgang_", "crickets-ambient-noise-loopable", ["crickets_1.mp3"]),
    "park": ("Thimras", "park-ambiences", ["park_ambience_birds.wav"]),
    "cat": ("Kerzoven", "cat-purr-meow", ["cat_purrsleepy_loop.ogg", "cat_softmew.wav", "cat_mewpurr.wav"]),
    "rain": ("ylmir", "rain-loopable", ["Rain%20OGG.zip"]),
    "waves": ("TransitKing, qubodup", "water-waves", [f"wave_0{i}_cc0-11505__transitking__wavesound.flac" for i in range(1, 5)]),
}


def get(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "generic-client"})
    with urllib.request.urlopen(ask, timeout=90) as r:
        return r.read()


def one(job):
    url, path, size = job
    if os.path.exists(path) and os.path.getsize(path) == size:
        return 0
    for attempt in range(4):
        try:
            data = get(url)
            if len(data) == size:
                break
        except OSError:
            data = b""
    if len(data) != size:
        return -1
    with open(path + ".part", "wb") as f:
        f.write(data)
    os.replace(path + ".part", path)
    return size


def noise(job):
    name, file = job
    data = get(OGA + file)
    folder = os.path.join(NOISES, name)
    if file.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            inside = [(os.path.basename(i.filename), z.read(i)) for i in z.infolist() if i.filename.lower().endswith((".ogg", ".wav", ".flac", ".mp3"))]
    else:
        inside = [(os.path.basename(urllib.parse.unquote(file)), data)]
    for n, d in inside:
        with open(os.path.join(folder, n), "wb") as f:
            f.write(d)
    return len(inside)


def noises(only):
    jobs = []
    for name, (_who, _page, files) in FOLEY.items():
        folder = os.path.join(NOISES, name)
        if (only and name not in only) or (os.path.isdir(folder) and os.listdir(folder)):
            continue
        os.makedirs(folder, exist_ok=True)
        jobs += [(name, f) for f in files]
    with cf.ThreadPoolExecutor(6) as pool:
        print(f"{sum(pool.map(noise, jobs))} noises fetched")


def main():
    only = set(sys.argv[1:])
    noises(only)
    if only and not only & set(WANTED):
        return
    trees = {lib: json.loads(get(f"https://api.github.com/repos/sgossner/{lib}/git/trees/master?recursive=1"))["tree"] for lib in (VSCO, VCSL)}
    jobs = []
    for name, (lib, folder, which) in WANTED.items():
        if only and name not in only:
            continue
        os.makedirs(os.path.join(TO, name), exist_ok=True)
        files = [f for f in trees[lib] if f["type"] == "blob" and f["path"].rpartition("/")[0] == folder and f["path"].lower().endswith(".wav") and re.search(which, f["path"].rpartition("/")[2])]
        if not files:
            print("nothing found for", name)
        for f in files:
            jobs.append((f"https://raw.githubusercontent.com/sgossner/{lib}/master/" + urllib.parse.quote(f["path"]), os.path.join(TO, name, os.path.basename(f["path"])), f["size"]))
    print(f"{len(jobs)} recordings, {sum(j[2] for j in jobs) / 1e6:.0f} MB")
    with cf.ThreadPoolExecutor(12) as pool:
        got = list(pool.map(one, jobs))
    print(f"{sum(g > 0 for g in got)} fetched, {sum(g == 0 for g in got)} were here already, {sum(g < 0 for g in got)} failed")


if __name__ == "__main__":
    main()
