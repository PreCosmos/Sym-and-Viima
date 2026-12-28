class_name Playbook
## Reads the conversations in dialogue/*.dlg. They look like a screenplay:
##
##     === Thea and the second cup ===
##     when: spring, hearts 2, evening
##
##     [camera two sym thea]
##     Thea (soft): Sit. No, the other chair. That one is taken.
##     - By whom?
##         Thea (sly): By whom, he says. Good grammar. Maya's doing.
##     - (sit in the other chair)
##         Thea: There. Was that difficult?
##     if flag knows_oru:
##         Sym: Good evening, Oru.
##     else:
##         Sym looks at the empty chair. It is a very specific kind of empty.
##     > Thea says good night
##
## "Name (mood, gesture): words" is somebody talking. [square brackets] are stage
## directions, listed in stage.gd. "- words" is something Sym can choose, and the
## lines indented under it happen if he does. "> title" goes on to another
## conversation. A line with no name is the narrator. # starts a remark.
##
## `when:` says when it may happen, see holds() below. Every conversation happens
## once, unless it says "daily" or "always".

const DIR := "res://dialogue/"

static var _all := {}
static var _by_file := {}
static var problems: PackedStringArray = []


static func ready() -> void:
	if not _all.is_empty():
		return
	for f in ResourceLoader.list_directory(DIR) if not DirAccess.dir_exists_absolute(DIR) else DirAccess.get_files_at(DIR):
		if f.ends_with(".dlg"):
			_read(f)


static func reload() -> void:
	_all.clear()
	_by_file.clear()
	problems.clear()
	ready()


static func has(title: String) -> bool:
	ready()
	return _all.has(title.to_lower())


static func find(title: String) -> Dictionary:
	ready()
	return _all.get(title.to_lower(), {})


## All conversations in one file, in the order they were written.
static func from_file(id: String) -> Array:
	ready()
	return _by_file.get(id, [])


static func everything() -> Array:
	ready()
	return _all.values()


# --- reading -------------------------------------------------------------------

static func _read(file: String) -> void:
	var id := file.trim_suffix(".dlg")
	_by_file[id] = []
	var talk := {}
	var stack := []                          # [indent, list that lines at this depth go to]
	var n := 0
	for raw in FileAccess.get_file_as_string(DIR + file).split("\n"):
		n += 1
		var line := raw.replace("    ", "\t").rstrip(" \t\r")
		var words := line.strip_edges()
		if words == "" or words.begins_with("#"):
			continue
		var where := "%s:%d" % [file, n]
		if words.begins_with("===") and words.ends_with("===") and words.length() > 6:
			talk = {"title": words.trim_prefix("===").trim_suffix("===").strip_edges(), "file": id, "line": n, "when": [], "body": []}
			var key: String = talk.title.to_lower()
			if _all.has(key):
				problems.append("%s there are two conversations called '%s'" % [where, talk.title])
			_all[key] = talk
			_by_file[id].append(talk)
			stack = [[0, talk.body]]
			continue
		if talk.is_empty():
			problems.append("%s this line comes before the first === title ===" % where)
			continue
		if words.begins_with("when:") and talk.body.is_empty():
			for w in words.trim_prefix("when:").split(",", false):
				talk.when.append(w.strip_edges())
			continue
		var depth := 0
		while depth < line.length() and line[depth] == "\t":
			depth += 1
		while stack.size() > 1 and depth < stack[-1][0]:
			stack.pop_back()
		var list: Array = stack[-1][1]
		if depth > stack[-1][0]:
			var last: Dictionary = list[-1] if not list.is_empty() else {}
			match last.get("t", ""):
				"choose": list = last.options[-1].body
				"if": list = last.else if last.get("in_else", false) else last.then
				_:
					problems.append("%s this line is indented, but nothing above it opens a block" % where)
			stack.append([depth, list])
		_line(words, list, where, n)


static var _speaker := RegEx.create_from_string("^([A-Z?][A-Za-z? ]{0,24}?)(?: \\(([^)]*)\\))?: (.+)$")


static func _line(words: String, list: Array, where: String, n: int) -> void:
	if words.begins_with("[") and words.ends_with("]"):
		var parts := words.substr(1, words.length() - 2).split(" ", false, 1)
		list.append({"t": "do", "cmd": parts[0], "rest": parts[1] if parts.size() > 1 else "", "line": n})
	elif words.begins_with("- "):
		var text := words.substr(2)
		var cond := ""
		if text.begins_with("{") and "}" in text:           # - {has pear} Offer a pear
			cond = text.get_slice("}", 0).substr(1)
			text = text.get_slice("}", 1).strip_edges()
		var last: Dictionary = list[-1] if not list.is_empty() else {}
		if last.get("t", "") != "choose":
			last = {"t": "choose", "options": [], "line": n}
			list.append(last)
		last.options.append({"text": text, "if": cond, "body": []})
	elif words.begins_with("if ") and words.ends_with(":"):
		list.append({"t": "if", "cond": words.substr(3).trim_suffix(":"), "then": [], "else": [], "line": n})
	elif words == "else:":
		if list.is_empty() or list[-1].t != "if":
			problems.append("%s 'else:' without an 'if'" % where)
		else:
			list[-1].in_else = true
	elif words.begins_with("> "):
		list.append({"t": "goto", "to": words.substr(2).strip_edges(), "line": n})
	else:
		var m := _speaker.search(words)
		var who := People.by_name(m.get_string(1)) if m else ""
		if m and who != "":
			var how := m.get_string(2).split(",", false)
			var say := {"t": "say", "who": who, "text": m.get_string(3), "mood": "", "clip": "", "line": n}
			for h in how:
				h = h.strip_edges()
				if Actor.MOODS.has(h):
					say.mood = h
				else:
					say.clip = h
			list.append(say)
		else:
			if m and m.get_string(1).split(" ").size() == 1:
				problems.append("%s who is '%s'?" % [where, m.get_string(1)])
			list.append({"t": "say", "who": "", "text": words, "mood": "", "clip": "", "line": n})


# --- when may it happen? -----------------------------------------------------------

## Conditions, separated by commas in `when:` and by "and" in `if`:
##   autumn winter spring summer · day 12 · day 3-9 · from 5 · until 20 · after 30 (days of the year, 1..56)
##   sun rain storm snow grey · voice (she can answer) · morning day evening night · clock 17 (or later) · before 9.5
##   hearts 2 (of the person talking) · hearts thea 3 · life 6 · friend pear · knack rill
##   flag x · no flag x · has pear · has pear 3 · coins 50 · heard <title> · told apple
##   quest crow (finished) · quest crow 2 (at least two steps of it are done)
##   today x (something that [today x] has marked since this morning)
##   daily always once soon · random 0.3
static func holds(cond: String, who := "") -> bool:
	for bit in cond.split(" and ", false):
		if not _one(bit.strip_edges(), who):
			return false
	return true


static func _one(c: String, who: String) -> bool:
	if c.begins_with("not "):
		return not _one(c.substr(4), who)
	if c.begins_with("no "):
		return not _one(c.substr(3), who)
	var w := c.split(" ", false)
	var clock: float = Game.clock
	match w[0]:
		"autumn", "winter", "spring", "summer":
			return Game.season() == ["autumn", "winter", "spring", "summer"].find(w[0])
		"day" when w.size() > 1:
			if "-" in w[1]:
				return Game.day >= int(w[1].get_slice("-", 0)) and Game.day <= int(w[1].get_slice("-", 1))
			return Game.day == int(w[1])
		"from":
			return Game.day >= int(w[1])
		"until":
			return Game.day <= int(w[1])
		"after":
			return Game.day > int(w[1])
		"sun":
			return Game.lid() < 0.6
		"rain", "storm", "snow", "grey":
			return Game.sky() == w[0] or (w[0] == "rain" and Game.is_wet())
		"voice":
			return Game.has_voice()
		"morning", "day", "evening", "night":
			return Calendar.part_of_day(clock) == w[0]
		"clock":
			return clock >= float(w[1])
		"before":
			return clock < float(w[1])
		"hearts":
			return Game.heart_level(who) >= int(w[1]) if w.size() == 2 else Game.heart_level(w[1]) >= int(w[2])
		"life":
			return Game.life() >= int(w[1])
		"friend":
			return Game.friends.has(w[1])
		"friends":
			return Game.friends.size() >= int(w[1])
		"knack":
			return Game.has_knack(w[1])
		"flag":
			if w.size() > 2:
				return str(Game.flags.get(w[1], "")) == w[2]
			return Game.flag(w[1])
		"has":
			return Game.count(w[1]) >= (int(w[2]) if w.size() > 2 else 1)
		"coins":
			return Game.money >= int(w[1])
		"errand":
			return Game.errands.get(w[1], "") == "done"
		"quest":                                 # quest crow: all done. quest crow 2: at least two steps of it
			return Quests.stage(w[1]) >= int(w[2]) if w.size() > 2 else Quests.is_done(w[1])
		"today":
			return Game.used.get(w[1], 0) == Game.day
		"told":
			return Game.shown.has(w[1]) if w.size() == 2 else str(Game.shown.get(w[1], -1)) == str(int(w[2]) - 1)
		"heard":
			return Game.heard.has(c.substr(6).to_lower())
		"daily", "always", "once", "soon", "urgent":
			return true
		"never":                                 # only by way of "> title"
			return false
		"random":
			return randf() < float(w[1])
	problems.append("nobody knows the condition '%s'" % c)
	return false


static func may_happen(talk: Dictionary, who := "") -> bool:
	var last: int = Game.heard.get(talk.title.to_lower(), 0)
	if last > 0 and not "always" in talk.when:
		if not "daily" in talk.when or last == Game.day:
			return false
	for c: String in talk.when:
		if not holds(c, who):
			return false
	return true


static func _is_small(talk: Dictionary) -> bool:
	return "always" in talk.when or "daily" in talk.when


## The best thing somebody has to say right now: urgent things first, then news
## that only fits today, then anything not said yet, then small talk.
static func pick(file: String, who := "", most := 99) -> Dictionary:
	var best := {}
	var best_score := -1000.0
	var said := 0                             # news they have told today already
	for talk: Dictionary in from_file(file):
		if Game.heard.get(talk.title.to_lower(), 0) == Game.day and not _is_small(talk) and not "urgent" in talk.when:
			said += 1
	for talk: Dictionary in from_file(file):
		if talk.when.is_empty() and talk.body.is_empty() or "never" in talk.when or not may_happen(talk, who):
			continue
		if said >= most and not _is_small(talk) and not "urgent" in talk.when:
			continue                          # the rest can wait until tomorrow
		var score := 0.0
		if "urgent" in talk.when:
			score += 100.0
		if "always" in talk.when:
			score -= 20.0
		elif "daily" in talk.when:
			score -= 10.0
		for c: String in talk.when:
			if c.begins_with("day ") and not "-" in c:
				score += 12.0
			elif c.begins_with("flag") or c.begins_with("day ") or c.begins_with("friend") or c.begins_with("told") or c.begins_with("errand") or c.begins_with("quest"):
				score += 6.0
			elif c.begins_with("hearts"):
				score += 3.0
			elif not c in ["daily", "always", "once"]:
				score += 2.0
		score += hash([talk.title, Game.day, Game.seed]) % 100 * 0.015
		if score > best_score:
			best_score = score
			best = talk
	return best
