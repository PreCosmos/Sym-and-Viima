class_name Neighbours
## The wild half of the valley: who might move in, what they need, and what they teach.
##
## pieces: what has to stand together (within NEAR metres of the first one).
## where: woods, meadow, shore or any. life: how lively the valley must be first.
## awake: hours when they are about. likes: food that wins them over.

const NEAR := 6.0

const ALL := {
	"pear": {"name": "Pear", "kind": "Deer", "life": 0, "pieces": {"tall_grass": 2, "feed_bowl": 1}, "where": "woods", "seasons": [0, 1, 2, 3], "awake": [5.0, 21.0], "likes": ["pear", "apple", "cabbage"], "roam": 7.0,
		"knack": "meadow", "hint": "Something with careful feet stands at the edge of the trees and pretends to be a tree. It would like tall grass to be shy in, and a bowl that is somehow never empty.",
		"about": "Eats from your hand and has opinions about the shape of the slices."},
	"button": {"name": "Button", "kind": "Hedgehog", "life": 0, "pieces": {"leaf_pile": 2}, "where": "any", "seasons": [0, 1, 2, 3], "awake": [16.0, 27.0], "likes": ["mushroom", "berries", "apple"], "roam": 4.0,
		"knack": "rustle", "hint": "Two piles of leaves, close enough to run between. Whoever lives there will insist that nobody lives there.",
		"about": "A coat brush with ambitions. Goes through leaves the way other people go through drawers."},
	"tax": {"name": "Tax", "kind": "Squirrel", "life": 0, "pieces": {"nest_box": 1, "feed_bowl": 1}, "where": "woods", "seasons": [0, 1, 2, 3], "awake": [6.0, 19.0], "likes": ["acorn", "pinecone", "pear"], "roam": 6.0,
		"knack": "cache", "hint": "Somebody has been taking one acorn in five, and leaving the other four very neatly. They need a proper box between the trees, and a bowl to count into.",
		"about": "Takes a share of everything. Keeps no records and forgets nothing, except where it put it."},
	"soon": {"name": "Soon", "kind": "Hare", "life": 0, "pieces": {"clover": 3}, "where": "meadow", "seasons": [0, 1, 2, 3], "awake": [5.0, 20.0], "likes": ["carrot", "cabbage", "peas"], "roam": 11.0,
		"knack": "bound", "hint": "Three patches of clover, out in the open, with nothing in the way of leaving. It will not promise to stay. It will say: soon.",
		"about": "Always about to go. Has been about to go since it got here."},
	"uncle": {"name": "Uncle", "kind": "Badger", "life": 3, "pieces": {"sett": 1, "path_stones": 1}, "where": "woods", "seasons": [0, 1, 2, 3], "awake": [17.0, 30.0], "likes": ["potato", "mushroom", "honey", "carrot"], "roam": 5.0,
		"knack": "dig", "hint": "A proper front door under the trees, with stones leading up to it so that visitors wipe their feet. He is particular, and he comes home late.",
		"about": "Grumbles while helping. Would like it noted that he is not helping."},
	"who": {"name": "Who", "kind": "Owl", "life": 3, "pieces": {"owl_house": 1, "tall_grass": 1}, "where": "woods", "dark": true, "seasons": [0, 1, 2, 3], "awake": [18.5, 30.0], "likes": ["mushrooms", "book_blue", "berries"], "roam": 5.0,
		"knack": "hush", "hint": "A hollow place among trees where no lamp reaches. Quiet. Some tall grass, for listening to.",
		"about": "Asks the same question every night and seems to like your answers less and less."},
	"maybe": {"name": "Maybe", "kind": "Fox", "life": 3, "pieces": {"fox_den": 1, "feed_bowl": 1}, "where": "woods", "seasons": [0, 1, 2, 3], "awake": [16.0, 31.0], "likes": ["loaf", "berries", "melon"], "roam": 9.0,
		"knack": "nose", "hint": "Two ways in and two ways out, and a bowl left where nobody will make a speech about it.",
		"about": "Will come if you do not call. Will consider it if you do not look."},
	"rumor": {"name": "Rumor", "kind": "Otter", "life": 3, "pieces": {"river_slide": 1, "river_stones": 1}, "where": "shore", "seasons": [0, 1, 2, 3], "awake": [6.0, 21.0], "likes": ["stone", "apple", "peas"], "roam": 7.0,
		"knack": "rill", "hint": "Round stones at the water's edge, and something to go down very fast while looking serious.",
		"about": "Heard it from the brook, who heard it from the rain. Passes everything on, including water."},
	"admiral": {"name": "Admiral", "kind": "Duck", "life": 6, "pieces": {"duck_house": 1, "tall_grass": 1}, "where": "shore", "seasons": [0, 2, 3], "awake": [6.0, 20.0], "likes": ["corn", "peas", "loaf", "tomato"], "roam": 9.0,
		"knack": "paddle", "hint": "A house on legs by the lake, with a flag. The flag matters more than the house.",
		"about": "Inspects the shore twice a day and has found it wanting."},
	"drama": {"name": "Drama", "kind": "Frog", "life": 6, "pieces": {"pond": 1, "tall_grass": 1}, "where": "any", "seasons": [2, 3], "awake": [15.0, 28.0], "likes": ["berries", "strawberry", "tomato"], "roam": 1.6,
		"knack": "rainsong", "hint": "In spring: a small stage with water on it, and tall grass for a curtain.",
		"about": "Has one song. It is about rain. It has eleven verses, and the rain comes at the end."},
	"committee": {"name": "The Committee", "kind": "Bees", "life": 6, "pieces": {"skep": 1, "flower_patch": 3}, "where": "any", "seasons": [2, 3], "awake": [7.0, 19.0], "likes": ["lavender", "posy", "chamomile"], "roam": 3.0,
		"knack": "hum", "hint": "Three beds of flowers around a house made of straw. All decisions are taken together and last about four minutes.",
		"about": "Nobody has ever seen them disagree, or arrive at the same time."},
	"hurry": {"name": "Hurry", "kind": "Tortoise", "life": 9, "pieces": {"flat_stone": 1, "clover": 2}, "where": "meadow", "seasons": [2, 3], "awake": [8.0, 19.0], "likes": ["strawberry", "melon", "cabbage", "tomato"], "roam": 2.5,
		"knack": "patience", "hint": "A flat stone that holds the sun, and clover close enough that it need not get up. It set out for your garden in the autumn. It is nearly there.",
		"about": "Two hundred years old, or a stone with a face. Ilo is collecting evidence."},
}

## What the friends teach. passive: works by itself, the others are used like a tool.
const KNACKS := {
	"meadow": {"name": "Meadow", "strength": 6, "text": "Tall grass and flowers grow where you stand, and wild neighbours feel at home."},
	"rustle": {"name": "Rustle", "strength": 4, "text": "Clears weeds and gathers everything loose around you."},
	"cache": {"name": "Cache", "strength": 6, "text": "Buries a pear and trusts it. A tree comes up."},
	"bound": {"name": "Bound", "passive": true, "text": "You run faster and jump higher, and arrive slightly before you meant to."},
	"dig": {"name": "Dig", "strength": 5, "text": "Turns nine tiles at once and breaks the stones that nothing else would move."},
	"hush": {"name": "Hush", "passive": true, "text": "The dark is lighter for you, and small things do not run away."},
	"nose": {"name": "Nose", "strength": 3, "text": "Tells you where something is buried. The digging is your problem."},
	"rill": {"name": "Rill", "strength": 4, "text": "Waters nine tiles at once, without a can and without an explanation."},
	"paddle": {"name": "Paddle", "passive": true, "text": "You wade much deeper than anybody should, and stay dry above the belt."},
	"rainsong": {"name": "Rainsong", "strength": 8, "text": "Tomorrow it will rain. The garden drinks. The lake stays dark."},
	"hum": {"name": "Hum", "strength": 10, "text": "Nine plants grow a whole day in a minute. Once a day, by order of the Committee."},
	"patience": {"name": "Patience", "strength": 0, "text": "Sit down anywhere. An hour goes by, and leaves you better than it found you."},
}

const LIFE_WORDS := [[0, "Quiet"], [3, "Stirring"], [6, "Awake"], [9, "Busy"], [14, "Loud"], [20, "Singing"]]

static var _trees := {}


static func kind_of(id: String) -> String:
	return ALL[id].kind


static func life_word(life: int) -> String:
	var word := "Quiet"
	for l: Array in LIFE_WORDS:
		if life >= l[0]:
			word = l[1]
	return word


static func is_awake(id: String, clock: float) -> bool:
	var h: Array = ALL[id].awake
	return (clock >= h[0] and clock < h[1]) or clock + 24.0 < h[1]


## How many trees stand within reach.
static func trees_near(x: float, z: float, reach := 11.0) -> int:
	if _trees.is_empty():
		Land.ready()
		for kind: String in ["oak", "maple", "birch", "pine", "willow", "pear", "cherry"]:
			for p: Array in Land.data.props.get(kind, []):
				var k := Vector2i(floori(p[0] / 12.0), floori(p[2] / 12.0))
				if not _trees.has(k):
					_trees[k] = []
				_trees[k].append(Vector2(p[0], p[2]))
	var n := 0
	var c := Vector2i(floori(x / 12.0), floori(z / 12.0))
	for i in range(-1, 2):
		for j in range(-1, 2):
			for t: Vector2 in _trees.get(c + Vector2i(i, j), []):
				if t.distance_to(Vector2(x, z)) < reach:
					n += 1
	return n


static func water_near(x: float, z: float, reach := 8.0) -> bool:
	for i in 16:
		var a := TAU * i / 16
		for r: float in [reach * 0.4, reach * 0.7, reach]:
			if Land.height(x + cos(a) * r, z + sin(a) * r) < -0.15:
				return true
	return false


static func lamp_near(x: float, z: float, reach := 13.0) -> bool:
	for b: Array in Land.data.things.lamp_post:
		if Vector2(b[0] - x, b[2] - z).length() < reach:
			return true
	return false


## What is wrong with this place, in words, or "" if it is just right.
static func complaint(id: String, x: float, z: float) -> String:
	var n: Dictionary = ALL[id]
	if n.get("dark", false) and lamp_near(x, z):
		return "Too close to a lamp."
	match n.where as String:
		"woods":
			if trees_near(x, z) < 3:
				return "It wants more trees around it."
		"meadow":
			if trees_near(x, z, 7.0) > 1:
				return "Too many trees. It wants open ground."
		"shore":
			if not water_near(x, z):
				return "Too far from the water."
	return ""


## Looks through everything Sym has put down for a home that fits. Returns the
## middle of it, or null. `homes` is a list of {id, x, z, yaw}.
static func find_home(id: String, homes: Array) -> Variant:
	var need: Dictionary = ALL[id].pieces
	var first: String = need.keys()[0]
	for h: Dictionary in homes:
		if h.id != first:
			continue
		var have := {}
		var mid := Vector2.ZERO
		var n := 0
		for o: Dictionary in homes:
			if need.has(o.id) and Vector2(o.x - h.x, o.z - h.z).length() <= NEAR and have.get(o.id, 0) < need[o.id]:
				have[o.id] = have.get(o.id, 0) + 1
				mid += Vector2(o.x, o.z)
				n += 1
		var enough := true
		for k: String in need:
			enough = enough and have.get(k, 0) >= need[k]
		if enough and complaint(id, h.x, h.z) == "":
			mid /= n
			return Vector3(mid.x, 0, mid.y)
	return null
