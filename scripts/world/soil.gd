class_name Soil
## What Sym's hands did to the ground, as a picture over the whole valley that the
## ground, grass and flower shaders read. Four things per quarter metre:
## tilled, wet, cleared of grass, and meadow (tall grass and more flowers).

enum { TILLED, WET, CLEARED, MEADOW }

const PER_METRE := 4

static var _img: Image
static var _tex: ImageTexture
static var _dirty := false


static func ready() -> void:
	Land.ready()
	var w := int((Land.nx - 1) * Land.cell) * PER_METRE
	var h := int((Land.nz - 1) * Land.cell) * PER_METRE
	_img = Image.create_empty(w, h, false, Image.FORMAT_RGBA8)
	_img.fill(Color(0, 0, 0, 0))
	_tex = ImageTexture.create_from_image(_img)
	RenderingServer.global_shader_parameter_set("valley_soil", _tex)


static func _put(i: int, j: int, what: int, amount: float) -> void:
	if i < 0 or j < 0 or i >= _img.get_width() or j >= _img.get_height():
		return
	var c := _img.get_pixel(i, j)
	c[what] = amount
	_img.set_pixel(i, j, c)


## One square metre of garden.
static func tile(x: int, z: int, what: int, amount: float) -> void:
	if _img == null:
		return
	var i0 := int((x - Land.x0) * PER_METRE)
	var j0 := int((z - Land.z0) * PER_METRE)
	for j in PER_METRE:
		for i in PER_METRE:
			_put(i0 + i, j0 + j, what, amount)
	_dirty = true


static func patch(at: Vector3, radius: float, what: int, amount := 1.0) -> void:
	if _img == null:
		return
	var ci := (at.x - Land.x0) * PER_METRE
	var cj := (at.z - Land.z0) * PER_METRE
	var r := radius * PER_METRE
	for j in range(floori(cj - r), ceili(cj + r) + 1):
		for i in range(floori(ci - r), ceili(ci + r) + 1):
			var d := Vector2(i + 0.5 - ci, j + 0.5 - cj).length() / r
			if d < 1.0 and i >= 0 and j >= 0 and i < _img.get_width() and j < _img.get_height():
				var k := smoothstep(1.0, 0.65, d) * amount
				_put(i, j, what, maxf(k, _img.get_pixel(i, j)[what]) if amount > 0.0 else 0.0)
	_dirty = true


## Call once a frame: sends the picture to the graphics card if anything changed.
static func flush() -> void:
	if _dirty and _tex:
		_tex.update(_img)
		_dirty = false
