class_name Arms
extends SkeletonModifier3D
## Arms that are full stay the way they are, whatever the rest of the body is
## doing: so that somebody can walk, talk and kneel down with something precious.

var keep := false
var _weight := 0.0
var _how := {}                          # bone -> how the arms hold it
var _from := ""


## Learns a way of carrying from its clip.
func learn(anim: AnimationPlayer, clip: String) -> void:
	if clip == _from:
		return
	_from = clip
	_how.clear()
	var sk := get_skeleton()
	var a := anim.get_animation(clip)
	for t in a.get_track_count():
		var bone := str(a.track_get_path(t).get_concatenated_subnames())
		var arm := false
		for part: String in ["Shoulder", "UpperArm", "LowerArm", "Hand", "Index", "Middle", "Ring", "Pinky", "Thumb"]:
			arm = arm or bone.begins_with(part)
		if arm and a.track_get_type(t) == Animation.TYPE_ROTATION_3D and sk.find_bone(bone) >= 0:
			_how[sk.find_bone(bone)] = a.rotation_track_interpolate(t, 0.0)


func _process_modification_with_delta(delta: float) -> void:
	_weight = move_toward(_weight, 1.0 if keep else 0.0, delta * 4.5)
	if _weight <= 0.0:
		return
	var sk := get_skeleton()
	for b: int in _how:
		sk.set_bone_pose_rotation(b, sk.get_bone_pose_rotation(b).slerp(_how[b], _weight))
