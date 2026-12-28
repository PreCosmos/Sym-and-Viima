extends "res://tests/suite.gd"
## Reads every conversation the way the game would, and complains about anything
## that would go wrong on stage: people who do not exist, places nobody knows,
## gestures nobody can do, choices that lead nowhere, lines too long to read.
## Then it tells all of them, several times, to an audience of nobody.

const LONGEST := 200
const EMPTY_PLACES := ["lake", "shore", "light", "middle", "dawn"]
const INTERLUDES := ["walk", "mirror", "mud", "letters", "stow", "dance", "cave", "lakeside", "meet", "ask", "show", "sit", "any", "shadow", "sunflowers", "lead", "house"]
const LIGHTS := ["yes", "no", "again", "laugh", "confused", "danger", "shaken", "steady", "circle", "pieces", "climb", "off", "at"]
const SHOTS := {"auto": 2, "pair": 3, "two": 3, "over": 3, "close": 2, "on": 2, "wide": 2, "behind": 2, "at": 3, "drift": 2, "eyes": 1, "free": 1}

var clips := {}
var things := {}


class NobodysBox:
	var pick := 0
	func say(_line: Dictionary) -> void: pass
	func choose(texts: Array) -> int:
		pick += 1
		return (pick * 7 + texts.size()) % texts.size()
	func close() -> void: pass


func run() -> void:
	Playbook.reload()
	for p: String in Playbook.problems:
		ok(false, p)
	G.new_year(5)
	_titles()
	for talk: Dictionary in Playbook.everything():
		_read(talk.body, talk, {})
		for c: String in talk.when:
			_condition(c, talk, 0)
	_everybody_has_something_to_say()
	await _tell_everything()


# --- everything the game asks for by name -------------------------------------------------

func _titles() -> void:
	var want := ["the sundial", "bedtime", "at the door", "too late", "a sleeping animal", "your feet did", "Not That Cave", "By the Water", "The Dark Lake"]
	for b: Dictionary in Story.BEATS:
		want.append(b.tell)
	for id: String in Neighbours.ALL:
		want.append("animal " + id)
		want.append("knack " + id)
	for t: String in want:
		ok(Playbook.has(t), "there is a conversation called '%s'" % t)
	for b: Dictionary in Story.BEATS:                  # a missed scene is told behind a black curtain
		ok(Playbook.find(b.tell).get("body", []).any(func(n: Dictionary) -> bool:
			return n.t == "do" and (n.cmd == "fade" and String(n.rest).begins_with("in") or n.cmd == "play" and (String(n.rest).begins_with("meet ") or n.rest == "lakeside"))), "'%s' lifts the curtain by itself" % b.tell)
	for who: String in People.EVERYBODY:
		for how: String in ["love", "like", "other", "turnip"]:
			ok(Playbook.has("gift %s %s" % [who, how]) or Playbook.has("gift %s %s 1" % [who, how]) and Playbook.has("gift %s %s 2" % [who, how]), "%s has something to say about a gift (%s)" % [who, how])
	for id: String in Quests.ALL:
		for n in Quests.ALL[id].steps.size():
			ok(Playbook.has(Quests.title_of(id, n + 1)), "there is a conversation called '%s'" % Quests.title_of(id, n + 1))
	for t: Dictionary in Playbook.from_file("lake_show"):
		ok(Items.ALL.has(t.title.trim_prefix("show ")), "'%s' is about something that exists" % t.title)
	for d in range(1, Calendar.LAST_DAY + 1):           # the sky must let the story happen, and the frog must know about it
		if Story.keeps_dry(d):
			ok(not Calendar.sky(d) in ["rain", "storm"] or d == 11, "day %d is dry enough for what happens on it (%s)" % [d, Calendar.sky(d)])
	for s: Array in Story.SONG:
		ok(_is_set_somewhere(s[0]), "something sets the flag '%s' that the song waits for" % s[0])


func _is_set_somewhere(flag: String) -> bool:
	if flag == "vima_seen":
		return true
	for talk: Dictionary in Playbook.everything():
		if _sets(talk.body, flag):
			return true
	return false


func _sets(list: Array, flag: String) -> bool:
	for n: Dictionary in list:
		if n.t == "do" and n.cmd == "flag" and n.rest.get_slice(" ", 0) == flag:
			return true
		if n.t == "if" and (_sets(n.then, flag) or _sets(n.else, flag)):
			return true
		if n.t == "choose":
			for o: Dictionary in n.options:
				if _sets(o.body, flag):
					return true
	return false


# --- line by line ----------------------------------------------------------------------------

func _at(talk: Dictionary, line: int) -> String:
	return "%s.dlg:%d (%s)" % [talk.file, line, talk.title]


func _read(list: Array, talk: Dictionary, made: Dictionary) -> void:
	for n: Dictionary in list:
		var here := _at(talk, n.get("line", talk.line))
		match n.t:
			"say":
				ok(n.text.length() <= LONGEST, "%s: %d letters is a lot for one line" % [here, n.text.length()])
				ok(not "—" in n.text and not "–" in n.text and not "  " in n.text, "%s: dashes or double spaces" % here)
				ok(n.text.count("*") % 2 == 0, "%s: a * is missing its partner" % here)
				ok(n.text.count("\"") % 2 == 0, "%s: a quotation mark is missing its partner" % here)
				if n.clip != "":
					ok(_can(n.who, n.clip), "%s: %s cannot '%s'" % [here, n.who, n.clip])
			"do":
				_direction(n.cmd, n.rest.split(" ", false), n.rest, here, made)
			"if":
				_condition(n.cond, talk, n.line)
				_read(n.then, talk, made)
				_read(n.else, talk, made)
			"goto":
				ok(Playbook.has(n.to) or n.to == "end", "%s: goes on to '%s', which does not exist" % [here, n.to])
			"choose":
				ok(n.options.size() > 1, "%s: one choice is not a choice" % here)
				ok(n.options.size() <= 5, "%s: too many choices" % here)
				for o: Dictionary in n.options:
					ok(o.text.length() <= 90, "%s: '%s' is too long for a choice" % [here, o.text])
					if o.if != "":
						_condition(o.if, talk, n.line)
					_read(o.body, talk, made)


func _condition(cond: String, talk: Dictionary, line: int) -> void:
	var before := Playbook.problems.size()
	Playbook.holds(cond, "maya")
	ok(Playbook.problems.size() == before, "%s: %s" % [_at(talk, line), Playbook.problems[-1] if Playbook.problems.size() > before else ""])
	for bit in cond.split(" and ", false):
		var w := bit.strip_edges().trim_prefix("not ").trim_prefix("no ").split(" ", false)
		match w[0]:
			"has", "told": ok(Items.ALL.has(w[1]) or w[1] == "mirror", "%s: there is no '%s'" % [_at(talk, line), w[1]])
			"friend": ok(Neighbours.ALL.has(w[1]), "%s: there is no wild '%s'" % [_at(talk, line), w[1]])
			"hearts" when w.size() > 2: ok(w[1] in People.EVERYBODY, "%s: hearts for whom?" % _at(talk, line))
			"heard": ok(Playbook.has(" ".join(w.slice(1))), "%s: '%s' does not exist" % [_at(talk, line), bit])
			"flag": ok(_is_set_somewhere(w[1]) or w[1].begins_with("beat_") or w[1] in ["has_answers", "sown_first", "finished", "vima_seen"], "%s: nothing ever sets the flag '%s'" % [_at(talk, line), w[1]])
			"quest": ok(Quests.ALL.has(w[1]) and (w.size() < 3 or w[2].is_valid_int()), "%s: no quest '%s'" % [_at(talk, line), w[1]])
			"errand": ok(Errands.ALL.has(w[1]), "%s: no errand '%s'" % [_at(talk, line), w[1]])


func _someone(id: String, made: Dictionary) -> bool:
	return People.ALL.has(id) or Neighbours.ALL.has(id) or made.has(id)


func _place(words: String, made: Dictionary) -> bool:
	for how: String in ["near ", "beside ", "behind ", "left of ", "right of "]:
		if words.begins_with(how):
			var whom := words.trim_prefix(how).strip_edges().split(" ", false)
			return whom.size() in [1, 2] and _someone(whom[0], made) and (whom.size() == 1 or whom[1].is_valid_float())
	if words in EMPTY_PLACES:
		return true
	if "#" in words:
		var on := words.get_slice("#", 0)
		return made.has(on) and Village.about(str(made[on])).marks.has(words.get_slice("#", 1))
	if "," in words:
		var b := words.split(",")
		for x in b:
			if not x.strip_edges().is_valid_float():
				return false
		return b.size() in [2, 3, 4]
	if "/" in words or Village.has_mark(words):
		return Village.has_mark(words)
	return _someone(words, made)


func _can(who: String, clip: String) -> bool:
	if not clips.has(who):
		var list := []
		if Neighbours.ALL.has(who):
			var c := Critter.make(who)
			tree.root.add_child(c)
			list = Array(c.anim.get_animation_list())
			c.free()
		elif People.ALL.has(who):
			var a := Actor.make(People.looks(who), false)
			tree.root.add_child(a)
			list = Array(a.anim.get_animation_list())
			a.free()
		clips[who] = list
	return clip in clips[who]


func _thing(id: String) -> bool:
	if not things.has(id):
		things[id] = Items.ALL.has(id)
		for dir: String in ["items/", "village/", "nature/"]:
			things[id] = things[id] or ResourceLoader.exists("res://assets/models/%s%s.glb" % [dir, id.get_slice("@", 0)])
	return things[id]


func _numbers(w: PackedStringArray, from := 0) -> bool:
	for x in w.slice(from):
		if not x.is_valid_float():
			return false
	return true


func _direction(cmd: String, w: PackedStringArray, rest: String, here: String, made: Dictionary) -> void:
	var what := "%s [%s %s]" % [here, cmd, rest]
	ok(Stage.SEEN.has(cmd) or Stage.REMEMBERED.has(cmd), what + ": nobody knows this direction")
	match cmd:
		"give", "take", "shown": ok(Items.ALL.has(w[0]) or w[0] == "mirror", what + ": no such thing")
		"hearts": ok(w[0] in People.EVERYBODY and w[1].is_valid_int(), what)
		"coins", "rest", "hours", "clock", "wait": ok(w.size() == 1 and _numbers(w), what + ": wants a number")
		"quiet": ok(_numbers(w), what)
		"hour", "weather": ok(w[0] == "off" or (cmd == "hour" and w[0].is_valid_float() and (w.size() < 2 or w[1].trim_suffix("s").is_valid_float())) or Calendar.SKY_WORDS.has(w[0]) or w[0] == "moon", what)
		"place", "walk", "gather":
			var words := []
			for x in w.slice(1):
				if not x in ["run", "go", "slowly"]:
					words.append(x)
			ok(_someone(w[0], made) or w[0] in ["everybody", "invi"], what + ": who?")
			ok(_place(" ".join(words), made), what + ": where?")
		"turn", "look":
			ok(_someone(w[0], made), what + ": who?")
			var to := " ".join(w.slice(1))
			ok(to in ["away", "nobody", "nothing", "sky", "you"] and cmd == "look" or cmd == "turn" and to.is_valid_float() or _place(to, made), what + ": where?")
		"act", "pose":
			ok(_can(w[0], w[1]), what + ": %s cannot do that" % w[0])
			for x in w.slice(2):
				ok(x == "go" or (x.ends_with("s") and x.trim_suffix("s").is_valid_float()), what + ": '%s'?" % x)
		"feel": ok(People.ALL.has(w[0]) and Actor.MOODS.has(w[1]), what + ": no such mood")
		"hold": ok(People.ALL.has(w[0]) and (w[1] == "nothing" or _thing(w[1])), what + ": hold what?")
		"show", "hide", "leave", "seen", "reveal", "remove": ok(_someone(w[0], made) or w[0] == "everybody", what + ": who?")
		"follow": ok(_someone(w[0], made) and (w[1] == "nobody" or _someone(w[1], made)), what)
		"camera":
			ok(SHOTS.has(w[0]) and w.size() >= SHOTS[w[0]], what + ": no such shot")
			if w[0] in ["two", "over", "auto", "pair", "close", "on", "wide", "behind"]:
				ok(_someone(w[1], made), what + ": who?")
			if w[0] in ["two", "over", "pair"] or (w[0] == "auto" and w.size() > 2):
				ok(_someone(w[2], made), what + ": and who?")
			if w[0] == "at":
				ok(w[1].split(",").size() == 3 and w[2].split(",").size() == 3, what + ": wants x,y,z x,y,z")
			if w[0] == "drift":
				ok(w[1].split(",").size() == 3, what + ": wants x,y,z")
		"fade": ok(w[0] in ["in", "out", "white"], what)
		"light":
			ok(w[0] in LIGHTS, what + ": she has no light for that")
			if w[0] == "at":
				ok(_place(w[1], made), what + ": where?")
		"play": ok(w[0] in INTERLUDES, what + ": nobody knows how to play that")
		"snapshot": ok(Polaroids.CAPTIONS.has(w[0]), what + ": no words under that picture")
		"animal":
			ok(Neighbours.ALL.has(w[0]), what + ": who?")
			var last := w[-1]
			var place := " ".join(w.slice(1))
			if w.size() > 2 and _can(w[0], last):
				place = " ".join(w.slice(1, -1))
			ok(_place(place, made), what + ": where?")
		"put":
			ok(_thing(w[0]), what + ": put what?")
			ok(_place(w[1], made), what + ": where?")
			made[w[-1] if w.size() > 2 else w[0]] = w[0]
		"hang":
			ok(People.ALL.has(w[0]), what + ": who?")
			ok(_place(w[1], made), what + ": on what?")
		"carry": ok(People.ALL.has(w[0]) and (w[1] == "nothing" or _can(w[0], w[1])), what + ": cannot carry like that")
		"fireflies": ok(w[0] in ["rise", "off"] or w[0] == "around" and _someone(w[1], made), what)
		"comes": ok(w.size() > 1 and w[0] == "true" and People.ALL.has(w[1]), what)
		"melt": ok(People.ALL.has(w[0]) or made.has(w[0]), what)
		"ray": ok(w[0] == "off" or w.size() > 1 and People.ALL.has(w[0]), what)
		"heaven": ok(w[0] in ["on", "off"], what)
		"vision": ok(w[0] in ["wheels", "gone", "none"] or ResourceLoader.exists("res://assets/textures/visions/%s.png" % w[0]), what + ": nobody has drawn that")
		"skylight": ok(w.is_empty() or w[0].trim_suffix("s").is_valid_float(), what)
		"glow": ok((_someone(w[0], made) or made.has(w[0])) and w.size() == 2 and w[1].is_valid_float(), what)
		"bridge": ok(w[0] == "off" or w[0].is_valid_float() or w.size() > 1 and _someone(w[0], made) and _someone(w[1], made), what)
		"burst", "ring", "splash": ok(_place(rest, made), what + ": where?")
		"sound": ok(Sound.has(w[0]), what + ": nobody has ever heard that")
		"music": ok(w[0] == "off" or Sound.has_music(w[0]), what + ": the orchestra does not know that one")


# --- does anybody ever fall silent? ---------------------------------------------------------------

func _everybody_has_something_to_say() -> void:
	G.new_year(7)
	var news := {}
	for d in range(1, Calendar.LAST_DAY + 1):
		G.day = d
		for hour: float in [9.0, 19.0]:
			G.clock = hour
			for who: String in People.EVERYBODY:
				for i in 4:
					var t := Playbook.pick("people_" + who, who, 2)
					ok(not t.is_empty(), "day %d, %d o'clock: %s has nothing to say" % [d, hour, who])
					if t.is_empty():
						break
					G.heard[t.title.to_lower()] = d
					if not Playbook._is_small(t):
						news[who] = news.get(who, 0) + 1
	print("           news in a year without friends or story: %s" % news)


# --- once more, with feeling -------------------------------------------------------------------------

func _tell_everything() -> void:
	var teller := Teller.new()
	teller.stage = Stage.new()
	teller.box = NobodysBox.new()
	tree.root.add_child(teller.stage)
	tree.root.add_child(teller)
	var words := 0
	for turn in 6:
		G.new_year(turn + 1)
		G.day = 1 + turn * 11
		if turn % 2 == 1:
			for who: String in People.EVERYBODY:
				G.like(who, 500)
			for id: String in ["pear", "loaf", "apple", "tea"]:
				G.give(id, 5)
		for talk: Dictionary in Playbook.everything():
			await teller.tell(talk.title, "maya")
			ok(not teller.busy, "'%s' comes to an end" % talk.title)
	for talk: Dictionary in Playbook.everything():
		words += _count(talk.body)
	print("           %d conversations, %d words" % [Playbook.everything().size(), words])
	teller.stage.queue_free()
	teller.queue_free()


func _count(list: Array) -> int:
	var n := 0
	for x: Dictionary in list:
		match x.t:
			"say": n += x.text.split(" ", false).size()
			"if": n += _count(x.then) + _count(x.else)
			"choose":
				for o: Dictionary in x.options:
					n += o.text.split(" ", false).size() + _count(o.body)
	return n
