class_name Walker
extends Node
## Legs for anybody who is not the player: walks an Actor or a Critter along a way,
## keeps their feet on the ground and turns them where they are going.

signal arrived

var body: Node3D                        ## an Actor or a Critter
var pace := 1.45
var path := PackedVector3Array()
var end_yaw: Variant = null
var lift := 0.0                         ## metres above the ground, for owls and seats
var water := false                       ## walks on the lake, as some people can in the end
var end_y: Variant = null               ## height of the floor at the end of the way, if it is not the ground
var _i := 0
var _speed := 0.0
var _turning := false


static func of(who: Node3D, how_fast := 1.45) -> Walker:
	var w := Walker.new()
	w.body = who
	w.pace = how_fast
	w.name = "Walker"
	who.add_child(w)
	return w


func go(to: Vector3, yaw: Variant = null, how_fast := -1.0) -> void:
	path = Ways.walk(body.global_position, to)
	_i = 0
	end_yaw = yaw
	end_y = null
	_turning = false
	if how_fast > 0.0:
		pace = how_fast


## Straight there, for swimmers, flyers and short steps.
func go_straight(to: Vector3, yaw: Variant = null, how_fast := -1.0) -> void:
	path = PackedVector3Array([to])
	_i = 0
	end_yaw = yaw
	end_y = null
	_turning = false
	if how_fast > 0.0:
		pace = how_fast


func halt() -> void:
	path = PackedVector3Array()
	end_yaw = null
	_turning = false


func is_walking() -> bool:
	return not path.is_empty() or _turning


func length_left() -> float:
	var d := 0.0
	var p := body.global_position
	for k in range(_i, path.size()):
		d += Vector2(path[k].x - p.x, path[k].z - p.z).length()
		p = path[k]
	return d


func _process(delta: float) -> void:
	if path.is_empty():
		_speed = move_toward(_speed, 0.0, delta * 7.0)
		body.speed = _speed
		if _turning and body.turn_to(end_yaw, delta):
			_turning = false
			arrived.emit()
		return
	var p := body.global_position
	var to := path[_i]
	var flat := Vector3(to.x - p.x, 0, to.z - p.z)
	var dist := flat.length()
	var last := _i == path.size() - 1
	if dist < (0.06 if last else 0.34):
		_i += 1
		if _i >= path.size():
			path = PackedVector3Array()
			_turning = end_yaw != null
			if not _turning:
				arrived.emit()
		return
	var want := pace
	if last:
		want = minf(pace, maxf(0.35, dist * 2.6))
	var ahead := Vector3(sin(body.rotation.y), 0, cos(body.rotation.y))
	var dir := flat / dist
	if body is Actor:
		# Turn on the supporting foot before setting off. At a sharp
		# corner, brake on approach instead of sliding round it sideways.
		if not last:
			var onward := path[_i + 1] - to
			onward.y = 0.0
			var corner := smoothstep(-0.2, 0.86, dir.dot(onward.normalized()))
			var through := pace * lerpf(0.16, 1.0, corner)
			want = minf(want, sqrt(through * through + 10.0 * maxf(0.0, dist - 0.34)))
		want *= smoothstep(0.12, 0.89, ahead.dot(dir))
	else:
		want *= clampf(0.35 + 0.65 * ahead.dot(dir), 0.25, 1.0)
	_speed = move_toward(_speed, want, delta * 5.0)
	body.speed = _speed
	body.turn_to(atan2(dir.x, dir.z), delta)
	p += dir * minf(_speed * delta, dist)
	var floor_ := Land.floor_at(p.x, p.z) + lift
	if water:
		floor_ = maxf(floor_, 0.01)
	if last and end_y != null and dist < 1.0:
		floor_ = maxf(floor_, end_y) if dist > 0.3 else float(end_y)
	p.y = lerpf(p.y, floor_, 1.0 - exp(-delta * 18.0))
	body.global_position = p
