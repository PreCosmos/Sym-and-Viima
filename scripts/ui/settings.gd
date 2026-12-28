class_name Settings
## What the player prefers, kept in user://settings.cfg. The pages themselves are in settings_page.gd.

## What the five words for a whole set of pictures mean. Every value can also be chosen on its own.
const QUALITY := {
	"ultra": {"scale": 1.0, "sharp": true, "msaa": 3, "edges": 2, "shadows": 4, "grass": 1.2, "detail": 1.3, "mirror": 3, "shafts": true, "weather": 1.0, "hair": 12, "soft": true, "shine": true, "brush": 5.0},
	"high": {"scale": 1.0, "sharp": true, "msaa": 2, "edges": 2, "shadows": 3, "grass": 1.0, "detail": 1.0, "mirror": 2, "shafts": true, "weather": 1.0, "hair": 12, "soft": true, "shine": true, "brush": 5.0},
	"medium": {"scale": 0.9, "sharp": true, "msaa": 1, "edges": 2, "shadows": 2, "grass": 0.75, "detail": 0.8, "mirror": 1, "shafts": true, "weather": 0.8, "hair": 6, "soft": true, "shine": true, "brush": 3.0},
	"low": {"scale": 0.75, "sharp": true, "msaa": 0, "edges": 1, "shadows": 1, "grass": 0.45, "detail": 0.5, "mirror": 0, "shafts": false, "weather": 0.5, "hair": 2, "soft": false, "shine": true, "brush": 0.0},
}
## size of the map, how many steps, how many metres
const SHADOWS := [[1024, 2, 20.0], [2048, 2, 55.0], [4096, 4, 90.0], [4096, 4, 105.0], [8192, 4, 130.0]]
const MIRRORS := [0.0, 0.35, 0.5, 1.0]
const DAYS := {"short": 42.0, "normal": 84.0, "long": 126.0}
## These are built into the valley while it is being made.
const NEXT_TIME := ["grass", "detail", "shafts", "weather"]

## Everything, and how it is before anybody has touched it.
const FIRST := {
	"quality": "high",
	"window": "window", "size": "1600x900", "monitor": 0, "vsync": "on", "limit": 0, "brightness": 1.0, "contrast": 1.0, "gamma": 1.0, "colour": 1.0, "ui": 1.0, "fps": false,
	"scale": 1.0, "sharp": true, "msaa": 2, "edges": 2, "shadows": 3, "grass": 1.0, "detail": 1.0, "mirror": 2, "shafts": true, "weather": 1.0, "hair": 12, "soft": true, "shine": true,
	"brush": 5.0, "paper": true,
	"all": 1.0, "music": 0.8, "effects": 0.9, "air": 0.8, "voices": 0.8, "hush": true, "mono": false, "even": false, "speaker": "Default",
	"look": 1.0, "stick": 1.0, "deadzone": 0.25, "invert": false, "invert_x": false, "run": "hold", "rumble": 1.0, "keys": {},
	"words": 1.0, "auto": 0.0, "hurry": true, "day": "normal", "beacon": true, "hints": true, "wide": 50.0, "far": 5.6, "behind": false, "light_words": true,
	"letters": 1.0, "plain": false, "clear": false, "eyes": "none", "eyes_much": 1.0, "shake": 1.0, "still": false, "calm": false,
}

static var path := "user://settings.cfg"
static var now := FIRST.duplicate(true)
static var glass: Glass                                     ## lies over the whole picture
static var _window_was := []


static func load_all() -> void:
	var c := ConfigFile.new()
	if c.load(path) != OK:
		return
	const HERE := "sym_and_vima"
	for k: String in now:
		var v: Variant = c.get_value(HERE, k, now[k])
		if typeof(v) == typeof(FIRST[k]) or (v is int and FIRST[k] is float):
			now[k] = v
	# from before 0.5
	if not c.has_section_key(HERE, "window") and c.get_value(HERE, "fullscreen", false):
		now.window = "borderless"
	if not c.has_section_key(HERE, "msaa"):
		_take(now.quality)
	if c.get_value(HERE, "vsync", "on") is bool:
		now.vsync = "on" if c.get_value(HERE, "vsync") else "off"


static func save_all() -> void:
	var c := ConfigFile.new()
	c.load(path)                                           # there is more in this file than settings
	for k: String in now:
		c.set_value("sym_and_vima", k, now[k])
	c.save(path)


## One choice, with everything that follows from it.
static func choose(k: String, x: Variant) -> void:
	now[k] = x
	if k == "quality":
		_take(x)
	elif QUALITY.high.has(k):
		now.quality = "own"
		for q: String in QUALITY:
			if QUALITY[q].keys().all(func(j: String) -> bool: return now[j] == QUALITY[q][j]):
				now.quality = q


static func _take(q: String) -> void:
	for k: String in QUALITY.get(q, {}):
		now[k] = QUALITY[q][k]


static func reset(keys: Array) -> void:
	for k: String in keys:
		now[k] = FIRST[k].duplicate(true) if FIRST[k] is Dictionary else FIRST[k]
		if k == "quality":
			_take(now[k])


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
		choose("quality", better)
		apply(tree, world)
		await tree.create_timer(1.0).timeout
	if not FileAccess.file_exists(path):
		save_all()


static func for_world() -> Dictionary:
	return {"grass": now.grass, "detail": now.detail, "shafts": now.shafts, "weather": now.weather, "mirror": MIRRORS[now.mirror], "beacon": now.beacon}


static func apply(tree: SceneTree, world: World = null) -> void:
	var root := tree.root
	if glass == null or not is_instance_valid(glass):
		glass = Glass.new()
		root.add_child.call_deferred(glass)
	glass.show_all(now)
	root.msaa_3d = int(now.msaa) as Viewport.MSAA
	root.screen_space_aa = int(now.edges) as Viewport.ScreenSpaceAA
	root.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR if now.sharp and now.scale < 1.0 else Viewport.SCALING_3D_MODE_BILINEAR
	root.scaling_3d_scale = now.scale
	root.mesh_lod_threshold = 1.0 / maxf(0.1, now.detail)
	root.content_scale_factor = now.ui
	Tresses.most = now.hair
	var shade: Array = SHADOWS[now.shadows]
	RenderingServer.directional_shadow_atlas_set_size(shade[0], true)
	if DisplayServer.get_name() != "headless":
		_window(root)
		DisplayServer.window_set_vsync_mode({"off": DisplayServer.VSYNC_DISABLED, "on": DisplayServer.VSYNC_ENABLED, "adaptive": DisplayServer.VSYNC_ADAPTIVE}.get(now.vsync, DisplayServer.VSYNC_ENABLED))
	Engine.max_fps = now.limit
	for b: Array in [["Master", "all"], ["Music", "music"], ["Effects", "effects"], ["Air", "air"], ["Voices", "voices"]]:
		Sound.set_loudness(b[0], now[b[1]])
	Sound.set_ears(now.mono, now.even)
	if now.speaker in AudioServer.get_output_device_list() and AudioServer.output_device != now.speaker:
		AudioServer.output_device = now.speaker
	Keys.use(now.keys, now.deadzone)
	Keys.shiver = now.rumble
	Player.running = now.run
	Game.seconds_per_hour = DAYS.get(now.day, 84.0)
	Lake.calm = 0.55 if now.calm else 1.0
	Weather.calm = 0.12 if now.calm else 1.0
	World.calm = now.calm
	if world:
		var b := world.box
		b.speed = now.words
		b.goes_on = now.auto
		b.may_hurry = now.hurry
		b.write_light = now.light_words
		b.dress(now.letters, now.plain, now.clear)
		world.hud.wants_hints = now.hints
		var c := world.cam
		c.sensitivity = now.look
		c.stick = now.stick
		c.upside_down = now.invert
		c.left_right = now.invert_x
		c.soften = 1.0 if now.soft else 0.0
		c.wide = now.wide
		c.distance = now.far
		c.behind = now.behind
		c.shaking = 0.0 if now.still else now.shake
		c.still = now.still
		c.grade.paint = 1.0 if now.paper else 0.0
		c.grade.brush = now.brush
		world.settings.beacon = now.beacon
		world.lake.set_mirror(MIRRORS[now.mirror])
		world.daylight.sun.shadow_enabled = now.shadows > 0
		world.daylight.set_shadows(shade[1], shade[2])
		world.daylight.env.glow_enabled = now.shine


## Only touches the window when something about it has been changed: whoever has pulled it to a size of their own keeps it.
static func _window(root: Window) -> void:
	var want := [now.window, now.size, now.monitor]
	var first := _window_was.is_empty()
	if want == _window_was or (first and want == [FIRST.window, FIRST.size, FIRST.monitor]):
		_window_was = want
		return
	_window_was = want
	var m: int = clampi(now.monitor, 0, DisplayServer.get_screen_count() - 1)
	if now.window == "window":
		root.mode = Window.MODE_WINDOWED
		root.current_screen = m
		var s: PackedStringArray = (now.size as String).split("x")
		var room := DisplayServer.screen_get_usable_rect(m)
		root.size = Vector2i(mini(int(s[0]), room.size.x), mini(int(s[1]), room.size.y))
		root.position = room.position + (room.size - root.size) / 2
	else:
		root.mode = Window.MODE_WINDOWED
		root.current_screen = m
		root.mode = Window.MODE_FULLSCREEN if now.window == "borderless" else Window.MODE_EXCLUSIVE_FULLSCREEN
