extends Node
## Drives the real game from a list of orders, for test pictures and long playtests.
##
## godot --path . -- --test do=path/to/orders.txt [out=folder] [size=1600x900]
## One order a line; see `_order` for what it understands.

const PROFILE_OFFSET := Vector3(0, 0.21, 2.0)

var world: World
var out := "user://"
var _pushing := false
var _profile := false
var _ears: AudioEffectRecord
var _heard := ""


var _frame := Vector2i(1600, 900)      # how big the pictures are


func _ready() -> void:
	var file := ""
	var size := ""
	for a in OS.get_cmdline_user_args():
		var kv := a.split("=", true, 1)
		match kv[0]:
			"do": file = kv[1]
			"out": out = kv[1]
			"size": size = kv[1]
	if size != "" and DisplayServer.get_name() != "headless":
		var wh := size.split("x")
		_frame = Vector2i(int(wh[0]), int(wh[1]))
		DisplayServer.window_set_size(_frame)
	Game.new_year(7)
	world.veil.color.a = 0.0
	world.awake = true
	world.player.free = true
	_run.call_deferred(FileAccess.get_file_as_string(file))


func _run(text: String) -> void:
	await get_tree().process_frame
	world.settle_day()
	for line in text.split("\n"):
		line = line.strip_edges()
		if line == "" or line.begins_with("#"):
			continue
		var t := Time.get_ticks_msec()
		await _order(line.get_slice(" ", 0), line.substr(line.find(" ") + 1) if " " in line else "")
		if Time.get_ticks_msec() - t > 4000:
			print("(%s took %.1f s)" % [line, (Time.get_ticks_msec() - t) / 1000.0])
	await _drain_audio()
	print("harness: finished")
	get_tree().quit()


func _drain_audio() -> void:
	# The mixer releases stopped loops on its own clock, even with --fixed-fps.
	get_tree().paused = true
	Sound.process_mode = Node.PROCESS_MODE_DISABLED
	var pending: Array[WeakRef] = []
	for player: AudioStreamPlayer in Sound.get_children():
		if player.has_stream_playback():
			pending.append(weakref(player.get_stream_playback()))
			player.stop()
	var until := Time.get_ticks_msec() + 250
	while Time.get_ticks_msec() < until and pending.any(func(p: WeakRef) -> bool: return p.get_ref() != null):
		await get_tree().process_frame


func _listen(rest: String) -> void:
	if rest != "off":
		_ears = AudioEffectRecord.new()
		_ears.format = AudioStreamWAV.FORMAT_16_BITS
		_heard = rest
		AudioServer.add_bus_effect(0, _ears)
		_ears.set_recording_active(true)
		var began := Time.get_ticks_msec()
		Sound.made.connect(func(id: String, db: float) -> void: print("%7.2f  %s %.0f" % [(Time.get_ticks_msec() - began) / 1000.0, id, db]))
	else:
		_ears.set_recording_active(false)
		_ears.get_recording().save_to_wav(out.path_join(_heard + ".wav"))
		AudioServer.remove_bus_effect(0, AudioServer.get_bus_effect_count(0) - 1)


func _process(_delta: float) -> void:
	if _pushing and world.telling:
		world.box.push()
	if _profile and world.cam.mode == Cam.SHOT:
		var centre := world.player.global_position + Vector3.UP * 0.90
		world.cam._shot.origin = centre + PROFILE_OFFSET
		# The movie writer crops the stride if Windows resizes the recording window.
		if DisplayServer.get_name() != "headless" and get_window().size != _frame:
			get_window().size = _frame


func _order(what: String, rest: String) -> void:
	var w := rest.split(" ", false)
	match what:
		"day":
			Game.day = int(w[0])
			for b: Dictionary in Story.BEATS:      # the story waits outside while pictures are taken
				if b.day <= Game.day and rest.find("story") < 0:
					Game.set_flag("beat_" + b.id)
			world.settle_day(false)
		"clock": Game.clock = float(w[0])
		"stop": Game.running = false
		"go": Game.running = true
		"sky": world.scene_sky = "" if rest == "off" else rest
		"hour": world.scene_hour = float(rest) if rest != "off" else -1.0
		"flag":
			for f in w:
				Game.set_flag(f)
		"give": Game.give(w[0], int(w[1]) if w.size() > 1 else 1, true)
		"hold":
			for i in Game.POCKETS:
				if Game.bag[i] != null and Game.bag[i].id == w[0]:
					Game.choose(i)
		"coins": Game.earn(int(w[0]))
		"hearts": Game.hearts[w[0]] = int(w[1]) * People.HEART
		"at":
			var p: Array = world.stage._where(rest)
			world.cave.inside = false
			world.player.appear(p[0], p[1] if p[1] != null else 0.0)
			_profile = false
			world.cam.follow(world.player, true)
		"beside":                                  # beside pear: next to that animal, and it stays where it is
			var a: Wild = world.wild[w[0]]
			a.busy = true
			a.walker.halt()
			var there: Vector3 = a.beast.global_position + a.beast.global_basis.z.normalized() * 1.25
			world.player.appear(there, Actor.yaw_to(there, a.beast.global_position))
			_profile = false
			world.cam.follow(world.player, true)
		"beside_person":                           # in front of somebody, wherever they are at this hour
			var here: Vector3 = world.stage._beside(world.villagers[w[0]].actor)
			world.player.appear(here, Actor.yaw_to(here, world.villagers[w[0]].actor.global_position))
			_profile = false
			world.cam.follow(world.player, true)
		"cam":
			_profile = false
			world.cam.follow(world.player, false)
			world.cam.yaw = deg_to_rad(float(w[0]))
			world.cam.pitch = deg_to_rad(float(w[1]))
			world.cam.distance = float(w[2]) if w.size() > 2 else 5.6
			world.cam._away = world.cam.distance
		"profile": # Side-on locomotion study. Keep the floor and the entire stride in view.
			_profile = rest != "off"
			if _profile:
				var centre := world.player.global_position + Vector3.UP * 0.90
				world.cam.shot(centre + PROFILE_OFFSET, centre, 60.0)
			else:
				world.cam.follow(world.player, false)
		"shot":
			_profile = false
			world.stage._camera(PackedStringArray(["at"]) + w)
		"free":
			_profile = false
			world.cam.follow(world.player, false)
		"ui":
			world.hud.shown(rest == "on")
			world.box.without_bars(rest != "on")
		"wait": await get_tree().create_timer(float(w[0])).timeout
		"frames":
			for i in int(w[0]):
				await get_tree().process_frame
		"photo": await _photo(w[0])
		"measure": await _measure(rest)
		"lod": get_tree().root.mesh_lod_threshold = float(w[0])
		"tune":                                    # what the first start does
			await Settings.find_quality(get_tree(), world)
			print("quality: ", Settings.now.quality)
		"listen": _listen(rest)                    # listen name ... listen off : what came out of the loudspeakers, as a wave file
		"crops": _crops()
		"friends":
			for id in w:
				var xz := id.get_slice("@", 1).split_floats(",")
				Game.friends[id.get_slice("@", 0)] = {"x": xz[0], "z": xz[1], "heart": 1, "since": 1, "fed": 0, "petted": 0, "points": 0}
			world.settle_day(false)
		"home": Game.homes.append({"id": w[0], "x": float(w[1]), "z": float(w[2]), "yaw": deg_to_rad(float(w[3])) if w.size() > 3 else 0.0, "day": 1})
		"settle": world.settle_day(false)
		"cave":                                    # inside, with every crystal turned the right way
			await world.cave.enter()
			Game.set_flag("cave_light")
			for i in world.cave.STONES.size() - 1:
				var want: Vector3 = (world.cave.STONES[i + 1] - world.cave.STONES[i]).normalized()
				for k in 8:
					if world.cave._dir(k).dot(want) > 0.98:
						world.cave._crystals[i][1] = k
			world.cave._relay()
			world.cave._shine_moss(1.0)
		"dance":                                   # the same with the dance: hold_key walks
			world.interludes.hands_free = false
			world.interludes._dance()
		"fox":                                     # the shadow runs while somebody films it
			world.interludes.hands_free = false
			world.interludes._fox_shadow()
		"film":                                    # film 12 0.6 [name] [push] : a dozen pictures, one every 0.6 s, turning the pages
			for i in int(w[0]):
				await _photo("%s_%02d" % [w[2] if w.size() > 2 else "film", i])
				await get_tree().create_timer(float(w[1])).timeout
				if w.size() > 3 and (world.box._panel.visible and not world.box._typing or world.box._list.visible):
					world.box.push()
		"open":
			match w[0]:
				"trade": world.screens.trade(w[1])
				"songbook": world.screens.songbook(w[1] if w.size() > 1 else "")
				_: world.screens.call(w[0])
		"shut": world.screens.shut()
		"settings":                                # settings Graphics : one of its pages
			world.screens.settings()
			(world.screens._open.find_children("*", "SettingsPage", true, false)[0] as SettingsPage).turn_to(w[0])
		"set":                                     # set letters 1.3 : a choice, as if somebody had made it
			Settings.choose(w[0], str_to_var(rest.substr(rest.find(" ") + 1)))
			Settings.apply(get_tree(), world)
		"start":
			world.tell(rest, w[1] if w.size() > 1 and w[0] in ["animal", "knack"] else "")
			await get_tree().process_frame
		"push":
			for i in (int(w[0]) if not w.is_empty() else 1):
				world.box.push()
				await get_tree().create_timer(0.12).timeout
		"tell":
			_pushing = true
			world.interludes.hands_free = true
			await world.tell(rest, w[1] if w.size() > 1 and w[0] in ["animal", "knack"] else "")
			_pushing = false
		"person": world.villagers[w[0]].be_there()
		"press":
			for a in w:
				Input.action_press(a)
				var e := InputEventAction.new()
				e.action = a
				e.pressed = true
				Input.parse_input_event(e)
				await get_tree().process_frame
				Input.action_release(a)
				await get_tree().process_frame
		"hold_key":
			Input.action_press(w[0])
			await get_tree().create_timer(float(w[1])).timeout
			Input.action_release(w[0])
		"wake": await world.wake_up()
		"key_down": Input.action_press(w[0])        # until key_up: to film somebody while they run
		"key_up": Input.action_release(w[0])
		"slow": Engine.time_scale = float(w[0])
		"beast":                                   # beast pear run 3 : an animal does something, wherever it is, at that speed
			var it: Critter = world.wild[w[0]].beast
			world.wild[w[0]].set_process(false)
			world.wild[w[0]].set_physics_process(false)
			it.speed = float(w[2]) if w.size() > 2 else 0.0
			if w[1] in ["walk", "run", "idle"]:
				it.stop()
			else:
				it.act(w[1])
		"ending":                                  # everything that has happened by the last night, and then the end
			for b: Dictionary in Story.BEATS:
				if b.id != "garden_night":
					Game.set_flag("beat_" + b.id)
			for l: Array in Story.SONG:
				Game.set_flag(l[0])
			for f: String in ["met_vima", "mud_done", "knows_name", "has_mirror"]:
				Game.set_flag(f)
			Game.day = Calendar.LAST_DAY
			world.settle_day(false)
			world.story.the_end()
		"sleep": await world.sleep()
		"stage":
			if not world.stage._staged:
				world.telling = true
				world.stage.begin({"body": [{"t": "do", "cmd": "camera", "rest": ""}]}, "")
			await world.stage.perform(w[0], rest.substr(rest.find(" ") + 1) if " " in rest else "")
		"scene":                                   # play a conversation up to its n-th line and keep the picture
			await _scene_photos(w[0], rest.substr(rest.find(" ") + 1))
		"year":                                    # the bot plays: year 1 56
			var bot: Node = load("res://tests/bot.gd").new()
			bot.set("world", world)
			add_child(bot)
			await bot.call("play", int(w[0]), int(w[1]))
			bot.queue_free()
		"click":                                   # presses the button that says so
			var hit := false
			for b: Button in get_tree().root.find_children("*", "Button", true, false):
				if not hit and rest in b.text and b.is_visible_in_tree() and not b.disabled:
					hit = true
					b.pressed.emit()
			if not hit:
				push_error("harness: no button says '%s'" % rest)
		"front":                                   # the title screen, or the one after the end: front finished
			get_parent().set("_done_once", rest == "finished")
			get_parent().call("_title")
		"title": world.hud.card(rest.get_slice("|", 0), rest.get_slice("|", 1))
		"say": print(rest)
		"playing": print("%s: %s" % [rest, Sound.song()])      # playing anything : which music is playing
		"where": print("sym %s  cam %s  clock %.2f  hint %s" % [world.player.global_position, world.cam.global_position, Game.clock, world._spot.get("words", "-")])
		_: push_error("harness: what is '%s'?" % what)


## Plays a conversation and photographs every so many lines: scene <every> <title>
func _scene_photos(every: String, title: String) -> void:
	world.interludes.hands_free = true
	world.box.speed = 40.0
	var n := 0
	var still := 0                                    # how long nobody has said anything
	var who := ""
	for b: Dictionary in Story.BEATS:
		if b.tell == title and People.ALL.has(b.at):
			who = b.at
	var file: String = Playbook.find(title).get("file", "")
	if file.begins_with("people_"):
		who = file.trim_prefix("people_")
	if who != "":
		var v: Villager = world.villagers[who]
		v.be_there()
		if not v.inside:
			await _order("at", "near " + who)
	world.tell(title, who)
	while world.telling or world.interludes.leading or world.teller.busy:
		await get_tree().create_timer(0.35).timeout
		if world.cave.inside and world.player.free and not world.cave.solved:       # somebody has to turn the crystals
			await get_tree().create_timer(1.0).timeout
			await _photo("%s_cave_a" % title.to_snake_case().left(12))
			for i in world.cave.STONES.size() - 1:
				var want: Vector3 = (world.cave.STONES[i + 1] - world.cave.STONES[i]).normalized()
				for k in 8:
					if world.cave._dir(world.cave._crystals[i][1]).dot(want) > 0.98:
						break
					world.cave.turn(i)
					await get_tree().create_timer(0.3).timeout
				await _photo("%s_cave_b%d" % [title.to_snake_case().left(12), i])
		if world.box._panel.visible or world.box._list.visible:
			if n % int(every) == 0:
				await get_tree().create_timer(0.35).timeout
				await _photo("%s_%02d" % [title.to_snake_case().left(16), n / int(every)])
			n += 1
			still = 0
			world.box.push()
		else:
			still += 1
			if still % 3 == 0:
				await _photo("%s_%02d_%d" % [title.to_snake_case().left(16), maxi(n - 1, 0) / int(every), still / 3])


func _photo(name_: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	if DisplayServer.window_get_size() != _frame:          # some desktops snap windows to whatever they like
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_size(_frame)
		for i in 4:
			await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out.path_join(name_ + ".png"))
	print("saved " + name_)


func _measure(words: String) -> void:
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for i in 10:
		await get_tree().process_frame
	var t := Time.get_ticks_usec()
	var cpu := 0.0
	for i in 60:
		await get_tree().process_frame
		cpu += Performance.get_monitor(Performance.TIME_PROCESS)
	var ms := (Time.get_ticks_usec() - t) / 60000.0
	print("%s: %.1f ms a frame (%d a second), scripts %.2f ms, %dk triangles, %d draw calls, %d MB video memory" % [words, ms, int(1000.0 / ms), cpu / 60.0 * 1000.0,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED) / 1048576])


## A garden halfway through its work: weeds, dug earth, wet earth, every age of plant.
func _crops() -> void:
	var g := Game.garden
	g.clear()
	var x := 47
	for id: String in Items.CROPS:
		if Items.CROPS[id].seasons.has(Game.season()):
			for k in 5:
				var t := Vector2i(x, 18 + k)
				Game.debris.erase(t)
				var days: int = Items.CROPS[id].days
				g[t] = {"till": true, "crop": id, "age": [0, days / 3, days * 2 / 3, days, days][k], "wet": k % 2 == 0}
			x += 2
	for k in 6:
		var t := Vector2i(46 + k, 24)
		Game.debris.erase(t)
		g[t] = {"till": true, "crop": "", "age": 0, "wet": k > 2}
	world.settle_day(false)
