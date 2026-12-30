"""Reads and writes .glb files without going through Blender's importer, so that nothing gets lost on the way."""
import json
import struct

import numpy as np

TYPES = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5122: np.int16, 5120: np.int8}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def raw(j, data, i):
    a = j["accessors"][i]
    v, w, t = j["bufferViews"][a["bufferView"]], WIDTH[a["type"]], TYPES[a["componentType"]]
    start, size = v.get("byteOffset", 0) + a.get("byteOffset", 0), np.dtype(t).itemsize * w
    step = v.get("byteStride") or size
    if step == size:
        return np.frombuffer(data, t, a["count"] * w, start).reshape(-1, w)
    b = np.frombuffer(data, np.uint8, step * (a["count"] - 1) + size, start)
    return np.lib.stride_tricks.as_strided(b, (a["count"], size), (step, 1)).copy().view(t).reshape(-1, w)


def load(path):
    """-> the description, the bytes, and one [material, {attribute: numbers}, triangles, mesh name] for every part"""
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    j, data = json.loads(b[20:20 + n]), b[28 + n:]
    parts = []
    for m in j["meshes"]:
        for p in m["primitives"]:
            at = {}
            for k, i in p["attributes"].items():
                r, a = raw(j, data, i), j["accessors"][i]
                at[k] = r.astype(np.float32) / np.iinfo(r.dtype).max if a.get("normalized") else r.copy()
            parts.append([j["materials"][p["material"]]["name"], at, raw(j, data, p["indices"]).reshape(-1, 3).astype(np.int64), m.get("name", "")])
    return j, data, parts


def weld(at, ix):
    """Corners that are the same in every respect become one."""
    whole = np.hstack([np.round(v.astype(np.float64) * (32768 if k == "POSITION" else 2048)) for k, v in at.items()]).astype(np.int32)
    whole = np.ascontiguousarray(whole).view(np.dtype((np.void, whole.shape[1] * 4))).ravel()
    _, first, back = np.unique(whole, return_index=True, return_inverse=True)
    ix = back.ravel()[ix]
    ix = ix[(ix[:, 0] != ix[:, 1]) & (ix[:, 1] != ix[:, 2]) & (ix[:, 2] != ix[:, 0])]
    return {k: v[first] for k, v in at.items()}, ix


def save(path, j, data, parts):
    """Writes the parts back; bones, weights and animations stay as they were."""
    out, accessors, views = bytearray(), [], []

    def put(r, a, target=None):
        out.extend(b"\0" * (-len(out) % 4))
        view = {"buffer": 0, "byteOffset": len(out), "byteLength": r.nbytes}
        if target:
            view["target"] = target
        out.extend(r.tobytes())
        views.append(view)
        accessors.append({**a, "bufferView": len(views) - 1, "byteOffset": 0, "count": len(r)})
        return len(accessors) - 1

    done = {}

    def same(i):
        if i not in done:
            done[i] = put(raw(j, data, i), {k: v for k, v in j["accessors"][i].items() if k not in ("bufferView", "byteOffset", "count")})
        return done[i]

    for x in j.get("animations", []):
        for s in x["samplers"]:
            s["input"], s["output"] = same(s["input"]), same(s["output"])
    for x in j.get("skins", []):
        if "inverseBindMatrices" in x:
            x["inverseBindMatrices"] = same(x["inverseBindMatrices"])
    todo = iter(parts)
    for m in j["meshes"]:
        for p in m["primitives"]:
            _, at, ix = next(todo)[:3]
            p["attributes"] = {}
            for k, v in at.items():
                a = {"type": "VEC%d" % v.shape[1]}
                if k.startswith("JOINTS"):
                    v, a["componentType"] = v.astype(np.uint16), 5123
                elif k.startswith("COLOR"):
                    v, a["componentType"], a["normalized"] = (np.clip(v, 0, 1) * 65535 + 0.5).astype(np.uint16), 5123, True
                else:
                    v, a["componentType"] = v.astype(np.float32), 5126
                if k == "POSITION":
                    a["min"], a["max"] = v.min(0).tolist(), v.max(0).tolist()
                p["attributes"][k] = put(v, a, 34962)
            small = len(at["POSITION"]) < 65535
            p["indices"] = put(ix.astype(np.uint16 if small else np.uint32).reshape(-1, 1), {"type": "SCALAR", "componentType": 5123 if small else 5125}, 34963)
    out.extend(b"\0" * (-len(out) % 4))
    j["accessors"], j["bufferViews"], j["buffers"] = accessors, views, [{"byteLength": len(out)}]
    text = json.dumps(j, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(out)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(out), 0x004E4942) + bytes(out))
