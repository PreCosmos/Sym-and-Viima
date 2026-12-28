class_name Errands
## Small notes on the board in the square. Take one, bring what it asks for.
##
## from and to are days of the year (1..56). pay is coins, heart is points with
## whoever asked, gift is something in return.

const ALL := {
	"doro_pears": {"who": "doro", "from": 2, "to": 14, "needs": {"pear": 4}, "pay": 45, "heart": 40, "gift": {"loaf": 1},
		"note": "Need four pears for a cake. Will accept three if you ate one. I will know. D.", "thanks": "Four. I had bet on three. Here, take a loaf, and tell nobody I was wrong."},
	"maya_sage": {"who": "maya", "from": 4, "to": 20, "needs": {"sage": 3}, "pay": 120, "heart": 50,
		"note": "Three bundles of sage before the coughing starts. It always starts on a Thursday. M.", "thanks": "Good. Cut above the second leaf. Somebody taught you well. No, I mean your mother."},
	"petra_stone": {"who": "petra", "from": 3, "to": 24, "needs": {"stone": 10}, "pay": 60, "heart": 40, "gift": {"copper": 1},
		"note": "Stones. Ten. P.", "thanks": "Ten. Hm. Take this, I have more."},
	"ilo_evidence": {"who": "ilo", "from": 5, "to": 26, "needs": {"feather": 1, "acorn": 2, "pinecone": 1}, "pay": 12, "heart": 60,
		"note": "WANTED for an investigation: 1 feather, 2 acorns (from different trees!!), 1 pinecone. Reward: all my money. ILO", "thanks": "This is very good evidence. I don't know what of yet. That comes later."},
	"thea_reeds": {"who": "thea", "from": 6, "to": 22, "needs": {"reeds": 5}, "pay": 55, "heart": 45,
		"note": "Reeds, five, for a chair seat. Not for my chair. Mine is fine. T. (written by Ilo)", "thanks": "Smell that. That is the lake. I mended the other chair, you see. It gets sat in more than you would think."},
	"kass_pumpkin": {"who": "kass", "from": 8, "to": 14, "needs": {"pumpkin": 2}, "pay": 260, "heart": 40,
		"note": "Two pumpkins, handsome, for a customer who is absolutely real. KASS, Trader", "thanks": "Beautiful. Regal. No, there is no customer. I got lonely and I like pumpkins. Take the money."},
	"father_wood": {"who": "father", "from": 9, "to": 28, "needs": {"wood": 12}, "pay": 50, "heart": 40, "gift": {"bowl": 1},
		"note": "Wood. If you see any. No hurry.", "thanks": "Hm. That's the good kind. (He gives you a bowl. It has been ready for a week.)"},
	"rhea_berries": {"who": "rhea", "from": 11, "to": 26, "needs": {"berries": 6}, "pay": 70, "heart": 45, "gift": {"yarn": 1},
		"note": "Six handfuls of berries. For DYE, before anybody makes the pie joke. Rhea", "thanks": "Blue by Friday. If you see a goat that is also blue by Friday, we have not spoken."},
	"maya_mint": {"who": "maya", "from": 18, "to": 28, "needs": {"wintermint": 4}, "pay": 260, "heart": 60,
		"note": "Wintermint, as much as four people would need. It is for four people. M.", "thanks": "This will do more good than anything I say to them. Do not tell them that."},
	"doro_leeks": {"who": "doro", "from": 16, "to": 28, "needs": {"leek": 3}, "pay": 170, "heart": 45, "gift": {"loaf": 2},
		"note": "Leeks for the Long Table soup. The soup is a democracy but the leeks are not optional. D.", "thanks": "You are a good boy and this is going to be a good soup and I have not slept."},
	"petra_crystal": {"who": "petra", "from": 23, "to": 34, "needs": {"crystal": 1}, "pay": 90, "heart": 55, "gift": {"copper": 2},
		"note": "One cave crystal. Not for me. P.", "thanks": "It's for the kid. Don't say who asked."},
	"kass_flowers": {"who": "kass", "from": 31, "to": 42, "needs": {"posy": 3}, "pay": 80, "heart": 50,
		"note": "Flowers. Several. Discretion appreciated. A Traveller", "thanks": "They are for the forge. For the look of the forge. A forge can look like something."},
	"doro_peas": {"who": "doro", "from": 33, "to": 44, "needs": {"peas": 8}, "pay": 260, "heart": 45, "gift": {"loaf": 1},
		"note": "Eight handfuls of peas, shelled or not. If not, send a child. D.", "thanks": "I will not ask how many there were at the start."},
	"rhea_feathers": {"who": "rhea", "from": 34, "to": 46, "needs": {"feather": 3}, "pay": 90, "heart": 45,
		"note": "Three feathers, found, not pulled. I am making something for a friend who thinks she can fly. (Me.) Rhea", "thanks": "Look. If I turn fast enough, they lift. No? Turn faster, then look."},
	"maya_chamomile": {"who": "maya", "from": 35, "to": 50, "needs": {"chamomile": 4}, "pay": 220, "heart": 55,
		"note": "Chamomile. I have run out of ways to tell people to lie down. M.", "thanks": "Take one yourself. You look like somebody who has been counting ceilings."},
	"thea_strawberries": {"who": "thea", "from": 38, "to": 52, "needs": {"strawberry": 4}, "pay": 170, "heart": 55,
		"note": "Strawberries for two. T. (written by Ilo, who also likes strawberries)", "thanks": "Two on this plate and two on that one. Do not look at me like that. I can hear you looking."},
	"petra_tomato": {"who": "petra", "from": 48, "to": 56, "needs": {"tomato": 4}, "pay": 230, "heart": 45,
		"note": "Tomatoes. Hot work. P.", "thanks": "Good. (She eats one like an apple.) Good."},
	"father_corn": {"who": "father", "from": 49, "to": 56, "needs": {"corn": 2}, "pay": 170, "heart": 50,
		"note": "Corn. Two. She used to grow it along that fence.", "thanks": "Hm. (He turns the ear over for a while.) Tastes the same. That's a thing, isn't it."},
}


static func on_board(day: int, errands: Dictionary) -> Array:
	var out := []
	for id: String in ALL:
		if day >= ALL[id].from and day <= ALL[id].to and errands.get(id, "") != "done":
			out.append(id)
	return out


static func is_ready(id: String) -> bool:
	return Game.can_afford_parts(ALL[id].needs)


static func finish(id: String) -> void:
	var e: Dictionary = ALL[id]
	for k: String in e.needs:
		Game.take(k, e.needs[k])
	Game.earn(e.pay)
	Game.like(e.who, e.heart)
	for k: String in e.get("gift", {}):
		Game.present(k, e.gift[k])
	Game.errands[id] = "done"
	Game.count_up("errands", 1)
