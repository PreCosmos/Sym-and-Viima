class_name Fireflies
extends MultiMeshInstance3D
## The pieces of light that lay on the lake. They leave the water, go round Sym as
## fireflies would, and then every one of them finds its place on her.

const MANY := 210
const RISES := 2.2                       ## seconds it takes one of them to get out of the water

var _t := 0.0
var _centre: Node3D                      # whom they circle
var _circling := 0.0
var _who: Actor                          # whose they are
var _from := Vector3.ZERO
var _home := -1.0                        # seconds since they were called
var _seconds := 5.0
var _far := 1.9
var _water := Vector3.ZERO
var _lights: Array[Dictionary] = []
var _lamp: OmniLight3D
var _rng := RandomNumberGenerator.new()


func _init() -> void:
	_rng.seed = 5
	var q := QuadMesh.new()
	q.size = Vector2.ONE * 0.085
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/speck.gdshader")
	q.material = m
	multimesh = MultiMesh.new()
	multimesh.transform_format = MultiMesh.TRANSFORM_3D
	multimesh.use_colors = true
	multimesh.mesh = q
	multimesh.instance_count = MANY
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	layers = Valley.LAYER_BODIES
	custom_aabb = AABB(Vector3(-40, -4, -40), Vector3(80, 20, 80))


func rise(at: Vector3, radius: float) -> void:
	_water = Vector3(at.x, 0.03, at.z)
	for i in MANY:
		var a := _rng.randf() * TAU
		var r := radius * sqrt(_rng.randf()) * 1.25
		_lights.append({
			"start": _water + Vector3(cos(a) * r, 0, sin(a) * r), "late": _rng.randf_range(0.0, 1.6), "size": _rng.randf_range(0.45, 1.25), "beat": _rng.randf_range(2.0, 5.0), "phase": _rng.randf() * TAU,
			"turn": _rng.randf() * TAU, "speed": _rng.randf_range(0.75, 1.35), "wide": _rng.randf_range(0.62, 1.35), "high": _rng.randf_range(0.25, 1.95), "hue": _rng.randf(), "place": {}, "arrives": 0.0,
		})
	_lamp = OmniLight3D.new()
	_lamp.light_color = Color(1.0, 0.76, 0.42)
	_lamp.omni_range = 3.2
	_lamp.omni_attenuation = 1.2
	_lamp.light_energy = 0.0
	add_child(_lamp)
	_place_all()


func around(who: Node3D) -> void:
	_centre = who
	_circling = _t


## They all go to the places on `who` where they belong; the nearest to `from` first.
func home(who: Actor, from: Vector3, seconds: float) -> void:
	_who = who
	_from = from
	_seconds = seconds
	_far = who.reach_from(from)
	var skins := who.points(MANY, _rng)
	for i in MANY:
		_lights[i].place = skins[i]
	_home = 0.0
	for l in _lights:
		l.arrives = seconds * clampf(pow(_from.distance_to(_who.point(l.place)) / _far, Actor.UNFOLDS), 0.02, 1.0) * 0.94


func _process(delta: float) -> void:
	_t += delta
	if _home >= 0.0:
		_home += delta
		if _home > _seconds + 1.4:
			queue_free()
			return
	_place_all()


func _place_all() -> void:
	var mid := _centre.global_position if is_instance_valid(_centre) else _water + Vector3(0, 0.2, 0)
	var sum := 0.0
	for i in _lights.size():
		var l := _lights[i]
		var up := smoothstep(l.late, l.late + RISES, _t)
		var drift := Vector3(sin(_t * 0.9 + l.phase), 0, cos(_t * 0.7 + l.phase * 1.7)) * 0.10
		var p: Vector3 = l.start + Vector3.UP * up * (0.35 + 0.55 * l.high) + drift * up
		if _centre:
			var k := smoothstep(_circling + l.late * 0.6, _circling + l.late * 0.6 + 2.0, _t)
			var a: float = l.turn + _t * l.speed
			var ring := mid + Vector3(cos(a) * l.wide, l.high + sin(_t * 1.3 + l.phase) * 0.12, sin(a) * l.wide)
			p = p.lerp(ring, k)
		var glow := up * (0.55 + 0.45 * sin(_t * l.beat + l.phase))
		var s: float = l.size
		if _home >= 0.0:
			var there: Vector3 = _who.point(l.place)
			var go: float = maxf(l.arrives - 1.5, 0.0)
			var k := smoothstep(go, l.arrives, _home)
			var bow := Vector3(sin(l.phase), cos(l.phase * 2.0), cos(l.phase)) * 0.28 * sin(k * PI)
			p = p.lerp(there, k * k) + bow * (1.0 - k)
			glow = lerpf(glow, 1.15, k)
			glow *= 1.0 - smoothstep(l.arrives + 0.15, l.arrives + 1.1, _home)
			s *= lerpf(1.0, 0.62, k)
		sum += glow
		multimesh.set_instance_transform(i, Transform3D(Basis().scaled(Vector3.ONE * maxf(s, 0.01)), p))
		var c := Color(1.0, 0.74, 0.32).lerp(Color(1.0, 0.94, 0.72), l.hue)
		multimesh.set_instance_color(i, Color(c.r * glow, c.g * glow, c.b * glow, 1.0))
	if _lamp:
		_lamp.global_position = mid + Vector3(0, 1.25, 0) if _home < 0.0 else _lamp.global_position.lerp(_from, 0.05)
		_lamp.light_energy = 0.55 * sum / maxf(_lights.size(), 1.0)
