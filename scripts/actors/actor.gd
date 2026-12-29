class_name Actor
extends Node3D
## A person. Everybody in the valley is one of these, seen or unseen.
##
##     var sym := Actor.make("sym")
##     add_child(sym)
##     sym.act("wave")              # once, then back to standing or walking
##     sym.feel("happy")
##     sym.look_at_point(deer.global_position)

signal acted(clip: String)

## mood: [left eye, right eye, mouth, brows: height, slant (+ = worried)]
## The numbers are drawings on the sheet made by art/make_faces.py.
const MOODS := {
	"calm": [0, 0, 8, 0.0, 0.0], "happy": [3, 3, 14, 0.4, 0.1], "joy": [3, 3, 10, 0.7, 0.1], "bright": [0, 0, 14, 0.5, 0.0],
	"soft": [5, 5, 8, 0.1, 0.25], "sad": [5, 5, 13, 0.1, 0.9], "tears": [7, 7, 13, 0.2, 1.0], "glad_tears": [7, 7, 8, 0.4, 0.7],
	"shock": [4, 4, 11, 1.0, 0.2], "awe": [4, 4, 10, 0.8, 0.4], "worry": [0, 0, 13, 0.3, 0.9], "stern": [6, 6, 12, -0.6, -0.8],
	"cross": [6, 6, 15, -0.7, -0.9], "pout": [1, 1, 15, -0.2, -0.3], "think": [1, 1, 12, 0.2, 0.2], "tired": [1, 1, 12, 0.0, 0.5],
	"sleep": [2, 2, 12, 0.0, 0.1], "peace": [2, 2, 8, 0.2, 0.2], "laugh": [3, 3, 10, 0.6, 0.2], "sly": [1, 1, 14, 0.2, -0.3],
	"flat": [1, 1, 12, -0.1, 0.0], "wink": [0, 3, 14, 0.4, 0.0], "focus": [0, 0, 12, -0.1, 0.15],
	"shy": [5, 5, 15, 0.5, 0.75],
}
## Who feels like this goes red.
const BLUSHES := {"shy": 1.0, "pout": 0.45}
## How far each person's brows relax from the way they were drawn.
const BROW_REST := {"vima": 0.62, "sym": 0.85}

var who := "sym"
var size := 1.0
var speed := 0.0                        ## metres a second, picks standing, walking or running
var talking := false
var body: Node3D
var anim: AnimationPlayer
var skeleton: Skeleton3D
var gaze: Gaze
var seat: Seat
var arms: Arms
var life: Life                          ## weight, breath and feet: everything that no clip can know
## The clip whose arms they keep while the rest of them does something else ("cradle").
var carrying := "":
	set(v):
		carrying = v
		if v != "":
			arms.learn(anim, v)
			_fill_hands(v)
		arms.keep = v != ""
var springs: SpringBoneSimulator3D                 ## skirts
var tresses: Tresses                               ## hair
var rest_clip := "idle"
var walk_pace := 1.45                   ## metres a second at which the walk clip fits the ground
var run_pace := 4.1
var sprint_pace := 5.5
## Clips that take steps, all of them beginning with the same foot: one can turn into another in mid-stride.
const STRIDES := ["walk", "run", "sprint"]
## Ways of standing about: everybody has three of their own, and drifts from one to the next.
const STANCES := ["idle", "idle2", "idle3"]
## And three sets of hands that talk.
const TALKS := ["talk", "talk2", "talk3"]
var is_invi := false
var presence := 1.0:
	set(v):
		presence = v
		for m in _meshes:
			m.set_instance_shader_parameter("presence", v)
		if _motes:
			_motes.emitting = v > 0.15
		visible = v > 0.005
var thin := true:                       ## an Invi gives way right in front of the lens
	set(v):
		thin = v
		for m in _meshes:
			m.set_instance_shader_parameter("air", 1.0 if v else 0.0)

## What belongs in the hands while somebody does this: clip -> [model, hand], and then
## where it lies seen from that hand, which way is up, and which way it faces.
const PROPS := {
	"write": [["open_book", "Grip_L", Vector3(0.014, 0.012, 0.010), Vector3(0, 0.80, -0.60), Vector3(0, -0.60, -0.80)],
		["pencil", "Grip_R", Vector3(0, 0, 0.006), Vector3(-0.24, 0.84, -0.48), Vector3(0, 0, 1)]],
	"read": [["open_book", "Grip_L", Vector3(0, 0.030, -0.004), Vector3(0, 0.74, -0.67), Vector3(0, -0.67, -0.74)]],
	"knit": [["needle", "Grip_L", Vector3(0, 0, 0.004), Vector3(-0.46, 0.74, 0.49), Vector3(0, 0, 1)],
		["needle", "Grip_R", Vector3(0, 0, 0.004), Vector3(0.46, 0.74, 0.49), Vector3(0, 0, 1)],
		["knitting", "Grip_L", Vector3(-0.023, 0.040, 0.034), Vector3(0, 1, 0), Vector3(0, 0, 1)]],
	"carve": [["whittling", "Grip_L", Vector3(0.010, 0.040, 0.055), Vector3(0.25, 0.90, 0.20), Vector3(0.3, 0, 1)]],
	"cradle": [["sunflower", "Grip_L", Vector3(-0.089, -0.030, 0.016), Vector3(0.77, 0.625, -0.15), Vector3(0.10, 0.05, 1)]],
	"mirror": [["mirror", "Grip_L", Vector3(-0.080, 0.088, 0.012), Vector3(0, 0.976, -0.216), Vector3(0, 0.216, 0.976)]],
	"petal": [["sunflower_float", "Grip_L", Vector3(-0.044, 0.035, 0.0), Vector3(0.30, 0.92, -0.25), Vector3(0, 0, -1)]],
}
var _own: Array[String] = []            # hands whose thing came with the clip
var _own_of := ""
var _airy: Array[MeshInstance3D] = []   # the things that an Invi holds

var _meshes: Array[MeshInstance3D] = []
var _face: MeshInstance3D
var _brows := {}
var _mood: Array = MOODS.calm
var _red := 0.0                         # how red this mood makes them, and how red they are by now
var _blush := 0.0
var _brow_now := Vector2.ZERO
var _blink := randf_range(0.7, 4.5)
var _spoken := 9.0
var _syllable := 0.0
var _jaw := 0.0
var _round := 0.0
var _busy := ""
var _held := {}
var _sun := 1.0
var _sun_wait := 0.0
var _motes: GPUParticles3D
var _head := -1
var _head_now := Vector3.ZERO
var _shade: FootShade
var _changing := 0.0                    # how long ago they started to do something else
var _bored := randf_range(5.0, 16.0)    # until they look about, or rock on their heels
var _fidget := ""
var _last_fidget := ""
var _stance := "idle"
var _stance_wait := randf_range(6.0, 20.0)
var manner := {}                       ## what art/blender/manners.py wrote down about them
static var _manners := {}
static var _heads := {}                 # who + clip -> where the head is on average


static func make(id: String, unseen := false) -> Actor:
	var a := Actor.new()
	a.who = id
	a.is_invi = unseen
	a.name = id.capitalize().replace(" ", "")
	return a


func _ready() -> void:
	body = (load("res://assets/models/people/%s.glb" % who) as PackedScene).instantiate()
	body.scale = Vector3.ONE * size
	add_child(body)
	anim = body.find_child("AnimationPlayer", true, false)
	skeleton = body.find_child("Skeleton3D", true, false)
	manner = manner_of(who)
	walk_pace = manner.get("walk", walk_pace)
	run_pace = manner.get("run", run_pace)
	sprint_pace = manner.get("sprint", sprint_pace)
	for m: MeshInstance3D in body.find_children("*", "MeshInstance3D", true, false):
		_meshes.append(m)
		m.layers = Valley.LAYER_BODIES
		if m.name == &"Face":
			_face = m
		elif m.name == &"Brows":
			m.material_override = load("res://materials/brow_front.tres")
	for side: String in ["L", "R"]:
		var b := skeleton.find_bone("Brow_" + side)
		if b >= 0:
			_brows[side] = b
	seat = Seat.new()
	skeleton.add_child(seat)
	arms = Arms.new()
	skeleton.add_child(arms)
	life = Life.new()
	life.anim = anim
	life.walk_pace = walk_pace
	life.soft = manner.get("soft", 1.0)
	life.slow = manner.get("slow", 1.0)
	life.sway = manner.get("sway", 1.0)
	skeleton.add_child(life)
	gaze = Gaze.new()
	skeleton.add_child(gaze)
	_head = skeleton.find_bone("Head")
	_shade = FootShade.new()
	add_child(_shade)
	_shade.fit(skeleton)
	skeleton.skeleton_updated.connect(_after_pose)
	_add_springs()
	tresses = Tresses.new()
	tresses.soft = manner.get("soft", 1.0)
	skeleton.add_child(tresses)
	tresses.set_up(skeleton, _meshes)
	if is_invi:
		_become_unseen()
	anim.animation_finished.connect(_clip_over)
	anim.play(rest_clip)
	anim.seek(randf() * anim.current_animation_length, true)
	feel("calm")


func _after_pose() -> void:
	_head_now = skeleton.get_bone_global_pose(_head).origin
	_shade.place(skeleton, 0.0 if is_invi else presence)


## How somebody walks, breathes and passes the time: assets/models/people/<who>.json
static func manner_of(id: String) -> Dictionary:
	if not _manners.has(id):
		var f := FileAccess.open("res://assets/models/people/%s.json" % id, FileAccess.READ)
		_manners[id] = JSON.parse_string(f.get_as_text()) if f else {}
	return _manners[id]


# --- doing things -----------------------------------------------------------

## Plays a clip. Clips that loop (sitting, kneeling, singing) go on until stop().
func act(clip: String, pace := 1.0, blend := 0.22) -> void:
	if clip == "talk":                  # never twice the same way in a row
		var ways := TALKS.filter(func(t: String) -> bool: return t != anim.current_animation and anim.has_animation(t))
		clip = ways.pick_random() if not ways.is_empty() else clip
	if not anim.has_animation(clip):
		push_warning("%s cannot %s" % [who, clip])
		return
	_busy = clip
	_fidget = ""
	_changing = 0.0
	if PROPS.has(clip) and carrying == "":
		_fill_hands(clip)
	if Seat.keeps(rest_clip, clip):
		seat.learn(anim, rest_clip)
		seat.keep = true
	else:
		seat.keep = false
	anim.speed_scale = 1.0
	anim.play(clip, blend, pace)
	if anim.current_animation == clip and anim.get_animation(clip).loop_mode == Animation.LOOP_NONE:
		anim.seek(0.0)


func stop() -> void:
	_busy = ""


## Somebody whom nobody can see doesn't need to breathe.
var asleep := false:
	set(on):
		if on == asleep:
			return
		asleep = on
		anim.active = not on
		for m: SkeletonModifier3D in [seat, arms, life, gaze, tresses]:
			m.active = not on
		if springs:
			springs.active = not on
		if not on:
			settle()
		set_process(not on)


func is_busy() -> bool:
	return _busy != ""


func is_loop(clip: String) -> bool:
	return anim.has_animation(clip) and anim.get_animation(clip).loop_mode != Animation.LOOP_NONE


func length_of(clip: String) -> float:
	return anim.get_animation(clip).length if anim.has_animation(clip) else 0.0


## Where the head is, or where it is about to be when they are just sitting down.
func head() -> Vector3:
	var clip := _busy if _busy != "" and not Seat.keeps(rest_clip, _busy) else rest_clip
	var still_there := _changing > 0.4 and (anim.current_animation == clip or clip == "idle" and anim.current_animation in STANCES or _busy != "" or _fidget != "" or speed > 0.15)
	return skeleton.global_transform * (_head_now if still_there else _head_in(clip))


func _head_in(clip: String) -> Vector3:
	var key := who + " " + clip
	if not _heads.has(key):
		if not anim.has_animation(clip):
			return _head_now
		var a := anim.get_animation(clip)
		var tracks := {}
		for t in a.get_track_count():
			tracks[[skeleton.find_bone(a.track_get_path(t).get_concatenated_subnames()), a.track_get_type(t)]] = t
		var way: Array[int] = []
		var b := _head
		while b >= 0:
			way.push_front(b)
			b = skeleton.get_bone_parent(b)
		var sum := Vector3.ZERO
		for i in 4:
			var when := a.length * (i + 0.5) / 4.0
			var x := Transform3D.IDENTITY
			for j in way:
				var here := skeleton.get_bone_rest(j)
				if tracks.has([j, Animation.TYPE_ROTATION_3D]):
					here.basis = Basis(a.rotation_track_interpolate(tracks[[j, Animation.TYPE_ROTATION_3D]], when))
				if tracks.has([j, Animation.TYPE_POSITION_3D]):
					here.origin = a.position_track_interpolate(tracks[[j, Animation.TYPE_POSITION_3D]], when)
				x = x * here
			sum += x.origin
		_heads[key] = sum / 4.0
	return _heads[key]


func feel(mood: String) -> void:
	_mood = MOODS.get(mood, MOODS.calm)
	_red = BLUSHES.get(mood, 0.0)
	life.mood = mood if MOODS.has(mood) else "calm"
	_show_face(0.0)


func look_at_point(p: Variant) -> void:
	gaze.target = p


## Turns the whole body. Returns true once it faces that way.
func turn_to(yaw: float, delta: float, rate := 9.0) -> bool:
	rotation.y = lerp_angle(rotation.y, yaw, 1.0 - exp(-delta * rate))
	return absf(angle_difference(rotation.y, yaw)) < 0.08


static func yaw_to(from: Vector3, to: Vector3) -> float:
	return atan2(to.x - from.x, to.z - from.z)


## Puts something in a fist ("Grip_R" or "Grip_L"): handles run along +Y, and the
## working side of a tool faces +Z. Pass null to empty the hand.
func hold(thing: Node3D, bone := "Grip_R", offset := Transform3D.IDENTITY) -> void:
	_own.erase(bone)
	if _held.has(bone):
		_held[bone].queue_free()
		_held.erase(bone)
	if thing == null:
		return
	var at := BoneAttachment3D.new()
	at.bone_name = bone
	skeleton.add_child(at)
	at.add_child(thing)
	thing.transform = offset
	_held[bone] = at


## Puts into their hands what this clip needs, and takes away what the last one did.
func _fill_hands(clip: String) -> void:
	if clip == _own_of or is_invi and clip != "mirror" and _own_of == "":
		return
	_own_of = clip
	_airy.clear()
	for bone: String in _own.duplicate():
		hold(null, bone)
	for p: Array in PROPS.get(clip, []) if not is_invi or clip == "mirror" else []:
		if _held.has(p[1]) and not p[1] in _own:       # that hand is busy with something of its own
			continue
		var at := Transform3D.IDENTITY
		if p.size() > 2:
			var grip := place_in(clip, p[1])
			var up := (p[3] as Vector3).normalized()
			var side := up.cross(p[4]).normalized()
			at = grip.affine_inverse() * Transform3D(Basis(side, up, side.cross(up)), grip.origin + p[2] * size)
		var thing: Node3D = (load("res://assets/models/items/%s.glb" % p[0]) as PackedScene).instantiate()
		if is_invi:
			_of_air(thing)
		if p[1] in _own:                               # a needle, and the wool that hangs from it
			_held[p[1]].add_child(thing)
			thing.transform = at
			continue
		hold(thing, p[1], at)
		_own.append(p[1])


## Hers can be seen about as well as she can.
func _of_air(thing: Node3D) -> void:
	for m: MeshInstance3D in thing.find_children("*", "MeshInstance3D", true, false):
		for s in m.mesh.get_surface_count():
			var glass := m.mesh.surface_get_material(s).resource_path.get_file().begins_with("mirror_glass")
			m.set_surface_override_material(s, load("res://materials/%s.tres" % ("invi_glass" if glass else "invi_mirror")))
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.layers = Valley.LAYER_GRASS
		m.set_instance_shader_parameter("presence", 0.0)
		m.create_tween().tween_method(func(k: float) -> void: m.set_instance_shader_parameter("presence", k * presence), 0.0, 1.0, 0.35)
		_airy.append(m)


## How much sun there is in the mirror that they are holding, 0..1.
func lit(k: float) -> void:
	for m in _airy:
		if is_instance_valid(m):
			m.set_instance_shader_parameter("lit", k)


## Where a bone is in the first picture of a clip, seen from the feet.
func place_in(clip: String, bone: String) -> Transform3D:
	var a := anim.get_animation(clip)
	var out := Transform3D.IDENTITY
	var b := skeleton.find_bone(bone)
	while b >= 0:
		var t := skeleton.get_bone_rest(b)
		var path := NodePath("%s:%s" % [anim.get_node(anim.root_node).get_path_to(skeleton), skeleton.get_bone_name(b)])
		var r := a.find_track(path, Animation.TYPE_ROTATION_3D)
		var p := a.find_track(path, Animation.TYPE_POSITION_3D)
		if r >= 0:
			t.basis = Basis(a.rotation_track_interpolate(r, 0.0))
		if p >= 0:
			t.origin = a.position_track_interpolate(p, 0.0)
		out = t * out
		b = skeleton.get_bone_parent(b)
	return out


## After jumping to another place, so that hair does not try to fly there.
func settle() -> void:
	life.settle()
	tresses.settle()
	if springs:
		springs.reset()


# --- every frame ------------------------------------------------------------

func _process(delta: float) -> void:
	_changing += delta
	if _busy == "" and anim:
		var clip := rest_clip
		var pace := 1.0
		if speed > (run_pace + sprint_pace) * (0.47 if anim.current_animation == "sprint" else 0.51) * size and anim.has_animation("sprint"):
			clip = "sprint"
			pace = clampf(speed / (sprint_pace * size), 0.7, 1.5)
		elif speed > maxf(run_pace * (0.55 if anim.current_animation == "run" else 0.62), walk_pace * 1.35) * size and anim.has_animation("run"):
			clip = "run"
			pace = clampf(speed / (run_pace * size), 0.6, 1.5)
		elif speed > 0.15:
			clip = "walk"
			# Below a comfortable cadence Life shortens the stride instead.
			pace = clampf(speed / (walk_pace * size), 0.68, 1.7)
		if clip == "idle":
			_get_bored(delta)
			clip = _fidget if _fidget != "" else _stand(delta)
		else:
			_fidget = ""
		if clip != _own_of and carrying == "":
			_fill_hands(clip)
		if anim.current_animation != clip:
			_changing = 0.0
			var last := anim.current_animation
			var along := -1.0
			var blend := 0.35 if _fidget != "" else 0.25
			if clip in STRIDES and last in STRIDES:
				along = anim.current_animation_position / anim.current_animation_length
				blend = 0.14
			elif clip in STRIDES and last in STANCES:
				# Push off from under the hips. Frame zero is already at full extension.
				along = 0.22 if clip == "walk" else 0.12
				blend = 0.14
			elif clip in STANCES and last in STRIDES:
				blend = 0.18
			elif clip in STANCES and last in STANCES:
				blend = 0.9
			anim.play(clip, blend)
			if along >= 0.0:
				anim.seek(along * anim.current_animation_length)
		seat.keep = _changing < 0.4 and clip == rest_clip and seat.stays(clip)       # nobody hops when their hands come to rest
		# Calling play again on each change of speed cancels the crossfade.
		anim.speed_scale = pace
	life.clip = anim.current_animation
	gaze.whole = 1.0 if life.clip.begins_with("idle") or life.clip.begins_with("talk") else 0.0
	_syllable = maxf(0.0, _syllable - delta) if talking else 0.0
	life.talking = _syllable > 0.0
	life.pace = speed / size
	if gaze.leapt:                          # eyes that jump to something new blink on the way
		gaze.leapt = false
		_blink = minf(_blink, 0.0)
	_blink -= delta
	if _blink < -0.175:
		_blink = randf_range(1.6, 5.5) if randf() > 0.15 else 0.12
	_show_face(delta)
	_sun_wait -= delta
	if _sun_wait <= 0.0:
		_sun_wait = 0.12
		_sun = Shade.sunlight(global_position + Vector3.UP * 1.1 * size)
	for m in _meshes:
		var is_at: Variant = m.get_instance_shader_parameter("in_sun")
		m.set_instance_shader_parameter("in_sun", move_toward(is_at if is_at != null else _sun, _sun, delta * 3.5))


## Only somebody with nothing to do, nobody to look at and nothing in their hands gets bored.
func _get_bored(delta: float) -> void:
	if _fidget != "":
		if gaze.target != null or talking:
			_fidget = ""
		return
	_bored -= delta
	if gaze.target != null or talking or carrying != "" or not _held.is_empty():
		_bored = maxf(_bored, 4.0)
	elif _bored < 0.0:
		_bored = randf_range(7.0, 19.0)
		var all: Array = manner.get("fidgets", []) + ["glance"]
		var some: String = all.pick_random()
		if some != _last_fidget and anim.has_animation(some) and not is_loop(some):
			_fidget = some
			_last_fidget = some


## Nobody stands the same way for long. Whoever holds something, or is carrying somebody, does.
func _stand(delta: float) -> String:
	if carrying != "" or not _held.is_empty():
		_stance = "idle"
		return _stance
	_stance_wait -= delta
	if _stance_wait <= 0.0:
		_stance_wait = randf_range(9.0, 24.0)
		var others := STANCES.filter(func(s: String) -> bool: return s != _stance and anim.has_animation(s))
		if not others.is_empty():
			_stance = others.pick_random()
	return _stance


func _clip_over(clip: String) -> void:
	if clip == _fidget:
		_fidget = ""
		return
	if clip == _busy:
		_busy = ""
	acted.emit(clip)


## TalkBox issues one cue per voice sound, so pauses and a finished line always
## leave time to settle back into the expression, even with automatic text off.
func speak(letter: String) -> void:
	_syllable = 0.124
	if letter in "bmp":
		_spoken = 12.0
	elif letter in "ouw":
		_spoken = 11.0
	elif letter in "aeh":
		_spoken = 10.0
	else:
		_spoken = 9.0


func _show_face(delta: float) -> void:
	if _face == null:
		return
	var l: float = _mood[0]
	var r: float = _mood[1]
	# A quick close, a short hold and a slower release. Leave a wink alone.
	var shut := smoothstep(0.0, 0.048, -_blink) * (1.0 - smoothstep(0.087, 0.175, -_blink))
	if shut > 0.91:
		l = 2.0 if l != 3.0 else l
		r = 2.0 if r != 3.0 else r
	var mouth: float = _mood[2]
	var opening := smoothstep(0.0, 0.078, _syllable)
	var target := 0.0 if _spoken == 12.0 else opening * (0.53 if _spoken == 9.0 else 1.0)
	_jaw = lerpf(_jaw, target, 1.0 - exp(-delta * (44.0 if target > _jaw else 30.0)))
	_round = lerpf(_round, opening if _spoken == 11.0 else 0.0, 1.0 - exp(-delta * 42.0))
	var lips := Vector2.ONE
	if _spoken == 12.0 and _syllable > 0.04:
		mouth = 12.0
	elif _jaw > 0.1:
		mouth = 10.0 if _jaw > 0.58 else 9.0
		lips = Vector2(1.0 - 0.52 * _round, _jaw if mouth == 10.0 else 1.94 * _jaw)
	_face.set_instance_shader_parameter("eyes", Vector2(l, r))
	_face.set_instance_shader_parameter("blink", shut)
	_face.set_instance_shader_parameter("mouth", mouth)
	_face.set_instance_shader_parameter("lip_scale", lips)
	_face.set_instance_shader_parameter("gaze", gaze.eyes)
	_blush = lerpf(_blush, _red, 1.0 - exp(-delta * 3.1))
	_face.set_instance_shader_parameter("blush", _blush if _blush > 0.004 else 0.0)
	var intent := Vector2(_mood[3], _mood[4]) + Vector2(0.20 * _jaw + 0.13 * gaze.eyes.y - 0.28 * shut, 0.0)
	_brow_now = _brow_now.lerp(intent, 1.0 - exp(-delta * 14.0))
	for side: String in _brows:
		var b: int = _brows[side]
		var rest := skeleton.get_bone_rest(b)
		var s := 1.0 if side == "L" else -1.0
		skeleton.set_bone_pose_position(b, rest.origin + Vector3(0, _brow_now.x * 0.006 + absf(_brow_now.y) * 0.001, 0))
		skeleton.set_bone_pose_rotation(b, rest.basis.get_rotation_quaternion() * Quaternion(rest.basis.inverse() * Vector3.BACK, -s * (_brow_now.y + BROW_REST.get(who, 0.3)) * 0.26))


# --- skirts --------------------------------------------------------

func _add_springs() -> void:
	var chains := {}
	for b in skeleton.get_bone_count():
		var n := skeleton.get_bone_name(b)
		if n.begins_with("Skirt") and n.right(1).is_valid_int():
			var stem := n.left(-1)
			chains[stem] = maxi(chains.get(stem, 0), int(n.right(1)))
	if chains.is_empty():
		return
	springs = SpringBoneSimulator3D.new()
	skeleton.add_child(springs)
	springs.setting_count = chains.size()
	var i := 0
	for stem: String in chains:
		springs.set_root_bone_name(i, stem + "1")
		springs.set_end_bone_name(i, stem + str(chains[stem]))
		springs.set_extend_end_bone(i, true)
		springs.set_end_bone_length(i, 0.22)
		springs.set_stiffness(i, 3.4)              # firm enough that walking alone does not blow it back
		springs.set_drag(i, 0.36)
		springs.set_gravity(i, 0.35)
		springs.set_radius(i, 0.035)
		springs.set_enable_all_child_collisions(i, true)
		i += 1
	# What cloth slides over: bone, radius, how much of the bone.
	for c: Array in [["UpperLeg_L", 0.100, 1.0], ["UpperLeg_R", 0.100, 1.0], ["LowerLeg_L", 0.080, 1.0], ["LowerLeg_R", 0.080, 1.0],
			["Spine", 0.105, 1.0], ["Chest", 0.112, 0.8], ["UpperArm_L", 0.045, 0.9], ["UpperArm_R", 0.045, 0.9]]:
		var b := skeleton.find_bone(c[0])
		if b < 0:
			continue
		var kids := skeleton.get_bone_children(b)
		var long := 0.2
		for k in kids:
			if not skeleton.get_bone_name(k).begins_with("Skirt"):
				long = maxf(0.05, skeleton.get_bone_rest(k).origin.y)
				break
		var cap := SpringBoneCollisionCapsule3D.new()
		cap.bone_name = c[0]
		cap.radius = c[1]
		cap.height = long * c[2] + c[1] * 1.4
		cap.position_offset = Vector3(0, long * 0.5, 0)
		springs.add_child(cap)


func blow(push: Vector3) -> void:
	if springs:
		springs.external_force = push


# --- the unseen ---------------------------------------------------------------

func _become_unseen() -> void:
	var air: Material = load("res://materials/invi.tres")
	for m in _meshes:
		m.material_override = air
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.layers = Valley.LAYER_GRASS
		if m.name == &"Brows":
			m.material_override = load("res://materials/invi_brow.tres")
		elif m.name == &"Hair":
			m.material_override = load("res://materials/invi_hair.tres")
		elif m.name == &"Strands":
			m.material_override = load("res://materials/invi_strand.tres")
	if _face:
		# Keep each actor's own expressions, placement and irises in both
		# passes. Sharing Vima's drawing moves the eyes off their sockets.
		var glass := load("res://materials/invi_face.tres") as ShaderMaterial
		if who != "vima":
			var features := load("res://materials/face_%s.tres" % who) as ShaderMaterial
			glass = glass.duplicate()
			glass.next_pass = glass.next_pass.duplicate()
			for param: String in ["eye_at", "mouth_at", "line_sheet", "mask_sheet", "iris_tex"]:
				var value: Variant = features.get_shader_parameter(param)
				glass.set_shader_parameter(param, value)
				(glass.next_pass as ShaderMaterial).set_shader_parameter(param, value)
		_face.material_override = glass
	for m in _meshes:
		if m.name in [&"Hair", &"Face", &"Body"]:
			m.set_instance_shader_parameter("invi_detail", 1.0 if who == "vima" else 0.48)
	_motes = Motes.trail(size)
	add_child(_motes)
	presence = presence
	thin = thin


## Skin, hair and cloth, all at once.
func become_seen() -> void:
	is_invi = false
	for m in _meshes:
		m.material_override = load("res://materials/brow_front.tres") if m.name == &"Brows" else null
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if m.name != &"Strands" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.layers = Valley.LAYER_BODIES
		m.visible = true
	if _motes:
		_motes.emitting = false
	if PROPS.has(_own_of):                 # what they hold is there as well
		var clip := _own_of
		_own_of = ""
		_fill_hands(clip)


const UNFOLDS := 1.35                   ## slowly at first, around the hands, and then all the rest

## The same, but it takes a while: it begins at one point and spreads from there, with
## an edge of light, while the glass they were made of clears away.
func come_true(from: Vector3, seconds := 1.4) -> void:
	var glass: Array[ShaderMaterial] = []
	var were := {}
	for m in _meshes:
		if m.name == &"Strands":
			continue
		var veil := (m.material_override as ShaderMaterial).duplicate() as ShaderMaterial
		veil.next_pass = veil.next_pass.duplicate()
		glass.append(veil.next_pass)
		were[m] = veil
	var far := reach_from(from) + 0.12
	for m in _meshes:
		m.set_instance_shader_parameter("made", Vector4(from.x, from.y, from.z, 0.0))
	become_seen()
	for m in _meshes:
		m.material_overlay = were.get(m)
	var t := create_tween()
	t.tween_method(func(k: float) -> void:
		for m in _meshes:
			m.set_instance_shader_parameter("made", Vector4(from.x, from.y, from.z, far * pow(k, 1.0 / UNFOLDS))), 0.0, 1.0, seconds)
	t.parallel().tween_method(func(k: float) -> void:
		for g in glass:
			g.set_shader_parameter("left", k), 1.0, 0.0, seconds * 0.5).set_delay(seconds * 0.5)
	t.tween_callback(func() -> void:
		for m in _meshes:
			m.material_overlay = null
			m.set_instance_shader_parameter("made", Vector4(0, 0, 0, -1)))


## The farthest that any part of them is from a point.
func reach_from(from: Vector3) -> float:
	var top := head() + Vector3.UP * 0.30 * size
	return maxf(from.distance_to(top), maxf(from.distance_to(global_position + global_basis * Vector3(0.35, 0, -0.30)), from.distance_to(global_position + global_basis * Vector3(-0.35, 0, -0.30))))


## Places on somebody's outside that go wherever they go: see point().
func points(many: int, rng: RandomNumberGenerator) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var parts := []
	for m in _meshes:
		if m.name == &"Brows" or m.mesh == null:
			continue
		for s in m.mesh.get_surface_count():
			var a := m.mesh.surface_get_arrays(s)
			parts.append([m, a[Mesh.ARRAY_VERTEX], a[Mesh.ARRAY_BONES], a[Mesh.ARRAY_WEIGHTS]])
	var total := 0
	for p: Array in parts:
		total += (p[1] as PackedVector3Array).size()
	while out.size() < many:
		var i := rng.randi() % total
		for p: Array in parts:
			var n := (p[1] as PackedVector3Array).size()
			if i >= n:
				i -= n
				continue
			var per := (p[2] as PackedInt32Array).size() / n
			var binds := []
			var skin := (p[0] as MeshInstance3D).skin
			for k in per:
				var weight: float = p[3][i * per + k]
				if weight > 0.02:
					var b: int = p[2][i * per + k]
					var bone := skin.get_bind_bone(b)
					if bone < 0:
						bone = skeleton.find_bone(skin.get_bind_name(b))
					binds.append([bone, weight, skin.get_bind_pose(b) * (p[1][i] as Vector3)])
			out.append({"binds": binds})
			break
	return out


## Where one of those places is right now.
func point(place: Dictionary) -> Vector3:
	var p := Vector3.ZERO
	var sum := 0.0
	for b: Array in place.binds:
		p += skeleton.get_bone_global_pose(b[0]) * (b[2] as Vector3) * b[1]
		sum += b[1]
	return skeleton.global_transform * (p / maxf(sum, 0.01))
