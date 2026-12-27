class_name Garden
extends Node3D
## The garden one can see: weeds and stones, furrows, wet earth, and everything
## that grows. The rules are in game.gd; this only keeps the picture true.

const STAGES := ["mound", "sprout", "s1", "s2", "s3"]

var _plants := {}                       # tile -> MeshInstance3D
var _junk := {}
var _seed: Node3D
var _seed_stage := ""


func _ready() -> void:
	name = "Garden"
	Game.garden_changed.connect(refresh)


static func middle(t: Vector2i) -> Vector3:
	return Vector3(t.x + 0.5, Land.height(t.x + 0.5, t.y + 0.5), t.y + 0.5)


static func tile_at(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x), floori(p.z))


## Draws everything again, after loading or overnight.
func refresh_all() -> void:
	for x in range(Game.GARDEN.position.x, Game.GARDEN.end.x):
		for z in range(Game.GARDEN.position.y, Game.GARDEN.end.y):
			refresh(Vector2i(x, z))
	show_seed()


func refresh(t: Vector2i) -> void:
	var junk: String = Game.debris.get(t, "")
	_show(_junk, t, junk, "item" if junk != "" else "", junk)
	var g: Dictionary = Game.garden.get(t, {})
	var stage: String = Game.stage(t) if not g.is_empty() else ""
	var crop: String = g.get("crop", "")
	_show(_plants, t, "" if stage == "" else ("sprout" if stage == "sprout" else crop), "item" if stage == "sprout" else stage, crop + stage)
	Soil.tile(t.x, t.y, Soil.TILLED, 1.0 if not g.is_empty() else 0.0)
	Soil.tile(t.x, t.y, Soil.WET, 1.0 if g.get("wet", false) else 0.0)


func _show(list: Dictionary, t: Vector2i, id: String, stage: String, key: String) -> void:
	var node: MeshInstance3D = list.get(t)
	if id == "":
		if node:
			node.queue_free()
			list.erase(t)
		return
	if node == null:
		node = MeshInstance3D.new()
		var luck := hash([t, Game.seed])
		node.position = middle(t) + Vector3(luck % 7 - 3, 0, luck / 7 % 7 - 3) * 0.02
		node.rotation.y = luck % 628 * 0.01
		node.layers = Valley.LAYER_GRASS
		node.visibility_range_end = 95.0
		add_child(node)
		list[t] = node
	elif node.get_meta("key", "") == key:
		return
	node.set_meta("key", key)
	node.mesh = Items.mesh(id, stage)


func plant_node(t: Vector2i) -> Node3D:
	return _plants.get(t)


## The seed nobody labelled. It takes its time.
static func seed_stage(day: int, planted: bool, bloomed: bool) -> String:
	if not planted:
		return ""
	if bloomed:
		return "s3"
	if day >= 54:
		return "s2"
	if day >= 50:
		return "s1"
	if day >= 47:
		return "seedling"
	return "sprout" if day >= 45 else "mound"


func show_seed() -> void:
	Soil.patch(middle(Game.SEED_TILE), 1.0, Soil.CLEARED)            # her corner stays free of grass, planted or not
	var s := seed_stage(Game.day, Game.flag("seed_planted"), Game.flag("sunflower_bloomed"))
	if Game.flag("sunflower_cut"):
		s = "mound"
	if s == _seed_stage:
		return
	_seed_stage = s
	if _seed:
		_seed.queue_free()
		_seed = null
	if s == "":
		return
	_seed = (load("res://assets/models/items/%s.glb" % (s if s in ["mound", "sprout", "seedling"] else "sunflower_plant")) as PackedScene).instantiate()
	for m: MeshInstance3D in _seed.find_children("*", "MeshInstance3D", true, false):
		m.visible = s in ["mound", "sprout", "seedling"] or String(m.name) == s
	add_child(_seed)
	_seed.position = middle(Game.SEED_TILE)
	_seed.rotation.y = deg_to_rad(90.0)                 # it faces east, always


## A small nudge, for watering and picking.
func shiver(t: Vector2i) -> void:
	var n: Node3D = _plants.get(t)
	if n:
		var tw := n.create_tween().set_trans(Tween.TRANS_SINE)
		tw.tween_property(n, "scale", Vector3(1.10, 0.88, 1.10), 0.08)
		tw.tween_property(n, "scale", Vector3(0.95, 1.08, 0.95), 0.12)
		tw.tween_property(n, "scale", Vector3.ONE, 0.16)
