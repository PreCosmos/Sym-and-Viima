class_name Wonders
extends Node
## What only happens in the last chapter: light that leaves the water and turns into
## somebody, a sky with offers in it, a lake without a shore, and a bridge.
##
## The stage calls these from the directions
##   [fireflies rise]  [fireflies around sym]  [comes true vima 5s]  [melt vima]
##   [heaven on|off]  [vision wheels|thrones|hills|handles|gone]  [skylight 2.5s]  [bridge maya sava | off]
##   [ray vima x,z | off]

const GOLD := Color(1.0, 0.76, 0.36)
const NIGHT := Color("1a2150")

var world: World
var lights: Fireflies
var _hidden: Array[Node3D] = []
var _visions := {}                       # name -> MeshInstance3D
var _bridge: MeshInstance3D
var _bridge_lamp: OmniLight3D
var _ray: MeshInstance3D
var heavenly := false


func play(cmd: String, w: PackedStringArray) -> void:
	match cmd:
		"fireflies":
			if w[0] == "rise":
				_rise()
			elif w[0] == "around" and lights:
				lights.around(world.stage._node(w[1]))
			elif w[0] == "off":
				_put_out()
		"comes": await _comes_true(world.stage._node(w[1]), _seconds(w, 5.0))
		"melt": _melt(world.stage._node(w[0]), w[0])
		"ray":
			if w[0] == "off":
				_no_ray()
			else:
				_throw(w[0], world.stage._where(w[1])[0])
		"heaven": heaven(w[0] == "on")
		"vision": _vision(w[0], _seconds(w, 0.0))
		"skylight": await _skylight(_seconds(w, 2.4))
		"bridge":
			if w[0] == "off":
				_no_bridge()
			elif w[0].is_valid_float():
				_dim_bridge(float(w[0]))
			else:
				await _build_bridge(w[0], w[1])


func _seconds(w: PackedStringArray, otherwise: float) -> float:
	var last := w[-1] if not w.is_empty() else ""
	return float(last.trim_suffix("s")) if last.ends_with("s") and last.trim_suffix("s").is_valid_float() else otherwise


## The scene is over: nothing of this stays.
func finish() -> void:
	_put_out()
	_no_bridge()
	_no_ray()
	for n: String in _visions:
		_visions[n].queue_free()
	_visions.clear()
	heaven(false)


# --- light that turns into somebody ------------------------------------------------------------

func _rise() -> void:
	_put_out()
	lights = Fireflies.new()
	world.add_child(lights)
	var at := world.lake.where() if world.lake.shining() > 0.0 else world.stage._light_at
	var r := world.lake._answer.z
	var on := world.lake.shining()
	lights.rise(at, maxf(r, 1.2))
	world.box.hide_light()
	if on > 0.0:                               # what goes up is no longer on the water
		world.create_tween().tween_method(func(k: float) -> void: world.lake.shine(at, k, r), on, 0.0, 2.6)
	Sound.play("sparkle", -4.0)


func _put_out() -> void:
	if is_instance_valid(lights):
		lights.queue_free()
	lights = null


## First her hands around the mirror. Then the rest of her, as the lights come home.
func _comes_true(n: Node3D, seconds: float) -> void:
	var a := n as Actor
	if a == null or not a.is_invi:
		return
	world.box.aside()
	a.visible = true
	a.presence = 1.0
	a.thin = false
	var from := a.global_position + Vector3.UP * 1.0
	if a._own_of == "mirror" and a._held.has("Grip_L"):
		from = (a._held["Grip_L"].get_child(0) as Node3D).global_position
	Sound.play("seen")
	if is_instance_valid(lights):
		lights.home(a, from, seconds)
	a.come_true(from, seconds)
	if a.who == "vima":
		Game.set_flag("vima_seen")
	await get_tree().create_timer(seconds, false).timeout


## It did not fall. It went off to be sunlight.
func _melt(n: Node3D, called: String) -> void:
	var a := n as Actor
	var was := n
	if a:
		if not a._held.has("Grip_L"):
			return
		was = a._held["Grip_L"].get_child(0) as Node3D
	if was == null:
		return
	var at := was.global_transform
	if a:
		was.get_parent().remove_child(was)
		a.hold(null, "Grip_L")
		a._own_of = "idle"
		world.add_child(was)
		was.global_transform = at
	else:
		world.stage._things.erase(called)
	var glow := StandardMaterial3D.new()
	glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	glow.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	glow.disable_fog = true
	glow.albedo_color = Color(1.9, 1.35, 0.6, 0.0)
	for m: MeshInstance3D in was.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter("awake", 1.0)
		m.material_overlay = glow
	Sound.play("sparkle", -2.0)
	var t := world.create_tween()
	t.tween_property(glow, "albedo_color:a", 1.0, 2.2).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(was, "global_position", at.origin + Vector3(0, 0.05, 0), 2.4).set_trans(Tween.TRANS_SINE)
	t.tween_callback(func() -> void:
		for m: MeshInstance3D in was.find_children("*", "MeshInstance3D", true, false):
			m.material_override = glow
			m.material_overlay = null
		world.burst(was.global_position, 120, 1.3)
		Sound.play("seen", -8.0))
	t.tween_property(glow, "albedo_color:a", 0.0, 1.1)
	t.parallel().tween_property(was, "scale", at.basis.get_scale() * 1.22, 1.1).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	t.tween_callback(was.queue_free)


# --- the place with nothing in it but sky ---------------------------------------------------------

func heaven(on: bool) -> void:
	if on == heavenly:
		return
	heavenly = on
	world.daylight.heavenly = on
	world.lake.endless(on)
	if on:
		var keep: Array[Node] = [world.lake, world.cam, world.daylight, world.player, world.vima]
		for id: String in world.stage._extra:
			keep.append(world.stage._extra[id])
		for c: Node in world.get_children():
			if c is Node3D and c.visible and not c in keep and not c is Actor:
				_hidden.append(c)
				c.visible = false
	else:
		for c in _hidden:
			if is_instance_valid(c):
				c.visible = true
		_hidden.clear()
		world.daylight.sky.set_shader_parameter("flash", -1.0)


## Pictures made of stars. Each draws itself; the next one, or [vision gone], puts it out.
func _vision(what: String, seconds: float) -> void:
	for n: String in _visions.keys():
		if n != "wheels" or what == "none":
			_let_go(n)
	if what in ["gone", "none"]:
		return
	var m := MeshInstance3D.new()
	var q := QuadMesh.new()
	var works := what == "wheels"
	q.size = Vector2(168, 168) if works else Vector2(56, 42)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/vision.gdshader")
	mat.set_shader_parameter("noise", load("res://assets/textures/noise.png"))
	mat.set_shader_parameter("wheels", works)
	mat.set_shader_parameter("strength", 0.42 if works else 1.0)
	if not works:
		mat.set_shader_parameter("drawing", load("res://assets/textures/visions/%s.png" % what))
	q.material = mat
	m.mesh = q
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.layers = Valley.LAYER_BODIES              # the lake shows it too, upside down
	world.add_child(m)
	m.position = Vector3(-15, 44, -112) if works else Vector3(-15, 20.5, -66)
	_visions[what] = m
	var s := seconds if seconds > 0.0 else (6.0 if works else 4.2)
	m.create_tween().tween_method(func(k: float) -> void: mat.set_shader_parameter("drawn", k), 0.0, 1.0, s)
	Sound.play("sparkle", -6.0)


func _let_go(n: String) -> void:
	var m: MeshInstance3D = _visions[n]
	_visions.erase(n)
	var mat := (m.mesh as QuadMesh).material as ShaderMaterial
	var t := m.create_tween()
	t.tween_method(func(k: float) -> void: mat.set_shader_parameter("gone", k), 0.0, 1.0, 1.7)
	t.tween_callback(m.queue_free)
	Sound.play("dark", -8.0)


## One flash, from one end of the sky to the other.
func _skylight(seconds: float) -> void:
	world.box.aside()
	Sound.play("bell", 0.0, 0.8)
	var t := world.create_tween()
	t.tween_method(func(k: float) -> void: world.daylight.sky.set_shader_parameter("flash", k), -0.25, 1.6, seconds)
	await t.finished
	world.daylight.sky.set_shader_parameter("flash", -1.0)


# --- a ray -------------------------------------------------------------------------------------------

## From the mirror in her hands down to where she wants the light to be.
func _throw(id: String, to: Vector3) -> void:
	_no_ray()
	var a := world.stage._node(id) as Actor
	if a == null:
		return
	await get_tree().process_frame              # she has only just taken it up
	await get_tree().process_frame
	var from := a.global_position + Vector3.UP * 1.05 + a.global_basis.z * 0.42
	if a._own_of == "mirror" and a._held.has("Grip_L"):
		from = (a._held["Grip_L"].get_child(0) as Node3D).global_position
	to.y = maxf(to.y, 0.04)
	var side := (to - from).cross(Vector3.UP).normalized()
	var up := side.cross((to - from).normalized()).normalized()
	var lines: Array = []
	var thick := PackedFloat32Array()
	for i in 7:
		var q := Vector2.from_angle(TAU * i / 6.0) * (0.0 if i == 6 else 1.0)
		var line: Array[Vector3] = []
		for j in 9:
			var k := j / 8.0
			line.append(from.lerp(to, k) + (side * q.x + up * q.y) * lerpf(0.045, 0.17, k))
		lines.append(line)
		thick.append(0.34 if i == 6 else 0.17)
	_ray = _threads(lines, thick)
	var mat := _ray.mesh.surface_get_material(0) as ShaderMaterial
	mat.set_shader_parameter("drawn", 1.06)
	mat.set_shader_parameter("calm", 1.0)
	_ray.create_tween().tween_method(func(k: float) -> void: mat.set_shader_parameter("strength", k), 0.0, 0.30, 0.7)


func _no_ray() -> void:
	if is_instance_valid(_ray):
		_ray.queue_free()
	_ray = null


# --- a bridge --------------------------------------------------------------------------------------

const THREADS := 13
const STEPS := 36

## From one pair of eyes to the other: what the one sees, and what the other hears.
func _build_bridge(a: String, b: String) -> void:
	_no_bridge()
	var st := world.stage
	var p := st.eyes_of(st._node(a)) + Vector3.DOWN * 0.06
	var q := st.eyes_of(st._node(b)) + Vector3.DOWN * 0.06
	var along := (q - p).normalized()
	p += along * 0.10
	q -= along * 0.10
	var side := along.cross(Vector3.UP).normalized()
	var high := 0.16 + p.distance_to(q) * 0.20
	var lines: Array = []
	var thicks := PackedFloat32Array()
	for i in THREADS:
		var k := float(i) / THREADS
		var turn := k * TAU * 2.0 + 0.4
		var wide := 0.0 if i == 0 else 0.055 + 0.085 * fmod(k * 5.3, 1.0)
		var thick := 0.085 if i == 0 else 0.026 + 0.028 * fmod(k * 3.7, 1.0)
		var line: Array[Vector3] = []
		for j in STEPS + 1:
			var t := float(j) / STEPS
			var arch := sin(t * PI)
			var c := p.lerp(q, t) + Vector3.UP * high * pow(arch, 0.85)
			line.append(c + (side * cos(turn + t * 5.0) + Vector3.UP * sin(turn + t * 5.0)) * wide * pow(arch, 0.7))
		lines.append(line)
		thicks.append(thick)
	_bridge = _threads(lines, thicks)
	var mat := _bridge.mesh.surface_get_material(0) as ShaderMaterial
	_bridge_lamp = OmniLight3D.new()
	_bridge_lamp.light_color = GOLD
	_bridge_lamp.omni_range = 3.4
	_bridge_lamp.omni_attenuation = 1.3
	_bridge_lamp.light_energy = 0.0
	world.add_child(_bridge_lamp)
	_bridge_lamp.global_position = (p + q) * 0.5 + Vector3.UP * high * 0.7
	Sound.play("seen", -6.0)
	world.burst(_bridge_lamp.global_position, 50, 0.6)
	var t := _bridge.create_tween()
	t.tween_method(func(k: float) -> void: mat.set_shader_parameter("drawn", k), 0.0, 1.06, 1.5).set_trans(Tween.TRANS_SINE)
	t.parallel().tween_property(_bridge_lamp, "light_energy", 0.55, 1.2)
	await t.finished


## Lines of light through the air. Every line has as many points as the others.
func _threads(lines: Array, thick: PackedFloat32Array) -> MeshInstance3D:
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var uv2s := PackedVector2Array()
	var idx := PackedInt32Array()
	for i in lines.size():
		var line: Array = lines[i]
		var last := line.size() - 1
		var first := verts.size()
		for j in line.size():
			var d := ((line[mini(j + 1, last)] as Vector3) - (line[maxi(j - 1, 0)] as Vector3)).normalized()
			for e in 2:
				verts.append(line[j])
				normals.append(d)
				uvs.append(Vector2(float(j) / last, e))
				uv2s.append(Vector2(float(i) / lines.size() + 0.01, thick[i]))
			if j < last:
				var o := first + j * 2
				idx.append_array([o, o + 1, o + 2, o + 1, o + 3, o + 2])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_TEX_UV2] = uv2s
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/bridge.gdshader")
	mat.set_shader_parameter("noise", load("res://assets/textures/noise.png"))
	mesh.surface_set_material(0, mat)
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.extra_cull_margin = 1.0
	m.layers = Valley.LAYER_BODIES
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	world.add_child(m)
	return m


## Somebody's face is right next to it: then it must not be brighter than the face.
func _dim_bridge(to: float) -> void:
	if is_instance_valid(_bridge):
		(_bridge.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("strength", to)


func _no_bridge() -> void:
	if is_instance_valid(_bridge):
		var b := _bridge
		var l := _bridge_lamp
		var mat := b.mesh.surface_get_material(0) as ShaderMaterial
		var t := world.create_tween()
		t.tween_method(func(k: float) -> void: mat.set_shader_parameter("strength", k), 1.0, 0.0, 0.8)
		t.parallel().tween_property(l, "light_energy", 0.0, 0.8)
		t.tween_callback(b.queue_free)
		t.tween_callback(l.queue_free)
	_bridge = null
	_bridge_lamp = null
