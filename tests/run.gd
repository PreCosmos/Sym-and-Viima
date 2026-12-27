extends SceneTree
## Runs the tests. All of them, or the ones you name:
##
## godot --headless --path . --script tests/run.gd
## godot --headless --path . --script tests/run.gd -- rules story


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var names := OS.get_cmdline_user_args()
	if names.is_empty():
		for f in DirAccess.get_files_at("res://tests"):
			if f.begins_with("test_") and f.ends_with(".gd"):
				names.append(f.trim_prefix("test_").trim_suffix(".gd"))
	var bad := 0
	for n in names:
		var suite: RefCounted = load("res://tests/test_%s.gd" % n).new()
		suite.tree = self
		suite.G = root.get_node("Game")
		var t := Time.get_ticks_msec()
		await suite.run()
		print("%-10s %4d checks, %d failed, %d ms" % [n, suite.checks, suite.failed, Time.get_ticks_msec() - t])
		bad += suite.failed
	quit(1 if bad else 0)
