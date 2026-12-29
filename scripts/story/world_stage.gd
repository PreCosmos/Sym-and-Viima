class_name WorldStage
extends Stage
## Stage directions one can see: who stands where, what the camera looks at, and
## what the light on the lake says. The words are explained in docs/WRITING.md.

const EYE := 1.46                        ## where a grown person's eyes are, before their size

var lights_busy := false
var auto := true                         ## the camera cuts between speakers by itself
var eyes := false                        ## we are looking through Vima
var _extra := {}                         # id -> Actor or Critter that exists only for this scene
var _things := {}                        # name -> Node3D
var _staged := false
var _sym_was := Transform3D()
var _pair := ["", ""]
var _side := 1.0
var _last_shot := ""
var _lines_on := 0                       # how long this picture has been standing
var _speaker := ""
var _vima: Actor
var _light_at := World.LIGHT_PLACE
var _sun_moves: Tween                    # [hour 7.2 6s]
var _line_clip := ""
var _moved := {}                         # villagers who have to be put back
var _cast := {}                          # everybody this scene mentions
var _aside := {}                         # villagers who happened to be standing in the picture
var _look_round := 0.0
var wonders: Wonders
var _fill: OmniLight3D                   # so that faces are still faces at night


func _ready() -> void:
	wonders = Wonders.new()
	wonders.world = world
	add_child(wonders)
	_fill = OmniLight3D.new()
	_fill.light_color = Color("c9d4ff")
	_fill.omni_range = 7.0
	_fill.omni_attenuation = 0.8
	_fill.light_cull_mask = Valley.LAYER_BODIES
	_fill.light_specular = 0.0
	_fill.light_energy = 0.0
	_fill.visible = false
	add_child(_fill)


# --- beginnings and ends ---------------------------------------------------------------

func begin(talk: Dictionary, who: String) -> void:
	var goes_on := _staged
	_speaker = ""
	_light_at = World.LIGHT_PLACE
	if goes_on and not talk.body.slice(0, 6).any(func(n: Dictionary) -> bool: return n.t == "do" and n.cmd == "camera"):
		return                                # one conversation led to the next: nobody has moved
	auto = true
	_last_shot = ""
	if not _staged:
		_staged = true
		world.player.staged = true
		world.player.actor.stop()
		world.player.actor.speed = 0.0
		world.player.actor.top_level = true
		world.player.actor.global_position = world.player.global_position
		_sym_was = world.player.actor.global_transform
	var opens_with_camera := false
	for n: Dictionary in talk.body.slice(0, 6):
		if n.t == "do" and n.cmd in ["camera", "place", "fade", "play"]:
			opens_with_camera = true
	if opens_with_camera:
		auto = false
		world.box.bars(true)
		_who_is_in(talk.body)
	elif who != "" and _node(who) != null:
		_pair = ["sym", who]
		if world.villagers.has(who):
			(world.villagers[who] as Villager).attend(world.player.global_position)
		_two("sym", who)
	else:
		_pair = ["", ""]


## Everybody who speaks or is told to do something, down to the last choice.
func _who_is_in(body: Array) -> void:
	for n: Dictionary in body:
		match n.t:
			"say": _cast[n.who] = true
			"do":
				for w: String in String(n.rest).split(" ", false):
					_cast[w] = true
				if n.cmd == "gather":
					_cast["everybody"] = true
			"if":
				_who_is_in(n["then"])
				_who_is_in(n["else"])
			"choose":
				for o: Dictionary in n.options:
					_who_is_in(o.body)


## Every point that a picture could be about, for the lens: faces, and the light on the water.
func in_focus() -> Array[Vector3]:
	var out: Array[Vector3] = [eyes_of(world.player.actor)]
	if world.vima and world.vima.visible and not eyes:
		out.append(eyes_of(world.vima))
	for id: String in _extra:
		var n: Node3D = _extra[id]
		if is_instance_valid(n) and n.is_inside_tree() and n.visible:
			out.append(eyes_of(n))
	for id: String in world.villagers:
		var v: Villager = world.villagers[id]
		if not v.inside and (_cast.has(id) or _moved.has(id) or id in _pair):
			out.append(eyes_of(v.actor))
	if world.lake.shining() > 0.05:
		out.append(world.lake.where())
	return out


## Whoever else was passing by doesn't walk through the picture.
func _process(delta: float) -> void:
	_light_the_faces(delta)
	_look_round -= delta
	if _cast.is_empty() or _look_round > 0.0 or world == null:
		return
	_look_round = 0.2
	var eye := world.cam.global_position
	var sym := world.player.actor.global_position
	for id: String in world.villagers:
		var v: Villager = world.villagers[id]
		if v.inside or _aside.has(id) or _cast.has(id) or _moved.has(id) or _cast.has("everybody"):
			continue
		var p := v.actor.global_position
		if minf(p.distance_to(sym), p.distance_to(eye)) < 7.5:
			_aside[id] = true
			v._fade(0.0)


## A little of the moon, from beside the camera, on people only.
func _light_the_faces(delta: float) -> void:
	if world == null:
		return
	if world.vima and world.vima.is_invi:
		world.vima.lit(world.lake.shining())
	var dark := 0.0
	if _staged and world.cam.mode == Cam.SHOT and not world.cave.inside and not world.daylight.heavenly:
		dark = world.daylight.lamps * (1.0 - world.daylight.overcast * 0.5)
		if world.daylight.is_sun:
			dark *= smoothstep(0.16, 0.0, world.daylight.sun_dir.y)
	_fill.light_energy = move_toward(_fill.light_energy, dark * 0.30, delta * 0.8)
	_fill.visible = _fill.light_energy > 0.005
	if _fill.visible:
		var b := world.cam.global_basis
		_fill.global_position = world.cam.global_position + b.x * 0.9 + b.y * 0.7


func end() -> void:
	wonders.finish()
	world.box.bars(false)
	_cast.clear()
	for id: String in _aside:
		if not world.villagers[id].inside:
			world.villagers[id]._fade(1.0)
	_aside.clear()
	world.box.hide_light()
	for id: String in _extra:
		_extra[id].queue_free()
	_extra.clear()
	for n: String in _things:
		if is_instance_valid(_things[n]):
			_things[n].queue_free()
	_things.clear()
	var a := world.player.actor
	_own_legs(a)
	_own_legs(world.vima)
	a.talking = false
	a.stop()
	a.rest_clip = "idle"
	a.feel("calm")
	a.look_at_point(null)
	a.carrying = ""
	a.hold(null)
	a.hold(null, "Grip_L")
	var yaw := a.rotation.y
	var at := a.global_position
	a.top_level = false
	a.position = Vector3.ZERO
	a.rotation = Vector3(0, yaw, 0)
	world.player.staged = false
	world.player.global_position = at + Vector3.UP * 0.02
	world.player.velocity = Vector3.ZERO
	a.visible = true
	_staged = false
	eyes = false
	for id: String in world.villagers:
		var v: Villager = world.villagers[id]
		if _moved.has(id):
			v.be_there()
		elif v.busy:
			v.carry_on()
	_moved.clear()
	for id: String in world.wild:
		world.wild[id].busy = false
	if _sun_moves:
		_sun_moves.kill()
	world.scene_hour = -1.0
	world.scene_sky = ""
	world.cam.follow(world.player, false)
	world.cam.distance = clampf(world.cam.distance, Cam.NEAREST, Cam.FARTHEST)
	lights_busy = false
	world.interludes.finish()
	if world.veil.color.a > 0.0 and world.awake:
		world.lift_veil(0.8)


# --- who is here --------------------------------------------------------------------------

## The body of anybody named in a direction. Makes one if they are not in the valley.
func _node(id: String) -> Node3D:
	match id:
		"sym": return world.player.actor
		"vima": return world.call_vima()
	if world.villagers.has(id):
		return world.villagers[id].actor
	if _extra.has(id):
		return _extra[id]
	if world.wild.has(id) and world.wild[id].critter:
		world.wild[id].busy = true
		return world.wild[id].critter
	if _things.has(id):
		return _things[id]
	if Neighbours.ALL.has(id):
		var c := Critter.make(id)
		_extra[id] = c
		world.add_child(c)
		return c
	if People.ALL.has(id):
		var unseen: bool = id in ["sava", "nim", "oru", "bel", "hask", "vima"] and not Game.flag("everybody_sees")
		var a := Actor.make(People.looks(id), unseen)
		if id == "nim":
			a.size = 0.98
		_extra[id] = a
		world.add_child(a)
		return a
	return null


func _legs(n: Node3D) -> Walker:
	for c in n.get_children():
		if c is Walker and not c.is_queued_for_deletion():
			return c
	return Walker.of(n, 1.45)


## From now on the keys move him again, and nobody else.
func _own_legs(n: Node3D) -> void:
	for c in n.get_children() if n else []:
		if c is Walker:
			c.halt()
			c.set_process(false)
			c.queue_free()


func _take_over(id: String) -> void:
	if world.villagers.has(id):
		var v: Villager = world.villagers[id]
		v.busy = true
		v.walker.halt()
		if not _moved.has(id):                # hands free, unless the scene says [hold ...]
			v.actor.hold(null)
			v.actor.hold(null, "Grip_L")
			v.actor.rest_clip = "idle"
		_moved[id] = true
		v.inside = false
		v.actor.presence = 1.0


func eyes_of(n: Node3D) -> Vector3:
	if n is Actor:
		return n.head() + Vector3.UP * 0.09 * n.size
	if n is Critter:
		return n.global_position + Vector3.UP * (float(n.about.back) + 0.12)
	return n.global_position + Vector3.UP * 0.4


func _ahead(n: Node3D) -> Vector3:
	return Vector3(sin(n.global_rotation.y), 0, cos(n.global_rotation.y))


# --- places ----------------------------------------------------------------------------------

## Reads a place. Returns [where, which way to face (or null)].
##   lake  shore  light  home/door  12.5,-3  12.5,-3,90  near maya  beside maya  behind maya  maya
##   behind maya 3.5 is that many metres behind her
##   12.5,-3,90,0.01 is x, z, which way they face (in degrees) and how high: for roofs and lakes
##   12.5,-3,90,+1.5 hangs a metre and a half above the ground
func _where(words: String) -> Array:
	var w := words.strip_edges()
	match w:
		"lake": return [Land.on(World.LAKE_PLACE), PI]
		"shore": return [Land.on(World.VIMA_PLACE), PI]
		"light": return [_light_at, null]
		"middle": return [Vector3(-15, 0, -8), null]
		"dawn": return [Vector3(200, 60, -120), null]
		"vima" when eyes: return [Vector3(world.cam.global_position.x, Land.floor_at(world.cam.global_position.x, world.cam.global_position.z), world.cam.global_position.z), null]
	for how: String in ["near ", "beside ", "behind ", "left of ", "right of "]:
		if w.begins_with(how):
			var whom := w.trim_prefix(how).strip_edges().split(" ", false)
			var n := _node(whom[0])
			if n == null:
				return [Vector3.ZERO, null]
			var far := float(whom[1]) if whom.size() > 1 else (1.3 if how == "behind " else 0.85)
			var f := _ahead(n)
			var s := Vector3(-f.z, 0, f.x)
			var p := n.global_position
			match how:
				"near ":
					p = _beside(n)
					return [p, Actor.yaw_to(p, n.global_position)]
				"beside ", "right of ": p += s * far
				"left of ": p -= s * far
				"behind ": p -= f * far
			return [Land.on(p), n.global_rotation.y]
	if "#" in w:                              # lights#hook_3 is a place on something that was [put] there
		var t: Node3D = _things.get(w.get_slice("#", 0))
		if t and t.has_meta("marks") and t.get_meta("marks").has(w.get_slice("#", 1)):
			var m: Array = t.get_meta("marks")[w.get_slice("#", 1)]
			return [t.global_transform * Vector3(m[0], m[1], m[2]), t.rotation.y + deg_to_rad(m[3])]
		push_error("Nothing here has a place called '%s'" % w)
		return [Vector3.ZERO, null]
	if "," in w:
		var b := w.split_floats(",")
		if b.size() > 3 and ",+" in w:
			return [Land.on(Vector3(b[0], 0, b[1])) + Vector3.UP * b[3], deg_to_rad(b[2])]
		if b.size() > 3:                      # x,z,yaw,height: on the water, on a roof
			return [Vector3(b[0], b[3], b[1]), deg_to_rad(b[2])]
		return [Land.on(Vector3(b[0], 0, b[1])), deg_to_rad(b[2]) if b.size() > 2 else null]
	if "/" in w or Village.has_mark(w):
		var p := Village.mark(w)
		if p.y - Land.height(p.x, p.z) > 0.25 and p.y - Land.height(p.x, p.z) < 0.6:
			p.y -= Villager.SEAT
		return [p, Village.yaw(w)]
	var n := _node(w)
	if n:
		return [n.global_position, null]
	push_error("Nobody knows the place '%s'" % w)
	return [Vector3.ZERO, null]


## Where one can stand to talk to somebody: in front of them, or as nearly as the
## furniture allows.
func _beside(n: Node3D, far := 1.4) -> Vector3:
	var q := PhysicsShapeQueryParameters3D.new()
	var body := CapsuleShape3D.new()
	body.radius = 0.24
	body.height = 1.5
	q.shape = body
	q.collision_mask = 1
	var space := world.get_world_3d().direct_space_state
	for k: int in [0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7, 8]:
		var a := n.global_rotation.y + k * PI / 8.0
		var p := Land.on(n.global_position + Vector3(sin(a), 0, cos(a)) * far)
		if absf(p.y - n.global_position.y) > 1.0:
			break
		q.transform = Transform3D(Basis(), p + Vector3.UP * 1.0)
		if space.intersect_shape(q, 1).is_empty() and world.cam.sees(eyes_of(n), p + Vector3.UP * 1.4) and world.cam.sees(n.global_position + Vector3.UP * 0.9, p + Vector3.UP * 0.9):
			return p
	return Land.on(n.global_position + _ahead(n) * far)


func _look_target(w: String) -> Variant:
	if w in ["away", "nobody", "nothing", ""]:
		return null
	if w == "sky":                             # where it opens: see Wonders
		return Vector3(-15, 24, -66)
	if w == "you":                             # whoever is sitting in front of the screen
		return world.cam.global_position
	var n: Node3D = null
	if w == "vima" and eyes:
		return world.cam.global_position
	if not "," in w and not "/" in w and not w in ["lake", "light", "shore", "middle", "dawn"]:
		n = _node(w)
	if n:
		return eyes_of(n)
	var p: Vector3 = _where(w)[0]
	return p + Vector3.UP * (0.0 if w in ["light", "middle"] else 1.2)


# --- the lines ----------------------------------------------------------------------------------

func before_line(node: Dictionary) -> void:
	var who: String = node.who
	_line_clip = ""
	if who == "" or who in ["universe", "someone"]:
		return
	var n := _node(who) if who == "sym" or _extra.has(who) or world.villagers.has(who) or who == "vima" and not eyes else null
	if eyes and n and who != "vima":
		_glance(n)
	if n is Actor:
		if node.mood != "":
			n.feel(node.mood)
		if node.clip != "":
			n.act(node.clip)
			_line_clip = node.clip
		elif not n.is_busy() and n.rest_clip in ["idle", "sit"] and randf() < 0.55:
			n.act("sign" if who == "rhea" else "talk", randf_range(0.9, 1.1))
		n.talking = who != "rhea" and (who != "vima" or Game.flag("vima_seen"))
		if n.talking:
			world.box.syllable.connect(n.speak)
		for other: String in _pair:
			if other != who and other != "":
				var o := _node(other)
				if o:
					var blind: bool = who == "sym" and other == "vima" and not Game.flag("vima_seen")      # he talks to the light
					n.look_at_point(_light_at + Vector3.UP * 0.25 if blind else eyes_of(o))
					if o.has_method("look_at_point"):
						o.look_at_point(eyes_of(n))
	if auto and _pair[0] != "" and who in _pair:
		_lines_on += 1
		if who != _speaker:
			_cut_to(who, node.mood)
		elif _last_shot == "light" and _lines_on > (1 if node.mood in FELT else 2):      # back to his face
			_cut_to(who, node.mood)
		elif _lines_on > 4 and "vima" in _pair:                                          # nobody answers aloud here
			_cut_to(who, node.mood)
	_speaker = who


func _glance(n: Node3D) -> void:
	world.cam.glance(func() -> Vector3:
		if not is_instance_valid(n):
			return world.cam.global_position - world.cam.global_basis.z * 4.0
		var e := eyes_of(n)
		return e + Vector3.DOWN * clampf(e.distance_to(world.cam.global_position) * 0.16, 0.10, 0.75))


func after_line(node: Dictionary) -> void:
	if node.who == "" or node.who in ["universe", "someone"]:
		return
	var n: Node3D = world.player.actor if node.who == "sym" else (world.villagers[node.who].actor if world.villagers.has(node.who) else _extra.get(node.who))
	if node.who == "vima" and world.vima:
		n = world.vima
	if n is Actor:
		n.talking = false
		if world.box.syllable.is_connected(n.speak):
			world.box.syllable.disconnect(n.speak)
		if n._busy in ["talk", "talk2", "talk3", "sign"] or (n._busy == _line_clip and n.is_loop(_line_clip)):
			n.stop()


# --- the camera ------------------------------------------------------------------------------------

const FELT := ["tears", "glad_tears", "shock", "awe", "sad", "joy", "laugh"]

func _cut_to(who: String, mood: String) -> void:
	var other: String = _pair[0] if who == _pair[1] else _pair[1]
	if mood in FELT.slice(0, 5) or ("vima" in _pair and mood in FELT and not _last_shot.begins_with("close")):
		_close(who)
	elif _last_shot == "two" or randf() < (0.8 if not "vima" in _pair else 0.45):
		_over(other, who)
	else:
		_two(_pair[0], _pair[1])


## A picture, but never one from inside a hill or from under the grass.
func _take(from: Vector3, at: Vector3, how_wide: float, seconds: float, drift: Vector3) -> void:
	var floor_ := maxf(Land.height(from.x, from.z), 0.0)
	if at.y > floor_ - 1.5:                          # not down in the cave
		from.y = maxf(from.y, floor_ + 0.5)
	world.cam.shot(from, at, how_wide, seconds, drift)
	_lines_on = 0


## An Invi right in front of the lens is let go of, unless this picture is about them.
func _about(who: Array) -> void:
	for id: String in ["vima"] + _extra.keys():
		var n: Node3D = world.vima if id == "vima" else _extra[id]
		if is_instance_valid(n) and n is Actor and n.is_invi:
			n.thin = who.is_empty() or not id in who


## Is all of somebody in view, from one shoulder to the other?
func _whole(head: Vector3, from: Vector3) -> bool:
	var side := (from - head).cross(Vector3.UP).normalized() * 0.30 + Vector3.DOWN * 0.28
	return world.cam.sees(head, from) and world.cam.sees(head + side, from) and world.cam.sees(head + side * Vector3(-1, 1, -1), from)


func _two(a: String, b: String, seconds := 0.0, extra := 0.0) -> void:
	var p := eyes_of(_node(a))
	var q := eyes_of(_node(b))
	var mid := (p + q) * 0.5
	var along := q - p
	along.y = 0.0
	var side := Vector3(-along.z, 0, along.x).normalized()
	var away := 1.75 + along.length() * 0.75 + extra
	_side = _best_side(mid, side, away, _ahead(_node(a)) + _ahead(_node(b)))
	var from := Vector3.ZERO
	var free := false
	for near: float in [1.0, 0.78]:                                       # until nothing stands in the way
		for k: Array in [[1, 0.0], [1, 0.35], [1, -0.35], [-1, 0.0], [-1, 0.35], [-1, -0.35], [1, 0.75], [1, -0.75], [-1, 0.75], [-1, -0.75]]:
			from = mid + (side * _side * k[0]).rotated(Vector3.UP, k[1]) * away * near + Vector3.UP * 0.12
			if from.y > Land.height(from.x, from.z) + 0.25 and _whole(p, from) and _whole(q, from) and world.cam.sees(mid, from):
				_side *= k[0]
				free = true
				break
		if free:
			break
	if not free:
		_over(a, b, seconds)
		return
	_take(from, mid + Vector3.DOWN * 0.16, 42.0, seconds, side.cross(Vector3.UP) * 0.02)
	_about([a, b])
	_last_shot = "two"


func _over(a: String, b: String, seconds := 0.0) -> void:
	var p := eyes_of(_node(a))
	var q := eyes_of(_node(b))
	var along := q - p
	along.y = 0.0
	var d := along.normalized()
	var side := Vector3(-d.z, 0, d.x)
	if a == _pair[1]:                       # stay on the same side of the two of them
		side = -side
	var down := clampf((p.y - q.y - 0.3) / 0.5, 0.0, 1.0)     # over somebody tall at somebody small: more from the side, or it's all back
	var from := p - d * (0.85 + 0.3 * down) + side * _side * (0.62 + 0.5 * down) + Vector3.UP * (0.16 - 0.4 * down)
	if not world.cam.sees(q, from):
		from = p + side * _side * 0.8 + Vector3.UP * 0.1
	_take(from, q + side * _side * 0.10 + Vector3.DOWN * 0.10, 34.0, seconds, d * 0.012)
	_about([b])
	_last_shot = "over"


func _close(a: String, seconds := 0.0, tight := 1.0) -> void:
	var n := _node(a)
	var p := eyes_of(n)
	var f := _ahead(n)
	if _pair[0] != "" and a in _pair:
		var o := _node(_pair[0] if a == _pair[1] else _pair[1])
		if o and o != n:
			var to := o.global_position - n.global_position
			to.y = 0.0
			if to.normalized().dot(f) > 0.45:            # side by side at the water they look at the water
				f = to.normalized()
	var turned := f.rotated(Vector3.UP, 0.42 * _side * (1.0 if a == _pair[1] else -1.0))
	var from := p + turned * 1.35 * tight + Vector3.UP * 0.02
	if not world.cam.sees(p, from):
		from = p + f * 1.2 * tight
	_take(from, p + Vector3.DOWN * 0.05, 32.0, seconds, -turned * 0.015)
	_about([a])
	_last_shot = "close " + a


## Which side of two people has more room for a camera.
func _best_side(mid: Vector3, side: Vector3, away: float, faces: Vector3) -> float:
	var best := _side
	var room := -9.0
	for s: float in [_side, -_side]:
		var r := world.cam._room(mid, side * s, away) + side.dot(faces) * s * 1.2
		var p := mid + side * s * away
		if p.y < Land.height(p.x, p.z) + 0.3:
			r *= 0.5
		if r > room + 0.4:
			room = r
			best = s
	return best


## [camera two maya sym] [camera over sym maya] [camera close maya] [camera on maya]
## [camera wide maya] [camera behind sym light] [camera at x,y,z x,y,z 40 6] [camera eyes] [camera auto maya]
func _camera(w: PackedStringArray) -> void:
	auto = false
	eyes = false
	if w[0] != "drift":
		_about([w[1]] if w.size() > 1 and w[0] in ["on", "wide"] else (["vima"] + _extra.keys() if w[0] == "at" else []))
	var seconds := 0.0
	if w.size() > 1 and w[-1].ends_with("s") and w[-1].trim_suffix("s").is_valid_float():
		seconds = float(w[-1].trim_suffix("s"))
		w = w.slice(0, -1)
	if seconds == 0.0 and not w[0] in ["pair", "drift", "free"]:
		world.box.cut()
	if w.size() > 1 and w[0] in ["pair", "two", "over", "close", "on", "wide", "behind"] and _node(w[1]) == null:
		push_warning("[camera %s]: %s isn't here" % [" ".join(w), w[1]])
		return
	match w[0]:
		"pair":                                    # the camera cuts between these two, from the next line on
			auto = true
			_pair = [w[1], w[2]]
		"auto":
			auto = true
			_pair = [w[1] if w.size() > 2 else "sym", w[-1]]
			_two(_pair[0], _pair[1], seconds)
		"two":
			_pair = [w[1], w[2]]
			_two(w[1], w[2], seconds, float(w[3]) if w.size() > 3 else 0.0)
		"over": _over(w[1], w[2], seconds)
		"close": _close(w[1], seconds, float(w[2]) if w.size() > 2 else 1.0)
		"on":
			var n := _node(w[1])
			var p := eyes_of(n) + Vector3.DOWN * 0.30
			var f := _ahead(n).rotated(Vector3.UP, float(w[2]) * PI / 180.0 if w.size() > 2 else 0.35)
			_take(p + f * 2.5 + Vector3.UP * 0.25, p, 40.0, seconds, -f * 0.02)
		"wide":
			var n := _node(w[1])
			var p := eyes_of(n)
			var f := _ahead(n).rotated(Vector3.UP, float(w[2]) * PI / 180.0 if w.size() > 2 else 0.6)
			_take(p + f * 6.5 + Vector3.UP * 1.6, p + Vector3.DOWN * 0.3, 44.0, seconds, f.cross(Vector3.UP) * 0.08)
		"behind":
			var n := _node(w[1])
			var to: Vector3 = _look_target(w[2]) if w.size() > 2 else eyes_of(n) + _ahead(n) * 5.0
			var p := eyes_of(n)
			var d := (to - p)
			d.y = 0.0
			d = d.normalized()
			var s := Vector3(-d.z, 0, d.x)
			_take(p - d * 2.7 + s * 0.95 + Vector3.UP * 0.75, p.lerp(to, 0.45), 44.0, seconds, d * 0.03)
		"at":
			var a := w[1].split_floats(",")
			var b := w[2].split_floats(",")
			var from := Vector3(a[0], a[1] + maxf(Land.floor_at(a[0], a[2]), 0.0), a[2])
			var to := Vector3(b[0], b[1] + maxf(Land.floor_at(b[0], b[2]), 0.0), b[2])
			world.cam.shot(from, to, float(w[3]) if w.size() > 3 else 42.0, seconds, Vector3(0.03, 0.0, 0.0))
		"drift":                                   # [camera drift x y z]: the shot keeps moving
			var d := w[1].split_floats(",")
			world.cam._drift = Vector3(d[0], d[1], d[2])
		"eyes":
			eyes = true
			var both := "both" in w                # it isn't Vima who is looking this time
			var spot := " ".join(Array(w.slice(1)).filter(func(q: String) -> bool: return q not in ["both", "low"]))
			var at: Array = _where(spot) if spot != "" else [World.VIMA_PLACE, PI]
			world.cam.look_through(at[0], at[1] if at[1] != null else PI, 0.0, 0.95 if "low" in w else 1.5)
			world.cam.may_walk = false
			world.player.actor.visible = true
			if world.vima:
				world.vima.visible = both
		"free":
			world.cam.follow(world.player, true)


# --- everything else -----------------------------------------------------------------------------------

func _wait(seconds: float) -> void:
	await world.get_tree().create_timer(seconds, false).timeout


func _seen(cmd: String, rest: String, w: PackedStringArray) -> void:
	match cmd:
		"wait":
			if float(w[0]) > 1.4 and not eyes:
				world.box.aside()
			await _wait(float(w[0]))
		"camera": _camera(w)
		"fade":
			world.box.aside()
			var s := float(w[1]) if w.size() > 1 else 0.8
			match w[0]:
				"out": await world.drop_veil(s)
				"white": await world.drop_veil(s, Color(1.0, 0.96, 0.86))
				"in": world.lift_veil(s)
		"place":
			var at := _where(" ".join(w.slice(1)))
			_take_over(w[0])
			var n := _node(w[0])
			_legs(n).halt()
			n.global_position = at[0]
			if at[1] != null:
				n.rotation.y = at[1]
			if n is Actor:
				n.visible = true
				n.stop()
				n.speed = 0.0
				n.settle.call_deferred()
		"walk":
			if not "go" in w:
				world.box.aside()
			await _walk(w)
		"turn": await _turn(w[0], " ".join(w.slice(1)))
		"look":
			var to: Variant = _look_target(" ".join(w.slice(1)))
			if w[0] == "vima" and eyes:
				if to != null:
					world.cam.glance(func() -> Vector3: return to)
				return
			var n := _node(w[0])
			if n and n.has_method("look_at_point"):
				n.look_at_point(to)
		"act":
			var n := _node(w[0])
			n.act(w[1])
			var last := w[-1]
			if last.ends_with("s") and last.trim_suffix("s").is_valid_float():       # [act vima laugh 3s]
				_stop_later(n, w[1], float(last.trim_suffix("s")))
			elif not "go" in w and n.anim.has_animation(w[1]) and n.anim.get_animation(w[1]).loop_mode == Animation.LOOP_NONE:
				await _wait(n.anim.get_animation(w[1]).length * 0.92)
		"pose":
			var n := _node(w[0])
			n.rest_clip = w[1]
			n.stop()
		"feel":
			var n := _node(w[0])
			if n is Actor:
				n.feel(w[1])
		"hold":
			var n := _node(w[0])
			if n is Actor:
				var bone := "Grip_L" if "left" in w else "Grip_R"
				n.hold(null if w[1] == "nothing" else _lit(w[1], Villager.Items_or_tool(w[1]) if ResourceLoader.exists("res://assets/models/items/%s.glb" % w[1]) else Items.thing(w[1])), bone)
		"carry":
			var n := _node(w[0])
			if n is Actor:
				n.carrying = "" if w[1] == "nothing" else w[1]
		"fireflies", "comes", "melt", "heaven", "vision", "skylight", "bridge", "ray": await wonders.play(cmd, w)
		"glow":                                    # how bright the lantern in their hand is, or one that was put somewhere
			var n := _node(w[0])
			for l: OmniLight3D in n.find_children("*", "OmniLight3D", true, false) if n else []:
				l.create_tween().tween_property(l, "light_energy", float(w[1]), 0.5)
		"hang":                                    # what they are holding goes onto a hook
			var n := _node(w[0])
			if n is Actor:
				n.hold(null)
			_seen("put", "", PackedStringArray(["hand_lantern", w[1], "hung_" + w[1].get_slice("#", 1)]))
			Sound.play("place", -6.0)
		"show", "hide":
			var n := _node(w[0])
			var to := 1.0 if cmd == "show" else 0.0
			var s := float(w[1]) if w.size() > 1 else 0.8
			if n is Actor:
				if to > 0.0 and n.presence >= 1.0:
					n.presence = 0.0
				n.create_tween().tween_property(n, "presence", to, s)
			elif n:
				n.visible = to > 0.0
		"seen": await _become_seen()
		"reveal":
			for id in w:
				var n := _node(id)
				if n is Actor and n.is_invi:
					world.burst(n.global_position + Vector3.UP * 0.9, 60, 1.2)
					n.come_true(n.global_position + Vector3.UP * 1.05, 1.5)
			Sound.play("seen", -4.0)
			await _wait(0.7)
		"light": await _light(w)
		"sound": Sound.play(w[0], float(w[1]) if w.size() > 1 else 0.0)
		"music": Sound.music("" if w[0] == "off" else w[0])
		"quiet": Sound.music("", float(w[0]) if not w.is_empty() else 2.0)
		"title":
			world.hud.shown(true)
			world.hud._root.modulate.a = 0.0
			world.hud.card(rest.get_slice("|", 0).strip_edges(), rest.get_slice("|", 1).strip_edges() if "|" in rest else "")
			await _wait(3.6)
		"caption": await world.box.say({"who": "", "text": rest, "mood": "", "clip": ""})
		"snapshot": await world.screens.polaroid(w[0])
		"animal":
			var c := _node(w[0])
			var clip := ""
			var place := " ".join(w.slice(1))
			if w.size() > 2 and c is Critter and c.has(w[-1]):
				clip = w[-1]
				place = " ".join(w.slice(1, -1))
			var at := _where(place)
			c.global_position = at[0]
			if at[1] != null:
				c.rotation.y = at[1]
			if clip != "":
				c.rest_clip = clip
				c.stop()
		"put":
			var at := _where(" ".join(w.slice(1, w.size() - (1 if w.size() > 2 and not "," in w[-1] and not "/" in w[-1] else 0))))
			var name_ := w[-1] if w.size() > 2 else w[0]
			var t := _model(w[0])
			world.add_child(t)
			t.global_position = at[0]
			if at[1] != null:
				t.rotation.y = at[1]
			_things[name_] = t
		"remove":
			if _things.has(w[0]):
				_things[w[0]].queue_free()
				_things.erase(w[0])
			elif _extra.has(w[0]):
				_extra[w[0]].queue_free()
				_extra.erase(w[0])
		"burst":
			var p: Variant = _look_target(rest)
			world.burst(p, 70, 1.6)
			Sound.play("sparkle")
		"splash":
			var p: Vector3 = _where(rest)[0]
			var s := Motes.splash()
			world.add_child(s)
			s.global_position = Vector3(p.x, maxf(p.y, 0.02), p.z)
			s.emitting = true
			world.lake.ring(p, 1.0)
			Sound.play("water")
		"ring": world.lake.ring(_where(rest)[0], 1.0)
		"hour":                                    # [hour 7.2 6s]: the sun takes six seconds to get there
			if _sun_moves:
				_sun_moves.kill()
			if w.size() > 1:
				_sun_moves = world.create_tween()
				_sun_moves.tween_property(world, "scene_hour", float(w[0]), float(w[1].trim_suffix("s"))).from(world.scene_hour if world.scene_hour >= 0.0 else Game.clock)
			else:
				world.scene_hour = -1.0 if w[0] == "off" else float(w[0])
		"weather": world.scene_sky = "" if w[0] == "off" else w[0]
		"follow":
			var n := _node(w[0])
			var legs := _legs(n)
			if w[1] == "nobody":
				legs.halt()
			else:
				_keep_following(n, w[1])
		"gather": _gather(w[0], " ".join(w.slice(1)))
		"leave":
			for id: String in (world.villagers.keys() if w[0] == "everybody" else [w[0]]):
				if world.villagers.has(id):
					world.villagers[id].be_there()
					_moved.erase(id)
				elif _extra.has(id):
					var n: Node3D = _extra[id]
					_extra.erase(id)
					if n is Actor:
						var t := n.create_tween()
						t.tween_property(n, "presence", 0.0, 0.8)
						t.tween_callback(n.queue_free)
					else:
						n.queue_free()
		"play": await world.interludes.play(w[0], w.slice(1))
		_: push_error("Nobody knows the stage direction [%s]" % cmd)


func _model(id: String) -> Node3D:
	for dir: String in ["items/", "village/", "nature/"]:
		var p := "res://assets/models/%s%s.glb" % [dir, id.get_slice("@", 0)]
		if ResourceLoader.exists(p):
			var n: Node3D = (load(p) as PackedScene).instantiate()
			if dir == "village/":
				n.set_meta("marks", Village.about(id).marks)
			_lit(id, n)
			if "@" in id:
				for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
					m.visible = String(m.name) == id.get_slice("@", 1)
			return n
	return Items.thing(id)


## Lanterns give light, wherever a scene puts them.
func _lit(id: String, n: Node3D) -> Node3D:
	if id == "hand_lantern":
		var l := OmniLight3D.new()
		l.light_color = Village.LAMP
		l.omni_range = 3.8
		l.omni_attenuation = 0.4
		l.light_energy = 0.24
		l.light_specular = 0.0
		l.position.y = -0.16
		n.add_child(l)
	return n


func _walk(w: PackedStringArray) -> void:
	var id := w[0]
	var words := []
	var fast := false
	var go := false
	var slow := false
	for x in w.slice(1):
		match x:
			"run": fast = true
			"go": go = true
			"slowly": slow = true
			_: words.append(x)
	_take_over(id)
	var n := _node(id)
	if n is Actor:
		n.visible = true
		n.rest_clip = "idle"
		n.stop()
	var at := _where(" ".join(words))
	var legs := _legs(n)
	if n.global_position.distance_to(at[0]) > 24.0 and not go:      # nobody wants to watch that
		legs.halt()
		n.global_position = at[0]
		if at[1] != null:
			n.rotation.y = at[1]
		return
	var pace := 3.6 if fast else (0.9 if slow else 1.55)
	if n is Actor:
		pace = minf(n.run_pace, 3.8) if fast else n.walk_pace * (0.65 if slow else 1.05)
		pace = maxf(pace, 0.55) * n.size
	if n is Critter:
		pace = n.about.run if fast else n.about.walk
	legs.water = n.global_position.y > Land.floor_at(n.global_position.x, n.global_position.z) + 0.04 and Land.depth(n.global_position.x, n.global_position.z) > 0.0
	if legs.water:
		legs.go_straight(at[0], at[1], pace)
	else:
		legs.go(at[0], at[1], pace)
	legs.end_y = at[0].y
	if not go:
		var limit := 14.0
		while legs.is_walking() and limit > 0.0:
			await world.get_tree().process_frame
			limit -= world.get_process_delta_time()
		if limit <= 0.0:
			legs.halt()
			n.global_position = at[0]


func _turn(id: String, to: String) -> void:
	var n := _node(id)
	var yaw: float
	if to.is_valid_float():
		yaw = deg_to_rad(float(to))
	else:
		yaw = Actor.yaw_to(n.global_position, _where(to)[0])
	var from := n.rotation.y
	var t := n.create_tween().set_trans(Tween.TRANS_SINE)
	t.tween_method(func(k: float) -> void: n.rotation.y = lerp_angle(from, yaw, k), 0.0, 1.0, 0.45)
	await t.finished


func _keep_following(n: Node3D, whom: String) -> void:
	var legs := _legs(n)
	while _staged and is_instance_valid(n):
		var o := _node(whom)
		if o == null:
			return
		if n.global_position.distance_to(o.global_position) > 2.0 and not legs.is_walking():
			legs.go(_where("behind " + whom)[0], null, 1.6)
		await world.get_tree().create_timer(0.4).timeout


const CIRCLE := {"maya": 0, "father": 1, "ilo": 2, "thea": 3, "doro": 4, "kass": 5, "petra": 6, "rhea": 7, "sava": 0, "nim": 1, "oru": 2, "bel": 3, "hask": 4}

## [gather everybody square] puts all eight around a place, looking in.
func _gather(who: String, where: String) -> void:
	var at: Vector3 = _where(where)[0]
	var ids: Array = People.VILLAGERS if who == "everybody" else (["sava", "nim", "oru", "bel", "hask"] if who == "invi" else [who])
	for id: String in ids:
		_take_over(id)
		var n: Actor = _node(id)
		var a: float = TAU * CIRCLE[id] / ids.size() + 0.4
		n.global_position = Land.on(at + Vector3(cos(a), 0, sin(a)) * (2.4 + 0.15 * (CIRCLE[id] % 2)))
		n.rotation.y = Actor.yaw_to(n.global_position, at)
		n.rest_clip = "idle"
		n.hold(null)
		n.stop()


func _stop_later(n: Node3D, clip: String, seconds: float) -> void:
	await _wait(seconds)
	if is_instance_valid(n) and _staged and n._busy == clip:
		n.stop()


# --- light ----------------------------------------------------------------------------------------------

## What Vima's body does while the light talks. Only the player ever sees it.
const SHE := {"yes": ["mirror", "happy"], "no": ["shake", "soft"], "again": ["mirror", "bright"], "laugh": ["laugh", "laugh"], "confused": ["mirror", "think"],
	"danger": ["mirror", "worry"], "shaken": ["mirror", "tears"], "steady": ["mirror", "soft"], "circle": ["mirror", "awe"]}


## Everything Vima can say. [light yes] [light no] [light again] [light laugh]
## [light confused] [light danger] [light shaken] [light steady] [light off] [light at x,z]
## [light at 3,4 1.2s] goes there, [light steady 0.4] is a small one, [light yes here] doesn't make the camera look.
func _light(w: PackedStringArray) -> void:
	if w[0] == "at":
		var was := _light_at
		var slow := float(w[-1].trim_suffix("s")) if w.size() > 2 else 0.0
		_light_at = _where(w[1])[0]
		if world.lake.shining() > 0.1:                    # it is on: then one sees it going there
			var on := world.lake.shining()
			var r := world.lake._answer.z
			var go := world.create_tween().set_trans(Tween.TRANS_SINE)
			go.tween_method(func(k: float) -> void: world.lake.shine(was.lerp(_light_at, k), on, r), 0.0, 1.0, slow if slow > 0.0 else clampf(was.distance_to(_light_at) * 0.35, 0.3, 1.6))
			await go.finished
		return
	lights_busy = true
	if w[0] == "climb":
		await _climb(_where(w[1])[0], float(w[2]))
		return
	if not "wordless" in w:
		world.box.show_light("steady" if w[0] in ["circle", "pieces"] else w[0])
	var v := world.vima
	if v and v.visible and not eyes and SHE.has(w[0]) and v.rest_clip in ["idle", "ground"]:
		v.act(SHE[w[0]][0])
		v.feel(SHE[w[0]][1])
	var back := {}
	if auto and "vima" in _pair and "sym" in _pair and w[0] != "off":
		_look_at_the_light(w[0])
	elif not auto and not eyes and w[0] not in ["no", "off"] and not "here" in w and _last_shot in ["two", "close sym"] and v and v.visible:
		if not world.cam.is_position_in_frustum(_light_at) and _light_at.distance_to(world.player.actor.global_position) < 16.0:
			back = world.cam.picture()               # look over there for a moment, and back
			back.last = _last_shot
			_look_at_the_light(w[0])
	var p := _light_at
	var t := world.create_tween()
	var small := smoothstep(0.4, 0.9, Land.height(p.x, p.z))    # so far from the lake it is only a spot
	var beat := func(k: float, r: float, up: float, stay: float, down: float) -> void:
		k *= lerpf(1.0, 0.6, small)
		r = float(w[1]) if w.size() > 1 and w[1].is_valid_float() else r * lerpf(1.0, 0.36, small)
		t.tween_method(func(x: float) -> void: world.lake.shine(p, x, r), 0.0, k, up)
		t.tween_interval(stay)
		t.tween_method(func(x: float) -> void: world.lake.shine(p, x, r), k, 0.0, down)
	match w[0]:
		"yes":
			Sound.play("bell")
			beat.call(1.0, 3.2, 0.10, 0.55, 0.6)
		"again":
			Sound.play("bell", -3.0, 1.12)
			beat.call(1.0, 2.4, 0.06, 0.12, 0.14)
			t.tween_callback(func() -> void: Sound.play("bell", -3.0, 1.12))
			beat.call(1.0, 2.4, 0.06, 0.12, 0.3)
		"danger":
			for i in 3:
				t.tween_callback(func() -> void: Sound.play("bell_low", 0.0))
				beat.call(1.4, 4.2, 0.05, 0.16, 0.12)
		"laugh":
			Sound.play("light_laugh")
			t.tween_method(func(k: float) -> void: world.lake.shine(p + Vector3(lerpf(-4.5, 4.5, k) + sin(k * 30.0) * 0.25, 0, sin(k * 9.0) * 0.4) * lerpf(1.0, 0.35, small), (1.0 - smoothstep(0.85, 1.0, k)) * lerpf(1.0, 0.6, small), lerpf(2.4, 1.0, small)), 0.0, 1.0, 1.7)
		"confused":
			Sound.play("light_confused")
			t.tween_method(func(k: float) -> void: world.lake.shine(p + Vector3(cos(k * TAU * 2.0) * 1.5, 0, sin(k * TAU * 2.0) * 1.1), 0.9 - smoothstep(0.85, 1.0, k) * 0.9, 1.7), 0.0, 1.0, 2.0)
		"shaken":
			Sound.play("light_shaken")
			t.tween_method(func(k: float) -> void: world.lake.shatter(p, k), 0.0, 1.0, 3.0)
			t.tween_callback(func() -> void: world.lake.shine(p, 0.0))
		"steady":
			Sound.play("bell", -2.0, 0.9)
			t.tween_method(func(x: float) -> void: world.lake.shine(p, x, float(w[1]) if w.size() > 1 and w[1].is_valid_float() else lerpf(3.4, 1.2, small)), 0.0, lerpf(1.0, 0.6, small), 1.2)
			t.tween_interval(0.6)
		"pieces":                                              # it stays, and the ripples break it into a thousand of them
			Sound.play("bell", -2.0, 0.9)
			Sound.play("sparkle", -4.0)
			world.burst(p + Vector3.UP * 0.12, 80, 1.1)
			var wide := float(w[1]) if w.size() > 1 and w[1].is_valid_float() else 2.0
			t.tween_method(func(x: float) -> void: world.lake.dance(p, x, wide), 0.0, 1.0, 1.2)
			for i in 3:
				t.parallel().tween_callback(func() -> void: world.lake.ring(p, 1.0)).set_delay(i * 0.55)
			t.tween_interval(0.4)
		"circle":                                              # [light circle 2.2]: it draws itself together
			Sound.play("bell", -2.0, 0.9)
			var wide := float(w[1]) if w.size() > 1 and w[1].is_valid_float() else 2.2
			t.tween_method(func(x: float) -> void: world.lake.shine(p, x, 3.2), 0.0, 1.0, 0.9)
			t.tween_method(func(x: float) -> void: world.lake.circle(p, x, wide), 0.0, 1.0, 1.6).set_trans(Tween.TRANS_SINE)
			t.tween_interval(0.4)
		"no":
			Sound.play("dark", -6.0)
			t.tween_method(func(x: float) -> void: world.lake.shine(p, x, world.lake._answer.z), world.lake.shining(), 0.0, 0.3)
			t.tween_interval(1.3)
		"off":
			t.tween_method(func(x: float) -> void: world.lake.shine(p, x, world.lake._answer.z), world.lake.shining(), 0.0, 0.8)
	await t.finished
	if v and v.visible and SHE.has(w[0]) and v._busy == SHE[w[0]][0]:
		v.stop()
	await _wait(0.25)
	if not back.is_empty():
		world.cam.show_again(back)
		_last_shot = back.last
	if w[0] not in ["steady", "circle", "pieces"]:
		world.box.hide_light()


## [light climb -27,13.5 8]: over the water, up that tree, and off the top.
func _climb(tree: Vector3, high: float) -> void:
	var from := _light_at
	var there := world.cam.global_position - tree
	there.y = 0.0
	there = there.normalized()
	var foot := tree + there * 0.42
	var t := world.create_tween()
	t.tween_method(func(k: float) -> void: world.lake.shine(from, k, 2.6), world.lake.shining(), 1.0, 0.5)
	t.tween_method(func(k: float) -> void: world.lake.shine(from.lerp(foot, k), 1.0, lerpf(2.6, 1.0, k)), 0.0, 1.0, 2.0).set_trans(Tween.TRANS_SINE)
	t.tween_method(func(k: float) -> void: world.lake.climb(foot + there * 1.6 * smoothstep(0.35, 0.8, k), high * k, -there, 1.6, lerpf(0.9, 1.7, k)), 0.0, 1.0, 3.2).set_trans(Tween.TRANS_SINE)
	t.tween_callback(func() -> void: world.burst(foot + there * 1.6 + Vector3.UP * high, 40, 1.6))
	t.tween_method(func(k: float) -> void: world.lake.climb(foot + there * 1.6, high + 3.0 * k, -there, 1.6 * (1.0 - k), 1.7), 0.0, 1.0, 0.5)
	Sound.play("bell", -4.0, 0.9)
	await t.finished
	world.lake.shine(from, 0.0)


## Where one can see what she says: from behind the two of them, or low across the water.
func _look_at_the_light(kind: String) -> void:
	if _last_shot == "light" and kind != "laugh":
		return
	var a := eyes_of(_node("sym"))
	var b := eyes_of(_node("vima"))
	var mid := (a + b) * 0.5
	var d := _light_at - mid
	d.y = 0.0
	d = d.normalized()
	var s := Vector3(-d.z, 0, d.x) * _side
	var from := mid
	var at := mid.lerp(_light_at, 0.42) + Vector3.DOWN * 0.15
	var pitch := func(p: Vector3) -> float: return rad_to_deg(atan2(p.y - from.y, Vector2(p.x - from.x, p.z - from.z).length()))
	for i in 9:                            # far enough away for the light and for the whole of him
		from = mid - d * (2.9 + 0.5 * i) + s * 1.5 + Vector3.UP * (0.72 + 0.08 * i)
		var top: float = pitch.call(a + Vector3.UP * 0.24) - 18.0
		var low: float = pitch.call(_light_at) + 10.0
		if top <= low:
			var flat := Vector2(at.x - from.x, at.z - from.z).length()
			at.y = from.y + flat * tan(deg_to_rad(clampf(pitch.call(at), top, low)))
			break
	_take(from, at, 46.0, 0.0, d * 0.03)
	_last_shot = "light"


## The one time it happens.
func _become_seen() -> void:
	var v := world.vima
	if v == null:
		return
	world.burst(v.global_position + Vector3.UP * 0.9, 140, 1.5)
	Sound.play("seen")
	v.create_tween().tween_property(v, "presence", 0.55, 0.6)
	await world.drop_veil(0.9, Color(1.0, 0.95, 0.82))
	v.presence = 1.0
	v.become_seen()
	Game.set_flag("vima_seen")
	await _wait(0.5)
	await world.lift_veil(2.2)
