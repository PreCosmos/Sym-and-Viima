class_name People
## Who lives in the valley, what they like, and where they are at any hour.
##
## Only Sym, Vima, Maya, Elder Sava, the father, the child from the well and the
## deer come from the book. The others were invented for the game: rename them here
## and in dialogue/ and nothing else will mind.

## loves and likes: gifts. voice: pitch of the little sounds they make when they talk.
static var ALL: Dictionary = FIRST.merged(Folk.ALL)
const FIRST := {
	"sym": {"name": "Sym", "voice": 1.0, "ink": "2f6f66"},
	"vima": {"name": "Vima", "voice": 1.32, "ink": "b0701c"},
	"maya": {"name": "Maya", "role": "Healer", "voice": 0.92, "ink": "7a4a78", "home": "healer", "loves": ["sage", "chamomile", "tea", "bulb"], "likes": ["wintermint", "lavender", "honey", "posy", "crystal", "salve", "tonic"],
		"about": "Your teacher. Answers questions with better questions. Has never once said 'I told you so', and lets you feel it."},
	"father": {"name": "Father", "role": "Turner of bowls", "voice": 0.70, "ink": "8a4a2c", "home": "home", "loves": ["loaf", "wood", "pumpkin"], "likes": ["pear", "apple", "potato", "corn", "honey", "leek"],
		"about": "Says 'Hm' in eleven ways. You can tell nine of them apart."},
	"ilo": {"name": "Ilo", "role": "Investigator", "voice": 1.55, "ink": "b8641c", "home": "bakery", "loves": ["strawberry", "feather", "crystal", "acorn"], "likes": ["pinecone", "berries", "apple", "stone", "peas", "honey", "bell", "mushrooms"],
		"about": "Eight. Doro's youngest. Collects evidence, mostly of things that are true."},
	"thea": {"name": "Thea", "role": "Teller of stories", "voice": 0.98, "ink": "7a2f4a", "home": "cottage", "loves": ["lavender", "berries", "cup", "syrup"], "likes": ["pear", "tea", "chamomile", "yarn", "posy", "strawberry", "honey"],
		"about": "Seventy-eight. Sees almost nothing and misses less. Sets two cups on the table, always."},
	"doro": {"name": "Doro", "role": "Baker", "voice": 1.08, "ink": "b0502c", "home": "bakery", "loves": ["pumpkin", "honey", "tomato", "tea"], "likes": ["potato", "berries", "cabbage", "corn", "apple", "peas", "mushroom", "leek"],
		"about": "Has been awake since yesterday. Says bread is the only honest clock."},
	"kass": {"name": "Kass", "role": "Trader, passing through", "voice": 0.90, "ink": "2c4a86", "home": "wagon", "loves": ["melon", "copper", "crystal", "bell"], "likes": ["carrot", "corn", "book_blue", "feather", "tomato", "strawberry", "scarf"],
		"about": "Came for a week, nine years ago. Leaves tomorrow, as soon as the wheel is mended."},
	"petra": {"name": "Petra", "role": "Smith", "voice": 0.84, "ink": "8f2f22", "home": "forge", "loves": ["copper", "melon", "salve", "cabbage"], "likes": ["potato", "carrot", "loaf", "tomato", "stone", "wood", "peas"],
		"about": "Says things once. Mended Kass's wheel eight years ago and has not mentioned it."},
	"rhea": {"name": "Rhea", "role": "Weaver", "voice": 1.15, "ink": "9a6a10", "home": "weaver", "loves": ["yarn", "lavender", "berries", "feather"], "likes": ["posy", "sage", "strawberry", "scarf", "mushrooms", "chamomile", "pear"],
		"about": "Deaf since birth and the funniest person in the village. You learned to sign from her when you were six."},
	"sava": {"name": "Elder Sava", "voice": 0.80, "ink": "5b6aa8"},
	"nim": {"name": "Nim", "voice": 1.60, "ink": "4a86a8"},
	"oru": {"name": "Oru", "voice": 0.75, "ink": "5b6aa8"},
	"bel": {"name": "Bel", "voice": 1.18, "ink": "6a78b8"},
	"hask": {"name": "Hask", "voice": 0.86, "ink": "6a78b8"},
	"universe": {"name": "A voice without sound", "voice": 0.5, "ink": "4a3a6a"},
	"someone": {"name": "???", "voice": 1.0, "ink": "5a4a5a"},
}

const VILLAGERS := ["maya", "father", "ilo", "thea", "doro", "kass", "petra", "rhea"]      ## the ones in the story
static var EVERYBODY: Array = VILLAGERS + Folk.ORDER                                        ## and all forty-three one can visit
const HEART := 100                      ## points for one heart
const MOST_HEARTS := 5

## hour, place, what they do there, what they hold. "in" = gone inside.
static var DAY: Dictionary = FIRST_DAY.merged(Folk.DAY)
const FIRST_DAY := {
	"maya": [[0, "healer/door", "in"], [6.3, "healer/table", "knead"], [9.5, "healer/seat", "sit"], [11.0, "cottage/visit", "idle"], [12.5, "healer/table", "knead"], [16.0, "square/seat_a", "sit"], [18.5, "healer/seat", "sit"], [21.5, "healer/door", "in"]],
	"father": [[0, "home/door", "in"], [6.0, "home/seat", "carve", "chisel"], [9.0, "home/bench", "hammer", "hammer"], [12.5, "home/seat", "sit"], [14.0, "home/bench", "hammer", "hammer"], [17.5, "square/seat_c", "sit"], [19.5, "home/seat", "carve", "chisel"], [22.0, "home/door", "in"]],
	"ilo": [[0, "bakery/door", "in"], [7.2, "bakery/counter", "idle"], [8.5, "square/dial", "think"], [10.0, "newest", "ground"], [12.0, "wagon/counter", "idle"], [14.0, "80.5,11.8,200", "write"], [16.0, "cottage/visit", "ground"], [18.0, "square/board", "think"], [20.0, "bakery/door", "in"]],
	"thea": [[0, "cottage/door", "in"], [8.0, "cottage/rocker", "sit"], [11.5, "square/seat_a", "sit"], [14.5, "cottage/rocker", "knit"], [20.5, "cottage/door", "in"]],
	"doro": [[0, "bakery/oven", "knead"], [6.5, "bakery/oven", "carry", "loaf"], [9.0, "76.2,3.9,20", "idle"], [12.0, "bakery/oven", "knead"], [15.0, "78.6,3.7,10", "sweep", "broom"], [17.0, "bakery/oven", "knead"], [19.5, "square/seat_b", "sit"], [21.0, "bakery/door", "in"], [23.0, "bakery/oven", "knead"]],
	"kass": [[0, "wagon/door", "in"], [8.0, "wagon/keeper", "idle"], [12.5, "wagon/seat", "sit"], [13.5, "wagon/keeper", "idle"], [18.0, "forge/wheel", "think"], [19.0, "square/seat_a", "sit"], [22.0, "wagon/door", "in"]],
	"petra": [[0, "forge/door", "in"], [7.0, "forge/anvil", "hammer", "hammer"], [11.0, "forge/seat", "sit"], [12.0, "forge/anvil", "hammer", "hammer"], [17.0, "forge/wheel", "idle"], [18.0, "square/seat_b", "sit"], [19.4, "forge/seat", "sit"], [21.5, "forge/door", "in"]],
	"rhea": [[0, "weaver/door", "in"], [7.5, "weaver/loom", "weave"], [11.0, "weaver/vats", "knead"], [13.0, "weaver/seat", "knit"], [15.0, "weaver/loom", "weave"], [17.5, "81.0,5.9,30", "idle"], [20.0, "weaver/seat", "knit"], [21.5, "weaver/door", "in"]],
}
## In rain and storm everybody keeps to their own roof.
const WET := {
	"maya": [[0, "healer/door", "in"], [6.3, "healer/table", "knead"], [14.0, "healer/seat", "sit"], [21.0, "healer/door", "in"]],
	"father": [[0, "home/door", "in"], [6.0, "home/bench", "hammer", "hammer"], [12.0, "home/seat", "carve", "chisel"], [22.0, "home/door", "in"]],
	"ilo": [[0, "bakery/door", "in"], [7.2, "bakery/counter", "idle"], [12.0, "home/bench", "think"], [17.0, "bakery/counter", "idle"], [20.0, "bakery/door", "in"]],
	"thea": [[0, "cottage/door", "in"], [8.0, "cottage/rocker", "knit"], [20.5, "cottage/door", "in"]],
	"doro": [[0, "bakery/oven", "knead"], [6.5, "bakery/oven", "carry", "loaf"], [12.0, "bakery/oven", "knead"], [21.0, "bakery/door", "in"], [23.0, "bakery/oven", "knead"]],
	"kass": [[0, "wagon/door", "in"], [8.0, "wagon/keeper", "idle"], [20.0, "wagon/door", "in"]],
	"petra": [[0, "forge/door", "in"], [7.0, "forge/anvil", "hammer", "hammer"], [18.0, "forge/seat", "sit"], [21.5, "forge/door", "in"]],
	"rhea": [[0, "weaver/door", "in"], [7.5, "weaver/loom", "weave"], [13.0, "weaver/seat", "knit"], [21.5, "weaver/door", "in"]],
}
const HOLDS_STILL := ["sit", "knit", "carve", "weave", "ground", "lounge", "tea", "write", "kneel", "touch", "lie"]


static func called(id: String) -> String:
	return ALL[id].name if ALL.has(id) else id.capitalize()


## The model a person is drawn with.
static func looks(id: String) -> String:
	return ALL.get(id, {}).get("model", id)


static func by_name(words: String) -> String:
	for id: String in ALL:
		if (ALL[id].name as String).to_lower() == words.to_lower() or id == words.to_lower():
			return id
	return ""


## The line of the timetable that holds at this hour.
static func now(id: String, clock: float, wet: bool) -> Array:
	if in_bed(id):
		return [0, "healer/door", "in"]
	var table := timetable(id, wet)
	var line: Array = table[0] if not table.is_empty() else []
	for l: Array in table:
		if l[0] <= clock:
			line = l
	return line


## Too ill to see anybody.
static func in_bed(id: String) -> bool:
	return id == "maya" and Game.flag("maya_ill") and not Game.flag("maya_well")


## A person's day, dry or wet.
static func timetable(id: String, wet: bool) -> Array:
	return Folk.wet_day(id) if wet and Folk.ALL.has(id) else (WET if wet else DAY).get(id, [])


static func taste(id: String, item: String) -> String:
	if item == "turnip":
		return "turnip"
	if item in ALL[id].get("loves", []):
		return "love"
	if item in ALL[id].get("likes", []):
		return "like"
	return "other"
