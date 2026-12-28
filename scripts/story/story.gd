class_name Story
extends Node
## Which part of the story happens when. The words themselves are in dialogue/.
##
## A beat happens on its day, at its place, between its hours. If the day ends and
## Sym never went there, it finds him the next morning: nobody can miss the story.

## at: "dawn" (before the day begins), "night" (instead of falling asleep), a place, or a person.
## goal: what the corner of the screen says. ask: something that has to be true first.
const BEATS := [
	# --- autumn
	{"id": "prologue", "day": 1, "at": "dawn", "tell": "Rain Passed Through Them"},
	{"id": "hoe", "day": 1, "at": "dawn", "tell": "Your Mother's Hoe"},
	{"id": "first_bed", "day": 1, "at": "garden", "ask": "flag sown_first", "tell": "The Seed in the Tin", "goal": "Clear some weeds, dig, and sow the turnip seed."},
	{"id": "mirror", "day": 2, "at": "dawn", "tell": "The Hall of First Voices"},
	{"id": "someone", "day": 2, "at": "dawn", "tell": "Is Someone There?"},
	{"id": "ask_thea", "day": 2, "at": "thea", "tell": "Thea Is Not Surprised", "goal": "Ask Thea about the light. She knows old things."},
	{"id": "rain", "day": 3, "at": "lake", "tell": "Rain, With Apologies", "goal": "You said tomorrow. Go to the lake."},
	{"id": "name", "day": 4, "at": "lake", "ask": "voice", "tell": "Two Syllables", "goal": "The sun is out. Go to the lake."},
	{"id": "mother", "day": 5, "at": "father", "tell": "Things My Mother Planted", "goal": "Your father is making a face at a bowl. Go and see."},
	{"id": "mud", "day": 7, "at": "lake", "ask": "voice", "tell": "Letters in the Mud", "goal": "You have had an idea. It involves mud. Go to the lake."},
	{"id": "apple", "day": 10, "at": "lake", "ask": "voice", "tell": "Red Is a Kind of Loud", "goal": "Show her something red."},
	{"id": "pulses", "day": 11, "at": "lake", "ask": "voice", "tell": "Three Short Flashes", "goal": "The light on the lake is not playing. Go now."},
	{"id": "storm", "day": 11, "at": "hour 16.2", "tell": "The Storm Arrives as Announced"},
	{"id": "missing", "day": 12, "at": "dawn", "tell": "Ilo Is Not in Any of the Usual Trees"},
	{"id": "well", "day": 12, "at": "lake", "ask": "voice", "tell": "The Well", "goal": "Ilo is missing. Ask the only one who sees everything."},
	{"id": "instinct", "day": 13, "at": "maya", "tell": "It Was Instinct", "goal": "Maya would like a word. Maya never needs more than one."},
	{"id": "lanterns", "day": 14, "at": "square", "from": 17.5, "tell": "The Lantern Supper", "goal": "Lantern Supper in the square, when the sun goes down."},
	# --- winter
	{"id": "dark_no", "day": 16, "at": "lake", "tell": "Dark Means No", "goal": "Grey again. Go to the lake anyway."},
	{"id": "moon", "day": 19, "at": "lake", "from": 19.0, "tell": "Forwarded by the Moon", "goal": "The clouds may open tonight. Be at the lake after seven."},
	{"id": "cough", "day": 20, "at": "maya", "tell": "A Cough Goes Round", "goal": "Half the village is coughing. Go to Maya."},
	{"id": "cough_done", "day": 20, "at": "maya", "ask": "flag cured_doro and flag cured_petra and flag cured_kass and flag cured_ilo", "tell": "Four Questions, Four Bottles", "goal": "Four bottles, four patients: Doro, Petra, Kass, Ilo. Then back to Maya."},
	{"id": "table", "day": 21, "at": "square", "from": 17.0, "tell": "The Long Table", "goal": "The Long Table, at dusk, in the square. Bring yourself."},
	{"id": "cave", "day": 22, "at": "cave_mouth", "ask": "voice", "tell": "The Deep Cave", "goal": "Lamp moss grows in the deep cave. Of course it does."},
	{"id": "sava", "day": 23, "at": "dawn", "tell": "What Sava Lost"},
	{"id": "foxes", "day": 24, "at": "father", "tell": "Practising Foxes", "goal": "Your father has a small piece of pear wood, and an evening."},
	{"id": "fox", "day": 25, "at": "lake", "ask": "voice", "tell": "A Fox the Size of a Thumb", "goal": "Give her the fox. (How?)"},
	{"id": "beam", "day": 28, "at": "lake", "ask": "voice", "tell": "The Long Beam", "goal": "The ice is thinking about leaving. Go and tell her."},
	# --- spring
	{"id": "questions", "day": 31, "at": "lake", "ask": "voice", "tell": "Seven Questions from Nobody", "goal": "She has a list. Go to the lake."},
	{"id": "answers", "day": 32, "at": "lake", "ask": "voice and flag has_answers", "tell": "How Warm Bread Smells", "goal": "Collect answers in the village (three will do), then tell her. Bring bread."},
	{"id": "beautiful", "day": 34, "at": "lake", "ask": "voice", "tell": "That Was Not an Answer", "goal": "Ask her the thing you keep not asking."},
	{"id": "maya_falls", "day": 36, "at": "dawn", "tell": "Maya Sits Down"},
	{"id": "rounds", "day": 37, "at": "healer/door", "tell": "The Healer's Apprentice", "goal": "There is nobody else. Open the healer's door."},
	{"id": "spring_water", "day": 38, "at": "lake", "ask": "voice", "tell": "A Spring Nobody Mentioned", "goal": "The sun is out. Ask her. Please ask her."},
	{"id": "maya_rises", "day": 39, "at": "healer/door", "tell": "Maya Stands Up", "goal": "See how Maya is."},
	{"id": "two_cups", "day": 40, "at": "thea", "from": 15.0, "tell": "Two Cups", "goal": "Tell Thea what the light told you. In the afternoon, when she sets the table."},
	{"id": "blossom", "day": 42, "at": "square", "from": 17.5, "tell": "Blossom Night", "goal": "Blossom Night in the square, at sundown."},
	# --- summer
	{"id": "tea", "day": 43, "at": "lake", "ask": "voice", "tell": "Berry Tea", "goal": "Two cups, berry tea, one question."},
	{"id": "gold", "day": 44, "at": "lake", "ask": "voice", "tell": "Not Gold", "goal": "Guess what she wants."},
	{"id": "horse", "day": 45, "at": "lake", "ask": "voice", "tell": "Not a Horse Either", "goal": "Guess again."},
	{"id": "remember", "day": 46, "at": "lake", "tell": "A Name Everyone Remembers", "goal": "It is raining. Guess anyway."},
	{"id": "house", "day": 47, "at": "lake", "ask": "voice", "tell": "The Shape of a House", "goal": "Guess again."},
	{"id": "shook", "day": 48, "at": "lake", "ask": "voice", "tell": "The Mirror Shook", "goal": "One guess has been sitting in your throat all week."},
	{"id": "night_of_mirror", "day": 48, "at": "night", "tell": "What Vima Did Not Say"},
	{"id": "moonstars", "day": 51, "at": "lake", "ask": "voice", "tell": "The Moon, the Stars, the Sea", "goal": "You are running out of world. Guess bigger."},
	{"id": "sky", "day": 52, "at": "lake", "ask": "voice", "tell": "The Whole Sky", "goal": "Guess again. There cannot be much left."},
	{"id": "sun", "day": 53, "at": "lake", "ask": "voice", "from": 6.0, "tell": "The Sun", "goal": "You did not sleep. Go to the lake."},
	{"id": "carry", "day": 54, "at": "father", "tell": "How to Carry It", "goal": "How do you bring somebody the sun? Start with bowls."},
	{"id": "roof", "day": 55, "at": "home/ladder", "from": 18.0, "tell": "What a Healer Does", "goal": "Climb up on the workshop roof when it gets dark, and think."},
	{"id": "waiting", "day": 56, "at": "dawn", "tell": "She Waits"},
	{"id": "garden_night", "day": 56, "at": "hour 20.6", "tell": "The Longest Night", "goal": "One day left. Say good evening to everybody. Then wait for the dark."},
]

## A line of the song for every flag that is set.
const SONG := [
	["knows_name", "I learned you like a ladder, one rung and then the next,"],
	["mud_done", "your letters in the mud, your light upon the text."],
	["showed_apple", "I told you red was loud, love, and bread was warm and slow,"],
	["heard_moon", "and you told me by moonlight the only yes I know."],
	["fox_given", "I carved you something small, love, with one ear out of true,"],
	["beautiful_asked", "you said that was no answer. I had to answer you."],
	["danced", "We danced where no one saw us, and no one saw but me"],
	["tea_poured", "two cups on one flat stone, love, and one was always tea."],
	["mirror_shook", "I guessed you every treasure that anybody won."],
	["knows_wish", "You only wanted morning. You only asked the sun."],
	["sunflower_bloomed", "So here is one that travels. It isn't much. It's true."],
	["vima_seen", "It always turns to face the light. And so it turned to you."],
]

const NEAR := {"lake": 3.4, "square": 7.0, "garden": 9.0, "cave_mouth": 5.0}

var world: World
var done := {}
var _wait := 0.0
var _now: Dictionary = {}
var _playing := false


func _ready() -> void:
	name = "Story"


func is_done(id: String) -> bool:
	return Game.flag("beat_" + id)


static func beat(id: String) -> Dictionary:
	for b: Dictionary in BEATS:
		if b.id == id:
			return b
	return {}


## Days on which something needs the sun, or the stars, or a dry square. Frogs know this.
static func keeps_dry(on_day: int) -> bool:
	for b: Dictionary in BEATS:
		if b.day == on_day and ("voice" in str(b.get("ask", "")) or b.at in ["square", "home/ladder"]):
			return true
	return false


## Beats of today (and any that were missed) in order.
func _open() -> Array:
	return BEATS.filter(func(b: Dictionary) -> bool: return b.day <= Game.day and not is_done(b.id))


func _tell(b: Dictionary) -> void:
	_playing = true
	Game.set_flag("beat_" + b.id)
	await world.tell(b.tell, b.at if People.ALL.has(b.at) else "")
	_playing = false
	if b.id == "garden_night" and world.awake:             # there is no morning after this one
		the_end()
		return
	look_again()


# --- the shape of a day -------------------------------------------------------------------------

## Before Sym opens his eyes: whatever was missed yesterday, then what begins today.
func morning() -> void:
	for b: Dictionary in BEATS:
		if b.day < Game.day and not is_done(b.id):
			if b.at == "lake" and Playbook.has("your feet did"):
				await world.tell("your feet did")
			if world.veil.color.a < 0.5:
				await world.drop_veil(0.4)
			var sky := Calendar.sky(b.day)
			world.scene_sky = sky
			world.scene_hour = 20.4 if sky == "moon" else clampf(b.get("from", 8.0) + 0.6, 7.5, 19.5)
			await _tell(b)
			if world.veil.color.a < 0.5:
				await world.drop_veil(0.6)
	for b: Dictionary in BEATS:
		if b.day == Game.day and b.at == "dawn" and not is_done(b.id):
			await _tell(b)
			if world.veil.color.a < 0.5:
				await world.drop_veil(0.6)
	if Playbook.has("waking %d" % Game.day):
		await world.tell("waking %d" % Game.day)
	look_again()


func night() -> void:
	if Game.day == Calendar.LAST_DAY and not is_done("garden_night"):
		await _tell(beat("garden_night"))
		return
	for b: Dictionary in BEATS:
		if b.day == Game.day and b.at == "night" and not is_done(b.id):
			await _tell(b)
			await world.drop_veil(0.3)


## On the last night nobody falls asleep on the way home.
func owns_the_night() -> bool:
	return Game.day == Calendar.LAST_DAY


func the_end() -> void:
	world.finale.play()


## Works out what the corner of the screen should say and where the light should stand.
func look_again() -> void:
	_now = {}
	for b: Dictionary in _open():
		if b.at in ["dawn", "night"] or not b.has("goal"):
			continue
		_now = b
		break
	world.hud.goal = _now.get("goal", "")
	var led := str(Game.flags.get("led_by", ""))              # a side quest one has asked to be shown, while the story is waiting
	if _now.is_empty() and Quests.ALL.has(led) and not Quests.next(led).is_empty():
		world.hud.goal = Quests.next(led).get("goal", "")
		world.point_to(Quests.place(led) if Quests.next(led).at == "spot" else _where({"at": Quests.next(led).at}))
	elif _now.is_empty() or Game.clock < _now.get("from", 0.0) - 1.0:
		world.point_to(null)
	else:
		world.point_to(_where(_now))


func _where(b: Dictionary) -> Variant:
	var at: String = b.at
	if world.villagers.has(at):
		var v: Villager = world.villagers[at]
		return v.actor.global_position if not v.inside else Village.mark(People.ALL[at].home + "/door")
	match at:
		"lake": return Land.on(World.LAKE_PLACE)
		"square": return Village.mark("square")
		"garden": return Vector3(52, 0, 22)
		"cave_mouth": return Village.mark("cave_mouth/front")
	if at.begins_with("hour"):
		return null
	return Village.mark(at)


func goals() -> Array:
	var out := []
	for b: Dictionary in _open():
		if b.has("goal") and b.goal not in out:
			out.append(b.goal)
	if Game.flag("storm_coming") and Game.day == 11:
		out.append("Warn them: %s" % ", ".join(["doro", "kass", "rhea", "thea"].filter(func(w: String) -> bool: return not Game.flag("warned_" + w)).map(func(w: String) -> String: return People.called(w))))
	if out.is_empty():
		out.append("Nothing in particular. (Those are the good ones.)")
	return out


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0 or world == null or not world.can_act() or _playing:
		return
	_wait = 0.25
	_garden_steps()
	var p := world.player.global_position
	for b: Dictionary in _open():
		var at: String = b.at
		if at in ["dawn", "night"] or world.villagers.has(at):
			continue
		if at.begins_with("hour"):
			if Game.day == b.day and Game.clock >= float(at.get_slice(" ", 1)):
				_tell(b)
				return
			continue
		if not _may(b):
			continue
		var to: Vector3 = _where(b)
		if Vector2(p.x - to.x, p.z - to.z).length() < NEAR.get(at, 2.2):
			_tell(b)
			return
	if _now.has("at") and world.villagers.has(_now.at):
		world.point_to(_where(_now))


func _may(b: Dictionary) -> bool:
	return Game.clock >= b.get("from", 0.0) and (not b.has("ask") or Playbook.holds(b.ask))


func _garden_steps() -> void:
	if not Game.flag("sown_first") and Game.stats.get("sown", 0) >= 3:
		Game.set_flag("sown_first")
	if not Game.flag("has_answers"):
		var n := 0
		for k: String in Game.flags:
			if k.begins_with("answer_"):
				n += 1
		if n >= 3:
			Game.set_flag("has_answers")
			look_again()


## The beat waiting for a conversation with this person, or {}.
func waiting_for(who: String) -> Dictionary:
	for b: Dictionary in _open():
		if b.at == who and _may(b):
			return b
	return {}


# --- places that belong to the story ----------------------------------------------------------------

func spots() -> Array:
	var out := world.cave.spots()
	out.append_array(world.favours.spots())
	if Game.flag("met_vima"):
		out.append([Land.on(World.LAKE_PLACE), 2.2, func() -> Dictionary:
			return {"words": "Talk to the light" if Game.has_voice() else "Sit by the water", "do": by_the_water}])
	for id: String in ["elun_arch", "elun_hall/middle", "bridge", "old_well/rope"]:
		if Playbook.has("look at " + id):
			out.append([Village.mark(id), 2.4, func() -> Dictionary: return {"words": "Look", "do": func() -> void: world.tell("look at " + id)}])
	return out


func by_the_water() -> void:
	var v := world.call_vima()
	v.global_position = Land.on(World.VIMA_PLACE)
	await world.tell("By the Water" if Game.has_voice() else "The Dark Lake")


func cave_mouth() -> void:
	if not Game.flag("cave_open"):
		await world.tell("Not That Cave")
	else:
		await world.cave.enter()


# --- music -----------------------------------------------------------------------------------------------

var _next := ""                          # what the orchestra would like to play, and for how long already
var _same := 0
## Whoever comes near somebody's door hears who lives there. A tune is only given up a good way further off.
const DOORS := {"bakery": "bakery", "forge": "forge", "weaver": "weaver", "wagon": "wagon", "cottage": "cottage", "home": "home"}
const EARSHOT := 8.5
const STILL_HEARD := 13.0


func _tune_of_the_house() -> String:
	var me: Vector3 = world.player.global_position
	var best := ""
	var least := EARSHOT
	for id: String in DOORS:
		if not Village.has_mark(id):
			continue
		var at := Village.mark(id)
		var far := Vector2(me.x - at.x, me.z - at.z).length()
		if DOORS[id] == Sound.song() and far < STILL_HEARD:
			far = minf(far, EARSHOT - 0.5) - 1.5
		if far < least:
			least = far
			best = DOORS[id]
	return best


func choose_music(clock: float, sky: String, by_water: float) -> void:
	if world.telling or not world.awake:
		return
	var song := ""
	if world.cave.inside:
		song = "cave"
	elif by_water > 0.55 and Game.flag("met_vima"):
		song = "lake" if Game.has_voice() else "lake_grey"
	elif clock > 20.0 or clock < 5.5:
		song = "night"
	elif sky in ["rain", "storm"] and Game.is_wet():
		song = "rain"
	else:
		song = _tune_of_the_house()
		if song == "":
			song = ["autumn", "winter", "spring", "summer"][Game.season()]
	# whoever walks along the edge of something does not want the orchestra to change its mind at every step
	_same = _same + 1 if song == _next else 0
	_next = song
	if _same >= 5 or Sound.song() == "":
		Sound.music(song)
