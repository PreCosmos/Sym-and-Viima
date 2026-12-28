class_name Lake
extends Node3D
## The Lake of Leth: the water, its mirror image of the valley, rings from things
## that fall in, and the light Vima sends across it.

const MIDDLE := Vector3(-15, 0, -12)

var mirror_scale := 0.5
var bright := 1.0                        ## how much sun there is, 0..1
var spare := Vector3(0, -99, 0)          ## somebody's place: the light doesn't burn their face away when it comes close
var water: ShaderMaterial
var _sheet: MeshInstance3D
var _view: SubViewport
var _eye: Camera3D
var _glow: OmniLight3D
var _rings: Array[Vector4] = []
var _answer := Vector4(0, 0, 4, 0)
var _broken := 0.0
var _whole := 0.0
var _dancing := 0.0
var _up := 0.0                             # how far up a tree the light has climbed
var _wall := Vector3.DOWN                  # which way it falls there
var _pool: Decal                         # the same light when it falls on land


func _ready() -> void:
	process_priority = 20                  # after the camera has moved, or the mirror would show where it was
	water = load("res://materials/water.tres")
	var m := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(92, 66)
	m.mesh = plane
	m.position = MIDDLE
	m.material_override = water
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.layers = Valley.LAYER_GRASS          # water does not mirror itself
	add_child(m)
	_sheet = m
	_glow = OmniLight3D.new()
	_glow.light_color = Color("ffc46a")
	_glow.omni_range = 11.0
	_glow.omni_attenuation = 1.2
	_glow.light_energy = 0.0
	_glow.visible = false
	add_child(_glow)
	_pool = Decal.new()
	_pool.texture_albedo = load("res://assets/textures/light_pool.png")
	_pool.texture_emission = _pool.texture_albedo
	_pool.modulate = Color("ffd88a")
	_pool.albedo_mix = 0.35
	_pool.cull_mask = Valley.LAYER_WORLD
	_pool.visible = false
	add_child(_pool)
	_rings.resize(8)
	for i in 8:
		_rings[i] = Vector4(0, 0, 99, 0)
	if mirror_scale > 0.0:
		_view = SubViewport.new()
		_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		_view.msaa_3d = Viewport.MSAA_DISABLED
		_view.positional_shadow_atlas_size = 0
		_view.mesh_lod_threshold = 4.0
		add_child(_view)
		_eye = Camera3D.new()
		_eye.cull_mask = Valley.LAYER_WORLD | Valley.LAYER_BODIES
		_view.add_child(_eye)
		_eye.current = true
		water.set_shader_parameter("mirror", _view.get_texture())
		water.set_shader_parameter("mirror_on", 1.0)


func _process(delta: float) -> void:
	for i in 8:
		_rings[i].z += delta
	water.set_shader_parameter("rings", _rings)
	var land := Land.height(_answer.x, _answer.y)
	var cam := get_viewport().get_camera_3d()          # right beside it the same light would be blinding
	var soft := lerpf(0.26, 1.0, smoothstep(1.5, 9.0, cam.global_position.distance_to(Vector3(_answer.x, maxf(land, 0.0), _answer.y)))) if cam else 1.0
	water.set_shader_parameter("answer", Vector4(_answer.x, _answer.y, _answer.z, _answer.w * soft))
	water.set_shader_parameter("broken", _broken)
	water.set_shader_parameter("whole", _whole)
	water.set_shader_parameter("dancing", _dancing)
	_glow.visible = _answer.w > 0.01 or _broken > 0.0
	var close := smoothstep(3.4, 0.6, Vector2(spare.x - _answer.x, spare.z - _answer.y).length())
	_glow.position = Vector3(_answer.x, maxf(land, 0.0) + lerpf(1.3, 0.30, close), _answer.y)
	_pool.visible = _answer.w > 0.01 and land > -0.4
	_pool.position = Vector3(_answer.x, maxf(land, 0.0), _answer.y)
	_pool.size = Vector3(_answer.z * 2.1, 3.0, _answer.z * 2.1)
	if _up > 0.0:
		_glow.position = Vector3(_answer.x, maxf(land, 0.0) + _up, _answer.y) - _wall * 0.9
		_pool.position = _glow.position + _wall * 0.9
		_pool.basis = Basis(Quaternion(Vector3.DOWN, _wall))
	else:
		_pool.basis = Basis()
	var snow := Calendar.snow_cover(Game.day, Game.clock)
	var pale := 1.0 - 0.86 * snow * smoothstep(-0.10, 0.0, land)      # snow is bright enough by itself
	_pool.albedo_mix = lerpf(0.75, 0.35, pale) * minf(_answer.w, 1.0)
	_pool.emission_energy = _answer.w * 1.7 * pale * soft
	var lit := maxf(_answer.w, randf_range(0.1, 0.8) * (1.0 - _broken) if _broken > 0.0 else 0.0)
	_glow.light_energy = lit * 1.5 * minf(pale, 1.0 - 0.9 * snow * bright) * (1.0 - 0.60 * close) * lerpf(0.5, 1.0, soft)
	look_up()


## Points the mirror's eye: the player's camera, reflected in the surface.
func look_up() -> void:
	var cam := get_viewport().get_camera_3d()
	if cam == null or _view == null or mirror_scale <= 0.0:
		return
	var t := cam.global_transform
	# Too far away, or the water is out of sight: do not draw the valley twice.
	var away := Vector2(t.origin.x - MIDDLE.x, (t.origin.z - MIDDLE.z) * 1.5).length()
	var on := away < 95.0 and t.origin.y > 0.05
	_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
	if not on:
		return
	var size := Vector2i(get_viewport().get_visible_rect().size * get_viewport().get_screen_transform().get_scale() * mirror_scale)
	if get_viewport() is SubViewport or size.x < 8:
		size = Vector2i(get_viewport().get_visible_rect().size * mirror_scale)
	if _view.size != size:
		_view.size = size
	var flip := func(v: Vector3) -> Vector3: return Vector3(v.x, -v.y, v.z)
	_eye.global_transform = Transform3D(Basis(flip.call(t.basis.x), -flip.call(t.basis.y), flip.call(t.basis.z)), flip.call(t.origin))
	_eye.fov = cam.fov
	_eye.near = maxf(cam.near, 0.1)
	_eye.far = 400.0


## 0 switches the mirror off, 1 draws it as sharp as the valley itself.
func set_mirror(k: float) -> void:
	mirror_scale = k
	water.set_shader_parameter("mirror_on", 1.0 if k > 0.0 and _view else 0.0)
	if _view and k <= 0.0:
		_view.render_target_update_mode = SubViewport.UPDATE_DISABLED


func set_mirror_environment(env: Environment) -> void:
	if _eye:
		_eye.environment = env


## No shore any more: it goes on for ever, and there is nothing in it but the sky.
func endless(on: bool) -> void:
	_sheet.scale = Vector3(12, 1, 16) if on else Vector3.ONE
	water.set_shader_parameter("endless", 1.0 if on else 0.0)


## Something touched the water.
func ring(at: Vector3, force := 1.0) -> void:
	var oldest := 0
	for i in 8:
		if _rings[i].z > _rings[oldest].z:
			oldest = i
	_rings[oldest] = Vector4(at.x, at.z, 0.0, force)


static var calm := 1.0                   ## how bright her light may get: Settings

## Where Vima's light lies and how strong it is, 0..1.
func shine(at: Vector3, strength: float, radius := 4.0) -> void:
	strength *= calm
	if strength <= 0.0:
		_dancing = 0.0
	_answer = Vector4(at.x, at.z, radius, strength)
	_broken = 0.0
	_whole = 0.0
	_up = 0.0


## A thousand pieces, which stay where they are and dance.
func dance(at: Vector3, k: float, radius := 2.0) -> void:
	shine(at, k, radius)
	_dancing = 1.0


## A perfect circle. k: how far it has got with that.
func circle(at: Vector3, k: float, radius := 2.2) -> void:
	shine(at, 1.0, lerpf(3.2, radius, k))
	_whole = k


## The light goes up something: a trunk, a wall. `towards` is the way it falls on it.
func climb(at: Vector3, height: float, towards: Vector3, strength: float, radius := 1.0) -> void:
	strength *= calm
	_answer = Vector4(at.x, at.z, radius, strength)
	_broken = 0.0
	_up = maxf(height, 0.01)
	_wall = towards.normalized()


## It breaks, and the pieces go all over the lake. k runs from 0 to 1.
func shatter(at: Vector3, k: float) -> void:
	_answer = Vector4(at.x, at.z, 3.4, 1.0 - smoothstep(0.0, 0.12, k))
	_broken = maxf(k, 0.001)


func where() -> Vector3:
	return Vector3(_answer.x, 0, _answer.y)


func shining() -> float:
	return _answer.w
