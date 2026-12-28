class_name Settings
## What the player prefers, kept in user://settings.cfg.

const QUALITY := {
	"high": {"grass": 1.0, "mirror": 0.5, "shafts": true, "weather": 1.0, "msaa": 2, "shadows": 4096, "scale": 1.0, "soft": 1.0, "detail": 1.0, "brush": 5.0, "splits": 4, "reach": 105.0, "hair": 12},
	"medium": {"grass": 0.75, "mirror": 0.35, "shafts": true, "weather": 0.8, "msaa": 1, "shadows": 4096, "scale": 0.9, "soft": 1.0, "detail": 0.8, "brush": 3.0, "splits": 4, "reach": 90.0, "hair": 6},
	"low": {"grass": 0.45, "mirror": 0.0, "shafts": false, "weather": 0.5, "msaa": 0, "shadows": 2048, "scale": 0.75, "soft": 0.0, "detail": 0.5, "brush": 0.0, "splits": 2, "reach": 55.0, "hair": 2},
}

static var path := "user://settings.cfg"
static var now := {"quality": "high", "fullscreen": false, "vsync": true, "music": 0.8, "effects": 0.9, "air": 0.8, "voices": 0.8, "words": 1.0, "look": 1.0, "invert": false, "beacon": true, "paper": true}


static func load_all() -> void:
	var c := ConfigFile.new()
	if c.load(path) == OK:
		for k: String in now:
			now[k] = c.get_value("sym_and_vima", k, now[k])


static func save_all() -> void:
	var c := ConfigFile.new()
	c.load(path)                                           # there is more in this file than settings
	for k: String in now:
		c.set_value("sym_and_vima", k, now[k])
	c.save(path)


## The first start: nobody has chosen anything yet, so see what this computer can do.
static func find_quality(tree: SceneTree, world: World) -> void:
	if FileAccess.file_exists(path):
		return
	await tree.create_timer(3.0).timeout                    # shaders and textures first
	for better: String in ["medium", "low"]:
		var from := Time.get_ticks_usec()
		for i in 40:
			await tree.process_frame
		if (Time.get_ticks_usec() - from) / 40000.0 < 27.0 or FileAccess.file_exists(path):
			break
		now.quality = better
		apply(tree, world)
		await tree.create_timer(1.0).timeout
	if not FileAccess.file_exists(path):
		save_all()


static func for_world() -> Dictionary:
	var d: Dictionary = QUALITY[now.quality].duplicate()
	d.beacon = now.beacon
	return d


static func apply(tree: SceneTree, world: World = null) -> void:
	var q: Dictionary = QUALITY[now.quality]
	var root := tree.root
	root.msaa_3d = q.msaa as Viewport.MSAA
	root.scaling_3d_scale = q.scale
	root.mesh_lod_threshold = 1.0 / q.detail
	Tresses.most = q.hair
	RenderingServer.directional_shadow_atlas_set_size(q.shadows, true)
	if DisplayServer.get_name() != "headless":
		var full: bool = now.fullscreen
		var is_full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		if full != is_full and not OS.has_feature("editor_hint"):
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if full else DisplayServer.WINDOW_MODE_WINDOWED)
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_ENABLED if now.vsync else DisplayServer.VSYNC_DISABLED)
	for b: Array in [["Music", "music"], ["Effects", "effects"], ["Air", "air"], ["Voices", "voices"]]:
		Sound.set_loudness(b[0], now[b[1]])
	if world:
		world.box.speed = now.words
		world.cam.sensitivity = now.look
		world.cam.upside_down = now.invert
		world.cam.soften = q.soft
		world.settings.beacon = now.beacon
		world.cam.grade.paint = 1.0 if now.paper else 0.0
		world.cam.grade.brush = q.brush
		world.lake.set_mirror(q.mirror)
		world.daylight.set_shadows(q.splits, q.reach)


static func page(v: VBoxContainer, world: World) -> void:
	var tree := v.get_tree()
	var change := func(k: String, x: Variant) -> void:
		now[k] = x
		save_all()
		apply(tree, world)
	var row := func(words: String, c: Control) -> void:
		var h := HBoxContainer.new()
		var l := Look.words(words, 25)
		l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		h.add_child(l)
		c.custom_minimum_size.x = 300
		c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(c)
		v.add_child(h)
	var pick := HBoxContainer.new()
	for q: String in ["low", "medium", "high"]:
		var b := Button.new()
		b.text = q.capitalize()
		b.toggle_mode = true
		b.button_group = pick.get_meta("g") if pick.has_meta("g") else ButtonGroup.new()
		pick.set_meta("g", b.button_group)
		b.button_pressed = now.quality == q
		b.pressed.connect(func() -> void: change.call("quality", q))
		pick.add_child(b)
	row.call("Pictures (grass and weather change next time)", pick)
	for t: Array in [["Fill the screen", "fullscreen"], ["Smooth frames (v-sync)", "vsync"], ["Painted on paper", "paper"], ["Show where the day goes on", "beacon"], ["Camera upside down", "invert"]]:
		var c := CheckButton.new()
		c.button_pressed = now[t[1]]
		c.toggled.connect(func(on: bool) -> void: change.call(t[1], on))
		row.call(t[0], c)
	for t: Array in [["Music", "music", 0.0, 1.0], ["Sounds", "effects", 0.0, 1.0], ["Wind, rain and birds", "air", 0.0, 1.0], ["Voices", "voices", 0.0, 1.0], ["How fast words appear", "words", 0.5, 3.0], ["How fast you look around", "look", 0.3, 2.5]]:
		var s := HSlider.new()
		s.min_value = t[2]
		s.max_value = t[3]
		s.step = 0.05
		s.value = now[t[1]]
		s.value_changed.connect(func(x: float) -> void: change.call(t[1], x))
		row.call(t[0], s)
