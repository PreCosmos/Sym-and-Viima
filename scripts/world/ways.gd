class_name Ways
## Finds a walk from here to there: around houses, over the bridge, on the road
## where there is one. A grid of half metres, made once when the game starts.

const STEP := 0.5

static var _grid: AStarGrid2D
static var _from := Vector2.ZERO


static func ready() -> void:
	if _grid:
		return
	Village.survey()
	_from = Vector2(Land.x0 + 4.0, Land.z0 + 4.0)
	var nx := int(((Land.nx - 1) * Land.cell - 8.0) / STEP)
	var nz := int(((Land.nz - 1) * Land.cell - 8.0) / STEP)
	_grid = AStarGrid2D.new()
	_grid.region = Rect2i(0, 0, nx, nz)
	_grid.cell_size = Vector2(STEP, STEP)
	_grid.offset = _from
	_grid.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	_grid.default_compute_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_grid.default_estimate_heuristic = AStarGrid2D.HEURISTIC_OCTILE
	_grid.update()
	var hs := Land.heights
	var n := Land.nx
	var off_i := int(round(4.0 / Land.cell))
	for j in nz:
		for i in nx:
			var k := (j + off_i) * n + i + off_i
			var h := hs[k]
			var c := Vector2i(i, j)
			if h < -0.12:
				_grid.set_point_solid(c)
				continue
			var slope := maxf(absf(hs[k + 1] - hs[k - 1]), absf(hs[k + n] - hs[k - n]))
			if slope > 1.0:
				_grid.set_point_solid(c)
			else:
				_grid.set_point_weight_scale(c, 1.9 + slope * 3.0)
	for j in range(0, nz):
		for i in range(0, nx):
			var g := Land.cover(_from.x + i * STEP, _from.y + j * STEP)
			if g.r > 0.42 and not _grid.is_point_solid(Vector2i(i, j)):
				_grid.set_point_weight_scale(Vector2i(i, j), 1.0)
	for id: String in Land.data.buildings:
		var b: Array = Land.data.buildings[id]
		_block(Village.about(Village.model_of(id)).solid, Transform3D(Basis(Vector3.UP, deg_to_rad(b[3])), Vector3(b[0], 0, b[2])))
	for f: Array in Land.data.things.fence:
		var b := Basis(Vector3.UP, deg_to_rad(f[3]))
		_block([[f[4], 0.0, f[4], 0.08, 1.0, 0.0]], Transform3D(b, Vector3(f[0], 0, f[2])))
	for kind: String in ["lamp_post", "signpost"]:
		for b: Array in Land.data.things[kind]:
			_grid.set_point_solid(_cell(Vector3(b[0], 0, b[2])))
	for kind: String in Land.data.props:
		var r: float = Valley.KINDS[kind][4]
		if r <= 0.0:
			continue
		for p: Array in Land.data.props[kind]:
			var reach: float = r * p[4] + 0.18
			var c := _cell(Vector3(p[0], 0, p[2]))
			var m := ceili(reach / STEP)
			for dj in range(-m, m + 1):
				for di in range(-m, m + 1):
					if Vector2(di, dj).length() * STEP <= reach:
						_solid(c + Vector2i(di, dj))
	for d: Array in Land.decks:                       # the bridge is a way through the water
		var out: Transform3D = (d[0] as Transform3D).affine_inverse()
		var x: float = -d[1] - 0.6
		while x <= d[1] + 0.6:
			for z: float in [-0.35, 0.0, 0.35]:
				var c := _cell(out * Vector3(x, 0, z))
				_grid.set_point_solid(c, false)
				_grid.set_point_weight_scale(c, 1.0)
			x += 0.2


static func _solid(c: Vector2i) -> void:
	if _grid.is_in_boundsv(c):
		_grid.set_point_solid(c)


static func _block(boxes: Array, frame: Transform3D) -> void:
	for s: Array in boxes:
		var f := frame * Transform3D(Basis(Vector3.UP, deg_to_rad(s[5])), Vector3(s[0], 0, s[1]))
		var back := f.affine_inverse()
		var reach: float = Vector2(s[2], s[3]).length() + 0.5
		var c := _cell(f.origin)
		var m := ceili(reach / STEP)
		for dj in range(-m, m + 1):
			for di in range(-m, m + 1):
				var q := back * _place(c + Vector2i(di, dj))
				if absf(q.x) < s[2] + 0.26 and absf(q.z) < s[3] + 0.26:
					_solid(c + Vector2i(di, dj))


static func _cell(p: Vector3) -> Vector2i:
	return Vector2i(roundi((p.x - _from.x) / STEP), roundi((p.z - _from.y) / STEP))


static func _place(c: Vector2i) -> Vector3:
	return Vector3(_from.x + c.x * STEP, 0, _from.y + c.y * STEP)


static func _free_near(c: Vector2i) -> Vector2i:
	if _grid.is_in_boundsv(c) and not _grid.is_point_solid(c):
		return c
	for r in range(1, 9):
		var best := c
		var least := INF
		for dj in range(-r, r + 1):
			for di in range(-r, r + 1):
				if maxi(absi(di), absi(dj)) != r:
					continue
				var q := c + Vector2i(di, dj)
				if _grid.is_in_boundsv(q) and not _grid.is_point_solid(q) and Vector2(di, dj).length() < least:
					least = Vector2(di, dj).length()
					best = q
		if least < INF:
			return best
	return c


static func is_open(p: Vector3) -> bool:
	ready()
	var c := _cell(p)
	return _grid.is_in_boundsv(c) and not _grid.is_point_solid(c)


## The corners of a walk from a to b. Always ends exactly at b.
static func walk(a: Vector3, b: Vector3) -> PackedVector3Array:
	ready()
	var out := PackedVector3Array()
	if Vector2(a.x - b.x, a.z - b.z).length() < 1.2:
		out.append(b)
		return out
	var ids := _grid.get_id_path(_free_near(_cell(a)), _free_near(_cell(b)), true)
	var pts: Array[Vector3] = []
	for c in ids:
		pts.append(_place(c))
	# Cut corners wherever the straight line is free, so that nobody walks like a chess piece.
	var i := 0
	while i < pts.size() - 1:
		var j := mini(i + 14, pts.size() - 1)
		while j > i + 1 and not _clear(pts[i], pts[j]):
			j -= 1
		i = j
		out.append(pts[i])
	if out.is_empty() or out[-1].distance_to(b) > 0.05:
		if not out.is_empty() and out[-1].distance_to(Vector3(b.x, 0, b.z)) < 0.7:
			out[-1] = b
		else:
			out.append(b)
	return out


static func _clear(a: Vector3, b: Vector3) -> bool:
	var n := ceili(a.distance_to(b) / 0.24)
	var cost_a := _grid.get_point_weight_scale(_cell(a))
	for k in range(1, n):
		var c := _cell(a.lerp(b, float(k) / n))
		if _grid.is_point_solid(c) or _grid.get_point_weight_scale(c) > cost_a + 0.8:
			return false
	return true
