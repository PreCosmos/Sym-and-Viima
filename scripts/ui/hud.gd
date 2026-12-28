class_name Hud
extends CanvasLayer
## What is on the screen while one walks around: the sundial, the satchel's first
## ten pockets, strength, a hint about what E would do, and news.

const SLOT := 62

var world: World
var goal := "":
	set(v):
		if goal != v:
			goal = v
			_goal.text = v
			_goal.visible = v != ""
var _root: Control
var _dial: Dial
var _when: Label
var _title: Label
var _goal: Label
var _coins: Label
var _slots: Array = []
var _held: Label
var _strength: ProgressBar
var _prompts: HBoxContainer
var _prompt_key := ""
var _news: VBoxContainer
var _card: Control
var _hint: Label
var _knack: PanelContainer
var _knack_pic: TextureRect
var _knack_name: Label
var _held_fade := 0.0


func _ready() -> void:
	layer = 5
	_root = Control.new()
	_root.set_anchors_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.theme = Look.theme()
	add_child(_root)
	_make_corner()
	_make_belt()
	_make_news()
	Game.bag_changed.connect(_fill_belt)
	Game.hand_changed.connect(_choose)
	Game.money_changed.connect(func() -> void: _coins.text = str(Game.money))
	Game.strength_changed.connect(_show_strength)
	Game.notice.connect(tell)
	Game.knack_learned.connect(func(_k: String) -> void: show_knack())
	refresh()


func refresh() -> void:
	_fill_belt()
	_choose()
	_coins.text = str(Game.money)
	_show_strength()
	show_knack()


func shown(on: bool) -> void:
	_root.visible = on


var _fading: Tween


func fade(on: bool, seconds := 0.25) -> void:
	if _fading:
		_fading.kill()
	_fading = create_tween()
	if on:
		_root.visible = true
	_fading.tween_property(_root, "modulate:a", 1.0 if on else 0.0, seconds)


# --- the corner with the sundial --------------------------------------------------

func _make_corner() -> void:
	var box := HBoxContainer.new()
	box.position = Vector2(26, 22)
	box.add_theme_constant_override("separation", 14)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(box)
	_dial = Dial.new()
	_dial.custom_minimum_size = Vector2(104, 104)
	box.add_child(_dial)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", -4)
	col.alignment = BoxContainer.ALIGNMENT_CENTER
	box.add_child(col)
	_when = Look.bright("", 27)
	col.add_child(_when)
	_title = Look.bright("", 21, "title_italic")
	col.add_child(_title)
	var purse := HBoxContainer.new()
	purse.add_theme_constant_override("separation", 6)
	purse.add_child(Look.picture(load("res://assets/icons/ui/coin.png"), 26))
	_coins = Look.bright("0", 23)
	purse.add_child(_coins)
	col.add_child(Look.gap(0, 6))
	col.add_child(purse)
	_goal = Look.bright("", 25, "hand")
	_goal.position = Vector2(34, 136)
	_goal.visible = false
	_goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_goal.custom_minimum_size.x = 560
	_root.add_child(_goal)


func show_time() -> void:
	_when.text = "%s %d   %s" % [Calendar.season_name(Game.day), Calendar.day_of_season(Game.day), Calendar.clock_text(Game.clock)]
	_title.text = Calendar.title(Game.day)
	_dial.show_time(Game.clock, Game.sky(), Game.season(), Game.has_voice())


# --- the belt ---------------------------------------------------------------------

func _make_belt() -> void:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 7)
	row.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	row.grow_horizontal = Control.GROW_DIRECTION_BOTH
	row.grow_vertical = Control.GROW_DIRECTION_BEGIN
	row.offset_bottom = -22
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(row)
	for i in 10:
		var s := Slot.new()
		s.key = Keys.label("slot_%d" % i) if i < 0 else str((i + 1) % 10)
		s.custom_minimum_size = Vector2(SLOT, SLOT)
		s.mouse_filter = Control.MOUSE_FILTER_IGNORE
		row.add_child(s)
		_slots.append(s)
	var side := VBoxContainer.new()
	side.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	side.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	side.grow_vertical = Control.GROW_DIRECTION_BEGIN
	side.offset_right = -28
	side.offset_bottom = -24
	side.add_theme_constant_override("separation", 10)
	side.alignment = BoxContainer.ALIGNMENT_END
	_root.add_child(side)
	_knack = PanelContainer.new()
	_knack.add_theme_stylebox_override("panel", Look.paper(18, 3, 8))
	var kb := HBoxContainer.new()
	_knack.add_child(kb)
	_knack_pic = Look.picture(null, 46)
	kb.add_child(_knack_pic)
	_knack_name = Look.words("", 22, "bold")
	kb.add_child(_knack_name)
	side.add_child(_knack)
	var srow := HBoxContainer.new()
	srow.alignment = BoxContainer.ALIGNMENT_END
	srow.add_theme_constant_override("separation", 6)
	srow.add_child(Look.picture(load("res://assets/icons/ui/leaf.png"), 34))
	_strength = ProgressBar.new()
	_strength.custom_minimum_size = Vector2(190, 22)
	_strength.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_strength.show_percentage = false
	_strength.max_value = Game.FULL
	var back := Look.flat(Color(Look.PAPER, 0.85), 11, 0)
	back.set_border_width_all(3)
	back.border_color = Look.INK
	_strength.add_theme_stylebox_override("background", back)
	var fill := Look.flat(Look.LEAF, 11, 0)
	fill.set_border_width_all(3)
	fill.border_color = Look.INK
	_strength.add_theme_stylebox_override("fill", fill)
	srow.add_child(_strength)
	side.add_child(srow)
	_held = Look.bright("", 24)
	_held.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_held.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_held.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_held.offset_bottom = -92
	_held.modulate.a = 0.0
	_root.add_child(_held)
	_prompts = HBoxContainer.new()
	_prompts.add_theme_constant_override("separation", 26)
	_prompts.alignment = BoxContainer.ALIGNMENT_CENTER
	_prompts.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_prompts.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_prompts.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_prompts.offset_bottom = -132
	_root.add_child(_prompts)
	_hint = Look.bright("", 23, "italic")
	_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hint.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_hint.offset_bottom = -178
	_root.add_child(_hint)


func _fill_belt() -> void:
	for i in 10:
		_slots[i].put(Game.bag[i] if i < Game.bag.size() else null)


func _choose() -> void:
	for i in 10:
		_slots[i].chosen = i == Game.hand
	var id: String = Game.held()
	_held.text = Items.called(id) if id != "" else ""
	_held.modulate.a = 1.0
	_held_fade = 1.8


func _show_strength() -> void:
	var t := create_tween()
	t.tween_property(_strength, "value", Game.strength, 0.25)


func show_knack() -> void:
	_knack.visible = Game.knack != ""
	if Game.knack == "":
		return
	var teacher := "pear"
	for a: String in Neighbours.ALL:
		if Neighbours.ALL[a].knack == Game.knack:
			teacher = a
	var path := "res://assets/icons/animals/%s.png" % teacher
	_knack_pic.texture = load(path) if ResourceLoader.exists(path) else null
	_knack_name.text = "%s   %s" % [Keys.label("knack"), Neighbours.KNACKS[Game.knack].name]


func _process(delta: float) -> void:
	_held_fade -= delta
	if _held_fade < 0.0 and _held.modulate.a > 0.0:
		_held.modulate.a = maxf(0.0, _held.modulate.a - delta * 2.0)


# --- hints --------------------------------------------------------------------------

## list of [action, words]
func offer(list: Array) -> void:
	var key := str(list) + str(Keys.on_pad)
	if key == _prompt_key:
		return
	_prompt_key = key
	for c in _prompts.get_children():
		_prompts.remove_child(c)
		c.queue_free()
	for p: Array in list:
		_prompts.add_child(cap(p[0], p[1]))


static func cap(action: String, words: String, size := 25) -> Control:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 9)
	var k := PanelContainer.new()
	k.add_theme_stylebox_override("panel", Look.paper(9, 3, 3))
	var l := Look.words(Keys.label(action), size - 3, "bold")
	l.custom_minimum_size.x = size
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	k.add_child(l)
	row.add_child(k)
	row.add_child(Look.bright(words, size))
	return row


var wants_hints := true

func hint(text: String) -> void:
	if not wants_hints:
		text = ""
	if _hint.text != text:
		_hint.text = text


# --- news ---------------------------------------------------------------------------

func _make_news() -> void:
	_news = VBoxContainer.new()
	_news.set_anchors_and_offsets_preset(Control.PRESET_CENTER_RIGHT)
	_news.grow_horizontal = Control.GROW_DIRECTION_BEGIN
	_news.grow_vertical = Control.GROW_DIRECTION_BOTH
	_news.offset_right = -28
	_news.alignment = BoxContainer.ALIGNMENT_END
	_news.add_theme_constant_override("separation", 8)
	_root.add_child(_news)


func tell(text: String, picture: Texture2D = null) -> void:
	for c: Control in _news.get_children():                 # the same again: count instead of repeating
		if c.get_meta("text", "") == text and not c.get_meta("old", false):
			var n: int = c.get_meta("n", 1) + 1
			c.set_meta("n", n)
			(c.get_meta("label") as Label).text = "%s  (%d)" % [text, n]
			return
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Look.paper(15, 3, 8))
	p.size_flags_horizontal = Control.SIZE_SHRINK_END
	var row := HBoxContainer.new()
	p.add_child(row)
	if picture:
		row.add_child(Look.picture(picture, 40))
	var l := Look.words(text, 23, "bold")
	row.add_child(l)
	p.set_meta("text", text)
	p.set_meta("label", l)
	_news.add_child(p)
	if _news.get_child_count() > 6:
		_news.get_child(0).queue_free()
	p.modulate.a = 0.0
	var t := p.create_tween()
	t.tween_property(p, "modulate:a", 1.0, 0.18)
	t.tween_interval(2.6 + text.length() * 0.03)
	t.tween_callback(func() -> void: p.set_meta("old", true))
	t.tween_property(p, "modulate:a", 0.0, 0.5)
	t.tween_callback(p.queue_free)


## Big words across the middle, for new days and chapters.
func card(big: String, small := "", seconds := 3.4) -> void:
	if _card:
		_card.queue_free()
	_card = VBoxContainer.new()
	add_child(_card)
	(_card as VBoxContainer).alignment = BoxContainer.ALIGNMENT_CENTER
	_card.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_card.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_card.offset_top = 168
	var s := Look.bright(small, 30, "title_italic")
	s.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	s.visible = small != ""
	_card.add_child(s)
	var b := Look.bright(big, 66, "title")
	b.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_card.add_child(b)
	_card.modulate.a = 0.0
	var t := _card.create_tween()
	t.tween_property(_card, "modulate:a", 1.0, 0.7)
	t.tween_interval(seconds)
	t.tween_property(_card, "modulate:a", 0.0, 0.9)
	t.tween_callback(_card.queue_free)


# --- pieces -------------------------------------------------------------------------

class Slot extends Control:
	var key := ""
	var thing: Variant = null
	var chosen := false:
		set(v):
			chosen = v
			queue_redraw()

	func put(t: Variant) -> void:
		thing = t
		queue_redraw()

	func _draw() -> void:
		var r := Rect2(Vector2.ZERO, size)
		if chosen:
			r = r.grow(4)
			r.position.y -= 5
		var s := Look.paper(15, 3, 0, Color("ffe9b4") if chosen else Color(Look.PAPER, 0.90))
		if chosen:
			s.border_color = Color("c27a1e")
			s.set_border_width_all(4)
		draw_style_box(s, r)
		if key != "":
			draw_string(Look.font("bold"), r.position + Vector2(8, 18), key, HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(Look.INK, 0.55))
		if thing == null:
			return
		var tex := Items.icon(thing.id)
		if tex:
			draw_texture_rect(tex, Rect2(r.position + r.size * 0.12, r.size * 0.78), false)
		if thing.id == "watering_can":
			var w := r.size.x - 18.0
			draw_rect(Rect2(r.position + Vector2(9, r.size.y - 12), Vector2(w, 5)), Color(Look.INK, 0.35))
			draw_rect(Rect2(r.position + Vector2(9, r.size.y - 12), Vector2(w * Game.can / Game.CAN_HOLDS, 5)), Color("5aa7e0"))
		if thing.n > 1:
			var t := str(int(thing.n))
			var f := Look.font("bold")
			var at := r.end - Vector2(f.get_string_size(t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19).x + 7, 8)
			draw_string_outline(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, 6, Look.PAPER)
			draw_string(f, at, t, HORIZONTAL_ALIGNMENT_LEFT, -1, 19, Look.INK)


## The clock is a sundial. No sun, no shadow, no answer from the lake.
class Dial extends Control:
	var clock := 6.0
	var sky := "sun"
	var season := 0
	var voice := true
	var _pics := {}                        # a picture has to be kept, or it is gone before it is drawn

	func show_time(c: float, s: String, se: int, v: bool) -> void:
		if absf(c - clock) > 0.04 or s != sky or se != season or v != voice:
			clock = c
			sky = s
			season = se
			voice = v
			queue_redraw()

	func _draw() -> void:
		var m := size / 2.0
		var r := size.x / 2.0 - 3.0
		draw_circle(m + Vector2(0, 4), r, Color(0.16, 0.08, 0.14, 0.24))
		draw_circle(m, r, Look.PAPER)
		var ring: Color = [Color("e79b55"), Color("9dbde4"), Color("a9cf83"), Color("f0c552")][season]
		draw_arc(m, r - 6.0, 0, TAU, 64, ring, 8.0, true)
		draw_arc(m, r, 0, TAU, 64, Look.INK, 3.0, true)
		draw_arc(m, r - 11.0, 0, TAU, 64, Color(Look.INK, 0.4), 1.5, true)
		for h in range(6, 25, 3):
			var a := _angle(h)
			var d := Vector2(cos(a), sin(a))
			draw_line(m + d * (r - 17.0), m + d * (r - 12.0), Color(Look.INK, 0.65), 2.5, true)
		var a := _angle(clock)
		var tip := Vector2(cos(a), sin(a))
		if voice:
			draw_colored_polygon(PackedVector2Array([m + tip.orthogonal() * 5.0, m + tip * (r - 15.0), m - tip.orthogonal() * 5.0]), Color("5a4a80", 0.75))
		else:
			draw_line(m, m + tip * (r - 20.0), Color(Look.INK, 0.22), 2.0, true)
		draw_circle(m, 5.5, Color("d99a32"))
		draw_arc(m, 5.5, 0, TAU, 24, Look.INK, 2.0, true)
		var id := "moon" if clock > 19.5 and sky in ["sun", "cloud", "moon"] else ("grey" if sky == "moon" else sky)
		if not _pics.has(id):
			_pics[id] = load("res://assets/icons/ui/sky_%s.png" % id)
		draw_texture_rect(_pics[id], Rect2(Vector2(size.x - 38, size.y - 36), Vector2(42, 42)), false)

	## Morning on the left, noon at the top, evening on the right, like a real one from behind.
	func _angle(h: float) -> float:
		return lerpf(PI * 0.94, PI * 2.06, clampf((h - 6.0) / 18.0, 0.0, 1.0))
