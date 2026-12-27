class_name Critter
extends Node3D
## An animal. Works like Actor, on four legs, two, or a stomach.
##
##     var deer := Critter.make("pear")
##     add_child(deer)
##     deer.act("nibble")
##     deer.look_at_point(sym.global_position)

signal acted(clip: String)

## How quickly each one changes direction, and how much it leans with the hill.
const MANNER := {"hurry": [2.0, 1.0], "drama": [7.0, 0.8], "admiral": [5.0, 0.3], "who": [5.0, 0.0], "pear": [4.0, 0.7]}

var who := "pear"
var speed := 0.0
var rest_clip := "idle"
var flying := false                     ## off the ground: no leaning, wings instead of legs
var swimming := false
var about := {"size": [1.0, 1.0], "walk": 1.0, "run": 3.0, "back": 0.5}
var body: Node3D
var anim: AnimationPlayer
var skeleton: Skeleton3D
var gaze: Gaze

var _mesh: MeshInstance3D
var _busy := ""
var _blink := 2.0
var _eyes: Array = []                   # [bone, its rest scale, which local axis is up]
var _sun := 1.0
var _sun_wait := 0.0
var _lean := Vector2.ZERO
var _sway := Vector2.ZERO               # into the turn, and forward when they stop
var _sway_speed := Vector2.ZERO
var _was_at := Vector3.INF
var _was_yaw := 0.0
var _went := 0.0
var _squash := 0.0                      # breath and landings
var _squash_speed := 0.0
var _breath := randf() * TAU


static func make(id: String) -> Critter:
	var c := Critter.new()
	c.who = id
	c.name = id.capitalize()
	return c


func _ready() -> void:
	var path := "res://assets/models/animals/%s" % who
	about = JSON.parse_string(FileAccess.get_file_as_string(path + ".json"))
	body = (load(path + ".glb") as PackedScene).instantiate()
	add_child(body)
	anim = body.find_child("AnimationPlayer", true, false)
	skeleton = body.find_child("Skeleton3D", true, false)
	_mesh = body.find_child("Body", true, false)
	_mesh.layers = Valley.LAYER_BODIES
	for side: String in ["L", "R"]:
		var b := skeleton.find_bone("Eye_" + side)
		if b >= 0:
			var up := skeleton.get_bone_global_rest(b).basis.inverse() * Vector3.UP
			_eyes.append([b, up.abs().max_axis_index()])
	gaze = Gaze.new()
	gaze.eager = 3.5
	skeleton.add_child(gaze)
	anim.animation_finished.connect(func(clip: String) -> void:
		if clip == _busy:
			_busy = ""
		acted.emit(clip))
	anim.play(rest_clip)
	anim.seek(randf() * anim.current_animation_length, true)


func has(clip: String) -> bool:
	return anim.has_animation(clip)


func act(clip: String, pace := 1.0, blend := 0.25) -> void:
	if not anim.has_animation(clip):
		clip = "happy" if anim.has_animation("happy") else rest_clip
	_busy = clip
	_squash_speed -= 0.5 if clip in ["happy", "hop", "land", "startle"] else 0.0     # gathers itself first
	anim.play(clip, blend, pace)
	if anim.get_animation(clip).loop_mode == Animation.LOOP_NONE:
		anim.seek(0.0)


func stop() -> void:
	_busy = ""


func is_busy() -> bool:
	return _busy != ""


func look_at_point(p: Variant) -> void:
	gaze.target = p


func turn_to(yaw: float, delta: float, rate := -1.0) -> bool:
	if rate < 0.0:
		rate = MANNER.get(who, [6.0, 0.8])[0]
	rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-delta * rate))
	return absf(angle_difference(rotation.y, yaw)) < 0.12


func _process(delta: float) -> void:
	if _busy == "":
		var clip := rest_clip
		var pace := 1.0
		if flying:
			clip = "fly"
		elif swimming and has("swim"):
			clip = "swim" if speed > 0.1 or not has("drift") else "drift"
		elif speed > (about.walk + about.run) * 0.5 and has("run"):
			clip = "run"
			pace = clampf(speed / about.run, 0.6, 1.7)
		elif speed > 0.05:
			clip = "walk"
			pace = clampf(speed / about.walk, 0.6, 2.2)
		if not has(clip):
			clip = "idle"
		if anim.current_animation != clip or not anim.is_playing():
			var along := -1.0
			if clip in ["walk", "run"] and anim.current_animation in ["walk", "run"]:
				along = anim.current_animation_position / anim.current_animation_length
			anim.play(clip, 0.25, pace)
			if along >= 0.0:                    # the legs go on from where they are
				anim.seek(along * anim.current_animation_length)
		elif absf(anim.get_playing_speed() - pace) > 0.05:
			anim.play(clip, -1, pace)
	_stand(delta)
	_look(delta)


## Bodies with feet at both ends follow the slope.
func _stand(delta: float) -> void:
	var want := Vector2.ZERO
	var k: float = MANNER.get(who, [6.0, 0.85])[1]
	if not flying and not swimming and k > 0.0:
		var n := Land.normal(global_position.x, global_position.z).rotated(Vector3.UP, -global_rotation.y)
		want = Vector2(atan2(n.z, n.y), -atan2(n.x, n.y)) * k
	_lean = _lean.lerp(want, 1.0 - exp(-delta * 6.0))
	_throw_about(delta)
	body.rotation.x = _lean.x + _sway.x
	body.rotation.z = _lean.y + _sway.y
	body.scale = Vector3(1.0 - _squash * 0.5, 1.0 + _squash, 1.0 - _squash * 0.5)


## Weight: it goes into the turn, carries on when they stop, and settles afterwards.
func _throw_about(delta: float) -> void:
	var step := clampf(delta, 0.001, 0.05)
	var at := global_position
	var yaw := global_rotation.y
	if _was_at == Vector3.INF or at.distance_squared_to(_was_at) > 1.0:
		_was_at = at
		_was_yaw = yaw
		_went = 0.0
	var ahead := (at - _was_at).dot(global_basis.z.normalized()) / step
	var turned := clampf(angle_difference(_was_yaw, yaw) / step, -5.0, 5.0)
	var going := lerpf(_went, ahead, 1.0 - exp(-step * 12.0))
	var push := clampf((going - _went) / step, -14.0, 14.0)
	_went = going
	_was_at = at
	_was_yaw = yaw
	var bank := 0.075 if flying else 0.030
	var want := Vector2(clampf(push * 0.012, -0.15, 0.15), clampf(-turned * minf(absf(going), 6.0) * bank, -0.42 if flying else -0.17, 0.42 if flying else 0.17))
	_sway_speed += ((want - _sway) * 90.0 - _sway_speed * 11.0) * step
	_sway += _sway_speed * step
	_breath = fposmod(_breath + step * (5.4 if speed > about.walk else 1.9), TAU)
	_squash_speed += ((sin(_breath) * 0.008 - _squash) * 220.0 - _squash_speed * 13.0) * step
	_squash = clampf(_squash + _squash_speed * step, -0.14, 0.10)


func _look(delta: float) -> void:
	_blink -= delta
	if _blink < -0.14:
		_blink = randf_range(1.8, 6.0)
	var asleep: bool = (_busy if _busy != "" else anim.current_animation) in ["sleep", "hide"]
	var open := 1.0 if _blink > 0.0 and not asleep else 0.12
	for e: Array in _eyes:
		var s := Vector3.ONE
		s[e[1]] = lerpf(skeleton.get_bone_pose_scale(e[0])[e[1]], open, 0.5)
		skeleton.set_bone_pose_scale(e[0], s)
	_sun_wait -= delta
	if _sun_wait <= 0.0:
		_sun_wait = 0.2
		_sun = Shade.sunlight(global_position + Vector3.UP * 0.5)
	var is_at: Variant = _mesh.get_instance_shader_parameter("in_sun")
	_mesh.set_instance_shader_parameter("in_sun", move_toward(is_at if is_at != null else _sun, _sun, delta * 3.0))
