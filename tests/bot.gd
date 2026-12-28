extends Node
## Plays the whole year by itself, the way a busy player would: it digs, sows and
## waters with Sym's own hands, buys and sells through the real counters, builds
## homes for the animals, talks to everybody, follows every goal and goes to bed.
##
## godot --headless --path . -- --test do=orders.txt        with the order:  year 1 56
##
## Whatever it cannot do, it says out loud (BOT:), and nothing it does is a shortcut
## unless the word `help` stands next to it.

const CROPS := [["turnip", "carrot", "sage"], ["wintermint", "leek"], ["peas", "chamomile", "strawberry"], ["tomato", "corn", "lavender"]]
const LOVES := {"maya": "sage", "father": "loaf", "ilo": "feather", "thea": "lavender", "doro": "pumpkin", "kass": "crystal", "petra": "copper", "rhea": "yarn"}

var world: World
var tried := {}                            ## answers given so far, so that it does not run in circles
var complaints := 0
var _said := {}
var _choosing := 0.0
var step := ""                             ## what it is up to, for the complaints
var _doing := ""
var _since := 0.0


func _process(delta: float) -> void:
	var now := "%d %s %s %s" % [Game.day, world.teller.now.get("title", ""), world.box._text.text, step]
	_since = 0.0 if now != _doing else _since + delta
	if now != _doing:                                       # the same words, again and again?
		_said[now] = _said.get(now, 0) + 1
		if _said[now] in [25, 100, 400]:
			complain("goes round in circles (%d times). %s  [%s]  %s" % [_said[now], step, state(), world.box._text.text])
	_doing = now
	if _since > 420.0:
		_since = 0.0
		complain("nothing has happened for a while. %s  [%s]  last words: %s" % [step, state(), world.box._text.text])
	if not (world.telling or world.teller.busy):
		return
	var box := world.box
	_choosing = _choosing + delta if box._list.visible else 0.0
	if box._list.visible and not box._buttons.is_empty():
		if _choosing < 0.4:                                 # nobody reads that fast
			return
		_choosing = 0.0
		var best := 0
		for i in box._buttons.size():
			if tried.get(box._buttons[i].text, 0) < tried.get(box._buttons[best].text, 0):
				best = i
		var words: String = box._buttons[best].text
		tried[words] = tried.get(words, 0) + 1
		box._picked.emit(best)
	else:
		box.push()


func complain(text: String) -> void:
	complaints += 1
	print("BOT: day %d, %.1f o'clock: %s" % [Game.day, Game.clock, text])


## Waits until something is so, and complains if it never is.
func until(what: Callable, words: String, seconds := 60.0) -> bool:
	var t := 0.0
	while not what.call():
		await get_tree().process_frame
		t += get_process_delta_time()
		if t > seconds:
			complain("waited %d s for: %s  [%s]" % [seconds, words, state()])
			return false
	return true


func state() -> String:
	return "telling %s '%s' busy %s awake %s free %s working %s leading %s open %s veil %.1f sym %s" % [world.telling, world.teller.now.get("title", ""), world.teller.busy, world.awake, world.player.free, world.player.working,
		world.interludes.leading, world.screens.is_open(), world.veil.color.a, world.player.global_position.round()]


func ready_() -> bool:
	if world.screens.is_open() and not world.telling:        # a counter somebody opened for him
		world.screens.shut()
	return await until(func() -> bool: return world.can_act() and not world.story._playing, "being allowed to act", 240.0)


func go(p: Vector3, look := Vector3.ZERO) -> void:
	world.player.appear(Land.on(p), Actor.yaw_to(p, look) if look != Vector3.ZERO else 0.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	await get_tree().process_frame
	await get_tree().process_frame                       # the first one comes before anybody has looked again


func hold(id: String) -> bool:
	for i in Game.POCKETS:
		if Game.bag[i] != null and Game.bag[i].id == id:
			if i > 9:
				Game.swap(i, 9)
				i = 9
			Game.choose(i)
			return true
	return false


# --- the year ------------------------------------------------------------------------------------------------

func play(from: int, to: int) -> void:
	world.interludes.hands_free = true
	world.cave.hands_free = true
	world.box.speed = 60.0
	Engine.max_fps = 0
	Engine.time_scale = 12.0
	Engine.max_physics_steps_per_frame = 32
	seed(5)
	var began := Time.get_ticks_msec()
	var folder := Game.save_path.get_base_dir()
	if from > 1:                                           # goes on from the morning an earlier run has kept
		DirAccess.copy_absolute(folder.path_join("morning_%d.save" % from), Game.save_path)
		if not Game.load_game() or Game.day != from:
			push_error("There is no morning of day %d to go on from." % from)
			return
	else:
		Game.new_year(4711)
	await world.wake_up()
	while Game.day <= to:
		var t := Time.get_ticks_msec()
		var d := Game.day
		_said.clear()
		if Game.peek().get("day", 0) == d:
			DirAccess.copy_absolute(Game.save_path, folder.path_join("morning_%d.save" % d))
		elif d > 1:
			complain("this morning has not been saved")
		_check_the_memory()
		await _live()
		print("DAY %2d %-32s %4d coins %3.0f strength  %2d in the garden  %d friends  hearts %s  open %s  %.1f s" % [d, Calendar.title(d), Game.money, Game.strength, Game.garden.values().filter(func(g: Dictionary) -> bool: return g.crop != "").size(),
			Game.friends.size(), "".join(People.EVERYBODY.map(func(w: String) -> String: return str(Game.heart_level(w)))) + ", %d favours" % Quests.done().size(), world.story._open().map(func(b: Dictionary) -> String: return b.id), (Time.get_ticks_msec() - t) / 1000.0])
		if d == Calendar.LAST_DAY:
			break
		await _to_bed()
		if not await until(func() -> bool: return Game.day == d + 1 and world.awake and not world.telling, "the next morning", 400.0):
			return
	print("QUESTS %d of %d done, unfinished: %s" % [Quests.done().size(), Quests.ALL.size(), Quests.ALL.keys().filter(func(q: String) -> bool: return not Quests.is_done(q))])
	print("YEAR done in %.0f s, %d complaints, %d conversations heard, %d of %d story beats, stats %s" % [(Time.get_ticks_msec() - began) / 1000.0, complaints, Game.heard.size(),
		Story.BEATS.filter(func(b: Dictionary) -> bool: return Game.flag("beat_" + b.id)).size(), Story.BEATS.size(), Game.stats])


## What is written down has to come back exactly as it was.
func _check_the_memory() -> void:
	var before: Dictionary = Game.to_dict().duplicate(true)
	Game.save_game(Game.save_path + ".check")
	var after: Dictionary = Game.peek(Game.save_path + ".check")
	for k: String in before:
		if before[k] != after.get(k):
			complain("'%s' is not the same after saving: %s / %s" % [k, str(before[k]).left(120), str(after.get(k)).left(120)])


func _live() -> void:
	await ready_()
	for what: Callable in [_look_at_every_page, _garden, _story, _people, _quests, _gather, _build, _animals, _errands, _story, _knacks]:
		step = what.get_method()
		await what.call()
	if Game.clock < 18.6:
		Game.clock = 18.6
		await _story()
	if Game.day == Calendar.LAST_DAY:                      # nobody sleeps tonight
		Game.clock = 20.7
		await until(func() -> bool: return Game.flag("finished"), "the end", 900.0)


func _to_bed() -> void:
	await ready_()
	if Game.day % 5 == 0:                                  # stays up too late now and then
		Game.clock = 23.95
		return
	await go(Village.mark("home/door") + Vector3(0, 0, 0.5), Village.mark("home/door"))
	Game.clock = maxf(Game.clock, 21.0)
	await get_tree().process_frame
	await world.helper.bed()


# --- the story -----------------------------------------------------------------------------------------------

func _story() -> void:
	for _i in 12:
		await ready_()
		var open := world.story._open().filter(func(b: Dictionary) -> bool: return not b.at in ["dawn", "night"] and (Game.day < Calendar.LAST_DAY or b.id != "garden_night"))
		if open.is_empty():
			return
		var did := false
		for b: Dictionary in open:
			var from: float = float(b.at.get_slice(" ", 1)) if b.at.begins_with("hour") else b.get("from", 0.0)
			if from > Game.clock:
				if from < 18.5 or Game.clock > 17.0 or b.day < Game.day:
					Game.clock = from + 0.05
				else:
					continue
			if b.has("ask") and not Playbook.holds(b.ask):
				await _make_true(b)
				if not Playbook.holds(b.ask):
					continue
			if world.villagers.has(b.at):
				var v: Villager = world.villagers[b.at]
				if v.inside:
					Game.clock = clampf(Game.clock, 9.0, 16.5)       # help: too early, or too late
				await until(func() -> bool: return not v.inside, "%s to come out for '%s'" % [b.at, b.tell], 30.0)
				await go(v.actor.global_position + Vector3(0, 0, 1.2), v.actor.global_position)
				var spot: Dictionary = world.helper.find_spot("")
				if not spot.has("words") or not People.called(b.at) in spot.words:
					complain("cannot talk to %s for '%s': %s" % [b.at, b.tell, spot.get("words", "nothing there")])
				await world.talk_to(b.at)
			elif not b.at.begins_with("hour"):
				var p: Vector3 = world.story._where(b)
				await go(p + Vector3(0.6, 0, 0.4), p)
			await until(func() -> bool: return world.story.is_done(b.id), "'%s' to happen" % b.tell, 60.0)
			await ready_()
			did = true
			break
		if not did:
			return


func _make_true(b: Dictionary) -> void:
	match b.id:
		"first_bed": await _garden()
		"cough_done", "answers": await _people()
	if "voice" in b.ask and not Game.has_voice():
		if Game.clock > 17.0 or Game.clock < 9.0:
			Game.clock = 9.0                                 # help
		if not Game.has_voice():
			complain("'%s' wants her voice, and there is none on day %d (%s)" % [b.tell, Game.day, Game.sky()])


# --- a farmer's day ----------------------------------------------------------------------------------------------

func _garden() -> void:
	var beds: Array[Vector2i] = []
	for x in range(50, 56):
		for z in [19, 20]:
			beds.append(Vector2i(x, z))
	if Game.day == 1:
		beds = beds.slice(0, 4)
	Game.rest(100.0)                                       # help
	for t in beds:
		await _tend(t)


func _tend(t: Vector2i) -> void:
	var stand := Garden.middle(t) + Vector3(0, 0, 0.95)
	for _k in 5:
		await ready_()
		await go(stand, Garden.middle(t))
		if world.helper.target != t:
			complain("stands before %s and aims at %s: sym %s, turned %.2f, player %.2f, top %s, staged %s" % [t, world.helper.target, world.player.global_position, world.player.actor.rotation.y, world.player.rotation.y, world.player.actor.top_level, world.player.staged])
			return
		var g: Dictionary = Game.garden.get(t, {})
		if Game.debris.has(t) or g.is_empty():
			hold("hoe")
		elif Game.is_ripe(t):
			var spot: Dictionary = world.helper.find_spot("")
			if spot.get("words", "") != "Harvest":
				complain("ripe %s, but offered: %s" % [g.crop, spot.get("words", "nothing")])
				return
			_make_room()
			var n: int = Game.stats.get("harvested", 0)
			spot.do.call()
			await _work()
			if Game.stats.get("harvested", 0) <= n:
				complain("nothing came out of the ground at %s" % t)
				return
			continue
		elif g.crop == "":
			if not hold(await _a_seed()):
				return
		elif not g.wet and Game.sky() != "rain":
			if Game.can <= 0:
				Game.can = Game.CAN_HOLDS                      # help
			hold("hoe")
			if world.helper.fitting("hoe") != "watering_can":
				complain("the hand does not reach for the watering can")
				hold("watering_can")
		else:
			return
		await get_tree().process_frame
		var before := [Game.debris.get(t, ""), Game.garden.get(t, {}).duplicate()]
		if world.helper.use_words(Game.held()) == "":
			complain("no words for %s on %s (%s)" % [Game.held(), t, before])
		world.helper.use_hand()
		await _work()
		if [Game.debris.get(t, ""), Game.garden.get(t, {})] == before:
			complain("%s (%s) did nothing to %s (%s, strength %.0f, can %d) %s" % [Game.held(), world.helper.fitting(Game.held()), t, before, Game.strength, Game.can, state()])
			return


func _work() -> void:
	await get_tree().process_frame
	await until(func() -> bool: return not world.player.working, "the end of the work", 12.0)


func _a_seed() -> String:
	var list: Array = CROPS[Game.season()]
	var crop: String = list[Game.day % list.size()]
	for id: String in list:
		if Game.count(_seed_of(id)) > 0:
			return _seed_of(id)
	if Shops.open("kass"):
		if Game.money < 60:
			Game.earn(200)                                   # help
		await _press("kass", Items.called(_seed_of(crop)), "coins", 4)
	if Game.count(_seed_of(crop)) == 0:
		_make_room()
		Game.give(_seed_of(crop), 4)                         # help
	return _seed_of(crop)


func _seed_of(crop: String) -> String:
	for id: String in Items.ALL:
		if Items.ALL[id].kind == "seed" and Items.ALL[id].get("crop", "") == crop:
			return id
	return ""


## Opens a counter and presses the button that belongs to a certain thing.
func _press(who: String, thing: String, button: String, times := 1) -> bool:
	_make_room(thing)
	world.screens.trade(who)
	await get_tree().process_frame
	var ok := false
	for i in times:
		var b := _button_near(world.screens, thing, button)
		if b == null or b.disabled:
			break
		b.pressed.emit()
		ok = true
		await get_tree().process_frame
		await get_tree().process_frame
	if not ok:
		complain("%s does not let one press '%s' for %s" % [who, button, thing])
	world.screens.shut()
	await until(func() -> bool: return not world.screens.is_open(), "the counter to close", 5.0)
	return ok


func _button_near(root: Node, thing: String, button: String) -> Button:
	for l: Label in root.find_children("*", "Label", true, false):
		if l.text == thing and l.is_visible_in_tree():
			var row: Node = l
			for _i in 4:
				row = row.get_parent()
				var all := row.find_children("*", "Button", true, false).filter(func(b: Button) -> bool: return button in b.text)
				if not all.is_empty():
					return all[0]
	return null


func _look_at_every_page() -> void:
	if Game.day % 7 != 1:
		return
	for what: Callable in [world.screens.satchel, world.screens.songbook, world.screens.board, world.screens.crate, world.screens.bench, world.screens.brew, world.screens.menu, world.screens.settings, world.screens.keys,
			world.screens.songbook.bind("her"), world.screens.songbook.bind("people"), world.screens.songbook.bind("wild"), world.screens.songbook.bind("song"), world.screens.songbook.bind("quests"), world.screens.songbook.bind("pictures")]:
		what.call()
		await get_tree().process_frame
		await get_tree().process_frame
		if not world.screens.is_open():
			complain("%s did not open" % what)
		world.screens.shut()
		await until(func() -> bool: return not world.screens.is_open(), "%s to close" % what, 5.0)
	for who: String in Shops.ALL:
		if Shops.open(who):
			world.screens.trade(who)
			await get_tree().process_frame
			world.screens.shut()
			await until(func() -> bool: return not world.screens.is_open(), "the shop of %s to close" % who, 5.0)


# --- other people --------------------------------------------------------------------------------------------------

func _people() -> void:
	for who: String in People.EVERYBODY:
		for k in 3:
			await ready_()
			var v: Villager = world.villagers[who]
			if v.inside or v.busy:
				break
			if not world.has_news(who) and k > 0:
				break
			await go(v.actor.global_position + Vector3(0.3, 0, 1.2), v.actor.global_position)
			await world.talk_to(who)
			await ready_()
			if world.screens.is_open():
				world.screens.shut()
				await until(func() -> bool: return not world.screens.is_open(), "the counter to close", 5.0)
	if Game.day % 3 == 0:
		for who: String in LOVES:
			var v: Villager = world.villagers[who]
			if Game.can_gift(who) and not v.inside and not v.busy:
				_make_room()
				Game.give(LOVES[who])                              # help
				await go(v.actor.global_position + Vector3(0.3, 0, 1.2), v.actor.global_position)
				await world.give_to(who, LOVES[who])
				await ready_()


## Does whatever anybody has asked for, step by step, until nothing more can be done today.
func _quests() -> void:
	for _i in 60:
		var did := false
		for id: String in Quests.running():
			await ready_()
			var s := Quests.next(id)
			if (s.get("ask", "") as String).begins_with("clock"):
				Game.clock = maxf(Game.clock, float(s.ask.get_slice(" ", 1)) + 0.05)
			for k: String in Quests.needs(s):
				if Game.count(k) < int(Quests.needs(s)[k]):
					_make_room()
					Game.give(k, int(Quests.needs(s)[k]) - Game.count(k))      # help
			if not Quests.is_ready(id):                            # or somebody is ill in bed
				continue
			var n := Quests.stage(id)
			if s.at == "spot":
				world.favours.refresh()
				var p := Quests.place(id)
				await go(p + Vector3(0, 0, 0.7), p)
				var spot: Dictionary = world.helper.find_spot("")
				if spot.get("words", "") != s.words:
					complain("quest %s %d: wants '%s', but offered: %s at %s" % [id, n, s.words, spot.get("words", "nothing"), p.round()])
					continue
				spot.do.call()
			else:
				var who := Quests.who(s)
				var v: Villager = world.villagers[who]
				if v.inside or v.busy:
					Game.clock = clampf(Game.clock, 9.6, 14.0 if Game.is_wet() else 18.4)           # help: when it rains they go home at three, and Pim is in bed by seven
					if not await until(func() -> bool: return not v.inside and not v.busy, "%s to come out for quest %s" % [who, id], 30.0):
						continue
				await go(v.actor.global_position + Vector3(0.3, 0, 1.2), v.actor.global_position)
				if Quests.waiting_for(who) != id:                    # the same person may want something else first
					await world.talk_to(who)
					did = true
					continue
				await world.talk_to(who)
			await until(func() -> bool: return Quests.stage(id) != n or Quests.is_done(id), "quest %s to go on from step %d" % [id, n], 90.0)
			did = true
		if not did:
			return


func _errands() -> void:
	for id: String in Errands.on_board(Game.day, Game.errands):
		if Errands.ALL[id].from + 2 != Game.day:
			continue
		for k: String in Errands.ALL[id].needs:
			_make_room()
			Game.give(k, Errands.ALL[id].needs[k])               # help
		world.screens.board()
		await get_tree().process_frame
		var b: Array = world.screens.find_children("*", "Button", true, false).filter(func(q: Button) -> bool: return not q.disabled and q.is_visible_in_tree())
		for q: Variant in b:
			if is_instance_valid(q) and Game.errands.get(id, "") != "done" and not "Close" in q.text and not "Back" in q.text:
				q.pressed.emit()
				await get_tree().process_frame
		if Game.errands.get(id, "") != "done":
			complain("errand %s could not be handed in" % id)
		world.screens.shut()
		await until(func() -> bool: return not world.screens.is_open(), "the board to close", 5.0)
		await ready_()


# --- the wild half --------------------------------------------------------------------------------------------------

func _gather() -> void:
	var n := 0
	for g: Dictionary in world.gleanings.here.duplicate():
		if n >= 5:
			return
		await ready_()
		await go(g.at + Vector3(0, 0, 0.7), g.at)
		var had := Game.count(g.id)
		var spot: Dictionary = world.helper.find_spot("")
		if not "Pick up" in spot.get("words", ""):
			continue
		spot.do.call()
		await _work()
		if Game.count(g.id) <= had and Game.has_room(g.id):
			n += 1
			continue
		n += 1


const PLACES := {"woods": [Vector3(66, 0, 46), Vector3(34, 0, 30), Vector3(20, 0, 26), Vector3(-30, 0, 34), Vector3(30, 0, -18), Vector3(60, 0, -20)], "meadow": [Vector3(30, 0, 14), Vector3(24, 0, 2), Vector3(4, 0, 18), Vector3(100, 0, 24)],
	"shore": [Vector3(-2, 0, 9), Vector3(4, 0, -6), Vector3(-26, 0, 9), Vector3(-34, 0, -8)], "any": [Vector3(38, 0, 20), Vector3(12, 0, 14), Vector3(64, 0, 30), Vector3(40, 0, 6)]}

## Every fourth day it builds a home for somebody.
func _build() -> void:
	if Game.day % 4 != 2 and Game.day != 4:
		return
	for id: String in Neighbours.ALL:
		var n: Dictionary = Neighbours.ALL[id]
		if Game.friends.has(id) or Game.flags.get("bot_built_" + id, false) or Game.life() < n.life or not Game.season() in n.seasons:
			continue
		for mid: Vector3 in PLACES[n.where]:
			for dx in range(-8, 9, 4):
				for dz in range(-8, 9, 4):
					var c := Land.on(mid + Vector3(dx, 0, dz))
					if Neighbours.complaint(id, c.x, c.z) != "":
						continue
					if await _set_up(id, n.pieces, c):
						Game.flags["bot_built_" + id] = true
						return
		complain("found no place at all for %s" % n.name)
		return


## Somebody who gets this many presents has to put some of them somewhere.
func _make_room(keep := "") -> void:
	var full := Game.bag.filter(func(p: Variant) -> bool: return p == null).is_empty()
	for i in range(Game.POCKETS - 1, 9, -1):
		if full and Items.called(Game.bag[i].id) != keep and Items.kind(Game.bag[i].id) in ["crop", "forage", "material", "food", "gift"]:
			Game.take(Game.bag[i].id, int(Game.bag[i].n))
			return


func _set_up(id: String, pieces: Dictionary, c: Vector3) -> bool:
	var list := []
	for p: String in pieces:
		for _k in pieces[p]:
			list.append(p)
	var spots := []
	for i in list.size():
		var q := Land.on(c + Vector3(cos(i * 2.1), 0, sin(i * 2.1)) * (0.0 if i == 0 else 2.6))
		if Homes.objection(list[i], q) != "":
			return false
		spots.append(q)
	for i in list.size():
		await ready_()
		_make_room()
		Game.give(list[i], 1, true)                          # help
		var room: float = Items.ALL[list[i]].room
		await go(spots[i] + Vector3(0, 0, 0.9 + room), spots[i])
		if not hold(list[i]):
			complain("cannot hold %s" % list[i])
			return false
		await get_tree().process_frame
		await get_tree().process_frame
		var before := Game.homes.size()
		world.helper.use_hand()
		await _work()
		if Game.homes.size() == before:
			complain("%s for %s would not stand at %s: %s" % [list[i], id, spots[i].round(), world.homes.ghost_why])
			return false
	return true


func _animals() -> void:
	for id: String in Game.friends:
		await ready_()
		var w: Wild = world.wild[id]
		if not w.beast.visible or w.asleep:
			Game.clock = clampf(Neighbours.ALL[id].awake[0] + 1.0, Game.clock, 19.5)
			await get_tree().process_frame
			await get_tree().process_frame
		if not w.beast.visible:
			continue
		await go(w.beast.global_position + Vector3(0, 0, 0.9), w.beast.global_position)
		var spot: Dictionary = world.helper.find_spot("")
		if not spot.has("do"):
			continue
		spot.do.call()
		await _work()
		await ready_()
		var likes: Array = Neighbours.ALL[id].likes
		_make_room()
		Game.give(likes[0])                                  # help
		if Game.friends[id].fed != Game.day and not w.asleep:
			await world.helper.feed_animal(id, likes[0])
			await _work()
			await ready_()


func _knacks() -> void:
	if Game.day % 6 != 3:
		return
	for k: String in Game.active_knacks():
		await ready_()
		Game.rest(100.0)                                     # help
		await go(Vector3(52, 0, 25) if k in ["rustle", "dig", "rill", "hum"] else Vector3(30, 0, 14), Vector3(52, 0, 23))
		Game.knack = k
		if k == "cache":
			_make_room()
			Game.give("pear")
		world.helper.use_knack()
		await _work()
		await ready_()
