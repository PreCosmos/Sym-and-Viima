"""Read-only checks on the rebuilt cast. Run python tools/check_cast.py [sym vima ...].

The default checks all 50 people. Use --skip-materials during a partial rebuild.
Only NumPy and the standard library are needed. Neither Godot nor Blender is started.
"""
import argparse
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "art"))
import numpy as np
import folk_looks

MODELS = ROOT / "assets/models/people"
MATS = ROOT / "materials"
FACES = ROOT / "assets/textures/faces"
LEADS = {"sym", "vima"}
ORIGINAL = LEADS | set("bel doro father hask ilo kass maya nim oru petra rhea sava thea".split())
CAST = sorted(ORIGINAL | set(folk_looks.FOLK))
EXTRA = set("chop cradle embrace float hoe kiss lie mirror petal shield sow sprint water".split())
PAIRED = {"waltz", "follow"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def glb(path):
    with path.open("rb") as f:
        magic, version, size, n, typ = struct.unpack("<4sIII4s", f.read(20))
        require((magic, version, size, typ) == (b"glTF", 2, path.stat().st_size, b"JSON"), "invalid GLB header")
        doc = json.loads(f.read(n))
        length, typ = struct.unpack("<I4s", f.read(8))
        data = f.read()
        require(typ == b"BIN\0" and length == len(data), "truncated GLB buffer")

    def array(i):
        a = doc["accessors"][i]
        view = doc["bufferViews"][a["bufferView"]]
        dtype = np.dtype({5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[a["componentType"]])
        cols = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        offset = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        stride = view.get("byteStride", cols * dtype.itemsize)
        return np.ndarray((a["count"], cols), dtype=dtype, buffer=data, offset=offset, strides=(stride, dtype.itemsize))
    return doc, array


def check_geometry(who, doc, array, seen):
    skin = doc["skins"][0]
    joints = [doc["nodes"][i]["name"] for i in skin["joints"]]
    required = set("Root Hips Spine Chest Neck Head".split())
    required.update(f"{bone}_{side}" for side in "LR" for bone in "Brow UpperLeg LowerLeg Foot Toes Shoulder UpperArm LowerArm Hand Grip".split())
    required.update(f"{finger}{i}_{side}" for side in "LR" for finger in "Index Middle Ring Pinky Thumb".split() for i in (1, 2, 3))
    require(required <= set(joints), f"missing joints {required - set(joints)}")
    mats = array(skin["inverseBindMatrices"]).reshape(-1, 4, 4)
    require(len(mats) == len(joints) and np.isfinite(mats).all() and (np.abs(np.linalg.det(mats)) > .01).all(), "bad inverse binds")
    meshes = {m["name"]: m for m in doc["meshes"]}
    require(set(meshes) == {"Body", "Face", "Brows", "Hair", "Strands"}, "missing render layers")
    height, triangles = 0, 0
    for name, mesh in meshes.items():
        # A palette or material change must not disguise a duplicated model.
        if name in {"Face", "Body", "Hair", "Strands"}:
            shape = hashlib.sha256()
            for primitive in mesh["primitives"]:
                shape.update(array(primitive["attributes"]["POSITION"]).tobytes())
            previous = seen.setdefault((name, shape.digest()), who)
            require(previous == who, f"{name} has identical geometry to {previous}")
        for p in mesh["primitives"]:
            material = doc["materials"][p["material"]]["name"]
            require((MATS / (material + ".tres")).is_file(), f"missing {material}.tres")
            if name == "Face":
                require(material == "face_" + who, f"wrong face material {material}")
            a = {k: array(v) for k, v in p["attributes"].items()}
            xyz = a["POSITION"]
            require(all(len(v) == len(xyz) and np.isfinite(v).all() for v in a.values()), f"invalid {name} attributes")
            require(np.abs(xyz).max() < 3 and xyz[:, 1].min() > -.12, f"{name} outside cast bounds")
            require("NORMAL" in a, f"{name} missing normals")
            if name in ("Face", "Strands", "Body"):
                require("TEXCOORD_1" in a, f"{name} missing UV2")
            require(a["JOINTS_0"].max() < len(joints), f"{name} joint index out of bounds")
            w = a["WEIGHTS_0"]
            require(w.min() >= 0 and np.abs(w.sum(1) - 1).max() < .0002, f"{name} invalid skin weights")
            idx = array(p["indices"])
            require(len(idx) % 3 == 0 and idx.max() < len(xyz), f"invalid {name} indices")
            triangles += len(idx) // 3
            if name == "Strands":
                u, v = a["TEXCOORD_0"].T
                width, across = a["TEXCOORD_1"].T
                require(np.all((width > 0) & (width < 2)), "invalid strand radius")
                require(np.ptp(across) > .25, "missing lock coordinates")
                require(np.all(((v >= 0) & (v <= 1)) | ((v >= -2) & (v <= -1))), "invalid hair UV")
                require(np.allclose(np.abs(u % 1 - .5), .25), "invalid ribbon edges")
                require(np.all(np.ptp(np.floor(u[idx.reshape(-1, 3)]), axis=1) == 0), "joined hair guides")
            if name == "Face":
                # The face map covers .28 metres before the head is scaled.
                # This catches a fresh JSON written before its GLB finished exporting.
                u = a["TEXCOORD_0"][:, 0]
                scale = np.ptp(xyz[:, 0]) / (np.ptp(u) * .28)
                require(1.0 < scale < (1.18 if who == "pim" else 1.15), f"old or invalid head scale ({scale:.4f})")
                require(np.max(np.abs(xyz[:, 0] - (u - .5) * .28 * scale)) < 1e-4, "misaligned face UV")
                height = max(height, float(xyz[:, 1].max()))
    if who in ("lunet", "tobin"):
        require(height < {"lunet": 1.45, "tobin": 1.61}[who], f"child scaled as adult ({height:.2f}m)")
    return height, triangles


# Sym only. Peak thigh angle from vertical in degrees, then the fraction of a
# stride spent on the ground in anims.walk / anims.run. Other people have their
# own stances, limb lengths and ways of carrying things.
GAITS = {"walk": (22, 44, .55), "run": (35, 62, .26), "sprint": (42, 72, .23)}


def check_gait(doc, array, tracks, name, speed):
    """Reconstruct Sym's world-space joints at the exported keys (+Y up, +Z forward)."""
    low, high, stance = GAITS[name]
    time = array(tracks["Hips", "translation"]["input"])[:, 0].astype(float)
    require(len(time) > 2 and time[0] == 0, f"{name} missing stride keys")
    nodes = doc["nodes"]
    parents = {child: i for i, n in enumerate(nodes) for child in n.get("children", [])}
    poses = {}

    def keys(node, path, default):
        # Prepend the rest pose so the heel and toe pivots use the actual bind geometry.
        rest = node.get(path, default)
        track = tracks.get((node["name"], path))
        values = np.asarray(rest) if track is None else array(track["output"])
        if track is not None and not np.array_equal(array(track["input"])[:, 0], time):
            require(np.allclose(values, values[0]), f"{name} unexpected key times on {node['name']}")
            values = values[0]
        return np.vstack((rest, np.broadcast_to(values, (len(time), len(default)))))

    def pose(i):
        if i not in poses:
            node = nodes[i]
            require(np.allclose(keys(node, "scale", [1, 1, 1]), 1), f"{name} scaled joint {node['name']}")
            x, y, z, w = keys(node, "rotation", [0, 0, 0, 1]).T
            r = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                          [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                          [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]).transpose(2, 0, 1)
            p = keys(node, "translation", [0, 0, 0])
            if i in parents:
                parent, origin = pose(parents[i])
                p = origin + (parent @ p[..., None])[..., 0]
                r = parent @ r
            poses[i] = r, p
        return poses[i]

    peaks, slips = [], []
    for side, offset in (("_L", 0), ("_R", .5)):
        label = name + side
        bones = {n["name"][:-2]: pose(i) for i, n in enumerate(nodes) if n["name"].endswith(side)}
        pos = {k: p[1:] for k, (_, p) in bones.items()}
        thigh = pos["LowerLeg"] - pos["UpperLeg"]
        peak = np.degrees(np.arctan2(thigh[:, 2], -thigh[:, 1])).max()
        require(low <= peak <= high, f"{label} peak thigh {peak:.1f} degrees outside {low}..{high}")
        peaks.append(peak)

        upper = pos["LowerArm"] - pos["UpperArm"]
        lower = pos["Hand"] - pos["LowerArm"]
        bend = np.degrees(np.arctan2(np.linalg.norm(np.cross(upper, lower), axis=1), (upper*lower).sum(axis=1)))
        hand = pos["Middle1"] - pos["UpperLeg"]
        require(np.ptp(bend) > 5 and np.ptp(hand[:, 2]) > .20, f"{label} elbow or hand locked")
        if name != "walk":
            require(bend.min() > 60 and bend.max() < 125, f"{label} excessive arm extension or fold")
            require(hand[:, 2].min() > -.03, f"{label} fist swings behind the hip")

        # Undo Figure.foot_goal's roll, then advance the root at the JSON speed.
        # The ankle moves during stance, but the original sole anchor must stay put.
        rotation, foot = bones["Foot"]
        turn = rotation[1:] @ rotation[0].T
        ball = (bones["Toes"][1][0] - foot[0]) * [1, 0, 1]
        heel = [0, 0, -.045 * bones["UpperLeg"][1][0, 1] / .859]
        pivot = np.where(turn[:, 1, 2:3] < 0, ball, heel)
        yaw = np.arctan2(turn[:, 0, 2], turn[:, 2, 2])
        c, s = np.cos(yaw), np.sin(yaw)
        x, y, z = pivot.T
        anchor = foot[1:] + (turn @ (pivot - [0, foot[0, 1], 0])[..., None])[..., 0]
        anchor -= np.column_stack((c*x + s*z, y, c*z - s*x))
        phase = (time / time[-1] + offset) % 1
        anchor[:, 2] += speed * phase * time[-1]
        contact = anchor[phase <= stance]
        require(len(contact) >= 3, f"{label} too few contact keys")
        slip = max(np.ptp(contact, axis=0).max(), np.abs(contact[:, 1]).max())
        require(slip < .003, f"{label} ground contact error {slip*1000:.2f} mm")
        slips.append(slip)
    print(f"sym {name:6} peak thigh {max(peaks):.1f} degrees, max stance error {max(slips)*1000:.3f} mm")


def check_clips(who, doc, array):
    expected = set(folk_looks.CLIPS)
    if who in ORIGINAL:
        expected |= EXTRA
    if who in LEADS:
        expected |= PAIRED
    clips = {a["name"]: a for a in doc["animations"]}
    names = {n.removesuffix("_loop") for n in clips}
    require(names == expected and len(doc["animations"]) == len(expected),
            f"expected {len(expected)} clips, found {len(clips)}. Missing {expected-names}, extra {names-expected}")
    movement = json.loads((MODELS / f"{who}.json").read_text())
    require(0 < movement["walk"] < movement["run"] < movement["sprint"], "invalid motion speeds")
    require(set(movement["fidgets"]) <= names, "missing fidgets")
    loops = {"idle", "walk", "run", "talk"} | ({"sprint"} if who in ORIGINAL else set())
    require(all(name + "_loop" in clips for name in loops), "non-looping locomotion or idle")
    for key, clip in clips.items():
        name = key.removesuffix("_loop")
        tracks = {(doc["nodes"][c["target"]["node"]]["name"], c["target"]["path"]): clip["samplers"][c["sampler"]]
                  for c in clip["channels"]}
        require(tracks and len(tracks) == len(clip["channels"]), f"{name} missing or duplicate channels")
        if name in loops:
            require(("Hips", "translation") in tracks, f"{name} missing hip motion")
        for (bone, kind), sampler in tracks.items():
            t = array(sampler["input"])[:, 0]
            v = array(sampler["output"])
            require(len(t) == len(v) and np.isfinite(v).all() and np.all(np.diff(t) > 0), f"invalid {name} keys for {bone}")
            if kind == "rotation":
                require(np.max(np.abs(np.sum(v*v, axis=1)-1)) < .001, f"bad {name} quaternion on {bone}")
                if name in ("walk", "run", "sprint") and bone.startswith(("UpperLeg_", "LowerLeg_")):
                    require(np.ptp(v, axis=0).max() > .01, f"frozen {bone} in {name}")
            if who == "sym" and name in GAITS:
                # q and -q represent the same rotation.
                end = -v[-1] if kind == "rotation" and v[0] @ v[-1] < 0 else v[-1]
                require(np.linalg.norm(end - v[0]) < .001, f"{name} {bone} {kind} loop does not close")
        if who == "sym" and name in GAITS:
            check_gait(doc, array, tracks, name, movement[name])
    return len(clips)


def check_face(who, materials):
    place = json.loads((FACES / f"{who}.json").read_text())
    x, y, radius = place["eye"]
    require(.029 <= radius <= .0455 and .035 < x < .051 and -.030 < y < -.01, f"stale or invalid eyes {place['eye']}")
    if not materials:
        return radius
    paths = [f"face_{who}"] + (["invi_face", "invi_face_show"] if who == "vima" else [])
    for name in paths:
        text = (MATS / (name + ".tres")).read_text(encoding="utf-8")
        for key in ("eye", "mouth"):
            found = re.search(rf"shader_parameter/{key}_at = Vector3\(([^)]+)\)", text)
            require(found and np.allclose([float(x) for x in found[1].split(",")], place[key], atol=1e-6),
                    f"{name}.tres {key}_at differs from JSON, regenerate face materials")
        for layer in (["line", "mask"] if name.startswith("invi") else ["line", "mask", "iris", "shade"]):
            texture = FACES / f"{who}_{layer}.png"
            require(texture.is_file() and f"res://assets/textures/faces/{texture.name}" in text, f"{name} missing {layer} texture")
    return radius


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", default=CAST)
    parser.add_argument("--skip-materials", action="store_true", help="skip face material agreement before regeneration")
    args = parser.parse_args()
    errors, heights, eyes, clips, tris = [], {}, [], 0, 0
    seen = {}
    for name in args.names:
        try:
            require(name in CAST, "unknown cast member")
            doc, array = glb(MODELS / f"{name}.glb")
            h, count = check_geometry(name, doc, array, seen)
            animations = check_clips(name, doc, array)
            radius = check_face(name, not args.skip_materials)
            heights[name] = h
            eyes.append(radius)
            clips += animations
            tris += count
            print(f"{name:10} {h:5.2f}m to crown  {count:7,} triangles  {animations} clips  eye radius {radius:.4f}")
        except Exception as exc:
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
    print(f"{len(heights)}/{len(args.names)} valid, {clips:,} clips and {tris:,} triangles.")
    if heights:
        print(f"Crown heights {min(heights.values()):.2f} to {max(heights.values()):.2f}m, eye radii {min(eyes):.4f} to {max(eyes):.4f}.")
    for error in errors:
        print("FAIL", error)
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
