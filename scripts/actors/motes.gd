class_name Motes
## Little lights: what the Invi shed when they move, and what Vima's answers do
## to the air.


static func _speck(size: float, color: Color) -> QuadMesh:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = load("res://assets/textures/dot.png")
	m.albedo_color = color
	m.disable_fog = true
	var q := QuadMesh.new()
	q.size = Vector2.ONE * size
	q.material = m
	return q


static func _fade() -> GradientTexture1D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.18, 0.65, 1.0])
	g.colors = PackedColorArray([Color(1, 1, 1, 0), Color(1, 1, 1, 1), Color(1, 1, 1, 0.7), Color(1, 1, 1, 0)])
	var t := GradientTexture1D.new()
	t.gradient = g
	return t


static func _swell(points: Array) -> CurveTexture:
	var c := Curve.new()
	for p: Array in points:
		c.add_point(Vector2(p[0], p[1]))
	var t := CurveTexture.new()
	t.curve = c
	return t


static func trail(size := 1.0) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = 46
	p.lifetime = 3.2
	p.preprocess = 2.0
	p.randomness = 0.6
	p.draw_pass_1 = _speck(0.022, Color(1.6, 1.35, 0.9))
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.layers = Valley.LAYER_GRASS
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	m.emission_box_extents = Vector3(0.24, 0.55, 0.20) * size
	m.emission_shape_offset = Vector3(0, 0.62, 0) * size
	m.direction = Vector3(0, 1, 0)
	m.spread = 40.0
	m.initial_velocity_min = 0.02
	m.initial_velocity_max = 0.12
	m.gravity = Vector3(0, 0.035, 0)
	m.turbulence_enabled = true
	m.turbulence_noise_strength = 0.35
	m.turbulence_noise_scale = 2.2
	m.turbulence_influence_min = 0.03
	m.turbulence_influence_max = 0.10
	m.scale_min = 0.4
	m.scale_max = 1.3
	m.color_ramp = _fade()
	m.hue_variation_min = -0.06
	m.hue_variation_max = 0.42
	p.process_material = m
	return p


## A burst of light where something wonderful happened.
static func burst(count := 60, color := Color(1.8, 1.4, 0.7), reach := 1.0) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = count
	p.lifetime = 2.4
	p.one_shot = true
	p.explosiveness = 0.85
	p.draw_pass_1 = _speck(0.05, color)
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = 0.15 * reach
	m.direction = Vector3(0, 1, 0)
	m.spread = 75.0
	m.initial_velocity_min = 0.4 * reach
	m.initial_velocity_max = 1.7 * reach
	m.damping_min = 0.6
	m.damping_max = 1.4
	m.gravity = Vector3(0, -0.15, 0)
	m.scale_min = 0.4
	m.scale_max = 1.3
	m.scale_curve = _swell([[0.0, 0.4], [0.2, 1.0], [1.0, 0.0]])
	m.color_ramp = _fade()
	p.process_material = m
	p.finished.connect(p.queue_free)
	return p


## Water that somebody has just fallen into.
static func splash(count := 90, force := 1.0) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = count
	p.lifetime = 1.15
	p.one_shot = true
	p.explosiveness = 0.92
	var drop := _speck(0.075, Color(0.88, 0.97, 1.0, 0.95))
	(drop.material as StandardMaterial3D).blend_mode = BaseMaterial3D.BLEND_MODE_MIX
	p.draw_pass_1 = drop
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var m := ParticleProcessMaterial.new()
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_RING
	m.emission_ring_axis = Vector3.UP
	m.emission_ring_radius = 0.42
	m.emission_ring_inner_radius = 0.18
	m.emission_ring_height = 0.05
	m.direction = Vector3(0, 1, 0)
	m.spread = 30.0
	m.initial_velocity_min = 1.6 * force
	m.initial_velocity_max = 4.4 * force
	m.radial_velocity_min = 0.3
	m.radial_velocity_max = 1.1
	m.gravity = Vector3(0, -9.0, 0)
	m.scale_min = 0.35
	m.scale_max = 1.5
	m.scale_curve = _swell([[0.0, 0.7], [0.15, 1.0], [1.0, 0.35]])
	m.color_ramp = _fade()
	p.process_material = m
	p.finished.connect(p.queue_free)
	return p
