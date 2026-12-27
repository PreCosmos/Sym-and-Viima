"""Turns the finished pieces into files that the game can play.

    blender -b --factory-startup -P art/audio/press.py [-- title autumn ...]

score.py leaves every piece in art/.cache/music. This writes assets/audio/music/<name>.ogg, and
into assets/audio/loops.json from which second each of them starts again.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np

from band import CACHE
from sounds import write, write_ring

FROM, TO = os.path.join(CACHE, "music"), os.path.join(HERE, "..", "..", "assets", "audio", "music")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for f in sorted(os.listdir(FROM)):
        name = f[:-4]
        if not f.endswith(".npy") or (args and name not in args):
            continue
        x = np.load(os.path.join(FROM, f)).astype(np.float32) / 32768
        again = json.load(open(os.path.join(FROM, name + ".json")))["again"]
        path = os.path.join(TO, name + ".ogg")
        if again:
            again = write_ring(path, x, again, 144000)
        else:
            write(path, x, 144000)
        print(f"RECORD {name:12s} {len(x) / 44100:6.1f} s  {os.path.getsize(path) / 1e6:.1f} MB  again from {again:.4f}")


if __name__ == "__main__":
    main()
