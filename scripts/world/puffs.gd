class_name Puffs
## Round, solid puffs with a light side and a dark side: smoke, dust, steam.


static func _quad(size: float, tone: Color, ragged := 0.35) -> QuadMesh:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/puff.gdshader")
	m.set_shader_parameter("tone", tone)
	m.set_shader_parameter("ragged", ragged)
	var q := QuadMesh.new()
	q.size = Vector2.ONE * size
	q.material = m
	return q


static func _curve(points: Array) -> CurveTexture:
	var c := Curve.new()
	for p: Array in points:
		c.add_point(Vector2(p[0], p[1]))
	var t := CurveTexture.new()
	t.curve = c
	return t


## Vertex alpha is how much of the puff is left.
static func _life(points: Array) -> GradientTexture1D:
	var g := Gradient.new()
	var at := PackedFloat32Array()
	var cols := PackedColorArray()
	for p: Array in points:
		at.append(p[0])
		cols.append(Color(1, 1, 1, p[1]))
	g.offsets = at
	g.colors = cols
	var t := GradientTexture1D.new()
	t.gradient = g
	return t


static func _base(amount: int, life: float, mesh: QuadMesh) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = amount
	p.lifetime = life
	p.draw_pass_1 = mesh
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.layers = Valley.LAYER_GRASS
	var m := ParticleProcessMaterial.new()
	m.angle_min = -180.0
	m.angle_max = 180.0
	p.process_material = m
	return p


static func smoke() -> GPUParticles3D:
	var p := _base(15, 9.0, _quad(1.0, Color("e9e3ea"), 0.5))
	p.preprocess = 8.0
	p.visibility_aabb = AABB(Vector3(-6, -1, -6), Vector3(12, 9, 12))
	p.visibility_range_end = 140.0
	var m: ParticleProcessMaterial = p.process_material
	m.direction = Vector3(0.35, 1, -0.15)
	m.spread = 7.0
	m.initial_velocity_min = 0.42
	m.initial_velocity_max = 0.60
	m.gravity = Vector3(0.055, 0.0, -0.020)
	m.angular_velocity_min = -14.0
	m.angular_velocity_max = 14.0
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = 0.10
	m.scale_min = 0.75
	m.scale_max = 1.45
	m.scale_curve = _curve([[0.0, 0.34], [0.35, 0.80], [1.0, 1.45]])
	m.color_ramp = _life([[0.0, 0.75], [0.12, 1.0], [0.5, 0.86], [1.0, 0.0]])
	return p


## One shot of dust or snow or crumbs, thrown outwards from the ground.
static func dust(count := 8, tone := Color("d9c3a0"), size := 0.30, throw := 0.9) -> GPUParticles3D:
	var p := _base(count, 0.75, _quad(size, tone))
	p.one_shot = true
	p.explosiveness = 0.92
	var m: ParticleProcessMaterial = p.process_material
	m.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	m.emission_sphere_radius = 0.12
	m.direction = Vector3(0, 1, 0)
	m.spread = 82.0
	m.initial_velocity_min = 0.5 * throw
	m.initial_velocity_max = 1.2 * throw
	m.damping_min = 1.6
	m.damping_max = 2.4
	m.gravity = Vector3(0, 0.15, 0)
	m.scale_min = 0.6
	m.scale_max = 1.2
	m.scale_curve = _curve([[0.0, 0.45], [0.3, 1.0], [1.0, 1.1]])
	m.color_ramp = _life([[0.0, 1.0], [0.35, 0.9], [1.0, 0.0]])
	p.finished.connect(p.queue_free)
	return p


## Rises from tea and soup.
static func steam(size := 0.10) -> GPUParticles3D:
	var p := _base(5, 2.2, _quad(size, Color("ffffff"), 0.6))
	var m: ParticleProcessMaterial = p.process_material
	m.direction = Vector3.UP
	m.spread = 14.0
	m.initial_velocity_min = 0.06
	m.initial_velocity_max = 0.11
	m.gravity = Vector3.ZERO
	m.scale_min = 0.5
	m.scale_max = 0.9
	m.scale_curve = _curve([[0.0, 0.3], [0.5, 0.8], [1.0, 1.0]])
	m.color_ramp = _life([[0.0, 0.0], [0.2, 0.55], [0.6, 0.45], [1.0, 0.0]])
	return p
