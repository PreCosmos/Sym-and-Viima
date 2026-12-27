class_name Homes
extends Node3D
## The pieces Sym puts down for wild neighbours (and for himself). Shows them,
## makes them solid, and holds the see-through one that has not been put down yet.

const TREE_AFTER := 14                  ## days until a sapling is a tree

var ghost_ok := false
var ghost_why := ""
var ghost_yaw := 0.0
var _nodes: Array[Node3D] = []
var _ghost: Node3D
var _ghost_id := ""
var _ghost_mat: ShaderMaterial
var _lamps: Array[OmniLight3D] = []


func _ready() -> void:
	name = "Homes"
	_ghost_mat = ShaderMaterial.new()
	_ghost_mat.shader = load("res://shaders/ghost.gdshader")
	Game.homes_changed.connect(refresh)


func refresh() -> void:
	for n in _nodes:
		n.queue_free()
	_nodes.clear()
	_lamps.clear()
	for h: Dictionary in Game.homes:
		var node := Node3D.new()
		add_child(node)
		_nodes.append(node)
		node.position = Vector3(h.x, Land.height(h.x, h.z), h.z)
		node.rotation.y = h.yaw
		var grown: bool = h.id == "sapling" and Game.day - int(h.day) >= TREE_AFTER
		if grown:
			var tree := MeshInstance3D.new()
			var scene: Node = (load("res://assets/models/nature/pear_a.glb") as PackedScene).instantiate()
			tree.mesh = (scene.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
			scene.free()
			tree.scale = Vector3.ONE * clampf(0.45 + 0.02 * (Game.day - int(h.day)), 0.45, 0.8)
			node.add_child(tree)
		else:
			node.add_child(Items.thing(h.id))
		var i: Dictionary = Items.ALL[h.id]
		if h.id in ["clover", "flower_patch", "tall_grass"]:
			Soil.patch(node.position, 1.3, Soil.MEADOW)
		elif i.room >= 0.5:
			Soil.patch(node.position, i.room * 0.9, Soil.CLEARED)
		if not i.get("flat", false) and i.room >= 0.3 and h.id != "tall_grass" and h.id != "leaf_pile":
			var body := StaticBody3D.new()
			var shape := CylinderShape3D.new()
			shape.radius = i.room * (0.62 if not grown else 0.4)
			shape.height = 1.4
			var col := CollisionShape3D.new()
			col.shape = shape
			col.position.y = 0.6
			body.add_child(col)
			node.add_child(body)
		if h.id == "garden_lantern":
			var l := OmniLight3D.new()
			l.light_color = Village.LAMP
			l.omni_range = 5.5
			l.light_specular = 0.0
			l.position.y = 0.95
			node.add_child(l)
			_lamps.append(l)


func node_of(i: int) -> Node3D:
	return _nodes[i] if i >= 0 and i < _nodes.size() else null


func light_lamps(on: float) -> void:
	for l in _lamps:
		l.light_energy = on * 1.1
		l.visible = on > 0.02


static func nearest(p: Vector3, reach: float) -> int:
	var best := -1
	var least := reach
	for i in Game.homes.size():
		var h: Dictionary = Game.homes[i]
		var d := Vector2(h.x - p.x, h.z - p.z).length() - float(Items.ALL[h.id].room) * 0.6
		if d < least:
			least = d
			best = i
	return best


## Why this cannot stand here, or "".
static func objection(id: String, p: Vector3) -> String:
	var room: float = Items.ALL[id].room
	var wet_feet := id in ["river_slide", "river_stones", "duck_house"]
	if Land.depth(p.x, p.z) > (0.35 if wet_feet else 0.0):
		return "Too wet."
	if not Land.inside(p.x, p.z, 10.0):
		return "Too far out."
	if Land.cover(p.x, p.z).r > 0.45 and id != "path_stones" and id != "garden_lantern":
		return "People walk here."
	if Land.normal(p.x, p.z).y < 0.80:
		return "Too steep. It would leave."
	if not Ways.is_open(p) and not wet_feet:
		return "Something is in the way."
	var t := Garden.tile_at(p)
	if Game.garden.has(t) or Game.debris.has(t) or t == Game.SEED_TILE:
		return "This is a garden bed."
	for h: Dictionary in Game.homes:
		if Vector2(h.x - p.x, h.z - p.z).length() < (float(Items.ALL[h.id].room) + room) * 0.62:
			return "Too close together."
	return ""


func show_ghost(id: String, p: Vector3) -> void:
	if id != _ghost_id:
		hide_ghost()
		_ghost_id = id
		_ghost = Items.thing(id)
		for m: MeshInstance3D in _ghost.find_children("*", "MeshInstance3D", true, false):
			m.material_override = _ghost_mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			m.layers = Valley.LAYER_GRASS
		add_child(_ghost)
	ghost_why = objection(id, p)
	ghost_ok = ghost_why == ""
	_ghost.position = Vector3(p.x, Land.height(p.x, p.z), p.z)
	_ghost.rotation.y = ghost_yaw
	_ghost_mat.set_shader_parameter("tone", Color("ffd27a") if ghost_ok else Color("ff6a4d"))


func hide_ghost() -> void:
	if _ghost:
		_ghost.queue_free()
		_ghost = null
		_ghost_id = ""
	ghost_ok = false


## Tells which neighbour these pieces are for and what is still missing, in one line.
static func advice(id: String, p: Vector3) -> String:
	for a: String in Neighbours.ALL:
		var n: Dictionary = Neighbours.ALL[a]
		if Game.friends.has(a) or not n.pieces.has(id) or Game.life() < n.life:
			continue
		var bad := Neighbours.complaint(a, p.x, p.z)
		if bad != "":
			return bad
		var missing := []
		for k: String in n.pieces:
			var have := 1 if k == id else 0
			for h: Dictionary in Game.homes:
				if h.id == k and Vector2(h.x - p.x, h.z - p.z).length() < Neighbours.NEAR:
					have += 1
			if have < n.pieces[k]:
				missing.append(Items.some(k, n.pieces[k] - have))
		return "Somebody would live here." if missing.is_empty() else "It still wants %s." % Items.together(missing)
	return ""
