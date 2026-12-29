class_name SettingsPage
extends VBoxContainer
## Six pages of settings. What there is stands in PAGES; how a row looks and what it does is below.

## kind, key, what it is called, a few words more, and what the kind needs:
##   pick: [[value, word] ...]   slide: from, to, step, how to write it   turn: on or off   key: which action
const PAGES := {
	"Display": [
		["pick", "window", "Window", "", [["window", "In a window"], ["borderless", "Whole screen, no border"], ["full", "Whole screen only"]]],
		["pick", "size", "Size of the window", "When it doesn't fill the screen.", [["1280x720", "1280 × 720"], ["1366x768", "1366 × 768"], ["1600x900", "1600 × 900"], ["1920x1080", "1920 × 1080"], ["2560x1080", "2560 × 1080"], ["2560x1440", "2560 × 1440"], ["3440x1440", "3440 × 1440"], ["3840x2160", "3840 × 2160"]]],
		["pick", "monitor", "Screen", "Which one the game is on.", []],
		["pick", "vsync", "V-sync", "Stops the picture from tearing.", [["off", "Off"], ["on", "On"], ["adaptive", "Adaptive"]]],
		["pick", "limit", "Frame rate limit", "", [[0, "None"], [30, "30"], [60, "60"], [75, "75"], [90, "90"], [120, "120"], [144, "144"], [165, "165"], [240, "240"]]],
		["slide", "brightness", "Brightness", "", [0.6, 1.5, 0.05, "%"]],
		["slide", "contrast", "Contrast", "", [0.7, 1.4, 0.05, "%"]],
		["slide", "gamma", "Gamma", "How much you can see in the dark.", [0.6, 1.6, 0.05, "x"]],
		["slide", "colour", "Colour", "All the way down is black and white.", [0.0, 1.5, 0.05, "%"]],
		["slide", "ui", "Size of menus and signs", "", [0.8, 1.3, 0.05, "%"]],
		["turn", "fps", "Show the frame rate", ""],
	],
	"Graphics": [
		["pick", "quality", "Quality", "Sets everything on this page at once.", [["low", "Low"], ["medium", "Medium"], ["high", "High"], ["ultra", "Ultra"], ["own", "Your own mix"]]],
		["slide", "scale", "Resolution of the valley", "Less is faster. More than 100% is sharper than your screen.", [0.5, 1.5, 0.05, "%"]],
		["turn", "sharp", "Sharpen a small resolution", "AMD FSR, when the resolution is under 100%."],
		["pick", "msaa", "Anti-aliasing (MSAA)", "Smooth edges on leaves, hair and roofs.", [[0, "Off"], [1, "2 ×"], [2, "4 ×"], [3, "8 ×"]]],
		["pick", "edges", "Extra edge smoothing", "", [[0, "Off"], [1, "FXAA"], [2, "SMAA"]]],
		["pick", "shadows", "Shadows", "", [[0, "Off"], [1, "Low"], [2, "Medium"], [3, "High"], [4, "Ultra"]]],
		["pick", "mirror", "Reflections in the lake", "", [[0, "Off"], [1, "Low"], [2, "High"], [3, "Ultra"]]],
		["pick", "hair", "Strands of hair", "How many individual hairs to draw in close-ups.", [[2, "Few"], [6, "Many"], [12, "Fine"], [24, "Ultra"]]],
		["slide", "grass", "Grass and flowers", "", [0.2, 1.3, 0.05, "%"]],
		["slide", "detail", "Detail in the distance", "", [0.4, 1.5, 0.05, "%"]],
		["slide", "weather", "Rain, snow and leaves", "", [0.2, 1.0, 0.05, "%"]],
		["turn", "shafts", "Rays of sunlight", ""],
		["turn", "shine", "Glow around bright things", ""],
		["turn", "soft", "Soft background when people talk", "Depth of field."],
		["turn", "paper", "Painted on paper", "Brush strokes, violet shadows and a rim of sunlight."],
		["slide", "brush", "Width of the brush", "For what is far away.", [0.0, 6.0, 0.5, ""]],
	],
	"Sound": [
		["slide", "all", "Everything", "", [0.0, 1.0, 0.05, "%"]],
		["slide", "music", "Music", "", [0.0, 1.0, 0.05, "%"]],
		["slide", "effects", "Sounds", "", [0.0, 1.0, 0.05, "%"]],
		["slide", "air", "Wind, rain and birds", "", [0.0, 1.0, 0.05, "%"]],
		["slide", "voices", "Voices", "", [0.0, 1.0, 0.05, "%"]],
		["pick", "speaker", "Speakers", "", []],
		["turn", "hush", "Silent in the background", "No sound while you are in another window."],
		["turn", "even", "Night mode", "Loud things quieter, quiet things louder."],
		["turn", "mono", "Mono", "The same in both ears."],
	],
	"Controls": [
		["slide", "look", "Mouse speed", "", [0.2, 3.0, 0.05, "x"]],
		["slide", "stick", "Stick speed", "For looking around with a controller.", [0.2, 3.0, 0.05, "x"]],
		["slide", "deadzone", "Dead zone of the sticks", "Turn it up if Sym walks by himself.", [0.05, 0.6, 0.05, "%"]],
		["turn", "invert", "Turn up and down around", ""],
		["turn", "invert_x", "Turn left and right around", ""],
		["pick", "run", "Running", "", [["hold", "Hold the key"], ["press", "Press once"], ["always", "Always, hold to walk"]]],
		["slide", "rumble", "Vibration", "", [0.0, 1.0, 0.1, "%"]],
		["key", "up", "Walk forwards", ""], ["key", "down", "Walk backwards", ""], ["key", "left", "Walk left", ""], ["key", "right", "Walk right", ""],
		["key", "sprint", "Run", ""], ["key", "stroll", "Stroll", ""], ["key", "jump", "Hop", ""],
		["key", "interact", "Talk, pick up, open", ""], ["key", "use", "Use what is in your hand", ""],
		["key", "knack", "Use a knack", ""], ["key", "knack_next", "Another knack", ""],
		["key", "slot_next", "Next thing on the belt", ""], ["key", "slot_back", "Last thing on the belt", ""],
		["key", "satchel", "Satchel", ""], ["key", "songbook", "Songbook", ""], ["key", "turn_piece", "Turn a piece of furniture", ""], ["key", "snap", "Take a picture", ""],
	],
	"Game": [
		["pick", "day", "Length of a day", "Real minutes from morning to midnight.", [["short", "Short, 13 minutes"], ["normal", "Normal, 25 minutes"], ["long", "Long, 38 minutes"]]],
		["slide", "words", "Speed of the words", "", [0.5, 4.0, 0.1, "x"]],
		["pick", "auto", "Conversations go on by themselves", "", [[0.0, "Off"], [0.7, "Quickly"], [1.0, "Calmly"], [1.7, "Slowly"]]],
		["turn", "hurry", "Hold to hurry", "Hold the talk key to run through a conversation."],
		["turn", "beacon", "Show where the story goes on", ""],
		["turn", "hints", "Helpful hints", "The small words above the belt."],
		["turn", "light_words", "Write down what the light says", ""],
		["slide", "wide", "Field of view", "", [40.0, 75.0, 1.0, "°"]],
		["slide", "far", "Distance of the camera", "", [2.5, 9.5, 0.1, "m"]],
		["turn", "behind", "Camera stays behind Sym", "It turns with him when you leave it alone."],
	],
	"Accessibility": [
		["slide", "letters", "Size of what people say", "", [0.85, 1.5, 0.05, "%"]],
		["turn", "plain", "Plain letters", "One clear font for every voice."],
		["turn", "clear", "Strong contrast in conversations", "Light words on black."],
		["pick", "eyes", "Help with colours", "", [["none", "Off"], ["red", "Red is hard to see"], ["green", "Green is hard to see"], ["blue", "Blue is hard to see"]]],
		["slide", "eyes_much", "How much help", "", [0.2, 1.0, 0.1, "%"]],
		["slide", "shake", "Camera shake", "", [0.0, 1.0, 0.1, "%"]],
		["turn", "still", "Less movement", "The camera doesn't drift, sway or shake."],
		["turn", "calm", "Softer flashes", "Lightning, white fades and Vima's light."],
	],
}

var world: World
var _tab := "Display"
var _tabs := {}
var _scroll: ScrollContainer
var _list: VBoxContainer
var _wait_for := []                       # [action, button] while a new key is being chosen
var _sure: Control


static func open(v: VBoxContainer, w: World, tab := "Display") -> SettingsPage:
	var p := SettingsPage.new()
	p.world = w
	p._tab = tab
	p.size_flags_vertical = Control.SIZE_EXPAND_FILL
	v.add_child(p)
	return p


func _ready() -> void:
	add_theme_constant_override("separation", 14)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	add_child(row)
	var g := ButtonGroup.new()
	for t: String in PAGES:
		var b := Button.new()
		b.text = t
		b.toggle_mode = true
		b.button_group = g
		b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		b.pressed.connect(func() -> void: turn_to(t))
		row.add_child(b)
		_tabs[t] = b
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.follow_focus = true
	add_child(_scroll)
	var foot := HBoxContainer.new()
	add_child(foot)
	var words := Look.words("Page Up and Page Down, or LB and RB, turn the page.", 20, "italic", Look.INK_SOFT)
	words.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	foot.add_child(words)
	var b := Button.new()
	b.text = "Put this page back"
	b.pressed.connect(_put_back)
	foot.add_child(b)
	turn_to(_tab)
	(_tabs[_tab] as Button).grab_focus()


func turn_to(tab: String) -> void:
	_tab = tab
	(_tabs[tab] as Button).button_pressed = true
	_wait_for = []
	_fill()
	_scroll.scroll_vertical = 0


func _fill() -> void:
	if _list:
		_scroll.remove_child(_list)
		_list.queue_free()
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override("separation", 5)
	_scroll.add_child(_list)
	var had_key := false
	for r: Array in PAGES[_tab]:
		if r[0] == "key" and not had_key:
			had_key = true
			_list.add_child(Look.gap(0, 6))
			_list.add_child(Look.words("Keys", 30, "title"))
			_list.add_child(Look.words("Choose one and press what you want instead. If it is taken, the two change places.", 20, "italic", Look.INK_SOFT))
		_list.add_child(_row(r))


func _row(r: Array) -> Control:
	var h := HBoxContainer.new()
	h.custom_minimum_size.y = 46
	h.add_theme_constant_override("separation", 16)
	var t := VBoxContainer.new()
	t.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	t.alignment = BoxContainer.ALIGNMENT_CENTER
	t.add_theme_constant_override("separation", -4)
	t.add_child(Look.words(r[2], 25))
	var more: String = r[3]
	if r[1] in Settings.NEXT_TIME:
		more = ("%s Seen the next time you open your year." % more).strip_edges()
	if more != "":
		t.add_child(Look.words(more, 19, "italic", Look.INK_SOFT))
	h.add_child(t)
	var c: Control
	match r[0]:
		"turn": c = _turn(r[1])
		"slide": c = _slide(r[1], r[4])
		"pick": c = _pick(r[1], r[4])
		"key": c = _keys(r[1])
	c.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(c)
	h.add_child(Look.gap(10, 0))
	return h


func _change(k: String, x: Variant) -> void:
	var was: Variant = Settings.now[k]
	if typeof(was) == typeof(x) and was == x:
		return
	Settings.choose(k, x)
	Settings.save_all()
	Settings.apply(get_tree(), world)
	if k in ["window", "size", "monitor"]:
		_ask_whether(k, was)


func _turn(k: String) -> Control:
	var c := CheckButton.new()
	c.button_pressed = Settings.now[k]
	c.toggled.connect(func(on: bool) -> void:
		Sound.play("tick", -10.0)
		_change(k, on)
		_refresh_quality(k))
	return c


static func written(x: float, how: String) -> String:
	match how:
		"%": return "%d%%" % roundi(x * 100.0)
		"x": return "%.2f" % x
		"°": return "%d°" % roundi(x)
		"m": return "%.1f m" % x
	return "%.1f" % x


func _slide(k: String, how: Array) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	var s := HSlider.new()
	s.min_value = how[0]
	s.max_value = how[1]
	s.step = how[2]
	s.value = Settings.now[k]
	s.custom_minimum_size.x = 270
	s.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	var l := Look.words(written(s.value, how[3]), 23, "bold")
	l.custom_minimum_size.x = 74
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	s.value_changed.connect(func(x: float) -> void:
		l.text = written(x, how[3])
		if k != "ui":
			_change(k, x)
			_refresh_quality(k))
	if k == "ui":                                              # the slider would run away from under the mouse
		s.drag_ended.connect(func(_on: bool) -> void: _change(k, s.value))
		s.gui_input.connect(func(e: InputEvent) -> void:
			if not e is InputEventMouse and (e.is_action_released("ui_left") or e.is_action_released("ui_right")):
				_change(k, s.value))
	h.add_child(s)
	h.add_child(l)
	return h


## A word between two arrows. Left and right on the keyboard or the pad change it, too.
func _pick(k: String, list: Array) -> Control:
	var all := list.duplicate()
	if k == "monitor":
		for i in maxi(1, DisplayServer.get_screen_count()):
			all.append([i, "Screen %d" % (i + 1)])
	elif k == "speaker":
		for d in AudioServer.get_output_device_list():
			all.append([d, "Whatever is plugged in" if d == "Default" else d])
	elif k == "size":
		var most := DisplayServer.screen_get_size() if DisplayServer.get_name() != "headless" else Vector2i(1920, 1080)
		all = all.filter(func(o: Array) -> bool: return int((o[0] as String).get_slice("x", 0)) <= most.x and int((o[0] as String).get_slice("x", 1)) <= most.y or o[0] == Settings.now.size)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 4)
	var word := Button.new()
	word.custom_minimum_size.x = 274
	word.clip_text = true
	word.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	var show := func() -> void:
		word.text = "?"
		for o: Array in all:
			if o[0] == Settings.now[k]:
				word.text = o[1]
	var step := func(by: int) -> void:
		var i := -1
		for j in all.size():
			if all[j][0] == Settings.now[k]:
				i = j
		i = posmod(i + by, all.size())
		if k == "quality" and all[i][0] == "own":                 # nobody can choose that; it happens
			i = posmod(i + by, all.size())
		Sound.play("tick", -10.0)
		_change(k, all[i][0])
		show.call()
		if k == "quality":
			_fill()
			_focus_on("quality")
		else:
			_refresh_quality(k)
	show.call()
	word.set_meta("pick", k)
	word.set_meta("show", show)
	word.pressed.connect(func() -> void: step.call(1))
	word.gui_input.connect(func(e: InputEvent) -> void:
		if e.is_action_pressed("ui_left", true) or e.is_action_pressed("ui_right", true):
			word.accept_event()
			step.call(-1 if e.is_action_pressed("ui_left", true) else 1))
	for by: int in [-1, 1]:
		var b := Button.new()
		b.text = "‹" if by < 0 else "›"
		b.focus_mode = Control.FOCUS_NONE
		b.pressed.connect(func() -> void: step.call(by))
		h.add_child(b)
	h.add_child(word)
	h.move_child(word, 1)
	return h


func _focus_on(k: String) -> void:
	for b: Button in _list.find_children("*", "Button", true, false):
		if b.get_meta("pick", "") == k:
			b.grab_focus()


## Changing one thing on the page of pictures may make it a mix of one's own.
func _refresh_quality(k: String) -> void:
	if not Settings.QUALITY.high.has(k):
		return
	for b: Button in _list.find_children("*", "Button", true, false):
		if b.get_meta("pick", "") == "quality":
			(b.get_meta("show") as Callable).call()


func _put_back() -> void:
	var keys := []
	for r: Array in PAGES[_tab]:
		if r[0] != "key":
			keys.append(r[1])
	if _tab == "Controls":
		keys.append("keys")
	keys.sort_custom(func(a: String, _b: String) -> bool: return a == "quality")
	Settings.reset(keys)
	Settings.save_all()
	Settings.apply(get_tree(), world)
	Sound.play("paper", -8.0)
	_fill()


# --- a window that might have gone wrong ------------------------------------------------------------

## If nobody can see the button, it goes back by itself.
func _ask_whether(k: String, was: Variant) -> void:
	if _sure:
		_sure.queue_free()
	var p := PanelContainer.new()
	_sure = p
	add_child(p)
	move_child(p, 1)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	p.add_child(h)
	var l := Look.words("", 24, "bold")
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(l)
	var answer := [""]
	for t: String in ["Keep it", "Back to how it was"]:
		var b := Button.new()
		b.text = t
		b.pressed.connect(func() -> void: answer[0] = t)
		h.add_child(b)
	(h.get_child(1) as Button).grab_focus.call_deferred()
	var left := 12.0
	while left > 0.0 and answer[0] == "" and is_instance_valid(p) and p == _sure:
		l.text = "Does it look right?  %d" % ceili(left)
		await get_tree().process_frame
		if not is_inside_tree():
			return
		left -= get_process_delta_time()
	if not is_instance_valid(p) or p != _sure:
		return
	p.queue_free()
	_sure = null
	if answer[0] != "Keep it":
		Settings.choose(k, was)
		Settings.save_all()
		Settings.apply(get_tree(), world)
		_fill()


# --- keys ---------------------------------------------------------------------------------------------

func _keys(action: String) -> Control:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 8)
	for pad: bool in [false, true]:
		var b := Button.new()
		b.custom_minimum_size.x = 170
		b.text = Keys.name_of(action, pad)
		b.tooltip_text = "Controller" if pad else "Keyboard and mouse"
		if pad and action in ["up", "down", "left", "right"]:
			b.disabled = true
			b.text = "Left stick"
		b.pressed.connect(func() -> void:
			if not _wait_for.is_empty():
				return
			b.text = "Press a button" if pad else "Press a key"
			set_deferred("_wait_for", [action, pad, Time.get_ticks_msec()]))
		h.add_child(b)
	return h


func _input(e: InputEvent) -> void:
	if _wait_for.is_empty():
		if e.is_action_pressed("ui_page_down") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_RIGHT_SHOULDER):
			_leaf(1)
		elif e.is_action_pressed("ui_page_up") or (e is InputEventJoypadButton and e.pressed and e.button_index == JOY_BUTTON_LEFT_SHOULDER):
			_leaf(-1)
		return
	var action: String = _wait_for[0]
	var pad: bool = _wait_for[1]
	if e is InputEventMouseMotion or Time.get_ticks_msec() - int(_wait_for[2]) < 150:
		return
	var code: Variant = Keys.read(e, pad)
	var stop: bool = e.is_action_pressed("menu") or e.is_action_pressed("ui_cancel")
	if code == null and not stop:
		if e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton:
			get_viewport().set_input_as_handled()
		return
	get_viewport().set_input_as_handled()
	_wait_for = []
	if not stop:
		Settings.now.keys = Keys.with(Settings.now.keys, action, code)
		Settings.save_all()
		Settings.apply(get_tree(), world)
		Sound.play("choose", -8.0)
	var at := _scroll.scroll_vertical
	_fill()
	await get_tree().process_frame
	_scroll.scroll_vertical = at


func _leaf(by: int) -> void:
	var all := PAGES.keys()
	get_viewport().set_input_as_handled()
	turn_to(all[posmod(all.find(_tab) + by, all.size())])
	(_tabs[_tab] as Button).grab_focus()
	Sound.play("page", -8.0)
