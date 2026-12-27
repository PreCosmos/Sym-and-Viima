class_name Shade
## Is somebody standing in the sun? People do not use the shadow map (it draws
## dirt on faces). Instead they ask here, and darken as a whole under a tree.

const GRID := 8.0
## Crown height above the ground, half width, half height, for a tree of size 1.
const CROWNS := {"oak": [5.2, 2.7, 2.3], "maple": [4.8, 2.2, 2.2], "birch": [5.4, 1.6, 2.6], "pine": [5.0, 1.6, 4.4], "willow": [4.0, 2.7, 1.9], "pear": [3.1, 1.6, 1.4]}

static var sun := Vector3(0.5, 0.7, -0.4)
static var strength := 1.0               ## 0 at night and under clouds: nobody is in the sun then
static var leaves := 1.0                 ## bare trees throw little shade
static var roofs: Array = []             ## [world to building, box], filled by Village
static var _trees := {}


static func _sow() -> void:
	Land.ready()
	for kind: String in CROWNS:
		for p: Array in Land.data.props.get(kind, []):
			var c: Array = CROWNS[kind]
			var s: float = p[4]
			var key := Vector2i(floori(p[0] / GRID), floori(p[2] / GRID))
			if not _trees.has(key):
				_trees[key] = []
			_trees[key].append([Vector3(p[0], p[1] + c[0] * s, p[2]), Vector3(c[1], c[2], c[1]) * s, kind == "pine"])


## 1 in full sun, 0 in full shade.
static func sunlight(p: Vector3) -> float:
	if _trees.is_empty():
		_sow()
	if strength <= 0.01:
		return 0.0
	for r: Array in roofs:
		var f: Transform3D = r[0]
		var q := f * p
		if absf(q.x) < 14.0 and absf(q.z) < 14.0 and (r[1] as AABB).intersects_ray(q, f.basis * sun) != null:
			return 0.0
	var dark := 0.0
	var reach := minf(26.0, 9.0 / maxf(sun.y, 0.12))
	var seen := {}
	var t := 0.0
	while t <= reach:
		var q := p + sun * t
		for i in range(-1, 2):
			for j in range(-1, 2):
				var key := Vector2i(floori(q.x / GRID) + i, floori(q.z / GRID) + j)
				if seen.has(key):
					continue
				seen[key] = true
				for tree: Array in _trees.get(key, []):
					var r: Vector3 = tree[1]
					var o: Vector3 = (p - tree[0]) / r
					var d := sun / r
					var a := d.dot(d)
					var b := o.dot(d)
					var near := o.length_squared() - b * b / a        # how close the ray passes to the middle
					if near < 1.0 and (b < 0.0 or o.length_squared() < 1.0):
						dark = maxf(dark, smoothstep(1.0, 0.55, near) * (1.0 if tree[2] else leaves))
		t += GRID * 0.75
	return (1.0 - dark) * strength
