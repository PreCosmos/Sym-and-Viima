class_name Wild
extends Node
## A wild neighbour at home: wanders, eats, sleeps, looks at you, and lets itself
## be fed or petted once it has decided that this was its own idea.

var id := ""
var beast: Node3D                       ## a Critter, or a Swarm for the bees
var critter: Critter
var walker: Walker
var world: World
var home := Vector3.ZERO
var busy := false
var asleep := false
var perch := 0.0                        ## height of the owl's front door
var _wait := 0.0
var _look := 0.0
var _swim := false


static func make(who: String, at: Vector3, w: World) -> Wild:
	var x := Wild.new()
	x.id = who
	x.name = "Wild_" + who
	x.home = Land.on(at)
	x.world = w
	return x


func _ready() -> void:
	if id == "committee":
		beast = Swarm.make(28, 0.85)
		world.add_child(beast)
		beast.global_position = home
		return
	critter = Critter.make(id)
	beast = critter
	world.add_child(critter)
	critter.global_position = home + Vector3(0.8, 0, 0.5)
	critter.global_position.y = Land.floor_at(critter.global_position.x, critter.global_position.z)
	critter.rotation.y = randf() * TAU
	walker = Walker.of(critter, critter.about.walk)
	walker.arrived.connect(func() -> void: _wait = randf_range(1.0, 3.5))
	if id == "who":
		perch = 1.62
		_sit_on_perch()


func _exit_tree() -> void:
	if is_instance_valid(beast):
		beast.queue_free()


func info() -> Dictionary:
	return Game.friends.get(id, {})


func _process(delta: float) -> void:
	if world == null or not world.awake:
		return
	var up := Neighbours.is_awake(id, Game.clock)
	if critter == null:
		beast.visible = up and Game.lid() < 0.9
		return
	if busy:
		return
	if not up:
		if not asleep:
			asleep = true
			walker.halt()
			critter.stop()
			critter.look_at_point(null)
			if id == "who":
				critter.rest_clip = "sleep" if critter.has("sleep") else "idle"
			else:
				walker.go(home + Vector3(0.5, 0, 0.3), null, critter.about.walk)
		elif not walker.is_walking() and critter.rest_clip != "sleep":
			critter.rest_clip = "sleep" if critter.has("sleep") else ("hide" if critter.has("hide") else "idle")
		return
	if asleep:
		asleep = false
		critter.rest_clip = "idle"
		critter.act("happy", 1.0) if critter.has("happy") else critter.stop()
	_wait -= delta
	_look -= delta
	if _look <= 0.0:
		_look = randf_range(0.4, 1.4)
		var d := critter.global_position.distance_to(world.player.global_position)
		critter.look_at_point(world.player.global_position + Vector3.UP * (1.3 if d > 2.0 else 1.5) if d < 7.0 and randf() < 0.8 else null)
	if walker.is_walking():
		_mind_the_water()
		return
	if _wait > 0.0 or critter.is_busy():
		return
	_decide()


## What an animal thinks about, in order.
func _decide() -> void:
	var sym := world.player.global_position
	var away := critter.global_position.distance_to(sym)
	var trust: int = info().get("heart", 1)
	if id == "who":
		_owl()
		return
	if away < 9.0 and trust >= 2 and away > 2.2 and randf() < 0.45 and sym.distance_to(home) < Neighbours.ALL[id].roam + 9.0:
		var near := sym + (critter.global_position - sym).normalized() * 1.5
		if Ways.is_open(near):
			walker.go(near, null, critter.about.walk * 1.25)
			_wait = 2.0
			return
	var dice := randf()
	if dice < 0.38:
		_wait = randf_range(2.0, 5.0)
		var pool := ["eat", "nibble", "sit", "happy", "sing", "salute"].filter(func(c: String) -> bool: return critter.has(c))
		if not pool.is_empty():
			var c: String = pool.pick_random()
			critter.act(c)
			if critter.anim.get_animation(c).loop_mode != Animation.LOOP_NONE:
				get_tree().create_timer(_wait).timeout.connect(critter.stop)
			if c == "sing" and away < 25.0:
				world.sound("frog", critter.global_position)
	elif dice < 0.92:
		_stroll()
	else:
		_wait = randf_range(1.0, 3.0)


func _stroll() -> void:
	var r: float = Neighbours.ALL[id].roam
	for _i in 8:
		var a := randf() * TAU
		var p := home + Vector3(cos(a), 0, sin(a)) * r * sqrt(randf())
		var wet := Land.depth(p.x, p.z)
		if wet > 0.25 and id in ["rumor", "admiral"]:
			walker.go_straight(p, null, critter.about.walk * 0.9)
			return
		if wet <= 0.02 and Ways.is_open(p):
			var hurry := id == "soon" or (id in ["tax", "maybe", "rumor"] and randf() < 0.4)
			walker.go(p, null, critter.about.run * 0.8 if hurry else critter.about.walk)
			return
	_wait = 2.0


func _mind_the_water() -> void:
	var p := critter.global_position
	var wet := Land.depth(p.x, p.z) > 0.22
	if wet != _swim:
		_swim = wet
		critter.swimming = wet
		world.lake.ring(p, 0.8)
	walker.lift = Land.depth(p.x, p.z) - 0.16 * critter.about.back * 2.0 if wet else 0.0
	if wet and randf() < 0.02:
		world.lake.ring(p, 0.4)


func _sit_on_perch() -> void:
	critter.global_position = home + Vector3(0, perch, 0.18)
	critter.flying = false


## The owl leaves its trunk now and then, thinks better of it, and comes back.
func _owl() -> void:
	var up := critter.global_position.y - Land.height(critter.global_position.x, critter.global_position.z) > 1.0
	if randf() < 0.7:
		_wait = randf_range(4.0, 9.0)
		if critter.has("stare"):
			critter.act("stare")
			get_tree().create_timer(_wait * 0.7).timeout.connect(critter.stop)
		return
	var to := home + Vector3(0, perch, 0.18)
	if up:
		var a := randf() * TAU
		to = Land.on(home + Vector3(cos(a), 0, sin(a)) * 3.5)
	busy = true
	critter.flying = true
	var from := critter.global_position
	var yaw := Actor.yaw_to(from, to)
	var t := critter.create_tween()
	t.tween_method(func(k: float) -> void:
		critter.global_position = from.lerp(to, k) + Vector3.UP * sin(k * PI) * 1.3
		critter.rotation.y = lerp_angle(critter.rotation.y, yaw, 0.12), 0.0, 1.0, 1.9)
	t.tween_callback(func() -> void:
		critter.flying = false
		busy = false
		_wait = randf_range(5.0, 12.0))


## Sym offers something. Returns what came of it (see Game.feed).
func offer(item: String) -> String:
	var how: String = Game.feed(id, item)
	if critter and how in ["yes", "taught"]:
		turn_to_sym()
		critter.act("nibble" if critter.has("nibble") else "eat")
	return how


func turn_to_sym() -> void:
	if critter == null:
		return
	busy = true
	walker.halt()
	var yaw := Actor.yaw_to(critter.global_position, world.player.global_position)
	var t := critter.create_tween()
	t.tween_method(func(k: float) -> void: critter.rotation.y = lerp_angle(critter.rotation.y, yaw, k), 0.0, 1.0, 0.5)
	t.tween_interval(2.2)
	t.tween_callback(func() -> void:
		critter.stop()
		busy = false
		_wait = 1.5)
