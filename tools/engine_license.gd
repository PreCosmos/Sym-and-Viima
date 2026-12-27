extends SceneTree
## Writes down whose work the Godot engine is. That belongs into every game one gives away.
## godot --headless --path . --script tools/engine_license.gd -- to=build/windows/GODOT-LICENSE.txt


func _initialize() -> void:
	var to := "build/GODOT-LICENSE.txt"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("to="):
			to = a.trim_prefix("to=")
	var f := FileAccess.open(to, FileAccess.WRITE)
	f.store_line("This game runs on the Godot Engine (https://godotengine.org).\n\n%s\n" % Engine.get_license_text())
	f.store_line("The engine contains the work of others:\n")
	for c: Dictionary in Engine.get_copyright_info():
		f.store_line(c.name)
		for p: Dictionary in c.parts:
			f.store_line("    (c) %s: %s" % ["; ".join(p.copyright), p.license])
	var texts := Engine.get_license_info()
	for id: String in texts:
		f.store_line("\n\n--- %s ---\n\n%s" % [id, texts[id]])
	print("written")
	quit()
