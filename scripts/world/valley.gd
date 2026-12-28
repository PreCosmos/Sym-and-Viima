class_name Valley
extends Node3D
## Builds everything that grows, stands or flows in the valley. The land itself is
## data (see land.gd); this turns it into meshes, once, when the game starts.

const TILE := 16.0
const CHUNK := 32.0
const GRASS_TILE := 8.0
const LAYER_WORLD := 1
const LAYER_GRASS := 2          # not drawn in the lake's mirror
const LAYER_BODIES := 4         # people and animals: what is thrown on the ground doesn't land on them

## kind: [models, distance where the simple model takes over (0 = none), last distance, casts shadows, trunk radius]
const KINDS := {
	"oak": [["oak_a", "oak_b"], 44.0, 0.0, true, 0.42], "maple": [["maple_a", "maple_b"], 44.0, 0.0, true, 0.34],
	"birch": [["birch_a", "birch_b"], 44.0, 0.0, true, 0.22], "pine": [["pine_a", "pine_b"], 44.0, 0.0, true, 0.28],
	"willow": [["willow_a"], 50.0, 0.0, true, 0.45], "pear": [["pear_a"], 44.0, 0.0, true, 0.24], "cherry": [["cherry_a", "cherry_b"], 44.0, 0.0, true, 0.27],
	"bush": [["bush_a", "bush_b"], 26.0, 95.0, true, 0.55], "fern": [["fern_a"], 20.0, 55.0, false, 0.0],
	"rock": [["rock_a", "rock_b", "rock_c", "rock_d"], 0.0, 130.0, true, 0.62], "reed": [["reed_a", "reed_b"], 0.0, 85.0, false, 0.0],
	"lily": [["lily_a", "lily_b"], 0.0, 90.0, false, 0.0], "log": [["log_a"], 0.0, 80.0, true, 0.0], "stump": [["stump_a"], 0.0, 80.0, true, 0.38],
}

var grass_amount := 1.0
var detail := 1.0               # how far away things keep their full shape
var _meshes := {}
var _blooms := {}               # a flower: the node with all its patches, and the weeks it is there


func _ready() -> void:
	Land.ready()
	_shader_maps()
	_terrain()
	_props()
	_grass()
	_brook()


static func _shader_maps() -> void:
	var img := Image.create_from_data(Land.nx, Land.nz, false, Image.FORMAT_RF, Land.heights.to_byte_array())
	RenderingServer.global_shader_parameter_set("valley_height", ImageTexture.create_from_image(img))
	Soil.ready()


## A model from assets/models/nature, as a bare mesh.
func mesh(id: String) -> Mesh:
	if not _meshes.has(id):
		var scene: Node = (load("res://assets/models/nature/%s.glb" % id) as PackedScene).instantiate()
		_meshes[id] = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		scene.free()
	return _meshes[id]


func _span(px: float, pz: float, size: float) -> Vector2:
	var lo := INF
	var hi := -INF
	var step := 2.0
	var a := 0.0
	while a <= size:
		var b := 0.0
		while b <= size:
			var h := Land.height(px + a, pz + b)
			lo = minf(lo, h)
			hi = maxf(hi, h)
			b += step
		a += step
	return Vector2(lo - 0.8, hi + 0.8)


func _terrain() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(TILE, TILE)
	plane.subdivide_width = int(TILE / Land.cell) - 1
	plane.subdivide_depth = plane.subdivide_width
	var mat: Material = load("res://materials/ground.tres")
	var w := (Land.nx - 1) * Land.cell
	var d := (Land.nz - 1) * Land.cell
	for j in int(d / TILE):
		for i in int(w / TILE):
			var p := Vector3(Land.x0 + (i + 0.5) * TILE, 0, Land.z0 + (j + 0.5) * TILE)
			var m := MeshInstance3D.new()
			m.mesh = plane
			m.material_override = mat
			m.position = p
			var s := _span(p.x - TILE / 2, p.z - TILE / 2, TILE)
			m.custom_aabb = AABB(Vector3(-TILE / 2, s.x, -TILE / 2), Vector3(TILE, s.y - s.x, TILE))
			m.layers = LAYER_WORLD
			add_child(m)
	var body := StaticBody3D.new()
	body.name = "Ground"
	var shape := HeightMapShape3D.new()
	shape.map_width = Land.nx
	shape.map_depth = Land.nz
	var scaled := Land.heights.duplicate()
	for i in scaled.size():
		scaled[i] = scaled[i] / Land.cell
	shape.map_data = scaled
	var col := CollisionShape3D.new()
	col.shape = shape
	col.scale = Vector3.ONE * Land.cell
	col.position = Vector3(Land.x0 + w / 2, 0, Land.z0 + d / 2)
	body.add_child(col)
	add_child(body)


func _props() -> void:
	var trunks := StaticBody3D.new()
	trunks.name = "Trunks"
	add_child(trunks)
	var rnd := RandomNumberGenerator.new()
	for kind: String in Land.data.props:
		var k: Array = KINDS[kind]
		var piles := {}
		for p: Array in Land.data.props[kind]:
			rnd.seed = hash(p)
			var id: String = k[0][rnd.randi() % k[0].size()]
			var at := Vector3(p[0], p[1], p[2])
			var chunk := Vector2i(floori(at.x / CHUNK), floori(at.z / CHUNK))
			var size: float = p[4]
			var b := Basis(Vector3.UP, p[3])
			if kind in ["bush", "fern", "rock", "log"]:            # low things lean with the hill
				b = Basis(Quaternion(Vector3.UP, Vector3.UP.lerp(Land.normal(at.x, at.z), 0.8).normalized())) * b
			if kind == "rock":
				at.y -= 0.12 * size
			b = b.scaled(Vector3.ONE * size)
			var key := [id, chunk]
			if not piles.has(key):
				piles[key] = []
			piles[key].append(Transform3D(b, at))
			if k[4] > 0.0 and (kind != "bush" or size > 0.85):
				_trunk(trunks, at, k[4] * size, 3.0 if kind != "rock" else 1.1 * size)
		for key: Array in piles:
			var turn: float = k[1] * detail
			_pile(key[0], key[1], piles[key], 0.0, turn if turn > 0.0 else k[2], k[3], kind)
			if turn > 0.0:
				_pile(key[0] + "_far", key[1], piles[key], turn, k[2], k[3], kind)


func _pile(id: String, chunk: Vector2i, list: Array, from: float, to: float, shadows: bool, kind: String) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh(id)
	mm.instance_count = list.size()
	var origin := Vector3((chunk.x + 0.5) * CHUNK, 0, (chunk.y + 0.5) * CHUNK)
	for i in list.size():
		var t: Transform3D = list[i]
		t.origin -= origin
		mm.set_instance_transform(i, t)
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.position = origin
	node.visibility_range_begin = from
	node.visibility_range_end = to
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.layers = LAYER_GRASS if kind in ["fern", "lily", "log", "stump"] else LAYER_WORLD
	add_child(node)


func _trunk(body: StaticBody3D, at: Vector3, radius: float, tall: float) -> void:
	var shape := CylinderShape3D.new()
	shape.radius = radius
	shape.height = tall
	var col := CollisionShape3D.new()
	col.shape = shape
	col.position = at + Vector3.UP * (tall * 0.5 - 0.2)
	body.add_child(col)


## A patch of random tufts that every tile shares. The shader decides, tuft by
## tuft, whether anything grows there.
func _pattern(id: String, size: float, per_metre: float, sd: int) -> MultiMesh:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = sd
	var side := maxi(1, int(round(size * sqrt(per_metre))))
	var step := size / side
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh(id)
	mm.instance_count = side * side
	for i in side * side:
		var p := Vector3((i % side + rnd.randf_range(0.05, 0.95)) * step, 0, (i / side + rnd.randf_range(0.05, 0.95)) * step)
		mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, rnd.randf() * TAU).scaled(Vector3.ONE * rnd.randf_range(0.85, 1.15)), p))
	return mm


func _grass() -> void:
	if grass_amount <= 0.0:
		return
	var near := _pattern("grass_near", GRASS_TILE, 11.0 * grass_amount, 1)
	var mid := _pattern("grass_mid", GRASS_TILE, 5.5 * grass_amount, 2)
	var far := _pattern("grass_far", GRASS_TILE * 2, 2.2 * grass_amount, 3)
	var blooms := {}
	for id: String in ["daisy", "poppy", "bell", "butter", "aster", "snowdrop"]:
		blooms[id] = _pattern(id, GRASS_TILE, 2.6 * lerpf(0.5, 1.0, grass_amount), hash(id))
		var bed := Node3D.new()
		bed.name = id.capitalize()
		add_child(bed)
		_blooms[id] = [bed, (load("res://materials/flower_%s.tres" % id) as ShaderMaterial).get_shader_parameter("weeks")]
	var w := (Land.nx - 1) * Land.cell
	var d := (Land.nz - 1) * Land.cell
	for j in int(d / GRASS_TILE):
		for i in int(w / GRASS_TILE):
			var p := Vector3(Land.x0 + i * GRASS_TILE, 0, Land.z0 + j * GRASS_TILE)
			var green := _richness(p, GRASS_TILE)
			var s := _span(p.x, p.z, GRASS_TILE)
			if green.x > 0.0:
				_patch(near, "grass_near", p, GRASS_TILE, s, 0.0, 28.0)
				_patch(mid, "grass_mid", p, GRASS_TILE, s, 24.0, 64.0)
			if green.y > 0.0:
				for id: String in blooms:
					_patch(blooms[id], "flower_" + id, p, GRASS_TILE, s, 0.0, 46.0, _blooms[id][0])
			if i % 2 == 0 and j % 2 == 0 and _richness(p, GRASS_TILE * 2).x > 0.0:
				_patch(far, "grass_far", p, GRASS_TILE * 2, _span(p.x, p.z, GRASS_TILE * 2), 56.0, 150.0)


func _richness(p: Vector3, size: float) -> Vector2:
	var best := Vector2.ZERO
	var a := 0.5
	while a < size:
		var b := 0.5
		while b < size:
			var c := Land.cover(p.x + a, p.z + b)
			best = best.max(Vector2(c.g - 0.2, c.a - 0.05))
			b += 1.0
		a += 1.0
	return best


## Flowers that are not due are not drawn at all. The shader does the rest, flower by flower.
func bloom(season: float) -> void:
	for id: String in _blooms:
		var w: Vector4 = _blooms[id][1]
		var due := false
		for when: float in [season, season + 4.0]:
			due = due or when > w.x - 0.16 and when < w.w + 0.16
		(_blooms[id][0] as Node3D).visible = due


func _patch(mm: MultiMesh, mat: String, p: Vector3, size: float, span: Vector2, from: float, to: float, bed: Node3D = self) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.material_override = load("res://materials/%s.tres" % mat)
	node.position = p
	node.custom_aabb = AABB(Vector3(0, span.x, 0), Vector3(size, span.y - span.x + 0.6, size))
	node.visibility_range_begin = maxf(0.0, from - size * 0.75)
	node.visibility_range_end = to + size * 0.75
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.layers = LAYER_GRASS
	bed.add_child(node)


func _brook() -> void:
	var pts: Array = Land.data.stream
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	var across := 7
	for i in pts.size():
		var p := Vector3(pts[i][0], pts[i][2], pts[i][1])
		var a: Array = pts[maxi(0, i - 1)]
		var b: Array = pts[mini(pts.size() - 1, i + 1)]
		var dir := Vector3(b[0] - a[0], b[2] - a[2], b[1] - a[1])
		var flat := Vector2(dir.x, dir.z).length()
		var steep := clampf(-dir.y / maxf(flat, 0.01) * 1.1, 0.0, 1.0)
		var side := Vector3(-dir.z, 0, dir.x).normalized()
		var n := side.cross(dir).normalized()
		if n.y < 0.0:
			n = -n
		var half := 1.55 + 0.35 * sin(i * 0.7)
		if i > 0:
			along += p.distance_to(Vector3(a[0], a[2], a[1]))
		for k in across:
			var t := float(k) / (across - 1)
			st.set_uv(Vector2(t, along))
			st.set_color(Color(steep, 0, 0))
			st.set_normal(n)
			st.add_vertex(p + side * (t * 2.0 - 1.0) * half + Vector3.UP * (0.04 - 0.05 * pow(absf(t * 2.0 - 1.0), 2.0)))
	for i in pts.size() - 1:
		for k in across - 1:
			var q := i * across + k
			for v: int in [q, q + 1, q + across, q + 1, q + across + 1, q + across]:
				st.add_index(v)
	var m := MeshInstance3D.new()
	m.name = "Brook"
	m.mesh = st.commit()
	m.material_override = load("res://materials/stream.tres")
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(m)
