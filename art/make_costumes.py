"""Concept art for people: their clothes are painted over from all sides. Face, skin and hair stay the game's own.

    python art/make_costumes.py sym maya       (everybody without a name)

Needs the same as art/make_concepts.py. The painter sees front and back together, then each side alone, then each
side of a mannequin without arms and hair, because an arm hides the hip behind it. The result is
assets/models/people/<name>_paint.webp; `python tools/dev.py paint people/sym` lays it on the model.

The painter likes to make dark skin pale. Nothing but clothes is taken from the sheet, so nobody in the game changes,
but don't show the sheets themselves to anybody as pictures of these people.
"""
import io
import os
import subprocess
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(HERE, "art"), os.path.join(HERE, "art", "concept"), os.path.join(HERE, "tools")]
from designs import PEOPLE  # noqa: E402
from make_concepts import painted  # noqa: E402

WIDE, HIGH = 704, 1408                           # as in art/blender/dressing.py
STYLE = ("Repaint it as gorgeous official character art of a beloved high-budget anime fantasy film. Keep {} exactly in place, in exactly the same pose, with "
         "exactly the same proportions, skin colour, outlines, garments, straps and bags; add no new straps, bags, patches or badges. The clothes: {}. Rich soft fabric "
         "folds, fine embroidery, stitched seams, hand-painted shading inside the shapes, lively warm and cool colours. Even light, no cast shadows, no writing, "
         "nothing around the figure, plain grey background.")
BOTH = "Image 1 is a costume sheet of one character: on the left seen from the front, on the right the same character seen from behind. "
SIDE = "Image 1 shows one character in strict profile, facing {}. "
BARE = "Image 1 shows a costume on a bald mannequin without arms, in strict profile, facing {}. Leave out the arms and hair. "

# On these armless sides (4 left, 5 right) the painter insisted on an arm or a hand. Look at the sides of a new costume, and add it here.
PLAIN = set("""
aldo4 aldo5 anselm4 anselm5 berit4 berit5 bram4 bram5 corvin4 corvin5 edda4 fabian4 fabian5 father4 father5 garrick5 hollis4 hollis5 kass4
matthis4 matthis5 mirren4 mirren5 nessa5 oru4 oru5 osk4 osk5 petra4 petra5 rook4 rook5 sunniva4 sunniva5 sym5 thea5 tobin4 vima4
""".split())


def brush(views, words):
    flat = Image.new("RGB", (WIDE * len(views), HIGH), (120, 124, 128))
    for i, v in enumerate(views):
        flat.paste(v, (i * WIDE, 0), v)
    png = io.BytesIO()
    flat.save(png, "PNG")
    out = Image.open(io.BytesIO(painted(png.getvalue(), words, *flat.size, int(os.environ.get("SEED", 7))))).convert("RGB")
    return [np.asarray(out.crop((i * WIDE, 0, (i + 1) * WIDE, HIGH))).astype(float) for i in range(len(views))]


def behind(k, q, src, art, kind, solid):
    """The painted side with its arm (q), and plain cloth in the same colours where the arm was."""
    arm = solid[k] & ((np.abs(src[k] - src[q]).sum(2) > 6) | ~solid[q])
    arm = ndimage.binary_dilation(ndimage.binary_opening(arm), iterations=14) & solid[k]
    near = ndimage.binary_dilation(arm, iterations=70) & ~arm & solid[q]
    cloth, light = art[k].copy(), [v[:, :, :3].sum(2) for v in src]
    for c in np.unique(kind[k][arm]):
        here = solid[k] & (kind[k] == c)
        at, true, middle = here & arm, np.median(src[k][here][:, :3], 0), np.median(light[k][here])
        for v, m in ((q, near), (q, solid[q] & ~arm), (0, solid[0]), (2, solid[2])):
            m = m & (kind[v] == c)
            if m.sum() > 400:
                true, middle = np.median(art[v][m], 0), np.median(light[v][m])
                break
        cloth[at] = np.clip(true * np.clip((light[k][at] / max(middle, 1))[:, None], 0.6, 1.35) ** 0.8, 0, 255)
    w = np.clip(ndimage.gaussian_filter(arm.astype(float), 5)[:, :, None] * 2 - 0.6, 0, 1)
    w[arm & ~solid[q]] = 1
    return art[q] * (1 - w) + cloth * w


def one_mind(name, views, art):
    """What has one colour on the model gets one colour on all sides, that of front and back."""
    src = [np.asarray(v).astype(float) for v in views]
    solid = [v[:, :, 3] > 200 for v in src]
    kind = [(v[:, :, :3] / np.maximum(v[:, :, :3].sum(2, keepdims=True), 1) * 30).round().astype(int) @ np.array([1, 40, 1600]) for v in src]
    for k in (1, 3, 4, 5):
        gain, colours = np.ones_like(art[k]), []
        for c, many in zip(*np.unique(kind[k][solid[k]], return_counts=True)):
            here = solid[k] & (kind[k] == c)
            there = np.vstack([art[q][solid[q] & (kind[q] == c)] for q in (0, 2)])
            if many < 300 or len(there) < 300:
                continue
            true = np.median(there, 0)
            if np.median(np.abs(there - true).sum(1)) > 75:
                continue                         # two things share this colour, skin and leather for example
            gain[here] = np.clip((there.mean(0) + 8) / (art[k][here].mean(0) + 8), 0.6, 1.6)
            if many > 1500 and len(there) > 1500:
                colours.append((here, true))
        art[k] = np.clip(art[k] * ndimage.gaussian_filter(gain, (4, 4, 0)), 0, 255)
        # a wide patch in a colour that this cloth hasn't got anywhere was a mistake: its folds stay, its colour goes
        fixed = art[k].copy()
        for here, true in colours:
            h = here.astype(float)
            soft = ndimage.gaussian_filter(art[k] * h[:, :, None], (9, 9, 0)) / (ndimage.gaussian_filter(h, 9) + 1e-3)[:, :, None]
            w = ndimage.gaussian_filter(np.clip((np.abs(soft - true).sum(2) - 110) / 70, 0, 1) * h, 2)[:, :, None] * h[:, :, None]
            fixed = fixed * (1 - w) + np.clip(true * np.clip((art[k] + 12) / (soft + 12), 0.55, 1.5), 0, 255) * w
        art[k] = fixed
    for k, q in ((4, 1), (5, 3)):
        if f"{name}{k}" in PLAIN:
            art[k] = behind(k, q, src, art, kind, solid)
    out = []
    for a, s in zip(art, solid):                 # the painted outline goes, the colours run on past the edge
        i = ndimage.distance_transform_edt(~ndimage.binary_erosion(s, iterations=5), return_distances=False, return_indices=True)
        out.append(a[i[0], i[1]])
    return Image.fromarray(np.hstack(out).astype(np.uint8))


def main(names):
    from dev import blender
    os.makedirs(os.path.join(HERE, "art", ".cache"), exist_ok=True)
    for n in names or PEOPLE:
        model, sheet = os.path.join(HERE, "assets", "models", "people", n), os.path.join(HERE, "art", ".cache", n + "_views.png")
        subprocess.run([blender(), "-b", "--factory-startup", "-P", os.path.join(HERE, "art", "blender", "dressing.py"), "--", "views", model + ".glb", sheet], check=True, stdout=subprocess.DEVNULL)
        a, w = Image.open(sheet), PEOPLE[n]
        v = [a.crop((k * WIDE, 0, (k + 1) * WIDE, HIGH)) for k in range(6)]
        front, back = brush([v[0], v[2]], BOTH + STYLE.format("both figures", w))
        sides = [brush([v[k]], words.format(way) + STYLE.format("the figure", w))[0] for k, words, way in ((1, SIDE, "left"), (3, SIDE, "right"), (4, BARE, "left"), (5, BARE, "right"))]
        one_mind(n, v, [front, sides[0], back, *sides[1:]]).save(model + "_paint.webp", quality=90)
        print(n)


if __name__ == "__main__":
    main(sys.argv[1:])
