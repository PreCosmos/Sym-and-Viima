class_name Sunflowers
extends Node3D
## All the way round the Lake of Leth, in every season, which is quite wrong of them.
## They don't look at the sky. They look at the middle of the water.
##
## Eleven hundred of them, in drifts: light ones far away, the good ones where somebody
## stands next to them. And in the reeds, the little mirrors that people leave there.

const FIELD := "res://assets/models/items/sunflower_field.glb"
const PLANT := "res://assets/models/items/sunflower_plant.glb"
const GIFTS := "res://assets/models/items/little_mirrors.glb"
const PARTS := 10                          ## round the lake, so that the camera can leave most of them out
const ROOM := 2.1                          ## metres to each side of where the two stand
const HERE := Vector3(-12.8, 0, 5.6)       ## and that is where

var _glass: Array[MeshInstance3D] = []     ## the little mirrors, which take turns
var _time := 0.0


func _ready() -> void:
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 56
	var drift := FastNoiseLite.new()
	drift.seed = 9
	drift.frequency = 0.075
	var far := {}                          # [part, kind] -> transforms
	var near: Array[Transform3D] = []
	var around := 0.0
	while around < TAU:
		var d := Vector2(cos(around), sin(around))
		var r := 9.0
		while r < 60.0 and Land.depth(Lake.MIDDLE.x + d.x * r, Lake.MIDDLE.z + d.y * r) > 0.0:
			r += 0.25
		around += 0.22 / r
		var shore := Vector3(Lake.MIDDLE.x + d.x * r, 0, Lake.MIDDLE.z + d.y * r)
		var gifts_here := shore.distance_to(Vector3(-21.0, 0, 8.6)) < 1.3
		var many := smoothstep(-0.30, 0.28, drift.get_noise_2d(shore.x, shore.z))
		for i in 3:
			if rnd.randf() > many * 0.84 + 0.10:
				continue
			var out := 0.5 + pow(rnd.randf(), 1.5) * 5.2
			var p := shore + Vector3(d.x, 0, d.y) * out + Vector3(rnd.randf_range(-0.2, 0.2), 0, rnd.randf_range(-0.2, 0.2))
			if gifts_here and out < 1.4 or not _room_for_one(p):
				continue
			var to := Lake.MIDDLE - p
			var b := Basis(Vector3.UP, atan2(to.x, to.z) + rnd.randf_range(-0.42, 0.42)).rotated(Vector3.RIGHT, rnd.randf_range(-0.05, 0.05))
			var t := Transform3D(b.scaled(Vector3.ONE * rnd.randf_range(0.72, 1.12)), Land.on(p) - Vector3.UP * 0.02)
			if p.distance_to(HERE) < 8.5:
				near.append(t)
			else:
				var key := [int(around / TAU * PARTS), rnd.randi() % 3]
				if not far.has(key):
					far[key] = []
				far[key].append(t)
	var light := _meshes(FIELD)
	for key: Array in far:
		_plant(light[key[1]], far[key], false)
	_plant(_meshes(PLANT)[2], near, true)
	_mirrors(rnd)


func _room_for_one(p: Vector3) -> bool:
	if Land.depth(p.x, p.z) > 0.0 or not Land.inside(p.x, p.z):
		return false
	if absf(p.x - HERE.x) < ROOM + maxf(0.0, p.z - HERE.z) * 0.36 and p.z > 0.0:      # one has to be able to see them
		return false
	return Land.cover(p.x, p.z).r < 0.25


func _meshes(path: String) -> Array[Mesh]:
	var n := (load(path) as PackedScene).instantiate()
	var out: Array[Mesh] = []
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		out.append(m.mesh)
	n.free()
	return out


func _plant(mesh: Mesh, where: Array, good: bool) -> void:
	if where.is_empty():
		return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = where.size()
	for i in where.size():
		mm.set_instance_transform(i, where[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh = mm
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if good else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(node)


## A few in one place, where the camera goes, and one here and one there.
func _mirrors(rnd: RandomNumberGenerator) -> void:
	var gifts := (load(GIFTS) as PackedScene).instantiate()
	var kinds := gifts.find_children("*", "MeshInstance3D", true, false)
	var spots: Array[Vector3] = [Vector3(-21.35, 0, 8.85), Vector3(-20.62, 0, 8.72), Vector3(-21.75, 0, 9.25), Vector3(-20.95, 0, 8.62), Vector3(-20.25, 0, 8.95), Vector3(-21.05, 0, 9.35)]
	for i in 14:
		var a := rnd.randf() * TAU
		var r := 9.0
		while r < 60.0 and Land.depth(Lake.MIDDLE.x + cos(a) * r, Lake.MIDDLE.z + sin(a) * r) > 0.0:
			r += 0.25
		spots.append(Vector3(Lake.MIDDLE.x + cos(a) * (r + 0.6), 0, Lake.MIDDLE.z + sin(a) * (r + 0.6)))
	for i in spots.size():
		var m := (kinds[i % kinds.size()] as MeshInstance3D).duplicate() as MeshInstance3D
		add_child(m)
		m.position = Land.on(spots[i])
		var to := Lake.MIDDLE - spots[i]
		m.rotation.y = atan2(to.x, to.z) + rnd.randf_range(-0.5, 0.5)
		_glass.append(m)
	gifts.free()


## Now one of them catches the light, and now another one.
func _process(delta: float) -> void:
	_time += delta
	for i in _glass.size():
		var t := fposmod(_time * 0.21 + i * 0.381966, 1.0)
		_glass[i].set_instance_shader_parameter("awake", smoothstep(0.0, 0.035, t) * smoothstep(0.17, 0.05, t))


func count() -> int:
	var n := 0
	for c in get_children():
		if c is MultiMeshInstance3D:
			n += c.multimesh.instance_count
	return n
