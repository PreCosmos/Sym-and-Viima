class_name Polaroids
## Pictures the year took of itself, and the ones the player took. They come back
## at the end.

const CAPTIONS := {
	"glad": "I AM GLAD YOU CAME.", "name": "Two syllables.", "deer": "Pear, eating pears.", "well": "Found, one (1) child.", "lantern": "Lantern Supper.", "long_table": "The Long Table.",
	"fox": "It is the size of a thumb.", "cave": "Not my favourite place.", "maya": "Only resting, apparently.", "two_cups": "Two cups.", "blossom": "Blossom Night.", "roof": "Counting ceilings from above.",
	"sun": "A sun that can go anywhere.", "seen": "There you are.", "bridge": "Everybody.", "tea": "Berry tea.",
}

static var dir := "user://pictures/"
static var _cache := {}
static var _early := {}                 ## taken while nobody was looking at a camera, to be shown later


## The best moment of an evening is not always the one in which there is time to look at a picture.
static func take_early(name_: String, from: Viewport) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	var img := from.get_texture().get_image()
	var edge := ceili(img.get_height() * 0.052)          # the black bars of a scene are not part of the picture
	_early[name_] = img.get_region(Rect2i(0, edge, img.get_width(), img.get_height() - 2 * edge))


static func early(name_: String) -> Image:
	var img: Image = _early.get(name_)
	_early.erase(name_)
	return img


static func keep(name_: String, img: Image) -> void:
	DirAccess.make_dir_recursive_absolute(dir)
	var w := img.get_width()
	var h := img.get_height()
	var side := mini(w, int(h * 1.34))
	img = img.get_region(Rect2i((w - side) / 2, 0, side, h))
	img.resize(804, 600, Image.INTERPOLATE_LANCZOS)
	img.save_jpg(dir + name_ + ".jpg", 0.9)
	_cache.erase(name_)


static func names() -> Array:
	var out := []
	if DirAccess.dir_exists_absolute(dir):
		for f in DirAccess.get_files_at(dir):
			if f.ends_with(".jpg"):
				out.append(f.trim_suffix(".jpg"))
	out.sort_custom(func(a: String, b: String) -> bool: return FileAccess.get_modified_time(dir + a + ".jpg") < FileAccess.get_modified_time(dir + b + ".jpg"))
	return out


static func clear() -> void:
	for n: String in names():
		DirAccess.remove_absolute(dir + n + ".jpg")
	_cache.clear()


static func texture(name_: String) -> Texture2D:
	if not _cache.has(name_):
		var img := Image.load_from_file(dir + name_ + ".jpg") if FileAccess.file_exists(dir + name_ + ".jpg") else null
		_cache[name_] = ImageTexture.create_from_image(img) if img else null
	return _cache[name_]


static func card(name_: String, wide := 340.0) -> PanelContainer:
	var p := PanelContainer.new()
	var s := Look.paper(6, 2, 14, Color("fffaf0"), Color(Look.INK, 0.5))
	s.content_margin_bottom = 8
	p.add_theme_stylebox_override("panel", s)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 4)
	p.add_child(v)
	var r := TextureRect.new()
	r.texture = texture(name_)
	r.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	r.custom_minimum_size = Vector2(wide - 28, (wide - 28) * 0.746)
	v.add_child(r)
	var l := Look.words(CAPTIONS.get(name_, "A good day."), 27, "hand")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	v.add_child(l)
	return p
