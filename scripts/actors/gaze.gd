class_name Gaze
extends SkeletonModifier3D
## Turns somebody towards a point: the eyes first, then the head and the neck, and for
## anything further round the chest and the back come along. Nobody looks over their
## shoulder with their shoulders standing still.

var target: Variant = null              ## a point in the world, or null
var eager := 5.0                        ## how quickly they turn
var eyes := Vector2.ZERO                ## what is left over for the eyes, -1..1
var leapt := false                      ## they have just turned to something else (see Actor: that is when people blink)
var _now := Vector2.ZERO
var _was := Vector2.ZERO
var _dart := Vector2.ZERO               # eyes are never still, not even when they look at one thing
var _next := 0.0
var _weight := 0.0
var whole := 0.0                        ## 1: the back may turn too (standing about with free hands)
var _whole := 0.0
var _neck := -1
var _chest := -1
var _spine := -1
var _head := -1


func _process_modification_with_delta(delta: float) -> void:
	var sk := get_skeleton()
	if _head < 0:
		_neck = sk.find_bone("Neck")
		_chest = sk.find_bone("Chest")
		_spine = sk.find_bone("Spine")
		_head = sk.find_bone("Head")
	var pose := sk.get_bone_global_pose(_head)
	var ahead := pose.basis.orthonormalized() * sk.get_bone_global_rest(_head).basis.orthonormalized().inverse() * Vector3.BACK
	var is_at := Vector2(atan2(ahead.x, ahead.z), asin(clampf(ahead.y, -1.0, 1.0)))
	var want := Vector2.ZERO
	var on := 0.0
	if target != null:
		var d: Vector3 = sk.global_transform.affine_inverse() * (target as Vector3) - (pose.origin + ahead * 0.05 + Vector3.UP * 0.06)
		var to := Vector2(atan2(d.x, d.z), atan2(d.y, Vector2(d.x, d.z).length()))
		if absf(to.x) < 2.0:
			want = Vector2(clampf(to.x, -1.15, 1.15), clampf(to.y, -0.65, 0.55)) - is_at
			on = 1.0
	_weight = move_toward(_weight, on, delta * eager * 0.6)
	if on > 0.0 and want.distance_squared_to(_was) > 0.16:
		leapt = true
	_was = want
	_next -= delta
	if _next <= 0.0:
		_next = randf_range(0.5, 2.4)
		_dart = Vector2(randf_range(-0.16, 0.16), randf_range(-0.09, 0.09)) if randf() < 0.7 else Vector2.ZERO
	_now = _now.lerp(want, 1.0 - exp(-delta * eager))
	var turn := _now * _weight * 0.86
	eyes = Vector2(clampf(_now.x * 0.5 + (want.x - _now.x) * 1.6, -1.0, 1.0), clampf(_now.y * 0.5 + (want.y - _now.y) * 1.6, -1.0, 1.0)) * _weight + _dart * (0.6 if target != null else 1.0)
	if turn.length_squared() < 0.00001:
		return
	_whole = move_toward(_whole, whole, delta * 2.0)
	var far := smoothstep(0.15, 0.75, absf(turn.x)) * _whole
	for part: Array in [[_spine, 0.15 * far, 0.0], [_chest, 0.23 * far, 0.10 * _whole], [_neck, 0.38 - 0.14 * far, 0.38 - 0.04 * _whole], [_head, 0.62 - 0.24 * far, 0.62 - 0.06 * _whole]]:
		var b: int = part[0]
		if b < 0:                           # animals have no chest of that name
			continue
		var p := sk.get_bone_global_pose(b)
		p.basis = Basis(Vector3.UP, turn.x * part[1]) * Basis(Vector3.RIGHT, -turn.y * part[2]) * p.basis
		sk.set_bone_global_pose(b, p)
