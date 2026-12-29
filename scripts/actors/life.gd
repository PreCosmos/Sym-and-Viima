class_name Life
extends SkeletonModifier3D
## What no clip can know: which way the ground slopes, how fast somebody has just
## turned, whether they are out of breath, and how they feel about it.
##
## It lies on top of whatever the body is doing. The weight goes into a turn and is
## thrown forward by a stop, on springs, so it arrives late and settles. The head turns
## first and the chest follows. The feet are measured before any of this happens and
## put back afterwards, on the ground that is really there.

## How a mood sits in the body: [back bent forward, head bent forward, head to one side,
## shoulders up], in degrees. Everybody breathes, and everybody does it differently.
const BEARING := {
	"happy": [-1.5, -1.5, 2.0, 1.0], "joy": [-3.0, -4.0, 0.0, 4.0], "bright": [-2.0, -2.0, 0.0, 1.5], "soft": [0.5, 2.0, 3.5, -1.0],
	"sad": [4.5, 8.0, 1.5, -4.0], "tears": [5.0, 7.0, 2.0, 2.0], "glad_tears": [0.5, 1.0, 3.5, 3.0], "shock": [-4.5, -3.0, 0.0, 8.0],
	"awe": [-2.5, -5.0, 0.0, 2.0], "worry": [2.5, 2.0, 2.5, 5.0], "stern": [-2.0, 3.0, 0.0, -2.0], "cross": [2.0, 5.0, -1.5, 4.5],
	"pout": [2.0, 5.0, 4.0, 4.0], "think": [0.5, 1.0, 5.0, 0.0], "tired": [5.0, 6.0, 2.0, -4.0], "sleep": [5.0, 9.0, 3.0, -4.0],
	"peace": [-0.5, 1.0, 2.0, -2.0], "laugh": [-1.0, -4.0, 1.0, 5.0], "sly": [-1.0, 2.5, -4.5, 1.0], "flat": [1.5, 1.5, 0.0, -2.5],
	"wink": [-1.0, 0.0, 5.0, 1.5], "focus": [2.5, 3.0, 0.0, 0.0], "shy": [2.5, 6.5, 4.0, 5.0],
}
## Moods that come as a surprise go through the whole body once: [up or down, back or forward]
const STARTS := {"shock": [0.55, -75.0], "awe": [0.25, -28.0], "joy": [0.60, -30.0], "laugh": [0.30, -35.0], "bright": [0.25, -18.0], "cross": [-0.25, 34.0], "happy": [0.18, -14.0]}
## Two people measured these against one another, down to the lips. Nobody adds anything.
const EXACT := ["kiss", "embrace", "waltz", "follow", "touch", "lie", "float"]
## Knees are up, feet are off the floor or somebody else has said where they go.
const NO_FEET := ["ground", "lounge", "tea", "write", "lie", "float", "kneel", "feed", "pet", "touch", "petal", "jump", "fall", "sit", "knit", "carve", "weave"]
const REACH := 0.26                     ## the tallest step a foot finds by itself
const FAR := 26.0                       ## beyond this nobody can see whether a foot is on the ground

var mood := "calm":
	set(v):
		if v != mood and STARTS.has(v):
			_drop_speed += STARTS[v][0]
			_lean_speed.x += STARTS[v][1]
		mood = v
var clip := "idle"
var anim: AnimationPlayer
var talking := false
var pace := 0.0                         ## metres a second
var walk_pace := 1.45                   ## at full stride, unscaled
var soft := 1.0                         ## how far they swing before they settle
var slow := 1.0                         ## how long a breath takes them
var sway := 1.0                         ## how little they can keep still
var amount := 1.0                       ## 0 = only the clip
var tired := 0.0                        ## 0 rested .. 1 completely out of breath

var _bones: Dictionary[String, int] = {}
var _ready_to_go := false
var _at := Vector3.INF
var _yaw := 0.0
var _speed := Vector3.ZERO
var _turning := 0.0
var _lean := Vector2.ZERO               # degrees: forward, to the left
var _lean_speed := Vector2.ZERO
var _lead := 0.0                        # radians the head is ahead of the body
var _drop := 0.0                        # metres the hips are above where they belong
var _drop_speed := 0.0
var _breath := randf() * TAU
var _clock := randf() * 100.0
var _bearing: Array[float] = [0.0, 0.0, 0.0, 0.0]
var _word := 0.0                        # how much is being said, 0..1
var _beat := 0.0                        # a nod that underlines a word
var _beat_speed := 0.0
var _next_beat := 0.0
var _feet := 0.0                        # how much the feet mind the ground
var _under: Dictionary[String, float] = {"_L": 0.0, "_R": 0.0}    # and how high it is there
var _marks: Dictionary[String, Vector3] = {}       # fixed place on the ground during the loaded part of a stride
var _offset: Dictionary[String, Vector3] = {"_L": Vector3.ZERO, "_R": Vector3.ZERO}
var _last_step: Dictionary[String, Transform3D] = {}
var _closing := 1.0                       # finish the last step before bringing the other foot in
var _pivot := 1.0                        # one pair of steps to turn on the spot
var _pivot_yaw := 0.0
var _first := "_L"
var _sunk := 0.0
var _weight := 1.0
var _reach := 1.0


## Something heavy happened to them: they have landed, or been bumped into.
func jolt(down: float, forward := 0.0) -> void:
	_drop_speed -= down
	_lean_speed.x += forward


## They have been put somewhere else. Nobody is thrown about by that.
func settle() -> void:
	_at = Vector3.INF
	_speed = Vector3.ZERO
	_lean = Vector2.ZERO
	_lean_speed = Vector2.ZERO
	_drop = 0.0
	_drop_speed = 0.0
	_lead = 0.0
	_turning = 0.0
	_reach = 1.0
	_clear_steps()
	_under["_L"] = 0.0
	_under["_R"] = 0.0
	_sunk = 0.0


func _find(sk: Skeleton3D) -> void:
	_ready_to_go = true
	for b: String in ["Hips", "Spine", "Chest", "Neck", "Head"]:
		_bones[b] = sk.find_bone(b)
	for n: String in ["_L", "_R"]:
		for b: String in ["Shoulder", "UpperArm", "LowerArm", "UpperLeg", "LowerLeg", "Foot", "Toes"]:
			_bones[b + n] = sk.find_bone(b + n)


func _process_modification_with_delta(step: float) -> void:
	var sk := get_skeleton()
	if not _ready_to_go:
		_find(sk)
	var delta := minf(step, 0.05)
	if delta <= 0.0:
		return
	var turned := _feel_the_way(sk, delta)
	_weight = move_toward(_weight, 0.0 if clip in EXACT else amount, delta * 4.0)
	if _weight <= 0.001:
		return
	var feet := {}
	var eye := get_viewport().get_camera_3d()
	var near := eye != null and eye.global_position.distance_squared_to(sk.global_position) < FAR * FAR
	var stands := not clip in NO_FEET
	if near and stands:
		for n: String in ["_L", "_R"]:
			feet[n] = sk.get_bone_global_pose(_bones["Foot" + n])
		_step(sk, feet, turned, delta)
	else:
		_clear_steps()
	_find_the_ground(sk, feet, delta)
	_lay_it_on(sk, stands)
	if not feet.is_empty():
		for n: String in feet:
			_plant(sk, n, feet[n])


## Speed and turning, from where they were a moment ago. Then the springs.
func _feel_the_way(sk: Skeleton3D, delta: float) -> float:
	var x := sk.global_transform
	var yaw := atan2(x.basis.z.x, x.basis.z.z)
	if _at == Vector3.INF or x.origin.distance_squared_to(_at) > 1.0:        # carried there by the story
		_clear_steps()
		_at = x.origin
		_yaw = yaw
		_speed = Vector3.ZERO
	var now := (x.origin - _at) / delta
	now.y = 0.0
	var angle := angle_difference(_yaw, yaw)
	var turned := clampf(angle / delta, -9.0, 9.0)
	_at = x.origin
	_yaw = yaw
	var before := _speed
	_speed = _speed.lerp(now, 1.0 - exp(-delta * 14.0))
	_turning = lerpf(_turning, turned, 1.0 - exp(-delta * 11.0))
	var push := ((_speed - before) / delta).rotated(Vector3.UP, -yaw)
	var going := _speed.length()
	var want := Vector2(clampf(push.z * 0.95, -11.0, 12.0), clampf(_turning * minf(going, 5.0) * 0.72 + push.x * 0.35, -12.0, 12.0))
	_lean_speed += ((want * lerpf(1.0, soft, 0.6) - _lean) * 95.0 / soft - _lean_speed * 12.5 / sqrt(soft)) * delta          # a little too soft on purpose: it swings past, once
	_lean += _lean_speed * delta
	_drop_speed += (-_drop * 260.0 - _drop_speed * 19.0) * delta
	_drop = clampf(_drop + _drop_speed * delta, -0.24, 0.05)
	_lead = lerpf(_lead, clampf(_turning * 0.13, -0.55, 0.55), 1.0 - exp(-delta * 9.0))
	tired = move_toward(tired, 1.0 if pace > 4.6 else (0.45 if pace > 2.6 else 0.0), delta * (0.10 if pace > 2.6 else 0.13))
	_breath = fposmod(_breath + delta * TAU * lerpf(0.23, 0.62, tired) / slow, TAU)
	_clock += delta
	# Whoever talks nods on the words that matter.
	_word = move_toward(_word, 1.0 if talking else 0.0, delta * 4.0)
	_next_beat -= delta
	if talking and _next_beat <= 0.0:
		_next_beat = randf_range(0.28, 1.15)
		_beat_speed += randf_range(22.0, 62.0)
	_beat_speed += (-_beat * 150.0 - _beat_speed * 15.0) * delta
	_beat += _beat_speed * delta
	var how: Array = BEARING.get(mood, [0.0, 0.0, 0.0, 0.0])
	for i in 4:
		_bearing[i] = lerpf(_bearing[i], how[i], 1.0 - exp(-delta * 4.5))
	return angle


func _tip(sk: Skeleton3D, bone: String, forward: float, left: float, turn := 0.0) -> void:
	var b: int = _bones[bone]
	if b < 0:
		return
	var p := sk.get_bone_global_pose(b)
	p.basis = Basis(Vector3.UP, deg_to_rad(turn) * _weight) * Basis(Vector3.RIGHT, deg_to_rad(forward) * _weight) * Basis(Vector3.BACK, deg_to_rad(-left) * _weight) * p.basis
	sk.set_bone_global_pose(b, p)


func _lay_it_on(sk: Skeleton3D, stands: bool) -> void:
	var hips := sk.get_bone_global_pose(_bones["Hips"])
	if stands:
		var high := hips.origin.y
		hips.origin += Vector3(tan(deg_to_rad(_lean.y * 0.45)) * high, _drop + _sunk, tan(deg_to_rad(_lean.x * 0.30)) * high) * _weight
		sk.set_bone_global_pose(_bones["Hips"], hips)
	var k := 1.0 if stands else 0.35
	var air := sin(_breath)
	var deep := lerpf(0.55, 2.3, tired)
	var laugh := 0.0
	if mood == "laugh" or clip == "laugh":
		laugh = absf(sin(_clock * 15.0)) * (0.5 + 0.5 * sin(_clock * 1.7)) * 1.8
	var hang := tired * 5.0 if pace < 2.0 else 0.0                                # hands on knees, nearly
	var drift := (sin(_clock * 0.61) * 0.6 + sin(_clock * 0.97 + 1.3) * 0.4) * sway        # nobody is ever quite still
	var turn := rad_to_deg(_lead)
	_tip(sk, "Hips", _lean.x * 0.30 * k, _lean.y * 0.45 * k, turn * -0.10 * k)
	_tip(sk, "Spine", _lean.x * 0.35 * k + _bearing[0] * 0.45 + hang * 0.5, _lean.y * 0.25 * k + drift * 0.5, turn * 0.10)
	_tip(sk, "Chest", _lean.x * 0.35 * k + _bearing[0] * 0.55 + hang * 0.5 - air * deep + laugh, _lean.y * 0.15 * k, turn * 0.20)
	var up := _bearing[3] + air * deep * 0.9 + laugh * 1.4
	_tip(sk, "Shoulder_L", 0.0, -up)
	_tip(sk, "Shoulder_R", 0.0, up)
	# The head stays level while the rest of them leans, and gets there first when they turn.
	var say := (sin(_clock * 2.3) * 1.4 + sin(_clock * 3.7 + 0.8) * 0.9) * sway
	_tip(sk, "Neck", -_lean.x * 0.40 * k + _bearing[1] * 0.4 + air * deep * 0.5, -_lean.y * 0.35 * k + _bearing[2] * 0.4, turn * 0.25)
	_tip(sk, "Head", -_lean.x * 0.35 * k + _bearing[1] * 0.6 + air * deep * 0.3 + _beat * _word - hang * 0.8, -_lean.y * 0.25 * k + _bearing[2] * 0.6 + drift + say * _word * 0.7, turn * 0.40 + say * _word * 1.1)


func _clear_steps() -> void:
	_marks.clear()
	_last_step.clear()
	_closing = 1.0
	_offset["_L"] = Vector3.ZERO
	_offset["_R"] = Vector3.ZERO
	_pivot = 1.0


## In a turn on the spot the inside foot steps round first and the other follows.
## During a stride, hold the planted foot still through changes of speed and direction.
func _step(sk: Skeleton3D, feet: Dictionary, angle: float, delta: float) -> void:
	if clip in Actor.STRIDES and anim.current_animation == clip:
		_pivot = 1.0
		# A last small step up to a doorstep should cover only the distance
		# travelled, even when the walk cycle is already at its slowest.
		var reach := 1.0
		if clip == "walk":
			reach = clampf(pace / maxf(walk_pace * anim.speed_scale, 0.01), 0.15, 1.0)
		_reach = reach if _closing > 0.0 else lerpf(_reach, reach, 1.0 - exp(-delta * 24.0))
		_closing = 0.0
		var phase := anim.current_animation_position / anim.current_animation_length
		for n: String in feet:
			feet[n] = _support(sk, feet[n], n, fposmod(phase + (0.5 if n == "_R" else 0.0), 1.0), delta)
			_last_step[n] = feet[n]
		_first = "_L" if _last_step["_L"].origin.y > _last_step["_R"].origin.y else "_R"
		return
	if not clip in Actor.STANCES:
		_clear_steps()
		return
	_marks.clear()
	if _closing < 1.0:
		if _closing == 0.0:
			# As the planted leg catches the last of the weight, the chest carries on.
			var force := smoothstep(0.75, 11.0, -_lean.x)
			jolt(0.50 * force, 62.0 * force)
		_closing = minf(1.0, _closing + delta / (0.32 * clampf(slow, 0.85, 1.2)))
		for n: String in feet:
			_offset[n] = Vector3.ZERO
			var t := smoothstep(0.0, 0.58, _closing) if n == _first else smoothstep(0.36, 1.0, _closing)
			var foot := _last_step[n].interpolate_with(feet[n], t)
			var gap := _last_step[n].origin.distance_to((feet[n] as Transform3D).origin)
			foot.origin.y += minf(0.06, gap * 0.25) * sin(PI * t)
			feet[n] = foot
		return
	if _pivot >= 1.0 and absf(angle) > delta * 0.65:
		_first = "_L" if angle > 0 else "_R"
		_pivot_yaw = 0.0
		_pivot = 0.0
	_pivot_yaw = clampf(_pivot_yaw + angle, -0.95, 0.95)
	_pivot = minf(1.0, _pivot + delta / (0.34 * clampf(slow, 0.85, 1.2)))
	for n: String in feet:
		var foot: Transform3D = feet[n]
		if _pivot < 1.0:
			var t := clampf(_pivot * 2.0 - (0.0 if n == _first else 1.0), 0.0, 1.0)
			var lag := Basis(Vector3.UP, -_pivot_yaw * (1.0 - smoothstep(0.0, 1.0, t)))
			foot.origin = lag * foot.origin
			foot.origin.y += 0.055 * sin(PI * t) * smoothstep(0.05, 0.55, absf(_pivot_yaw))
			foot.basis = lag * foot.basis
		feet[n] = foot


## Recover the point the animator placed on the ground, accounting for the roll
## over heel and ball in Figure.foot_goal. Pinning the ankle itself arrests that roll.
func _support(sk: Skeleton3D, foot: Transform3D, n: String, phase: float, delta: float) -> Transform3D:
	var rest := sk.get_bone_global_rest(_bones["Foot" + n])
	var turn := foot.basis * rest.basis.inverse()
	var pivot := sk.get_bone_global_rest(_bones["Toes" + n]).origin - rest.origin
	pivot.y = 0.0
	if turn.z.y >= 0.0:
		pivot = Vector3.FORWARD * 0.045 * sk.get_bone_global_rest(_bones["UpperLeg" + n]).origin.y / 0.859
	var heading := Basis(Vector3.UP, atan2(turn.z.x, turn.z.z))
	var arm := pivot - Vector3.UP * rest.origin.y
	var roll := heading * pivot - turn * arm
	var sole := foot.origin - roll
	if clip == "walk" and _reach < 0.999:
		# Shorten the sweep around the point of contact. Rolling the ankle
		# less as well prevents a tiny shuffle from becoming a high step.
		sole.z *= _reach
		sole.y *= lerpf(0.55, 1.0, _reach)
		turn = heading.slerp(turn.orthonormalized(), lerpf(0.38, 1.0, _reach))
		foot.basis = turn * rest.basis
		foot.origin = sole + heading * pivot - turn * arm
	foot.origin.y -= clampf(sole.y, -0.025, 0.0)   # a blend between two poses can sink the sole
	var x := sk.global_transform
	# Individual walks have a longer or shorter stance. Release as the
	# sole rises, with a little hysteresis across interpolated keys.
	var support := 0.71 if clip == "walk" else (0.24 if clip == "sprint" else 0.28)
	if phase < support and sole.y < (0.008 if _marks.has(n) else 0.004):
		if not _marks.has(n):
			_marks[n] = x * (sole + _offset[n])
		var shift := x.affine_inverse() * _marks[n] - sole
		shift.y = 0.0
		_offset[n] = _offset[n].move_toward(shift.limit_length(0.10), delta * 1.6)
	else:
		_marks.erase(n)
		_offset[n] *= exp(-delta * 22.0)
	foot.origin += _offset[n]
	return foot


## How high the ground is under each foot, as far as that is any of their business.
func _find_the_ground(sk: Skeleton3D, feet: Dictionary, delta: float) -> void:
	var x := sk.global_transform
	var here := x.origin
	var minds := false
	if not feet.is_empty() and here.y > -50.0:
		minds = absf(Land.floor_at(here.x, here.z) - here.y) < 0.09                # not on a jetty, a lake or a chair
	_feet = move_toward(_feet, 1.0 if minds else 0.0, delta * 6.0)
	var lowest := 0.0
	for n: String in _under:
		var high := 0.0
		if minds:
			var p := x * (feet[n] as Transform3D).origin
			high = clampf(Land.floor_at(p.x, p.z) - here.y, -REACH, REACH)
		_under[n] = lerpf(_under[n], high, 1.0 - exp(-delta * 16.0))
		lowest = minf(lowest, _under[n])
	_sunk = lerpf(_sunk, lowest * 0.85 * _feet, 1.0 - exp(-delta * 12.0))


## Hip, knee and ankle: the foot goes back to where the clip had it, on the real ground.
func _plant(sk: Skeleton3D, n: String, was: Transform3D) -> void:
	var up: int = _bones["UpperLeg" + n]
	var lo: int = _bones["LowerLeg" + n]
	var ft: int = _bones["Foot" + n]
	var size := maxf(sk.global_basis.y.length(), 0.01)
	var goal := was.origin + Vector3.UP * _under[n] * _feet / size
	var hip := sk.get_bone_global_pose(up)
	var knee := sk.get_bone_global_pose(lo)
	var ankle := sk.get_bone_global_pose(ft)
	if ankle.origin.distance_squared_to(goal) > 0.000001:
		var a := knee.origin - hip.origin
		var b := ankle.origin - knee.origin
		var l1 := a.length()
		var l2 := b.length()
		var to := goal - hip.origin
		var far := clampf(to.length(), absf(l1 - l2) + 0.01, (l1 + l2) * 0.9985)
		to = to.normalized()
		# Keep the original knee plane when a turn shifts the ankle across the body.
		var axis := (ankle.origin - hip.origin).normalized()
		var bend := a - axis * a.dot(axis)
		bend -= to * bend.dot(to)
		bend = bend.normalized() if bend.length_squared() > 0.000004 else (Vector3.BACK - to * to.z).normalized()
		var q := (l1 * l1 - l2 * l2 + far * far) / (2.0 * far)
		var k := to * q + bend * sqrt(maxf(0.0, l1 * l1 - q * q))
		hip.basis = Basis(Quaternion(a.normalized(), k.normalized())) * hip.basis
		sk.set_bone_global_pose(up, hip)
		knee = sk.get_bone_global_pose(lo)
		var now := sk.get_bone_global_pose(ft).origin - knee.origin
		knee.basis = Basis(Quaternion(now.normalized(), (to * far - k).normalized())) * knee.basis
		sk.set_bone_global_pose(lo, knee)
		ankle = sk.get_bone_global_pose(ft)
	# The sole lies down on the slope while it is on the floor, and lets go of it on the way up.
	var flat := was.basis
	var low := _feet * (1.0 - smoothstep(0.10, 0.20, was.origin.y))
	if low > 0.01:
		var p := sk.global_transform * goal
		var slope := sk.global_basis.orthonormalized().inverse() * Land.normal(p.x, p.z)
		if slope.y > 0.72:
			flat = Basis(Quaternion.IDENTITY.slerp(Quaternion(Vector3.UP, slope), low)) * flat
	ankle.basis = flat
	sk.set_bone_global_pose(ft, ankle)
