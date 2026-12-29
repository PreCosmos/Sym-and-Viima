class_name TalkBox
extends CanvasLayer
## Where conversations appear. Letters arrive one after the other, choices wait on
## the right, and Vima's light is written down as small suns for those who are
## still learning to read it.

signal _pressed
signal _picked(i: int)
signal syllable(letter: String)

const WIDE := 1060.0

var speed := 1.0                         ## letters per tick, from the settings
var skipping := false
var goes_on := 0.0                       ## 0 = waits for a key, otherwise how long it leaves a line there
var may_hurry := true                    ## holding the key runs through it
var write_light := true
var _patience := 0.0
var _held := 0.0
var _plain := false
var _clear := false
var mirror: Interludes                   ## answers for Vima, who has no buttons
var _root: Control
var _panel: PanelContainer
var _paper: StyleBoxFlat
var _name: Label
var _name_bg: PanelContainer
var _text: RichTextLabel
var _more: Label
var _more_at := Vector2.ZERO
var _turned := 0                         ## pages turned since the game was started
var _list: VBoxContainer
var _light: PanelContainer
var _light_pic: TextureRect
var _light_word: Label
var _open := false
var _typing := false
var _buttons: Array[Button] = []
var _bars: Array[ColorRect] = []

const LIGHT_WORDS := {"yes": "One flash: yes", "no": "Dark: no", "again": "Two flashes: say that again", "laugh": "A long beam: laughter", "confused": "A wandering circle: what?",
	"danger": "Three bright pulses: danger", "shaken": "Broken light", "steady": "The light stays"}


func _ready() -> void:
	layer = 10
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.theme = Look.theme()
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)
	for top: bool in [true, false]:
		var bar := ColorRect.new()
		bar.color = Color("1c1420")
		bar.set_anchors_and_offsets_preset(Control.PRESET_TOP_WIDE if top else Control.PRESET_BOTTOM_WIDE)
		bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_root.add_child(bar)
		_bars.append(bar)
	_panel = PanelContainer.new()
	_paper = Look.paper(26, 3, 0)
	_paper.content_margin_left = 40
	_paper.content_margin_right = 40
	_panel.add_theme_stylebox_override("panel", _paper)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_panel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_panel.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_panel.custom_minimum_size = Vector2(WIDE, 164)
	_panel.offset_left = -WIDE / 2
	_panel.offset_right = WIDE / 2
	_panel.offset_bottom = -42
	_root.add_child(_panel)
	_text = RichTextLabel.new()
	_text.bbcode_enabled = true
	_text.scroll_active = false
	_text.fit_content = true
	_text.custom_minimum_size = Vector2(WIDE - 80, 104)
	_text.add_theme_font_size_override("normal_font_size", 30)
	_text.add_theme_font_size_override("italics_font_size", 30)
	_text.add_theme_font_size_override("bold_font_size", 30)
	_text.add_theme_constant_override("line_separation", 3)
	_text.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_panel.add_child(_text)
	_name_bg = PanelContainer.new()
	_root.add_child(_name_bg)
	_name = Look.words("", 26, "bold", Look.PAPER)
	_name_bg.add_child(_name)
	_more = Look.words("▼", 25, "bold", Look.SUN)
	_root.add_child(_more)
	_list = VBoxContainer.new()
	_list.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_list.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_list.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_list.add_theme_constant_override("separation", 10)
	_root.add_child(_list)
	_light = PanelContainer.new()
	var plate: StyleBoxFlat = Look.paper(16, 3, 8, Color("3b2c48"), Color("1f1628"))
	plate.content_margin_left = 6
	plate.content_margin_right = 26
	_light.add_theme_stylebox_override("panel", plate)
	_light.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_light.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_light.offset_top = 64
	var row := HBoxContainer.new()
	_light.add_child(row)
	_light_pic = Look.picture(null, 48)
	_light_pic.custom_minimum_size = Vector2(96, 48)
	row.add_child(_light_pic)
	_light_word = Look.words("", 24, "italic", Color("ffe9bd"))
	row.add_child(_light_word)
	_root.add_child(_light)
	_hide_all()


## How big the letters are, whether everybody has the same ones, and whether they are light on black.
func dress(big: float, plain: bool, clear: bool) -> void:
	_plain = plain
	_clear = clear
	for k: String in ["normal_font_size", "italics_font_size", "bold_font_size"]:
		_text.add_theme_font_size_override(k, roundi(30 * big))
	_text.custom_minimum_size.y = 104 * big
	_name.add_theme_font_size_override("font_size", roundi(26 * lerpf(1.0, big, 0.5)))
	_paper.bg_color = Color("0c090d") if clear else Look.PAPER
	_paper.border_color = Color.WHITE if clear else Look.INK


func _hide_all() -> void:
	for c: Control in [_panel, _name_bg, _more, _list, _light]:
		c.visible = false
	_open = false


## Black bars above and below, for scenes.
## For the moment in which somebody takes a picture.
func without_bars(yes: bool) -> void:
	for b in _bars:
		b.visible = not yes


func bars(on: bool, seconds := 0.5) -> void:
	var t := create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(_bars[0], "offset_bottom", 46.0 if on else 0.0, seconds)
	t.tween_property(_bars[1], "offset_top", -46.0 if on else 0.0, seconds)


static func decorated(text: String) -> String:
	var out := ""
	var on := false
	for i in text.length():
		if text[i] == "*":
			out += "[/i]" if on else "[i]"
			on = not on
		else:
			out += text[i]
	return out


## One line. Returns when the reader has had enough of it.
func say(node: Dictionary) -> void:
	var who: String = node.who
	if not _open:
		_open = true
		_panel.visible = true
		Look.arrive(_panel, Vector2(0, 22))
	_panel.visible = true
	_name_bg.visible = who != ""
	_name_bg.reset_size.call_deferred()
	_paper.content_margin_top = 38 if who != "" else 30
	_paper.content_margin_bottom = 18 if who != "" else 26
	if who != "":
		_name.text = People.called(who)
		_name_bg.add_theme_stylebox_override("panel", _tag(Color(People.ALL[who].ink as String)))
	var narrator := who == ""
	_text.add_theme_font_override("normal_font", Look.font("body") if _plain else Look.font("title_italic") if narrator else (Look.font("italic") if who == "vima" or who == "universe" else Look.font("body")))
	_text.add_theme_color_override("default_color", (Color("ffe9a8") if narrator else Color.WHITE) if _clear else Color("6b4f5c") if narrator else (Color("8a5410") if who == "vima" else Look.INK))
	_text.text = decorated(node.text)
	_text.visible_characters = 0
	_more.visible = false
	await get_tree().process_frame
	_name_bg.position = _panel.position + Vector2(34, -32)
	_more.text = "%s   ▼" % Keys.label("interact") if _turned < 6 else "▼"       # which key it is, until one knows
	_more.reset_size()
	_more_at = _panel.position + _panel.size - Vector2(_more.size.x + 26, _more.size.y + 12)
	_more.position = _more_at
	await _type(who)
	_more.visible = true
	_patience = (1.1 + _text.get_parsed_text().length() * 0.046) * goes_on
	await _pressed
	_turned += 1
	_more.visible = false
	Sound.play("page", -12.0)


func _tag(tone: Color) -> StyleBoxFlat:
	var s := Look.flat(tone, 14, 4)
	s.content_margin_left = 20
	s.content_margin_right = 20
	s.content_margin_top = 3
	s.content_margin_bottom = 4
	s.set_border_width_all(3)
	s.border_color = Look.INK
	return s


func _type(who: String) -> void:
	_typing = true
	var plain := _text.get_parsed_text()
	var i := 0
	var wait := 0.0
	var beat := 0
	while i < plain.length() and _typing:
		await get_tree().process_frame
		var dt := get_process_delta_time() * (5.0 if skipping else 1.0)
		wait -= dt
		while wait <= 0.0 and i < plain.length():
			i += 1
			var c := plain[i - 1]
			wait += 0.021 / speed
			if c in ".!?…" and (i >= plain.length() or plain[i] == " "):
				wait += 0.22 / speed
			elif c in ",;:" and i < plain.length() and plain[i] == " ":
				wait += 0.09 / speed
			elif c != " ":
				beat += 1
				if beat % 3 == 1 and who != "" and not skipping:
					Sound.voice(who, c)
					syllable.emit(c.to_lower())
		_text.visible_characters = i
	_text.visible_characters = -1
	_typing = false


func choose(texts: Array) -> int:
	if texts.size() == 2 and (texts[0] as String).begins_with("(light") and mirror:
		return await mirror.answer(texts)
	_panel.visible = _open
	for b in _list.get_children():
		_list.remove_child(b)
		b.queue_free()
	_buttons.clear()
	for i in texts.size():
		var b := Button.new()
		var s := Look.paper(18, 3, 10)
		s.content_margin_left = 26
		s.content_margin_right = 30
		var h: StyleBoxFlat = s.duplicate()
		h.bg_color = Look.SUN_PALE
		h.border_color = Color("b0701c")
		for st: String in ["normal", "pressed"]:
			b.add_theme_stylebox_override(st, s)
		b.add_theme_stylebox_override("hover", h)
		b.add_theme_stylebox_override("focus", h)
		var words: String = texts[i]
		b.text = words
		b.add_theme_font_size_override("font_size", 28)
		if words.begins_with("(") and words.find(")") == words.length() - 1:      # something he does, not says
			b.add_theme_font_override("font", Look.font("italic"))
			b.text = words.trim_prefix("(").trim_suffix(")")
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if words.length() > 62 else TextServer.AUTOWRAP_OFF
		if words.length() > 62:
			b.custom_minimum_size.x = 760
		b.size_flags_horizontal = Control.SIZE_SHRINK_END
		b.pressed.connect(func() -> void: _picked.emit(i))
		b.mouse_entered.connect(b.grab_focus)
		b.focus_entered.connect(func() -> void: Sound.play("tick", -14.0))
		_list.add_child(b)
		_buttons.append(b)
	_list.visible = true
	_list.offset_right = -minf(150.0, maxf(40.0, (_root.size.x - WIDE) / 2.0 - 20.0))
	_list.offset_bottom = 60 if _open else 120
	Look.arrive(_list, Vector2(30, 0))
	var before := Input.mouse_mode
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	await get_tree().create_timer(0.12).timeout
	if not _buttons.is_empty():
		_buttons[0].grab_focus()
	var i: int = await _picked
	Input.mouse_mode = before
	_list.visible = false
	Sound.play("choose", -8.0)
	return i


## Writes down what the light just said.
func show_light(kind: String) -> void:
	if not write_light or kind == "off" or not LIGHT_WORDS.has(kind):
		_light.visible = false
		return
	_light_pic.texture = load("res://assets/icons/ui/light_%s.png" % kind)
	_light_word.text = LIGHT_WORDS[kind]
	_light.visible = true
	_light.reset_size()
	_light.position.x = (_root.size.x - _light.size.x) / 2.0
	Look.arrive(_light, Vector2(0, -10), 0.18)


func hide_light() -> void:
	_light.visible = false


func close() -> void:
	_hide_all()


## The picture has changed, and the last line belonged to the old one.
func cut() -> void:
	if not _list.visible:
		_panel.visible = false
		_name_bg.visible = false
		_more.visible = false


## Out of the way while something is shown, without ending the conversation.
func aside() -> void:
	_panel.visible = false
	_name_bg.visible = false
	_more.visible = false
	_open = false


func _process(delta: float) -> void:
	_held = _held + delta if may_hurry and _open and _panel.visible and not _list.visible and Input.is_action_pressed("interact") else 0.0
	if _held > 0.55:
		_held -= 0.11
		push()
	elif goes_on > 0.0 and _more.visible and not _list.visible:
		_patience -= delta
		if _patience <= 0.0:
			_patience = 1000.0
			_pressed.emit()
	if _more.visible:
		_more.position.y = _more_at.y + 3.0 * sin(Time.get_ticks_msec() * 0.005)


func _unhandled_input(e: InputEvent) -> void:
	if not _open or _list.visible or not _panel.visible:
		return
	var go: bool = e.is_action_pressed("interact") or e.is_action_pressed("jump") or (e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT)
	if not go:
		return
	get_viewport().set_input_as_handled()
	if _typing:
		_typing = false
	else:
		_pressed.emit()


## For tests and for people who hold the key down.
func push() -> void:
	if _list.visible and not _buttons.is_empty():
		_picked.emit(0)
	elif _typing:
		_typing = false
	else:
		_pressed.emit()
