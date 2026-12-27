class_name Land
## The lay of the land: heights, ground cover, paths and where things grow, as
## painted by art/make_world.py. Needs no screen, so tests can use it too.
##
## x runs east, z runs south, the lake's surface is y = 0.

const DIR := "res://assets/world/"

static var data := {}
static var x0 := 0.0
static var z0 := 0.0
static var cell := 0.5
static var nx := 0
static var nz := 0
static var heights: PackedFloat32Array
static var decks: Array = []         ## bridges: [world to deck, half length, half width, rise, height of the ends]
static var _cover: Image


static func ready() -> void:
	if not data.is_empty():
		return
	data = JSON.parse_string(FileAccess.get_file_as_string(DIR + "world.json"))
	x0 = data.x0
	z0 = data.z0
	cell = data.cell
	nx = int(data.nx)
	nz = int(data.nz)
	heights = FileAccess.get_file_as_bytes(DIR + "height.bin").to_float32_array()
	_cover = (load(DIR + "ground.png") as Texture2D).get_image()
	if _cover.is_compressed():
		_cover.decompress()


static func height(x: float, z: float) -> float:
	ready()
	var u := clampf((x - x0) / cell, 0.0, nx - 1.001)
	var v := clampf((z - z0) / cell, 0.0, nz - 1.001)
	var i := int(u)
	var j := int(v)
	var k := j * nx + i
	return lerpf(lerpf(heights[k], heights[k + 1], u - i), lerpf(heights[k + nx], heights[k + nx + 1], u - i), v - j)


static func arch(x: float, half: float, rise: float) -> float:
	return rise * (1.0 - (x / half) * (x / half))


## Where feet end up: the ground, or a bridge above it.
static func floor_at(x: float, z: float) -> float:
	var h := height(x, z)
	for d: Array in decks:
		var p: Vector3 = (d[0] as Transform3D) * Vector3(x, 0, z)
		if absf(p.x) < d[1] and absf(p.z) < d[2]:
			h = maxf(h, d[4] + arch(p.x, d[1], d[3]) + 0.03)
	return h


## The same place, standing on the ground.
static func on(p: Vector3) -> Vector3:
	return Vector3(p.x, floor_at(p.x, p.z), p.z)


static func normal(x: float, z: float) -> Vector3:
	return Vector3(height(x - 0.4, z) - height(x + 0.4, z), 0.8, height(x, z - 0.4) - height(x, z + 0.4)).normalized()


## r path, g grass, b woodland, a flowers.
static func cover(x: float, z: float) -> Color:
	ready()
	return _cover.get_pixel(clampi(int((x - x0) * 4.0), 0, _cover.get_width() - 1), clampi(int((z - z0) * 4.0), 0, _cover.get_height() - 1))


## Metres of water over the ground here, 0 on land. The brook counts only a little.
static func depth(x: float, z: float) -> float:
	return maxf(0.0, -height(x, z))


static func inside(x: float, z: float, margin := 6.0) -> bool:
	return x > x0 + margin and z > z0 + margin and x < x0 + (nx - 1) * cell - margin and z < z0 + (nz - 1) * cell - margin
