"""Lays painted concept art over a person. Their shape, bones, face, hair and the weave of their clothes stay as they are.

    blender -b --factory-startup -P art/blender/dressing.py -- views IN.glb SHEET.png       front, left, back, right, and both sides again without arms and hair
    blender -b --factory-startup -P art/blender/dressing.py -- lay IN.glb OUT.glb PAINT     where to look on the sheet, in TEXCOORD_2 (u < 0: no brush got there)
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glb  # noqa: E402

PAINTED = ("cloth", "wool", "leather", "metal", "trim", "fur")
SIDES = [(np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])) for a in (0, math.pi / 2, math.pi, 1.5 * math.pi)]
SIDES += [SIDES[1], SIDES[3]]                    # the same two for whatever an arm hangs in front of
WIDE, HIGH = 704, 1408                          # one side of the sheet, all stand in a row


def upright(v):
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def frame(parts):
    p = np.vstack([x[1]["POSITION"] for x in parts])
    lo, hi = p.min(0), p.max(0)
    c, size = (lo + hi) / 2, hi - lo
    c[0] = c[2] = 0.0                            # so that nobody's bag pushes them out of the middle
    return c, max(size[1] * 0.52, np.abs(p[:, 0::2]).max() * 2.08)          # half the height of a view, in metres


def arms(j, part, bones=("Arm", "Hand", "Grip", "Thumb", "Index", "Middle", "Ring", "Pinky")):
    """Which triangles belong to an arm? The bones know."""
    name = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
    arm = np.array([any(w in n for w in bones) for n in name])
    at, ix = part[1], part[2]
    share = (at["WEIGHTS_0"] * arm[at["JOINTS_0"].astype(int)]).sum(1)
    return share[ix].mean(1) > 0.5


def views(path, sheet):
    j, _, parts = glb.load(path)
    centre, half = frame(parts)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    limbs = []
    for part in parts:
        name, at, ix, _ = part
        away = arms(j, part) | name.startswith(("hair", "strand"))
        for which in (away, ~away):
            if not which.any():
                continue
            me = bpy.data.meshes.new(name)
            me.from_pydata(upright(at["POSITION"]).tolist(), [], ix[which].tolist())
            c = at["COLOR_0"]
            c = np.hstack([c[:, :3] ** 2.2 * (0.5 + 0.5 * c[:, 3:4]), np.ones((len(c), 1))]).astype(np.float32)
            me.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
            me.normals_split_custom_set_from_vertices(upright(at["NORMAL"]).tolist())
            o = bpy.data.objects.new(name, me)
            s.collection.objects.link(o)
            if which is away:
                limbs.append(o)
    s.render.engine = "BLENDER_WORKBENCH"
    h = s.display.shading
    h.light, h.color_type, h.show_cavity, h.show_shadows, h.show_specular_highlight = "STUDIO", "VERTEX", True, False, False
    s.render.film_transparent, s.view_settings.view_transform, s.display.render_aa = True, "Standard", "16"
    s.render.resolution_x, s.render.resolution_y = WIDE, HIGH
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    s.collection.objects.link(cam)
    s.camera, cam.data.type, cam.data.ortho_scale = cam, "ORTHO", half * 2
    whole = np.zeros((HIGH, WIDE * len(SIDES), 4), np.float32)
    for x, (d, _) in enumerate(SIDES):
        for o in limbs:
            o.hide_render = x > 3
        v = Vector(upright(d[None])[0])
        cam.location, cam.rotation_euler = Vector(upright(centre[None])[0]) + v * 8, (-v).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = sheet + "_one.png"
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(sheet + "_one.png", check_existing=False)
        px = np.empty(WIDE * HIGH * 4, np.float32)
        im.pixels.foreach_get(px)
        whole[:, x * WIDE:(x + 1) * WIDE] = px.reshape(HIGH, WIDE, 4)
        bpy.data.images.remove(im)
    os.remove(sheet + "_one.png")
    im = bpy.data.images.new("sheet", WIDE * len(SIDES), HIGH, alpha=True)
    im.pixels.foreach_set(whole.ravel())
    im.filepath_raw, im.file_format = sheet, "PNG"
    im.save()


def tuck(j, parts, deep=0.04):
    """Trousers under a coat or a skirt get a little thinner, or the thighs come through the cloth with every step."""
    name = [j["nodes"][i]["name"] for i in j["skins"][0]["joints"]]
    leg = np.array([n.startswith("UpperLeg") for n in name])
    points, faces, k = [], [], 0
    for part in parts:
        if not part[0].startswith(("hair", "strand")) and part[0] in PAINTED:
            points.append(part[1]["POSITION"])
            faces.append(part[2] + k)
            k += len(points[-1])
    tree, moved = BVHTree.FromPolygons(np.vstack(points).tolist(), np.vstack(faces).tolist()), 0
    for part in parts:
        if part[0] not in PAINTED:
            continue
        at = part[1]
        thigh = (at["WEIGHTS_0"] * leg[at["JOINTS_0"].astype(int)]).sum(1) > 0.5
        pos = at["POSITION"].copy()
        for i in np.where(thigh)[0]:
            p, n = Vector(at["POSITION"][i].tolist()), Vector(at["NORMAL"][i].tolist())
            far = 0.002
            while far < 0.08:                    # past the lining of the coat to its outside. The other leg only shows its near side
                hit, over, _, d = tree.ray_cast(p + n * far, n, 0.08 - far)
                if hit is None:
                    break
                if over.dot(n) > 0.2:
                    pos[i] = p - n * deep
                    moved += 1
                    break
                far += d + 0.0005
        at["POSITION"] = pos
    return moved


def lay(path, to, paint):
    j, data, parts = glb.load(path)
    if j["asset"].get("extras", {}).get("painted"):
        sys.exit("LAID already " + path)
    tucked = tuck(j, parts)
    centre, half = frame(parts)
    points, faces, bare, k = [], [], [], 0
    for part in parts:
        if part[0] != "strand":
            points.append(part[1]["POSITION"])
            faces.append(part[2] + k)
            if not part[0].startswith("hair"):
                bare.append((part[2] + k)[~arms(j, part)])
            k += len(points[-1])
    points = np.vstack(points).tolist()
    whole_body, trunk = (BVHTree.FromPolygons(points, np.vstack(f).tolist()) for f in (faces, bare))
    was, now = [], []
    seen = whole = 0.0
    for part in parts:
        name, at, ix, _ = part
        if not name.startswith(PAINTED):
            continue
        p = at["POSITION"][ix]
        n = at["NORMAL"][ix].mean(1)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        score = np.stack([n @ d for d, _ in SIDES], 1)
        score[:, [0, 2]] += 0.10                 # front and back first: they have the detail
        limb = arms(j, part) | arms(j, part, ("Head", "Hair"))        # hats and ribbons sit on hair
        score[limb, 4:] = -1
        score[~limb, 1] = score[~limb, 3] = -1
        order, best = np.argsort(-score, 1), np.full(len(ix), -1)
        mid = p.mean(1) + n * 0.003
        for t in range(len(ix)):
            for q in order[t]:
                if score[t, q] < 0.12:
                    break
                d = Vector(SIDES[q][0])
                if (trunk if q > 3 else whole_body).ray_cast(Vector(mid[t]) + d * 0.006, d)[0] is None:
                    best[t] = q
                    break
        area = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1)
        seen, whole = seen + area[best >= 0].sum(), whole + area.sum()
        u, back = np.unique(ix.ravel() * 8 + np.repeat(best + 1, 3), return_inverse=True)
        vi, side = u // 8, u % 8 - 1
        at = {m: a[vi].copy() for m, a in at.items()}
        uv = np.full((len(u), 2), -1.0, np.float32)
        for q, (_, r) in enumerate(SIDES):
            m = side == q
            w = at["POSITION"][m] - centre
            uv[m, 0], uv[m, 1] = (q + 0.5 + w @ r / (2 * half) * HIGH / WIDE) / len(SIDES), 0.5 - w[:, 1] / (2 * half)
        if "TEXCOORD_1" not in at:
            at["TEXCOORD_1"] = np.zeros((len(u), 2), np.float32)
        at["TEXCOORD_2"] = uv
        part[1], part[2] = at, back.reshape(-1, 3)
        m = uv[:, 0] >= 0
        was.append(at["COLOR_0"][m, :3])
        now.append(uv[m])
    tone(parts, np.vstack(was), np.vstack(now), paint)
    j["asset"].setdefault("extras", {})["painted"] = True
    glb.save(to, j, data, parts)
    print(f"LAID {os.path.basename(path)} {seen / whole:.0%}, {tucked} tucked")


def tone(parts, was, uv, paint):
    """What no brush reached takes the tone that its colour got elsewhere."""
    im = bpy.data.images.load(paint)
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    got = px.reshape(h, w, 4)[np.clip(((1 - uv[:, 1]) * h).astype(int), 0, h - 1), np.clip((uv[:, 0] * w).astype(int), 0, w - 1), :3]
    kind, at = np.unique((was * 20).round().astype(int), axis=0, return_inverse=True)
    at = at.ravel()
    many = np.bincount(at)
    old, new = (np.stack([np.bincount(at, x[:, c]) / many for c in range(3)], 1) for x in (was, got))
    old, new = old[many > 20], new[many > 20]
    for part in parts:
        if "TEXCOORD_2" in part[1]:
            m = part[1]["TEXCOORD_2"][:, 0] < 0
            c = part[1]["COLOR_0"][m, :3]
            for a in range(0, len(c), 4096):
                d = ((c[a:a + 4096, None] - old[None]) ** 2).sum(2)
                near = d.argmin(1)
                c[a:a + 4096] = np.clip(c[a:a + 4096] * np.clip((new[near] + 0.03) / (old[near] + 0.03), 0.4, 2.5), 0, 1)
            part[1]["COLOR_0"][m, :3] = c


if __name__ == "__main__":
    what, *where = sys.argv[sys.argv.index("--") + 1:]
    {"views": views, "lay": lay}[what](*where)
