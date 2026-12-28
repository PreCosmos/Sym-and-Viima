"""Turns the photographs made by tools/make_icons.gd into little inked stickers, and
those made by tools/make_portraits.gd into round pictures for the songbook.

    godot --path . --script tools/make_icons.gd
    godot --path . res://tools/make_portraits.tscn
    python art/make_icons.py
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC, DST = os.path.join(HERE, ".cache", "icons"), os.path.join(HERE, "..", "assets", "icons", "items")
OUT, BIG = 128, 384
INK = (74, 48, 62)


def grow(a, r):
    return a.filter(ImageFilter.MaxFilter(3)) if r <= 1 else a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: max(0, min(255, int((v - 14) * 7))))


def sticker(im):
    im = im.convert("RGBA")
    a = im.getchannel("A")
    box = a.getbbox()
    im = im.crop(box)
    rgb = im.convert("RGB").point(lambda v: min(255, int(v * 1.13)))            # daylight, not dusk
    im = Image.merge("RGBA", [*rgb.split(), im.getchannel("A")])
    k = (BIG - 54) / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    page = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    page.alpha_composite(im, ((BIG - im.width) // 2, (BIG - im.height) // 2))
    a = page.getchannel("A")
    out = Image.new("RGBA", (BIG, BIG), (0, 0, 0, 0))
    shadow = ImageChops.offset(grow(a, 5), 0, 9).filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .28))
    out.alpha_composite(Image.merge("RGBA", [Image.new("L", a.size, c) for c in INK] + [shadow]))
    out.alpha_composite(Image.merge("RGBA", [Image.new("L", a.size, c) for c in INK] + [grow(a, 4)]))
    out.alpha_composite(page)
    return out.resize((OUT, OUT), Image.LANCZOS)


# Behind each face: a colour of their own.
TONE = {"sym": "#cfe6d8", "vima": "#ffe6a6", "maya": "#dccff0", "father": "#f3cfae", "ilo": "#ffd98f", "thea": "#f2c3c0", "doro": "#ffdcae", "kass": "#bcd3f2", "petra": "#e9b7a4", "rhea": "#cdb9ea", "sava": "#d6def5", "nim": "#d8f0ea",
        **{n: c for ns, c in (("odile bram tamsin wren col", "#f3cbb8"), ("fenn agda garrick lunet osk", "#cfe0f3"), ("anselm linnea ottoline corvin", "#d9d0f0"), ("fabian edda calla idris rook", "#c9e8e2"),
                              ("berit aldo nessa nico wim", "#fbe0a4"), ("juno matthis hollis saskia pim", "#d6e8bf"), ("mirren tobin oona", "#ffe3a8"), ("joss marit sunniva", "#c6dff0")) for n in ns.split()},
        "pear": "#f2dcae", "button": "#e9d3b4", "tax": "#f6c79a", "soon": "#dfe9b8", "uncle": "#cfd6da", "maybe": "#f9c9a2", "who": "#c9c2e6", "rumor": "#b9dfe3", "admiral": "#cfe3f7", "drama": "#c9e6a8", "hurry": "#cfe3b4", "committee": "#ffe39a"}


def portrait(im, tone):
    """A round picture. The head may lean out over the frame, the rest stays behind it."""
    n = 768
    im = im.convert("RGBA").resize((n, n), Image.LANCZOS)
    rgb = im.convert("RGB").point(lambda v: min(255, int(v * 1.10)))
    im = Image.merge("RGBA", [*rgb.split(), im.getchannel("A")])
    r, mid = 318, (n // 2, n // 2 + 34)
    disc = Image.new("L", (n, n), 0)
    ImageDraw.Draw(disc).ellipse([mid[0] - r, mid[1] - r, mid[0] + r, mid[1] + r], fill=255)
    room = disc.copy()                                   # inside the disc, or anywhere above its middle
    ImageDraw.Draw(room).rectangle([mid[0] - r + 14, 0, mid[0] + r - 14, mid[1]], fill=255)
    ring = Image.new("L", (n, n), 0)
    ImageDraw.Draw(ring).ellipse([mid[0] - r - 13, mid[1] - r - 13, mid[0] + r + 13, mid[1] + r + 13], fill=255)
    out = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    ink = lambda a: Image.merge("RGBA", [Image.new("L", a.size, c) for c in INK] + [a])
    out.alpha_composite(ink(ring))
    back = Image.new("RGBA", (n, n), tone)
    back.putalpha(disc)
    out.alpha_composite(back)
    a = ImageChops.multiply(im.getchannel("A"), room)
    edge = ImageChops.multiply(grow(im.getchannel("A"), 5), room)
    out.alpha_composite(ink(edge))
    im.putalpha(a)
    out.alpha_composite(im)
    front = ImageChops.subtract(ring, disc)              # the lower half of the frame is in front
    ImageDraw.Draw(front).rectangle([0, 0, n, mid[1] + 40], fill=0)
    out.alpha_composite(ink(front))
    return out.resize((192, 192), Image.LANCZOS)


if __name__ == "__main__":
    os.makedirs(DST, exist_ok=True)
    faces = os.path.join(HERE, ".cache", "portraits")
    for kind in ("people", "animals"):
        if not os.path.isdir(os.path.join(faces, kind)):
            continue
        to = os.path.join(DST, "..", kind)
        os.makedirs(to, exist_ok=True)
        for f in sorted(os.listdir(os.path.join(faces, kind))):
            portrait(Image.open(os.path.join(faces, kind, f)), TONE.get(f[:-4], "#efe0c2")).save(os.path.join(to, f), optimize=True)
    n = 0
    for f in sorted(os.listdir(SRC)):
        if "@" not in f:
            sticker(Image.open(os.path.join(SRC, f))).save(os.path.join(DST, f), optimize=True)
            n += 1
    print(n, "icons inked")
