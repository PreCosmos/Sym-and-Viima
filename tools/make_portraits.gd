extends Node
## Photographs everybody for the songbook. art/make_icons.py turns the results into
## little round pictures.
##
## godot --path . res://tools/make_portraits.tscn [-- only=maya,pear]
## Add "lineup" after -- for a full-length fitting at a common scale.

const SIZE := 768
const BATCH := 5                      ## limit the number of 8x MSAA viewports in memory
## mood, how tall the picture is in metres, how far up it looks, and how far they turn
const PEOPLE := {"sym": ["bright", 0.50, 0.075, 0.42], "vima": ["bright", 0.50, 0.05, -0.36], "maya": ["soft", 0.48, 0.06, -0.40], "father": ["calm", 0.54, 0.03, 0.40], "ilo": ["joy", 0.47, 0.055, -0.38],
	"thea": ["sly", 0.52, 0.08, 0.40], "doro": ["happy", 0.60, 0.08, -0.36], "kass": ["sly", 0.68, 0.09, 0.44], "petra": ["stern", 0.48, 0.06, -0.38], "rhea": ["happy", 0.50, 0.05, 0.36],
	"sava": ["calm", 0.50, 0.05, -0.34], "nim": ["laugh", 0.52, 0.06, 0.36]}
## Upper Lane and Lower Green: only the mood, the rest is the same for all.
const FOLK := {"odile": "happy", "bram": "glad_tears", "tamsin": "sly", "wren": "bright", "col": "flat", "fenn": "joy", "agda": "soft", "garrick": "flat", "lunet": "bright", "osk": "shy", "anselm": "soft", "linnea": "joy",
	"ottoline": "calm", "corvin": "focus", "fabian": "sly", "edda": "calm", "calla": "peace", "idris": "bright", "rook": "wink", "berit": "calm", "aldo": "joy", "nessa": "sly", "nico": "soft", "wim": "happy", "juno": "laugh",
	"matthis": "shy", "hollis": "think", "saskia": "happy", "pim": "joy", "mirren": "soft", "tobin": "sly", "oona": "bright", "joss": "peace", "marit": "happy", "sunniva": "stern"}
## how far away the camera stands, what they do, and how far aside it moves for a long nose
const ANIMALS := {"pear": [0.62, "idle"], "button": [1.1, "idle"], "tax": [1.25, "idle"], "soon": [0.9, "idle"], "uncle": [0.8, "idle"], "maybe": [0.75, "idle"], "who": [1.0, "idle"], "rumor": [0.7, "idle", 0.08],
	"admiral": [1.0, "idle"], "drama": [1.32, "idle"], "hurry": [1.12, "idle", 0.11], "bee": [1.0, "idle"], "bees": [1.0, "idle"]}

var only: PackedStringArray = []
var lineup := false


func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("only="):
			only = a.trim_prefix("only=").split(",")
		elif a == "lineup":
			lineup = true
	await get_tree().process_frame
	_run()


func _run() -> void:
	var folder := "res://art/.cache/lineup/" if lineup else "res://art/.cache/portraits/"
	for d: String in ["people", "animals"]:
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(folder + d))
	RenderingServer.global_shader_parameter_set("season", 2.6)
	Tresses.most = 24
	var jobs := []
	var people := PEOPLE.keys() + Folk.ORDER
	# These three have no songbook icon, but can still sit for a model check.
	for id: String in ["oru", "bel", "hask"]:
		if lineup or id in only:
			people.append(id)
	for id: String in people:
		if only.is_empty() or id in only:
			jobs.append(["people", id])
	for id: String in ANIMALS:
		if not lineup and (only.is_empty() or id in only) and ResourceLoader.exists("res://assets/models/animals/%s.glb" % id):
			jobs.append(["animals", id])
	for start in range(0, jobs.size(), BATCH):
		await _photograph(jobs.slice(start, start + BATCH), folder)
	print("%d portraits" % jobs.size())
	get_tree().quit()


func _photograph(jobs: Array, folder: String) -> void:
	for j: Array in jobs:
		seed(hash(j[1]))
		j.append(await _booth(j[0], j[1]))
	for i in 50:
		await get_tree().process_frame
		if i == 38:                          # some stand with their weight on one leg: the camera goes along
			for j: Array in jobs:
				if j[2].has_meta("sitter"):
					var who: Actor = j[2].get_meta("sitter")
					var eye: Camera3D = j[2].get_meta("eye")
					who._blink = 5.0
					who.gaze.leapt = false
					if not lineup:
						eye.position.x += who.head().x - sin(who.rotation.y) * 0.02
	await RenderingServer.frame_post_draw
	for j: Array in jobs:
		(j[2] as SubViewport).get_texture().get_image().save_png(folder + "%s/%s.png" % [j[0], "committee" if j[1] == "bee" else j[1]])
		(j[2] as SubViewport).queue_free()
	await get_tree().process_frame


func _booth(kind: String, id: String) -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(640, 1152) if lineup else Vector2i(SIZE, SIZE)
	v.transparent_bg = true
	v.own_world_3d = true
	v.msaa_3d = Viewport.MSAA_8X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(v)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0, 0, 0, 0)
	v.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, 38, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 12.0
	v.add_child(sun)
	var cam := Camera3D.new()
	cam.near = 0.05
	v.add_child(cam)
	if kind == "people":
		var a := Actor.make(People.looks(id) if People.ALL.has(id) else id)
		v.add_child(a)
		var how: Array = PEOPLE.get(id, [FOLK.get(id, "calm"), 0.60, 0.075, 0.38 if hash(id) % 2 == 0 else -0.38])
		a.rotation.y = how[3]
		a.feel("calm" if lineup else how[0])
		await get_tree().process_frame
		var head := a.skeleton.get_bone_global_rest(a.skeleton.find_bone("Head")).origin * a.size
		var at: Vector3 = Vector3(0, head.y + how[2], 0) + Vector3(sin(a.rotation.y), 0, cos(a.rotation.y)) * 0.03
		cam.fov = 14.0
		var away: float = maxf(how[1], 0.60) * (1.12 if id in ["father", "ilo", "nim", "thea", "sava"] else 1.0) * 0.5 / tan(deg_to_rad(7.0))
		if lineup:
			at = Vector3(0, 1.105, 0)
			away = 1.18 / tan(deg_to_rad(7.0))
		cam.look_at_from_position(at + Vector3(0.0, 0.02, away), at)
		a.look_at_point(cam.position)
		v.set_meta("sitter", a)
		v.set_meta("eye", cam)
	elif not FileAccess.file_exists("res://assets/models/animals/%s.json" % id):      # the bees: three of them
		for i in 3:
			var b: Node3D = (load("res://assets/models/animals/%s.glb" % id) as PackedScene).instantiate()
			v.add_child(b)
			var mesh: MeshInstance3D = b.find_children("*", "MeshInstance3D", true, false)[0]
			var box := mesh.get_aabb()
			var k := 1.0 / maxf(box.size.x, maxf(box.size.y, box.size.z))
			b.scale = Vector3.ONE * k * [1.0, 0.62, 0.55][i]
			b.position = [Vector3(-0.1, -0.12, 0.0), Vector3(0.55, 0.42, -0.4), Vector3(-0.6, 0.62, -0.5)][i]
			b.rotation = [Vector3(0.1, 0.8, 0), Vector3(-0.2, -0.7, 0.1), Vector3(0.2, 1.4, 0)][i]
		await get_tree().process_frame
		cam.fov = 22.0
		cam.look_at_from_position(Vector3(0, 0.6, 5.4), Vector3(0, 0.1, 0))
	else:
		var c := Critter.make(id)
		v.add_child(c)
		c.rotation.y = 0.62
		await get_tree().process_frame
		var tall: float = c.about.size[1]
		var long: float = c.about.size[0]
		var zoom: float = ANIMALS[id][0]
		cam.fov = 22.0
		var reach := maxf(tall, long * 0.72) * zoom
		var at := Vector3(0, tall * (0.5 if zoom > 0.9 else 1.0 - 0.42 * zoom), long * (0.0 if zoom > 0.9 else 0.18))
		cam.look_at_from_position(at + Vector3(0, reach * 0.5, reach * 3.0), at)
		if ANIMALS[id].size() > 2:
			cam.position.x += reach * float(ANIMALS[id][2])
		c.look_at_point(cam.position)
	return v
