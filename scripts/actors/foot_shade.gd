class_name FootShade
extends Node3D
## Contact shadows in the space too small for the valley's shadow map.
## Project only onto scenery, so the colour follows the road over a slope
## or across a bridge and never paints a boot or a passing skirt.

static var _soft: Texture2D
var _feet: Array[int] = []
var _toes: Array[int] = []
var _prints: Array[Decal] = []
var _pool: Decal
var _height := 1.0
var _sole := 0.06


func fit(sk: Skeleton3D) -> void:
	if not _soft:
		var wash := GradientTexture2D.new()
		wash.fill = GradientTexture2D.FILL_RADIAL
		wash.fill_from = Vector2(0.5, 0.5)
		wash.fill_to = Vector2(1.0, 0.5)
		wash.gradient = Gradient.new()
		wash.gradient.offsets = PackedFloat32Array([0.0, 0.30, 0.58, 0.82, 1.0])
		wash.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0.84), Color(1, 1, 1, 0.38), Color(1, 1, 1, 0.07), Color(1, 1, 1, 0)])
		_soft = wash
	_height = clampf(sk.get_bone_global_rest(sk.find_bone("Head")).origin.y / 1.45, 0.65, 1.24)
	_pool = _patch(Vector3(1.12, 0.54, 0.90))
	for side: String in ["_L", "_R"]:
		_feet.append(sk.find_bone("Foot" + side))
		_toes.append(sk.find_bone("Toes" + side))
		_prints.append(_patch(Vector3(0.25, 0.26, 0.42)))
	_sole = sk.get_bone_global_rest(_feet[0]).origin.lerp(sk.get_bone_global_rest(_toes[0]).origin, 0.54).y


func _patch(span: Vector3) -> Decal:
	var d := Decal.new()
	d.texture_albedo = _soft
	d.cull_mask = Valley.LAYER_WORLD
	d.size = span * _height
	d.normal_fade = 0.72
	d.distance_fade_enabled = true
	d.distance_fade_begin = 11.0
	d.distance_fade_length = 7.0
	add_child(d)
	return d


func place(sk: Skeleton3D, strength: float) -> void:
	var eye := get_viewport().get_camera_3d()
	visible = strength > 0.01 and eye != null and global_position.distance_squared_to(eye.global_position) < 400.0
	if not visible:
		return
	var here := sk.global_position
	var floor_y := Land.floor_at(here.x, here.z) if here.y > -50.0 else here.y
	if absf(floor_y - here.y) > 1.25:
		visible = false
		return
	var high := maxf(here.y - floor_y, 0.0)
	_pool.global_position = Vector3(here.x, floor_y, here.z)
	_pool.modulate = Color(0.22, 0.12, 0.28, strength * 0.36 * (1.0 - smoothstep(0.0, 1.25, high)))
	for i in 2:
		var heel := sk.global_transform * sk.get_bone_global_pose(_feet[i]).origin
		var toe := sk.global_transform * sk.get_bone_global_pose(_toes[i]).origin
		var p := heel.lerp(toe, 0.54)
		var ground := Land.floor_at(p.x, p.z) if here.y > -50.0 else floor_y
		var lift := p.y - ground - _sole * sk.global_basis.y.length()
		var d := _prints[i]
		d.visible = lift < 0.21 and lift > -0.22
		if d.visible:
			d.global_transform = Transform3D(Basis(Vector3.UP, atan2(toe.x - heel.x, toe.z - heel.z)), Vector3(p.x, ground, p.z))
			d.modulate = Color(0.19, 0.12, 0.24, strength * 0.74 * (1.0 - smoothstep(0.01, 0.21, absf(lift))))
