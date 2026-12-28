class_name Tresses
extends SkeletonModifier3D
## Hair that has weight. Long hair hangs, lags behind when somebody sets off, swings
## round when they turn, lies down on the shoulders and settles. Short hair does the
## same at its tips only (`toss`, in hair.gdshader and its friends).
##
## Every plait, tail or fall is a row of points on strings of fixed length. They move in
## small steps of the same size, so it looks the same on slow and fast computers. Near
## the root hair still knows which way it was combed; further down only weight counts.

const STEP := 1.0 / 90.0
const PULL := 9.8                       ## metres a second, every second
const AIR := 2.6                        ## how quickly a swing dies down
const COMBED := [26.0, 7.0, 2.6, 1.2, 0.7]    ## how firmly each piece keeps to its way, from the root down
const BEND := 1.25                      ## radians one piece can turn away from the one before
const THICK := 0.016
const FAR := 30.0

## What hair lies down on: bone, radius, from where to where along the bone.
const BODY := [["Head", 0.112, 0.055, 0.12], ["Neck", 0.056, 0.0, 1.0], ["Chest", 0.112, 0.0, 0.8], ["Spine", 0.105, 0.0, 1.0],
	["UpperArm_L", 0.052, 0.0, 1.0], ["UpperArm_R", 0.052, 0.0, 1.0]]

## How many layers of hair, from how near. The first number is the distance through an ordinary lens.
const LAYERS := [[2.7, 12, 0.60], [5.0, 6, 0.76], [9.0, 3, 0.95], [INF, 1, 1.25]]
static var most := 12                   ## what this computer can manage: Settings
static var _coats := {}

var soft := 1.0                         ## how far they swing
var _chains: Array[Dictionary] = []
var _shapes: Array[Dictionary] = []
var _heads: Array[MeshInstance3D] = []
var _head := -1
var _fresh := true
var _left := 0.0
var _was := Vector3.INF
var _went := Vector3.ZERO
var _toss := Vector3.ZERO
var _tossing := Vector3.ZERO
var _clock := randf() * 60.0
var _asleep := false
var _fine: MeshInstance3D = null
var _coat := -1


func set_up(sk: Skeleton3D, meshes: Array[MeshInstance3D]) -> void:
	_head = sk.find_bone("Head")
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
	for a: Array in BODY:
		var b := sk.find_bone(a[0])
		if b >= 0:
			var size := 0.1
			for k in sk.get_bone_children(b):
				var n := sk.get_bone_name(k)
				if not (n.begins_with("Hair") or n.begins_with("Skirt") or n.begins_with("Brow")):
					size = maxf(0.04, sk.get_bone_rest(k).origin.y)
					break
			if a[0] == "Head":
				size = 1.0
			_shapes.append({"bone": b, "r": a[1], "a": Vector3(0, size * a[2], 0), "b": Vector3(0, size * a[3], 0)})
	for stem: String in long:
		var c := {"bones": [] as Array[int], "size": [] as Array[float], "way": [] as Array[Vector3], "x": [] as Array[Vector3], "old": [] as Array[Vector3], "room": []}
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
			var at := sk.get_bone_global_rest(c.bones[i]) * tip
			var room: Array[float] = []              # nothing is pushed further than it was combed
			for s in _shapes:
				var rest := sk.get_bone_global_rest(s.bone)
				room.append(minf(s.r + THICK, at.distance_to(Geometry3D.get_closest_point_to_segment(at, rest * (s.a as Vector3), rest * (s.b as Vector3))) * 0.98))
			c.room.append(room)
			c.x.append(Vector3.ZERO)
			c.old.append(Vector3.ZERO)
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
			_show(sk, Vector3.ZERO)
		return
	_asleep = false
	_clock += delta
	delta = minf(delta, 0.1)
	var world := sk.global_transform
	var size := world.basis.get_scale().y
	var head := world * sk.get_bone_global_pose(_head).origin
	if _was == Vector3.INF or head.distance_to(_was) > 0.6 + 8.0 * delta:
		_fresh = true
	if _fresh:
		_was = head
		_went = Vector3.ZERO
		_toss = Vector3.ZERO
		_tossing = Vector3.ZERO
		_left = 0.0
	var air := _wind()
	_tips(sk, head, delta, air)
	_was = head
	if _chains.is_empty():
		return
	# Where the body is now, in the world.
	var from: Array[Vector3] = []
	var to: Array[Vector3] = []
	for s in _shapes:
		var g := world * sk.get_bone_global_pose(s.bone)
		from.append(g * (s.a as Vector3))
		to.append(g * (s.b as Vector3))
	_left += delta
	var steps := mini(int(_left / STEP), 9)
	_left = minf(_left - steps * STEP, STEP)
	for c in _chains:
		_swing(sk, c, world, size, steps, air, from, to)
	_fresh = false


## More hair for whoever is near.
func _dress(away: float) -> void:
	var want := 0
	while away > (LAYERS[want][0] as float) * (1.08 if want == _coat else 1.0):
		want += 1
	if want == _coat:
		return
	_coat = want
	_fine.set_surface_override_material(0, coat(mini(LAYERS[want][1], most), LAYERS[want][2]))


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


func _wind() -> Vector3:
	var gust := 0.5 + 0.5 * sin(_clock * 0.9) * sin(_clock * 0.37 + 1.0)
	return Vector3(0.8, 0.0, 0.45) * (0.10 + 0.55 * gust) + Vector3(sin(_clock * 2.3), 0.0, cos(_clock * 1.9)) * 0.10


func _swing(sk: Skeleton3D, c: Dictionary, world: Transform3D, size: float, steps: int, air: Vector3, from: Array[Vector3], to: Array[Vector3]) -> void:
	var bones: Array[int] = c.bones
	var n := bones.size()
	var x: Array[Vector3] = c.x
	var old: Array[Vector3] = c.old
	var parent := world.basis.orthonormalized() * sk.get_bone_global_pose(sk.get_bone_parent(bones[0])).basis.orthonormalized()
	var root := world * (sk.get_bone_global_pose(sk.get_bone_parent(bones[0])) * sk.get_bone_rest(bones[0]).origin)
	if _fresh:
		var b := parent
		var p := root
		for i in n:
			b = b * sk.get_bone_rest(bones[i]).basis.orthonormalized()
			p += b * (c.way[i] as Vector3) * (c.size[i] as float) * size
			x[i] = p
			old[i] = p
		c.root = root
		c.parent = parent.get_rotation_quaternion()
		steps = maxi(steps, 1)
	var root_was: Vector3 = c.root
	var parent_was: Quaternion = c.parent
	var parent_now := parent.get_rotation_quaternion()
	var keeps := exp(-AIR * STEP / maxf(soft, 0.4))
	for k in steps:
		var t := float(k + 1) / steps
		var before := root_was.lerp(root, t)
		var turned := parent_was.slerp(parent_now, t)
		for i in n:
			var dir_rest := turned * sk.get_bone_rest(bones[i]).basis.get_rotation_quaternion() * (c.way[i] as Vector3)
			var long: float = (c.size[i] as float) * size
			var now := x[i]
			var v := (now - old[i]) * keeps
			var p := now + v + (Vector3.DOWN * PULL + air * (0.5 + i * 0.35)) * STEP * STEP
			var d := (p - before).normalized()
			var pull := 1.0 - exp(-float(COMBED[mini(i, COMBED.size() - 1)]) * STEP)
			d = d.lerp(dir_rest, pull).normalized()
			var off := d.angle_to(dir_rest)
			if off > BEND:
				d = dir_rest.slerp(d, BEND / off).normalized() if off < 3.1 else dir_rest
			p = before + d * long
			for s in _shapes.size():                       # out of the shoulders, the back and the head
				var room: float = (c.room[i][s] as float) * size
				var close := Geometry3D.get_closest_point_to_segment(p, from[s], to[s])
				var gap := p - close
				var l := gap.length()
				if l < room and l > 0.0001:
					p = close + gap * (room / l)
					now = now.lerp(p, 0.25)                    # cloth holds on to hair a little
			d = (p - before).normalized()
			p = before + d * long
			old[i] = now
			x[i] = p
			turned = Quaternion(dir_rest, d) * turned * sk.get_bone_rest(bones[i]).basis.get_rotation_quaternion() if dir_rest.dot(d) > -0.999 else turned
			before = p
	if steps > 0:
		c.root = root
		c.parent = parent_now
	# Turn the bones so that they lie along the points. Between two steps everything goes along with the root.
	var slip := root - (c.root as Vector3)
	var q := parent_now
	var at := root
	for i in n:
		var rest := sk.get_bone_rest(bones[i]).basis.get_rotation_quaternion()
		var own := q * rest
		var want := (x[i] + slip - at).normalized()
		var is_now := own * (c.way[i] as Vector3)
		var turn := Quaternion(is_now, want) if is_now.dot(want) > -0.999 else Quaternion.IDENTITY
		var full := (turn * own).normalized()
		sk.set_bone_pose_rotation(bones[i], (q.inverse() * full).normalized())
		q = full
		at = x[i] + slip


## Short hair: the tips come after the head, and overshoot when it stops.
func _tips(sk: Skeleton3D, head: Vector3, delta: float, air: Vector3) -> void:
	if _heads.is_empty():
		return
	var speed := (head - _was) / delta
	var push := (speed - _went).limit_length(3.0)
	_went = speed
	var n := maxi(1, ceili(delta / STEP))
	var h := delta / n
	var aim := -speed.limit_length(6.0) * 0.0030 + air * 0.006
	_tossing -= push * 0.16
	for _i in n:
		_tossing += (aim - _toss) * 230.0 * h
		_tossing *= exp(-9.0 / maxf(soft, 0.4) * h)
		_toss += _tossing * h
	_toss = _toss.limit_length(0.030)
	_show(sk, sk.global_transform.basis.inverse() * _toss)


func _show(_sk: Skeleton3D, v: Vector3) -> void:
	for m in _heads:
		m.set_instance_shader_parameter("toss", v)
