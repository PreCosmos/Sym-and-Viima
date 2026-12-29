class_name Tresses
extends SkeletonModifier3D
## Hair that has weight. Long hair hangs, lags behind when somebody sets off, swings
## round when they turn, lies down on the shoulders and settles. Short hair does the
## same at its tips only (`toss`, in hair.gdshader and its friends).
##
## Every plait, tail or fall is a row of points on strings of fixed length. They move in
## short substeps, with velocities in metres per second even between physics ticks. Near
## the root hair still knows which way it was combed; further down only weight counts.

const STEP := 1.0 / 120.0
const PULL := 9.8                       ## metres a second, every second
const COMBED := [2050.0, 570.0, 225.0, 108.0, 64.0]    ## angular spring stiffness, from root to tip
const THICK := 0.016
const FAR := 30.0
static var breeze := Vector3(0.94, 0.0, -0.34) * 0.34     ## CPU counterpart of the valley wind, set by Weather
static var gust_time := 0.0

## Capsules between named joints, radius and fraction of the bone covered.
const BODY := [["Head", "", 0.112, 0.055, 0.12], ["Neck", "Head", 0.056, 0.0, 1.0],
	["Chest", "Neck", 0.112, 0.0, 0.8], ["Spine", "Chest", 0.105, 0.0, 1.0], ["Hips", "Spine", 0.122, -0.15, 0.45],
	["Shoulder_L", "UpperArm_L", 0.063, 0.15, 1.0], ["Shoulder_R", "UpperArm_R", 0.063, 0.15, 1.0],
	["UpperArm_L", "LowerArm_L", 0.052, 0.0, 1.0], ["UpperArm_R", "LowerArm_R", 0.052, 0.0, 1.0],
	["LowerArm_L", "Hand_L", 0.038, 0.0, 1.0], ["LowerArm_R", "Hand_R", 0.038, 0.0, 1.0]]

## How many layers of hair, from how near. The first number is the distance through an ordinary lens.
const LAYERS := [[1.55, 24, 0.23], [2.7, 12, 0.36], [5.0, 6, 0.55], [9.0, 3, 0.80], [INF, 1, 1.10]]
static var most := 24                   ## what this computer can manage: Settings
static var _coats := {}

var soft := 1.0                         ## how far they swing
var _chains: Array[Dictionary] = []
var _shapes: Array[Dictionary] = []
var _heads: Array[MeshInstance3D] = []
var _head := -1
var _crown := Vector3.ZERO
var _head_size := 1.0
var _fresh := true
var _from: Array[Vector3] = []
var _to: Array[Vector3] = []
var _was := Vector3.INF
var _went := Vector3.ZERO
var _flow := Vector3.ZERO
var _toss := Vector3.ZERO
var _tossing := Vector3.ZERO
var _asleep := false
var _fine: MeshInstance3D = null
var _coat := -1
var _layers := 0
var _thinning := Vector3.ZERO


func set_up(sk: Skeleton3D, meshes: Array[MeshInstance3D]) -> void:
	_head = sk.find_bone("Head")
	var head := sk.get_bone_global_rest(_head)
	_head_size = clampf(head.origin.y / 1.45, 0.78, 1.16)
	# Measure the back of the crown so a quick turn or nod moves the fringe too.
	_crown = head.basis.inverse() * Vector3(0, 0.12, -0.074) * _head_size
	for m in meshes:
		if m.name in [&"Hair", &"Strands"]:
			_heads.append(m)
		if m.name == &"Strands":
			_fine = m
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF       # the locks underneath do that
	var long := {}
	for b in sk.get_bone_count():
		var n := sk.get_bone_name(b)
		if n.begins_with("Hair") and n.right(1).is_valid_int():
			long[n.left(-1)] = maxi(long.get(n.left(-1), 0), int(n.right(1)))
	if long.is_empty():
		return
	var span := sk.get_bone_global_rest(sk.find_bone("UpperArm_L")).origin.x
	var width := clampf(span / 0.17, 0.70, 1.35)
	# Resolve loose sleeves first. The head and torso keep priority in a tight fold.
	for j in range(BODY.size() - 1, -1, -1):
		var a: Array = BODY[j]
		var b := sk.find_bone(a[0])
		var along := Vector3.UP * _head_size
		if a[1] != "":
			along = sk.get_bone_rest(sk.find_bone(a[1])).origin
		var radius: float = a[2] * (_head_size if b == _head else width)
		_shapes.append({"bone": b, "r": radius, "a": along * a[3], "b": along * a[4]})
	for stem: String in long:
		var c := {"bones": [] as Array[int], "size": [] as Array[float], "way": [] as Array[Vector3], "rest": [] as Array[Quaternion],
			"x": [] as Array[Vector3], "velocity": [] as Array[Vector3], "room": []}
		for i in range(1, long[stem] + 1):
			c.bones.append(sk.find_bone(stem + str(i)))
		for i in c.bones.size():
			var tip := Vector3(0, 0.12, 0)
			if i + 1 < c.bones.size():
				tip = sk.get_bone_rest(c.bones[i + 1]).origin
			elif i > 0:
				tip = Vector3(0, c.size[i - 1], 0)
			c.size.append(tip.length())
			c.way.append(tip.normalized())
			c.rest.append(sk.get_bone_rest(c.bones[i]).basis.get_rotation_quaternion())
			var at := sk.get_bone_global_rest(c.bones[i]) * tip
			var room: Array[float] = []              # nothing is pushed further than it was combed
			for s in _shapes:
				var rest := sk.get_bone_global_rest(s.bone)
				room.append(minf(s.r + THICK, at.distance_to(Geometry3D.get_closest_point_to_segment(at, rest * (s.a as Vector3), rest * (s.b as Vector3))) * 0.98))
			c.room.append(room)
			c.x.append(Vector3.ZERO)
			c.velocity.append(Vector3.ZERO)
		# Tied hair and the locks in front of the shoulders travel less than a loose fall.
		var front := sk.get_bone_global_rest(c.bones[0]).origin.z > head.origin.z + 0.018
		c.weight = 1.34 if stem == "HairT" else 1.16 if front else 1.0
		_chains.append(c)


## Forgets how it was moving, after a jump to another place.
func settle() -> void:
	_fresh = true


func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if _head < 0 or delta <= 0.0:
		return
	var eye := get_viewport().get_camera_3d()
	if eye and _fine:
		_dress(eye.global_position.distance_to(sk.global_transform * sk.get_bone_global_pose(_head).origin) * tan(deg_to_rad(eye.fov * 0.5)) / 0.4663)
	if eye == null or eye.global_position.distance_squared_to(sk.global_position) > FAR * FAR or not sk.is_visible_in_tree():
		if not _asleep:
			_asleep = true
			_fresh = true
			_show(Vector3.ZERO, Vector3.ZERO)
		return
	_asleep = false
	delta = minf(delta, 0.1)
	var world := sk.global_transform
	var size := world.basis.get_scale().y
	var head := world * (sk.get_bone_global_pose(_head) * _crown)
	var air := _wind(head)
	if _was == Vector3.INF or head.distance_to(_was) > 0.6 + 8.0 * delta:
		_fresh = true
	if _fresh:
		_was = head
		_went = Vector3.ZERO
		_toss = Vector3.ZERO
		_tossing = Vector3.ZERO
		_flow = air
	_tips(sk, head, delta, air)
	_was = head
	if _chains.is_empty():
		# Short hair only has shader tips. Keep their spring velocity on the next frame.
		_fresh = false
		return
	# Where the body is now, in the world.
	var from: Array[Vector3] = []
	var to: Array[Vector3] = []
	for s in _shapes:
		var g := world * sk.get_bone_global_pose(s.bone)
		from.append(g * (s.a as Vector3))
		to.append(g * (s.b as Vector3))
	if _fresh:
		_from = from
		_to = to
	# All locks see the same moving capsules. Interpolate them once per substep.
	var steps := maxi(1, ceili(delta / STEP))
	var starts: Array[Vector3] = []
	var ends: Array[Vector3] = []
	for k in steps:
		var t := float(k + 1) / steps
		for i in from.size():
			starts.append(_from[i].lerp(from[i], t))
			ends.append(_to[i].lerp(to[i], t))
	for c in _chains:
		_swing(sk, c, world, size, delta, steps, starts, ends)
	_from = from
	_to = to
	_fresh = false


## More hair for whoever is near.
func _dress(away: float) -> void:
	var want := 0
	var limit := clampi(most, 1, LAYERS[0][1])
	while want + 1 < LAYERS.size() and (away > (LAYERS[want][0] as float) * (1.08 if want == _coat else 1.0) or (LAYERS[want][1] as int) > limit * 1.5):
		want += 1
	var layers := mini(LAYERS[want][1], limit)
	if want != _coat or layers != _layers:
		_coat = want
		_layers = layers
		_fine.set_surface_override_material(0, coat(layers, LAYERS[want][2]))
	# Thin out the extra fibres and widen the survivors before dropping a pass.
	var thinning := Vector3.ZERO
	if want + 1 < LAYERS.size():
		var far: float = LAYERS[want][0]
		thinning = Vector3(LAYERS[want + 1][2], smoothstep(far * 0.78, far, away), LAYERS[want + 1][1])
	if thinning != _thinning:
		_thinning = thinning
		_fine.set_instance_shader_parameter(&"thinning", thinning)


## The same strands drawn several times, every time a little beside themselves.
static func coat(layers: int, slim: float) -> Material:
	var key := layers * 1000 + int(slim * 100.0)
	if not _coats.has(key):
		var next: Material = null
		for i in range(layers - 1, -1, -1):
			var m := (load("res://materials/strand.tres") as ShaderMaterial).duplicate() as ShaderMaterial
			m.set_shader_parameter("copy", float(i))
			m.set_shader_parameter("slim", slim)
			m.next_pass = next
			next = m
		_coats[key] = next
	return _coats[key]


## Neighbours in the same patch of wind feel the same gust pass.
func _wind(at: Vector3) -> Vector3:
	if at.y < -50.0:
		return Vector3.ZERO
	var t := gust_time
	var phase := t * 1.4 - at.dot(breeze.normalized()) * 0.65
	var gust := 0.92 + 0.31 * sin(phase) + 0.22 * sin(phase * 1.67 + at.z * 0.3)
	var eddy := Vector3(0.34, 0.0, 0.94) * sin(t * 2.4 + at.x) + Vector3.UP * sin(phase * 2.2) * 0.38
	return breeze * gust + eddy * breeze.length() * 0.18


func _swing(sk: Skeleton3D, c: Dictionary, world: Transform3D, size: float, delta: float, steps: int, from: Array[Vector3], to: Array[Vector3]) -> void:
	var bones: Array[int] = c.bones
	var n := bones.size()
	var x: Array[Vector3] = c.x
	var velocity: Array[Vector3] = c.velocity
	var rest: Array[Quaternion] = c.rest
	var way: Array[Vector3] = c.way
	var length: Array[float] = c.size
	var weight: float = c.weight
	var parent := world * sk.get_bone_global_pose(sk.get_bone_parent(bones[0]))
	var root := parent * sk.get_bone_rest(bones[0]).origin
	var rotation := parent.basis.get_rotation_quaternion()
	if _fresh:
		var b := rotation
		var p := root
		for i in n:
			b = b * rest[i]
			p += b * way[i] * length[i] * size
			x[i] = p
			velocity[i] = Vector3.ZERO
		c.root = root
		c.parent = rotation
	var root_was: Vector3 = c.root
	var parent_was: Quaternion = c.parent
	var travel := ((root - root_was) / delta).limit_length(10.0)
	var h := delta / steps
	for k in steps:
		var t := float(k + 1) / steps
		var before := root_was.lerp(root, t)
		var turned := parent_was.slerp(rotation, t)
		for i in n:
			var own := turned * rest[i]
			var combed := own * way[i]
			var long := length[i] * size
			var free := float(i + 1) / n
			var spring: float = COMBED[mini(i, COMBED.size() - 1)] * weight / maxf(0.5, soft)
			# Dampen relative to the moving scalp. A steady walk is not a continuous acceleration.
			var drag := 0.68 * sqrt(spring) + velocity[i].distance_to(travel) * 1.15
			var v := travel.lerp(velocity[i], exp(-drag * h))
			var force := Vector3.DOWN * PULL + _flow * (1.3 + 5.0 * free) / weight
			var p := x[i] + v * h + force * h * h
			var d := (p - before).normalized().lerp(combed, spring * h * h).normalized()
			var bend := lerpf(0.50, 1.12, free) / weight
			var off := d.angle_to(combed)
			if off > bend:
				d = combed.slerp(d, bend / off).normalized() if off < 3.1 else combed
			var free_dir := d
			d = _contact(before, d, long, c.room[i], size, k * _shapes.size(), from, to)
			p = before + d * long
			# A long fall spreads out against the floor when its owner sits down.
			if p.y < world.origin.y + 0.04:
				var floor_y := world.origin.y
				if floor_y > -50.0:
					floor_y = minf(floor_y, Land.floor_at(p.x, p.z))
				var up := clampf((floor_y + THICK * size - before.y) / long, -1.0, 1.0)
				if up > d.y:
					var flat := d.slide(Vector3.UP).normalized()
					if flat.is_zero_approx():
						flat = -world.basis.z.normalized()
					d = Vector3.UP * up + flat * sqrt(maxf(0.0, 1.0 - up * up))
					p = before + d * long
			var slide := ((p - x[i]) / h - travel).limit_length(6.5)
			velocity[i] = travel + slide * (exp(-12.0 * h) if d != free_dir else 1.0)
			x[i] = p
			var turn := Quaternion(combed, d) if combed.dot(d) > -0.999 else Quaternion.IDENTITY
			var full := (turn * own).normalized()
			if k == steps - 1:
				sk.set_bone_pose_rotation(bones[i], (turned.inverse() * full).normalized())
			turned = full
			before = p
	c.root = root
	c.parent = rotation


## Intersect a tangent plane on the capsule with a sphere centred on the previous joint.
## This preserves the length even when a sleeve presses hair against a shoulder.
func _contact(before: Vector3, d: Vector3, long: float, radii: Array[float], size: float, start: int, from: Array[Vector3], to: Array[Vector3]) -> Vector3:
	var p := before + d * long
	for _pass in 2:
		var clear := true
		for s in radii.size():
			var room := radii[s] * size
			var close := Geometry3D.get_closest_point_to_segment(p, from[start + s], to[start + s])
			if p.distance_squared_to(close) >= room * room - 0.000001:
				continue
			var out := (p - close).normalized()
			if out.is_zero_approx():
				continue
			var dot := clampf((room - out.dot(before - close)) / long, -1.0, 1.0)
			var across := d.slide(out).normalized()
			if across.is_zero_approx():
				continue
			d = out * dot + across * sqrt(maxf(0.0, 1.0 - dot * dot))
			p = before + d * long
			clear = false
		if clear:
			break
	return d


## Short hair responds to the speed of the crown and to the air moving past it.
## Shader wind is dimensionless, in model space. Toss is a displacement in metres.
func _tips(sk: Skeleton3D, head: Vector3, delta: float, air: Vector3) -> void:
	if _heads.is_empty():
		return
	var speed := _went.lerp(((head - _was) / delta).limit_length(10.0), 1.0 - exp(-delta * 27.0))
	var push := (speed - _went).limit_length(3.0)
	_went = speed
	var relative := (air - speed * Vector3(0.20, 0.085, 0.20)).limit_length(2.0)
	_flow = _flow.lerp(relative, 1.0 - exp(-delta * 12.0))
	var n := maxi(1, ceili(delta / STEP))
	var h := delta / n
	var aim := _flow * 0.0085
	_tossing -= push * 0.12
	for _i in n:
		_tossing += (aim - _toss) * 325.0 * h
		_tossing *= exp(-13.0 / maxf(soft, 0.4) * h)
		_toss += _tossing * h
	# Long locks already carry most of the motion on their bones.
	_toss = _toss.limit_length(0.023)
	var local := sk.global_basis.orthonormalized().inverse()
	var amount := _head_size * (1.0 if _chains.is_empty() else 0.55)
	_show(local * _toss * amount, local * _flow)


func _show(toss: Vector3, air: Vector3) -> void:
	for m in _heads:
		m.set_instance_shader_parameter("toss", toss)
		m.set_instance_shader_parameter("hair_wind", air)
