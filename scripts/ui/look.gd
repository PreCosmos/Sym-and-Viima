class_name Look
## How everything on the screen is drawn: paper, ink and one warm yellow.

const PAPER := Color("fcf4e2")
const PAPER_DARK := Color("efe0c2")
const INK := Color("4a3040")
const INK_SOFT := Color("7d6370")
const SUN := Color("eda63a")
const SUN_PALE := Color("ffe2a0")
const TEAL := Color("2f6f66")
const BRICK := Color("c4523c")
const LEAF := Color("6c9a4a")

static var _theme: Theme
static var _fonts := {}


## body, bold, italic, title, title_italic, hand
static func font(kind := "body") -> Font:
	if _fonts.is_empty():
		var dir := "res://assets/fonts/"
		_fonts.body = load(dir + "AlegreyaSans-Medium.ttf")
		_fonts.bold = load(dir + "AlegreyaSans-Bold.ttf")
		_fonts.italic = load(dir + "AlegreyaSans-MediumItalic.ttf")
		_fonts.title = _weight(load(dir + "Alegreya.ttf"), 650)
		_fonts.title_italic = _weight(load(dir + "Alegreya-Italic.ttf"), 500)
		_fonts.hand = _weight(load(dir + "Caveat.ttf"), 550)
	return _fonts[kind]


static func _weight(f: Font, w: int) -> Font:
	var v := FontVariation.new()
	v.base_font = f
	v.variation_opentype = {"wght": w}
	return v


static func paper(radius := 22, border := 3, pad := 18, tone := PAPER, line := INK) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = tone
	s.set_corner_radius_all(radius)
	s.corner_detail = 12
	s.set_border_width_all(border)
	s.border_color = line
	s.set_content_margin_all(pad)
	s.shadow_color = Color(0.16, 0.08, 0.14, 0.26)
	s.shadow_size = 7
	s.shadow_offset = Vector2(0, 5)
	s.anti_aliasing_size = 0.8
	return s


static func flat(tone: Color, radius := 14, pad := 10) -> StyleBoxFlat:
	var s := StyleBoxFlat.new()
	s.bg_color = tone
	s.set_corner_radius_all(radius)
	s.corner_detail = 10
	s.set_content_margin_all(pad)
	return s


static func theme() -> Theme:
	if _theme:
		return _theme
	var t := Theme.new()
	t.default_font = font("body")
	t.default_font_size = 24
	t.set_color("font_color", "Label", INK)
	t.set_color("default_color", "RichTextLabel", INK)
	t.set_font("normal_font", "RichTextLabel", font("body"))
	t.set_font("bold_font", "RichTextLabel", font("bold"))
	t.set_font("italics_font", "RichTextLabel", font("italic"))
	t.set_stylebox("panel", "PanelContainer", paper())
	for state: String in ["normal", "hover", "pressed", "focus", "disabled"]:
		var s := flat(PAPER_DARK, 14, 10)
		s.content_margin_left = 20
		s.content_margin_right = 20
		match state:
			"hover": s.bg_color = SUN_PALE
			"pressed": s.bg_color = SUN
			"focus":
				s.bg_color = Color(0, 0, 0, 0)
				s.set_border_width_all(3)
				s.border_color = SUN
			"disabled": s.bg_color = Color(PAPER_DARK, 0.5)
		t.set_stylebox(state, "Button", s)
	t.set_font("font", "Button", font("bold"))
	for c: String in ["font_color", "font_hover_color", "font_pressed_color", "font_focus_color"]:
		t.set_color(c, "Button", INK)
	t.set_color("font_disabled_color", "Button", Color(INK, 0.38))
	var track := flat(Color(INK, 0.16), 6, 0)
	track.content_margin_top = 6
	track.content_margin_bottom = 6
	t.set_stylebox("slider", "HSlider", track)
	t.set_stylebox("grabber_area", "HSlider", flat(SUN, 6, 0))
	t.set_stylebox("grabber_area_highlight", "HSlider", flat(SUN, 6, 0))
	var bar := flat(Color(INK, 0.10), 5, 5)
	t.set_stylebox("scroll", "VScrollBar", bar)
	t.set_stylebox("grabber", "VScrollBar", flat(Color(INK, 0.35), 5, 5))
	t.set_stylebox("grabber_highlight", "VScrollBar", flat(Color(INK, 0.5), 5, 5))
	t.set_stylebox("grabber_pressed", "VScrollBar", flat(INK_SOFT, 5, 5))
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	t.set_stylebox("panel", "TooltipPanel", paper(12, 2, 10))
	t.set_color("font_color", "TooltipLabel", INK)
	_theme = t
	return t


static func words(text: String, size := 24, kind := "body", color := INK) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font(kind))
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	return l


## Words that must be readable on top of the world.
static func bright(text: String, size := 24, kind := "bold") -> Label:
	var l := words(text, size, kind, Color("fffaf0"))
	l.add_theme_color_override("font_outline_color", Color(INK, 0.92))
	l.add_theme_constant_override("outline_size", maxi(6, size / 4))
	l.add_theme_constant_override("line_spacing", 0)
	return l


static func picture(tex: Texture2D, size := 48) -> TextureRect:
	var r := TextureRect.new()
	r.texture = tex
	r.custom_minimum_size = Vector2(size, size)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	r.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return r


static func gap(w := 0, h := 0) -> Control:
	var c := Control.new()
	c.custom_minimum_size = Vector2(w, h)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


## Fades and nudges a control into place.
static func arrive(c: CanvasItem, from := Vector2(0, 14), seconds := 0.22) -> void:
	c.modulate.a = 0.0
	var t := c.create_tween().set_parallel().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
	t.tween_property(c, "modulate:a", 1.0, seconds)
	if c is Control and not c.get_parent() is Container:
		var home: Vector2 = c.position
		c.position = home + from
		t.tween_property(c, "position", home, seconds)
