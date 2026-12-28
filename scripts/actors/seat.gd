class_name Seat
extends SkeletonModifier3D
## Whoever sits stays sitting while their hands talk. The gestures were all drawn
## for people on their feet, so here the legs keep what the seat wants from them,
## and the back stays as straight as the gesture likes it.

## Ways of sitting that leave the hands free for something else.
const SEATS := ["sit", "ground", "kneel", "touch", "lounge", "tea", "knit", "carve", "weave", "write", "petal"]
## Things nobody can do sitting down.
const ON_FEET := ["walk", "run", "sprint", "jump", "glance", "rock", "idle", "idle2", "idle3", "fid1", "fid2", "fid3", "fid4", "fid5", "bow", "chop", "hoe", "sow", "water", "dance", "waltz", "follow", "float", "sweep", "stretch", "lie", "knead"]

var keep := false                       ## the legs stay where they are
var _weight := 0.0
var _legs := {}                         # bone -> how the seat bends it
var _hips := Vector3.ZERO
var _spine := -1
var _hip := -1
var _from := ""


static func keeps(rest: String, clip: String) -> bool:
	return rest in SEATS and clip != rest and not clip in SEATS and not clip in ON_FEET


func stays(rest: String) -> bool:
	return _from == rest and _weight > 0.5


## Learns a way of sitting from its clip.
func learn(anim: AnimationPlayer, clip: String) -> void:
	if clip == _from:
		return
	_from = clip
	_legs.clear()
	var sk := get_skeleton()
	_spine = sk.find_bone("Spine")
	_hip = sk.find_bone("Hips")
	var a := anim.get_animation(clip)
	for t in a.get_track_count():
		var bone := str(a.track_get_path(t).get_concatenated_subnames())
		var b := sk.find_bone(bone)
		if b < 0 or not (bone.contains("Leg") or bone.contains("Foot") or bone.contains("Toes") or bone.begins_with("Skirt") or b == _hip):
			continue
		match a.track_get_type(t):
			Animation.TYPE_ROTATION_3D: _legs[b] = a.rotation_track_interpolate(t, 0.0)
			Animation.TYPE_POSITION_3D when b == _hip: _hips = a.position_track_interpolate(t, 0.0)


func _process_modification_with_delta(delta: float) -> void:
	_weight = move_toward(_weight, 1.0 if keep else 0.0, delta * (30.0 if keep else 4.5))
	if _weight <= 0.0 or _legs.is_empty():
		return
	var sk := get_skeleton()
	var back := sk.get_bone_global_pose(_spine).basis
	for b: int in _legs:
		sk.set_bone_pose_rotation(b, sk.get_bone_pose_rotation(b).slerp(_legs[b], _weight))
	sk.set_bone_pose_position(_hip, sk.get_bone_pose_position(_hip).lerp(_hips, _weight))
	var p := sk.get_bone_global_pose(_spine)
	p.basis = back
	sk.set_bone_global_pose(_spine, p)
