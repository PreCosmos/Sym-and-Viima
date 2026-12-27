extends SceneTree
## Renders models with the game's materials and saves a picture. For checking art
## without starting the game.
##
## godot --path . --script tools/viewer.gd -- out=shot.png models=people/sym:walk:0.2,people/vima
##       [cols=4] [gap=1.2] [dist=4] [yaw=20] [pitch=-8] [look=0.8] [season=0] [snow=0] [night=1] [size=1600x900]

var opt := {"out": "user://view.png", "models": "", "cols": "6", "gap": "1.2", "dist": "4", "yaw": "18",
	"pitch": "-8", "look": "0.8", "season": "0", "snow": "0", "size": "1600x900", "turn": "0", "fov": "32", "eyes": "0", "mouth": "8", "gaze": "0;0", "night": "0", "sun": "-42;-38", "in_sun": "1", "bg": "", "aa": "2"}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("=", true, 1)
		if kv.size() == 2:
			opt[kv[0]] = kv[1]
	_run.call_deferred()


func _run() -> void:
	var wh: PackedStringArray = opt.size.split("x")
	DisplayServer.window_set_size(Vector2i(int(wh[0]), int(wh[1])))
	root.size = Vector2i(int(wh[0]), int(wh[1]))
	RenderingServer.global_shader_parameter_set("season", float(opt.season))
	RenderingServer.global_shader_parameter_set("snow_amount", float(opt.snow))
	var stage := Node3D.new()
	root.add_child(stage)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color("bfe3ea") if opt.night == "0" else Color("26304f")
	if opt.bg != "":
		env.environment.background_color = Color(opt.bg as String)
	env.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.environment.ambient_light_color = Color("a9a8d8")
	env.environment.ambient_light_energy = 0.75 if opt.night == "0" else 0.4
	env.environment.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	stage.add_child(env)
	var sun := DirectionalLight3D.new()
	var sa: PackedStringArray = opt.sun.split(";")
	sun.rotation_degrees = Vector3(float(sa[0]), float(sa[1]), 0)
	sun.light_color = Color("fff0d6")
	sun.light_energy = 1.0 if opt.night == "0" else 0.15
	sun.shadow_enabled = true
	stage.add_child(sun)
	var floor_mesh := MeshInstance3D.new()
	floor_mesh.mesh = PlaneMesh.new()
	floor_mesh.mesh.size = Vector2(80, 80)
	var fm := StandardMaterial3D.new()
	fm.albedo_color = Color("9cc476")
	fm.roughness = 1.0
	floor_mesh.material_override = fm
	stage.add_child(floor_mesh)

	var list: PackedStringArray = opt.models.split(",", false)
	var cols := int(opt.cols)
	var gap := float(opt.gap)
	var rows := ceili(float(list.size()) / cols)
	for i in list.size():
		var bits := list[i].split(":")
		var path := "res://assets/models/%s.glb" % bits[0]
		if not ResourceLoader.exists(path):
			push_error("missing " + path)
			continue
		var node: Node3D = load(path).instantiate()
		stage.add_child(node)
		var c := i % cols
		var in_row := mini(cols, list.size() - (i / cols) * cols)
		node.position = Vector3((c - (in_row - 1) * 0.5) * gap, 0, (i / cols - (rows - 1) * 0.5) * gap)
		node.rotation_degrees.y = float(opt.turn)
		_pose_face(node)
		var ap: AnimationPlayer = node.find_child("AnimationPlayer", true, false)
		if ap:
			var clip := bits[1] if bits.size() > 1 else "idle"
			if ap.has_animation(clip):
				ap.play(clip)
				ap.seek(float(bits[2]) if bits.size() > 2 else 0.0, true)
				ap.pause()
			else:
				push_error("no clip %s in %s: %s" % [clip, bits[0], ap.get_animation_list()])
	var cam := Camera3D.new()
	cam.fov = float(opt.fov)
	stage.add_child(cam)
	var aim := Vector3(0, float(opt.look), 0)
	var dir := Vector3(0, 0, 1).rotated(Vector3.RIGHT, deg_to_rad(float(opt.pitch))).rotated(Vector3.UP, deg_to_rad(float(opt.yaw)))
	cam.position = aim + dir * float(opt.dist)
	cam.look_at(aim)
	cam.current = true
	root.msaa_3d = Viewport.MSAA_4X
	root.scaling_3d_scale = float(opt.aa) if float(opt.aa) > 1.0 else 1.0
	for _i in 6:
		await process_frame
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(opt.out)
	print("saved ", opt.out, " ", img.get_size())
	quit()


func _pose_face(node: Node) -> void:
	var g: PackedStringArray = opt.gaze.split(";")
	for m: MeshInstance3D in node.find_children("*", "MeshInstance3D", true, false):
		m.set_instance_shader_parameter("in_sun", float(opt.in_sun))
		if m.name == &"Face":
			m.set_instance_shader_parameter("eyes", Vector2.ONE * float(opt.eyes))
			m.set_instance_shader_parameter("mouth", float(opt.mouth))
			m.set_instance_shader_parameter("gaze", Vector2(float(g[0]), float(g[1])))
