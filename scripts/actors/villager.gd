class_name Villager
extends Node
## Lives one person's day: where they should be at this hour (people.gd), how they
## walk there, what they do once they have arrived, and whom they look at.

const SEAT := 0.44                       ## how high the seats in the valley are

var id := ""
var actor: Actor
var walker: Walker
var world: World
var busy := false                       ## in a conversation or on a stage
var inside := false
var line: Array = []
var _wait := 0.0
var _glance := 0.0
var _watching: Actor
var _news := false
var _bubble: Sprite3D
var _news_wait := 0.0


static func make(who: String, w: World) -> Villager:
	var v := Villager.new()
	v.id = who
	v.name = who.capitalize()
	v.world = w
	return v


func _ready() -> void:
	actor = Actor.make(People.looks(id))
	world.add_child(actor)
	walker = Walker.of(actor, maxf(actor.walk_pace, 0.7) * actor.size)
	walker.arrived.connect(_arrived)
	_bubble = Sprite3D.new()
	_bubble.texture = load("res://assets/icons/ui/news.png")
	_bubble.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_bubble.pixel_size = 0.0021
	_bubble.shaded = false
	_bubble.double_sided = true
	_bubble.alpha_cut = SpriteBase3D.ALPHA_CUT_DISCARD
	_bubble.layers = Valley.LAYER_GRASS
	_bubble.visible = false
	actor.add_child(_bubble)


## [where, facing] for a line of the timetable.
func spot(place: String, clip := "") -> Array:
	if place == "newest":
		var best := -1
		for a: String in Game.friends:
			if Game.friends[a].since > best:
				best = Game.friends[a].since
				place = "%f,%f,0" % [Game.friends[a].x + 1.6, Game.friends[a].z + 0.6]
		if best < 0:
			place = "84.5,11.8,250"
	if "," in place:
		var b := place.split_floats(",")
		return [Land.on(Vector3(b[0], 0, b[1])), deg_to_rad(b[2]) if b.size() > 2 else 0.0]
	var p := Village.mark(place)
	var y := Village.yaw(place)
	if clip in ["sit", "knit", "carve", "weave"] and p.y - Land.height(p.x, p.z) > 0.25:
		p.y -= SEAT
	elif p.y - Land.height(p.x, p.z) < 0.25:
		p.y = maxf(p.y, Land.height(p.x, p.z))
	return [p, y]


func has_nothing_to_say() -> void:
	_news = false
	_bubble.visible = false


## Puts them where they belong right now, without walking. For mornings and loading.
func be_there() -> void:
	actor.asleep = false
	line = People.now(id, Game.clock, Game.is_wet())
	walker.halt()
	busy = false
	var s := spot(line[1], line[2])
	actor.global_position = s[0]
	actor.rotation.y = s[1]
	inside = line[2] == "in"
	actor.presence = 0.0 if inside else 1.0
	if not inside:
		_begin()
	actor.settle.call_deferred()


func _begin() -> void:
	actor.stop()
	actor.rest_clip = line[2]
	actor.hold(Items_or_tool(line[3]) if line.size() > 3 else null)
	actor.feel("calm")


static func Items_or_tool(id_: String) -> Node3D:
	return (load("res://assets/models/items/%s.glb" % id_) as PackedScene).instantiate()


func _process(delta: float) -> void:
	if world == null or not world.awake:
		return
	_wait -= delta
	if _wait <= 0.0 and not busy:
		_wait = 0.6
		var now := People.now(id, Game.clock, Game.is_wet())
		if now != line:
			line = now
			_set_out()
	_look_about(delta)
	_tell_news(delta)
	actor.asleep = not busy and not world.telling and (inside and actor.presence < 0.01 or world.cam.global_position.distance_to(actor.global_position) > 62.0)


func _set_out() -> void:
	actor.stop()
	actor.rest_clip = "idle"
	actor.hold(null)
	var s := spot(line[1], line[2])
	if inside:
		if line[2] == "in":
			return
		var door := spot(People.ALL[id].home + "/door")
		actor.global_position = door[0]
		actor.rotation.y = door[1]
		inside = false
		_fade(1.0)
	else:
		actor.global_position = Land.on(actor.global_position)
	walker.go(s[0], s[1] + (PI if line[2] == "in" else 0.0))
	walker.end_y = s[0].y


func _arrived() -> void:
	if busy or line.is_empty():
		return
	if line[2] == "in":
		inside = true
		_fade(0.0)
	else:
		var s := spot(line[1], line[2])
		var t := actor.create_tween().set_parallel()
		t.tween_property(actor, "global_position", s[0], 0.25)
		_begin()


func _fade(to: float) -> void:
	var t := actor.create_tween()
	t.tween_property(actor, "presence", to, 0.55)


func _look_about(delta: float) -> void:
	if busy or inside:
		_watching = null
		_glance = 0.0
		return
	_glance -= delta
	if _glance > 0.0:
		# Decide whom to watch occasionally, then follow that person's eyes all the way.
		if is_instance_valid(_watching) and _watching.visible:
			actor.look_at_point(_watching.head() + Vector3.UP * 0.07)
		return
	_glance = randf_range(0.3, 0.9)
	_watching = null
	var me := actor.global_position
	var sym := world.player.global_position
	var d := me.distance_to(sym)
	if d < 4.2 and (randf() < 0.75 or actor.gaze.target != null and randf() < 0.8):
		_watching = world.player.actor
		actor.look_at_point(_watching.head() + Vector3.UP * 0.07)
		return
	for v: Villager in world.villagers.values():
		if v != self and not v.inside and v.actor.global_position.distance_to(me) < 3.0 and randf() < 0.4:
			_watching = v.actor
			actor.look_at_point(_watching.head() + Vector3.UP * 0.07)
			_glance = randf_range(1.5, 4.0)
			return
	actor.look_at_point(null)


## A small bubble over whoever has something new to say.
func _tell_news(delta: float) -> void:
	_news_wait -= delta
	if _news_wait <= 0.0:
		_news_wait = 1.0
		_news = not inside and not busy and world.has_news(id)
		_bubble.position.y = actor.head().y - actor.global_position.y + 0.52
	var near := actor.global_position.distance_to(world.player.global_position) < 22.0
	_bubble.visible = _news and near and not busy and not inside and not world.telling
	if _bubble.visible:
		_bubble.offset.y = 14.0 * sin(Time.get_ticks_msec() * 0.003 + hash(id) % 7)


## For conversations: stop, turn, and go back to it afterwards.
func attend(p: Vector3) -> void:
	busy = true
	walker.halt()
	if not line.is_empty() and not line[2] in People.HOLDS_STILL and not actor.speed > 0.1:
		_face(p)
	elif actor.speed > 0.1:
		_face(p)
	actor.look_at_point(p + Vector3.UP * 1.45)


func _face(p: Vector3) -> void:
	actor.rest_clip = "idle"
	actor.hold(null)
	var yaw := Actor.yaw_to(actor.global_position, p)
	var t := actor.create_tween()
	t.tween_method(func(k: float) -> void: actor.rotation.y = lerp_angle(actor.rotation.y, yaw, k), 0.0, 1.0, 0.35)


func carry_on() -> void:
	busy = false
	actor.talking = false
	actor.stop()
	actor.feel("calm")
	if line.is_empty() or inside:
		return
	line = []                            # look at the timetable again and walk back if need be
	_wait = 0.4
