class_name Weather
extends Node3D
## What falls, blows and flies: rain, snow, storms, leaves in autumn, petals in
## spring, butterflies, fireflies and swallows. Follows the camera around.

signal thunder(how_far: float)

const WIND := {"sun": 0.34, "cloud": 0.46, "grey": 0.30, "rain": 0.55, "storm": 0.62, "snow": 0.26, "moon": 0.22}
const DIRECTION := Vector3(0.94, 0.0, -0.34)

var world: World
var amount := 1.0                        ## 0.3 .. 1, how much of everything, for slow computers
var wetness := 0.0
var rain := 0.0
var flash := 0.0
static var calm := 1.0                  ## how bright lightning may be: Settings

var _rain: GPUParticles3D
var _snow: GPUParticles3D
var _leaves: GPUParticles3D
var _petals: GPUParticles3D
var _flies: GPUParticles3D
var _butterflies: MultiMeshInstance3D
var _swallows: MultiMeshInstance3D
var _wind := 0.34
var _bolt := 9.0
var _splash := 0.0
var _t := 0.0
var _paths: Array[Vector4] = []


func _ready() -> void:
	_rain = _falling(int(1500 * amount), 0.75, _card("rain", Vector2(0.018, 0.62)), Vector3(13, 0.5, 13))
	var m: ParticleProcessMaterial = _rain.process_material
	m.direction = Vector3(0.10, -1, -0.04)
	m.spread = 1.5
	m.initial_velocity_min = 15.0
	m.initial_velocity_max = 18.0
	_rain.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Y_TO_VELOCITY
	_snow = _falling(int(1400 * amount), 7.0, _fall_card(2, 0.055, "ffffff", "eef4ff"), Vector3(15, 5.0, 15))
	_drift(_snow, 0.9, 1.5, 0.5)
	_leaves = _falling(int(60 * amount), 9.0, _fall_card(0, 0.13, "d9542a", "f0b13c"), Vector3(14, 3.0, 14))
	_drift(_leaves, 0.55, 0.95, 0.9)
	_petals = _falling(int(80 * amount), 9.0, _fall_card(1, 0.055, "ffd9e4", "fff6f8"), Vector3(14, 3.0, 14))
	_drift(_petals, 0.35, 0.7, 0.9)
	_flies = _falling(int(70 * amount), 6.0, Motes._speck(0.075, Color(1.5, 1.7, 0.55)), Vector3(13, 1.0, 13))
	m = _flies.process_material
	m.gravity = Vector3.ZERO
	m.direction = Vector3.UP
	m.spread = 180.0
	m.initial_velocity_min = 0.1
	m.initial_velocity_max = 0.35
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.6
	m.turbulence_noise_scale = 3.0
	m.color_ramp = Puffs._life([[0.0, 0.0], [0.15, 0.0], [0.25, 1.0], [0.38, 0.05], [0.55, 0.05], [0.65, 1.0], [0.80, 0.0], [1.0, 0.0]])
	_butterflies = _fluttering(int(14 * amount), 0.055, "fff3cf", "7fb1f0", 13.0, 1.15, 0.0)
	_swallows = _fluttering(9, 0.34, "2c3350", "2c3350", 9.0, 0.5, 1.0)
	for i in 24:
		_paths.append(Vector4(randf() * TAU, randf_range(0.5, 1.5), randf_range(0.5, 1.4), randf() * TAU))


func _card(shader: String, size: Vector2) -> QuadMesh:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % shader)
	var q := QuadMesh.new()
	q.size = size
	q.material = m
	return q


func _fall_card(kind: int, size: float, a: String, b: String) -> QuadMesh:
	var q := _card("fall", Vector2.ONE * size)
	var m: ShaderMaterial = q.material
	m.set_shader_parameter("kind", kind)
	m.set_shader_parameter("tone_a", Color(a))
	m.set_shader_parameter("tone_b", Color(b))
	return q


func _falling(count: int, life: float, mesh: Mesh, box: Vector3) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = maxi(1, count)
	p.lifetime = life
	p.preprocess = life
	p.draw_pass_1 = mesh
	p.emitting = false
	p.visible = false
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.layers = Valley.LAYER_GRASS
	p.visibility_aabb = AABB(Vector3(-20, -14, -20), Vector3(40, 28, 40))
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = box
	m.gravity = Vector3.ZERO
	p.process_material = m
	add_child(p)
	return p


func _drift(p: GPUParticles3D, slow: float, fast: float, sway: float) -> void:
	var m: ParticleProcessMaterial = p.process_material
	m.direction = Vector3(0.5, -1, -0.2)
	m.spread = 14.0
	m.initial_velocity_min = slow
	m.initial_velocity_max = fast
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.7 * sway
	m.turbulence_noise_scale = 4.0
	m.turbulence_influence_min = 0.03
	m.turbulence_influence_max = 0.10 * sway
	m.scale_min = 0.6
	m.scale_max = 1.2


## Two wings, each a small fan. Colour tells the shader what is what.
func _fluttering(count: int, size: float, a: String, b: String, beat: float, swing: float, glide: float) -> MultiMeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var bird := glide > 0.0
	var wing := [Vector2(0, 0.10), Vector2(0.55, 0.62), Vector2(1.0, 0.55), Vector2(0.78, 0.05), Vector2(0.62, -0.42), Vector2(0.25, -0.55), Vector2(0, -0.12)]
	if bird:
		wing = [Vector2(0, 0.16), Vector2(0.45, 0.20), Vector2(1.15, -0.30), Vector2(0.50, -0.02), Vector2(0, -0.16)]
	for s: float in [1.0, -1.0]:
		for i in range(1, wing.size() - 1):
			for k: int in [0, i, i + 1]:
				var p: Vector2 = wing[k]
				st.set_normal(Vector3.UP)
				st.set_color(Color(minf(1.0, p.x + 0.05), p.length() if not bird else 0.0, 0.0))
				st.add_vertex(Vector3(p.x * s, 0.0, p.y) * size)
	var body := [Vector2(0.06, 0.35), Vector2(0.05, -0.45)] if not bird else [Vector2(0.09, 0.32), Vector2(0.02, -0.75)]
	for q: Array in [[Vector3(-body[0].x, 0.02, body[0].y), Vector3(body[0].x, 0.02, body[0].y), Vector3(body[1].x, 0.02, body[1].y)], [Vector3(-body[0].x, 0.02, body[0].y), Vector3(body[1].x, 0.02, body[1].y), Vector3(-body[1].x, 0.02, body[1].y)]]:
		for v: Vector3 in q:
			st.set_normal(Vector3.UP)
			st.set_color(Color(0, 0, 1))
			st.add_vertex(v * size)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/wings.gdshader")
	mat.set_shader_parameter("tone_a", Color(a))
	mat.set_shader_parameter("tone_b", Color(b))
	mat.set_shader_parameter("beat", beat)
	mat.set_shader_parameter("swing", swing)
	mat.set_shader_parameter("glide", glide)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = st.commit()
	mm.instance_count = maxi(1, count)
	var n := MultiMeshInstance3D.new()
	n.multimesh = mm
	n.material_override = mat
	n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	n.layers = Valley.LAYER_GRASS
	n.custom_aabb = AABB(Vector3(-60, -5, -60), Vector3(120, 60, 120))
	n.visible = false
	add_child(n)
	return n


## Lets the last drops land before the whole thing is put away.
## Blossoms that come down around one place, until somebody frees them.
func blossoms(at: Vector3) -> GPUParticles3D:
	var p := _falling(int(170 * amount), 7.0, _fall_card(1, 0.062, "ffd9e4", "fff6f8"), Vector3(4.8, 0.7, 2.6))
	_drift(p, 0.32, 0.62, 0.9)
	p.global_position = at + Vector3(-0.6, 3.2, -0.9)
	p.visible = true
	p.emitting = true
	return p


func _switch(p: GPUParticles3D, on: bool) -> void:
	if on:
		p.set_meta("last", _t)
	if p.emitting != on:
		p.emitting = on
	p.visible = on or _t - float(p.get_meta("last", -99.0)) < p.lifetime


## Called by the world every frame.
func show_sky(sky: String, clock: float, day: int, delta: float) -> void:
	_t += delta
	var wet := Calendar.is_wet(sky, clock)
	rain = move_toward(rain, 1.0 if wet else 0.0, delta * 0.25)
	wetness = move_toward(wetness, 1.0 if wet else 0.0, delta * (0.10 if wet else 0.02))
	_wind = lerpf(_wind, WIND.get(sky, 0.34) + (0.25 if sky == "storm" and clock > 14.0 else 0.0), 1.0 - exp(-delta * 0.5))
	Tresses.breeze = DIRECTION * _wind
	Tresses.gust_time = _t
	RenderingServer.global_shader_parameter_set("wind", Vector4(DIRECTION.x, DIRECTION.z, _wind, 0))
	RenderingServer.global_shader_parameter_set("wetness", wetness)
	if world == null or world.cave == null or not world.cave.inside:
		RenderingServer.global_shader_parameter_set("snow_amount", Calendar.snow_cover(day, clock))
	var cam := get_viewport().get_camera_3d()
	if cam == null:
		return
	var at := cam.global_position
	var ahead := -cam.global_basis.z
	ahead.y = 0.0
	at += ahead.normalized() * 7.0 if ahead.length() > 0.01 else Vector3.ZERO
	var under := at.y < -50.0
	var ground := Land.height(at.x, at.z)
	var season := Calendar.season(day)
	var bright := clock > 6.5 and clock < 19.0
	_rain.global_position = Vector3(at.x, at.y + 6.5, at.z)
	_switch(_rain, rain > 0.3 and not under)
	_snow.global_position = Vector3(at.x, at.y + 2.5, at.z)
	_switch(_snow, sky == "snow" and not under)
	_leaves.global_position = Vector3(at.x, maxf(at.y, ground) + 3.5, at.z)
	_switch(_leaves, season == 0 and rain < 0.5 and not under)
	_petals.global_position = _leaves.global_position
	_switch(_petals, season == 2 and Calendar.day_of_season(day) > 4 and rain < 0.5 and not under)
	_flies.global_position = Vector3(at.x, maxf(ground, 0.0) + 1.0, at.z)
	_switch(_flies, season == 3 and (clock > 20.3 or clock < 4.5) and rain < 0.5 and not under)
	_butterflies.visible = season >= 2 and bright and Calendar.lid(sky, clock) < 0.5 and not under
	_swallows.visible = season != 1 and bright and rain < 0.3 and not under
	if _butterflies.visible:
		_flutter(at)
	if _swallows.visible:
		_soar()
	if rain > 0.3 and world and world.lake:
		_splash -= delta
		if _splash < 0.0:
			_splash = 0.10
			world.lake.ring(Lake.MIDDLE + Vector3(randf_range(-30, 30), 0, randf_range(-18, 18)), 0.35)
		world.lake.water.set_shader_parameter("rain", rain)
	elif world and world.lake:
		world.lake.water.set_shader_parameter("rain", rain)
	_storm(sky, clock, delta)


func _storm(sky: String, clock: float, delta: float) -> void:
	flash = maxf(0.0, flash - delta * 3.2)
	if sky != "storm" or clock < 15.8:
		return
	_bolt -= delta
	if _bolt < 0.0:
		_bolt = randf_range(9.0, 22.0)
		flash = calm
		thunder.emit(randf_range(0.6, 3.0))


## Butterflies visit wherever Sym happens to be, but never him.
func _flutter(at: Vector3) -> void:
	for i in _butterflies.multimesh.instance_count:
		var k := _paths[i % _paths.size()]
		var p := _wander(k, _t * 0.5, 5.5)
		var q := _wander(k, _t * 0.5 + 0.05, 5.5)
		var base := Vector3(snappedf(at.x, 9.0) + p.x + cos(k.x) * 5.0, 0, snappedf(at.z, 9.0) + p.z + sin(k.x) * 5.0)
		base.y = maxf(Land.height(base.x, base.z), 0.0) + 0.75 + p.y * 0.45 + 0.07 * sin(_t * 9.0 + k.w)
		var d := q - p
		_butterflies.multimesh.set_instance_transform(i, Transform3D(Basis(Vector3.UP, atan2(d.x, d.z)), base))


func _soar() -> void:
	for i in _swallows.multimesh.instance_count:
		var k := _paths[i % _paths.size()]
		var a := _t * 0.23 * k.y + k.x
		var p := Vector3(-8.0 + cos(a) * 26.0 * k.z, 9.0 + 4.0 * sin(a * 2.0 + k.w) + k.y * 3.0, -8.0 + sin(a * 1.31) * 20.0 * k.y)
		var b := a + 0.02
		var q := Vector3(-8.0 + cos(b) * 26.0 * k.z, 9.0 + 4.0 * sin(b * 2.0 + k.w) + k.y * 3.0, -8.0 + sin(b * 1.31) * 20.0 * k.y)
		var d := (q - p).normalized()
		var basis_ := Basis(Vector3.UP, atan2(d.x, d.z)) * Basis(Vector3.RIGHT, -asin(d.y)) * Basis(Vector3.BACK, -0.5 * sin(a * 1.7))
		_swallows.multimesh.set_instance_transform(i, Transform3D(basis_, p))


func _wander(k: Vector4, t: float, reach: float) -> Vector3:
	return Vector3(sin(t * k.y + k.x) + 0.5 * sin(t * 2.3 * k.z + k.w), sin(t * 1.9 * k.y + k.w), cos(t * k.z + k.w) + 0.5 * cos(t * 2.1 * k.y + k.x)) * reach * 0.5
