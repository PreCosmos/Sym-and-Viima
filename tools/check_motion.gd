extends SceneTree
## Exercise imported skeletons, including the modifiers which only run near a camera.
## godot --headless --path . --fixed-fps 60 --script tools/check_motion.gd -- --test
## Add --all after --test to exercise the full cast.

const CAST := ["sym", "vima", "thea", "rhea", "sava", "calla"]
const DT := 1.0 / 60.0
var _errors := {}
var _clips := {}
var _last := ""
var _feet := {}
var _contacts := {}
var _frames := 0
var _long := 0
var _tip := 0.0
var _stretch := 0.0
var _jump := 0.0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	seed(417)
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.current = true
	Tresses.breeze = Vector3(0.94, 0.0, -0.34) * 0.84
	var people := PackedStringArray(CAST)
	if "--all" in OS.get_cmdline_user_args():
		people.clear()
		for file in DirAccess.get_files_at("res://assets/models/people"):
			if file.ends_with(".glb"):
				people.append(file.get_basename())
		_check(people.size() >= 50, "Some models are missing")
	for who: String in people:
		var a := Actor.make(who)
		root.add_child(a)
		_check_lod(a)
		a.position = Vector3(40, 12, 20)  # a level stage above the terrain
		a.set_process(false)
		a.anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
		a.skeleton.modifier_callback_mode_process = Skeleton3D.MODIFIER_CALLBACK_MODE_PROCESS_MANUAL
		a.skeleton.skeleton_updated.connect(_sample.bind(a))
		_clips.clear()
		_feet.clear()
		_contacts.clear()
		_last = ""
		_tip = 0.0
		var start := _frames
		var speed := 0.0
		var goal := 0.0
		for i in 300:
			match i:
				10: goal = a.walk_pace
				90: goal = a.run_pace
				132: goal = a.sprint_pace
				184: goal = 0.0
				250: a.act("jump")
			speed = move_toward(speed, goal, DT * (16.0 if goal > speed else 20.0))
			a.speed = lerpf(a.speed, speed, 1.0 - exp(-DT * 38.0))
			if i in range(150, 174) or i in range(220, 236):
				a.rotation.y += 4.5 * DT
			a.position += a.basis.z * speed * DT
			camera.position = a.position + Vector3(0.0, 1.2, 4.0)
			Tresses.gust_time = i * DT
			a._process(DT)
			a.anim.advance(DT)
			a.skeleton.advance(DT)
			await process_frame
		for clip: String in ["idle", "walk", "run", "jump"]:
			_check(_clips.has(clip), who + " missed " + clip)
		# The two village lanes use a smaller library without a sprint.
		if who == "sym" or a.anim.has_animation("sprint"):
			_check(_clips.has("sprint"), who + " missed sprint")
		_check(_contacts.size() == 2, who + " did not plant both feet")
		_check(_frames - start >= 295, who + " missed skeleton updates")
		_check(_tip > 0.001, who + " hair never responded to motion")
		if who == "sym":
			await _approach(a, camera)
		a.queue_free()
		await process_frame
	_check(_long > 0, "No long hair was simulated")
	print("%d skeleton updates, maximum ankle movement on gait change %.1f mm, maximum hair stretch %.4f mm, %d failures" %
		[_frames, _jump * 1000.0, _stretch * 1000.0, _errors.size()])
	quit(0 if _errors.is_empty() else 1)


## A villager starts facing away, rounds a right angle, comes up to a
## doorway and turns to talk. Use the actual terrain and skeleton modifiers.
func _approach(a: Actor, camera: Camera3D) -> void:
	a.stop()
	a.settle()
	a.speed = 0.0
	a.position = Land.on(Vector3(77, 0, 10))
	a.rotation.y = -PI * 0.5
	# Load once the autoloads used by navigation have entered the tree.
	var w: Node = load("res://scripts/actors/walker.gd").of(a, a.walk_pace)
	w.set_process(false)
	var goal := Land.on(Vector3(79, 0, 12))
	w.path = PackedVector3Array([Land.on(Vector3(79, 0, 10)), goal])
	w.end_yaw = PI * 0.5
	var short_step := false
	var last := a.position
	for i in 300:
		w._process(DT)
		var travel := a.position - last
		travel.y = 0
		_check(travel.dot(a.basis.z) > -0.0001, "walked backwards before turning")
		_check(travel.length() <= a.walk_pace * DT + 0.0001, "jump in walker position")
		last = a.position
		camera.position = a.position + Vector3(0, 1, 3)
		a._process(DT)
		a.anim.advance(DT)
		a.skeleton.advance(DT)
		await process_frame
		if a.life.clip == "walk" and a.position.distance_to(goal) < 0.30 and a.life._reach < 0.80:
			short_step = true
	_check(short_step, "no short step approaching the door")
	_check(not w.is_walking() and a.position.distance_to(goal) < 0.08, "missed doorway")
	_check(absf(angle_difference(a.rotation.y, PI * 0.5)) < 0.08, "missed final facing")
	_check(a.life.clip in Actor.STANCES, "failed to settle after approach")


func _check_lod(a: Actor) -> void:
	var hair := a.tresses
	if hair._fine == null:
		_check(false, a.who + " has no strands")
		return
	var saved := Tresses.most
	for cap: int in [24, 2, 6, 12, 24]:
		Tresses.most = cap
		hair._dress(0.7)
		var pass_ := hair._fine.get_surface_override_material(0)
		var layers := 0
		while pass_ != null and layers <= cap:
			layers += 1
			pass_ = pass_.next_pass
		_check(layers == cap, "%s hair quality %d drew %d layers" % [a.who, cap, layers])
	hair._dress(15.0)
	_check(hair._layers == 1, a.who + " kept extra hair layers at distance")
	Tresses.most = saved


func _sample(a: Actor) -> void:
	_frames += 1
	var sk := a.skeleton
	var clip := a.life.clip
	_clips[clip] = true
	for side: String in ["_L", "_R"]:
		var p := sk.get_bone_global_pose(sk.find_bone("Foot" + side)).origin
		_check(p.is_finite(), a.who + " invalid ankle")
		if a.life._marks.has(side):
			_contacts[side] = true
		# Updating pace by restarting a clip cancels the blend and snaps the legs apart.
		if _last != clip and clip in Actor.STRIDES and (_last in Actor.STANCES or _last in Actor.STRIDES):
			var change := p.distance_to(_feet[side])
			_jump = maxf(_jump, change)
			_check(change < 0.20, "%s ankle popped going from %s to %s" % [a.who, _last, clip])
		_feet[side] = p
	_last = clip
	var hair := a.tresses
	_tip = maxf(_tip, hair._toss.length())
	_check(hair._flow.is_finite() and hair._flow.length() < 2.001, a.who + " invalid hair wind")
	for chain in hair._chains:
		if not chain.has("root"):
			continue
		_long += 1
		var prev: Vector3 = chain.root
		for i in chain.x.size():
			var p: Vector3 = chain.x[i]
			var error := absf(p.distance_to(prev) - float(chain.size[i]) * sk.global_basis.get_scale().y)
			_check(p.is_finite() and error < 0.0001, a.who + " hair lost its length")
			_stretch = maxf(_stretch, error)
			prev = p


func _check(ok: bool, message: String) -> void:
	if not ok and not _errors.has(message):
		push_error(message)
		_errors[message] = true
