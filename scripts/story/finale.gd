class_name Finale
extends Node
## After the last scene the music goes through the whole year once more, and so does
## the valley: the same hill in every season, the pictures the year took of itself,
## then the song that grew line by line, and one last question.
##
## All times are seconds in the music (`_credits` in art/audio/score.py).

const AUTUMN := 14.74
const WINTER := 35.17
const SPRING := 67.17
const SUMMER := 88.04
const QUESTION := 111.45
const TOGETHER := 135.45
const ASKS := 198.33                       ## the melody of the question, for the last time
const YES := 208.01                        ## and the bell that answers
const END := 222.5

const HILL := "40,16,62 72,2,8 44"         ## the picture that comes back in every season

## when, day, hour, sky, camera (from, at, how wide), where it drifts, and who is there.
const SHOTS := [
	[0.0, 56, 22.7, "sun", "-15.0,0.7,-0.8 -15.0,2.6,-9.0 52", "0,0.02,0", []],
	[AUTUMN, 9, 9.4, "sun", HILL, "0.5,0.06,0.3", []],
	[AUTUMN + 6.8, 9, 9.6, "sun", "62,2.2,12 42,1.6,8.5 46", "-0.22,0.02,-0.03", []],
	[AUTUMN + 13.6, 9, 10.0, "sun", "86,3.2,16 80,1.5,8 50", "-0.12,0.03,-0.12", []],
	[WINTER, 25, 9.4, "sun", HILL, "0.4,0.05,0.24", []],
	[WINTER + 8.0, 25, 17.7, "cloud", "88.9,1.6,-20.2 86.4,0.9,-23.6 42", "0.04,0.02,0.06", []],
	[WINTER + 16.0, 26, 18.4, "snow", "86,3.2,16 80,1.5,8 50", "-0.10,0.03,-0.10", []],
	[WINTER + 24.0, 22, 8.0, "sun", "-14.7,0.75,7.9 -11.4,2.2,-5.8 52", "0.05,0.01,0", []],
	[SPRING, 38, 9.4, "sun", HILL, "0.5,0.06,0.3", []],
	[SPRING + 7.0, 38, 9.8, "sun", "62,2.2,12 42,1.6,8.5 46", "-0.22,0.02,-0.03", []],
	[SPRING + 14.0, 40, 16.8, "sun", "30,9,34 -8,1.0,-4 46", "0.16,0.05,0.12", []],
	[SUMMER, 49, 9.4, "sun", HILL, "0.45,0.05,0.27", []],
	[SUMMER + 7.8, 49, 17.4, "sun", "61.5,4.6,37 53,0.8,23 50", "-0.16,0.03,-0.06", []],
	[SUMMER + 15.6, 49, 18.3, "sun", "-14.7,0.75,7.9 -11.4,2.2,-5.8 52", "0.05,0.01,0", []],
	[QUESTION, 56, 18.6, "sun", "-2.0,3.0,1.5 -14.5,1.2,6.5 46", "-0.16,0.02,0.02", ["play sunflowers"]],
	[QUESTION + 12.0, 56, 18.9, "sun", "-19.6,0.62,6.5 -21.1,0.36,8.9 38", "-0.03,0,0.01", ["play sunflowers"]],
	# the song: he cannot see her yet, but we can
	[TOGETHER, 7, 9.6, "sun", "-13.1,2.1,12.0 -13.2,0.35,6.6 44", "0.05,0.01,-0.03",
		["place sym -10.9,7.2,275", "pose sym ground", "feel sym happy", "place vima -15.5,7.4,95", "pose vima ground", "feel vima happy", "look sym -13.2,7.1", "look vima sym", "shine -13.2,7.1 0.75"]],
	[TOGETHER + 10.5, 19, 21.2, "sun", "-9.2,1.5,10.4 -12.9,1.05,5.4 40", "0.05,0.01,0.02",
		["place sym -11.9,6.1,215", "pose sym idle", "feel sym awe", "place vima -13.6,6.0,150", "pose vima idle", "feel vima soft", "look sym -12.8,0.6", "look vima sym", "shine -12.8,0.6 3.4"]],
	[TOGETHER + 21.0, 25, 9.2, "sun", "-10.9,1.5,10.2 -13.5,0.35,7.2 40", "0.04,0.0,0.02",
		["put carved_fox -13.3,7.6 fox", "place sym -12.5,7.3,275", "pose sym kneel", "feel sym soft", "place vima -14.9,7.0,75", "pose vima kneel", "feel vima joy", "look sym -13.3,7.6", "look vima -13.3,7.6"]],
	[TOGETHER + 31.4, 42, 20.7, "sun", "-9.9,1.7,13.4 -10.8,1.0,8.4 40", "-0.06,0.01,0",
		["place sym -10.2,8.9,232", "pose sym dance", "feel sym happy", "place vima -11.4,8.0,52", "pose vima dance", "feel vima happy", "shine -10.8,8.5 1.2"]],
	[TOGETHER + 42.0, 53, 7.0, "sun", "-16.2,1.15,8.1 -11.2,1.55,5.6 50", "0.03,0.02,0",
		["hour 7.6 10s", "place sym -11.9,6.1,120", "pose sym ground", "feel sym peace", "place vima -13.4,5.4,115", "pose vima ground", "feel vima peace"]],
	[TOGETHER + 52.5, 56, 18.8, "sun", "-10.9,1.35,2.5 -12.75,1.18,5.4 38", "-0.04,0,0.02",
		["seen", "play sunflowers", "place sym -12.35,5.6,235", "place vima -13.25,5.6,55", "hold sym sunflower", "feel sym joy", "feel vima glad_tears", "look sym vima", "look vima sym"]],
	[ASKS, 56, 21.6, "sun", "-12.8,1.75,10.6 -12.8,1.05,3.0 46", "0,0.03,0.08",
		["seen", "play sunflowers", "place sym -12.35,5.6,180", "place vima -13.25,5.6,180", "look sym -12.8,-1.2", "look vima -12.8,-1.2", "hour 22.4 24s"]],
]

## Who made this, one card for every picture until the song begins.
const WORDS := [
	["", []],
	["A game by", ["PreCosmos", "made together with Claude"]],
	["After the story", ["Sym and Vima", "in the book Fantasia II"]],
	["Made with", ["Godot, Blender and Python", "free software, all of it"]],
	["The orchestra", ["VSCO 2 Community Edition", "and the Versilian Community Sample Library"]],
	["The bodies underneath", ["Human base meshes", "by the Blender Studio"]],
	["The letters", ["Alegreya by Huerta Tipográfica", "Caveat by Impallari Type"]],
	["Footsteps, doors, blades", ["Kenney, rubberduck, TinyWorlds"]],
	["Birds, crickets, one frog", ["Thimras, AJ_0, wolfgang_"]],
	["Rain, water, one cat", ["ylmir, TransitKing, qubodup, Kerzoven"]],
	["Thank you", ["to everybody who gives things away", "so that others can build with them"]],
	["Your year", ["%d plants sown, %d brought in"]],
	["Your year", ["%d wild neighbours,", "who will deny everything"]],
	["Your year", ["%d gifts, %d conversations"]],
	["", []],
	["", []],
]

const PICTURES := [
	[AUTUMN, WINTER, ["name", "glad", "well", "lantern"]], [WINTER, SPRING, ["long_table", "cave", "fox"]], [SPRING, SUMMER, ["maya", "two_cups", "blossom"]],
	[SUMMER, QUESTION, ["tea", "roof"]], [QUESTION, TOGETHER, ["sun", "seen", "bridge"]],
]

var world: World
var _layer: CanvasLayer
var _pile: Control                         ## snapshots, one on top of the other
var _words: Control
var _over: Control                         ## the picture before, while it melts away
var _t := 0.0
var _enough := false                       ## somebody would like to go
var _held := 0.0


func play() -> void:
	Game.set_flag("finished")              # not saved: the year on the shelf stays open at the morning of its last day
	var c := ConfigFile.new()
	c.load(Settings.path)
	c.set_value("sym_and_vima", "finished", true)
	c.save(Settings.path)
	world.awake = false
	world.telling = true
	Game.running = false
	for v: Villager in world.villagers.values():
		v.has_nothing_to_say()
	world.hud.shown(false)
	world.veil.color.a = 1.0
	_make_layers()
	var song := Story.SONG.filter(func(l: Array) -> bool: return Game.flag(l[0])).map(func(l: Array) -> String: return l[1])
	var said := {"sown": Game.stats.get("sown", 0), "harvested": Game.stats.get("harvested", 0), "gifts": Game.stats.get("gifts", 0), "talks": Game.stats.get("talks", 0), "friends": Game.friends.size()}
	world.stage.begin({"body": [{"t": "do", "cmd": "camera", "rest": ""}]}, "")
	world.stage.lights_busy = true
	Sound.music("credits", 2.0)
	var todo: Array = []                   # [when, what]
	for i in SHOTS.size():
		todo.append([SHOTS[i][0], _shot.bind(i)])
		if i > 0 and i < WORDS.size() and _worth_saying(WORDS[i], said):
			todo.append([SHOTS[i][0] + 1.2, _card.bind(WORDS[i], said)])
	todo.append([2.6, _title.bind(false)])
	for p: Array in PICTURES:
		var from: float = p[0]
		var season := PICTURES.find(p)
		var mine := Polaroids.names().filter(func(n: String) -> bool: return n.begins_with("mine_") and (Calendar.season(int(n.get_slice("_", 1))) if int(n.get_slice("_", 1)) < Calendar.LAST_DAY else 4) == season)
		var all: Array = p[2].filter(func(n: String) -> bool: return Polaroids.texture(n) != null) + mine.slice(-4)
		for k in all.size():
			todo.append([from + 1.6 + (float(p[1]) - from - 3.4) * k / all.size(), _lay_down.bind(all[k], k)])
	var each := (ASKS - TOGETHER - 1.0) / maxf(1.0, ceilf(song.size() / 2.0))
	for k in song.size():
		todo.append([TOGETHER + 0.8 + each * int(k / 2.0) + (each * 0.46 if k % 2 == 1 else 0.0), _verse.bind(song[k], k % 2 == 1)])
	todo.append([ASKS - 0.2, _hush])
	todo.append([YES, _answer])
	todo.append([YES + 3.0, _title.bind(true)])
	todo.sort_custom(func(a: Array, b: Array) -> bool: return a[0] < b[0])
	for e: Array in todo:
		await _until(e[0])
		if _enough:
			break
		await (e[1] as Callable).call()
	await _until(END)
	await _leave()


func _until(second: float) -> void:
	while _t < second and not _enough:
		await get_tree().process_frame


func _process(delta: float) -> void:
	if _layer == null:
		return
	var at := Sound.at() if Sound.song() == "credits" else -1.0
	var fast := world.interludes.hands_free            # a test does not want to sit through this
	_t = at if at > 0.0 and not fast else _t + delta * (12.0 if fast else 1.0)
	_held = _held + delta if Input.is_action_pressed("interact") or Input.is_action_pressed("use") or Input.is_action_pressed("menu") else 0.0
	if _held > 0.9 and _t > 3.0:
		_enough = true


func _make_layers() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 20
	add_child(_layer)
	for n: String in ["_pile", "_words", "_over"]:
		var c := Control.new()
		c.set_anchors_preset(Control.PRESET_FULL_RECT)
		c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.theme = Look.theme()
		_layer.add_child(c)
		set(n, c)


# --- pictures -------------------------------------------------------------------------------------------

## One picture melts into the next.
func _shot(i: int) -> void:
	var s: Array = SHOTS[i]
	var first := i == 0
	if not first and DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		var was := TextureRect.new()
		was.texture = ImageTexture.create_from_image(get_viewport().get_texture().get_image())
		was.set_anchors_preset(Control.PRESET_FULL_RECT)
		was.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		_over.add_child(was)
		var t := was.create_tween()
		t.tween_interval(0.12)
		t.tween_property(was, "modulate:a", 0.0, 1.7).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
		t.tween_callback(was.queue_free)
	for w in _words.get_children():
		w.queue_free()
	if PICTURES.any(func(p: Array) -> bool: return is_equal_approx(p[0], s[0])) or is_equal_approx(s[0], TOGETHER):
		for p in _pile.get_children():
			p.queue_free()
	_dress(s)
	if first:
		await get_tree().process_frame
		world.lift_veil(2.6)


func _dress(s: Array) -> void:
	var stage := world.stage
	for n: String in stage._things.keys():
		stage._things[n].queue_free()
	stage._things.clear()
	world.lake.shine(World.LIGHT_PLACE, 0.0)
	var seen: bool = "seen" in s[6]
	if Game.flag("vima_seen") != seen and world.vima:
		world.vima.queue_free()
		world.vima = null
	Game.set_flag("vima_seen", seen)
	if world.vima:
		world.vima.visible = false
		world.vima.hold(null)
	var sym := world.player.actor
	sym.visible = false
	sym.hold(null)
	Game.clock = s[2]
	if Game.day != s[1]:
		Game.day = s[1]
		world.settle_day(false)
	else:
		for v: Villager in world.villagers.values():
			v.be_there()
	world.scene_hour = s[2]
	world.scene_sky = s[3]
	for d: String in s[6]:
		var w := d.split(" ")
		match w[0]:
			"seen": pass
			"shine":
				var p := w[1].split_floats(",")
				world.lake.shine(Land.on(Vector3(p[0], 0, p[1])), 0.8, float(w[2]))
			_: stage.perform(w[0], d.substr(d.find(" ") + 1))
	stage.perform("camera", "at " + s[4])
	stage.perform("camera", "drift " + s[5])


func _lay_down(id: String, k: int) -> void:
	var c := Polaroids.card(id, 470)
	_pile.add_child(c)
	c.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	c.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	c.grow_vertical = Control.GROW_DIRECTION_BOTH
	var off := Vector2([0, -46, 30, -18][k % 4], [-30, 26, 62, -4][k % 4])
	c.offset_left += off.x - 84
	c.offset_right += off.x - 84
	c.offset_top += off.y
	c.offset_bottom += off.y
	c.pivot_offset = Vector2(235, 200)
	c.rotation = [-0.055, 0.04, -0.02, 0.07][k % 4]
	c.modulate.a = 0.0
	c.scale = Vector2.ONE * 1.18
	var t := c.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(c, "modulate:a", 1.0, 0.5)
	t.tween_property(c, "scale", Vector2.ONE, 0.7)


# --- words --------------------------------------------------------------------------------------------------

func _column(where: Control.LayoutPreset) -> VBoxContainer:
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 2)
	v.set_anchors_and_offsets_preset(where)
	v.grow_horizontal = Control.GROW_DIRECTION_END if where == Control.PRESET_BOTTOM_LEFT else Control.GROW_DIRECTION_BOTH
	v.grow_vertical = Control.GROW_DIRECTION_BEGIN if where != Control.PRESET_CENTER_TOP else Control.GROW_DIRECTION_END
	_words.add_child(v)
	v.modulate.a = 0.0
	v.create_tween().tween_property(v, "modulate:a", 1.0, 0.9)
	return v


func _title(good_night: bool) -> void:
	var v := _column(Control.PRESET_CENTER_TOP)
	v.offset_top = 150
	for l: Array in ([["Thank you for staying.", 62, "title"]] if good_night else [["Sym and Vima", 128, "title"], ["You asked. Somebody answered. That was the whole story.", 32, "title_italic"]]):
		var w := Look.bright(l[0], l[1], l[2])
		w.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		v.add_child(w)


## Nobody wants to read that they have sown nothing.
func _worth_saying(card: Array, year: Dictionary) -> bool:
	if card[0] != "Your year":
		return card[0] != ""
	var first: String = card[1][0]
	return (year.sown if "sown" in first else (year.friends if "neighbours" in first else year.gifts)) > 0


func _card(card: Array, year: Dictionary) -> void:
	var v := _column(Control.PRESET_BOTTOM_LEFT)
	v.offset_left = 84
	v.offset_bottom = -76
	var head := Look.bright(card[0], 28, "title_italic")
	head.add_theme_color_override("font_color", Look.SUN_PALE)
	v.add_child(head)
	var lines: Array = card[1].duplicate()
	if "sown" in lines[0]:
		lines[0] = lines[0] % [year.sown, year.harvested]
	elif "neighbours" in lines[0]:
		lines[0] = lines[0] % year.friends if year.friends != 1 else "One wild neighbour,"
	elif "gifts" in lines[0]:
		lines[0] = lines[0] % [year.gifts, year.talks]
	for i in lines.size():
		v.add_child(Look.bright(lines[i], 40 if i == 0 else 28, "bold" if i == 0 else "italic"))


func _verse(line: String, second: bool) -> void:
	if not second:                         # two lines at a time
		_hush()
	var l := Look.bright(line, 50, "hand")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	l.grow_horizontal = Control.GROW_DIRECTION_BOTH
	l.grow_vertical = Control.GROW_DIRECTION_BEGIN
	l.offset_bottom = -66 if second else -128
	l.offset_top = l.offset_bottom
	_words.add_child(l)
	l.modulate.a = 0.0
	l.create_tween().tween_property(l, "modulate:a", 1.0, 0.9)


func _hush() -> void:
	for w: CanvasItem in _words.get_children():
		var t := w.create_tween()
		t.tween_property(w, "modulate:a", 0.0, 0.6)
		t.tween_callback(w.queue_free)


## Is someone there?
func _answer() -> void:
	var t := create_tween()
	t.tween_method(func(k: float) -> void: world.lake.shine(Land.on(Vector3(-12.8, 0, -1.2)), k, 3.4), 0.0, 1.0, 0.35)


func _leave() -> void:
	if _enough:
		Sound.music("", 1.6)
	var bg := ColorRect.new()
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	bg.color = Color(0.07, 0.04, 0.08, 0.0)
	_over.add_child(bg)
	var t := create_tween()
	t.tween_property(bg, "color:a", 1.0, 1.6 if _enough else 4.6)
	await t.finished
	get_tree().reload_current_scene()
