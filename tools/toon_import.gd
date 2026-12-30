@tool
extends EditorScenePostImport
## Runs on every .glb in the project (set as the default scene import script).
##
## 1. Swaps each Blender material for res://materials/<same name>.tres.
## 2. Stores smoothed normals so that ink outlines stay closed around hard edges:
##    in UV2 for scenery, in TANGENT for people (tangents bend with the body).
## 3. Takes hair, skirts and eyebrows out of the animations, because springs and
##    expressions move those while the game runs.
##
## A model made by hand in Blender works too: name its material "toon" and paint
## it with a colour attribute.

const DIR := "res://materials/"

## Surfaces of a painted model without the cuts, by material. See art/blender/painting.py
var _far := {}


func _post_import(scene: Node) -> Object:
	_far = {}
	var far := scene.find_child("painted_far*", true, false) as MeshInstance3D
	if far:
		for s in far.mesh.get_surface_count():
			_far[far.mesh.surface_get_material(s).resource_name] = far.mesh.surface_get_arrays(s)
		far.get_parent().remove_child(far)
		far.free()
	_visit(scene)
	return scene


func _visit(node: Node) -> void:
	if node is MeshInstance3D and node.mesh is ArrayMesh:
		node.mesh = _convert(node.mesh)
	elif node is AnimationPlayer:
		_free_springs(node)
	for child in node.get_children():
		_visit(child)


func _convert(mesh: ArrayMesh) -> ArrayMesh:
	var out := ImporterMesh.new()
	var art := get_source_file().get_basename() + "_paint.webp"
	var painting: Texture2D = load(art) if ResourceLoader.exists(art) else null
	var bodies := false
	var strands := false
	var leaves := false
	var corners := 0
	for s in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(s)
		var skinned: bool = arrays[Mesh.ARRAY_BONES] != null and arrays[Mesh.ARRAY_BONES].size() > 0
		var source := mesh.surface_get_material(s)
		var id := source.resource_name if source else "toon"
		corners += (arrays[Mesh.ARRAY_INDEX] as PackedInt32Array).size()
		leaves = leaves or id.begins_with("leaves")
		if skinned:
			bodies = true
			arrays[Mesh.ARRAY_TANGENT] = _face_axis(arrays) if id.begins_with("face_") else _along_strands(arrays) if id == "strand" else _surface_directions(arrays)
		else:
			arrays[Mesh.ARRAY_TEX_UV2] = _smooth_normals(arrays)
		var path := DIR + id + ".tres"
		var mat := source
		if ResourceLoader.exists(path):
			mat = load(path)
			if painting and mat is ShaderMaterial and _is_painted(arrays, (mat as ShaderMaterial).shader.resource_path.get_file()):
				mat = mat.duplicate()
				(mat as ShaderMaterial).set_shader_parameter("painting", painting)
				(mat as ShaderMaterial).set_shader_parameter("painted", 1.0)
		else:
			push_warning("No material %s, keeping the imported one" % path)
		var simpler := {}
		if id == "strand":
			simpler = _fewer_strands(arrays)
		elif not _far.is_empty():
			simpler = _uncut(arrays, _far[id]) if id in _far else _simpler(arrays)
		out.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays, [], simpler, mat, id, mesh.surface_get_format(s) & (Mesh.ARRAY_FORMAT_CUSTOM_MASK << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT))
		strands = strands or id == "strand"
	# Far away, everything gets simpler by itself. Only trees bring their own simple versions (*_far.glb).
	if strands or not _far.is_empty():
		pass
	elif bodies or corners > 1800 and not (leaves and "/nature/" in get_source_file()):
		out.generate_lods(60.0, 25.0, [])
	var baked := out.get_mesh()
	baked.resource_name = mesh.resource_name
	return baked


func _simpler(arrays: Array) -> Dictionary:
	var one := ImporterMesh.new()
	one.add_surface(Mesh.PRIMITIVE_TRIANGLES, arrays)
	one.generate_lods(60.0, 25.0, [])
	var out := {}
	for l in one.get_surface_lod_count(0):
		out[one.get_surface_lod_size(0, l)] = one.get_surface_lod_indices(0, l)
	return out


## The uncut surface joins the cut one, and only shows from some steps away: when 15 mm are about a pixel.
func _uncut(arrays: Array, far: Array) -> Dictionary:
	far[Mesh.ARRAY_TEX_UV2] = _smooth_normals(far)
	var before: int = arrays[Mesh.ARRAY_VERTEX].size()
	var levels := _simpler(far)
	var out := {0.015: far[Mesh.ARRAY_INDEX]}
	for size: float in levels:
		out[maxf(size, 0.016 + out.size() * 0.001)] = levels[size]
	var most: int = arrays[Mesh.ARRAY_INDEX].size()
	for size: float in out.keys():
		if out[size].size() >= most:             # not simpler at all: this surface was hardly cut
			out.erase(size)
			continue
		most = out[size].size()
		var index: PackedInt32Array = out[size].duplicate()
		for i in index.size():
			index[i] += before
		out[size] = index
	for k in Mesh.ARRAY_MAX:
		if k != Mesh.ARRAY_INDEX and arrays[k] != null:
			var all: Variant = arrays[k]
			all.append_array(far[k])
			arrays[k] = all
	return out


## art/blender/painting.py marks what no side of the sheet can see with a negative UV.
## People keep it in a set of its own, see art/blender/dressing.py.
func _is_painted(arrays: Array, shader: String) -> bool:
	if shader in ["cloth.gdshader", "trim.gdshader"]:
		return arrays[Mesh.ARRAY_CUSTOM0] != null
	if shader != "toon.gdshader" or arrays[Mesh.ARRAY_TEX_UV] == null:
		return false
	for uv: Vector2 in arrays[Mesh.ARRAY_TEX_UV]:
		if uv.x < -0.5:
			return true
	return false


func _smooth_normals(arrays: Array) -> PackedVector2Array:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var sums := {}
	for i in verts.size():
		var key := Vector3i((verts[i] * 4000.0).round())
		sums[key] = sums.get(key, Vector3.ZERO) + normals[i]
	var out := PackedVector2Array()
	out.resize(verts.size())
	for i in verts.size():
		var n: Vector3 = sums[Vector3i((verts[i] * 4000.0).round())]
		out[i] = _fold(n.normalized() if n.length() > 0.001 else normals[i])
	return out


## Octahedral encoding, undone by unfold() in outline.gdshader.
func _fold(n: Vector3) -> Vector2:
	n /= absf(n.x) + absf(n.y) + absf(n.z)
	var e := Vector2(n.x, n.y)
	if n.z < 0.0:
		e = Vector2((1.0 - absf(n.y)) * (1.0 if n.x >= 0.0 else -1.0),
				(1.0 - absf(n.x)) * (1.0 if n.y >= 0.0 else -1.0))
	return e * 0.5 + Vector2(0.5, 0.5)


## Faces need to know which way the head points, to slide the fringe's shadow.
func _face_axis(arrays: Array) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	for i in arrays[Mesh.ARRAY_VERTEX].size():
		out.append_array([1.0, 0.0, 0.0, 1.0])
	return out


## For every distance the same hairs, only fewer of them. UV.x counts them.
func _fewer_strands(arrays: Array) -> Dictionary:
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var out := {}
	for l: Array in [[0.0046, 2], [0.0080, 4], [0.0140, 9]]:
		var some := PackedInt32Array()
		for t in range(0, index.size(), 3):
			if (int(uv[index[t]].x) * 7) % (l[1] as int) == 0:
				some.append_array([index[t], index[t + 1], index[t + 2]])
		if some.size() > 0:
			out[l[0]] = some
	return out


## Collapse the edges of a ribbon onto the same centre line. The shader opens
## it toward the camera after skinning. Reconstructing the edges from the soft
## lighting normal instead would twist the ribbon as it turns away.
func _along_strands(arrays: Array) -> PackedFloat32Array:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var widths: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	var pairs := PackedInt32Array()
	pairs.resize(verts.size())
	pairs.fill(-1)
	for t in range(0, index.size(), 3):
		for k in 3:
			var a := index[t + k]
			var b := index[t + (k + 1) % 3]
			if uv[a].y == uv[b].y:
				pairs[a] = b
				pairs[b] = a
				break
	for i in verts.size():
		var j := pairs[i]
		if j > i:
			var mid := (verts[i] + verts[j]) * 0.5
			verts[i] = mid
			verts[j] = mid
			# A negative sign distinguishes centred guides from older imports.
			widths[i].x = -absf(widths[i].x)
			widths[j].x = -absf(widths[j].x)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV2] = widths
	var sums := PackedVector3Array()
	sums.resize(verts.size())
	for t in range(0, index.size(), 3):
		for k in 3:
			var a := index[t + k]
			var b := index[t + (k + 1) % 3]
			if uv[a].x == uv[b].x:
				var way := (verts[b] - verts[a]).normalized() * signf(uv[b].y - uv[a].y)
				sums[a] += way
				sums[b] += way
				break
	var out := PackedFloat32Array()
	out.resize(verts.size() * 4)
	for i in verts.size():
		var n := sums[i].normalized()
		out[i * 4] = n.x
		out[i * 4 + 1] = n.y
		out[i * 4 + 2] = n.z
		out[i * 4 + 3] = 1.0
	return out


func _surface_directions(arrays: Array) -> PackedFloat32Array:
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var keys: Array[Vector3i] = []
	keys.resize(verts.size())
	for i in verts.size():
		keys[i] = Vector3i((verts[i] * 8000.0).round())
	var sums := {}
	for t in range(0, index.size(), 3):
		var a := verts[index[t]]
		var n := (verts[index[t + 2]] - a).cross(verts[index[t + 1]] - a)
		for k in 3:
			var key := keys[index[t + k]]
			sums[key] = sums.get(key, Vector3.ZERO) + n
	var out := PackedFloat32Array()
	out.resize(verts.size() * 4)
	for i in verts.size():
		var n: Vector3 = sums.get(keys[i], Vector3.ZERO)
		n = n.normalized() if n.length_squared() > 1e-20 else normals[i]
		out[i * 4] = n.x
		out[i * 4 + 1] = n.y
		out[i * 4 + 2] = n.z
		out[i * 4 + 3] = 1.0
	return out


## Godot has already turned "walk_loop" into a repeating clip called "walk".
func _free_springs(player: AnimationPlayer) -> void:
	for id in player.get_animation_list():
		var clip := player.get_animation(id)
		for t in range(clip.get_track_count() - 1, -1, -1):
			var bone := String(clip.track_get_path(t).get_concatenated_subnames())
			if bone.begins_with("Hair") or bone.begins_with("Brow"):
				clip.remove_track(t)
