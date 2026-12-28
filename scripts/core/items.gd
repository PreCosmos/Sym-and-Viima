class_name Items
## Everything that fits in the satchel. To add something: add a line here, a model
## in art/blender/items.py, and run the two icon tools.
##
## kind: tool, seed, crop, forage, material, remedy, food, gift, piece, special
## price: what Kass pays. cost: what somebody asks for it. meal: strength it gives back.

const ALL := {
	# --- tools: they sit in the first four pockets and never wear out
	"hoe": {"name": "Hoe", "kind": "tool", "text": "Your mother's. The handle fits her hands better than yours, but it is being patient about it."},
	"watering_can": {"name": "Watering can", "kind": "tool", "text": "Holds twenty tiles of rain. Fill it at the well, the brook or the lake."},
	"sickle": {"name": "Sickle", "kind": "tool", "text": "For weeds and tall grass. Nettles have asked to be left out of this."},
	"axe": {"name": "Hatchet", "kind": "tool", "text": "For wood that has already fallen, and stones that think they live here."},

	# --- autumn
	"turnip_seed": {"name": "Turnip seed", "kind": "seed", "crop": "turnip", "cost": 8, "text": "You hate turnips. The seeds do not know this yet."},
	"carrot_seed": {"name": "Carrot seed", "kind": "seed", "crop": "carrot", "cost": 10, "text": "So small that sneezing counts as sowing."},
	"sage_seed": {"name": "Sage seed", "kind": "seed", "crop": "sage", "cost": 12, "text": "Maya buys the leaves, and so does anybody with a cough."},
	"leek_seed": {"name": "Leek seed", "kind": "seed", "crop": "leek", "cost": 14, "text": "Grows in frost, out of spite."},
	"cabbage_seed": {"name": "Cabbage seed", "kind": "seed", "crop": "cabbage", "cost": 18, "text": "Six days of leaves folding themselves around nothing in particular."},
	"pumpkin_seed": {"name": "Pumpkin seed", "kind": "seed", "crop": "pumpkin", "cost": 24, "text": "Needs a week, and forgiveness for the vines."},
	# --- winter
	"wintermint_seed": {"name": "Wintermint seed", "kind": "seed", "crop": "wintermint", "cost": 14, "text": "The only herb that prefers snow. Nobody has asked it why."},
	# --- spring
	"pea_seed": {"name": "Pea seed", "kind": "seed", "crop": "peas", "cost": 14, "text": "Climbs. Keeps giving, if you keep picking."},
	"chamomile_seed": {"name": "Chamomile seed", "kind": "seed", "crop": "chamomile", "cost": 12, "text": "For people who lie awake. Also for people who like daisies."},
	"potato_seed": {"name": "Seed potato", "kind": "seed", "crop": "potato", "cost": 16, "text": "A potato with plans."},
	"strawberry_seed": {"name": "Strawberry plant", "kind": "seed", "crop": "strawberry", "cost": 26, "text": "Gives more every third day. Ilo has been told they belong to you."},
	# --- summer
	"lavender_seed": {"name": "Lavender seed", "kind": "seed", "crop": "lavender", "cost": 14, "text": "Bees will hear about this."},
	"tomato_seed": {"name": "Tomato seed", "kind": "seed", "crop": "tomato", "cost": 24, "text": "Needs a stick to lean on and somebody to tell it that it is doing well."},
	"corn_seed": {"name": "Corn seed", "kind": "seed", "crop": "corn", "cost": 26, "text": "Taller than you by the end. Try not to take it personally."},
	"melon_seed": {"name": "Melon seed", "kind": "seed", "crop": "melon", "cost": 30, "text": "Eight days of water, wearing a stripe."},

	"turnip": {"name": "Turnip", "kind": "crop", "price": 26, "meal": 8, "text": "It looks at you. You look at it. Nobody is happy."},
	"carrot": {"name": "Carrot", "kind": "crop", "price": 34, "meal": 14, "text": "Loud when bitten. The hare can hear one from the next hill."},
	"sage": {"name": "Sage", "kind": "crop", "price": 38, "text": "Smells like Maya's coat."},
	"leek": {"name": "Leek", "kind": "crop", "price": 48, "meal": 10, "text": "An onion that stood up straight."},
	"cabbage": {"name": "Cabbage", "kind": "crop", "price": 62, "meal": 14, "text": "Squeaks when you hold it. Doro says that is how you know."},
	"pumpkin": {"name": "Pumpkin", "kind": "crop", "price": 95, "meal": 18, "text": "Too big for one person, which is the point of pumpkins."},
	"wintermint": {"name": "Wintermint", "kind": "crop", "price": 52, "text": "Cold on the tongue, warm in the chest."},
	"peas": {"name": "Peas", "kind": "crop", "price": 26, "meal": 12, "text": "Half of them never reach the kitchen. It is a tax."},
	"chamomile": {"name": "Chamomile", "kind": "crop", "price": 42, "text": "Little suns on thin necks."},
	"potato": {"name": "Potato", "kind": "crop", "price": 50, "meal": 16, "text": "You dig, and there is more than you put in. It never gets ordinary."},
	"strawberry": {"name": "Strawberry", "kind": "crop", "price": 38, "meal": 14, "text": "Still warm from the bed it slept in."},
	"lavender": {"name": "Lavender", "kind": "crop", "price": 50, "text": "Purple all the way to the smell."},
	"tomato": {"name": "Tomato", "kind": "crop", "price": 44, "meal": 14, "text": "Splits if you flatter it."},
	"corn": {"name": "Corn", "kind": "crop", "price": 70, "meal": 18, "text": "Wears a coat in August."},
	"melon": {"name": "Melon", "kind": "crop", "price": 125, "meal": 26, "text": "Knock. If it says 'hollow', it is ready."},

	# --- gathered
	"pear": {"name": "Pear", "kind": "forage", "price": 10, "cost": 18, "meal": 16, "text": "One for you, one for the deer. The deer has suggested other numbers."},
	"apple": {"name": "Red apple", "kind": "forage", "price": 12, "cost": 20, "meal": 16, "text": "Red enough to be heard across a room."},
	"berries": {"name": "Berries", "kind": "forage", "price": 10, "meal": 10, "text": "Your fingers will be telling people about this until Thursday."},
	"mushroom": {"name": "Chestnut mushroom", "kind": "forage", "price": 14, "meal": 10, "text": "Checked twice. A healer's apprentice who poisons himself never hears the end of it."},
	"mushrooms": {"name": "Red caps", "kind": "forage", "price": 18, "text": "Not for eating. For looking at, and for feeling briefly brave."},
	"posy": {"name": "Wildflowers", "kind": "forage", "price": 16, "cost": 24, "text": "Whatever was in bloom and did not mind."},
	"honey": {"name": "Honey", "kind": "food", "price": 60, "cost": 72, "meal": 30, "text": "The Committee's annual report."},
	"bulb": {"name": "Snowdrop bulb", "kind": "forage", "price": 14, "text": "Asleep. Knows something."},
	"wood": {"name": "Wood", "kind": "material", "price": 3, "cost": 6, "text": "Already fallen. You only ever take what has already fallen."},
	"stone": {"name": "Stone", "kind": "material", "price": 3, "cost": 6, "text": "Older than everybody's opinions."},
	"hay": {"name": "Hay", "kind": "material", "price": 3, "cost": 6, "text": "Summer, folded."},
	"leaves": {"name": "Fallen leaves", "kind": "material", "price": 2, "cost": 5, "text": "An armful. It wants to be a pile."},
	"reeds": {"name": "Reeds", "kind": "material", "price": 4, "cost": 8, "text": "From the edge of the lake. They whistle if you ask nicely."},
	"acorn": {"name": "Acorns", "kind": "material", "price": 4, "text": "Currency, in certain circles."},
	"pinecone": {"name": "Pinecone", "kind": "material", "price": 4, "text": "Opens for sun, closes for rain. More reliable than Kass."},
	"feather": {"name": "Feather", "kind": "material", "price": 8, "cost": 14, "text": "Somebody can spare it."},
	"copper": {"name": "Copper ore", "kind": "material", "price": 22, "cost": 34, "text": "Petra says it is only pretending to be a rock."},
	"crystal": {"name": "Cave crystal", "kind": "material", "price": 40, "text": "Holds on to light for a moment after it is gone."},
	"packet": {"name": "Meadow seed", "kind": "material", "cost": 9, "price": 3, "text": "Clover, daisies, and one that nobody could identify. For making wild places wilder."},

	# --- made at the healer's table
	"tea": {"name": "Quiet tea", "kind": "remedy", "price": 70, "meal": 20, "text": "For people whose thoughts have too many legs."},
	"salve": {"name": "Green salve", "kind": "remedy", "price": 64, "text": "For burns, scrapes, and the pride around them."},
	"tonic": {"name": "Frost tonic", "kind": "remedy", "price": 90, "meal": 25, "text": "For coughs and fevers. Tastes like breathing in a mountain."},
	"syrup": {"name": "Berry syrup", "kind": "remedy", "price": 46, "meal": 15, "text": "For sore throats and for small patients who bite."},

	# --- made by other people
	"loaf": {"name": "Doro's bread", "kind": "food", "price": 10, "cost": 16, "meal": 45, "text": "Warm through the cloth. Do not carry it past anyone you owe a favour."},
	"bell": {"name": "Copper bell", "kind": "gift", "price": 30, "cost": 70, "text": "Petra's work. For finding goats in fog, or for being found."},
	"scarf": {"name": "Wool scarf", "kind": "gift", "price": 40, "cost": 95, "text": "Rhea wove your initials into it, very small, on the side that scratches."},
	"book_blue": {"name": "Blue book", "kind": "gift", "price": 20, "cost": 60, "text": "Kass says it is a novel. It is mostly about tides."},
	"yarn": {"name": "Red yarn", "kind": "gift", "price": 14, "cost": 24, "text": "A scarf that has not decided."},
	"bowl": {"name": "Wooden bowl", "kind": "gift", "price": 24, "cost": 40, "text": "Your father's. He says a good bowl is mostly the part that is not there."},
	"cup": {"name": "Cup", "kind": "gift", "price": 16, "cost": 28, "text": "One of two."},
	"carved_fox": {"name": "Carved fox", "kind": "special", "text": "The size of a thumb. One ear is a little larger. You are calling it character."},
	"songbook": {"name": "Songbook", "kind": "special", "text": "Yours. Nobody knows. Everybody knows."},
	"seed": {"name": "Unlabelled seed", "kind": "special", "text": "From the back of her tin. She labelled everything else."},
	"sunflower": {"name": "Sunflower", "kind": "special", "text": "It is facing east."},
	"letter": {"name": "Letter", "kind": "special", "text": "Folded small."},
	"crystal_lamp": {"name": "Hand lantern", "kind": "special", "icon": "hand_lantern", "model": "hand_lantern", "text": "For caves, and for people who fear them."},

	# --- homes for wild neighbours. needs: what it is made of. room: metres it takes up
	"tall_grass": {"name": "Tall grass", "kind": "piece", "room": 0.45, "needs": {"hay": 2, "packet": 1}, "text": "Somewhere to stand and not be seen, even if everybody can see you."},
	"feed_bowl": {"name": "Feeding bowl", "kind": "piece", "room": 0.3, "needs": {"wood": 2, "acorn": 1}, "text": "A bowl your father says did not work out. It is a perfect bowl."},
	"leaf_pile": {"name": "Leaf pile", "kind": "piece", "room": 0.7, "needs": {"leaves": 4}, "text": "Looks like an accident. Took an hour."},
	"path_stones": {"name": "Stepping stones", "kind": "piece", "room": 0.5, "flat": true, "needs": {"stone": 2}, "text": "So that everybody knows which way you meant."},
	"nest_box": {"name": "Nest box", "kind": "piece", "room": 0.3, "needs": {"wood": 4, "hay": 1}, "text": "A house on a stick, with a shelf for accounts."},
	"clover": {"name": "Clover patch", "kind": "piece", "room": 0.5, "flat": true, "needs": {"packet": 1, "hay": 1}, "text": "Some have four leaves. The hare does not care and eats the luck too."},
	"sett": {"name": "Badger sett", "kind": "piece", "room": 1.2, "needs": {"stone": 5, "wood": 3}, "text": "A hole with a doormat."},
	"river_slide": {"name": "Riverbank slide", "kind": "piece", "room": 1.1, "needs": {"wood": 6}, "text": "It is not a slide. It is a sloping dock. The otter has been told."},
	"river_stones": {"name": "River stones", "kind": "piece", "room": 0.5, "needs": {"stone": 4}, "text": "Round ones, for cracking shells on and for thinking."},
	"owl_house": {"name": "Hollow trunk", "kind": "piece", "room": 0.4, "needs": {"wood": 5, "feather": 2}, "text": "Quiet, dark, faces the stars. Reads well."},
	"garden_lantern": {"name": "Stone lantern", "kind": "piece", "room": 0.3, "needs": {"stone": 3, "copper": 1}, "text": "A small moon that stays where you put it."},
	"fox_den": {"name": "Root den", "kind": "piece", "room": 1.0, "needs": {"wood": 5, "leaves": 2}, "text": "Two ways in, so that nobody has to feel caught."},
	"pond": {"name": "Little pond", "kind": "piece", "room": 1.0, "needs": {"stone": 6, "reeds": 2}, "text": "Knee-deep. A stage, if you are three inches tall."},
	"duck_house": {"name": "Duck house", "kind": "piece", "room": 0.8, "needs": {"wood": 6, "reeds": 3}, "text": "It flies a flag. That was not optional."},
	"skep": {"name": "Straw hive", "kind": "piece", "room": 0.6, "needs": {"hay": 5, "wood": 2}, "text": "Meeting room for several thousand."},
	"flower_patch": {"name": "Flower patch", "kind": "piece", "room": 0.5, "flat": true, "needs": {"packet": 2}, "text": "Planted in no order at all, on purpose."},
	"flat_stone": {"name": "Sunning stone", "kind": "piece", "room": 0.7, "needs": {"stone": 5}, "text": "Holds the afternoon until about eight."},
	"scarecrow": {"name": "Scarecrow", "kind": "piece", "room": 0.4, "needs": {"wood": 2, "hay": 3}, "text": "Wears one of your father's hats. Scares nobody. The birds bring it things."},
	"sapling": {"name": "Pear sapling", "kind": "piece", "room": 0.4, "needs": {"pear": 1, "hay": 1}, "text": "Give it two weeks and it will stop being a stick."},
}

## How people count what isn't simply "a turnip, two turnips".
const COUNTED := {
	"sage": "bundle of sage", "lavender": "bundle of lavender", "chamomile": "sprig of chamomile", "wintermint": "sprig of wintermint", "corn": "ear of corn",
	"peas": "handful of peas", "berries": "handful of berries", "mushrooms": "red cap", "posy": "bunch of wildflowers", "honey": "jar of honey", "loaf": "loaf of Doro's bread",
	"wood": "piece of wood", "hay": "armful of hay", "leaves": "armful of fallen leaves", "reeds": "reed", "acorn": "acorn", "copper": "lump of copper ore", "yarn": "ball of red yarn",
	"packet": "packet of meadow seed", "tea": "cup of quiet tea", "salve": "jar of green salve", "tonic": "bottle of frost tonic", "syrup": "bottle of berry syrup",
	"tall_grass": "patch of tall grass", "path_stones": "row of stepping stones", "river_stones": "heap of river stones",
}
const NUMBERS := ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve"]

## season: 0..3 when it may be sown. days until ripe. again: days until the next picking.
const CROPS := {
	"turnip": {"seasons": [0, 2], "days": 3}, "carrot": {"seasons": [0, 2], "days": 4}, "sage": {"seasons": [0, 2, 3], "days": 4}, "leek": {"seasons": [0, 1], "days": 5},
	"cabbage": {"seasons": [0], "days": 6}, "pumpkin": {"seasons": [0], "days": 7}, "wintermint": {"seasons": [1], "days": 4},
	"peas": {"seasons": [2], "days": 4, "again": 2}, "chamomile": {"seasons": [2, 3], "days": 4}, "potato": {"seasons": [2], "days": 5},
	"strawberry": {"seasons": [2, 3], "days": 6, "again": 3}, "lavender": {"seasons": [3], "days": 4}, "tomato": {"seasons": [3], "days": 6, "again": 3},
	"corn": {"seasons": [3], "days": 7}, "melon": {"seasons": [3], "days": 8},
}

const REMEDIES := {
	"salve": {"sage": 1, "berries": 1}, "syrup": {"berries": 2, "pear": 1}, "tea": {"chamomile": 2}, "tonic": {"wintermint": 2, "berries": 1},
}

## What Kass sells, by season. Everything else is there all year.
const SEEDS_BY_SEASON := [
	["turnip_seed", "carrot_seed", "sage_seed", "leek_seed", "cabbage_seed", "pumpkin_seed"],
	["wintermint_seed", "leek_seed"],
	["turnip_seed", "carrot_seed", "pea_seed", "chamomile_seed", "potato_seed", "sage_seed", "strawberry_seed"],
	["lavender_seed", "tomato_seed", "corn_seed", "melon_seed", "chamomile_seed", "sage_seed"],
]
const ALWAYS := ["packet", "pear", "apple", "feather", "book_blue"]

const TOOLS := ["hoe", "watering_can", "sickle", "axe"]


static func has(id: String) -> bool:
	return ALL.has(id)


static func called(id: String) -> String:
	return ALL[id].name if ALL.has(id) else id.capitalize()


## The thing in the right number: "feather", "feathers", "bundles of sage".
static func noun(id: String, n := 1) -> String:
	var one: String = COUNTED.get(id, called(id).to_lower())
	if n == 1:
		return one
	var head := one.get_slice(" of ", 0)
	var rest := one.substr(head.length())
	if head == "loaf":
		head = "loaves"
	elif head.ends_with("y"):
		head = head.trim_suffix("y") + "ies"
	elif head.ends_with("o") or head.ends_with("x") or head.ends_with("ch"):
		head += "es"
	elif not head.ends_with("s"):
		head += "s"
	return head + rest


## "an acorn", "three jars of honey", "14 stones".
static func some(id: String, n := 1) -> String:
	var it := noun(id, n)
	if n == 1:
		return ("an " if it[0] in "aeiou" else "a ") + it
	return "%s %s" % [NUMBERS[n] if n < NUMBERS.size() else str(n), it]


## What somebody likes: "pears", "honey".
static func in_general(id: String) -> String:
	if not COUNTED.has(id):
		return noun(id, 2)
	return called(id) if called(id).begins_with("Doro") else called(id).to_lower()


## "a nest box, two leaf piles and a feeding bowl"
static func together(words: Array) -> String:
	return "".join(words) if words.size() < 2 else ", ".join(words.slice(0, -1)) + " and " + String(words[-1])


static func text(id: String) -> String:
	return ALL.get(id, {}).get("text", "")


static func kind(id: String) -> String:
	return ALL[id].kind if ALL.has(id) else ""


static func price(id: String) -> int:
	return int(ALL.get(id, {}).get("price", 0))


static func cost(id: String) -> int:
	return int(ALL.get(id, {}).get("cost", 0))


static func meal(id: String) -> int:
	return int(ALL.get(id, {}).get("meal", 0))


static var _icons := {}


static func icon(id: String) -> Texture2D:
	if not _icons.has(id):
		var file: String = ALL.get(id, {}).get("icon", "packet" if kind(id) == "seed" else id)
		var path := "res://assets/icons/items/%s.png" % file
		_icons[id] = load(path) if ResourceLoader.exists(path) else null
		if kind(id) == "seed" and file == "packet" and _icons[id]:
			_icons[id] = _label(_icons[id], icon(ALL[id].crop))
	return _icons[id]


## A packet with a picture of what will come of it.
static func _label(packet: Texture2D, crop: Texture2D) -> Texture2D:
	var a := packet.get_image()
	var b := crop.get_image() if crop else null
	if a == null or b == null:
		return packet
	a = a.duplicate()
	b = b.duplicate()
	for i: Image in [a, b]:
		if i.is_compressed():
			i.decompress()
		i.clear_mipmaps()
		i.convert(Image.FORMAT_RGBA8)
	var n := int(a.get_width() * 0.50)
	b.resize(n, n, Image.INTERPOLATE_LANCZOS)
	a.blend_rect(b, Rect2i(0, 0, n, n), Vector2i(int(a.get_width() * 0.245), int(a.get_height() * 0.36)))
	return ImageTexture.create_from_image(a)


static func model(id: String) -> PackedScene:
	var file: String = ALL.get(id, {}).get("model", "packet" if kind(id) == "seed" else id)
	return load("res://assets/models/items/%s.glb" % file)


static var _meshes := {}


## Just the mesh of a thing (or of one stage of a crop), shared by everybody who asks.
static func mesh(id: String, stage := "item") -> Mesh:
	var key := id + "@" + stage
	if not _meshes.has(key):
		var node := thing(id, stage)
		_meshes[key] = (node.find_children("*", "MeshInstance3D", true, false)[0] as MeshInstance3D).mesh
		node.free()
	return _meshes[key]


## The thing itself, ready to hold or put down. Crop files hold several stages.
static func thing(id: String, stage := "item") -> Node3D:
	var node: Node3D = model(id).instantiate()
	var parts := node.find_children("*", "MeshInstance3D", true, false)
	if parts.any(func(m: Node) -> bool: return String(m.name) == stage):
		for m: Node in parts:
			if String(m.name) != stage:
				m.get_parent().remove_child(m)
				m.free()
	return node
