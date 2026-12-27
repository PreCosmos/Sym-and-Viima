extends SceneTree
## Compiles every script and shader in the project and reports problems.
## godot --headless --path . --script tools/check_scripts.gd


## Shaders don't say whether they are broken, they only complain. So somebody has to listen.
class Ears extends Logger:
	var heard := false

	func _log_error(_function: String, _file: String, _line: int, _code: String, _why: String, _editor: bool, kind: int, _traces: Array[ScriptBacktrace]) -> void:
		heard = heard or kind == ERROR_TYPE_SHADER


func _initialize() -> void:
	var ears := Ears.new()
	OS.add_logger(ears)
	var bad := 0
	var seen := {"gd": 0, "gdshader": 0}
	for f in _find("res://"):
		var kind := f.get_extension()
		if f.ends_with("check_scripts.gd") or not seen.has(kind):
			continue
		seen[kind] += 1
		ears.heard = false
		var s := load(f)
		if s is Shader:
			(s as Shader).get_shader_uniform_list()       # it is only compiled once somebody asks for something
		var fine := s != null and not ears.heard
		if s is GDScript:
			fine = (s as GDScript).can_instantiate() or (s as GDScript).is_abstract()
		if not fine:
			print("BROKEN ", f)
			bad += 1
	OS.remove_logger(ears)
	print("%d scripts and %d shaders checked, %d broken" % [seen.gd, seen.gdshader, bad])
	quit(1 if bad else 0)


func _find(dir: String) -> PackedStringArray:
	var out := PackedStringArray()
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with(".") and d not in ["art", "docs", "build"]:
			out.append_array(_find(dir.path_join(d)))
	for f in DirAccess.get_files_at(dir):
		out.append(dir.path_join(f))
	return out
