class_name Teller
extends Node
## Performs a conversation from the playbook: one line, choice or stage direction
## after the other. `stage` does the directions and `box` shows the words. Tests
## use a bare Stage and a box that answers by itself.

signal finished(title: String)

var stage: Stage
var box: Object                         ## needs say(line), choose(texts) and close()
var busy := false
var now := {}                           ## the conversation being told
var _next := ""
var _halt := false


func tell(title: String, who := "") -> void:
	var talk := Playbook.find(title)
	if talk.is_empty():
		push_error("There is no conversation called '%s'" % title)
		return
	busy = true
	_halt = false
	while not talk.is_empty() and not _halt:
		now = talk
		_next = ""
		Game.heard[talk.title.to_lower()] = Game.day
		await stage.begin(talk, who)
		await _perform(talk.body, who)
		talk = Playbook.find(_next) if _next != "" else {}
		if talk.is_empty() and _next != "" and _next != "end":
			push_error("%s goes on to '%s', which does not exist" % [now.title, _next])
	await box.close()
	await stage.end()
	busy = false
	finished.emit(now.title)


func stop() -> void:
	_halt = true


func _perform(list: Array, who: String) -> void:
	for node: Dictionary in list:
		if _halt or _next != "":
			return
		match node.t:
			"say":
				await stage.before_line(node)
				await box.say(node)
				await stage.after_line(node)
			"do":
				await stage.perform(node.cmd, node.rest)
			"if":
				await _perform(node.then if Playbook.holds(node.cond, who) else node.else, who)
			"goto":
				_next = node.to
			"choose":
				var open: Array = node.options.filter(func(o: Dictionary) -> bool: return o.if == "" or Playbook.holds(o.if, who))
				if open.is_empty():
					continue
				var texts := []
				for o: Dictionary in open:
					texts.append(o.text)
				var i: int = await box.choose(texts)
				if _halt:
					return
				await _perform(open[i].body, who)
