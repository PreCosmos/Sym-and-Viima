extends RefCounted
## What every test file starts from. ok(true or false, "what should be true").

var failed := 0
var checks := 0
var tree: SceneTree
var G: Node                    ## the Game autoload


func ok(what: bool, words: String) -> void:
	checks += 1
	if not what:
		failed += 1
		printerr("FAILED: " + words)


func run() -> void:
	pass
