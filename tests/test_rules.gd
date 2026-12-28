extends "res://tests/suite.gd"
## Plays through the rules without a picture: the garden, the satchel, wild
## neighbours, saving, and the calendar.


func run() -> void:
	_calendar()
	_garden()
	_satchel()
	_neighbours()
	_people()
	_quests()
	_places()
	_words()
	_own_keys()
	_saving()


func _calendar() -> void:
	ok(Calendar.TITLES.size() == Calendar.LAST_DAY, "every day has a title (%d)" % Calendar.TITLES.size())
	ok(Calendar.SKY.size() == Calendar.LAST_DAY, "every day has weather (%d)" % Calendar.SKY.size())
	ok(Calendar.season(1) == 0 and Calendar.season(14) == 0 and Calendar.season(15) == 1 and Calendar.season(56) == 3, "seasons change on time")
	ok(Calendar.snow_cover(10, 12) == 0.0 and Calendar.snow_cover(20, 12) == 1.0 and Calendar.snow_cover(31, 12) == 0.0, "snow comes and goes with winter")
	for w: String in Calendar.SKY:
		ok(Calendar.SKY_WORDS.has(w), "weather '%s' has a word" % w)


func _garden() -> void:
	G.new_year(5)
	ok(G.debris.size() > 80, "the garden starts overgrown (%d)" % G.debris.size())
	var t := Vector2i(50, 20)
	G.debris.erase(t)
	ok(G.till(t), "soil can be tilled")
	ok(not G.till(t), "but not twice")
	ok(not G.till(G.SEED_TILE), "nobody digs where the seed sleeps")
	ok(G.sow(t, "turnip"), "a turnip can be sown in autumn")
	ok(not G.can_sow(t, "melon"), "a melon can not")
	for i in 3:
		ok(not G.is_ripe(t), "not ripe after %d days" % i)
		G.water(t)
		G.next_day()
	ok(G.is_ripe(t), "ripe after three watered days")
	ok(G.harvest(t) == "turnip" and G.count("turnip") == 1, "harvested into the satchel")
	G.sow(t, "turnip")
	G.garden[t].wet = false
	var age: int = G.garden[t].age
	G.day = 4
	G.next_day()
	ok(G.garden[t].age == age, "dry plants wait")
	for crop: String in Items.CROPS:
		ok(Items.has(crop), "crop %s is an item" % crop)
		ok(ResourceLoader.exists("res://assets/models/items/%s.glb" % crop), "crop %s has a model" % crop)
	var sown := {}
	for list: Array in Items.SEEDS_BY_SEASON:
		for s: String in list:
			sown[Items.ALL[s].crop] = true
	for crop: String in Items.CROPS:
		ok(sown.has(crop), "%s seed is sold somewhere" % crop)
	G.new_year(5)
	G.debris.clear()
	G.till(t)
	G.sow(t, "cabbage")
	G.day = 14
	G.next_day()
	ok(G.garden[t].crop == "" and G.count("hay") == 1, "what cannot stand winter comes in as hay")


func _satchel() -> void:
	G.new_year(5)
	ok(G.give("pear", 120, true) and G.count("pear") == 120, "stacks spill into the next pocket")
	ok(G.take("pear", 100) and G.count("pear") == 20, "and can be taken from both")
	ok(not G.take("pear", 21), "nothing is taken that is not there")
	for id: String in Items.ALL:
		ok(Items.icon(id) != null, "item %s has a picture" % id)
		var i: Dictionary = Items.ALL[id]
		for k: String in i.get("needs", {}):
			ok(Items.has(k), "%s is made of real things (%s)" % [id, k])
	for id: String in Items.REMEDIES:
		for k: String in Items.REMEDIES[id]:
			ok(Items.has(k), "%s is brewed from real things" % id)
	for id: String in Errands.ALL:
		var e: Dictionary = Errands.ALL[id]
		ok(e.who in People.EVERYBODY and e.from < e.to and e.to <= Calendar.LAST_DAY, "errand %s makes sense" % id)
		for k: String in e.needs:
			ok(Items.has(k), "errand %s asks for real things" % id)


func _neighbours() -> void:
	G.new_year(5)
	var spots := {"woods": Vector3.ZERO, "meadow": Vector3.ZERO, "shore": Vector3.ZERO}
	for x in range(-60, 100, 3):
		for z in range(-40, 60, 3):
			if Ways.is_open(Vector3(x, 0, z)):
				for id: Array in [["woods", "who"], ["meadow", "soon"], ["shore", "rumor"]]:
					if spots[id[0]] == Vector3.ZERO and Neighbours.complaint(id[1], x, z) == "":
						spots[id[0]] = Vector3(x, 0, z)
	for k: String in spots:
		ok(spots[k] != Vector3.ZERO, "there is a place in the %s" % k)
	G.day = 30
	var got := 0
	for round_ in 14:
		for id: String in Neighbours.ALL:
			if G.friends.has(id) or G.life() < Neighbours.ALL[id].life:
				continue
			var where: String = Neighbours.ALL[id].where
			var at: Vector3 = spots.get(where, spots.meadow) + Vector3(got * 0.01, 0, 0)
			for piece: String in Neighbours.ALL[id].pieces:
				for i in int(Neighbours.ALL[id].pieces[piece]):
					G.homes.append({"id": piece, "x": at.x + i * 0.5, "z": at.z, "yaw": 0.0, "day": 1})
		G.next_day()
		for id: String in G.report.friends:
			got += 1
			var food: String = Neighbours.ALL[id].likes[0]
			G.give(food, 1, true)
			ok(G.feed(id, food) == "taught", "%s teaches something for a good meal" % id)
			ok(G.has_knack(Neighbours.ALL[id].knack), "%s taught %s" % [id, Neighbours.ALL[id].knack])
	ok(got == Neighbours.ALL.size(), "all twelve neighbours can move in (%d)" % got)


func _people() -> void:
	G.new_year(5)
	for who: String in People.EVERYBODY:
		for item: String in People.ALL[who].loves + People.ALL[who].likes:
			ok(Items.has(item), "%s likes a real thing (%s)" % [who, item])
		for wet: bool in [false, true]:
			for line: Array in People.timetable(who, wet):
				var where: String = line[1]
				ok(where == "newest" or "," in where or Village.has_mark(where), "%s goes to a real place (%s)" % [who, where])
	G.give("pear", 2, true)
	var before: int = G.hearts.thea
	ok(G.give_gift("thea", "pear") == "like" and G.hearts.thea == before + 38, "Thea likes pears")
	ok(G.give_gift("thea", "pear") == "", "one gift a day is enough")


## Every quest can be done from beginning to end, by somebody who does nothing else.
func _quests() -> void:
	Village.survey()
	Ways.ready()
	var from := Village.mark("home/door")
	var helped := {}
	for id: String in Quests.ALL:
		var q: Dictionary = Quests.ALL[id]
		ok(not helped.has(q.who) and q.who in People.EVERYBODY, "%s asks for one thing only" % q.who)
		helped[q.who] = true
		G.new_year(9)
		G.day = 44
		G.clock = 20.0
		G.like(q.who, 60)
		ok(q.steps[0].at == q.who, "quest %s begins with whoever asks" % id)
		for n in q.steps.size():
			var s: Dictionary = Quests.next(id)
			ok(n == 0 or s.has("goal") and (s.goal as String).length() > 12, "quest %s %d tells what to do" % [id, n + 1])
			for k: String in Quests.needs(s):
				ok(Items.has(k), "quest %s needs a real thing (%s)" % [id, k])
				G.give(k, s.needs[k], true)
			if s.at == "spot":
				var p := Quests.place(id)
				var way := Ways.walk(from, p)
				ok(Vector2(way[-1].x - p.x, way[-1].z - p.z).length() < 0.6 and way.size() > 1 and Ways.is_open(p), "one can walk to quest %s %d (%s)" % [id, n + 1, s.where])
				ok(not s.has("thing") or ResourceLoader.exists("res://assets/models/items/%s.glb" % s.thing), "quest %s: there is a model of '%s'" % [id, s.get("thing", "")])
			else:
				ok(s.at in People.EVERYBODY, "quest %s %d is about somebody real" % [id, n + 1])
			G.day += 1
			while Calendar.sky(G.day) != "sun":
				G.day += 1
			ok(Quests.is_ready(id), "quest %s %d can go on" % [id, n + 1])
			if s.at != "spot":
				ok(Quests.waiting_for(s.at) != "", "%s wants to talk about quest %s" % [s.at, id])
			ok(Quests.move_on(id) == (n == q.steps.size() - 1), "quest %s has as many steps as it has" % id)
		for a: Array in q.get("after", []):
			ok(ResourceLoader.exists("res://assets/models/%s.glb" % a[0]), "quest %s leaves something real behind" % id)
	G.new_year(9)                                        # whoever is ill is left in peace, and it goes on afterwards
	G.day = 37
	G.like("osk", 60)
	G.set_flag("maya_ill")
	ok(not Quests.is_ready("wren"), "nobody is sent to Maya while Maya is ill")
	G.set_flag("q_wren", 1)
	ok(not Quests.is_ready("wren") and "ill" in Quests.goal("wren"), "the notebook says that Maya is ill")
	G.set_flag("maya_well")
	ok(Quests.is_ready("wren") and Quests.goal("wren") == Quests.next("wren").goal, "and it goes on when Maya is well")
	G.new_year(9)                                        # a full satchel costs nobody a present
	var stuff: Array = Items.ALL.keys().filter(func(k: String) -> bool: return k != "acorn")
	for i in G.POCKETS:
		G.bag[i] = {"id": stuff[i], "n": 99}
	G.present("acorn", 3, true)
	ok(G.count("acorn") == 0 and G.flags.has("kept"), "a present that doesn't fit is kept")
	G.take(stuff[4], 99)
	G._hand_over()
	ok(G.count("acorn") == 3 and not G.flags.has("kept"), "and handed over when there is room")
	ok(helped.size() == People.EVERYBODY.size(), "everybody needs something (%d of %d)" % [helped.size(), People.EVERYBODY.size()])


## Nobody sits on anybody's lap.
func _places() -> void:
	Ways.ready()
	for wet: bool in [false, true]:
		for h in 96:
			var here := {}
			for who: String in People.EVERYBODY:
				var line := People.now(who, h * 0.25 + 0.01, wet)
				if line[2] == "in" or line[1] == "newest":
					continue
				var p := Village.mark(line[1]) if not "," in line[1] else Vector3((line[1] as String).split_floats(",")[0], 0, (line[1] as String).split_floats(",")[1])
				for other: String in here:
					var q: Vector3 = here[other]
					ok(Vector2(p.x - q.x, p.z - q.z).length() > 0.7, "%s and %s have room at %.2f (%s)" % [who, other, h * 0.25, line[1]])
				here[who] = p
	for who: String in Folk.ORDER:
		for line: Array in Folk.DAY[who]:
			if "," in line[1]:
				var b := (line[1] as String).split_floats(",")
				ok(Ways.is_open(Vector3(b[0], 0, b[1])), "%s stands somewhere free (%s)" % [who, line[1]])


func _words() -> void:
	for want: Array in [["feather", 1, "a feather"], ["acorn", 1, "an acorn"], ["corn", 2, "two ears of corn"], ["strawberry", 4, "four strawberries"], ["potato", 3, "three potatoes"],
			["loaf", 2, "two loaves of Doro's bread"], ["clover", 3, "three clover patches"], ["nest_box", 2, "two nest boxes"], ["reeds", 5, "five reeds"], ["stone", 14, "14 stones"], ["posy", 3, "three bunches of wildflowers"]]:
		ok(Items.some(want[0], want[1]) == want[2], "somebody says '%s', not '%s'" % [want[2], Items.some(want[0], want[1])])
	ok(Items.in_general("pear") == "pears" and Items.in_general("honey") == "honey", "animals like pears and honey")
	for id: String in Items.COUNTED:
		ok(Items.has(id), "there is such a thing as %s" % id)
	ok(Items.together(["a nest box", "two leaf piles", "a feeding bowl"]) == "a nest box, two leaf piles and a feeding bowl" and Items.together(["a leaf pile"]) == "a leaf pile", "lists have an 'and'")


## Whoever chooses their own keys must never end up without one.
func _own_keys() -> void:
	var own := Keys.with({}, "jump", int(KEY_E))
	Keys.use(own)
	ok(Keys.first("jump", false) == KEY_E, "hop is on the key somebody chose")
	ok(Keys.first("interact", false) == KEY_SPACE, "and talking has taken the old one")
	own = Keys.with(own, "sprint", int(KEY_F))
	Keys.use(own)
	ok(Keys.first("use", false) == "mouse:1" and not KEY_F in Keys.of("use"), "a second key can be given away")
	own = Keys.with(own, "knack", "pad:%d" % JOY_BUTTON_A)
	Keys.use(own)
	ok(Keys.first("interact", true) == "pad:%d" % JOY_BUTTON_Y, "buttons change places as well")
	for a: String in Keys.ACTIONS:
		ok(not Keys.of(a).is_empty() and not InputMap.action_get_events(a).is_empty(), "%s still has a key" % a)
	Keys.use({})
	ok(Keys.of("interact") == Keys.ACTIONS.interact, "and everything can be put back")


func _saving() -> void:
	G.new_year(77)
	G.day = 23
	G.give("honey", 3, true)
	G.set_flag("test_flag", 7)
	G.homes.append({"id": "pond", "x": 1.5, "z": 2.5, "yaw": 0.3, "day": 20})
	G.debris.erase(Vector2i(50, 20))
	G.till(Vector2i(50, 20))
	var path := "user://test.save"
	ok(G.save_game(path), "the year can be saved")
	G.new_year(1)
	ok(G.load_game(path), "and opened again")
	ok(G.day == 23 and G.count("honey") == 3 and G.flags.test_flag == 7 and G.homes.size() == 1 and G.garden.has(Vector2i(50, 20)), "and nothing is missing")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path + ".old"))
