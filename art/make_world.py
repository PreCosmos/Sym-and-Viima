"""The valley: height, ground cover, water, paths, and where everything grows.

    python art/make_world.py [preview.png]

Metres, Godot axes: x = east, z = south, y = up. The lake's surface is y = 0.
Writes assets/world/:
    height.bin   float32 rows, one sample every CELL metres
    ground.png   R path, G grass, B forest floor, A flowers  (4 samples a metre)
    world.json   paths, stream, props
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "assets", "world")
CELL = .5
X0, Z0, NX, NZ = -122.0, -88.0, 481, 353            # 240 x 176 metres
rng = np.random.default_rng(20)

PATHS = {
    "lake_road": [(74, 9), (66, 10.5), (56, 11), (46, 13.5), (38, 14), (30, 16), (20, 18.5), (8, 18.5), (-3, 16), (-10.5, 12.5), (-12, 7.5)],
    "round_the_lake": [(-10.5, 13), (-22, 17), (-35, 14), (-48, 6), (-55, -6), (-54, -20), (-46, -32), (-32, -40), (-16, -41), (-2, -42), (12, -37), (23, -27), (28, -12), (28, 3), (29.5, 15)],
    "to_elun": [(-55, -8), (-64, -13), (-74, -14.5), (-90, -14)],
    "to_the_well": [(28.5, 16.5), (29, 25), (26, 34), (25, 43.5)],
    "to_the_cave": [(14, -36), (22, -43), (31, -48.5), (38, -53)],
    "village_street": [(74, 9), (82, 8), (91, 6.2), (98.6, 1.8)],
    "village_north": [(82, 8), (84, -3), (83, -13), (84.5, -21.5)],
    "village_south": [(82, 8), (81, 17), (84, 25), (91, 30.5)],
    "to_the_wagon": [(81, 17), (75, 21.2), (67, 22.7), (59.5, 23)],
    "to_the_garden": [(57, 11), (57.2, 13), (57, 16.5)],
}
STREAM = [(-6, -70, 9.5), (-8, -63, 8.6), (-9, -58.5, 5.2), (-11.5, -53, 3.7), (-9.5, -47, 2.5), (-13, -41, 1.45), (-14.5, -36, .55), (-15, -30, -.05)]
FLAT = [  # x, z, half width, half depth, height: ground for buildings and the garden
    (82, 8, 11, 9, 4.0), (54, 24.5, 13, 12, 3.6), (70, 21, 4.5, 4.5, 3.75), (63.5, 3.5, 8, 6, 3.8), (76, 0, 6, 5.5, 4.0), (102.5, 0, 8, 8, 4.8),
    (85, -25.5, 7, 7, 5.2), (94.5, 31, 8, 8, 4.6), (96.5, 14, 6, 7, 4.3), (25, 46, 4, 4, 2.6), (39, -57, 5, 5, 4.4), (-90, -14, 13, 9, 3.0)]
# name: x, z, yaw (0 = the front looks south, -90 = west), then the bare ground
# around it as rectangles (left, right, back, front) seen from the front door.
BUILDINGS = {
    "home": (62.3, 3.6, 0, [(-3.6, 7.4, -2.6, 3.9)]),
    "bakery": (75.2, -.2, 14, [(-3.6, 5.2, -2.6, 4.9)]),
    "forge": (96.6, 14.0, -90, [(-3.8, 3.4, -2.8, 3.7)]),
    "healer": (102.6, -1.6, -42, [(-4.6, 6.2, -2.5, 5.2)]),
    "cottage": (85.2, -26.8, 0, [(-3.2, 3.2, -2.9, 4.8)]),
    "weaver": (95.6, 31.0, -90, [(-5.6, 7.3, -2.6, 3.8)]),
    "wagon": (69.6, 18.9, 0, [(-3.0, 3.4, -1.5, 3.4)]),
    "square": (82, 8, 0, []),
    "old_well": (25, 46, 0, [(-1.5, 1.5, -1.5, 1.8)]),
    "cave_mouth": (39.3, -58.0, 12, [(-2.2, 2.2, -3.0, 3.4)]),
    "bridge": (-12.95, -41.35, 4, []),
    "crate_kass": (59.0, 12.6, 0, [(-.8, .8, -.8, .8)]),
    "gate": (57.05, 14.2, 0, []), "gate_2": (60.0, 23.0, 90, []),
    "elun_hall": (-93.0, -14.0, 90, []), "elun_arch": (-76.5, -14.6, 90, []),
}
# Put in when everything else already stands, so that no tree in the valley has to move: x, z, yaw, room.
LATER = {"hidden_spring": (-16.3, -51.9, -90, 2.3)}
# Upper Lane and Lower Green came later still: only what stands in their way makes room.
LANES = {
    "upper_lane": [(83.5, -9), (74, -12.6), (64, -13.6), (56, -15.8), (52.6, -22), (53.6, -30), (60, -35.4), (72, -37.2), (86, -37.6), (96, -36.4)],
    "lower_green": [(91, 30.5), (88, 36.6), (80, 40.6), (70, 41.8), (60, 40.6), (54.5, 40.4)],
}
HAMLET = {
    "inn": (71, -21.4, 0, [(-5.6, 7.2, -2.9, 6.6)]), "school": (59.6, -21.8, 0, [(-4.3, 5.5, -2.7, 5.6)]),
    "post_house": (65.0, -7.4, 180, [(-3.9, 4.7, -2.5, 4.4)]), "library": (54.6, -8.8, 180, [(-5.5, 5.1, -2.7, 4.4)]),
    "tailor": (62.4, -29.0, 180, [(-4.4, 4.8, -2.6, 4.5)]), "music": (75.4, -30.2, 180, [(-4.9, 6.2, -2.6, 5.0)]),
    "tower": (57.4, -41.6, 0, [(-4.4, 4.6, -2.8, 4.6)]), "mill": (70.6, -44.2, 0, [(-5.2, 4.4, -3.0, 5.4)]),
    "farm": (82.6, 48.0, 180, [(-6.3, 6.2, -3.0, 5.0)]), "pottery": (70.2, 48.4, 180, [(-4.2, 5.7, -2.5, 4.8)]),
    "hull": (58.6, 47.4, 180, [(-5.2, 7.2, -2.6, 5.0)]), "joinery": (78.2, 33.6, 0, [(-4.8, 6.9, -2.6, 5.0)]),
    "apiary": (65.4, 33.8, 0, [(-6.1, 5.7, -2.6, 5.2)]),
}
HAMLET_LAMPS = [(77.4, -10.2, 200), (66.6, -15.6, 20), (55.0, -18.6, 90), (57.6, -35.6, 150), (67.6, -35.6, 200), (81.2, -36.0, 180), (86.6, 34.4, 60), (74.6, 43.2, 0), (64.2, 43.0, 0), (72.4, 39.6, 180)]
HAMLET_SIGNS = [(80.4, -9.2, 180), (89.6, 34.2, -60)]
PEARS_MOVED = {(67, 33.5): (72.2, 28.0), (62.5, 36.5): (61.8, 27.4)}
# Cherry trees: round the square, and two by two along the road to the lake.
CHERRIES = [(88.6, -1.6), (89.0, -9.5), (78.3, -11.5), (79.0, 24.4), (92.4, -5.2), (87.4, -15.0), (78.2, -19.6), (92.6, -23.6), (64.2, 14.8), (50.6, 8.4), (42.5, 10.0), (41.8, 17.8),
            (33.5, 11.4), (33.2, 19.6), (24.6, 13.2), (23.4, 22.2), (14.6, 14.4), (13.2, 22.8), (4.6, 14.2), (2.2, 22.0), (-6.4, 19.8)]
LAMPS = [(75.6, 10.6, 200), (87.6, 4.9, 20), (78.2, 15.0, 150), (92.4, 4.2, 10), (80.6, -6.5, 70), (84.6, 19.5, -90), (66.6, 9.0, 0), (57.9, 9.2, 0), (82.2, -17.6, 70), (88.6, 27.2, 180)]
SIGNPOSTS = [(73.4, 11.6, 180), (-8.4, 14.6, 20), (28.0, 18.6, 0)]
GARDEN = (44.0, 60.0, 14.2, 36.2)                   # west, east, north, south
GATES = [(57.05, 14.2, 1.1), (60.0, 23.0, 1.2)]      # x, z, half the gap


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def value_noise(x, z, scale, seed):
    """Smooth random hills between -1 and 1."""
    g = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    u, v = x / scale + 31.7, z / scale + 17.3
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    fu, fv = u - i, v - j
    fu, fv = fu * fu * fu * (fu * (fu * 6 - 15) + 10), fv * fv * fv * (fv * (fv * 6 - 15) + 10)
    G = lambda a, b: g[a % 64, b % 64]
    return (G(i, j) * (1 - fu) + G(i + 1, j) * fu) * (1 - fv) + (G(i, j + 1) * (1 - fu) + G(i + 1, j + 1) * fu) * fv


def fbm(x, z, scale, seed, octaves=4):
    out, amp, tot = 0, 1, 0
    for k in range(octaves):
        out = out + value_noise(x, z, scale / 2 ** k, seed + k) * amp
        tot += amp
        amp *= .5
    return out / tot


def catmull(pts, step=1.0):
    P = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    P[0] = P[1] * 2 - P[2]
    P[-1] = P[-2] * 2 - P[-3]
    out = []
    for k in range(1, len(P) - 2):
        a, b, c, d = P[k - 1:k + 3]
        n = max(2, int(np.linalg.norm(c[:2] - b[:2]) / step))
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return np.array(out)


def to_line(x, z, line):
    """Distance to a polyline, and the index of the nearest segment (+ fraction)."""
    best = np.full(x.shape, 1e9)
    where = np.zeros(x.shape)
    for k in range(len(line) - 1):
        a, b = line[k][:2], line[k + 1][:2]
        d = b - a
        t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / max(1e-9, d @ d), 0, 1)
        q = np.hypot(x - a[0] - t * d[0], z - a[1] - t * d[1])
        where = np.where(q < best, k + t, where)
        best = np.minimum(best, q)
    return best, where


def to_yard(x, z, name):
    """Distance to the bare ground round a building, negative inside."""
    bx, bz, yaw, rects = {**BUILDINGS, **HAMLET}[name]
    a = math.radians(yaw)
    u = (x - bx) * math.cos(a) - (z - bz) * math.sin(a)
    v = (x - bx) * math.sin(a) + (z - bz) * math.cos(a)
    out = np.full(np.shape(x), 1e9)
    for l, r, b, f in rects:
        q = np.maximum(np.abs(u - (l + r) / 2) - (r - l) / 2, np.abs(v - (b + f) / 2) - (f - b) / 2)
        out = np.minimum(out, q)
    return out


def lake(x, z):
    """Roughly the distance to the shore: negative in the water."""
    dx, dz = x + 15, z + 12
    a = np.arctan2(dz / 22, dx / 34)
    r = np.hypot(dx / 34, dz / 22)
    edge = 1 + .055 * np.sin(3 * a + .6) + .04 * np.sin(5 * a + 2.1) + .02 * np.sin(9 * a)
    d = (r - edge) * 27
    spit = 6.5 * np.exp(-((x + 12.5) / 4.2) ** 2 - ((z - 6.8) / 4.8) ** 2)       # where they meet
    isle = 5.5 * np.exp(-((x + 33) / 3.6) ** 2 - ((z + 17) / 3.0) ** 2)
    return d + spit + isle


def blur(a, r):
    k = np.exp(-np.linspace(-2, 2, 2 * r + 1) ** 2)
    k /= k.sum()
    p = np.pad(a, r, mode="edge")
    p = np.apply_along_axis(lambda m: np.convolve(m, k, "valid"), 0, p)
    return np.apply_along_axis(lambda m: np.convolve(m, k, "valid"), 1, p)


LINES = {k: catmull(v) for k, v in PATHS.items()}
NEW_LINES = {k: catmull(v) for k, v in LANES.items()}
BROOK = catmull(STREAM, .6)


def build_height():
    x, z = np.meshgrid(X0 + np.arange(NX) * CELL, Z0 + np.arange(NZ) * CELL)
    d = lake(x, z)
    roll = fbm(x, z, 38, 1)
    land = 1.75 + 1.3 * roll + .22 * fbm(x, z, 7, 9, 3)
    land += 7.6 * np.exp(-((x - 39 - 4 * np.sin(z / 19)) / 8.5) ** 2) * (1 - .84 * np.exp(-((z - 14) / 8.0) ** 2)) * (1 + .22 * fbm(x, z, 11, 30))
    land += (13 + 5 * fbm(x, z, 24, 4)) * smooth(-42, -80, z) * (1 - .35 * np.exp(-((x + 9) / 13) ** 2))
    land += (10 + 4 * fbm(x, z, 22, 5)) * smooth(46, 82, z)
    for hx, hz in ((-89, -43), (-87, 15)):
        land += 15.5 * np.exp(-(((x - hx) / 19) ** 2 + ((z - hz) / 15) ** 2) ** 1.15) * (1 + .12 * fbm(x, z, 9, 6))
    edge = np.minimum(np.minimum(x - X0, X0 + 240 - x), np.minimum(z - Z0, Z0 + 176 - z))
    land += (15 + 6 * fbm(x, z, 17, 8)) * smooth(17, 1, edge)
    land += 1.9 * smooth(44, 60, x) * smooth(60, 40, np.abs(z - 6))
    # pads for buildings and the garden
    for cx, cz, hw, hd, h in FLAT:
        q = np.maximum(np.abs(x - cx) - hw, np.abs(z - cz) - hd)
        land = land + (h + .10 * fbm(x, z, 6, 12, 2) - land) * smooth(6.5, 0, q)
    # paths are walked smooth
    soft = blur(land, 9)
    pd = np.min([to_line(x, z, l)[0] for l in LINES.values()], 0)
    land = land + (soft - .05 - land) * smooth(4.5, 1.0, pd)
    # shore and lake bed
    shore = .12 + .055 * np.maximum(d, 0) + .012 * np.maximum(d, 0) ** 2
    bed = -4.6 * (1 - np.exp(np.minimum(d, 0) / 6.5)) - .16 * np.minimum(1, np.maximum(-d, 0)) + .10
    h = np.where(d > 0, np.minimum(land, shore + 0 * land) * smooth(15, 5, d) + land * (1 - smooth(15, 5, d)), bed)
    # brook
    bd, bw = to_line(x, z, BROOK)
    level = np.interp(bw, np.arange(len(BROOK)), BROOK[:, 2])
    width = 1.25 + .35 * np.sin(bw * .7)
    bank = level + .22 + .30 * np.maximum(bd - width, 0) + .02 * np.maximum(bd - width, 0) ** 2
    near = smooth(9, 3.0, bd)
    h = np.where(d > -1, h * (1 - near) + np.minimum(h, bank) * near, h)
    h = np.where(bd < 6, np.maximum(h, np.where(bd < width + 2.4, level - .75 * smooth(width + .5, width - .9, bd) + .24 * smooth(width - .3, width + .9, bd), h * 0 - 99)) * (d > -1) + h * (d <= -1), h)
    chan = level - .62 * smooth(width + .35, width - .8, bd) + .20 * smooth(width - .2, width + .8, bd)
    h = np.where((bd < width + .8) & (d > -.5), chan, h)
    return x, z, blur(h, 1), d, pd, bd


def build_ground(h, everybody=False):
    """Four samples a metre: what covers the soil."""
    n = 2
    x, z = np.meshgrid(X0 + np.arange((NX - 1) * n) * CELL / n, Z0 + np.arange((NZ - 1) * n) * CELL / n)
    H = np.asarray(Image.fromarray(h.astype(np.float32)).resize((x.shape[1], x.shape[0]), Image.BICUBIC))
    d = lake(x, z)
    gz, gx = np.gradient(H, CELL / n)
    slope = np.hypot(gx, gz)
    fray = .55 * fbm(x, z, 2.2, 40, 3)
    pd = np.min([to_line(x, z, l)[0] for l in [*LINES.values(), *(NEW_LINES.values() if everybody else ())]], 0)
    square = np.hypot((x - 82) / 1.12, z - 8)
    yard = np.min([to_yard(x, z, n) for n in [*BUILDINGS, *(HAMLET if everybody else ())]], 0)
    path = np.maximum(smooth(1.45, .75, pd + fray), smooth(7.4, 6.4, square + fray))
    path = np.maximum(path, np.maximum(.8 * smooth(1.5, .2, yard + fray), smooth(.15, -.15, yard)))
    bd = to_line(x, z, BROOK)[0]
    wood = forest(x, z)
    grass = smooth(.55, 1.7, d + fray * .8) * smooth(1.25, .75, slope) * (1 - path) * smooth(1.2, 2.0, bd + fray * .5)
    grass *= 1 - .55 * wood
    for cx, cz, _, room in LATER.values():
        grass *= smooth(room * .50, room * .85, np.hypot(x - cx + .5, z - cz) + fray * .5)
    bloom = smooth(-.14, .30, fbm(x, z, 13, 50, 3)) * (1 - wood) * grass
    return x, z, np.stack([path, grass, wood, bloom], -1), slope


def forest(x, z):
    f = np.maximum(smooth(-42, -52, z + 5 * fbm(x, z, 15, 60, 2)), smooth(45, 55, z + 5 * fbm(x, z, 15, 61, 2)))
    f = np.maximum(f, smooth(19, 10, np.minimum(np.minimum(x - X0, X0 + 240 - x), np.minimum(z - Z0, Z0 + 176 - z)) + 3 * fbm(x, z, 9, 62, 2)))
    f = np.maximum(f, .9 * smooth(17, 9, np.hypot(x + 89, z + 45)))
    f = np.maximum(f, .9 * smooth(17, 9, np.hypot(x + 87, z - 17)))
    f = np.maximum(f, .75 * smooth(11, 5, np.abs(x - 39 - 4 * np.sin(z / 19))) * smooth(9, 17, np.abs(z - 14)))
    return f * smooth(3.5, 7.5, np.abs(z + 53) + 2.2 * (np.abs(x - 38) > 7))


def hollow(x, z, h, cx, cz, yaw, level):
    """Room for the water under the slab: as long as the basin and the dark behind it."""
    a = math.radians(yaw)
    u, v = (x - cx) * math.cos(a) - (z - cz) * math.sin(a), (x - cx) * math.sin(a) + (z - cz) * math.cos(a)
    q = np.hypot(u, v - np.clip(v, -.75, .75))
    return np.minimum(h, level - .26 + 1.1 * np.maximum(0, q - .70))


def settle(x, z, h):
    """Level ground for thirteen houses, and two lanes to walk there."""
    sums, weights, most = 0, 1e-9, 0
    for n in HAMLET:
        q = to_yard(x, z, n)
        w = smooth(6.0, .2, q)
        level = float(np.mean(h[q < 0]))
        sums, weights, most = sums + w * level, weights + w, np.maximum(most, w)
    out = h * (1 - most) + sums / weights * most
    pd = np.min([to_line(x, z, l)[0] for l in NEW_LINES.values()], 0)
    out = out + (blur(out, 9) - .04 - out) * smooth(4.5, 1.0, pd) * (1 - .85 * most)
    return out, pd


def scatter(h, density, gap, tries, seed, ok):
    """Points that never crowd each other, denser where density() says so."""
    r = np.random.default_rng(seed)
    pts, grid = [], {}
    for _ in range(tries):
        x, z = r.uniform(X0 + 3, X0 + 237), r.uniform(Z0 + 3, Z0 + 173)
        k = density(x, z)
        if r.random() > k or not ok(x, z):
            continue
        g = gap / math.sqrt(max(k, .12)) ** .8
        c = (int(x // 4), int(z // 4))
        if any((x - a) ** 2 + (z - b) ** 2 < g * g for i in range(-2, 3) for j in range(-2, 3) for a, b in grid.get((c[0] + i, c[1] + j), ())):
            continue
        grid.setdefault(c, []).append((x, z))
        pts.append((x, z))
    return pts


def main():
    os.makedirs(OUT, exist_ok=True)
    x, z, h, d, pd, bd = build_height()
    level = {n: float(h[int(round((b[1] - Z0) / CELL)), int(round((b[0] - X0) / CELL))]) for n, b in LATER.items()}
    for n, (cx, cz, yaw, _) in LATER.items():
        h = hollow(x, z, h, cx, cz, yaw, level[n])
    gx, gz, ground, slope = build_ground(h)

    def at(a, px, pz, cell=CELL):
        u, v = (px - X0) / cell, (pz - Z0) / cell
        i, j = int(min(u, a.shape[1] - 2)), int(min(v, a.shape[0] - 2))
        fu, fv = u - i, v - j
        return float((a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv)
    wood = ground[..., 2]
    W = lambda px, pz: at(wood, px, pz, CELL / 2)

    def clear(px, pz, path=1.9, water=1.6, room=1.5):
        if at(pd, px, pz) < path or at(d, px, pz) < water or at(bd, px, pz) < 2.6:
            return False
        if min(float(to_yard(px, pz, n)) for n in BUILDINGS) < room or math.hypot(px - 82, pz - 8) < 8.5 + room:
            return False
        if GARDEN[0] - 1.5 < px < GARDEN[1] + 1.2 and GARDEN[2] - 1.2 < pz < GARDEN[3] + 1.5:
            return False
        if any(math.hypot(px - a, pz - b) < 1.6 for a, b, _ in LAMPS + SIGNPOSTS):
            return False
        if math.hypot((px + 90) / 12, (pz + 14) / 8.5) < 1:       # and so does Elun
            return False
        return not (abs(px + 12.5) < 8 and 4 < pz < 13)          # and the meeting place
    # The view from the meeting place towards the sunrise stays free of tall trees.
    def view(px, pz):
        a = math.degrees(math.atan2(-(pz - 7), px + 12))
        return 2 < a < 62 and math.hypot(px + 12, pz - 7) < 62
    props = {}
    put = lambda k, px, pz, s, yaw=None: props.setdefault(k, []).append([round(px, 2), round(at(h, px, pz), 3), round(pz, 2), round(float(rng.uniform(0, 6.283)) if yaw is None else yaw, 2), round(float(s), 2)])
    for px, pz in scatter(h, lambda a, b: .02 + .98 * W(a, b) ** 1.3, 3.1, 60000, 1, lambda a, b: clear(a, b, 2.4)):
        w, y = W(px, pz), at(h, px, pz)
        if view(px, pz) and w < .5:
            continue
        r = rng.random()
        if w < .3:
            kind = "oak" if r < .55 else "birch" if r < .8 else "maple"
        elif pz < -30:
            kind = "pine" if r < .50 + .02 * y else "birch" if r < .74 else "maple" if r < .84 else "oak"
        else:
            kind = "oak" if r < .42 else "maple" if r < .64 else "birch" if r < .86 else "pine"
        put(kind, px, pz, rng.uniform(.82, 1.22) * (1.08 if w > .7 else 1))
    for px, pz in ((-27, 13.5), (-41.5, 8.5), (-49.5, -14), (3.5, 12.5), (-38, -33.5), (18, 7)):
        put("willow", px, pz, rng.uniform(.95, 1.15))
    for px, pz in ((-3.5, 23.5), (63.5, 30), (67, 33.5), (62.5, 36.5), (73, -8.5), (90.5, 20.5), (76.5, 27)):
        put("pear", px, pz, rng.uniform(.9, 1.1))
    for px, pz in scatter(h, lambda a, b: .10 + .5 * W(a, b), 2.3, 9000, 2, lambda a, b: clear(a, b, 1.7, 1.3, .8)):
        put("bush", px, pz, rng.uniform(.6, 1.25))
    for px, pz in scatter(h, lambda a, b: .05 + .20 * W(a, b) + .5 * (0 < at(d, a, b) < 3), 3.0, 9000, 3, lambda a, b: clear(a, b, 1.6, .2, .6)):
        put("rock", px, pz, rng.uniform(.35, 1.5) ** 1.3)
    for px, pz in scatter(h, lambda a, b: float(-1.9 < at(d, a, b) < .5) * (.5 + .5 * math.sin(a * .35) * math.cos(b * .3)), .75, 60000, 4,
                          lambda a, b: math.hypot(a + 12, b - 4) > 9.5):
        put("reed", px, pz, rng.uniform(.7, 1.25))
    for px, pz in scatter(h, lambda a, b: float(-7.5 < at(d, a, b) < -2) * max(0, math.sin(a * .21 + 1) * math.cos(b * .24 + .6)), .85, 40000, 5,
                          lambda a, b: math.hypot(a + 12, b - 4) > 8):
        put("lily", px, pz, rng.uniform(.7, 1.3))
        props["lily"][-1][1] = 0.0
    for px, pz in scatter(h, lambda a, b: .8 * W(a, b), 2.1, 9000, 6, lambda a, b: clear(a, b, 1.2, 1.2, .5)):
        put("fern", px, pz, rng.uniform(.7, 1.2))
    for px, pz in scatter(h, lambda a, b: .25 * W(a, b), 4.6, 5000, 7, lambda a, b: clear(a, b, 1.6)):
        put("log" if rng.random() < .4 else "stump", px, pz, rng.uniform(.8, 1.2))
    # Somebody planted cherries once, all over the village and along the way to the lake.
    props["cherry"] = []
    lane = np.array(PATHS["lake_road"], dtype=float)
    for k, share in (("oak", .62), ("maple", .55), ("birch", .45)):
        keep = []
        for p in props[k]:
            home = math.hypot(p[0] - 82, p[2] - 8)
            way = float(to_line(np.array([p[0]]), np.array([p[2]]), LINES["lake_road"])[0][0])
            chance = share * max(1.25 * float(smooth(44, 20, home)), .75 * float(smooth(11, 5, way)))
            dice = math.sin(p[0] * 12.9898 + p[2] * 78.233) * 43758.5453
            if W(p[0], p[2]) < .6 and dice - math.floor(dice) < chance:
                props["cherry"].append([*p[:4], round(.86 + .30 * (dice * 7 - math.floor(dice * 7)), 2)])
            else:
                keep.append(p)
        props[k] = keep
    for i, (px, pz) in enumerate(CHERRIES):
        trees = [p for k in ("oak", "maple", "birch", "pine", "pear", "willow", "cherry") for p in props[k]]
        room = lambda a, b: min(math.hypot(p[0] - a, p[2] - b) for p in trees) > 2.7 and clear(a, b, 2.4, 1.6, 1.4)
        near = [(round(px + r * math.cos(t * .785), 2), round(pz + r * math.sin(t * .785), 2)) for r in (0, .8, 1.6, 2.4, 3.2) for t in range(8 if r else 1)]
        spot = next((q for q in near if room(*q)), None)
        if not spot:
            print("no room for a cherry at", px, pz)
            continue
        px, pz = spot
        for k in ("bush", "rock", "fern", "stump", "log"):
            props[k] = [p for p in props[k] if math.hypot(p[0] - px, p[2] - pz) > 1.3]
        props["cherry"].append([px, round(at(h, px, pz), 3), pz, round(i * 2.4 % 6.283, 2), round(.94 + .09 * (i * 5 % 4), 2)])
    # Now the new lanes.
    h, lanes = settle(x, z, h)
    h.astype("<f4").tofile(os.path.join(OUT, "height.bin"))
    ground = build_ground(h, True)[2]
    Image.fromarray((np.clip(ground, 0, 1) * 255).astype("uint8"), "RGBA").save(os.path.join(OUT, "ground.png"))
    for p in props["pear"]:
        p[0], p[2] = PEARS_MOVED.get((p[0], p[2]), (p[0], p[2]))
    trees = ("oak", "maple", "birch", "pine", "willow", "cherry")
    posts = [(a, b) for a, b, _ in HAMLET_LAMPS + HAMLET_SIGNS]
    for k in props:
        far = 1.9 if k in trees else .7
        props[k] = [p for p in props[k] if k in ("pear", "lily", "reed") or at(lanes, p[0], p[2]) > (2.5 if k in trees else 1.6)
                    and min(float(to_yard(p[0], p[2], n)) for n in HAMLET) > far and min(math.hypot(p[0] - a, p[2] - b) for a, b in posts) > far]
        for p in props[k]:
            if k != "lily":
                p[1] = round(at(h, p[0], p[2]), 3)
    built = {n: [round(b[0], 2), round(at(h, b[0], b[1]), 3), round(b[1], 2), b[2]] for n, b in {**BUILDINGS, **HAMLET}.items()}
    built["seed_corner"] = [46.5, round(at(h, 46.5, 25.5), 3), 25.5, 0]      # two old walls round Game.SEED_TILE
    # A bridge rests on its two ends.
    bx, bz, yaw, _ = BUILDINGS["bridge"]
    a = math.radians(yaw)
    built["bridge"][1] = round(max(at(h, bx + k * 3.0 * math.cos(a), bz - k * 3.0 * math.sin(a)) for k in (-1, 1)) + .03, 3)
    for n, (cx, cz, yaw, room) in LATER.items():
        built[n] = [cx, round(level[n], 3), cz, yaw]
        for k in props:
            props[k] = [p for p in props[k] if math.hypot(p[0] - cx, p[2] - cz) > room + (.9 if k in ("oak", "maple", "pine", "birch") else 0)]
    things = {"lamp_post": [[a, round(at(h, a, b), 3), b, y] for a, b, y in LAMPS + HAMLET_LAMPS], "signpost": [[a, round(at(h, a, b), 3), b, y] for a, b, y in SIGNPOSTS + HAMLET_SIGNS], "fence": fences(lambda a, b: at(h, a, b))}
    data = {"x0": X0, "z0": Z0, "cell": CELL, "nx": NX, "nz": NZ, "paths": {k: [[round(float(c), 2) for c in p] for p in l[::3]] + [[round(float(c), 2) for c in l[-1]]] for k, l in {**LINES, **NEW_LINES}.items()},
            "stream": [[round(float(c), 3) for c in p] for p in BROOK], "buildings": built, "things": things, "garden": GARDEN, "props": props}
    with open(os.path.join(OUT, "world.json"), "w", newline="\n") as f:
        json.dump(data, f, separators=(",", ":"))
    print("height %.1f to %.1f;" % (h.min(), h.max()), ", ".join(f"{k} {len(v)}" for k, v in props.items()))
    if len(sys.argv) > 1:
        preview(sys.argv[1], h, d, ground, props)


def fences(ground):
    """Two-metre pieces round the garden: x, y, z, yaw, how much longer or shorter, rise."""
    w, e, n, s = GARDEN
    out = []
    for (x0, z0), (x1, z1) in (((w, n), (e, n)), ((e, n), (e, s)), ((e, s), (w, s)), ((w, s), (w, n))):
        L = math.hypot(x1 - x0, z1 - z0)
        dx, dz = (x1 - x0) / L, (z1 - z0) / L
        stops = [0, L]
        for gx, gz, half in GATES:
            if abs((gx - x0) * dz - (gz - z0) * dx) < .1:
                t = (gx - x0) * dx + (gz - z0) * dz
                stops += [t - half, t + half]
        stops.sort()
        for a, b in zip(stops[::2], stops[1::2]):
            k = max(1, round((b - a) / 2))
            for i in range(k):
                u = a + (b - a) * i / k
                v = a + (b - a) * (i + 1) / k
                y0, y1 = ground(x0 + dx * u, z0 + dz * u), ground(x0 + dx * v, z0 + dz * v)
                out.append([round(x0 + dx * u, 2), round(y0, 3), round(z0 + dz * u, 2), round(math.degrees(math.atan2(-dz, dx)), 1), round((v - u) / 2, 3), round(y1 - y0, 3)])
    return out


def preview(path, h, d, ground, props):
    n = 2
    H = np.asarray(Image.fromarray(h.astype(np.float32)).resize((ground.shape[1], ground.shape[0]), Image.BICUBIC))
    gz, gx = np.gradient(H, CELL / n)
    light = np.clip(.75 + .45 * (-gx * .7 - gz * .6), .3, 1.3)[..., None]
    c = np.array([176, 160, 128.]) * np.ones(H.shape + (3,))
    c = c * (1 - ground[..., 1:2]) + np.array([150, 186, 96.]) * ground[..., 1:2]
    c = c * (1 - .5 * ground[..., 2:3]) + np.array([90, 110, 70.]) * .5 * ground[..., 2:3]
    c = c * (1 - ground[..., :1]) + np.array([222, 196, 150.]) * ground[..., :1]
    c = c + ground[..., 3:4] * np.array([30, -8, 14.]) * .5
    c = c * light
    w = (H < 0)[..., None]
    c = np.where(w, np.array([70, 150, 170.]) * np.clip(1 + H[..., None] * .12, .5, 1), c)
    for k in range(1, 10):
        c = np.where((np.abs(H - k * 2) < .06)[..., None], c * .82, c)
    im = Image.fromarray(np.clip(c, 0, 255).astype("uint8"))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    col = {"oak": "#4c8a3a", "maple": "#c4562c", "birch": "#e2bf3c", "pine": "#2f5f4c", "willow": "#9fc35a", "pear": "#f2e6e6", "cherry": "#f2b6c6", "bush": "#6fa04a", "rock": "#8b8b96", "reed": "#c9b45a", "lily": "#7fd07f"}
    for k, l in props.items():
        if k in col:
            r = {"bush": 1.6, "rock": 1.6, "reed": .8, "lily": 1.2}.get(k, 5)
            for px, _, pz, _, s in l:
                u, v = (px - X0) / CELL * n, (pz - Z0) / CELL * n
                dr.ellipse([u - r * s, v - r * s, u + r * s, v + r * s], fill=col[k], outline="#2a2a2a" if r > 3 else None)
    p = lambda a, b: ((a - X0) / CELL * n, (b - Z0) / CELL * n)
    dr.line([p(a, b) for a, b, _ in BROOK], fill="#5fb6d0", width=9)
    for name, (bx, bz, yaw, rects) in {**BUILDINGS, **HAMLET}.items():
        a = math.radians(yaw)
        for l, r, b, f in rects:
            q = [p(bx + u * math.cos(a) + v * math.sin(a), bz - u * math.sin(a) + v * math.cos(a)) for u, v in ((l, b), (r, b), (r, f), (l, f))]
            dr.polygon(q, outline="#7a2f20", width=3)
        dr.text(p(bx, bz), name, fill="#401010")
    im.save(path)


if __name__ == "__main__":
    main()
