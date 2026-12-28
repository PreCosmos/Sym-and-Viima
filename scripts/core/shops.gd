class_name Shops
## Who sells what, where, and when they are there to do it.

const ALL := {
	"kass": {"title": "Kass's wagon", "words": "\"Everything here has a story. The stories are extra.\"", "at": "wagon/counter", "hours": [8.0, 18.0]},
	"doro": {"title": "The bakery", "words": "\"That one is still hot. So is that one. Assume they are all hot.\"", "at": "bakery/counter", "hours": [6.5, 21.0], "goods": ["loaf"]},
	"petra": {"title": "The forge", "words": "\"Prices are on the wall. The wall is over there.\"", "at": "forge/wheel", "hours": [7.0, 19.0], "goods": ["copper", "bell", "stone"]},
	"rhea": {"title": "The loom", "words": "(She signs: Touch everything. That is what wool is for.)", "at": "weaver/vats", "hours": [7.5, 19.0], "goods": ["yarn", "scarf", "feather"]},
	"mirren": {"title": "The bee garden", "words": "\"They have agreed to the price. We voted.\"", "at": "apiary/yard", "hours": [7.0, 19.0], "goods": ["honey"]},
	"oona": {"title": "The flower stall", "words": "\"Take your ti... ti... *time*.\"", "at": "apiary/work_2", "hours": [8.0, 19.0], "goods": ["posy", "packet"]},
	"ottoline": {"title": "The reading room", "words": "(whispered) \"The blue ones we have twice.\"", "at": "library/work", "hours": [8.5, 19.5], "goods": ["book_blue"]},
}


static func goods(id: String, season: int) -> Array:
	if id == "kass":
		return Items.SEEDS_BY_SEASON[season] + Items.ALWAYS
	return ALL[id].get("goods", [])


## Is somebody standing behind their own counter right now?
static func open(id: String) -> bool:
	if not ALL.has(id):
		return false
	var h: Array = ALL[id].hours
	if Game.clock < h[0] or Game.clock > h[1]:
		return false
	var line := People.now(id, Game.clock, Game.is_wet())
	return not line.is_empty() and (line[1] as String).begins_with(People.ALL[id].home)


## What the father's bench can make: everything a wild neighbour might want, once it is known.
static func pieces() -> Array:
	return Items.ALL.keys().filter(func(k: String) -> bool: return Items.ALL[k].kind == "piece")
