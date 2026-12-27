class_name Swarm
extends MultiMeshInstance3D
## The Committee. A few dozen bees who agree about where, roughly, and nothing else.

var spread := 0.8
var around := Vector3(0, 1.0, 0)
var _t := 0.0
var _seed: Array[Vector4] = []


static func make(count := 26, how_wide := 0.8) -> Swarm:
	var s := Swarm.new()
	var scene: Node = (load("res://assets/models/animals/bee.glb") as PackedScene).instantiate()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
	mm.instance_count = count
	scene.free()
	s.multimesh = mm
	s.spread = how_wide
	s.name = "Committee"
	s.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	s.custom_aabb = AABB(Vector3(-3, -1, -3), Vector3(6, 5, 6))
	for i in count:
		s._seed.append(Vector4(randf() * TAU, randf_range(0.5, 1.3), randf_range(0.6, 1.5), randf() * TAU))
	return s


func _where(k: Vector4, t: float) -> Vector3:
	var a := k.x + t * k.z * 1.4
	return around + Vector3(cos(a) * k.y + 0.35 * sin(t * 2.3 * k.z + k.w), 0.55 * sin(t * 1.7 * k.z + k.w * 2.0), sin(a * 0.93) * k.y + 0.35 * cos(t * 1.9 * k.y + k.x)) * spread


func _process(delta: float) -> void:
	_t += delta
	for i in _seed.size():
		var p := _where(_seed[i], _t)
		var d := _where(_seed[i], _t + 0.04) - p
		d.y *= 0.4
		var b := Basis.looking_at(-d.normalized()) if d.length_squared() > 0.000001 else Basis()
		multimesh.set_instance_transform(i, Transform3D(b.scaled(Vector3.ONE * 1.5), p))
