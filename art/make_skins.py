"""Turns two painted pictures into skins that repeat without a seam: assets/textures/skin_bark.webp and skin_cliff.webp.

    python art/make_skins.py        reads art/concept/skins/*.webp

The skins hold no colour of their own, only how much lighter, darker, warmer or cooler than its surroundings a spot
is (128 = the same), so every kind of tree keeps its colour. Needs Pillow, numpy and scipy.
"""
import glob
import os

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for f in glob.glob(os.path.join(HERE, "art", "concept", "skins", "*.webp")):
    a = (np.asarray(Image.open(f).convert("RGB")) / 255.0) ** 2.2
    a = a / ndimage.gaussian_filter(a, (150, 150, 0), mode="reflect")
    n, band = a.shape[0], a.shape[0] // 5
    for axis in (0, 1):                          # the last fifth fades into what lies before the first
        a = np.moveaxis(a, axis, 0)
        w = np.linspace(0, 1, band)[:, None, None]
        a = np.concatenate([a[-band:] * (1 - w) + a[:band] * w, a[band:-band]])
        a = np.moveaxis(a, 0, axis)
    a /= a.mean((0, 1))
    out = Image.fromarray((np.clip(a * 0.5, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    out.save(os.path.join(HERE, "assets", "textures", "skin_" + os.path.basename(f)), quality=92)
    print(os.path.basename(f))
