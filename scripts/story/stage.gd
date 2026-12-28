class_name Stage
extends Node
## Carries out [stage directions]. This class knows the ones that change what the
## game remembers; world_stage.gd adds the ones one can see and hear.
##
## Both lists together are what the story test checks the dialogue files against.

const REMEMBERED := {
	"give": "item [how many]", "take": "item [how many]", "flag": "name [value]", "unflag": "name", "hearts": "person points", "coins": "how many (may be negative)",
	"rest": "strength", "fact": "a sentence for the songbook", "hours": "how many pass", "clock": "hour of the day", "shown": "item 1|2|3", "knack": "name", "errand": "id", "today": "name",
}
const SEEN := {
	"wait": "seconds", "place": "who where", "walk": "who where [run] [go]", "turn": "who whom|where", "look": "who whom|where|away", "act": "who clip [go] [3s]", "pose": "who clip",
	"feel": "who mood", "hold": "who item|nothing [left]", "show": "who [seconds]", "hide": "who [seconds]", "seen": "who", "reveal": "who (one of the Invi, for everybody to see)", "camera": "kind ...", "fade": "out|in|white [seconds]",
	"light": "yes|no|again|laugh|confused|danger|shaken|steady|off", "sound": "name", "music": "name", "quiet": "[seconds]", "title": "big words | small words", "caption": "words",
	"snapshot": "name", "animal": "who where [clip]", "put": "item where [name]", "hang": "who thing#hook (their lantern goes from the hand to the hook)", "remove": "name", "burst": "where", "splash": "where", "ring": "where", "play": "name of an interlude", "hour": "sun hour for the light only, or off",
	"weather": "sky for this scene, or off", "follow": "who whom|nobody", "ride": "who whom", "gather": "everybody|invi where", "leave": "who|everybody",
	"carry": "who clip|nothing (their arms stay full, whatever else they do)", "fireflies": "rise | around who | off", "comes": "true who 5s", "melt": "who|name (what is in their hands, or a thing by its name, turns into sunlight)",
	"glow": "who|name energy (of a lantern)", "heaven": "on|off", "vision": "wheels|thrones|hills|handles|gone|none", "skylight": "2.4s", "bridge": "who who | off | 0.4 (how bright)", "ray": "who x,z | off (from the mirror in their hands)",
}

var world: World                        ## null in tests
var log: Array = []


func begin(_talk: Dictionary, _who: String) -> void:
	pass


func end() -> void:
	pass


func before_line(_node: Dictionary) -> void:
	pass


func after_line(_node: Dictionary) -> void:
	pass


func perform(cmd: String, rest: String) -> void:
	log.append([cmd, rest])
	var w := rest.split(" ", false)
	match cmd:
		"give": Game.present(w[0], int(w[1]) if w.size() > 1 else 1)
		"take": Game.take(w[0], int(w[1]) if w.size() > 1 else 1)
		"flag": Game.set_flag(w[0], w[1] if w.size() > 1 else true)
		"unflag": Game.set_flag(w[0], false)
		"hearts": Game.like(w[0], int(w[1]))
		"coins":
			if int(w[0]) >= 0:
				Game.earn(int(w[0]))
			else:
				Game.pay(-int(w[0]))
		"rest": Game.rest(float(w[0]))
		"fact": Game.learn_fact(rest)
		"hours": Game.pass_hours(float(w[0]))
		"clock": Game.clock = float(w[0])
		"shown": Game.shown[w[0]] = int(w[1]) - 1
		"knack": Game.learn(w[0])
		"errand": Game.errands[w[0]] = "done"
		"today": Game.used[w[0]] = Game.day
		_:
			await _seen(cmd, rest, w)


## Everything else needs a world to happen in.
func _seen(cmd: String, _rest: String, _w: PackedStringArray) -> void:
	if not SEEN.has(cmd):
		push_error("Nobody knows the stage direction [%s]" % cmd)
