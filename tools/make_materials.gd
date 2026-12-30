extends SceneTree
## Writes the shared materials in res://materials.
## Run: godot --headless --path . --script tools/make_materials.gd

# Points on the year: 0 = first day of autumn, 0.25 winter, 0.5 spring, 0.75 summer.
# The last number is how many leaves are on the branches.
const YEAR := {
	"oak": [[0.0, "a3ac47", 1.0], [0.035, "cda53c", 1.0], [0.075, "e08f31", 1.0], [0.13, "da6a2b", 1.0], [0.20, "b8502b", 0.72], [0.25, "8f4a30", 0.10],
		[0.28, "7a4634", 0.0], [0.49, "a8c65c", 0.0], [0.55, "b6db66", 0.75], [0.62, "8ecb54", 1.0],
		[0.78, "57a84c", 1.0], [0.92, "69a748", 1.0], [0.97, "83a948", 1.0], [1.0, "a3ac47", 1.0]],
	"maple": [[0.0, "d9803a", 1.0], [0.035, "e2562f", 1.0], [0.11, "d63d2f", 1.0], [0.19, "a52b34", 0.66], [0.24, "7f2c33", 0.06],
		[0.28, "6f2f33", 0.0], [0.49, "c0a85a", 0.0], [0.54, "c9d768", 0.70], [0.62, "93cd5a", 1.0],
		[0.78, "5fae50", 1.0], [0.92, "7fae4c", 1.0], [0.965, "b7a240", 1.0], [1.0, "d9803a", 1.0]],
	"birch": [[0.0, "dfc247", 1.0], [0.06, "f8cd3e", 1.0], [0.15, "f2ae35", 0.85], [0.22, "cf8a35", 0.18], [0.26, "a06a34", 0.0],
		[0.48, "bfe07a", 0.0], [0.53, "cdea82", 0.65], [0.62, "a5da6c", 1.0], [0.78, "7cc25a", 1.0],
		[0.93, "a0bf4f", 1.0], [1.0, "dfc247", 1.0]],
	"pear": [[0.0, "a9b04a", 1.0], [0.08, "e08a3c", 1.0], [0.18, "c8483c", 0.75], [0.245, "8f3a34", 0.10], [0.27, "7a4038", 0.0],
		[0.49, "ffeef0", 0.0], [0.525, "fff4f3", 1.0], [0.64, "ffeaec", 1.0], [0.68, "b2dd70", 1.0],
		[0.78, "62b054", 1.0], [0.93, "7fae4a", 1.0], [1.0, "a9b04a", 1.0]],
	"cherry": [[0.0, "b5a04a", 1.0], [0.07, "e07a38", 1.0], [0.16, "c23e3c", 0.8], [0.235, "86343c", 0.10], [0.26, "7a4038", 0.0],
		[0.49, "ffdbe4", 0.0], [0.53, "ffcfdb", 1.0], [0.70, "ffc3d4", 1.0], [0.748, "ffd0da", 1.0], [0.757, "f4dcc8", 0.85], [0.766, "bfdc86", 0.95], [0.785, "a0d068", 1.0],
		[0.83, "62b054", 1.0], [0.93, "7fae4a", 1.0], [1.0, "b5a04a", 1.0]],
	"pine": [[0.0, "3f8163", 1.0], [0.25, "3b7568", 1.0], [0.5, "48906a", 1.0], [0.75, "419264", 1.0], [1.0, "3f8163", 1.0]],
	"willow": [[0.0, "c8c25a", 1.0], [0.08, "ebcb50", 1.0], [0.18, "d8a544", 0.65], [0.245, "a77f3f", 0.12], [0.27, "8c7040", 0.0],
		[0.46, "cfe07e", 0.0], [0.51, "d6e986", 0.7], [0.62, "add870", 1.0], [0.78, "86c263", 1.0],
		[0.93, "a5bf55", 1.0], [1.0, "c8c25a", 1.0]],
	"bush": [[0.0, "8fae4e", 1.0], [0.10, "c79a40", 1.0], [0.19, "a08a44", 1.0], [0.26, "5f7f4c", 1.0], [0.35, "4b7652", 1.0], [0.47, "557f50", 1.0],     # holly, more or less
		[0.54, "95cc62", 1.0], [0.65, "79bf57", 1.0], [0.80, "54a450", 1.0], [1.0, "8fae4e", 1.0]],
	"fern": [[0.0, "a3a548", 1.0], [0.10, "c98f3c", 1.0], [0.22, "93693f", 0.7], [0.30, "7a6248", 0.45], [0.47, "7a6c4c", 0.45],
		[0.54, "a3d562", 0.9], [0.65, "74bd58", 1.0], [0.80, "4fa150", 1.0], [1.0, "a3a548", 1.0]],
	"reed": [[0.0, "c0b860", 1.0], [0.12, "d6b865", 1.0], [0.25, "cbb27c", 1.0], [0.47, "c2ad7a", 0.9], [0.56, "a9cf6c", 1.0],
		[0.80, "74b75a", 1.0], [1.0, "c0b860", 1.0]],
	"lily": [[0.0, "7fae54", 1.0], [0.12, "b0a04c", 0.8], [0.22, "8d7a4a", 0.2], [0.26, "7a6a48", 0.0], [0.50, "93cf72", 0.0],
		[0.58, "86cb6c", 0.9], [0.78, "5cb063", 1.0], [1.0, "7fae54", 1.0]],
	"waterlily": [[0.0, "ffe6f0", 0.9], [0.06, "f2cfd8", 0.0], [0.62, "ffe3ee", 0.0], [0.70, "ffeaf3", 1.0], [0.95, "ffdfea", 1.0], [1.0, "ffe6f0", 0.9]],
	"bloom_red": [[0.0, "e0523f", 0.9], [0.10, "c8433c", 0.7], [0.19, "a03a38", 0.0], [0.54, "e8604a", 0.0], [0.60, "ea5a48", 0.8], [0.70, "ee5544", 1.0], [0.92, "e85a42", 1.0], [1.0, "e0523f", 0.9]],
	"bloom_gold": [[0.0, "f2b33a", 1.0], [0.12, "e09a34", 0.8], [0.20, "b8803a", 0.0], [0.52, "ffd65a", 0.0], [0.57, "ffd85c", 0.8], [0.70, "ffcf4a", 1.0], [0.92, "f8bd3e", 1.0], [1.0, "f2b33a", 1.0]],
	"bloom_blue": [[0.0, "8a7ad0", 0.9], [0.11, "7f6cc0", 0.7], [0.20, "6a5aa0", 0.0], [0.53, "8aa2ee", 0.0], [0.59, "7f98ec", 0.9], [0.72, "7a86e6", 1.0], [0.92, "8a80da", 1.0], [1.0, "8a7ad0", 0.9]],
	"bloom_white": [[0.0, "f6eee0", 0.8], [0.10, "ecdcc8", 0.6], [0.18, "d8c4b0", 0.0], [0.50, "ffffff", 0.0], [0.55, "ffffff", 0.9], [0.72, "fffaf2", 1.0], [0.92, "fbf3e6", 1.0], [1.0, "f6eee0", 0.8]],
	"grass": [[0.0, "93b957", 1.0], [0.06, "aebb56", 1.0], [0.14, "c9ae58", 1.0], [0.21, "b39358", 1.0], [0.28, "a0946f", 1.0],
		[0.46, "97a066", 1.0], [0.54, "a3d560", 1.0], [0.66, "8ccd58", 1.0], [0.80, "6dbb54", 1.0], [0.93, "7fbb54", 1.0], [1.0, "93b957", 1.0]],
}
# Which picture, and what makes this plant's leaves special.
const LEAVES := {
	"leaves_oak": ["oak", "leaf_oak", {"spread": 0.7}],
	"leaves_maple": ["maple", "leaf_maple", {"drawing": 0.50, "spread": 0.6}],
	"leaves_birch": ["birch", "leaf_birch", {"sway": 0.22, "through": 0.75}],
	"leaves_pear": ["pear", "leaf_blossom", {"spread": 0.20}],
	"leaves_cherry": ["cherry", "leaf_blossom", {"spread": 0.12}],
	"leaves_pine": ["pine", "leaf_needles", {"sway": 0.10, "through": 0.15, "drawing": 0.75, "spread": 0.0, "ridge": 1.0}],
	"leaves_willow": ["willow", "leaf_willow", {"sway": 0.42, "through": 0.75, "spread": 0.2}],
	"leaves_bush_willow": ["willow", "leaf_bush", {"spread": 0.2}],
	"leaves_bush": ["bush", "leaf_bush", {"sway": 0.08, "snow_from": 0.3}],
	"leaves_fern": ["fern", "leaf_fern", {"sway": 0.10, "through": 0.7}],
	"leaves_reed": ["reed", "", {"sway": 0.30, "drawing": 0.0, "spread": 0.2}],
	"leaves_lily": ["lily", "", {"sway": 0.0, "drawing": 0.0, "spread": 0.2, "through": 0.0}],
	"leaves_waterlily": ["waterlily", "", {"sway": 0.0, "drawing": 0.0, "spread": 0.2, "through": 0.3}],
	"leaves_bloom_red": ["bloom_red", "", {"sway": 0.05, "drawing": 0.0, "spread": 0.1, "through": 0.4}],
	"leaves_bloom_gold": ["bloom_gold", "", {"sway": 0.05, "drawing": 0.0, "spread": 0.1, "through": 0.4}],
	"leaves_bloom_blue": ["bloom_blue", "", {"sway": 0.05, "drawing": 0.0, "spread": 0.1, "through": 0.4}],
	"leaves_bloom_white": ["bloom_white", "", {"sway": 0.05, "drawing": 0.0, "spread": 0.1, "through": 0.4}],
}
# from, full, fading, gone on the year line (0..4, autumn first; past 4 wraps), patch seed, patch size
const FLOWERS := {
	"daisy": [Vector4(2.25, 2.6, 3.7, 4.15), 1.0, 0.60], "poppy": [Vector4(2.8, 3.1, 3.6, 3.9), 2.0, 0.50],
	"bell": [Vector4(2.1, 2.35, 2.9, 3.2), 3.0, 0.56], "butter": [Vector4(2.2, 2.5, 3.5, 3.9), 4.0, 0.58],
	"aster": [Vector4(3.6, 3.9, 4.45, 4.8), 5.0, 0.64], "snowdrop": [Vector4(1.5, 1.75, 2.05, 2.3), 6.0, 0.56],
}


func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://materials")
	if "faces" in OS.get_cmdline_user_args():
		_faces()
		quit()
		return
	for f in DirAccess.get_files_at("res://materials"):       # leftovers from older versions
		if f.begins_with("leaves_") or f.begins_with("year_"):
			DirAccess.remove_absolute("res://materials/" + f)
	var outline := _shader("outline", {"smooth_uv2": true})
	_save(outline, "outline")
	_inked("toon", {})
	_inked("bark", {"strokes": 0.42, "stroke_size": 0.9, "rim": 0.12, "drift": 0.85, "skin": load("res://assets/textures/skin_bark.webp"), "skinned": 0.85})
	_inked("wall", {"strokes": 0.16, "stroke_size": 0.30, "rim": 0.0, "softness": 0.02})
	_save(_shader("toon", {}), "toon_plain")
	_inked("wood", {"strokes": 0.12, "grain": 0.42, "rim": 0.16})
	_inked("thatch", {"strokes": 0.10, "grain": 0.62, "rim": 0.10})
	_save(_shader("toon", {"strokes": 0.10, "rim": 0.12, "sway": 0.16, "snow_take": 0.6}), "crop")
	_save(_shader("toon", {"strokes": 0.10, "rim": 0.12, "sway": 0.16, "snow_take": 0.8, "withers": 1.0}), "weed")
	_save(_shader("toon", {"strokes": 0.06, "rim": 0.10, "sway": 0.10, "glow": 0.10, "snow_take": 0.0}), "petal")
	_save(_shader("toon", {"strokes": 0.07, "rim": 0.12, "sway": 0.07, "snow_take": 0.0}), "sunflower")
	_save(_shader("toon", {"strokes": 0.04, "rim": 0.06, "sway": 0.07, "glow": 0.16, "softness": 0.10, "snow_take": 0.0}), "sun_petal")
	_inked("gold", {"strokes": 0.06, "rim": 1.0, "glow": 0.22, "snow_take": 0.0})
	_save(_shader("pool", {}), "pool")
	_inked("rock", {"strokes": 0.34, "stroke_size": 0.30, "snow_take": 0.0, "rim": 0.05})
	_save(_shader("toon", {"lit": 1.15, "snow_take": 0.0, "strokes": 0.10, "room": 1.0}), "window")
	_save(_shader("toon", {"lit": 1.9, "snow_take": 0.0, "strokes": 0.0, "lamp_tone": Color("ffd07a")}), "lamp")
	_save(_shader("toon", {"glow": 0.35, "rim": 0.8, "strokes": 0.10, "snow_take": 0.0}), "crystal")
	_save(_shader("glass", {}), "pane")
	_save(_shader("mirror", {"noise": load("res://assets/textures/noise.png")}), "mirror_glass")
	_save(_shader("toon", {"glow": 2.2, "snow_take": 0.0, "strokes": 0.0}), "glow")
	_people()

	for id: String in YEAR:
		var g := Gradient.new()
		var offsets := PackedFloat32Array()
		var colors := PackedColorArray()
		for p: Array in YEAR[id]:
			offsets.append(p[0])
			colors.append(Color(Color(p[1] as String), p[2]))
		g.offsets = offsets
		g.colors = colors
		var tex := GradientTexture1D.new()
		tex.gradient = g
		tex.width = 512
		_save(tex, "year_" + id)
	for id: String in LEAVES:
		var params := {"ramp": load("res://materials/year_%s.tres" % LEAVES[id][0])}
		if LEAVES[id][1] != "":
			params["leaf_tex"] = _tex(LEAVES[id][1])
		params.merge(LEAVES[id][2])
		_save(_shader("leaves", params), id)

	_save(_shader("ground", {"skin": load("res://assets/textures/skin_cliff.webp"), "skinned": 0.7}), "ground")
	_save(_shader("grass", {"reach": 28.0}), "grass")
	_save(_shader("grass", {"reach": 28.0}), "grass_near")
	_save(_shader("grass", {"reach": 64.0, "starts": 25.0}), "grass_mid")
	_save(_shader("grass", {"reach": 150.0, "starts": 58.0, "tall": 1.15}), "grass_far")
	_save(_shader("flower", {}), "flower")
	for id: String in FLOWERS:
		_save(_shader("flower", {"weeks": FLOWERS[id][0], "patch_seed": FLOWERS[id][1], "patch_size": FLOWERS[id][2]}), "flower_" + id)
	_save(_shader("water", {}), "water")
	_save(_shader("stream", {}), "stream")
	_save(_shader("sky", {"clouds_near": _tex("clouds_near"), "clouds_far": _tex("clouds_far"), "noise": _tex("noise")}), "sky")
	print("materials written")
	quit()


func _inked(id: String, params: Dictionary) -> void:
	var m := _shader("toon", params)
	m.next_pass = load("res://materials/outline.tres")
	_save(m, id)


## Skin, hair, fabrics, thread and painted eyes. See art/blender/characters.py for
## which part of a person uses which name.
func _people() -> void:
	var line := _shader("outline_actor", {})
	_save(line, "outline_actor")
	var hair_line := _shader("outline_actor", {"width": 1.5, "keep": 0.5, "is_hair": true})
	_save(hair_line, "outline_hair")
	var noise := load("res://assets/textures/noise.png")
	var parts := {
		"skin": ["cloth", {"edge_tint": Color("ff9c80"), "edge_width": 0.030, "softness": 0.012, "turn": 0.42, "occlusion": 0.55, "rim": 0.26}],
		"cloth": ["cloth", {"weave": _tex("weave_linen"), "weave_amount": 0.10, "edge_tint": Color("ffb58c"), "turn": 0.50}],
		"wool": ["cloth", {"weave": _tex("weave_wool"), "weave_amount": 0.16, "weave_scale": 11.0, "edge_tint": Color("ffa070")}],
		"leather": ["cloth", {"weave": _tex("weave_hide"), "weave_amount": 0.09, "weave_scale": 11.0, "gloss": 0.16, "gloss_size": 0.90, "edge_tint": Color("e88a5c")}],
		"fur": ["cloth", {"weave": _tex("weave_wool"), "weave_amount": 0.07, "weave_scale": 9.0, "edge_tint": Color("ff9a6a"), "turn": 0.46, "rim": 0.34}],
		"eye": ["cloth", {"gloss": 0.35, "gloss_size": 0.9, "rim": 0.0, "occlusion": 0.0}],
		"metal": ["cloth", {"gloss": 0.9, "gloss_size": 0.82, "edge_tint": Color("ffa040"), "rim": 0.8}],
		"hair": ["hair", {"noise": noise, "edge_tint": Color("d98a80"), "occlusion": 0.5}],
		"hair_core": ["hair", {"noise": noise, "edge_tint": Color("d98a80"), "occlusion": 0.6, "shine_amount": 0.0, "strands": 0.4}],
		"strand": ["strand", {"edge_tint": Color("d98a80"), "occlusion": 0.6, "softness": 0.07, "edge_width": 0.10}],
		"trim_sun": ["trim", {"motif": _tex("motif_sun"), "thread": Color("eca62f"), "edge_tint": Color("ffb58c")}],
		"trim_leaf": ["trim", {"motif": _tex("motif_leaf"), "thread": Color("e6cf86"), "edge_tint": Color("d99a70")}],
		"trim_plain": ["trim", {"motif": _tex("motif_stitch"), "thread": Color("b58a4e"), "gloss": 0.0, "edge_tint": Color("ffb58c")}],
		"trim_diamond": ["trim", {"motif": _tex("motif_diamond"), "thread": Color("f3e3b8"), "edge_tint": Color("d99a70")}],
		"trim_wave": ["trim", {"motif": _tex("motif_wave"), "thread": Color("dff0f2"), "edge_tint": Color("a0a0d8")}],
	}
	for id: String in parts:
		var m := _shader(parts[id][0], parts[id][1])
		if not id.begins_with("trim") and not id in ["hair_core", "strand"]:
			m.next_pass = load("res://materials/%s.tres" % ("outline_hair" if id == "hair" else "outline_actor"))
		_save(m, id)
	_save(_shader("cloth", {"rim": 0.0, "occlusion": 0.0}), "brow")
	_save(_shader("cloth", {"rim": 0.0, "occlusion": 0.0, "forward": 0.075}), "brow_front")      # Sym: brows show through the fringe
	var face_line := _shader("outline_actor", {"use_normal": true, "width": 1.7})
	_save(face_line, "outline_face")
	_faces()
	_unseen()


func _faces() -> void:
	for f in DirAccess.get_files_at("res://assets/textures/faces"):
		if f.ends_with("_iris.png"):
			var who := f.trim_suffix("_iris.png")
			var tex := func(k: String) -> Texture2D: return load("res://assets/textures/faces/%s_%s.png" % [who, k])
			var face := _shader("face", {"line_sheet": tex.call("line"), "mask_sheet": tex.call("mask"), "iris_tex": tex.call("iris"),
				"edge_tint": Color("ff9c80"), "edge_width": 0.030, "softness": 0.012, "turn": 0.42, "rim": 0.22})
			if ResourceLoader.exists("res://assets/textures/faces/%s_shade.png" % who):
				face.set_shader_parameter("shade_map", tex.call("shade"))
			var place: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/textures/faces/%s.json" % who)) \
					if FileAccess.file_exists("res://assets/textures/faces/%s.json" % who) else {}
			for k: String in place:
				face.set_shader_parameter(k + "_at", Vector3(place[k][0], place[k][1], place[k][2]))
			face.next_pass = load("res://materials/outline_face.tres")
			_save(face, "face_" + who)
			if who == "vima":
				var params := {"is_face": true, "noise": _tex("noise"), "line_sheet": tex.call("line"), "mask_sheet": tex.call("mask"), "iris_tex": tex.call("iris")}
				for k in ["eye_at", "mouth_at"]:
					params[k] = face.get_shader_parameter(k)
				_veil("invi_face", params)


func _unseen() -> void:
	var noise := _tex("noise")
	var elun := {"fade_from": 0.45, "fade_to": -0.35, "line": 1.35, "bend": 0.028, "water": 0.3, "floors": 1.0}
	var elun_gold := elun.merged({"cool": Color("ffdf9a"), "warm": Color("ffeec4")})
	_save(_shader("invi_strand", {}), "invi_strand")
	for f: Array in [["invi", {}], ["invi_brow", {"stroke": 1.0, "bend": 0.0}], ["invi_hair", {"hair": 1.0}], ["invi_mirror", {"fade_from": -8.0, "fade_to": -9.0, "line": 1.9, "bend": 0.012, "cool": Color("ffd98a"), "warm": Color("fff0c0"), "water": 0.0}], ["invi_glass", {"fade_from": -8.0, "fade_to": -9.0, "line": 0.6, "bend": 0.012, "warm": Color("fff0c0"), "water": 0.0, "sheen": 1.0}], ["invi_stone", elun], ["invi_gold", elun_gold]]:
		var params := {"noise": noise}
		params.merge(f[1])
		_veil(f[0], params)


func _veil(id: String, params: Dictionary) -> void:
	var show := _shader("invi", params)
	show.render_priority = 1
	_save(show, id + "_show")
	var veil := _shader("invi", params.merged({"veil": true}))
	veil.next_pass = load("res://materials/%s_show.tres" % id)
	_save(veil, id)


func _tex(id: String) -> Texture2D:
	return load("res://assets/textures/%s.png" % id)


func _shader(id: String, params: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/%s.gdshader" % id)
	for k: String in params:
		m.set_shader_parameter(k, params[k])
	return m


func _save(res: Resource, id: String) -> void:
	res.resource_name = id
	var path := "res://materials/%s.tres" % id
	var err := ResourceSaver.save(res, path)
	if err != OK:
		push_error("Could not save %s (%d)" % [path, err])
	res.take_over_path(path)
