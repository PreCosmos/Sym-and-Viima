class_name Gleanings
extends Node3D
## Everything that lies about in the valley and belongs to whoever bends down:
## pears under the pear trees, mushrooms, berries, fallen branches. New every day.

## item: [how many a day by season, near which prop (or a special place), how far from it]
const FINDS := {
	"pear": [[14, 0, 0, 5], "pear", 1.9], "berries": [[22, 9, 8, 22], "bush", 1.0], "mushroom": [[14, 0, 7, 4], "pine", 1.3], "mushrooms": [[8, 0, 3, 3], "birch", 1.2],
	"wood": [[20, 18, 18, 18], "oak", 2.2], "leaves": [[22, 6, 5, 5], "maple", 2.4], "stone": [[16, 12, 14, 14], "rock", 1.2], "acorn": [[14, 5, 4, 4], "oak", 1.8],
	"pinecone": [[10, 9, 6, 6], "pine", 1.7], "reeds": [[10, 8, 10, 10], "reed", 0.9], "posy": [[8, 0, 16, 14], "meadow", 0.0], "bulb": [[0, 12, 3, 0], "birch", 1.5],
	"feather": [[5, 4, 6, 6], "shore", 0.0], "copper": [[2, 2, 2, 2], "cave", 0.0], "packet": [[3, 0, 5, 4], "meadow", 0.0],
}
## [what it gives, how many, days until it has some again]
const SOURCES := {"log": ["wood", 3, 3], "stump": ["wood", 2, 4], "rock": ["stone", 3, 3], "reed": ["reeds", 2, 2]}

var here: Array = []                    ## today's finds: {id, at, key, node}
var _glints: MultiMeshInstance3D
static var _roads: Array = []


func _ready() -> void:
	name = "Gleanings"
	_glints = MultiMeshInstance3D.new()
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var q := QuadMesh.new()
	q.size = Vector2.ONE * 0.34
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/glint.gdshader")
	q.material = m
	mm.mesh = q
	_glints.multimesh = mm
	_glints.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_glints.layers = Valley.LAYER_GRASS
	add_child(_glints)


static func road_distance(x: float, z: float) -> float:
	if _roads.is_empty():
		for k: String in Land.data.paths:
			for p: Array in Land.data.paths[k]:
				_roads.append(Vector2(p[0], p[1]))
	var best := INF
	for r: Vector2 in _roads:
		best = minf(best, r.distance_squared_to(Vector2(x, z)))
	return sqrt(best)


## Where today's things lie. The same day of the same year always looks the same.
static func plan(day: int, seed_: int) -> Array:
	var out := []
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed_, day, "gleanings"])
	var season := Calendar.season(day)
	for id: String in FINDS:
		var f: Array = FINDS[id]
		var want: int = f[0][season]
		var tries := want * 14
		while want > 0 and tries > 0:
			tries -= 1
			var p := Vector2.ZERO
			match f[1] as String:
				"meadow":
					p = Vector2(r.randf_range(-50, 108), r.randf_range(-46, 56))
					var c := Land.cover(p.x, p.y)
					if c.a < 0.25 or c.b > 0.3:
						continue
				"shore":
					var a := r.randf() * TAU
					p = Vector2(Lake.MIDDLE.x + cos(a) * 38.0, Lake.MIDDLE.z + sin(a) * 26.0)
				"cave":
					p = Vector2(39.6, -54.0) + Vector2(r.randf_range(-4, 4), r.randf_range(-1, 3))
				_:
					var list: Array = Land.data.props[f[1]]
					var q: Array = list[r.randi() % list.size()]
					var a := r.randf() * TAU
					p = Vector2(q[0] + cos(a) * f[2] * r.randf_range(0.7, 1.2), q[2] + sin(a) * f[2] * r.randf_range(0.7, 1.2))
			var garden: Array = Land.data.garden
			if p.x > garden[0] - 1.0 and p.x < garden[1] + 1.0 and p.y > garden[2] - 1.0 and p.y < garden[3] + 1.0:
				continue
			if f[1] != "pear" and f[1] != "cave" and road_distance(p.x, p.y) > 16.0:
				continue
			var at := Vector3(p.x, 0, p.y)
			if not Ways.is_open(at) or Land.cover(p.x, p.y).r > 0.5 or Land.depth(p.x, p.y) > 0.0:
				continue
			if out.any(func(o: Dictionary) -> bool: return o.at.distance_squared_to(at) < 1.2):
				continue
			want -= 1
			out.append({"id": id, "at": at, "key": "%s:%d" % [id, out.size()]})
	return out


func scatter() -> void:
	for f: Dictionary in here:
		if f.get("node"):
			f.node.queue_free()
	here = plan(Game.day, Game.seed).filter(func(f: Dictionary) -> bool: return Game.picked.get(f.key, 0) != Game.day)
	for f: Dictionary in here:
		var m := MeshInstance3D.new()
		m.mesh = Items.mesh(f.id)
		var at: Vector3 = f.at
		m.position = Vector3(at.x, Land.height(at.x, at.z), at.z)
		var tilt := Basis(Quaternion(Vector3.UP, Land.normal(at.x, at.z)))
		m.basis = tilt * Basis(Vector3.UP, hash(f.key) % 628 * 0.01).scaled(Vector3.ONE * (1.25 if f.id in ["berries", "acorn", "mushroom", "mushrooms", "posy", "bulb", "feather"] else 1.05))
		var low := m.mesh.get_aabb().position.y * m.basis.get_scale().y
		m.position.y -= low + 0.01                      # models have their origin where a hand would be
		m.layers = Valley.LAYER_GRASS
		m.visibility_range_end = 46.0
		add_child(m)
		f.node = m
	_shine()


func _shine() -> void:
	_glints.multimesh.instance_count = here.size()
	for i in here.size():
		_glints.multimesh.set_instance_transform(i, Transform3D(Basis(), here[i].node.position + Vector3.UP * 0.22))


func nearest(p: Vector3, reach: float) -> Dictionary:
	var best := {}
	var least := reach * reach
	for f: Dictionary in here:
		var d := Vector2(f.at.x - p.x, f.at.z - p.z).length_squared()
		if d < least:
			least = d
			best = f
	return best


func pick(f: Dictionary) -> bool:
	if not Game.give(f.id):
		return false
	Game.picked[f.key] = Game.day
	Game.count_up("gathered", 1)
	here.erase(f)
	var n: Node3D = f.node
	var t := n.create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	t.tween_property(n, "scale", Vector3.ONE * 0.01, 0.18)
	t.tween_callback(n.queue_free)
	_shine()
	return true


## Logs, stumps, boulders and reeds that a tool can take something from.
static func source_near(p: Vector3, kinds: Array, reach := 1.5) -> Dictionary:
	var best := {}
	var least := reach
	for kind: String in kinds:
		var list: Array = Land.data.props[kind]
		for i in list.size():
			var q: Array = list[i]
			var d := Vector2(q[0] - p.x, q[2] - p.z).length() - float(q[4]) * (0.55 if kind == "rock" else 0.3)
			if d < least:
				least = d
				best = {"kind": kind, "i": i, "at": Vector3(q[0], q[1], q[2]), "key": "%s#%d" % [kind, i]}
	return best


static func source_ready(s: Dictionary) -> bool:
	return Game.picked.get(s.key, -99) + SOURCES[s.kind][2] <= Game.day


static func take_from(s: Dictionary) -> bool:
	var g: Array = SOURCES[s.kind]
	if not Game.give(g[0], g[1]):
		return false
	Game.picked[s.key] = Game.day
	return true
