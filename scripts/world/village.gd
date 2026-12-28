class_name Village
extends Node3D
## Puts every house where art/make_world.py decided it stands, and gives it walls
## nobody can walk through, lamps, a fire and smoke.
##
## Village.mark("home/door") is the place in front of the door, Village.yaw(...) the
## way somebody standing there looks. The places come from art/blender/village.py.

const DIR := "res://assets/models/village/"
const LAMP := Color("ffb866")
const FIRE := Color("ff8a3c")

static var _marks := {}

var daylight: Daylight
var _lamps: Array = []            # [light, how late this house lights up, brightness]
var _fires: Array[OmniLight3D] = []
var _last := -1.0
var _sails: Node3D                 # says no three times before it turns


## Reads the places without building anything, for tests and planning.
static func survey() -> void:
	if not _marks.is_empty():
		return
	Land.ready()
	for id: String in Land.data.buildings:
		var b: Array = Land.data.buildings[id]
		var frame := Transform3D(Basis(Vector3.UP, deg_to_rad(b[3])), Vector3(b[0], b[1], b[2]))
		_marks[id] = [frame.origin, deg_to_rad(b[3])]
		var info := about(model_of(id))
		for m: String in info.marks:
			var p: Array = info.marks[m]
			_marks[id + "/" + m] = [frame * Vector3(p[0], p[1], p[2]), deg_to_rad(b[3] + p[3])]
		if id == "bridge" and Land.decks.is_empty():
			Land.decks.append([frame.affine_inverse(), 3.1, 0.95, 0.52, frame.origin.y])


static func model_of(id: String) -> String:
	return id.trim_suffix("_2")


static func about(model: String) -> Dictionary:
	var path := DIR + model + ".json"
	return JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {"solid": [], "marks": {}, "roofs": []}


static func has_mark(id: String) -> bool:
	survey()
	return _marks.has(id)


static func mark(id: String) -> Vector3:
	survey()
	if not _marks.has(id):
		push_error("No such place: " + id)
		return Vector3.ZERO
	return _marks[id][0]


static func yaw(id: String) -> float:
	survey()
	return _marks[id][1] if _marks.has(id) else 0.0


func _ready() -> void:
	survey()
	Shade.roofs.clear()
	for id: String in Land.data.buildings:
		var b: Array = Land.data.buildings[id]
		_place(model_of(id), id, Vector3(b[0], b[1], b[2]), deg_to_rad(b[3]))
	for kind: String in ["lamp_post", "signpost"]:
		var n := 0
		for b: Array in Land.data.things[kind]:
			_place(kind, "%s_%d" % [kind, n], Vector3(b[0], b[1], b[2]), deg_to_rad(b[3]))
			n += 1
	_fence()
	_deck()


func _place(model: String, id: String, at: Vector3, turn: float) -> void:
	var node: Node3D = (load(DIR + model + ".glb") as PackedScene).instantiate()
	node.name = id
	node.position = at
	node.rotation.y = turn
	add_child(node)
	var late := fposmod(hash(id) * 0.6180339, 1.0) * 0.6
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter("late", late)
		if id.begins_with("elun"):
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var info := about(model)
	var frame := Transform3D(Basis(Vector3.UP, turn), at)
	if not info.solid.is_empty():
		var body := StaticBody3D.new()
		body.transform = frame
		for s: Array in info.solid:
			var box := BoxShape3D.new()
			box.size = Vector3(s[2] * 2.0, s[4] + 0.6, s[3] * 2.0)
			var col := CollisionShape3D.new()
			col.shape = box
			col.position = Vector3(s[0], s[4] * 0.5 - 0.3, s[1])
			col.rotation.y = deg_to_rad(s[5])
			body.add_child(col)
		add_child(body)
	_overhead(info.get("lids", []), frame)
	for r: Array in info.get("roofs", []):
		var f := frame * Transform3D(Basis(Vector3.UP, deg_to_rad(r[6])), Vector3(r[0], 0, r[1]))
		Shade.roofs.append([f.affine_inverse(), AABB(Vector3(-r[2], r[4], -r[3]), Vector3(r[2] * 2.0, r[5] - r[4], r[3] * 2.0))])
	for m: String in info.marks:
		var p: Array = info.marks[m]
		var here := frame * Vector3(p[0], p[1], p[2])
		if m.begins_with("light"):
			_lamps.append([_glow(here, LAMP, 6.5), late, 1.15])
		elif m == "fire":
			_fires.append(_glow(here, FIRE, 5.0))
		elif m == "sails":
			_sails = (load(DIR + "mill_sails.glb") as PackedScene).instantiate()
			_sails.transform = Transform3D(frame.basis, here)
			add_child(_sails)
		elif m == "smoke":
			var s := Puffs.smoke()
			s.position = here
			add_child(s)


## Roofs, porches and awnings. Nobody ever bumps into them except the camera.
func _overhead(lids: Array, frame: Transform3D) -> void:
	if lids.is_empty():
		return
	var body := StaticBody3D.new()
	body.transform = frame
	body.collision_layer = Cam.LIDS
	body.collision_mask = 0
	for q: Array in lids:
		var points := PackedVector3Array()
		for i in q.size() / 3:
			var p := Vector3(q[i * 3], q[i * 3 + 1], q[i * 3 + 2])
			points.append(p + Vector3.UP * 0.08)
			points.append(p + Vector3.DOWN * 0.20)
		var slab := ConvexPolygonShape3D.new()
		slab.points = points
		var col := CollisionShape3D.new()
		col.shape = slab
		body.add_child(col)
	add_child(body)


func _glow(at: Vector3, color: Color, reach: float) -> OmniLight3D:
	var l := OmniLight3D.new()
	l.position = at
	l.light_color = color
	l.omni_range = reach
	l.omni_attenuation = 1.1
	l.light_energy = 0.0
	l.light_specular = 0.0
	l.distance_fade_enabled = true
	l.distance_fade_begin = 45.0
	l.distance_fade_length = 15.0
	add_child(l)
	return l


func _fence() -> void:
	var scene: Node = (load(DIR + "fence.glb") as PackedScene).instantiate()
	var mesh: Mesh = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	scene.free()
	var list: Array = Land.data.things.fence
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = list.size()
	var body := StaticBody3D.new()
	for i in list.size():
		var f: Array = list[i]
		var b := Basis(Vector3.UP, deg_to_rad(f[3]))
		var along := b.x
		b.x = along * f[4] + Vector3.UP * (f[5] * 0.5)
		var at := Vector3(f[0], f[1], f[2])
		mm.set_instance_transform(i, Transform3D(b, at))
		var box := BoxShape3D.new()
		box.size = Vector3(f[4] * 2.0, 1.6, 0.16)
		var col := CollisionShape3D.new()
		col.shape = box
		col.position = at + along * f[4] + Vector3.UP * 0.5
		col.rotation.y = deg_to_rad(f[3])
		body.add_child(col)
	var node := MultiMeshInstance3D.new()
	node.name = "Fence"
	node.multimesh = mm
	add_child(node)
	add_child(body)


## The bridge is an arch, so its floor is a row of small slabs.
func _deck() -> void:
	for d: Array in Land.decks:
		var frame: Transform3D = (d[0] as Transform3D).affine_inverse()
		var body := StaticBody3D.new()
		body.transform = frame
		var n := 12
		for i in n:
			var x0: float = lerpf(-d[1], d[1], float(i) / n)
			var x1: float = lerpf(-d[1], d[1], float(i + 1) / n)
			var y0 := Land.arch(x0, d[1], d[3])
			var y1 := Land.arch(x1, d[1], d[3])
			var box := BoxShape3D.new()
			box.size = Vector3(Vector2(x1 - x0, y1 - y0).length() + 0.02, 0.2, d[2] * 2.0)
			var col := CollisionShape3D.new()
			col.shape = box
			col.position = Vector3((x0 + x1) * 0.5, (y0 + y1) * 0.5 - 0.07, 0)
			col.rotation.z = atan2(y1 - y0, x1 - x0)
			body.add_child(col)
		add_child(body)


func _process(delta: float) -> void:
	if _sails:
		_sails.rotate_object_local(Vector3.BACK, delta * (0.42 + 0.14 * sin(Time.get_ticks_msec() * 0.0004)))
	var on := daylight.lamps if daylight else 0.0
	if absf(on - _last) > 0.004:
		_last = on
		for l: Array in _lamps:
			var k := smoothstep(l[1], l[1] + 0.3, on)
			(l[0] as OmniLight3D).light_energy = k * l[2]
			(l[0] as OmniLight3D).visible = k > 0.01
	var t := Time.get_ticks_msec() * 0.001
	for i in _fires.size():
		_fires[i].light_energy = (0.55 + 0.9 * on) * (1.0 + 0.16 * sin(t * 9.0 + i * 2.0) + 0.10 * sin(t * 23.0 + i))
