class_name Player
extends CharacterBody3D
## Sym, when he is yours. Walking, running, hopping, wading, and swinging a tool.

signal stepped(surface: String, loud: float)

const JOG := 3.9
const SPRINT := 5.6
const STROLL := 1.5
const GRAVITY := 15.0

var actor: Actor
var cam: Cam
var world: World                         ## the World this Sym lives in
var free := true                         ## false while he talks, works or sleeps
var working := false
var staged := false                      ## a scene moves him; the keys do not
var _speed := 0.0
var _heading := 0.0
var _last := Vector3.ZERO
var _last_yaw := 0.0
var _in_air := false
var _falling := 0.0                      # how fast he comes down
var _step := -1.0                       # fraction of a step since the last heel strike
var _splash := 0.0
static var running := "hold"             ## the key: hold it, press it once, or always (then it is for walking)
var _runs := false


func _ready() -> void:
	collision_layer = 2
	collision_mask = 1
	floor_max_angle = deg_to_rad(52.0)
	floor_snap_length = 0.45
	var shape := CapsuleShape3D.new()
	shape.radius = 0.26
	shape.height = 1.55
	var col := CollisionShape3D.new()
	col.shape = shape
	col.position.y = 0.80
	add_child(col)
	actor = Actor.make("sym")
	add_child(actor)
	actor.hold(null)


func appear(at: Vector3, yaw := 0.0) -> void:
	global_position = Land.on(at) + Vector3.UP * 0.03
	velocity = Vector3.ZERO
	actor.rotation.y = yaw
	_heading = yaw
	_last_yaw = yaw
	_last = global_position
	_speed = 0.0
	_step = -1.0
	actor.settle.call_deferred()


func ahead(distance := 0.95) -> Vector3:
	return global_position + Vector3(sin(actor.rotation.y), 0, cos(actor.rotation.y)) * distance


## Render the rig between physics ticks. Foot placement and the hair springs
## otherwise see alternating stops and jolts on a high-refresh display.
func _process(_delta: float) -> void:
	var back := 0.0
	if free and not staged and not working and not get_tree().is_physics_interpolation_enabled():
		if _last.distance_squared_to(global_position) < 0.16 and (actor.speed > 0.1 or _in_air):
			back = 1.0 - clampf(Engine.get_physics_interpolation_fraction(), 0.0, 1.0)
	actor.body.position = actor.global_basis.inverse() * (_last - global_position) * back
	actor.body.rotation.y = angle_difference(actor.rotation.y, _last_yaw) * back


func _physics_process(delta: float) -> void:
	if staged:
		_step = -1.0
		RenderingServer.global_shader_parameter_set("player_pos", Vector4(actor.global_position.x, actor.global_position.y, actor.global_position.z, 0))
		return
	var push := Vector2.ZERO
	_last_yaw = actor.rotation.y
	if free and not working:
		push = Input.get_vector("left", "right", "up", "down")
	var want := Vector3.ZERO
	if push.length() > 0.05 and cam:
		var b := Basis(Vector3.UP, cam.yaw)
		want = (b * Vector3(push.x, 0, push.y)).normalized()
	var top := JOG
	if want == Vector3.ZERO:
		_runs = false
	elif running == "press" and Input.is_action_just_pressed("sprint"):
		_runs = not _runs
	if _runs if running == "press" else Input.is_action_pressed("sprint") != (running == "always"):
		top = SPRINT
	elif Input.is_action_pressed("stroll") or push.length() < 0.6:
		top = STROLL
	if Game.has_knack("bound"):
		top *= 1.22
	if Game.strength < 8.0:
		top = minf(top, JOG * 0.8)
	var deep := Land.depth(global_position.x, global_position.z)
	if deep > 0.05:
		top *= lerpf(0.9, 0.5, clampf(deep / 0.6, 0.0, 1.0))
	_speed = move_toward(_speed, top if want != Vector3.ZERO else 0.0, delta * (16.0 if want != Vector3.ZERO else 20.0))
	if want != Vector3.ZERO:
		_heading = atan2(want.x, want.z)
		actor.turn_to(_heading, delta, 12.0)
	var dir := Vector3(sin(actor.rotation.y), 0, cos(actor.rotation.y)) if want != Vector3.ZERO else Vector3(velocity.x, 0, velocity.z).normalized()
	velocity.x = dir.x * _speed
	velocity.z = dir.z * _speed
	if is_on_floor():
		if _in_air:
			_in_air = false
			var hard := clampf(-_falling, 0.0, 9.0)
			if hard > 4.0:
				Keys.rumble(0.25, 0.0, 0.08)
			actor.life.jolt(hard * 0.17, 14.0 if _speed > 1.0 else 5.0)
			stepped.emit(surface(), 1.4)
			actor.stop()
		velocity.y = -0.5
		if free and not working and Input.is_action_just_pressed("jump"):
			velocity.y = 6.4 if Game.has_knack("bound") else 4.6
			_in_air = true
			actor.act("jump", actor.length_of("jump") * GRAVITY / (2.0 * velocity.y), 0.08)
	else:
		velocity.y -= GRAVITY * delta
	_last = global_position
	_falling = velocity.y
	move_and_slide()
	_stay_in_the_valley()
	_give_way()
	var moved := Vector2(global_position.x - _last.x, global_position.z - _last.z).length() / delta
	actor.speed = 0.0 if working else lerpf(actor.speed, minf(moved, _speed), 1.0 - exp(-delta * 38.0))
	_steps(moved)
	RenderingServer.global_shader_parameter_set("player_pos", Vector4(global_position.x, global_position.y, global_position.z, 0))


## Deep water and the edge of the world are polite about it: he slides along them.
func _stay_in_the_valley() -> void:
	var limit := 1.25 if Game.has_knack("paddle") else 0.62
	if _may_stand(global_position, limit):
		return
	for p: Vector3 in [Vector3(global_position.x, global_position.y, _last.z), Vector3(_last.x, global_position.y, global_position.z), _last]:
		if _may_stand(p, limit):
			global_position = p
			return


## Nobody walks through anybody. One steps around.
func _give_way() -> void:
	for v: Villager in world.villagers.values():
		if v.inside:
			continue
		var off := global_position - v.actor.global_position
		off.y = 0.0
		var d := off.length()
		if d < 0.52 and d > 0.001:
			global_position += off / d * (0.52 - d)


func _may_stand(p: Vector3, limit: float) -> bool:
	if p.y < -50.0:                                    # the deep cave has its own walls
		return true
	return Land.inside(p.x, p.z, 8.0) and Land.depth(p.x, p.z) < limit


func surface() -> String:
	var p := global_position
	if p.y < -50.0:
		return "stone"
	if Land.depth(p.x, p.z) > 0.06:
		return "water"
	if p.y > Land.height(p.x, p.z) + 0.2:
		return "wood"
	if Calendar.snow_cover(Game.day, Game.clock) > 0.5:
		return "snow"
	return "path" if Land.cover(p.x, p.z).r > 0.45 else "grass"


## Both footfalls are baked into the stride, at the beginning and halfway through.
## Sound, dust and the rings in the water all follow the actual foot, even as the gait changes.
func _steps(moved: float) -> void:
	var motion := actor.anim
	if moved < 0.4 or _in_air or not is_on_floor() or not motion.current_animation in Actor.STRIDES:
		_step = -1.0
		return
	var phase := fposmod(2.0 * motion.current_animation_position / motion.current_animation_length, 1.0)
	if phase < _step - 0.25:
		stepped.emit(surface(), clampf(moved / 4.0, 0.4, 1.2))
	_step = phase


## Plays a clip and calls `at_the_blow` when the tool meets the ground. Nothing
## else can be done until the arms are free again.
func work(clip: String, tool: String, blow: float, at_the_blow: Callable, pace := 1.0) -> void:
	if working:
		return
	working = true
	_speed = 0.0
	velocity = Vector3.ZERO
	if tool != "":
		actor.hold(Items.thing(tool))
	actor.act(clip, pace)
	var length := actor.length_of(clip) / pace
	await get_tree().create_timer(length * blow, false).timeout
	if at_the_blow.is_valid():
		at_the_blow.call()
	await get_tree().create_timer(length * (0.90 - blow), false).timeout
	if tool != "":
		actor.hold(null)
	actor.stop()
	working = false


func face(p: Vector3) -> void:
	_heading = Actor.yaw_to(global_position, p)
	var t := create_tween()
	t.tween_method(func(k: float) -> void: actor.rotation.y = lerp_angle(actor.rotation.y, _heading, k), 0.0, 1.0, 0.22)
