extends Node
## Starts the game: a title over the living lake, then the year.

var world: World
var _screen: CanvasLayer
var _done_once := false
var _at_title := false
var _breath := 0.0
var _glow := 0.0
var _flash := 0.0
var _yes := true

const TITLE_LIGHT := Vector3(-14.4, 0.0, -0.6)


func _ready() -> void:
	if "--test" in OS.get_cmdline_user_args():         # tests keep their hands off the player's year
		var where := "user://test"
		for a in OS.get_cmdline_user_args():
			if a.begins_with("out="):
				where = a.trim_prefix("out=").path_join("test")
		Game.save_path = where + ".save"
		Settings.path = where + ".cfg"
		Polaroids.dir = where + "_pictures/"
	Settings.load_all()
	var c := ConfigFile.new()
	if c.load(Settings.path) == OK:
		_done_once = c.get_value("sym_and_vima", "finished", false)
	var cover := _cover()
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	world = World.new()
	world.settings = Settings.for_world()
	add_child(world)
	Settings.apply(get_tree(), world)
	cover.queue_free()
	if "--test" in OS.get_cmdline_user_args() and ResourceLoader.exists("res://tests/harness.gd"):
		var h: Node = load("res://tests/harness.gd").new()
		h.set("world", world)
		add_child(h)
		return
	_title()
	Settings.find_quality(get_tree(), world)


## What one sees while the valley is being put together.
func _cover() -> CanvasLayer:
	var l := CanvasLayer.new()
	l.layer = 30
	add_child(l)
	var bg := ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color("fbf3e1")
	bg.theme = Look.theme()
	l.add_child(bg)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	v.grow_horizontal = Control.GROW_DIRECTION_BOTH
	v.grow_vertical = Control.GROW_DIRECTION_BOTH
	v.alignment = BoxContainer.ALIGNMENT_CENTER
	bg.add_child(v)
	v.add_child(Look.picture(load("res://assets/icons/ui/sunflower.png"), 150))
	var t := Look.words("The valley is waking up.", 30, "italic", Look.INK_SOFT)
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(t)
	return l


# --- the title --------------------------------------------------------------------------

## The lake at dusk: he is looking at a light on the water, and somebody is standing
## next to him. Whoever has finished the year finds the same place in the evening sun,
## and can see them both.
func _title() -> void:
	Game.new_year(1)
	if _done_once:
		Game.set_flag("vima_seen")
		Game.day = 52
	world.telling = true                   # nothing of the game shows itself yet
	world.hud.shown(false)
	world.stage.lights_busy = true
	world.scene_hour = 18.35 if _done_once else 20.72
	world.scene_sky = "sun"
	var sym := world.player.actor
	world.player.staged = true
	world.player.appear(Vector3(-12.3, 0, 6.2), PI - 0.12)
	var vima := world.call_vima()
	vima.visible = true
	vima.global_position = Land.on(Vector3(-13.15, 0, 6.15) if _done_once else Vector3(-13.95, 0, 5.75))
	vima.rotation.y = PI + 0.1 if _done_once else 2.72
	if _done_once:
		for p: Vector3 in [Vector3(-10.95, 0.84, 5.55), Vector3(-10.3, 0.96, 5.45), Vector3(-10.05, 0.78, 6.1), Vector3(-15.0, 0.80, 6.0), Vector3(-15.7, 0.95, 6.3), Vector3(-16.7, 0.86, 6.6), Vector3(-17.7, 0.92, 7.1), Vector3(-19.0, 0.85, 7.0)]:
			if Land.depth(p.x, p.z) > 0.04:
				continue
			var s := world.stage._model("sunflower_plant")
			s.set_meta("title_only", true)
			world.add_child(s)
			s.global_position = Land.on(Vector3(p.x, 0, p.z))
			s.scale = Vector3.ONE * p.y
			s.rotation.y = -1.35 + fmod(p.x * -0.61, 0.9)
	else:
		vima.feel("soft")
		vima.look_at_point(sym.global_position + Vector3.UP * 1.5)
		sym.look_at_point(TITLE_LIGHT)
	for a: Actor in [sym, vima]:
		a.rest_clip = "idle" if not _done_once else ("ground" if a == sym else "lounge")
		a.stop()
	var from := Vector3(-10.2, 1.05, 9.7)
	from.y += Land.floor_at(from.x, from.z)
	world.cam.shot(from, Vector3(-15.3, 1.95, 2.6), 50.0, 0.0, Vector3(-0.028, 0.004, -0.018))
	world.lift_veil(2.4)
	Sound.music("title")
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_at_title = true
	_draw_title()


## The light on the water breathes. It goes out for a "no", and it flashes for a "yes".
func _process(delta: float) -> void:
	if not _at_title or _done_once:
		return
	_breath += delta
	_glow = move_toward(_glow, (0.72 + 0.16 * sin(_breath * 1.1)) if _yes else 0.0, delta * 1.3)
	_flash = move_toward(_flash, 0.0, delta * 1.6)
	world.lake.shine(Land.on(TITLE_LIGHT), _glow + _flash, 3.0 + _flash)


func _draw_title() -> void:
	_screen = CanvasLayer.new()
	_screen.layer = 10
	add_child(_screen)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = Look.theme()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_screen.add_child(root)
	var v := VBoxContainer.new()
	v.set_anchors_and_offsets_preset(Control.PRESET_TOP_LEFT)
	v.offset_left = 96
	v.offset_top = 58
	v.add_theme_constant_override("separation", 4)
	root.add_child(v)
	var big := Look.bright("Sym and Vima", 128, "title")
	big.add_theme_constant_override("outline_size", 22)
	v.add_child(big)
	var small := Look.bright("A question offered into silence.\nAnd a light upon the water that answered yes." if _done_once else "Before the gods learned their names,\nlove learned how to answer yes.", 33, "title_italic")
	v.add_child(small)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation", 10)
	list.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_LEFT)
	list.grow_vertical = Control.GROW_DIRECTION_BEGIN
	list.offset_left = 100
	list.offset_bottom = -78
	root.add_child(list)
	var first: Button = null
	var entries := []
	if Game.has_save():
		entries.append(["The last day again" if _done_once and Game.peek().get("day", 0) == Calendar.LAST_DAY else "Go on", _go_on])
	entries.append(["A new year", _new_year])
	entries.append(["Settings", _settings])
	entries.append(["Leave", get_tree().quit])
	for e: Array in entries:
		var b := Button.new()
		b.text = e[0]
		b.custom_minimum_size = Vector2(290, 0)
		b.add_theme_font_size_override("font_size", 30)
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		for state: String in ["normal", "hover", "pressed"]:
			var s := Look.paper(18, 3, 9, {"normal": Look.PAPER, "hover": Look.SUN_PALE, "pressed": Look.SUN}[state])
			s.content_margin_left = 26
			b.add_theme_stylebox_override(state, s)
		b.mouse_entered.connect(b.grab_focus)
		b.focus_entered.connect(func() -> void: _yes = e[0] != "Leave")
		b.pressed.connect(func() -> void: Sound.play("choose", -6.0))
		b.pressed.connect(e[1])
		list.add_child(b)
		if first == null:
			first = b
	first.grab_focus()
	root.modulate.a = 0.0
	root.create_tween().tween_property(root, "modulate:a", 1.0, 1.6).set_delay(1.0)


func _settings() -> void:
	_screen.visible = false
	world.screens.settings()
	await world.screens.closed
	_screen.visible = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


func _new_year() -> void:
	if Game.has_save() and not _screen.has_meta("sure"):
		_screen.set_meta("sure", true)
		var v := world.screens.sheet("Begin again?", Vector2(680, 300), "The year you have will be put away for good.")
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 16)
		v.add_child(Look.gap(0, 30))
		v.add_child(row)
		for b: Array in [["Yes, a new autumn", true], ["No, keep mine", false]]:
			var k := Button.new()
			k.text = b[0]
			k.pressed.connect(func() -> void:
				world.screens.shut()
				Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
				if b[1]:
					_begin(true)
				else:
					_screen.remove_meta("sure"))
			row.add_child(k)
		world.screens.closed.connect(func() -> void: _screen.remove_meta("sure"), CONNECT_ONE_SHOT)
		return
	_begin(true)


func _go_on() -> void:
	_begin(false)


func _begin(fresh: bool) -> void:
	_yes = true
	_flash = 1.2
	Sound.play("bell", -5.0)
	Sound.music("", 3.0)
	_screen.get_child(0).create_tween().tween_property(_screen.get_child(0), "modulate:a", 0.0, 0.5)
	await get_tree().create_timer(0.7).timeout
	_screen.queue_free()
	await world.drop_veil(1.4)
	_at_title = false
	world.lake.shine(Land.on(TITLE_LIGHT), 0.0)
	world.stage.lights_busy = false
	for m: Node in world.get_children():
		if m.has_meta("title_only"):
			m.queue_free()
	if world.vima:
		world.vima.queue_free()
		world.vima = null
	world.player.staged = false
	world.player.actor.rest_clip = "idle"
	world.player.actor.stop()
	world.telling = false
	world.scene_hour = -1.0
	world.scene_sky = ""
	if fresh or not Game.load_game():
		Polaroids.clear()
		Game.new_year(randi())
	await world.wake_up()
