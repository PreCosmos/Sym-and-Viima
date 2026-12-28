class_name Helper
extends Node
## Sym's hands: what is in reach, what the thing in his hand would do, and the
## knacks he has picked up from his wild neighbours.

const REACH := 1.0
const TOOLS := ["hoe", "watering_can", "sickle", "axe"]

var world: World
var busy := false
var target := Vector2i.ZERO              ## the garden tile in front of him
var _hint := ""
var _told := {}


func at() -> Vector3:
	return world.player.global_position


# --- looking ----------------------------------------------------------------------------

## The nearest thing one could do something with: {do, words} for E and {use, use_words} for the hand.
func find_spot(held: String) -> Dictionary:
	var best := {}
	var least := 99.0
	var p := at()
	var look := Vector3(sin(world.player.actor.rotation.y), 0, cos(world.player.actor.rotation.y))
	var better := func(q: Vector3, reach: float, eager: float) -> float:
		var d := Vector3(q.x - p.x, 0, q.z - p.z)
		var far := d.length()
		if far > reach or absf(q.y - p.y) > 2.2:
			return 99.0
		return far - 0.7 * look.dot(d / maxf(far, 0.05)) - eager
	for id: String in world.villagers:
		var v: Villager = world.villagers[id]
		if v.inside or v.busy:
			continue
		var s: float = better.call(v.actor.global_position, 2.1, 0.9)
		if s < least:
			least = s
			best = _person(id, held)
	for id: String in world.wild:
		var w: Wild = world.wild[id]
		if not w.beast.visible:
			continue
		var s: float = better.call(w.beast.global_position, 2.3 if id != "committee" else 2.0, 0.5)
		if s < least:
			least = s
			best = _animal(id, held)
	for f: Array in fixed():
		var s: float = better.call(f[0], f[1], f[3] if f.size() > 3 else 0.45)
		if s < least:
			var it: Dictionary = (f[2] as Callable).call()
			if not it.is_empty():
				least = s
				best = it
	var g: Dictionary = world.gleanings.nearest(p + look * 0.35, 1.25)
	if not g.is_empty():
		var s: float = better.call(g.at, 1.8, 0.2)
		if s < least:
			least = s
			best = {"words": "Pick up " + Items.some(g.id), "do": gather.bind(g)}
	for t: Vector2i in Game.tiles_around(Garden.tile_at(p + look * 0.6)):
		if Game.is_ripe(t):
			var s: float = better.call(Garden.middle(t), 1.5, 0.1)
			if s < least:
				least = s
				best = {"words": "Harvest", "do": harvest.bind(t)}
	return best


func _person(id: String, held: String) -> Dictionary:
	var name_ := People.called(id)
	var it := {"words": "Talk to " + name_, "do": world.talk_to.bind(id)}
	if Shops.open(id) and Game.heard.get("shop " + id, 0) == Game.day:
		it.words = "Trade with " + name_
	if held != "" and Items.kind(held) in ["crop", "forage", "material", "remedy", "food", "gift"] and Game.can_gift(id):
		it.use_words = "Give %s" % Items.some(held)
		it.use = world.give_to.bind(id, held)
	return it


func _animal(id: String, held: String) -> Dictionary:
	var n: Dictionary = Neighbours.ALL[id]
	var f: Dictionary = Game.friends[id]
	var it := {"words": "Say hello to %s" % n.name, "do": greet_animal.bind(id)}
	if id != "committee" and f.petted != Game.day and not world.wild[id].asleep:
		it.words = "Pet %s" % n.name
	if id == "committee" and f.since < Game.day and int(Game.used.get("honey", 0)) + 3 <= Game.day:
		it.words = "Ask for honey"
	if held in n.likes and f.fed != Game.day and not world.wild[id].asleep:
		it.use_words = "Give %s" % Items.some(held)
		it.use = feed_animal.bind(id, held)
	return it


## Places that are always there. [where, reach, what one can do there, how eagerly (0.45)]
func fixed() -> Array:
	var list := [
		[Village.mark("home/door"), 1.5, func() -> Dictionary: return {"words": "Go to bed" if Game.clock > 18.0 else "Go in", "do": bed}],
		[Village.mark("home/bench"), 1.4, func() -> Dictionary: return {"words": "Use the workbench", "do": world.screens.bench}],
		[Village.mark("healer/table") + Vector3(0.0, 0, 0.0), 1.9, func() -> Dictionary: return {"words": "Brew something", "do": world.screens.brew}],
		[Village.mark("square/board"), 1.6, func() -> Dictionary: return {"words": "Read the board", "do": world.screens.board}],
		[Village.mark("crate_kass"), 1.6, func() -> Dictionary: return {"words": "Open the crate", "do": world.screens.crate}],
		[Village.mark("square/dial"), 1.5, func() -> Dictionary: return {"words": "Look at the sundial", "do": func() -> void: world.tell("the sundial")}],
		[Village.mark("cave_mouth/in"), 1.8, func() -> Dictionary: return {"words": "Go in" if Game.flag("cave_open") else "Look into the cave", "do": world.story.cave_mouth}],
	]
	for id: String in ["kass", "doro"]:
		if Shops.open(id):
			list.append([Village.mark(Shops.ALL[id].at), 1.3, func() -> Dictionary: return {"words": "Trade with " + People.called(id), "do": world.screens.trade.bind(id)}])
	list.append_array(world.story.spots())
	return list


# --- aiming --------------------------------------------------------------------------------

## Every frame: which tile, and what the see-through piece looks like.
func aim(held: String) -> void:
	var p := world.player.ahead(0.95)
	target = Garden.tile_at(p)
	var kind := Items.kind(held)
	if kind == "piece":
		var room: float = Items.ALL[held].room
		world.homes.show_ghost(held, world.player.ahead(0.9 + room))
	else:
		world.homes.hide_ghost()
	if (held in TOOLS or kind == "seed") and Game.GARDEN.has_point(target):
		world._mark_tiles([target], _useful(fitting(held), target))
	else:
		world._mark_tiles([])


## Whatever tool is in his hand, Sym reaches for the one that fits the tile in front of him.
func fitting(held: String) -> String:
	if not held in ["hoe", "sickle", "axe"] or not Game.GARDEN.has_point(target):
		return held
	var want := ""
	match String(Game.debris.get(target, "")):
		"weeds": want = "sickle"
		"branch", "rubble": want = "axe"
		_:
			if not Game.garden.has(target):
				want = "hoe" if Game.in_garden(target) else ""
			elif Game.garden[target].crop != "" and not Game.garden[target].wet and Game.can > 0:
				want = "watering_can"
	return want if want != "" and Game.count(want) > 0 else held


## Would doing it again make sense? Then holding the button down is enough.
func goes_on(held: String) -> bool:
	if held in TOOLS:
		return Game.GARDEN.has_point(target) and _useful(fitting(held), target) and not (fitting(held) == "watering_can" and Game.can <= 0)
	return Items.kind(held) == "seed" and _useful(held, target)


func _useful(held: String, t: Vector2i) -> bool:
	match held:
		"hoe": return Game.in_garden(t) and not Game.garden.has(t) and not Game.debris.has(t)
		"watering_can": return (Game.garden.has(t) and not Game.garden[t].wet) or t == Game.SEED_TILE
		"sickle": return Game.debris.get(t, "") == "weeds"
		"axe": return Game.debris.get(t, "") in ["branch", "rubble"]
	return Items.kind(held) == "seed" and Game.can_sow(t, Items.ALL[held].crop)


func use_words(held: String) -> String:
	if held == "":
		return ""
	held = fitting(held)
	match held:
		"hoe": return "Dig" if _useful("hoe", target) else ""
		"watering_can":
			if _at_water():
				return "Fill the can" if Game.can < Game.CAN_HOLDS else ""
			return "Water" if _useful("watering_can", target) else ""
		"sickle": return "Cut weeds" if Game.debris.get(target, "") == "weeds" else "Cut grass"
		"axe":
			var i := Homes.nearest(world.player.ahead(0.8), 0.9)
			if i >= 0:
				return "Take back the " + Items.called(Game.homes[i].id).to_lower()
			var s := Gleanings.source_near(at(), ["log", "stump", "rock"])
			if not s.is_empty() and not Game.GARDEN.has_point(target):
				return "Chop" if s.kind != "rock" else "Break off a stone"
			return "Break up" if Game.debris.get(target, "") in ["branch", "rubble"] else ""
	match Items.kind(held):
		"seed": return "Sow" if _useful(held, target) else ""
		"piece": return "Put it here"
	if Items.meal(held) > 0 and Game.strength < Game.FULL - 4.0:
		return "Eat (%d)" % Items.meal(held)
	return ""


## A line above the hints: why something will not work, or what a place still needs.
func hint(held: String) -> String:
	if Items.kind(held) == "piece":
		if not world.homes.ghost_ok:
			return world.homes.ghost_why
		return Homes.advice(held, world.player.ahead(0.9 + float(Items.ALL[held].room))) + "   (%s turns it)" % Keys.label("turn_piece")
	if Items.kind(held) == "seed" and Game.garden.has(target) and not Game.season() in Items.CROPS[Items.ALL[held].crop].seasons:
		return "Not in %s." % Calendar.season_name(Game.day).to_lower()
	if held == "watering_can" and Game.can <= 0:
		return "Empty. The lake, the brook and the well are full."
	if Game.GARDEN.has_point(target) and (held in ["hoe", "watering_can"] or Items.kind(held) == "seed"):
		var junk: String = Game.debris.get(target, "")
		if junk == "weeds" and fitting(held) != "sickle":
			return "Weeds. The sickle knows what to do."
		if junk in ["branch", "rubble"] and fitting(held) != "axe":
			return "This needs the axe." if Game.count("axe") > 0 else "Not without an axe."
		if Items.kind(held) == "seed" and not Game.garden.has(target) and target != Game.SEED_TILE:
			return "Dig first."
	return ""


func _at_water() -> bool:
	for d: float in [0.8, 1.6, 2.3]:
		var p := world.player.ahead(d)
		if Land.depth(p.x, p.z) > 0.04:
			return true
	if at().distance_to(Village.mark("old_well/rope")) < 2.2:
		return true
	for s: Array in Land.data.stream:
		if Vector2(s[0] - at().x, s[1] - at().z).length() < 2.6:
			return true
	return false


# --- doing ------------------------------------------------------------------------------------

func use_hand() -> void:
	var held: String = fitting(Game.held())
	if held == "" or busy:
		return
	var t := target
	match held:
		"hoe":
			if not Game.GARDEN.has_point(t):
				return
			_swing("hoe", "hoe", 0.55, 2.0, func() -> void:
				var ok: bool = Game.till(t)
				Sound.play("hoe" if ok else "thud")
				world._puff(Garden.middle(t), 7, Color("8a6448"), 0.22))
		"watering_can": _water(t)
		"sickle": _cut(t)
		"axe": _chop(t)
		_:
			match Items.kind(held):
				"seed": _sow(t, held)
				"piece": _place(held)
				_:
					if Items.meal(held) > 0 and Game.strength < Game.FULL - 4.0:
						_eat(held)


func _swing(clip: String, tool: String, blow: float, cost: float, then: Callable, pace := 1.25) -> void:
	if not Game.spend(cost):
		return
	Sound.play("swing", -8.0)
	world.player.work(clip, tool, blow, then, pace)


func _water(t: Vector2i) -> void:
	if _at_water() and not Game.garden.has(t) and t != Game.SEED_TILE:
		if Game.can >= Game.CAN_HOLDS:
			return
		world.player.work("water", "watering_can", 0.4, func() -> void:
			Game.can = Game.CAN_HOLDS
			Game.bag_changed.emit()
			Sound.play("fill"), 1.3)
		return
	if Game.can <= 0:
		Sound.play("no")
		return
	if not Game.GARDEN.has_point(t):
		return
	_swing("water", "watering_can", 0.42, 1.0, func() -> void:
		Game.can -= 1
		Game.bag_changed.emit()
		Sound.play("water")
		_sprinkle(Garden.middle(t))
		if t == Game.SEED_TILE and Game.flag("seed_planted"):
			Game.set_flag("seed_watered", Game.day)
			Game.count_up("seed_care", 1)
			Soil.tile(t.x, t.y, Soil.WET, 1.0)
		elif Game.water(t):
			world.garden.shiver(t), 1.35)


func _sprinkle(p: Vector3) -> void:
	var d := Puffs.dust(9, Color("a8d8f0"), 0.10, 0.8)
	world.add_child(d)
	d.global_position = p + Vector3.UP * 0.4
	(d.process_material as ParticleProcessMaterial).gravity = Vector3(0, -5, 0)
	d.emitting = true


func _cut(t: Vector2i) -> void:
	var p := world.player.ahead(0.9)
	var reed := Gleanings.source_near(at(), ["reed"], 1.7)
	_swing("sow", "sickle", 0.4, 1.0, func() -> void:
		Sound.play("cut")
		world._puff(p, 6, Color("9ab85a"), 0.14)
		if Game.clear(t, "sickle") != "":
			return
		if not reed.is_empty() and Gleanings.source_ready(reed):
			Gleanings.take_from(reed)
			return
		var c := Land.cover(p.x, p.z)
		if c.g > 0.35 and Game.season() != 1 and not Game.GARDEN.has_point(t):
			var key := "grass:%d,%d" % [floori(p.x / 2.0), floori(p.z / 2.0)]
			if Game.picked.get(key, 0) != Game.day:
				Game.picked[key] = Game.day
				Game.give("hay")
				if randf() < 0.12:
					Game.give("packet"), 1.5)


func _chop(t: Vector2i) -> void:
	var i := Homes.nearest(world.player.ahead(0.8), 0.9)
	if i >= 0:
		var where := world.homes.node_of(i).global_position
		world.player.work("pick", "", 0.5, func() -> void:
			Game.pick_up(i)
			Sound.play("place")
			world._puff(where, 6, Color("d9c3a0"), 0.2))
		return
	var junk: String = Game.debris.get(t, "")
	var s := Gleanings.source_near(at(), ["log", "stump", "rock"]) if not junk in ["branch", "rubble"] else {}
	if junk not in ["branch", "rubble"] and s.is_empty():
		return
	if not s.is_empty() and not Gleanings.source_ready(s):
		world.hud.tell("Nothing loose here yet. Come back in a few days." if s.kind != "rock" else "This one has given enough for now.")
		return
	var stony: bool = junk == "rubble" or s.get("kind", "") == "rock"
	var p: Vector3 = Garden.middle(t) if s.is_empty() else s.at
	if not s.is_empty():
		world.player.face(p)
	_swing("chop", "axe", 0.5, 2.0, func() -> void:
		Sound.play("stone" if stony else "chop")
		world.cam.shake = 0.12
		world._puff(p + Vector3.UP * 0.2, 7, Color("b9b4b8") if stony else Color("d9b080"), 0.16)
		if s.is_empty():
			Game.clear(t, "axe")
		else:
			Gleanings.take_from(s))


func _sow(t: Vector2i, seed_: String) -> void:
	var crop: String = Items.ALL[seed_].crop
	if not Game.can_sow(t, crop):
		Sound.play("no")
		return
	world.player.work("sow", "", 0.35, func() -> void:
		if Game.take(seed_) and Game.sow(t, crop):
			Sound.play("sow"), 1.6)


func _place(id: String) -> void:
	if not world.homes.ghost_ok:
		Sound.play("no")
		return
	var p := world.homes._ghost.position
	var yaw := world.homes.ghost_yaw
	world.player.work("pick", "", 0.45, func() -> void:
		if Game.place(id, p.x, p.z, yaw):
			Sound.play("place")
			world._puff(p, 8, Color("d9c3a0"), 0.24)
			world.story.look_again(), 1.3)


func _eat(id: String) -> void:
	var bite := Items.thing(id)
	for m: MeshInstance3D in bite.find_children("*", "MeshInstance3D", true, false):
		if m.get_aabb().get_longest_axis_size() > 0.3:       # nobody lifts a pumpkin with one hand
			bite.free()
			bite = null
			break
	world.player.actor.hold(bite)
	await world.player.work("eat", "", 0.28, func() -> void:
		if Game.eat(id):
			Sound.play("eat")
			if id == "turnip":
				world.hud.tell("You ate it. You are both ashamed."), 1.15)
	world.player.actor.hold(null)


func gather(g: Dictionary) -> void:
	world.player.face(g.at)
	world.player.work("pick", "", 0.42, func() -> void:
		if world.gleanings.pick(g):
			Sound.play("pick"), 1.6)


func harvest(t: Vector2i) -> void:
	world.player.face(Garden.middle(t))
	world.player.work("pick", "", 0.42, func() -> void:
		var c: String = Game.harvest(t)
		if c != "":
			Sound.play("harvest")
			world._puff(Garden.middle(t), 5, Color("8a6448"), 0.16)
			if c == "turnip" and Game.stats.get("harvested", 0) < 4:
				world.hud.tell("It worked. Unfortunately, it is a turnip."), 1.5)


func bed() -> void:
	var late: bool = Game.clock > 18.0
	await world.tell("bedtime" if late else "at the door")
	match String(Game.flags.get("door", "")):
		"sleep":
			Game.flags.door = ""
			await world.sleep()
		"rest":
			Game.flags.door = ""
			await world.drop_veil(0.5)
			Game.pass_hours(1.0)
			Game.rest(30.0)
			for v: Villager in world.villagers.values():
				v.be_there()
			await world.lift_veil(0.6)


# --- animals -----------------------------------------------------------------------------------

func greet_animal(id: String) -> void:
	var w: Wild = world.wild[id]
	world.player.face(w.beast.global_position)
	if id == "committee" and Game.friends[id].since < Game.day and int(Game.used.get("honey", 0)) + 3 <= Game.day:
		Game.used.honey = Game.day
		Game.give("honey")
		Sound.play("harvest")
		return
	if w.asleep or w.critter == null:
		await world.tell("animal %s" % id if Playbook.has("animal %s" % id) else "a sleeping animal", id)
		return
	if Game.pet(id):
		w.turn_to_sym()
		w.critter.act("pet")
		world.player.work("pet", "", 0.6, func() -> void:
			Sound.play("purr")
			_hearts(w.critter.global_position + Vector3.UP * (float(w.critter.about.back) + 0.4)), 1.0)
	else:
		await world.tell("animal %s" % id, id)


func feed_animal(id: String, item: String) -> void:
	var w: Wild = world.wild[id]
	world.player.face(w.beast.global_position)
	var how := w.offer(item)
	world.player.work("feed", "", 0.6, func() -> void:
		Sound.play("eat")
		_hearts(w.beast.global_position + Vector3.UP * 0.8))
	if how == "taught":
		await get_tree().create_timer(1.6).timeout
		if Playbook.has("knack %s" % id):
			await world.tell("knack %s" % id, id)


func _hearts(p: Vector3) -> void:
	for i in 3:
		var s := Sprite3D.new()
		s.texture = load("res://assets/icons/ui/heart.png")
		s.pixel_size = 0.0028
		s.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		s.shaded = false
		s.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
		world.add_child(s)
		s.global_position = p + Vector3(randf_range(-0.25, 0.25), 0, randf_range(-0.25, 0.25))
		s.scale = Vector3.ONE * 0.2
		var t := s.create_tween().set_parallel()
		t.tween_property(s, "position:y", s.position.y + 0.75, 1.3).set_delay(i * 0.16)
		t.tween_property(s, "scale", Vector3.ONE, 0.25).set_delay(i * 0.16).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		t.chain().tween_property(s, "scale", Vector3.ONE * 0.05, 0.2)
		t.chain().tween_callback(s.queue_free)


# --- knacks --------------------------------------------------------------------------------------

func next_knack() -> void:
	var list: Array = Game.active_knacks()
	if list.is_empty():
		return
	Game.knack = list[(list.find(Game.knack) + 1) % list.size()]
	world.hud.show_knack()
	Sound.play("tick")


func explain_knack(k: String) -> void:
	var n: Dictionary = Neighbours.KNACKS[k]
	world.hud.tell(n.text)
	if not n.get("passive", false):
		world.hud.tell("%s uses it, %s picks another" % [Keys.label("knack"), Keys.label("knack_next")])


func use_knack() -> void:
	var k: String = Game.knack
	if k == "" or busy:
		return
	var cost: float = Neighbours.KNACKS[k].strength
	var p := at()
	var t := Garden.tile_at(world.player.ahead(1.2))
	var nine: Array = Game.tiles_around(t)
	match k:
		"meadow":
			if Game.GARDEN.has_point(Garden.tile_at(p)) or Game.season() == 1:
				world.hud.tell("Not here." if Game.season() != 1 else "The ground is asleep.")
				return
			_do(cost, "float", 0.5, func() -> void:
				Game.meadow(p.x, p.z)
				_grow_patch(p, 3.2))
		"rustle":
			_do(cost, "sow", 0.4, func() -> void:
				var n := 0
				for q: Vector2i in nine:
					if Game.clear(q, "sickle") != "":
						n += 1
				for g: Dictionary in world.gleanings.here.duplicate():
					if g.at.distance_to(p) < 5.5 and world.gleanings.pick(g):
						n += 1
				world._puff(p, 10, Color("d98a3c"), 0.2)
				if n == 0:
					world.hud.tell("Nothing. It was worth a rustle."))
		"cache":
			var g := world.player.ahead(1.4)
			if Game.count("pear") < 1 or Homes.objection("sapling", g) != "":
				world.hud.tell("It takes a pear, and room for a tree.")
				return
			_do(cost, "pick", 0.5, func() -> void:
				Game.take("pear")
				Game.give("sapling", 1, true)
				Game.place("sapling", g.x, g.z, 0.0))
		"dig":
			_do(cost, "hoe", 0.55, func() -> void:
				for q: Vector2i in nine:
					if Game.debris.get(q, "") == "rubble":
						Game.clear(q, "axe")
					Game.till(q)
				world.cam.shake = 0.2
				world._puff(Garden.middle(t), 16, Color("8a6448"), 0.3))
		"rill":
			_do(cost, "water", 0.45, func() -> void:
				for q: Vector2i in nine:
					if Game.water(q):
						world.garden.shiver(q)
					if q == Game.SEED_TILE:
						Game.count_up("seed_care", 1)
					_sprinkle(Garden.middle(q)))
		"nose":
			_do(cost, "think", 0.4, _sniff)
		"rainsong":
			if Story.keeps_dry(Game.day + 1) or not Game.call_rain():
				world.hud.tell("The frog declines. Tomorrow already has plans.")
				return
			_do(cost, "sing", 0.5, func() -> void:
				Sound.play("frog")
				world.hud.tell("It will rain tomorrow. The lake will be dark."))
		"hum":
			if Game.used.get("hum", 0) == Game.day:
				world.hud.tell("The Committee has adjourned until tomorrow.")
				return
			_do(cost, "float", 0.5, func() -> void:
				if Game.hum(t) == 0:
					world.hud.tell("Nothing here needs persuading.")
				else:
					world.burst(Garden.middle(t) + Vector3.UP * 0.5, 40, 1.4))
		"patience": _sit_down()


func _do(cost: float, clip: String, blow: float, then: Callable) -> void:
	if not Game.spend(cost):
		return
	Sound.play("knack")
	world.player.work(clip, "", blow, then, 1.1)


func _grow_patch(p: Vector3, r: float) -> void:
	for i in 10:
		await get_tree().create_timer(0.05).timeout
		Soil.patch(p, r * (i + 1) / 10.0, Soil.MEADOW)


## Something is buried near every sleeping stump, one a day.
func _sniff() -> void:
	var r: RandomNumberGenerator = Game.random_for_today("nose")
	if Game.picked.get("nose", 0) == Game.day:
		world.hud.tell("Your nose has had enough for today.")
		return
	Game.picked["nose"] = Game.day
	var find: String = ["copper", "crystal", "packet", "feather", "bulb", "copper"][r.randi() % 6]
	var a := r.randf() * TAU
	for _i in 20:
		var p := at() + Vector3(cos(a), 0, sin(a)) * r.randf_range(5.0, 9.0)
		a += 0.7
		if Ways.is_open(p) and Land.depth(p.x, p.z) <= 0.0:
			var g := {"id": find, "at": Vector3(p.x, 0, p.z), "key": "nose:%d" % Game.day}
			var m := MeshInstance3D.new()
			m.mesh = Items.mesh(find)
			m.position = Land.on(p)
			world.gleanings.add_child(m)
			g.node = m
			world.gleanings.here.append(g)
			world.gleanings._shine()
			world.point_to(p)
			world.hud.tell("There. Something under the leaves.")
			return


func _sit_down() -> void:
	busy = true
	world.player.free = false
	world.player.actor.act("ground")
	await get_tree().create_timer(1.2).timeout
	await world.drop_veil(0.5)
	Game.pass_hours(1.0)
	Game.rest(22.0)
	await world.lift_veil(0.7)
	world.player.actor.stop()
	world.player.free = true
	busy = false
