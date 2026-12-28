class_name Interludes
extends Node
## The parts of the story one plays instead of reads: holding the mirror as Vima,
## walking through Elun, spelling in the mud, following a light, dancing with one.
##
## [play walk elun_hall/middle 2 The Hall of First Voices]
## [play mirror]  [play letters I AM GLAD YOU CAME]  [play dance]  [play cave]

signal _done

const HOLD := 0.55                      ## seconds of light that count as a yes
const PATIENCE := 7.0                   ## seconds of dark that count as a no

var world: World
var mirror_out := false                 ## Vima has the mirror in her hands
var hands_free := false                 ## tests answer for themselves
var leading := false                    ## Sym is walking after the light, in the middle of a conversation
var _mirror: InHand
var _tip: Label
var _layer: CanvasLayer
var _bar: ProgressBar
var _choice: VBoxContainer
var _aim := Vector3.ZERO
var _lit := 0.0
var _letters: Array = []
var _house: Array = []


func _ready() -> void:
	_layer = CanvasLayer.new()
	_layer.layer = 9
	add_child(_layer)
	var root := Control.new()
	root.set_anchors_preset(Control.PRESET_FULL_RECT)
	root.theme = Look.theme()
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_layer.add_child(root)
	_tip = Look.bright("", 27, "italic")
	_tip.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_tip.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_tip.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_tip.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_tip.offset_bottom = -70
	root.add_child(_tip)
	_choice = VBoxContainer.new()
	_choice.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_choice.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_choice.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_choice.offset_bottom = -230
	_choice.add_theme_constant_override("separation", 8)
	_choice.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(_choice)


func tip(text: String) -> void:
	_tip.text = text


func play(what: String, w: PackedStringArray) -> void:
	world.box.aside()
	match what:
		"walk": await _walk_to(w)
		"mirror": await _first_light()
		"mud": mud(true)
		"letters": await _spell(" ".join(w))
		"house": house(int(w[0]))
		"stow": _put_mirror_away()
		"dance": await _dance()
		"cave": await world.cave.play()
		"lakeside": await _lakeside()
		"meet": await _meet(w)
		"ask": await _ask()
		"show": await _show_her()
		"sit": await _sit_together()
		"any": await _any_of(w[0])
		"shadow": await _fox_shadow()
		"sunflowers": _sunflowers()
		"lead": await _lead(w)
		_: push_error("Nobody knows how to play '%s'" % what)
	tip("")


# --- how scenes begin ------------------------------------------------------------------------

## True if nobody can see the valley right now, so that people may be put anywhere.
func _is_dark() -> bool:
	return world.veil.color.a > 0.5


## Sym and Vima side by side at the water. He looks at the light, she looks at him.
func _lakeside() -> void:
	var st := world.stage
	var sym := world.player.actor
	var v := world.call_vima()
	var home := Land.on(World.LAKE_PLACE)
	var far := sym.global_position.distance_to(home)
	# He only ever walks towards the water. If he is already closer to it than his place, there is a cut instead.
	if _is_dark() or far > 9.0 or sym.global_position.z < home.z - 0.7:
		if not _is_dark():
			await world.drop_veil(0.4)
		await st._seen("place", "sym lake", PackedStringArray(["sym", "lake"]))
	st._legs(v).halt()
	v.global_position = Land.on(World.VIMA_PLACE)
	v.rotation.y = PI - 0.25
	v.rest_clip = "idle"
	v.stop()
	v.feel("soft")
	st._camera(PackedStringArray(["auto", "vima", "sym"]))
	if _is_dark():
		await get_tree().process_frame
		await world.lift_veil(0.9)
	elif far > 0.4:
		await st._walk(PackedStringArray(["sym", "lake"]))
	sym.look_at_point(World.LIGHT_PLACE)
	v.look_at_point(st.eyes_of(sym))


## [play meet maya healer/table]: the two of them face to face, wherever they are;
## at the given place if the scene begins in the dark or somebody is not at home.
func _meet(w: PackedStringArray) -> void:
	var st := world.stage
	var who := w[0]
	var sym := world.player.actor
	var v: Villager = world.villagers.get(who)
	var n := st._node(who)
	var elsewhere := "here" in w and n.global_position.distance_to(st._where(w[1])[0]) > 1.6           # it has to be this very place
	if _is_dark() or elsewhere or (v and v.inside) or n.global_position.distance_to(sym.global_position) > 5.0:
		if not _is_dark():
			await world.drop_veil(0.4)
		await st._seen("place", "", PackedStringArray([who, w[1]]))
		await st._seen("place", "", PackedStringArray(["sym", "near", who]))
		sym.rotation.y = Actor.yaw_to(sym.global_position, n.global_position)
		if n is Actor and n.rest_clip == "idle":
			n.rotation.y = Actor.yaw_to(n.global_position, sym.global_position)
	if v and not v.busy:
		v.attend(sym.global_position)
	st._camera(PackedStringArray(["auto", "sym", who]))
	if _is_dark():
		await get_tree().process_frame
		await world.lift_veil(0.9)


# --- everyday talk at the lake --------------------------------------------------------------------

## Three questions he has not asked yet. Which three depends on the day.
func _ask() -> void:
	var open := Playbook.from_file("lake_ask").filter(func(t: Dictionary) -> bool: return Playbook.may_happen(t, "vima"))
	open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _luck(a) < _luck(b))
	open = open.slice(0, 3)
	var texts := open.map(func(t: Dictionary) -> String: return t.title)
	texts.append("(just look at the water)")
	var i: int = await world.box.choose(texts)
	if i < open.size():
		await _tell_inside(open[i], true)


## Questions that only fit now come first.
static func _luck(t: Dictionary) -> float:
	var k := float(hash([t.title, Game.day, Game.seed]) % 1000) / 1000.0
	return k - (0.6 if not t.when.is_empty() else 0.0)


func _tell_inside(t: Dictionary, say_title := false) -> void:
	Game.heard[t.title.to_lower()] = Game.day
	if say_title:
		var line := {"t": "say", "who": "sym", "text": t.title, "mood": "", "clip": ""}
		await world.stage.before_line(line)
		await world.box.say(line)
		await world.stage.after_line(line)
	await world.teller._perform(t.body, "vima")
	if world.lake.shining() > 0.1:                        # that was the last answer, and now for something else
		await world.stage._light(PackedStringArray(["off"]))


## Something from the satchel he has not described to her yet.
func _show_her() -> void:
	var open := []
	for id: String in Screens._have():
		if not Game.shown.has(id) and Playbook.has("show " + id):
			open.append(id)
	open = open.slice(0, 5)
	if open.is_empty():
		await world.box.say({"who": "", "text": "Nothing in the satchel that she has not heard about.", "mood": "", "clip": ""})
		return
	var texts := open.map(func(id: String) -> String: return Items.called(id))
	texts.append("(keep it in the satchel)")
	var i: int = await world.box.choose(texts)
	if i >= open.size():
		return
	Game.used.show = Game.day
	var sym := world.player.actor
	sym.hold(Items.thing(open[i]))
	sym.act("offer")
	await _tell_inside(Playbook.find("show " + open[i]))
	sym.stop()
	sym.hold(null)
	Game.count_up("shown", 1)


## [play any lake_dark]: something from that file that has not been said yet.
func _any_of(file: String) -> void:
	var t := Playbook.pick(file, "vima")
	if not t.is_empty():
		await _tell_inside(t)


## An hour that does not have to be about anything.
func _sit_together() -> void:
	var sym := world.player.actor
	var v := world.call_vima()
	for a: Actor in [sym, v]:
		a.rest_clip = "ground"
		a.stop()
	world.cam.shot(Land.on(Vector3(-12.5, 0, 10.3)) + Vector3.UP * 1.95, Vector3(-12.75, 0.0, 3.2), 42.0, 2.5, Vector3(0.0, 0.004, -0.02))
	world.stage.auto = false
	await get_tree().create_timer(0.1 if hands_free else 1.6).timeout
	var open := Playbook.from_file("lake_sit").filter(func(t: Dictionary) -> bool: return Playbook.may_happen(t, "vima"))
	if not open.is_empty():
		open.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return _luck(a) < _luck(b))
		await _tell_inside(open[0])
	Game.pass_hours(1.0)
	Game.rest(20.0)
	for a: Actor in [sym, v]:
		a.rest_clip = "idle"
		a.stop()


func finish() -> void:
	_put_mirror_away()
	tip("")
	world.cam.may_walk = false


# --- Vima walks ------------------------------------------------------------------------------

func _look_around(on: bool) -> void:
	world.cam.hands_off = false
	world.cam.may_walk = on
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if on or mirror_out else Input.mouse_mode


## [play walk <place> <how close> words for the hint]
func _walk_to(w: PackedStringArray) -> void:
	var n := 1                                # "near sym" is two words, and then comes how near
	while n < w.size() - 1 and not w[n].is_valid_float():
		n += 1
	var to: Vector3 = world.stage._where(" ".join(w.slice(0, n)))[0]
	var near := float(w[n])
	if world.cam.mode != Cam.EYES:
		world.cam.look_through(Land.on(world.cam.global_position), Actor.yaw_to(world.cam.global_position, to))
	world.cam.bounds = func(p: Vector3) -> bool: return Land.inside(p.x, p.z, 8.0) and Land.depth(p.x, p.z) < 0.9
	_look_around(true)
	tip(" ".join(w.slice(n + 1)))
	world.point_to(to)
	var limit := 150.0
	while Vector2(world.cam.eyes_at.x - to.x, world.cam.eyes_at.z - to.z).length() > near and limit > 0.0:
		await get_tree().process_frame
		limit -= get_process_delta_time()
		if hands_free:
			world.cam.eyes_at = world.cam.eyes_at.move_toward(to, get_process_delta_time() * 20.0)
	world.point_to(null)
	_look_around(false)


# --- the mirror ---------------------------------------------------------------------------------

func _take_mirror() -> void:
	if mirror_out:
		return
	mirror_out = true
	_mirror = InHand.new()
	_mirror.cam = world.cam
	_mirror.add_child((load("res://assets/models/items/mirror.glb") as PackedScene).instantiate())
	world.cam.add_child(_mirror)
	_mirror.position = Vector3(0.60, -0.62, -0.85)
	_mirror.rotation = Vector3(-0.15, 0.45, -0.16)
	for m: MeshInstance3D in _mirror.find_children("*", "MeshInstance3D", true, false):
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		m.layers = Valley.LAYER_GRASS
	var t := _mirror.create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_property(_mirror, "position:y", -0.25, 0.5)


## What one holds belongs to one's own eyes. A picture from outside doesn't have it.
class InHand extends Node3D:
	var cam: Cam

	func _process(_delta: float) -> void:
		visible = cam.mode == Cam.EYES


func _put_mirror_away() -> void:
	mirror_out = false
	if _mirror:
		_mirror.queue_free()
		_mirror = null
	_lit = 0.0


## Where the light falls: whatever is in the middle of the picture.
func _catch(delta: float, on: bool) -> void:
	var from := world.cam.global_position
	var dir := -world.cam.global_basis.z
	var hit := from + dir * 16.0
	for i in 60:
		var p := from + dir * (0.6 + i * 0.4)
		if p.y < maxf(Land.height(p.x, p.z), 0.0):
			hit = p
			break
	_aim = hit
	_lit = move_toward(_lit, 1.0 if on else 0.0, delta * 7.0)
	world.lake.shine(Vector3(hit.x, 0, hit.z), _lit, 1.9)
	if _mirror:
		_mirror.rotation.x = lerpf(_mirror.rotation.x, -0.45 if on else -0.15, 1.0 - exp(-delta * 9.0))
		for m: MeshInstance3D in _mirror.find_children("*", "MeshInstance3D", true, false):
			m.set_instance_shader_parameter("awake", _lit)


func _holding() -> bool:
	return Input.is_action_pressed("use") or Input.is_action_pressed("interact")


## The first time: catch the sun and put it on him.
func _first_light() -> void:
	_take_mirror()
	_look_around(false)
	world.stage.lights_busy = true
	tip("Hold %s to catch the sun. Look at him." % Keys.label("use"))
	var t := 0.0
	var limit := 40.0
	while t < 0.7 and limit > 0.0:
		var dt := get_process_delta_time()
		_catch(dt, _holding() or hands_free)
		var to: Vector3 = world.stage.eyes_of(world.player.actor) - world.cam.global_position
		var close := to.normalized().dot(-world.cam.global_basis.z)
		if (_holding() and close > 0.985) or hands_free:
			t += dt
			world.player.actor.feel("shock")
		limit -= dt
		await get_tree().process_frame
	Sound.play("bell")
	world.lake.shine(_aim, 0.0)
	_lit = 0.0


## Sym asked something. Light means yes, and waiting means no.
func answer(texts: Array) -> int:
	_take_mirror()
	world.stage.lights_busy = true
	world.box.aside()
	_look_around(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var yes := 0
	var no := 1
	for i in texts.size():
		if (texts[i] as String).begins_with("(light"):
			yes = i
		elif (texts[i] as String).begins_with("(dark"):
			no = i
	_show_choice(texts[yes], texts[no])
	var lit := 0.0
	var dark := 0.0
	var out := -1
	while out < 0:
		var dt := get_process_delta_time()
		var on := _holding()
		_catch(dt, on)
		if on:
			lit += dt
			dark = 0.0
		else:
			if lit > HOLD:
				out = yes
			lit = 0.0
			dark += dt
		_bar.value = lit / HOLD if on else 1.0 - dark / PATIENCE
		if dark > PATIENCE:
			out = no
		if hands_free:
			out = yes
		await get_tree().process_frame
	for c in _choice.get_children():
		c.queue_free()
	world.lake.shine(_aim, 0.0)
	if out == yes:
		Sound.play("bell")
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	return out


func _show_choice(yes: String, no: String) -> void:
	for c in _choice.get_children():
		_choice.remove_child(c)
		c.queue_free()
	for p: Array in [["use", yes.trim_prefix("(light)").strip_edges(), "Light the lake: "], ["", no.trim_prefix("(dark)").strip_edges(), "Stay dark: "]]:
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", Look.paper(18, 3, 8, Color("fff3d2") if p[0] != "" else Color("4a3a5c"), Look.INK))
		row.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		row.add_child(h)
		var tone := Look.INK if p[0] != "" else Color("f1e6f5")
		if p[0] != "":
			var k := PanelContainer.new()
			k.add_theme_stylebox_override("panel", Look.paper(8, 3, 2))
			k.add_child(Look.words(" %s " % Keys.label("use"), 21, "bold"))
			h.add_child(k)
		else:
			h.add_child(Look.words(" wait ", 21, "italic", tone))
		h.add_child(Look.words(p[2], 24, "italic", Color(tone, 0.7)))
		h.add_child(Look.words(p[1], 26, "bold", tone))
		_choice.add_child(row)
	_bar = ProgressBar.new()
	_bar.show_percentage = false
	_bar.max_value = 1.0
	_bar.custom_minimum_size = Vector2(320, 10)
	_bar.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	_bar.add_theme_stylebox_override("background", Look.flat(Color(Look.INK, 0.5), 5, 0))
	_bar.add_theme_stylebox_override("fill", Look.flat(Look.SUN, 5, 0))
	_choice.add_child(_bar)


# --- a fox of light and wood ------------------------------------------------------------------------

## She moves the mirror, and the shadow of the carved fox gets up and runs along the shore.
func _fox_shadow() -> void:
	world.stage.lights_busy = true
	var d := Decal.new()
	d.texture_albedo = load("res://assets/textures/fox_shadow.png")
	d.modulate = Color(0.20, 0.26, 0.50, 0.0)
	d.size = Vector3(1.0, 3.0, 1.0)
	d.cull_mask = Valley.LAYER_WORLD
	d.upper_fade = 0.02
	d.lower_fade = 0.02
	world.add_child(d)
	var fox: Vector3 = world.stage._things.fox.global_position if world.stage._things.has("fox") else Land.on(Vector3(-13.3, 0, 7.6))
	var way := [Vector3(-0.2, 0, 0.55), Vector3(-0.35, 0, 0.75), Vector3(-1.3, 0, 1.2), Vector3(-2.4, 0, 1.7), Vector3(-3.1, 0, 2.5), Vector3(-2.2, 0, 3.2), Vector3(-0.6, 0, 3.0), Vector3(1.0, 0, 2.5), Vector3(2.5, 0, 2.1), Vector3(3.6, 0, 1.6), Vector3(4.4, 0, 1.2)]
	world.cam.shot(Land.on(fox + Vector3(0.5, 0, 6.3)) + Vector3.UP * 2.5, fox + Vector3(0.45, -0.1, 1.15), 44.0, 1.2)
	var curve := Curve3D.new()
	for i in way.size():
		var a: Vector3 = way[maxi(0, i - 1)]
		var b: Vector3 = way[mini(way.size() - 1, i + 1)]
		curve.add_point(way[i], (a - b) * 0.18, (b - a) * 0.18)
	var length := curve.get_baked_length()
	Sound.play("light_laugh", -4.0)
	var t := 0.0
	var seconds := 0.2 if hands_free else 5.2
	while t < 1.0:
		var dt := get_process_delta_time()
		t = minf(1.0, t + dt / seconds)
		var run := smoothstep(0.10, 0.9, t) if t < 0.5 else lerpf(smoothstep(0.10, 0.9, t), t, 0.4)
		var s := run * length
		var p := fox + curve.sample_baked(s)
		var q := fox + curve.sample_baked(minf(length, s + 0.12))
		var leap := absf(sin(s * 3.3)) if t > 0.1 else 0.0
		var left := q.x < p.x
		d.global_position = Land.on(p) + Vector3(0, 0.1, -leap * 0.30)
		d.size = Vector3((1.15 + leap * 0.35) * (1.0 if left else 1.0), 3.0, 1.0 + leap * 0.12)
		d.rotation.y = (0.0 if left else PI) * 0.0 - clampf((q.z - p.z) / 0.12, -0.6, 0.6) * (0.5 if left else -0.5)
		d.texture_albedo = _fox_tex(left)
		d.modulate.a = 0.85 * smoothstep(0.0, 0.08, t) * (1.0 - smoothstep(0.92, 1.0, t))
		world.lake.shine(fox + Vector3(0, 0, -0.7), 0.9 * (1.0 - smoothstep(0.94, 1.0, t)), 1.3)
		await get_tree().process_frame
	d.queue_free()


static var _foxes := {}


## The running fox, looking left or right.
static func _fox_tex(left: bool) -> Texture2D:
	if not _foxes.has(left):
		var tex: Texture2D = load("res://assets/textures/fox_shadow.png")
		if left:
			_foxes[left] = tex
		else:
			var i := tex.get_image()
			if i.is_compressed():
				i.decompress()
			i.clear_mipmaps()
			i.flip_x()
			i.generate_mipmaps()
			_foxes[left] = ImageTexture.create_from_image(i)
	return _foxes[left]


## All the way round the lake, in every season.
func _sunflowers() -> void:
	if not world.stage._things.has("sunflowers"):
		var s := Sunflowers.new()
		world.add_child(s)
		world.stage._things["sunflowers"] = s


# --- letters in the mud -----------------------------------------------------------------------------

const ROWS := ["ABCDEFG", "HIJKLMN", "OPQRSTU", "VWXYZ"]

const MUD := Vector3(-13.2, 0, 7.1)
const HOUSE := Vector3(-13.1, 0, 7.3)       ## where Sym draws a house in the sand
const SCRATCHED := Color(0.30, 0.18, 0.13, 0.95)

## Twenty-six letters in the wet sand. They stay there until the next rain.
func mud(there: bool) -> void:
	if there:
		Soil.patch(MUD + Vector3(0, 0, 0.1), 2.5, Soil.CLEARED)
	if there == not _letters.is_empty():
		return
	for l: Node in _letters:
		l.queue_free()
	_letters.clear()
	if not there:
		return
	for r in ROWS.size():
		for c in (ROWS[r] as String).length():
			var l := Label3D.new()
			l.text = ROWS[r][c]
			l.font = Look.font("hand")
			l.font_size = 150
			l.pixel_size = 0.0034
			l.modulate = SCRATCHED
			l.outline_modulate = Color(1.0, 0.9, 0.7, 0.35)
			l.outline_size = 10
			l.shaded = false
			var p := MUD + Vector3((c - 3) * 0.52, 0, (r - 1.5) * 0.56)
			p.y = Land.height(p.x, p.z) + 0.03
			l.position = p
			l.rotation = Vector3(-PI / 2, 0, 0)
			world.add_child(l)
			_letters.append(l)


## Sym has scratched the alphabet into the shore. The first word is hers to spell;
## after that he starts to guess, and the rest goes quickly.
## The house that Sym draws on the beach, in five parts. It stays there for a few days.
func house(parts: int, slowly := true) -> void:
	if parts > 0 and _house.is_empty():
		Soil.patch(HOUSE, 1.7, Soil.CLEARED)
	for i in range(_house.size(), parts + 1 if parts > 0 else 0):
		var d := Decal.new()
		d.texture_albedo = load("res://assets/textures/%s.png" % ("sand_house_%d" % i if i > 0 else "sand_smooth"))
		d.size = Vector3(2.5, 1.0, 2.5) if i > 0 else Vector3(3.9, 1.0, 3.7)
		d.sorting_offset = i
		d.position = Land.on(HOUSE)
		d.cull_mask = Valley.LAYER_WORLD
		d.upper_fade = 0.01
		d.lower_fade = 0.01
		world.add_child(d)
		_house.append(d)
		if slowly:
			d.modulate.a = 0.0
			d.create_tween().tween_property(d, "modulate:a", 1.0, 1.5)
	if parts == 0:
		for d: Node in _house:
			d.queue_free()
		_house.clear()


func _spell(words: String) -> void:
	var mid := MUD
	world.stage.lights_busy = true
	mud(true)
	var eye := mid + Vector3(0, 0, 2.6)
	world.cam.look_through(Land.on(eye), PI, -0.72)
	world.cam.global_position = Land.on(eye) + Vector3.UP * 1.5
	_take_mirror()
	_look_around(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var plain := Label3D.new()
	plain.font = Look.font("hand")
	plain.font_size = 170
	plain.pixel_size = 0.003
	plain.outline_size = 26
	plain.outline_modulate = Color(Look.INK, 0.9)
	plain.modulate = Color("fff3d2")
	plain.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	plain.position = mid + Vector3(0, 1.35, -1.7)
	world.add_child(plain)
	var said := ""
	var first := words.get_slice(" ", 0) + " " + words.get_slice(" ", 1) if words.get_slice(" ", 0).length() < 2 else words.get_slice(" ", 0)
	for i in words.length():
		var ch := words[i]
		if ch in " .,?!":
			said += ch
			plain.text = said
			continue
		var it: Label3D = null
		for l: Label3D in _letters:
			if l.text == ch:
				it = l
		if i < first.length() and not hands_free:
			tip("Hold %s on the letter  %s" % [Keys.label("use"), ch])
			await _light_letter(it)
		else:
			tip("He is guessing now. He is getting good at it.")
			world.lake.shine(it.position, 1.0, 0.75)
			await get_tree().create_timer(0.02 if hands_free else 0.22).timeout
		Sound.play("bell", -8.0, 0.9 + 0.02 * (ch.unicode_at(0) - 65))
		said += ch
		plain.text = said
	world.lake.shine(mid, 0.0)
	tip("")
	await get_tree().create_timer(0.1 if hands_free else 1.8).timeout
	for l: Label3D in _letters:
		l.modulate = SCRATCHED
	plain.queue_free()
	_put_mirror_away()


func _light_letter(l: Label3D) -> void:
	var t := 0.0
	var help := 0.0
	var tone := l.modulate
	while t < 0.32:
		var dt := get_process_delta_time()
		help += dt
		var on := _holding()
		_catch(dt, on)
		world.lake.shine(_aim, _lit, 0.75)
		var near := Vector2(_aim.x - l.position.x, _aim.z - l.position.z).length()
		l.modulate = tone.lerp(Color(1.0, 0.75, 0.25), 0.5 + 0.5 * sin(help * 6.0))
		if on and near < 0.30:
			t += dt
		elif near >= 0.30:
			t = 0.0
		if help > 14.0:                        # nobody has to be good at this
			t = 1.0
		await get_tree().process_frame
	l.modulate = Color(0.95, 0.62, 0.18)


# --- a light to follow ------------------------------------------------------------------------------------

## [play lead x,z x,z x,z ...]: her light runs ahead and waits, and Sym comes after it.
func _lead(w: PackedStringArray) -> void:
	leading = true
	world.box.bars(false)
	world.hud.fade(true)
	world.stage.end()
	world.player.free = true
	world.telling = false
	world.stage.lights_busy = true
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	world.hud.goal = "Follow the light"
	var spot: Vector3 = world.player.global_position
	for s in w:
		var to: Vector3 = world.stage._where(s)[0]
		var from := spot
		var k := 0.0
		var length := maxf(from.distance_to(to), 0.1)
		while k < 1.0:
			k = minf(1.0, k + get_process_delta_time() * 9.0 / length)
			var p := from.lerp(to, k)
			world.lake.shine(p, 1.0, 1.7)
			world.point_to(p)
			await get_tree().process_frame
			if hands_free:
				k = 1.0
		spot = to
		Sound.play("bell", -6.0, 1.1)
		var t := 0.0
		while Vector2(world.player.global_position.x - to.x, world.player.global_position.z - to.z).length() > 4.0:
			t += get_process_delta_time()
			world.lake.shine(to + Vector3(sin(t * 2.0) * 0.4, 0, cos(t * 1.6) * 0.4), 0.7 + 0.3 * sin(t * 5.0), 1.7)
			await get_tree().process_frame
			if hands_free:
				world.player.appear(to)
	world.lake.shine(spot, 0.0)
	world.point_to(null)
	world.hud.goal = ""
	world.telling = true
	leading = false
	world.player.free = false
	world.hud.fade(false, 0.2)
	world.stage.begin({"body": [{"t": "do", "cmd": "camera", "rest": ""}]}, "")


# --- dancing with a light -------------------------------------------------------------------------------------

const DANCE_AT := Vector3(-13.1, 0, 8.6)        ## on the grass by the water, with nothing in the way
const IN_ARMS := 0.23                           ## how far each of them then stands from the middle
const WALTZ_BEAT := 60.0 / 96.0
const WALTZ_ENDS := 32.6
## Where the light steps: round the middle in degrees, and how far away from it.
const STEPS := [[0, 1.2], [320, 1.2], [280, 1.15], [235, 1.1], [190, 1.1], [150, 1.0], [190, 0.95], [230, 0.9], [275, 0.8], [320, 0.7], [5, 0.58], [40, 0.42]]
## The waltz: from which second on, the camera and what it looks at (seen from the middle), how
## wide, where it drifts, which way they are standing by then, and how fast they turn.
const VIEWS := [
	[0.0, Vector3(0.0, 0.85, 4.3), Vector3(0, 0.92, 0), 36.0, Vector3(0.05, 0.02, -0.06), 40.0, 19.0],
	[9.4, Vector3(0.87, 1.55, 1.52), Vector3(0, 1.30, 0), 34.0, Vector3(-0.03, 0, 0), 116.0, -3.0],
	[17.0, Vector3(0.6, 2.7, 4.3), Vector3(0, 0.80, 0), 38.0, Vector3(-0.08, -0.03, 0), 330.0, 50.0],
	[20.8, Vector3(-0.42, 1.42, 1.45), Vector3(0, 1.22, 0.37), 27.0, Vector3(0.02, 0, 0), -4.0, 2.0],
	[24.5, Vector3(0.44, 1.42, 1.64), Vector3(0, 1.36, 0), 33.0, Vector3(0, 0, -0.02), 285.0, 5.0],
]


## Blossom Night. Step where the light steps, and nobody can do this wrong: every step brings
## him a little closer to somebody he cannot see, and she is doing the same on the other side.
func _dance() -> void:
	var sym := world.player.actor
	var v := world.call_vima()
	var mid := Land.on(DANCE_AT)
	world.stage.lights_busy = true
	world.stage.auto = false
	world.cam.shot(mid + Vector3(0, 2.4, 5.2), mid + Vector3(0, 0.55, 0), 40.0, 1.6)
	tip("Step where the light steps.")
	var petals := world.weather.blossoms(mid)
	sym.rest_clip = "idle"
	sym.stop()
	v.act("float", 1.0, 0.5)
	v.feel("joy")
	var at := sym.global_position
	var n := 0
	for f: Array in STEPS:
		var spot := _round(f[0], f[1])
		var wait := 0.0
		while Vector2(at.x - spot.x, at.z - spot.z).length() > 0.34:
			var dt := get_process_delta_time()
			wait += dt
			world.lake.shine(world.lake.where().lerp(spot, 1.0 - exp(-dt * 6.0)), 0.95, 1.1)
			var before := at
			var push := Input.get_vector("left", "right", "up", "down")
			if push.length() > 0.1:
				at += Vector3(push.x, 0, push.y) * dt * 2.1
			elif wait > 3.5 or hands_free:
				at = at.move_toward(spot, dt * (1.6 if not hands_free else 60.0))
			var off := (at - mid) * Vector3(1, 0, 1)
			at = Land.on(mid + off.limit_length(2.0))
			var way := at - before
			var fast := Vector2(way.x, way.z).length() / maxf(dt, 0.001)
			sym.speed = lerpf(sym.speed, fast, 1.0 - exp(-dt * 14.0))
			sym.global_position = at
			sym.turn_to(atan2(way.x, way.z) if fast > 0.3 else Actor.yaw_to(at, mid), dt, 8.0)
			v.global_position = v.global_position.lerp(Land.on(mid - off), 1.0 - exp(-dt * 4.0))
			v.turn_to(Actor.yaw_to(v.global_position, at), dt, 6.0)
			await get_tree().process_frame
		n += 1
		Sound.play("bell", -7.0, [1.0, 1.12, 1.26, 1.5][n % 4])
		world.burst(spot + Vector3.UP * 0.15, 14, 0.7)
	tip("")
	sym.speed = 0.0
	await _waltz(sym, v, mid)
	sym.stop()
	v.stop()
	petals.emitting = false
	get_tree().create_timer(petals.lifetime).timeout.connect(petals.queue_free)
	world.lake.shine(mid, 0.0)


func _round(degrees: float, far: float) -> Vector3:
	return Land.on(DANCE_AT + Vector3(cos(deg_to_rad(degrees)), 0, sin(deg_to_rad(degrees))) * far)


## Each of them in the other's arms. Only one of the two knows that.
func _waltz(sym: Actor, v: Actor, mid: Vector3) -> void:
	var pace := sym.length_of("waltz") / (6.0 * WALTZ_BEAT)
	var from := [sym.global_position, v.global_position, sym.rotation.y, v.rotation.y]
	var angle: float = VIEWS[0][5]
	var stand := func(which: float, k: float) -> void:
		var a := _round(which, IN_ARMS)
		var b := _round(which + 180.0, IN_ARMS)
		sym.global_position = a.lerp(from[0], 1.0 - k)
		v.global_position = b.lerp(from[1], 1.0 - k)
		sym.rotation.y = lerp_angle(from[2], Actor.yaw_to(a, b), k)
		v.rotation.y = lerp_angle(from[3], Actor.yaw_to(b, a), k)
	Sound.music("waltz", 0.8)
	sym.feel("peace")
	v.feel("glad_tears")
	sym.act("waltz", 0.001, 0.8)
	v.act("follow", 0.001, 0.8)
	var view := -1
	var t := 0.0
	var now := -1.0
	var kept := false
	while now < (WALTZ_ENDS if not hands_free else 0.0):
		var dt := get_process_delta_time()
		t += dt
		var played := Sound.at() if Sound.song() == "waltz" else -1.0
		if played >= 0.0:
			now = maxf(now, played)
		elif t > 1.2 or hands_free:
			now = maxf(now, 0.0) + dt
		if now >= 0.0 and view < 0:                        # the first note
			sym.act("waltz", pace, 0.3)
			v.act("follow", pace, 0.3)
		if view + 1 < VIEWS.size() and now >= float(VIEWS[view + 1][0]):
			view += 1
			var w: Array = VIEWS[view]
			angle = w[5]
			world.cam.shot(mid + w[1], mid + w[2], w[3], 1.6 if view == 0 else 0.0, w[4])
			if view == 4:                                  # and slower
				sym.act("waltz", pace * 0.82)
				v.act("follow", pace * 0.82)
		if view >= 0:
			angle += float(VIEWS[view][6]) * dt * (1.0 - smoothstep(28.0, 30.0, now))
		if now > 7.2 and not kept:                         # side by side, and the light behind them
			kept = true
			Polaroids.take_early("blossom", get_viewport())
		if now > 29.0:
			sym.act("waltz", 0.08)
			v.act("follow", 0.08)
		stand.call(angle, smoothstep(0.0, 1.1, t))
		var beat := now / WALTZ_BEAT / 3.0
		world.lake.shine(Vector3(-13.0, 0, 1.2), (0.52 + 0.26 * cos(beat * TAU)) * (1.0 - smoothstep(30.5, 32.4, now)), 3.6)
		await get_tree().process_frame
