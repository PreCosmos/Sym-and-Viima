class_name Cam
extends Camera3D
## The eye. Follows Sym, frames conversations, takes orders from the stage, and
## for a few chapters it is Vima.

signal cut                               ## the picture has jumped, in the middle of a frame

enum { FOLLOW, SHOT, EYES }

const LIDS := 4                          ## the collision layer of roofs, which are only in the way of cameras
const NEAREST := 2.2
const FARTHEST := 9.5
const SETTLES := 9.0                     ## seconds after which a drifting picture has nearly come to rest

var yaw := 0.0
var pitch := -0.26
var distance := 5.6
var mode := FOLLOW
var subject: Node3D                      ## whom it follows
var sensitivity := 1.0                   ## of the mouse
var stick := 1.0                         ## and of the right stick
var upside_down := false
var left_right := false                  ## the same, sideways
var wide := 50.0                         ## degrees, when it follows Sym
var behind := false                      ## it goes round behind him by itself
var shaking := 1.0
var still := false                       ## no drifting, no swaying
var _alone := 0.0                        # seconds since somebody last turned it
var shake := 0.0
var hands_off := false                   ## true while menus are open
## For EYES: where Vima stands, and whether she may walk.
var eyes_at := Vector3.ZERO
var eyes_high := 1.5                     ## and how far above the ground her eyes are: she can sit down
var may_walk := true
var walk_speed := 2.4
var bounds := Callable()                 ## asks whether Vima may stand somewhere
## Soft focus. Whoever is in the picture is sharp, and the world behind them is not.
var sharp := Callable()                  ## gives every point that a picture could be about
var soften := 1.0                        ## 0 = everything is always sharp

var _away := 5.6
var _look := Vector3.ZERO
var _shot := Transform3D()
var _shot_fov := 45.0
var _glide := 0.0                        # seconds this shot takes to arrive
var _from := Transform3D()
var _from_fov := 50.0
var _t := 0.0
var _drift := Vector3.ZERO
var _sway := 0.0
var _gaze := Callable()                  # where the thing is that Vima is looking at
var _lens := CameraAttributesPractical.new()
var grade := Grade.new()
var _depth := 0.0                        # how far away the last sharp thing is
var _blur := 0.0
var _cut := false


func _ready() -> void:
	fov = 50.0
	near = 0.06
	far = 460.0
	current = true
	process_priority = 10
	attributes = _lens
	compositor = Compositor.new()
	compositor.compositor_effects = [grade]


func _unhandled_input(e: InputEvent) -> void:
	if hands_off:
		return
	if e is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		_turn(-e.relative.x * 0.0032, -e.relative.y * 0.0026, sensitivity)
	elif e is InputEventMouseButton and e.pressed and mode == FOLLOW and e.ctrl_pressed:
		if e.button_index == MOUSE_BUTTON_WHEEL_UP:
			distance = maxf(NEAREST, distance * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distance = minf(FARTHEST, distance * 1.1)


func _turn(x: float, y: float, fast: float) -> void:
	if absf(x) + absf(y) > 0.0:
		_alone = 0.0
	yaw = wrapf(yaw + (x if not left_right else -x) * fast, -PI, PI)
	pitch = clampf(pitch + (y if not upside_down else -y) * fast, -1.2, 1.1 if mode == EYES else 0.35)


## Something heavy.
func jolt(k: float) -> void:
	shake = k * shaking
	Keys.rumble(k * 2.0, k * 3.0, k + 0.05)


## Behind Sym, right now.
func follow(who: Node3D, behind := true) -> void:
	subject = who
	mode = FOLLOW
	if behind and who:
		yaw = (who.actor.rotation.y if who is Player else who.rotation.y) + PI
		pitch = -0.24
	_look = _aim()
	_away = distance


func look_through(at: Vector3, facing: float, tilt := 0.0, high := 1.5) -> void:
	mode = EYES
	eyes_at = at
	eyes_high = high
	yaw = facing + PI
	pitch = tilt
	fov = 58.0
	_gaze = Callable()
	_cut = true


## Vima turns her head, unless the player is doing that already. `at` gives the
## point again and again, so that she goes on looking when somebody gets up.
func glance(at: Callable) -> void:
	if mode == EYES and not may_walk:
		_gaze = at


## A fixed picture. With seconds > 0 the camera travels there.
func shot(from: Vector3, at: Vector3, how_wide := 42.0, seconds := 0.0, drift := Vector3.ZERO) -> void:
	_from = global_transform
	_from_fov = fov
	_shot = Transform3D(Basis(), from).looking_at(at, Vector3.UP)
	_shot_fov = how_wide
	_glide = seconds
	_t = 0.0
	_drift = drift
	mode = SHOT
	if seconds <= 0.0:
		global_transform = _shot
		fov = how_wide
		_cut_to_it()


## This frame has already been thought through: whoever follows the camera has to look again.
func _cut_to_it() -> void:
	_cut = true
	_focus(0.0)
	cut.emit()


## What we are looking at now, to come back to it after a glance at something else.
func picture() -> Dictionary:
	return {"at": _drifted(), "fov": _shot_fov, "drift": _drift}


func _drifted() -> Transform3D:
	return _shot if still else _shot.translated(_drift * SETTLES * (1.0 - exp(-_t / SETTLES)))


func show_again(p: Dictionary) -> void:
	_shot = p.at
	_shot_fov = p.fov
	_drift = p.drift
	_glide = 0.0
	_t = 0.0
	mode = SHOT
	global_transform = _shot
	fov = _shot_fov
	_cut_to_it()


func _aim() -> Vector3:
	return subject.global_position + Vector3.UP * 1.32 if subject else Vector3.ZERO


func _process(delta: float) -> void:
	_sway += delta
	if not hands_off and mode != SHOT:
		var push := Input.get_vector("look_left", "look_right", "look_up", "look_down")
		_turn(-push.x * delta * 2.9, -push.y * delta * 1.9, stick)
	match mode:
		FOLLOW: _follow(delta)
		SHOT: _show(delta)
		EYES: _be_vima(delta)
	if shake > 0.0:
		shake = maxf(0.0, shake - delta)
		h_offset = sin(_sway * 61.0) * shake * 0.05
		v_offset = cos(_sway * 53.0) * shake * 0.05
	elif h_offset != 0.0:
		h_offset = 0.0
		v_offset = 0.0
	_focus(delta)


func _focus(delta: float) -> void:
	var last := 0.0
	if mode != FOLLOW and soften > 0.0 and sharp.is_valid():
		var ahead := -global_basis.z
		for p: Vector3 in sharp.call():
			var d := (p - global_position).dot(ahead)
			if d > 0.15 and d < 15.0 and d > last and is_position_in_frustum(p):
				last = d
	var blur := 0.0
	if last > 0.0:                         # a long lens is about somebody, a wide one is about the place
		var lens := smoothstep(50.0, 40.0, fov) if mode == SHOT else smoothstep(5.0, 3.0, last)
		blur = 0.085 * soften * lens * clampf(3.2 / maxf(last, 0.8), 0.0, 1.0)
	var k := 1.0 if _cut else 1.0 - exp(-delta * 3.5)
	_cut = false
	_blur = lerpf(_blur, blur, k)
	if last > 0.0:
		_depth = last if _depth <= 0.0 else lerpf(_depth, last, k)
	_lens.dof_blur_far_enabled = _blur > 0.004
	_lens.dof_blur_amount = _blur
	_lens.dof_blur_far_distance = _depth * 1.12 + 0.55
	_lens.dof_blur_far_transition = _depth * 1.7 + 2.0


func _follow(delta: float) -> void:
	if subject == null:
		return
	_look = _look.lerp(_aim(), 1.0 - exp(-delta * 14.0))
	_alone += delta
	if behind and _alone > 1.2 and subject is Player and subject.actor.speed > 1.0:
		yaw = lerp_angle(yaw, subject.actor.rotation.y + PI, 1.0 - exp(-delta * 1.3))
	var dir := Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch) * Vector3.BACK
	var room := _room(_look, dir, distance)
	_away = minf(room, lerpf(_away, room, 1.0 - exp(-delta * 5.0)))
	global_position = _look + dir * _away
	look_at(_look + Vector3.UP * 0.12)
	fov = lerpf(fov, wide, 1.0 - exp(-delta * 5.0))


## How far back the camera can go before it is inside a wall or a hill.
func _room(from: Vector3, dir: Vector3, want: float) -> float:
	var space := get_world_3d().direct_space_state
	var ball := SphereShape3D.new()
	ball.radius = 0.16
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = ball
	q.transform = Transform3D(Basis(), from)
	q.motion = dir * want
	q.collision_mask = 1 | LIDS
	var hit := space.cast_motion(q)
	return maxf(0.7, want * (hit[0] if not hit.is_empty() else 1.0) - 0.05)


func _show(delta: float) -> void:
	_t += delta
	var target := _drifted()
	if _glide > 0.0 and _t < _glide:
		var k := _t / _glide
		k = k * k * (3.0 - 2.0 * k)
		global_transform = _from.interpolate_with(target, k)
		fov = lerpf(_from_fov, _shot_fov, k)
	else:
		global_transform = target
		fov = _shot_fov


func _be_vima(delta: float) -> void:
	if may_walk and not hands_off:
		var push := Input.get_vector("left", "right", "up", "down")
		var fast := 1.8 if Input.is_action_pressed("sprint") else 1.0
		var step := Basis(Vector3.UP, yaw) * Vector3(push.x, 0, push.y) * walk_speed * fast * delta
		var to := eyes_at + step
		if not bounds.is_valid() or bounds.call(to):
			eyes_at = to
		elif bounds.call(eyes_at + Vector3(step.x, 0, 0)):
			eyes_at.x += step.x
		elif bounds.call(eyes_at + Vector3(0, 0, step.z)):
			eyes_at.z += step.z
	if may_walk or not _gaze.is_valid():
		_gaze = Callable()
	else:
		var d: Vector3 = _gaze.call() - global_position
		var k := 1.0 - exp(-delta * 2.6)
		yaw = lerp_angle(yaw, atan2(-d.x, -d.z), k)
		pitch = lerpf(pitch, clampf(atan2(d.y, Vector2(d.x, d.z).length()), -0.7, 0.7), k)
	var ground := maxf(Land.floor_at(eyes_at.x, eyes_at.z), -0.6)
	var hover := eyes_high + (0.0 if still else sin(_sway * 1.1) * 0.025)
	global_position = global_position.lerp(Vector3(eyes_at.x, ground + hover, eyes_at.z), 1.0 - exp(-delta * 9.0)) if global_position.distance_to(eyes_at) < 6.0 else Vector3(eyes_at.x, ground + hover, eyes_at.z)
	global_basis = Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, pitch)
	fov = lerpf(fov, 58.0, 1.0 - exp(-delta * 3.0))


## Is there a clear line between two points?
func sees(from: Vector3, to: Vector3) -> bool:
	var q := PhysicsRayQueryParameters3D.create(from, to, 1 | LIDS)
	return get_world_3d().direct_space_state.intersect_ray(q).is_empty()
