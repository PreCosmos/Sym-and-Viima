class_name Cave
extends Node3D
## The deep cave: one dark room far below everything else. On the day it matters,
## Sym turns crystals until a light that comes in from outside reaches the end.

const DEEP := Vector3(0, -120, 0)
## Where the crystals stand, and which way (in eighths of a turn) each one has to point.
const STONES := [Vector3(0, 0, 3.2), Vector3(-4.0, 0, -0.8), Vector3(0, 0, -4.8), Vector3(4.0, 0, -0.8), Vector3(4.0, 0, 3.6)]
const DOOR := Vector3(0, 0, 7.2)
const MOSS := Vector3(6.6, 0, 4.4)           ## the last corner, where the lamp moss grows
const WALL := Vector3(9.6, 1.75, 0.7)        ## where somebody wrote, long ago

var world: World
var inside := false
var solved := false
var reached := 0
var hands_free := false
var _room: Node3D
var _crystals: Array = []                # [node, eighths]
var _beams: Array[MeshInstance3D] = []
var _lamp: OmniLight3D
var _glows: Array[OmniLight3D] = []
var _finds: Array = []
var _green: OmniLight3D
var _old: OmniLight3D                    # on the old letters
var _way_out: OmniLight3D                # daylight at the door
var _caps: ShaderMaterial                # the small lamps on the moss
var _awake := 0.0


func _ready() -> void:
	name = "Cave"


func _build() -> void:
	if _room:
		return
	_room = Node3D.new()
	add_child(_room)
	_room.position = DEEP
	var m: Node3D = (load("res://assets/models/village/cave.glb") as PackedScene).instantiate()
	_room.add_child(m)
	var body := StaticBody3D.new()
	_room.add_child(body)
	var floor_ := BoxShape3D.new()
	floor_.size = Vector3(40, 1, 40)
	var fc := CollisionShape3D.new()
	fc.shape = floor_
	fc.position.y = -0.5
	body.add_child(fc)
	for s: Array in Village.about("cave").solid:
		var box := BoxShape3D.new()
		box.size = Vector3(s[2] * 2.0, 5.0, s[3] * 2.0)
		var c := CollisionShape3D.new()
		c.shape = box
		c.position = Vector3(s[0], 2.0, s[1])
		c.rotation.y = deg_to_rad(s[5])
		body.add_child(c)
	for i in STONES.size():
		var at: Vector3 = STONES[i]
		var holder := Node3D.new()
		holder.position = at
		_room.add_child(holder)
		var foot := MeshInstance3D.new()
		foot.mesh = _nature("rock_b")
		foot.scale = Vector3(0.42, 0.62, 0.42)
		holder.add_child(foot)
		var spin := Node3D.new()
		spin.position.y = 0.92
		holder.add_child(spin)
		var c := Items.thing("crystal")
		c.scale = Vector3.ONE * 3.4
		c.rotation.x = 0.5
		spin.add_child(c)
		var l := OmniLight3D.new()
		l.light_color = Color("9fd8ff")
		l.omni_range = 4.2
		l.light_energy = 0.16
		l.light_specular = 0.0
		spin.add_child(l)
		_glows.append(l)
		_crystals.append([spin, (i * 3 + 1) % 8])
		spin.rotation.y = _crystals[i][1] * PI / 4.0
		var col := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = 0.42
		cyl.height = 2.0
		col.shape = cyl
		col.position = at + Vector3.UP
		body.add_child(col)
		var b := MeshInstance3D.new()
		var tube := CylinderMesh.new()
		tube.top_radius = 0.10
		tube.bottom_radius = 0.10
		tube.height = 1.0
		tube.radial_segments = 20
		tube.cap_top = false
		tube.cap_bottom = false
		var mat := ShaderMaterial.new()
		mat.shader = load("res://shaders/beam.gdshader")
		tube.material = mat
		b.mesh = tube
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		b.visible = false
		_room.add_child(b)
		_beams.append(b)
	_scratch_wall()
	_grow_moss()
	_lamp = OmniLight3D.new()
	_lamp.light_color = Color("ffdcb0")
	_lamp.omni_range = 5.0
	_lamp.light_energy = 0.55
	_lamp.light_specular = 0.0
	_room.add_child(_lamp)


## It hardly shines at all until some light comes by. Then it remembers how.
func _grow_moss() -> void:
	var m: Node3D = (load("res://assets/models/village/lamp_moss.glb") as PackedScene).instantiate()
	_room.add_child(m)
	_caps = (load("res://materials/glow.tres") as ShaderMaterial).duplicate()
	_caps.set_shader_parameter("tint", Color(0.55, 1.0, 0.62))
	for mesh: MeshInstance3D in m.find_children("*", "MeshInstance3D", true, false):
		for i in mesh.mesh.get_surface_count():
			var mat := mesh.get_active_material(i)
			if mat and mat.resource_path.ends_with("glow.tres"):
				mesh.set_surface_override_material(i, _caps)
	_green = OmniLight3D.new()
	_green.light_color = Color("9cf5a4")
	_green.omni_range = 5.2
	_green.omni_attenuation = 0.8
	_green.light_specular = 0.0
	_green.position = MOSS + Vector3(-0.9, 1.0, -0.6)
	_room.add_child(_green)
	_shine_moss(1.0 if Game.flag("has_moss") else 0.0)


func _shine_moss(k: float) -> void:
	_awake = k
	_caps.set_shader_parameter("glow", lerpf(0.5, 3.2, k))
	_green.light_energy = lerpf(0.08, 0.72, k)
	if _old:
		_old.light_energy = lerpf(0.05, 0.75, k)


func _scratch_wall() -> void:
	var d := Decal.new()
	d.texture_albedo = load("res://assets/textures/old_alphabet.png")
	d.texture_emission = d.texture_albedo
	d.emission_energy = 0.18
	d.size = Vector3(3.6, 2.6, 2.4)
	d.cull_mask = Valley.LAYER_WORLD
	d.upper_fade = 0.01
	d.lower_fade = 0.01
	_room.add_child(d)
	var out := Vector3(WALL.x, 0, WALL.z).normalized()                  # it is thrown at the wall from the middle of the room
	var right := out.cross(Vector3.UP)
	d.basis = Basis(right, -out, -Vector3.UP)
	d.position = WALL
	_old = OmniLight3D.new()
	_old.light_color = Color("ffd9a0")
	_old.omni_range = 4.0
	_old.light_specular = 0.0
	_old.position = WALL - out * 2.2 + Vector3(0, 0.5, -0.9)
	_room.add_child(_old)
	_way_out = OmniLight3D.new()
	_way_out.light_color = Color("cfe4ff")
	_way_out.omni_range = 5.0
	_way_out.light_specular = 0.0
	_way_out.position = DOOR + Vector3(0, 1.3, 1.2)
	_room.add_child(_way_out)


static func _nature(id: String) -> Mesh:
	var scene: Node = (load("res://assets/models/nature/%s.glb" % id) as PackedScene).instantiate()
	var m := (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	scene.free()
	return m


func enter() -> void:
	_build()
	world.player.free = false
	Sound.play("step_stone")
	await world.drop_veil(0.6)
	inside = true
	world.player.global_position = DEEP + DOOR + Vector3(0, 0.05, -0.7)
	world.player.actor.rotation.y = PI
	world.player.velocity = Vector3.ZERO
	world.player.actor.settle.call_deferred()
	world.cam.follow(world.player, true)
	world.cam.distance = 4.2
	_lay_out()
	await world.lift_veil(0.8)
	world.player.free = true


func leave() -> void:
	world.player.free = false
	await world.drop_veil(0.6)
	inside = false
	var p := Village.mark("cave_mouth/front")
	world.player.appear(p, Village.yaw("cave_mouth/front") + PI)
	world.cam.follow(world.player, true)
	world.cam.distance = 5.6
	await world.lift_veil(0.8)
	world.player.free = true


## A few crystals and lumps of copper every day, for whoever dares.
func _lay_out() -> void:
	for f: Dictionary in _finds:
		if is_instance_valid(f.node):
			f.node.queue_free()
	_finds.clear()
	var r: RandomNumberGenerator = Game.random_for_today("cave")
	for i in 7:
		var a := r.randf() * TAU
		var p := Vector3(cos(a) * r.randf_range(4.5, 7.8), 0, sin(a) * r.randf_range(3.0, 5.6))
		var id: String = ["crystal", "copper", "stone"][r.randi() % 3]
		var key := "cave:%d" % i
		if Game.picked.get(key, 0) == Game.day or p.distance_to(DOOR) < 1.6:
			continue
		var m := MeshInstance3D.new()
		m.mesh = Items.mesh(id)
		m.position = p + Vector3(0, 0.12, 0)
		m.rotation.y = a * 3.0
		_room.add_child(m)
		_finds.append({"id": id, "at": DEEP + p, "key": key, "node": m})


## What one can do in here, for helper.gd.
func spots() -> Array:
	if not inside:
		return []
	var out := [[DEEP + DOOR, 1.5, func() -> Dictionary: return {"words": "Go out into the light", "do": leave} if not world.telling else {}]]
	for f: Dictionary in _finds:
		if is_instance_valid(f.node) and f.node.visible:
			out.append([f.at, 1.3, func() -> Dictionary: return {"words": "Pick up " + Items.some(f.id), "do": _take.bind(f)}])
	for i in _crystals.size():
		out.append([DEEP + STONES[i], 1.6, func() -> Dictionary: return {"words": "Turn the crystal", "do": turn.bind(i)}])
	return out


func _take(f: Dictionary) -> void:
	world.player.work("pick", "", 0.42, func() -> void:
		if Game.give(f.id):
			Game.picked[f.key] = Game.day
			f.node.visible = false
			Sound.play("pick"), 1.6)


func turn(i: int) -> void:
	_crystals[i][1] = (int(_crystals[i][1]) + 1) % 8
	Sound.play("crystal", -4.0, 1.0 + i * 0.08)
	var n: Node3D = _crystals[i][0]
	var t := n.create_tween().set_trans(Tween.TRANS_SINE)
	t.tween_property(n, "rotation:y", n.rotation.y + PI / 4.0, 0.22)
	t.tween_callback(_relay)


static func _dir(eighth: int) -> Vector3:
	return Vector3(sin(eighth * PI / 4.0), 0, cos(eighth * PI / 4.0))


## Sends the light from stone to stone as far as it will go.
func _relay() -> void:
	for b in _beams:
		b.visible = false
	if not Game.flag("cave_light"):
		return
	var from: Vector3 = DOOR
	var to: Vector3 = STONES[0]
	var n := 0
	var before := reached
	reached = 0
	for i in STONES.size():
		_beam(_beams[i], from, to)
		_glows[i].light_energy = 0.62
		_glows[i].light_color = Color("ffe4b8")
		reached = i + 1
		n = i
		if i == STONES.size() - 1:
			break
		var d := _dir(_crystals[i][1])
		var want: Vector3 = (STONES[i + 1] - STONES[i]).normalized()
		from = STONES[i]
		if d.dot(want) > 0.98:
			to = STONES[i + 1]
		else:
			var far := 1.0                 # it goes on until there is a wall
			while far < 14.0 and Vector2((from + d * far).x / 8.6, (from + d * far).z / 6.5).length() < 1.0:
				far += 0.25
			if i + 1 < _beams.size():
				_beam(_beams[i + 1], from, from + d * far)
			break
	for i in range(n + 1, STONES.size()):
		_glows[i].light_energy = 0.16
		_glows[i].light_color = Color("9fd8ff")
	if reached > before:
		Sound.play("bell", -3.0, 0.8 + reached * 0.12)
	if reached == STONES.size() and not solved:
		solved = true
		_done()


func _beam(b: MeshInstance3D, from: Vector3, to: Vector3) -> void:
	var a := from + Vector3.UP * 1.0
	var c := to + Vector3.UP * 1.0
	b.visible = true
	b.position = (a + c) * 0.5
	b.scale = Vector3(1, a.distance_to(c), 1)
	var d := (c - a).normalized()
	b.basis = Basis(Quaternion(Vector3.UP, d)) * Basis.from_scale(Vector3(1, a.distance_to(c), 1))


signal lit

func _done() -> void:
	lit.emit()


## The day of the deep cave. Returns when the light has arrived.
func play() -> void:
	_build()
	solved = false
	Game.set_flag("cave_light")
	world.stage.end()
	world.telling = false
	world.hud.fade(true)
	await enter()
	_relay()
	world.awake = true
	world.hud.goal = "Turn the crystals. Take the light with you."
	if hands_free:
		for i in STONES.size() - 1:
			var want: Vector3 = (STONES[i + 1] - STONES[i]).normalized()
			while _dir(_crystals[i][1]).dot(want) < 0.98:
				_crystals[i][1] = (int(_crystals[i][1]) + 1) % 8
		_relay.call_deferred()
	if not solved:
		await lit
	create_tween().tween_method(_shine_moss, _awake, 1.0, 2.4).set_trans(Tween.TRANS_SINE)
	for i in 5:
		world.burst(DEEP + STONES[i] + Vector3.UP * 1.0, 40, 1.2)
	Sound.play("sparkle")
	world.hud.goal = ""
	world.telling = true
	world.player.free = false
	world.hud.fade(false, 0.2)
	await get_tree().create_timer(0.1 if hands_free else 1.6).timeout
	world.stage.begin({"body": [{"t": "do", "cmd": "camera", "rest": ""}]}, "")


func _process(_delta: float) -> void:
	if _room == null:
		return
	_room.visible = inside
	if not inside:
		return
	var sym := world.player.actor.global_position
	_lamp.global_position = sym + Vector3(0, 1.7, 0) + world.player.actor.global_basis.z * 0.5
	if world.telling:                    # somebody is looking at his face
		var to := world.cam.global_position - sym
		to.y = 0.0
		_lamp.global_position = sym + Vector3(0, 1.85, 0) + to.normalized() * 1.0 + to.normalized().cross(Vector3.UP) * 0.5
	_way_out.light_energy = 0.9 if world.daylight.is_sun else 0.15
	_lamp.light_energy = (0.95 if Game.has_knack("hush") else 0.55) * (1.0 + 0.05 * sin(Time.get_ticks_msec() * 0.011))
