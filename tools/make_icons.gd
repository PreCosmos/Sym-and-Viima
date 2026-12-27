extends SceneTree
## Photographs every item for the satchel. art/make_icons.py inks and trims the results.
##
## godot --path . --script tools/make_icons.gd -- to=art/.cache/icons [only=pear,hoe] [stages=1]

const SIZE := 384
## Long thin things lie across the corner of their picture: [turn, tilt sideways, nod].
const POSE := {
	"hoe": [70, -42, 0], "axe": [80, -42, 0], "sickle": [80, -20, 0], "hammer": [80, -40, 0], "broom": [10, -42, 0], "staff": [10, -42, 0],
	"chisel": [20, -42, 0], "spoon": [10, -42, 0], "watering_can": [70, 0, 0], "mirror": [18, 0, 0], "sunflower": [24, -18, 0], "feather": [15, -35, 0],
	"carrot": [0, 35, 0], "leek": [0, 30, 0], "corn": [0, 28, 0], "reeds": [0, 24, 0], "posy": [10, 18, 0], "letter": [10, 0, 55], "scarf": [-20, 0, 25],
	"songbook": [-25, 0, 40], "book_blue": [-25, 0, 40], "packet": [20, 0, 0], "honey": [15, 0, 0], "carved_fox": [-28, 0, 0], "bell": [12, 0, 0], "wood": [55, 0, 0], "coins": [10, 0, 20],
	"sage": [0, 16, 0], "wintermint": [0, 16, 0], "chamomile": [0, 16, 0], "lavender": [0, 16, 0], "seed": [30, 20, 0], "sunflower_float": [20, 0, 50],
}

## These only lie about in scenes. Nobody ever has one in the satchel.
const PROPS := ["flask", "ice_hole", "knitting", "list", "little_mirrors", "needle", "open_book", "pencil", "seedling", "sunflower_field", "whittling"]

var opt := {"to": "art/.cache/icons", "only": "", "stages": "0"}


func _initialize() -> void:
	for a in OS.get_cmdline_user_args():
		var kv := a.split("=", true, 1)
		if kv.size() == 2:
			opt[kv[0]] = kv[1]
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://" + opt.to))
	RenderingServer.global_shader_parameter_set("season", 2.6)
	RenderingServer.global_shader_parameter_set("wind", Vector4.ZERO)
	var names: PackedStringArray = opt.only.split(",", false)
	if names.is_empty():
		for f in ResourceLoader.list_directory("res://assets/models/items"):
			if f.ends_with(".glb") and f.get_basename() not in PROPS:
				names.append(f.get_basename())
	var jobs := []
	for n in names:
		var scene: Node3D = load("res://assets/models/items/%s.glb" % n).instantiate()
		var parts := []
		for m in scene.find_children("*", "MeshInstance3D", true, false):
			parts.append(String(m.name))
		scene.free()
		if parts.has("item"):
			jobs.append([n, "item", n])
		if parts.has("s1"):
			if opt.stages == "1":
				for s: String in ["s1", "s2", "s3"]:
					jobs.append([n, s, n + "@" + s])
		elif not parts.has("item"):
			jobs.append([n, "", n])
	while not jobs.is_empty():
		var now := jobs.slice(0, 24)
		jobs = jobs.slice(24)
		var views := []
		for j: Array in now:
			views.append(_booth(j[0], j[1]))
		for _i in 5:
			await process_frame
		await RenderingServer.frame_post_draw
		for i in now.size():
			(views[i] as SubViewport).get_texture().get_image().save_png("res://%s/%s.png" % [opt.to, now[i][2]])
			views[i].queue_free()
	print("icons photographed")
	quit()


func _booth(id: String, part: String) -> SubViewport:
	var v := SubViewport.new()
	v.size = Vector2i(SIZE, SIZE)
	v.transparent_bg = true
	v.own_world_3d = true
	v.msaa_3d = Viewport.MSAA_8X
	v.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(v)
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0, 0, 0, 0)
	v.add_child(env)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46, -34, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 40.0
	v.add_child(sun)
	var pose: Array = POSE.get(id, [22, 0, 0])
	var holder := Node3D.new()
	v.add_child(holder)
	var model: Node3D = load("res://assets/models/items/%s.glb" % id).instantiate()
	holder.add_child(model)
	model.rotation_degrees.y = pose[0]
	holder.rotation_degrees = Vector3(pose[2], 0, pose[1])
	var box := AABB()
	var first := true
	var cam := Camera3D.new()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	cam.rotation_degrees = Vector3(-24, 0, 0)
	v.add_child(cam)
	var look := cam.transform.basis.inverse()
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		if part != "" and String(m.name) != part:
			m.visible = false
			continue
		var to_cam := Transform3D(look, Vector3.ZERO) * holder.transform * model.transform * m.transform
		for s in m.mesh.get_surface_count():
			for p: Vector3 in m.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]:
				var q := to_cam * p
				if first:
					box = AABB(q, Vector3.ZERO)
					first = false
				else:
					box = box.expand(q)
	var mid := box.get_center()
	cam.position = cam.transform.basis * (Vector3(mid.x, mid.y, box.end.z + 2.0))
	cam.size = maxf(box.size.x, box.size.y) * 1.10
	cam.near = 0.05
	cam.far = box.size.z + 6.0
	return v
