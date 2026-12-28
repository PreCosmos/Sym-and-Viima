extends Node
## Everything the game remembers, and the rules of the valley. Knows nothing about
## pictures or sound, so a test can play a whole year in a second (tests/).
##
## Reach it from anywhere as `Game`. Whatever changes here is announced by a signal,
## and the world, the hud and the story listen.

signal day_started
signal hour_struck(hour: int)
signal midnight
signal bag_changed
signal hand_changed
signal money_changed
signal strength_changed
signal garden_changed(tile: Vector2i)
signal homes_changed
signal friend_moved_in(id: String)
signal knack_learned(id: String)
signal heart_gained(who: String, level: int)
signal flag_changed(id: String)
signal notice(text: String, picture: Texture2D)

const POCKETS := 40
const FULL := 200.0
const CAN_HOLDS := 20
var save_path := "user://sym_and_vima.save"
const SAVE_VERSION := 3
## The garden, in whole metres: first and last tile.
const GARDEN := Rect2i(45, 16, 14, 19)
## Where the seed without a label sleeps.
const SEED_TILE := Vector2i(46, 25)

var seconds_per_hour := 84.0            ## how long an hour takes: Settings
var day := 1
var clock := 6.0
var running := false                    ## does time pass?
var money := 60
var strength := FULL
var can := CAN_HOLDS
var hand := 0
var bag: Array = []                     # pockets: {id, n} or null
var crate := {}                         # what Kass picks up tonight
var flags := {}
var hearts := {}                        # person -> points
var talked := {}                        # person -> last day
var gifted := {}
var heard := {}                         # conversation -> last day
var garden := {}                        # tile -> {till, wet, crop, age}
var debris := {}                        # tile -> weeds, rubble, branch
var homes: Array = []                   # {id, x, z, yaw, day}
var friends := {}                       # animal -> {since, heart, fed, petted, x, z}
var knacks: Array = []
var knack := ""                         # the one in use
var used := {}                          # knack -> last day, for those with a daily limit
var meadows: Array = []                 # [x, z, radius]
var picked := {}                        # gathered things: place -> day
var shown := {}                         # item -> which of the three descriptions
var facts: Array = []                   # what Sym knows about her
var errands := {}                       # id -> "open" or "done"
var rain_called := 0                    # a day for which the frog has sung
var stats := {}
var seed := 1
var report := {}                        # what happened overnight


func _ready() -> void:
	bag.resize(POCKETS)


# --- beginning, saving, going on ---------------------------------------------

func new_year(with_seed := -1) -> void:
	seed = with_seed if with_seed >= 0 else randi() % 100000
	day = 1
	clock = Calendar.MORNING
	money = 60
	strength = FULL
	can = CAN_HOLDS
	hand = 0
	bag = []
	bag.resize(POCKETS)
	for d: Dictionary in [crate, flags, hearts, talked, gifted, heard, garden, debris, friends, used, picked, shown, errands, stats, report]:
		d.clear()
	for a: Array in [homes, knacks, meadows, facts]:
		a.clear()
	knack = ""
	rain_called = 0
	for p: String in People.EVERYBODY:
		hearts[p] = 0
	hearts.father = 100
	hearts.maya = 100
	_overgrow()


## Seven years without her: weeds, stones and branches on more than half the garden.
func _overgrow() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = seed
	for x in range(GARDEN.position.x, GARDEN.end.x):
		for z in range(GARDEN.position.y, GARDEN.end.y):
			var t := Vector2i(x, z)
			if maxi(absi(x - SEED_TILE.x), absi(z - SEED_TILE.y)) <= 1:
				continue
			var near_gate := Vector2(x - 56, z - 17).length() < 4.0
			var dice := r.randf()
			if dice < (0.16 if near_gate else 0.42):
				debris[t] = "weeds"
			elif dice < (0.20 if near_gate else 0.54):
				debris[t] = "branch"
			elif dice < (0.22 if near_gate else 0.62):
				debris[t] = "rubble"


const KEPT := ["day", "clock", "money", "strength", "can", "hand", "bag", "crate", "flags", "hearts", "talked", "gifted", "heard", "garden", "debris", "homes", "friends",
	"knacks", "knack", "used", "meadows", "picked", "shown", "facts", "errands", "rain_called", "stats", "seed", "report"]


func to_dict() -> Dictionary:
	var out := {"version": SAVE_VERSION}
	for k: String in KEPT:
		out[k] = get(k)
	return out


func from_dict(d: Dictionary) -> void:
	for k: String in KEPT:
		if d.has(k):
			set(k, d[k])
	bag.resize(POCKETS)


func save_game(path := save_path) -> bool:
	var f := FileAccess.open(path + ".new", FileAccess.WRITE)
	if f == null:
		return false
	f.store_var(to_dict())
	f.close()
	if FileAccess.file_exists(path):                       # never lose the old year while writing the new one
		DirAccess.copy_absolute(path, path + ".old")
	return DirAccess.rename_absolute(path + ".new", path) == OK


func has_save(path := save_path) -> bool:
	return not peek(path).is_empty()


## What is in the file, or in the one before it if somebody pulled the plug while it was written.
func peek(path := save_path) -> Dictionary:
	for p: String in [path, path + ".old"]:
		var f := FileAccess.open(p, FileAccess.READ) if FileAccess.file_exists(p) else null
		var d: Variant = f.get_var() if f and f.get_length() > 8 else null
		if d is Dictionary and d.get("version", 0) == SAVE_VERSION:
			return d
	return {}


func load_game(path := save_path) -> bool:
	var d := peek(path)
	if d.is_empty():
		return false
	new_year(d.seed)
	from_dict(d)
	return true


# --- time --------------------------------------------------------------------

func tick(delta: float) -> void:
	if not running:
		return
	var before := int(clock)
	clock += delta / seconds_per_hour
	if int(clock) != before:
		hour_struck.emit(int(clock))
	if clock >= Calendar.MIDNIGHT:
		clock = Calendar.MIDNIGHT - 0.001
		running = false
		midnight.emit()


func pass_hours(hours: float) -> void:
	clock = minf(clock + hours, Calendar.MIDNIGHT - 0.05)
	hour_struck.emit(int(clock))


func sky(on_day := -1) -> String:
	var d := day if on_day < 0 else on_day
	return "rain" if rain_called == d else Calendar.sky(d)


func lid() -> float:
	return Calendar.lid(sky(), clock)


func is_wet() -> bool:
	return Calendar.is_wet(sky(), clock)


func season() -> int:
	return Calendar.season(day)


func year_line() -> float:
	return Calendar.year_line(day, clock)


## Can Vima answer right now? She needs sun, or a clear moon.
func has_voice() -> bool:
	if sky() == "moon" and clock >= 19.0:
		return true
	return lid() < 0.6 and clock >= 6.0 and clock < sunset()


func sunset() -> float:
	return [18.8, 17.0, 19.2, 20.6][season()]


## Sleep. Everything that happens overnight happens here.
func next_day() -> Dictionary:
	report = {"sold": [], "earned": 0, "friends": [], "notes": [], "hay": 0}
	var rained := sky() in ["rain", "storm"]
	for id: String in crate:
		var sum := Items.price(id) * int(crate[id])
		report.sold.append([id, crate[id], sum])
		report.earned += sum
	crate.clear()
	if report.earned > 0:
		money += report.earned
		count_up("earned", report.earned)
	for t: Vector2i in garden:
		var g: Dictionary = garden[t]
		if g.get("crop", "") != "" and (g.get("wet", false) or rained):
			g.age = g.get("age", 0) + 1
	day = mini(day + 1, Calendar.LAST_DAY + 1)
	clock = Calendar.MORNING
	strength = FULL
	var wet: bool = sky() == "rain"
	for t: Vector2i in garden:
		garden[t].wet = wet
	if Calendar.day_of_season(day) == 1:
		_turn_season()
	_weeds_return()
	_moving_in()
	if report.earned > 0:
		money_changed.emit()
	strength_changed.emit()
	day_started.emit()
	return report


## Nothing dies here. What cannot stand the new season is brought in as hay, and
## whatever was ripe is brought in properly.
func _turn_season() -> void:
	for t: Vector2i in garden:
		var g: Dictionary = garden[t]
		var c: String = g.get("crop", "")
		if c == "" or season() in Items.CROPS[c].seasons:
			continue
		if is_ripe(t):
			give(c, 1, true)
		else:
			report.hay += 1
		g.crop = ""
		g.age = 0
	if report.hay > 0:
		give("hay", report.hay, true)
	report.notes.append("season")


func _weeds_return() -> void:
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed, day, "weeds"])
	if season() == 1 or r.randf() > 0.55:
		return
	for _i in r.randi_range(1, 2):
		var t := Vector2i(r.randi_range(GARDEN.position.x, GARDEN.end.x - 1), r.randi_range(GARDEN.position.y, GARDEN.end.y - 1))
		if not garden.has(t) and not debris.has(t) and _is_free(t) and maxi(absi(t.x - SEED_TILE.x), absi(t.y - SEED_TILE.y)) > 1:
			debris[t] = "weeds"


## At most one new neighbour a morning, so that everybody gets their entrance.
func _moving_in() -> void:
	for id: String in Neighbours.ALL:
		if friends.has(id) or life() < Neighbours.ALL[id].life or not season() in Neighbours.ALL[id].seasons:
			continue
		var at: Variant = Neighbours.find_home(id, homes)
		if at != null:
			friends[id] = {"since": day, "heart": 1, "fed": 0, "petted": 0, "x": at.x, "z": at.z, "points": 0}
			report.friends.append(id)
			count_up("friends", 1)
			friend_moved_in.emit(id)
			return


# --- the satchel --------------------------------------------------------------

func count(id: String) -> int:
	var n := 0
	for p: Variant in bag:
		if p != null and p.id == id:
			n += int(p.n)
	return n


func has_room(id: String) -> bool:
	for p: Variant in bag:
		if p == null or (p.id == id and p.n < 99):
			return true
	return false


func give(id: String, n := 1, quietly := false) -> bool:
	if not Items.has(id):
		push_error("There is no such thing as '%s'" % id)
		return false
	if not has_room(id):
		notice.emit("The satchel is full.", null)
		return false
	var left := n
	for p: Variant in bag:
		if left > 0 and p != null and p.id == id and p.n < 99:
			var k := mini(left, 99 - int(p.n))
			p.n += k
			left -= k
	for i in bag.size():
		if left > 0 and bag[i] == null:
			bag[i] = {"id": id, "n": mini(left, 99)}
			left -= mini(left, 99)
	bag_changed.emit()
	if not quietly:
		notice.emit("%s%s" % [Items.called(id), " x%d" % n if n > 1 else ""], Items.icon(id))
	return true


## A present or a reward. It never gets lost: what doesn't fit in the satchel is kept until there is room.
func present(id: String, n := 1, quietly := false) -> void:
	if has_room(id):
		give(id, n, quietly)
		return
	var kept: Dictionary = flags.get("kept", {})
	kept[id] = int(kept.get(id, 0)) + n
	flags["kept"] = kept
	notice.emit("The satchel is full. This is kept for you: %s" % Items.some(id, n), Items.icon(id))


func _hand_over() -> void:
	var kept: Dictionary = flags.get("kept", {})
	for id: String in kept.keys():
		if has_room(id):
			var n := int(kept[id])
			kept.erase(id)
			give(id, n)
	if kept.is_empty():
		flags.erase("kept")


func take(id: String, n := 1) -> bool:
	if count(id) < n:
		return false
	var left := n
	for i in range(bag.size() - 1, -1, -1):
		if left > 0 and bag[i] != null and bag[i].id == id:
			var k := mini(left, int(bag[i].n))
			bag[i].n -= k
			left -= k
			if bag[i].n <= 0:
				bag[i] = null
	bag_changed.emit()
	if flags.has("kept"):
		_hand_over.call_deferred()           # later: whoever is taking may be about to give
	return true


func held() -> String:
	var p: Variant = bag[hand] if hand < bag.size() else null
	return p.id if p != null else ""


func choose(slot: int) -> void:
	hand = posmod(slot, 10)
	hand_changed.emit()


func swap(a: int, b: int) -> void:
	var t: Variant = bag[a]
	bag[a] = bag[b]
	bag[b] = t
	bag_changed.emit()


func can_afford_parts(needs: Dictionary) -> bool:
	for id: String in needs:
		if count(id) < needs[id]:
			return false
	return true


## Building a piece for a wild neighbour, or a remedy: the same thing with different apologies.
func make(id: String, needs: Dictionary, n := 1) -> bool:
	if not can_afford_parts(needs) or not has_room(id):
		return false
	for k: String in needs:
		take(k, needs[k])
	give(id, n)
	count_up("made", 1)
	return true


func earn(n: int) -> void:
	money += n
	money_changed.emit()


func pay(n: int) -> bool:
	if money < n:
		return false
	money -= n
	money_changed.emit()
	return true


# --- strength -----------------------------------------------------------------

func spend(n: float) -> bool:
	if strength < n:
		notice.emit("Too tired. Eat something, or sit down for a while.", null)
		return false
	strength = maxf(0.0, strength - n)
	strength_changed.emit()
	return true


func rest(n: float) -> void:
	strength = minf(FULL, strength + n)
	strength_changed.emit()


func eat(id: String) -> bool:
	if Items.meal(id) <= 0 or strength >= FULL - 0.5 or not take(id):
		return false
	rest(Items.meal(id))
	return true


# --- the garden ----------------------------------------------------------------

func in_garden(t: Vector2i) -> bool:
	return GARDEN.has_point(t) and t != SEED_TILE


func _is_free(t: Vector2i) -> bool:
	for h: Dictionary in homes:
		if Vector2(h.x - t.x - 0.5, h.z - t.y - 0.5).length() < float(Items.ALL[h.id].get("room", 0.5)) + 0.4:
			return false
	return true


func till(t: Vector2i) -> bool:
	if not in_garden(t) or debris.has(t) or garden.has(t) or not _is_free(t):
		return false
	garden[t] = {"till": true, "wet": is_wet(), "crop": "", "age": 0}
	count_up("tilled", 1)
	garden_changed.emit(t)
	return true


func water(t: Vector2i) -> bool:
	if not garden.has(t) or garden[t].wet:
		return false
	garden[t].wet = true
	garden_changed.emit(t)
	return true


func can_sow(t: Vector2i, crop: String) -> bool:
	return garden.has(t) and garden[t].crop == "" and season() in Items.CROPS[crop].seasons


func sow(t: Vector2i, crop: String) -> bool:
	if not can_sow(t, crop):
		return false
	garden[t].crop = crop
	garden[t].age = 0
	garden[t].erase("again")
	count_up("sown", 1)
	garden_changed.emit(t)
	return true


func days_needed(t: Vector2i) -> int:
	var g: Dictionary = garden[t]
	return int(Items.CROPS[g.crop].days)


func is_ripe(t: Vector2i) -> bool:
	return garden.has(t) and garden[t].crop != "" and garden[t].age >= days_needed(t)


## Which drawing of the plant to show: sprout, s1, s2 or s3.
func stage(t: Vector2i) -> String:
	var g: Dictionary = garden[t]
	if g.crop == "":
		return ""
	if is_ripe(t):
		return "s3"
	var k := float(g.age) / days_needed(t)
	return "sprout" if g.age == 0 else ("s1" if k < 0.5 else "s2")


func harvest(t: Vector2i) -> String:
	if not is_ripe(t):
		return ""
	var c: String = garden[t].crop
	var n := 1
	if c in ["peas", "strawberry", "tomato", "potato"]:
		n = 2
	if not give(c, n):
		return ""
	var again: int = Items.CROPS[c].get("again", 0)
	if again > 0:
		garden[t].age = days_needed(t) - again
	else:
		garden[t].crop = ""
		garden[t].age = 0
	count_up("harvested", n)
	garden_changed.emit(t)
	return c


## tool: sickle for weeds, axe for branches and rubble. Returns what was cleared.
func clear(t: Vector2i, tool: String) -> String:
	var what: String = debris.get(t, "")
	if what == "" or (what == "weeds") != (tool == "sickle"):
		return ""
	debris.erase(t)
	match what:
		"weeds":
			give("hay", 1)
			if hash([seed, t, day]) % 9 == 0:
				give("packet", 1)
		"branch":
			give("wood", 2)
		"rubble":
			give("stone", 3)
	count_up("cleared", 1)
	garden_changed.emit(t)
	return what


# --- people --------------------------------------------------------------------

func heart_level(who: String) -> int:
	return clampi(int(hearts.get(who, 0)) / People.HEART, 0, People.MOST_HEARTS)


func like(who: String, points: int) -> void:
	if not who in People.EVERYBODY:
		return
	var before := heart_level(who)
	hearts[who] = clampi(int(hearts.get(who, 0)) + points, 0, People.HEART * People.MOST_HEARTS)
	if heart_level(who) > before:
		heart_gained.emit(who, heart_level(who))


## Saying hello counts once a day.
func greet(who: String) -> void:
	if talked.get(who, 0) != day:
		talked[who] = day
		like(who, 14)


func can_gift(who: String) -> bool:
	return gifted.get(who, 0) != day


func give_gift(who: String, item: String) -> String:
	if not can_gift(who) or not take(item):
		return ""
	gifted[who] = day
	var t := People.taste(who, item)
	like(who, {"love": 70, "like": 38, "other": 16, "turnip": 5}[t])
	count_up("gifts", 1)
	return t


# --- wild neighbours -------------------------------------------------------------

## How lively the valley is. Better homes for more of them, and this goes up.
func life() -> int:
	var n := 0
	for id: String in friends:
		n += int(friends[id].heart)
	return n


func place(id: String, x: float, z: float, yaw: float) -> bool:
	if not take(id):
		return false
	homes.append({"id": id, "x": x, "z": z, "yaw": yaw, "day": day})
	count_up("placed", 1)
	homes_changed.emit()
	return true


func pick_up(i: int) -> bool:
	if i < 0 or i >= homes.size() or not give(homes[i].id):
		return false
	homes.remove_at(i)
	homes_changed.emit()
	return true


## Food from the right hand. The first good meal earns their trust and a lesson.
func feed(id: String, item: String) -> String:
	var f: Dictionary = friends[id]
	if f.fed == day:
		return "full"
	if not item in Neighbours.ALL[id].likes:
		return "no"
	if not take(item):
		return "no"
	f.fed = day
	f.points = f.get("points", 0) + 2
	_warm(id)
	var k: String = Neighbours.ALL[id].knack
	if not k in knacks:
		learn(k)
		return "taught"
	return "yes"


func pet(id: String) -> bool:
	var f: Dictionary = friends[id]
	if f.petted == day:
		return false
	f.petted = day
	f.points = f.get("points", 0) + 1
	_warm(id)
	return true


func _warm(id: String) -> void:
	var f: Dictionary = friends[id]
	var level := 1 + int(f.points >= 5) + int(f.points >= 12)
	if level > f.heart:
		f.heart = level
		notice.emit("%s feels at home here." % Neighbours.ALL[id].name, null)


func learn(k: String) -> void:
	if k in knacks:
		return
	knacks.append(k)
	if knack == "" and not Neighbours.KNACKS[k].get("passive", false):
		knack = k
	knack_learned.emit(k)


func has_knack(k: String) -> bool:
	return k in knacks


## The knacks one uses, as opposed to those one simply has.
func active_knacks() -> Array:
	return knacks.filter(func(k: String) -> bool: return not Neighbours.KNACKS[k].get("passive", false))


func tiles_around(t: Vector2i) -> Array:
	var out := []
	for dz in range(-1, 2):
		for dx in range(-1, 2):
			out.append(t + Vector2i(dx, dz))
	return out


func meadow(x: float, z: float, r := 3.2) -> void:
	meadows.append([x, z, r])
	count_up("meadows", 1)


## One day of growth for nine plants. The Committee allows this once a day.
func hum(t: Vector2i) -> int:
	var n := 0
	for q: Vector2i in tiles_around(t):
		if garden.has(q) and garden[q].crop != "" and not is_ripe(q):
			garden[q].age += 1
			garden_changed.emit(q)
			n += 1
	if n > 0:
		used.hum = day
	return n


func call_rain() -> bool:
	if day >= Calendar.LAST_DAY - 1 or Calendar.season(day + 1) == 1:
		return false
	rain_called = day + 1
	return true


# --- memory ------------------------------------------------------------------------

func flag(id: String) -> bool:
	return bool(flags.get(id, false))


func set_flag(id: String, value: Variant = true) -> void:
	if flags.get(id) == value:
		return
	flags[id] = value
	flag_changed.emit(id)


func count_up(what: String, n: int) -> void:
	stats[what] = int(stats.get(what, 0)) + n


## Something Sym now knows about her. Shown in the songbook.
func learn_fact(text: String) -> void:
	if not text in facts:
		facts.append(text)


func random_for_today(salt: Variant) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = hash([seed, day, salt])
	return r
