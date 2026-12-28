class_name Favours
extends Node3D
## The side quests, as far as one can see them: the places where there is something to
## look at, and what stays in the valley afterwards. The quests are in core/quests.gd.

var world: World
var _signs := {}                         ## quest: [step, node, bubble]
var _kept := {}
var _wait := 0.0


func _process(delta: float) -> void:
	_wait -= delta
	var t := Time.get_ticks_msec() * 0.003
	for id: String in _signs:
		var b: Sprite3D = _signs[id][2]
		b.visible = not world.telling and b.global_position.distance_to(world.player.global_position) < 30.0
		b.offset.y = 14.0 * sin(t + hash(id) % 7)
	if _wait > 0.0:
		return
	_wait = 0.7
	refresh()


func refresh() -> void:
	for id: String in Quests.ALL:
		if Quests.is_done(id):
			_keep(id)
		var s := Quests.next(id)
		var here: bool = s.get("at", "") == "spot" and Quests.stage(id) > 0 and Quests.is_ready(id)
		if _signs.has(id) and (not here or _signs[id][0] != Quests.stage(id)):
			_signs[id][1].queue_free()
			_signs.erase(id)
		if here and not _signs.has(id):
			var node := Node3D.new()
			add_child(node)
			node.global_position = Quests.place(id)
			if s.has("thing"):
				var thing: Node3D = (load("res://assets/models/items/%s.glb" % s.thing) as PackedScene).instantiate()
				node.add_child(thing)
				thing.rotation.y = hash(id) % 6
			var b := Sprite3D.new()
			b.texture = load("res://assets/icons/ui/news.png")
			b.billboard = BaseMaterial3D.BILLBOARD_ENABLED
			b.pixel_size = 0.0021
			b.shaded = false
			b.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
			b.layers = Valley.LAYER_GRASS
			b.position.y = 1.1
			node.add_child(b)
			_signs[id] = [Quests.stage(id), node, b]


## [where, how close, what one can do there], the way the helper wants it.
func spots() -> Array:
	var out := []
	for id: String in _signs:
		out.append([(_signs[id][1] as Node3D).global_position, 2.0, func() -> Dictionary:
			return {"words": Quests.next(id).get("words", "Look"), "do": go_on.bind(id, "")} if Quests.is_ready(id) else {}, 1.4])           # what somebody is waiting for comes before the shop next to it
	return out


## Tells the next bit of a quest and remembers it.
func go_on(id: String, who: String) -> void:
	var n := Quests.stage(id) + 1
	await world.tell(Quests.title_of(id, n), who)
	var brought: Dictionary = Quests.needs(Quests.next(id))
	var over := Quests.move_on(id)
	for k: String in brought:
		world.hud.tell("Handed over: %s" % Items.some(k, brought[k]))
	if over:
		Sound.play("learn", -4.0)
		world.hud.tell("Done: %s" % Quests.ALL[id].title, load("res://assets/icons/ui/heart.png"))
		if Quests.ALL[id].pay > 0:
			world.hud.tell("+%d" % Quests.ALL[id].pay, load("res://assets/icons/ui/coin.png"))
	else:
		if n == 1:
			world.hud.tell("Somebody needs you: %s" % Quests.ALL[id].title, load("res://assets/icons/ui/leaf.png"))
			if not Quests.ALL.has(str(Game.flags.get("led_by", ""))) or Quests.is_done(str(Game.flags.led_by)):
				Game.set_flag("led_by", id)
		else:
			world.hud.tell("The songbook knows what comes next")
	refresh()
	world.story.look_again()


## Some things stay.
func _keep(id: String) -> void:
	if _kept.has(id):
		return
	_kept[id] = true
	for a: Array in Quests.ALL[id].get("after", []):
		var node: Node3D = (load("res://assets/models/%s.glb" % a[0]) as PackedScene).instantiate()
		add_child(node)
		var p := (a[1] as String).split_floats(",")
		node.global_position = Vector3(p[0], maxf(Land.floor_at(p[0], p[1]), -0.06) + float(a[2]), p[1])
		node.rotation.y = deg_to_rad(p[2])
		node.scale = Vector3.ONE * float(a[3])
		if float(a[2]) > 5.0:                        # things in the sky don't keep still
			var t := node.create_tween().set_loops().set_trans(Tween.TRANS_SINE)
			t.tween_property(node, "rotation:z", 0.22, 2.3)
			t.tween_property(node, "rotation:z", -0.18, 2.9)


## Forgets everything it has put down, for another year or another save.
func start_over() -> void:
	for c in get_children():
		c.queue_free()
	_signs.clear()
	_kept.clear()
