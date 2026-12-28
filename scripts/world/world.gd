class_name World
extends Node3D
## The valley while somebody plays in it. Builds everything, lets time pass, finds
## out what E and the left hand would do right now, and hands over to the stage
## when somebody has something to say.

signal ready_to_play

const LAKE_PLACE := Vector3(-11.9, 0, 6.1)        ## where Sym stands when he talks to her
const VIMA_PLACE := Vector3(-13.6, 0, 6.0)        ## where she stands; he cannot tell
const LIGHT_PLACE := Vector3(-12.8, 0, 0.6)       ## where her light lies on the water

var valley: Valley
var village: Village
var daylight: Daylight
var lake: Lake
static var calm := false                  ## no sudden white: Settings
var weather: Weather
var garden: Garden
var gleanings: Gleanings
var favours: Favours
var homes: Homes
var player: Player
var cam: Cam
var villagers := {}
var wild := {}
var hud: Hud
var box: TalkBox
var stage: WorldStage
var teller: Teller
var story: Story
var screens: Screens
var helper: Helper
var interludes: Interludes
var cave: Cave
var vima: Actor                            ## hardly there, until she is
var finale: Finale
var veil: ColorRect                        ## for fades

var awake := false                         ## life goes on: people walk, time passes
var telling := false                       ## a conversation has the screen
var scene_hour := -1.0                     ## a scene may ask for its own light
var scene_sky := ""
var settings := {}

var _spot := {}
var _spot_wait := 0.0
var _tile_mark: Decal
var _tile_marks: Array[Decal] = []
var _beacon: MeshInstance3D
var _beacon_at: Variant = null
var _shine := 0.0
var _shine_t := 0.0
var _air_wait := 0.0
var _pressed := 0.0


func _ready() -> void:
	Keys.ready()
	Playbook.ready()
	valley = Valley.new()
	valley.grass_amount = settings.get("grass", 1.0)
	valley.detail = settings.get("detail", 1.0)
	add_child(valley)
	village = Village.new()
	add_child(village)
	daylight = Daylight.new()
	daylight.shafts = settings.get("shafts", true)
	village.daylight = daylight
	add_child(daylight)
	lake = Lake.new()
	lake.mirror_scale = settings.get("mirror", 0.5)
	add_child(lake)
	lake.set_mirror_environment(daylight.mirror_environment())
	weather = Weather.new()
	weather.world = self
	weather.amount = settings.get("weather", 1.0)
	add_child(weather)
	garden = Garden.new()
	add_child(garden)
	homes = Homes.new()
	add_child(homes)
	gleanings = Gleanings.new()
	add_child(gleanings)
	favours = Favours.new()
	favours.world = self
	add_child(favours)
	Ways.ready()
	cam = Cam.new()
	add_child(cam)
	cam.cut.connect(lake.look_up)
	player = Player.new()
	player.cam = cam
	player.world = self
	add_child(player)
	player.stepped.connect(_on_step)
	for id: String in People.EVERYBODY:
		var v := Villager.make(id, self)
		villagers[id] = v
		add_child(v)
	_make_marks()
	hud = Hud.new()
	hud.world = self
	add_child(hud)
	box = TalkBox.new()
	add_child(box)
	stage = WorldStage.new()
	stage.world = self
	cam.sharp = stage.in_focus
	add_child(stage)
	teller = Teller.new()
	teller.stage = stage
	teller.box = box
	add_child(teller)
	helper = Helper.new()
	helper.world = self
	add_child(helper)
	screens = Screens.new()
	screens.world = self
	add_child(screens)
	interludes = Interludes.new()
	interludes.world = self
	add_child(interludes)
	box.mirror = interludes
	cave = Cave.new()
	cave.world = self
	add_child(cave)
	story = Story.new()
	story.world = self
	add_child(story)
	finale = Finale.new()
	finale.world = self
	add_child(finale)
	var cover := CanvasLayer.new()
	cover.layer = 8
	add_child(cover)
	veil = ColorRect.new()
	veil.set_anchors_preset(Control.PRESET_FULL_RECT)
	veil.color = Color(0.07, 0.04, 0.08, 1.0)
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cover.add_child(veil)
	weather.thunder.connect(func(far: float) -> void: get_tree().create_timer(far).timeout.connect(func() -> void: Sound.play("thunder", -4.0 - far * 2.0)))
	Game.friend_moved_in.connect(_add_wild)
	Game.midnight.connect(_midnight)
	Game.heart_gained.connect(func(who: String, _l: int) -> void: hud.tell("%s likes you a little more" % People.called(who), load("res://assets/icons/ui/heart.png")))
	Game.knack_learned.connect(_learned)
	Game.flag_changed.connect(func(id: String) -> void:
		if id in ["seed_planted", "sunflower_bloomed", "sunflower_cut"]:
			garden.show_seed())
	ready_to_play.emit()


func _make_marks() -> void:
	for i in 9:
		var d := Decal.new()
		d.texture_albedo = load("res://assets/icons/ui/tile.png")
		d.texture_emission = d.texture_albedo
		d.emission_energy = 0.5
		d.size = Vector3(0.96, 1.2, 0.96)
		d.visible = false
		d.cull_mask = Valley.LAYER_WORLD
		add_child(d)
		_tile_marks.append(d)
	_beacon = MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2.2, 26.0)
	q.center_offset = Vector3(0, 13.0, 0)
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/beacon.gdshader")
	q.material = m
	_beacon.mesh = q
	_beacon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_beacon.layers = Valley.LAYER_GRASS
	_beacon.extra_cull_margin = 20.0
	_beacon.visible = false
	add_child(_beacon)


# --- days ------------------------------------------------------------------------

## Puts the world into the state the game remembers, after loading or waking up.
func settle_day(at_home := true) -> void:
	Soil.ready()
	garden.refresh_all()
	homes.refresh()
	for m: Array in Game.meadows:
		Soil.patch(Vector3(m[0], 0, m[1]), m[2], Soil.MEADOW)
	gleanings.scatter()
	if interludes:
		interludes.mud(Game.flag("mud_done") and Game.day < 11)      # until the storm
		interludes.house(5 if Game.flag("guessed_3") and Game.day < 51 else 0, false)
	for id: String in wild.keys():
		if not Game.friends.has(id):
			wild[id].queue_free()
			wild.erase(id)
	for id: String in Game.friends:
		if not wild.has(id):
			_add_wild(id)
	for v: Villager in villagers.values():
		v.be_there()
	favours.refresh()
	if at_home:
		player.appear(Village.mark("home/door") + Vector3(0, 0, 0.7), 0.0)
		cam.follow(player)
		cam.yaw = PI * 0.12
	hud.refresh()
	scene_hour = -1.0
	scene_sky = ""


func _add_wild(id: String) -> void:
	if wild.has(id):
		return
	var f: Dictionary = Game.friends[id]
	var w := Wild.make(id, Vector3(f.x, 0, f.z), self)
	wild[id] = w
	add_child(w)


## A new morning, from the pillow on.
func wake_up() -> void:
	awake = false
	Game.running = false
	settle_day()
	Game.save_game()
	await get_tree().process_frame
	await story.morning()
	if not telling:
		hud.fade(true)
		hud.card(Calendar.title(Game.day), "The %s day of %s" % [ordinal(Calendar.day_of_season(Game.day)), Calendar.season_name(Game.day)])
		Sound.play("morning", -6.0)
	await lift_veil(1.4)
	_overnight_news()
	awake = true
	Game.running = true
	player.free = true
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED


static func ordinal(n: int) -> String:
	return ["", "first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh", "twelfth", "thirteenth", "last"][n]


func _overnight_news() -> void:
	var r: Dictionary = Game.report
	if r.get("earned", 0) > 0:
		hud.tell("Kass left %d coins in the crate" % r.earned, load("res://assets/icons/ui/coin.png"))
	for id: String in r.get("friends", []):
		var n: Dictionary = Neighbours.ALL[id]
		hud.tell("%s moved in: %s" % [n.name, n.kind.to_lower()], _face(id))
	Game.report = {}


static func _face(id: String) -> Texture2D:
	var p := "res://assets/icons/animals/%s.png" % id
	return load(p) if ResourceLoader.exists(p) else null


func sleep(kind := "bed") -> void:
	awake = false
	Game.running = false
	player.free = false
	hud.fade(false)
	await drop_veil(1.0)
	await story.night()
	Game.next_day()
	if kind == "floor":
		Game.strength = Game.FULL * 0.7
	if Game.day > Calendar.LAST_DAY:
		await story.the_end()
		return
	await get_tree().create_timer(0.5).timeout
	await wake_up()


func _midnight() -> void:
	while telling or screens.is_open():
		await get_tree().process_frame
	if story.owns_the_night():
		return
	await tell("too late")
	await sleep("floor")


func drop_veil(seconds := 0.8, tone := Color(0.07, 0.04, 0.08)) -> void:
	if calm and tone.get_luminance() > 0.5:
		tone = Color(0.62, 0.54, 0.46)
		seconds = maxf(seconds, 1.2)
	veil.color = Color(tone, veil.color.a)
	var t := create_tween()
	t.tween_property(veil, "color:a", 1.0, seconds)
	await t.finished


func lift_veil(seconds := 0.8) -> void:
	var t := create_tween()
	t.tween_property(veil, "color:a", 0.0, seconds)
	await t.finished


# --- talking -----------------------------------------------------------------------

## Lets a conversation happen. Everything else holds its breath.
func tell(title: String, who := "") -> void:
	if not Playbook.has(title):
		push_error("No conversation called '%s'" % title)
		return
	telling = true
	Game.running = false
	player.free = false
	hud.fade(false, 0.2)
	hud.offer([])
	await teller.tell(title, who)
	hud.fade(true, 0.3)
	player.free = true
	telling = false
	Game.running = awake
	story.look_again()


const NEWS_A_DAY := 2                   ## nobody tells everything at once


func has_news(who: String) -> bool:
	if not story.waiting_for(who).is_empty() or Quests.waiting_for(who) != "":
		return true
	var t := Playbook.pick("people_" + who, who, NEWS_A_DAY)
	return not t.is_empty() and not ("always" in t.when or "daily" in t.when)


func talk_to(who: String) -> void:
	var v: Villager = villagers[who]
	player.face(v.actor.global_position)
	Game.greet(who)
	Game.count_up("talks", 1)
	var b := story.waiting_for(who)
	if not b.is_empty():
		await story._tell(b)
		return
	var q := Quests.waiting_for(who)
	if q != "":
		await favours.go_on(q, who)
		return
	var t := Playbook.pick("people_" + who, who, NEWS_A_DAY)
	if t.is_empty() or (("always" in t.when or "daily" in t.when) and Shops.open(who) and Game.heard.get("shop " + who, 0) == Game.day):
		if Shops.open(who):
			screens.trade(who)
			return
	if not t.is_empty():
		await tell(t.title, who)
		if Shops.open(who):
			Game.heard["shop " + who] = Game.day
			hud.tell("%s: %s again to trade" % [People.called(who), Keys.label("interact")])


func give_to(who: String, item: String) -> void:
	var how: String = Game.give_gift(who, item)
	if how == "":
		return
	var v: Villager = villagers[who]
	player.face(v.actor.global_position)
	Sound.play("gift")
	for title: String in ["gift %s %s" % [who, item], "gift %s %s %d" % [who, how, Game.day % 2 + 1], "gift %s %s" % [who, how]]:
		if Playbook.has(title):
			await tell(title, who)
			return


# --- every frame --------------------------------------------------------------------

func _process(delta: float) -> void:
	if awake and not telling and not screens.is_open():
		Game.tick(delta)
	var clock := scene_hour if scene_hour >= 0.0 else Game.clock
	var sky := scene_sky if scene_sky != "" else Game.sky()
	var lid := Calendar.lid(sky, clock)
	var line := Calendar.year_line(Game.day, clock)
	daylight.show_hour(clock, line, lid)
	valley.bloom(fposmod(line, 4.0))
	if cave.inside:
		daylight.go_under()
	cam.grade.night = daylight.moonlit
	cam.grade.sun = daylight.sun.global_basis.z
	cam.grade.sunny = daylight.sunny
	if weather.flash > 0.01:
		daylight.sun.light_energy += weather.flash * 1.6
	weather.show_sky(sky, clock, Game.day, delta)
	Shade.sun = daylight.sun_dir if daylight.is_sun else Vector3(0.3, 0.8, 0.4).normalized()
	Shade.strength = (1.0 - lid) * (1.0 if daylight.is_sun else 0.6)
	Shade.leaves = 0.25 if Game.season() == 1 else 1.0
	lake.water.set_shader_parameter("ice", clampf(smoothstep(16.0, 19.0, Game.day + clock / 24.0) * (1.0 - smoothstep(27.2, 29.0, Game.day + clock / 24.0)), 0.0, 1.0))
	homes.light_lamps(daylight.lamps)
	Soil.flush()
	_light_on_the_lake(delta)
	_vima_waits()
	_point_the_way(delta)
	_surroundings(delta, clock, sky)
	if hud.visible:
		hud.show_time()
	if can_act():
		_look_for_something(delta)
	else:
		_mark_tiles([])
		homes.hide_ghost()


## Whether Sym may start something new. While he follows the light he can walk, but a story is being told.
func can_act() -> bool:
	return awake and not telling and not teller.busy and player.free and not player.working and not screens.is_open() and not helper.busy


func _unhandled_input(e: InputEvent) -> void:
	Keys.notice_device(e)
	if not can_act():
		return
	if e.is_action_pressed("satchel"):
		screens.satchel()
	elif e.is_action_pressed("songbook"):
		screens.songbook()
	elif e.is_action_pressed("menu"):
		screens.menu()
	elif e.is_action_pressed("interact") and _spot.has("do"):
		(_spot.do as Callable).call()
	elif e.is_action_pressed("use"):
		_use()
	elif e.is_action_pressed("knack"):
		helper.use_knack()
	elif e.is_action_pressed("knack_next"):
		helper.next_knack()
	elif e.is_action_pressed("snap"):
		screens.polaroid("mine_%d_%d" % [Game.day, Time.get_ticks_msec() / 1000])
	elif e.is_action_pressed("turn_piece"):
		homes.ghost_yaw += PI / 8.0
	elif e.is_action_pressed("slot_next"):
		Game.choose(Game.hand + 1)
	elif e.is_action_pressed("slot_back"):
		Game.choose(Game.hand - 1)
	elif e is InputEventMouseButton and e.pressed and not e.ctrl_pressed and e.button_index in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
		Game.choose(Game.hand + (1 if e.button_index == MOUSE_BUTTON_WHEEL_DOWN else -1))
	else:
		for i in 10:
			if e.is_action_pressed("slot_%d" % i):
				Game.choose(i)
				return
		return
	get_viewport().set_input_as_handled()


func _use() -> void:
	if _spot.has("use"):
		(_spot.use as Callable).call()
	else:
		helper.use_hand()


## What is in front of Sym, and what could one do with it?
func _look_for_something(delta: float) -> void:
	_spot_wait -= delta
	var held: String = Game.held()
	helper.aim(held)
	_pressed = _pressed + delta if Input.is_action_pressed("use") else 0.0
	if _pressed > 0.35 and not _spot.has("use") and helper.goes_on(held):
		helper.use_hand()
		return
	if _spot_wait > 0.0:
		return
	_spot_wait = 0.08
	_spot = helper.find_spot(held)
	var list := []
	if _spot.has("do"):
		list.append(["interact", _spot.words])
	if _spot.has("use"):
		list.append(["use", _spot.use_words])
	else:
		var w: String = helper.use_words(held)
		if w != "":
			list.append(["use", w])
	hud.offer(list)
	hud.hint(helper.hint(held))


## Shows corners around the tiles the hand is aiming at.
func _mark_tiles(tiles: Array, good := true) -> void:
	for i in 9:
		var d := _tile_marks[i]
		d.visible = i < tiles.size()
		if d.visible:
			d.position = Garden.middle(tiles[i])
			d.modulate = Color(1.0, 0.96, 0.82) if good else Color(1.0, 0.45, 0.35)


# --- Vima ----------------------------------------------------------------------------------

## She is at the lake whenever he might come, and most of the time when he does not.
func call_vima() -> Actor:
	if vima == null or not is_instance_valid(vima):
		vima = Actor.make("vima", not Game.flag("vima_seen"))
		add_child(vima)
		vima.global_position = Land.on(VIMA_PLACE)
		vima.rotation.y = PI
	vima.visible = true
	return vima


func _vima_waits() -> void:
	if telling:                            # the stage knows best
		return
	var here := Game.flag("met_vima") and awake and not Game.flag("vima_gone")
	if not here:
		if vima:
			vima.visible = false
		return
	call_vima()
	var d := vima.global_position.distance_to(player.global_position)
	vima.look_at_point(player.global_position + Vector3.UP * 1.4 if d < 16.0 else null)
	if vima.global_position.distance_to(Land.on(VIMA_PLACE)) > 0.5:
		vima.global_position = Land.on(VIMA_PLACE)
	if not vima.is_busy():
		vima.rotation.y = lerp_angle(vima.rotation.y, Actor.yaw_to(vima.global_position, player.global_position) if d < 9.0 else PI, 0.04)
		vima.rest_clip = "idle" if d < 9.0 or Game.day % 2 == 0 else "ground"


# --- light, signposts, air -------------------------------------------------------------

## On sunny days her light plays on the water, so that one can see from the hill that she is in.
func _light_on_the_lake(delta: float) -> void:
	lake.bright = clampf(daylight.sun.light_energy, 0.0, 1.0) if daylight.is_sun else 0.0
	lake.spare = player.actor.global_position
	if telling or stage.lights_busy:
		return
	_shine_t += delta
	var want := 0.0
	if Game.flag("met_vima") and Game.has_voice() and not Game.flag("vima_seen"):
		var d := player.global_position.distance_to(LIGHT_PLACE)
		want = 0.55 + 0.45 * sin(_shine_t * 1.7) * sin(_shine_t * 0.63 + 1.0)
		if d < 14.0:
			want = maxf(want, 0.75)
	_shine = move_toward(_shine, maxf(want, 0.0), delta * 1.5)
	var p := LIGHT_PLACE + Vector3(sin(_shine_t * 0.5) * 0.9, 0, cos(_shine_t * 0.37) * 0.6)
	lake.shine(p, _shine * 0.7, 1.5)


func point_to(at: Variant) -> void:
	_beacon_at = at


func _point_the_way(delta: float) -> void:
	var want := 0.0
	if _beacon_at != null and awake and not telling and settings.get("beacon", true):
		var p: Vector3 = _beacon_at
		_beacon.global_position = Vector3(p.x, Land.floor_at(p.x, p.z) - 0.5, p.z)
		want = smoothstep(9.0, 26.0, cam.global_position.distance_to(p)) * 0.5
	var now: Variant = _beacon.get_instance_shader_parameter("strength")
	var k := move_toward(float(now) if now != null else 0.0, want, delta * 0.6)
	_beacon.set_instance_shader_parameter("strength", k)
	_beacon.visible = k > 0.005


func _surroundings(delta: float, clock: float, sky: String) -> void:
	_air_wait -= delta
	if _air_wait > 0.0:
		return
	_air_wait = 0.5
	var at := cam.global_position
	var under := at.y < -50.0
	var season := Game.season()
	var day_ := smoothstep(5.0, 7.0, clock) * (1.0 - smoothstep(18.5, 20.0, clock))
	var by_water := 1.0 - clampf((Vector2((at.x - Lake.MIDDLE.x) / 1.55, at.z - Lake.MIDDLE.z).length() - 18.0) / 22.0, 0.0, 1.0)
	var dry := 0.0 if under else 1.0 - weather.rain
	Sound.air("birds", 0.0 if under else day_ * dry * [0.35, 0.06, 0.8, 0.55][season])
	Sound.air("crickets", 0.0 if under else (1.0 - day_) * dry * [0.30, 0.0, 0.25, 0.75][season])
	Sound.air("shore", 0.0 if under or (season == 1 and Game.day > 17) else by_water * 0.5)
	Sound.air("rain", 0.0 if under else weather.rain * 0.75)
	Sound.air("wind", 0.0 if under else 0.12 + (0.35 if sky in ["storm", "snow"] else 0.0) + 0.1 * float(season == 1))
	Sound.air("cave", 0.6 if under else 0.0)
	Sound.echo(under)
	story.choose_music(clock, sky, by_water)


func sound(id: String, at: Vector3, db := 0.0) -> void:
	Sound.play_at(id, at, self, db)


func _on_step(surface: String, loud: float) -> void:
	Sound.play("step_" + surface, -11.0 + loud * 5.0)
	var p := player.global_position
	if surface == "water":
		lake.ring(p, 0.7 * loud)
	elif surface == "snow":
		_puff(p, 4, Color("f4f8ff"), 0.12)
	elif loud > 1.0 and surface in ["path", "grass"] and Game.season() != 1:
		_puff(p, 3, Color("d9c3a0") if surface == "path" else Color("b9c48a"), 0.12)


func _puff(at: Vector3, count: int, tone: Color, size: float) -> void:
	var d := Puffs.dust(count, tone, size, 0.6)
	add_child(d)
	d.global_position = at + Vector3.UP * 0.05
	d.emitting = true


func burst(at: Vector3, count := 40, reach := 1.0) -> void:
	var b := Motes.burst(count, Color(1.8, 1.4, 0.7), reach)
	add_child(b)
	b.global_position = at
	b.emitting = true


func _learned(k: String) -> void:
	var n: Dictionary = Neighbours.KNACKS[k]
	Sound.play("learn")
	hud.tell("New knack: %s" % n.name, null)
	helper.explain_knack(k)
