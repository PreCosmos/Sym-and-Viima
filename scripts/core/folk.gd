class_name Folk
## The thirty-five people of Upper Lane and Lower Green. The same things that people.gd
## knows about the others, house by house. What they look like is in art/folk_looks.py,
## what they say in dialogue/people_<name>.dlg, and what they need help with in quests.gd.

const ALL := {
	# --- the inn: The Second Supper
	"odile": {"name": "Odile", "role": "Innkeeper", "voice": 0.94, "ink": "7a2f3c", "home": "inn", "loves": ["honey", "copper", "leek", "syrup"], "likes": ["loaf", "tomato", "potato", "bell", "peas", "wood"],
		"about": "Lays one place too many every night. It has been needed every night."},
	"bram": {"name": "Bram", "role": "Cook", "voice": 0.78, "ink": "a8542c", "home": "inn", "loves": ["leek", "sage", "tomato", "pumpkin"], "likes": ["carrot", "cabbage", "mushroom", "potato", "peas", "corn", "honey"],
		"about": "Cries at onions, weddings, and a well-made pie. It is not always the onions."},
	"tamsin": {"name": "Tamsin", "role": "Writer of songs", "voice": 1.30, "ink": "b23a5a", "home": "inn", "loves": ["feather", "strawberry", "book_blue", "bell"], "likes": ["apple", "berries", "posy", "crystal", "yarn", "pear"],
		"about": "Seventeen. Has written forty songs, and nothing in the world rhymes with 'tablecloth'."},
	# --- the school
	"wren": {"name": "Wren", "role": "Teacher", "voice": 1.12, "ink": "4a4a8a", "home": "school", "loves": ["apple", "book_blue", "tea", "acorn"], "likes": ["pinecone", "leaves", "posy", "feather", "cup", "pear"],
		"about": "Has twenty hooks for coats and four coats. Teaches as if there were twenty."},
	"col": {"name": "Col", "role": "Caretaker and ringer of the bell", "voice": 0.72, "ink": "4a5a4a", "home": "school", "loves": ["loaf", "tonic", "scarf", "copper"], "likes": ["potato", "wood", "apple", "tea", "stone", "leek"],
		"about": "At war with a crow. The crow is winning, and Col has started to respect it."},
	# --- the post office
	"fenn": {"name": "Fenn", "role": "Postman", "voice": 1.10, "ink": "2f5f8a", "home": "post_house", "loves": ["salve", "carrot", "loaf", "strawberry"], "likes": ["apple", "pear", "berries", "corn", "scarf", "peas"],
		"about": "Runs everywhere. Afraid of nothing except geese, and there are geese."},
	"agda": {"name": "Agda", "role": "Postmistress", "voice": 0.88, "ink": "6a3a5a", "home": "post_house", "loves": ["lavender", "tea", "cup", "chamomile"], "likes": ["honey", "yarn", "pear", "wintermint", "posy", "berries"],
		"about": "Can tell by the weight of a letter whether it is good news. Hands over the bad ones in person."},
	# --- the mill
	"garrick": {"name": "Garrick", "role": "Miller", "voice": 0.74, "ink": "5a5a6a", "home": "mill", "loves": ["corn", "wood", "tonic", "pumpkin"], "likes": ["loaf", "stone", "potato", "leek", "hay", "salve"],
		"about": "Expects the worst, cheerfully. Says it saves time."},
	"lunet": {"name": "Lunet", "role": "Flyer of kites", "voice": 1.52, "ink": "3f7fb0", "home": "mill", "loves": ["feather", "yarn", "strawberry", "reeds"], "likes": ["apple", "berries", "acorn", "bell", "leaves", "peas"],
		"about": "Nine. Knows where the wind is going, and would like to know when it is coming back."},
	"osk": {"name": "Osk", "role": "Miller's hand", "voice": 0.66, "ink": "7a5a3a", "home": "mill", "loves": ["honey", "posy", "chamomile", "clover"], "likes": ["loaf", "pear", "potato", "corn", "carrot", "hay"],
		"about": "Carries two sacks under each arm and apologises to moths."},
	# --- the music house
	"anselm": {"name": "Anselm", "role": "Maker of violins", "voice": 0.82, "ink": "7a4a2c", "home": "music", "loves": ["wood", "honey", "pear", "tea"], "likes": ["yarn", "copper", "cup", "sage", "leaves", "lavender"],
		"about": "Has made sixty-one violins. Sixty of them sing. He would rather talk about those."},
	"linnea": {"name": "Linnea", "role": "Singer and teacher of dancing", "voice": 1.20, "ink": "8a3a7a", "home": "music", "loves": ["syrup", "lavender", "scarf", "strawberry"], "likes": ["honey", "posy", "tea", "feather", "berries", "crystal"],
		"about": "The loveliest voice in the valley, according to her hat stand, which is the only one who has heard it."},
	# --- the library, and the press behind it
	"ottoline": {"name": "Ottoline", "role": "Librarian", "voice": 0.96, "ink": "5a3f82", "home": "library", "loves": ["book_blue", "tea", "chamomile", "leaves"], "likes": ["wintermint", "cup", "feather", "pear", "lavender", "apple"],
		"about": "Whispers. Also outdoors. Also at you, across the square, and you hear every word."},
	"corvin": {"name": "Corvin", "role": "Printer of the Leth Observer", "voice": 0.92, "ink": "2f3a4a", "home": "library", "loves": ["berries", "copper", "mushrooms", "loaf"], "likes": ["feather", "tea", "book_blue", "stone", "tomato", "leek"],
		"about": "Prints a newspaper in a place where nothing happens. It comes out every week, with corrections."},
	# --- the tailor's, and the clocks
	"fabian": {"name": "Fabian", "role": "Tailor", "voice": 1.02, "ink": "b03a6a", "home": "tailor", "loves": ["yarn", "scarf", "melon", "crystal"], "likes": ["posy", "strawberry", "feather", "lavender", "book_blue", "cup"],
		"about": "Has never seen a pair of trousers that did not hurt him personally."},
	"edda": {"name": "Edda", "role": "Clockmaker", "voice": 0.90, "ink": "3f6a68", "home": "tailor", "loves": ["copper", "crystal", "tea", "acorn"], "likes": ["pinecone", "honey", "cup", "bell", "pear", "stone"],
		"about": "Every clock in her shop tells a different time. She says they are all right, just not at once."},
	# --- the star tower
	"calla": {"name": "Calla", "role": "Watcher of stars", "voice": 1.06, "ink": "3c4290", "home": "tower", "loves": ["crystal", "tea", "mushrooms", "scarf"], "likes": ["berries", "loaf", "cup", "book_blue", "pear", "bulb"],
		"about": "Gets up when you go to bed. Says good morning at nine in the evening and means it."},
	"idris": {"name": "Idris", "role": "Maker of maps", "voice": 0.98, "ink": "3f6a4a", "home": "tower", "loves": ["feather", "salve", "book_blue", "bell"], "likes": ["pinecone", "apple", "stone", "mushroom", "acorn", "loaf"],
		"about": "Draws the best maps in four valleys. Is usually lost. Sees no contradiction."},
	"rook": {"name": "Rook", "role": "Sweep and thatcher", "voice": 1.04, "ink": "3a3440", "home": "tower", "loves": ["acorn", "hay", "bell", "salve"], "likes": ["reeds", "feather", "apple", "loaf", "pinecone", "clover"],
		"about": "Lives on other people's roofs. Touches wood, throws salt, and greets every magpie by rank."},
	# --- the farm
	"berit": {"name": "Berit", "role": "Farmer", "voice": 0.86, "ink": "8a4a2a", "home": "farm", "loves": ["pumpkin", "corn", "tea", "salve"], "likes": ["potato", "cabbage", "hay", "carrot", "loaf", "honey", "turnip"],
		"about": "Has not sat down since a Tuesday in her thirties. Has a scarecrow called Bernard who does it for her."},
	"aldo": {"name": "Aldo", "role": "Farmer, and proud of the jokes", "voice": 0.80, "ink": "a86a1c", "home": "farm", "loves": ["corn", "peas", "tomato", "loaf"], "likes": ["potato", "leek", "carrot", "pumpkin", "melon", "honey"],
		"about": "Makes a pun for every occasion and then waits. He will wait as long as it takes."},
	"nessa": {"name": "Nessa", "role": "The older twin, by nine minutes", "voice": 1.36, "ink": "b0502c", "home": "farm", "loves": ["reeds", "melon", "feather", "copper"], "likes": ["apple", "pear", "corn", "strawberry", "stone", "berries"],
		"about": "Fourteen. Would like it noted that she is not Nico."},
	"nico": {"name": "Nico", "role": "The younger twin, for now", "voice": 1.28, "ink": "2f7a5a", "home": "farm", "loves": ["yarn", "strawberry", "honey", "berries"], "likes": ["apple", "pear", "peas", "scarf", "feather", "corn"],
		"about": "Fourteen. Has a secret. It is a very soft secret, and it is nearly long enough to go round a neck."},
	"wim": {"name": "Wim", "role": "Inventor of nearly everything", "voice": 0.76, "ink": "7a5a2a", "home": "farm", "loves": ["copper", "bell", "stone", "honey"], "likes": ["wood", "acorn", "loaf", "pear", "tonic", "crystal"],
		"about": "Eighty-four. Invented the wheelbarrow, the yawn and the month of March. Is still waiting for a thank-you letter."},
	# --- the pottery
	"juno": {"name": "Juno", "role": "Potter", "voice": 1.18, "ink": "4a7a3a", "home": "pottery", "loves": ["reeds", "mushrooms", "stone", "strawberry"], "likes": ["berries", "leaves", "clover", "peas", "bowl", "apple"],
		"about": "Makes bowls, jugs and plates. All of them turn out to be frogs."},
	"matthis": {"name": "Matthis", "role": "Blower of glass", "voice": 0.90, "ink": "2f7a8a", "home": "pottery", "loves": ["crystal", "syrup", "cup", "bulb"], "likes": ["tea", "honey", "posy", "copper", "wintermint", "loaf"],
		"about": "Says one sentence a day, usually about the weather, usually while looking at Juno."},
	# --- the joinery
	"hollis": {"name": "Hollis", "role": "Carpenter", "voice": 0.84, "ink": "a85a24", "home": "joinery", "loves": ["wood", "loaf", "tomato", "tea"], "likes": ["pinecone", "acorn", "honey", "copper", "pear", "corn"],
		"about": "Is nearly finished with eleven things. Has been nearly finished with one of them for six years."},
	"saskia": {"name": "Saskia", "role": "Builder of boats", "voice": 0.96, "ink": "2f5a7a", "home": "joinery", "loves": ["reeds", "copper", "melon", "scarf"], "likes": ["wood", "apple", "tonic", "corn", "salve", "yarn"],
		"about": "Builds boats four days' walk from the sea. Says that is the sea's problem."},
	"pim": {"name": "Pim", "role": "Dragon", "voice": 1.66, "ink": "3f8a4a", "home": "joinery", "loves": ["strawberry", "crystal", "mushrooms", "pinecone"], "likes": ["apple", "berries", "feather", "carrot", "acorn", "stone", "honey"],
		"about": "Five. Is a dragon. Goes to bed at seven, because dragons do."},
	# --- the bee garden
	"mirren": {"name": "Mirren", "role": "Keeper of bees", "voice": 0.98, "ink": "a8701c", "home": "apiary", "loves": ["lavender", "posy", "clover", "packet"], "likes": ["chamomile", "pear", "strawberry", "tea", "apple", "sage"],
		"about": "Tells the bees everything first. If you want to know something, ask the bees."},
	"tobin": {"name": "Tobin", "role": "Suspect", "voice": 1.40, "ink": "8a5a1c", "home": "apiary", "loves": ["pinecone", "feather", "bell", "melon"], "likes": ["acorn", "apple", "honey", "strawberry", "stone", "mushrooms"],
		"about": "Twelve. It was him. Whatever it was."},
	"oona": {"name": "Oona", "role": "Florist, with hay fever", "voice": 1.22, "ink": "c0507a", "home": "apiary", "loves": ["salve", "tonic", "bulb", "crystal"], "likes": ["tea", "syrup", "scarf", "apple", "yarn", "wintermint"],
		"about": "Loves flowers more than anybody alive, and has never been able to smell one."},
	# --- the upturned boat
	"joss": {"name": "Joss", "role": "Angler", "voice": 0.88, "ink": "3f6a7a", "home": "hull", "loves": ["loaf", "tonic", "reeds", "mushroom"], "likes": ["tomato", "tea", "pear", "corn", "potato", "wood"],
		"about": "Has fished in the lake for twenty years and never caught anything. Describes this as going very well."},
	"marit": {"name": "Marit", "role": "Soap maker, and the news", "voice": 1.10, "ink": "8a4a6a", "home": "hull", "loves": ["lavender", "wintermint", "honey", "scarf"], "likes": ["chamomile", "sage", "posy", "berries", "strawberry", "tomato"],
		"about": "Does everybody's washing, and so knows everything. Only passes on the clean parts."},
	"sunniva": {"name": "Sunniva", "role": "Captain", "voice": 0.80, "ink": "2f3f6a", "home": "hull", "loves": ["tonic", "bell", "book_blue", "potato"], "likes": ["wintermint", "copper", "loaf", "scarf", "apple", "melon"],
		"about": "Forty years at sea, and then she walked inland with an oar on her shoulder until somebody asked what it was."},
}
const WHERE := {"inn": "Look around the inn on Upper Lane, north of the square.", "school": "Look around the school with the bell, on Upper Lane.", "post_house": "Look around the post office, on Upper Lane.",
	"mill": "Look around the windmill.", "music": "Look around the pink house near the mill.", "library": "Look around the violet house on Upper Lane.", "tailor": "Look around the house with the clocks.",
	"tower": "Look around the star tower.", "farm": "Look around the farm on Lower Green, south of the weaver's.", "pottery": "Look around the pottery on Lower Green.", "joinery": "Look around the joiner's, by the unfinished boat.",
	"apiary": "Look around the bee garden on Lower Green.", "hull": "Look around the upturned boat on Lower Green."}
const ORDER := ["odile", "bram", "tamsin", "wren", "col", "fenn", "agda", "garrick", "lunet", "osk", "anselm", "linnea", "ottoline", "corvin", "fabian", "edda", "calla", "idris", "rook",
	"berit", "aldo", "nessa", "nico", "wim", "juno", "matthis", "hollis", "saskia", "pim", "mirren", "tobin", "oona", "joss", "marit", "sunniva"]

## hour, place, what they do there, what they hold. "in" = gone inside. See people.gd.
const DAY := {
	"odile": [[0, "inn/door", "in"], [7.5, "inn/yard", "sweep", "broom"], [9.5, "inn/seat", "write"], [11.5, "inn/yard_2", "carry", "basket"], [14.5, "82.6,14.2,170", "idle"], [16.5, "inn/yard_2", "idle"], [23.0, "inn/door", "in"]],
	"bram": [[0, "inn/door", "in"], [8.0, "inn/work", "knead"], [12.0, "inn/work_2", "carry", "loaf"], [14.0, "inn/seat_2", "sit"], [15.5, "inn/work", "knead"], [20.5, "inn/seat", "sit"], [22.0, "inn/door", "in"]],
	"tamsin": [[0, "inn/door", "in"], [9.0, "inn/table_a2", "write"], [11.0, "music/work_2", "sing"], [13.5, "84.2,12.6,220", "write"], [17.0, "inn/song", "sing"], [21.5, "inn/door", "in"]],
	"wren": [[0, "school/door", "in"], [7.8, "school/work", "talk"], [12.0, "school/seat", "read"], [13.5, "school/work", "talk"], [16.0, "library/yard", "read"], [18.5, "inn/table_b", "sit"], [20.5, "school/door", "in"]],
	"col": [[0, "school/door", "in"], [7.0, "school/work_2", "sweep", "broom"], [11.0, "school/seat_2", "sit"], [13.0, "school/work_2", "sweep", "broom"], [16.0, "post_house/yard", "idle"], [17.0, "school/yard", "think"], [19.0, "inn/table_b2", "sit"], [21.0, "school/door", "in"]],
	"fenn": [[0, "post_house/door", "in"], [7.0, "post_house/yard", "stretch"], [8.0, "78.4,2.9,110", "idle"], [10.0, "farm/yard_2", "glance"], [12.0, "post_house/seat_2", "sit"], [14.0, "mill/yard", "idle"], [15.5, "hull/yard_2", "idle"], [18.0, "post_house/seat", "sit"], [20.5, "post_house/door", "in"]],
	"agda": [[0, "post_house/door", "in"], [8.0, "post_house/work", "read"], [12.0, "post_house/seat", "knit"], [14.0, "post_house/work", "think"], [17.5, "post_house/yard_2", "idle"], [19.5, "post_house/door", "in"]],
	"garrick": [[0, "mill/door", "in"], [6.5, "mill/yard", "think"], [8.5, "mill/work", "carry", "loaf"], [12.0, "mill/seat", "sit"], [13.5, "mill/work", "idle"], [18.0, "mill/yard", "think"], [20.0, "mill/seat", "sit"], [21.5, "mill/door", "in"]],
	"lunet": [[0, "mill/door", "in"], [7.6, "school/pupil", "ground"], [12.0, "mill/sky", "point"], [14.0, "66.2,-36.6,130", "jump"], [17.0, "mill/seat_2", "sit"], [19.8, "mill/door", "in"]],
	"osk": [[0, "mill/door", "in"], [7.0, "mill/work_2", "idle"], [11.5, "mill/seat_2", "sit"], [13.0, "bakery/counter", "idle"], [14.5, "mill/work_2", "kneel"], [18.0, "67.4,-37.0,150", "idle"], [19.0, "mill/work_2", "idle"], [21.0, "mill/door", "in"]],
	"anselm": [[0, "music/door", "in"], [8.0, "music/work", "carve", "chisel"], [12.0, "music/seat", "sit"], [14.0, "music/work", "think"], [17.5, "music/seat", "carve", "chisel"], [21.0, "music/door", "in"]],
	"linnea": [[0, "music/door", "in"], [9.0, "music/yard", "stretch"], [10.0, "music/yard", "dance"], [12.5, "music/seat_2", "sit"], [14.0, "music/yard_2", "idle"], [16.0, "81.0,13.4,150", "idle"], [18.0, "music/yard_2", "idle"], [20.5, "music/door", "in"]],
	"ottoline": [[0, "library/door", "in"], [8.5, "library/work", "read"], [12.0, "library/seat", "read"], [15.0, "library/work", "read"], [18.0, "library/seat", "sit"], [20.0, "library/door", "in"]],
	"corvin": [[0, "library/door", "in"], [9.0, "library/work_2", "write"], [11.5, "80.0,12.2,140", "write"], [14.0, "library/work_2", "knead"], [17.0, "inn/yard", "write"], [19.0, "library/yard_2", "read"], [22.5, "library/door", "in"]],
	"fabian": [[0, "tailor/door", "in"], [9.0, "tailor/work", "hands"], [12.0, "tailor/seat", "sit"], [14.0, "tailor/work", "think"], [16.5, "83.0,2.7,0", "idle"], [18.5, "tailor/yard_2", "idle"], [21.0, "tailor/door", "in"]],
	"edda": [[0, "tailor/door", "in"], [8.0, "tailor/work_2", "hands"], [12.0, "square/dial", "think"], [13.0, "tailor/seat_2", "sit"], [14.5, "tailor/work_2", "hands"], [18.5, "tailor/yard", "idle"], [20.0, "tailor/door", "in"]],
	"calla": [[0, "tower/yard", "point"], [2.5, "tower/door", "in"], [15.5, "tower/seat", "sit"], [17.5, "tower/yard_2", "read"], [19.5, "tower/yard", "point"]],
	"idris": [[0, "tower/door", "in"], [8.0, "tower/work", "think"], [10.0, "72.6,-12.4,70", "read"], [12.5, "66.0,41.2,80", "read"], [16.0, "tower/work", "write"], [19.0, "tower/seat_2", "sit"], [21.0, "tower/door", "in"]],
	"rook": [[0, "tower/door", "in"], [7.5, "tower/work_2", "stretch"], [9.0, "73.0,3.6,30", "glance"], [11.5, "farm/hay", "lounge"], [14.0, "88.8,3.4,-20", "idle"], [17.0, "tower/work_2", "idle"], [19.5, "inn/table_a", "sit"], [22.0, "tower/door", "in"]],
	"berit": [[0, "farm/door", "in"], [5.5, "farm/work", "sweep", "broom"], [9.0, "farm/field", "kneel"], [12.0, "farm/work_2", "knead"], [15.0, "farm/field", "kneel"], [18.5, "farm/yard", "idle"], [21.0, "farm/door", "in"]],
	"aldo": [[0, "farm/door", "in"], [6.5, "farm/yard", "carry", "hay"], [9.0, "79.6,3.4,20", "idle"], [11.0, "farm/seat", "sit"], [13.0, "farm/work", "kneel"], [17.0, "farm/seat", "sit"], [21.5, "farm/door", "in"]],
	"nessa": [[0, "farm/door", "in"], [7.0, "farm/yard_2", "carry", "basket"], [8.0, "school/pupil_2", "ground"], [12.0, "hull/deck", "think"], [15.0, "79.6,41.6,250", "stretch"], [18.0, "farm/yard_2", "idle"], [20.5, "farm/door", "in"]],
	"nico": [[0, "farm/door", "in"], [8.0, "farm/hay", "glance"], [9.5, "farm/work_2", "idle"], [11.5, "75.0,42.6,140", "ground"], [14.0, "farm/hay", "ground"], [17.5, "84.6,41.8,160", "idle"], [20.5, "farm/door", "in"]],
	"wim": [[0, "farm/door", "in"], [8.5, "farm/engine", "hammer", "hammer"], [11.0, "farm/seat_2", "sit"], [14.0, "farm/engine", "think"], [16.0, "farm/seat_2", "sit"], [19.5, "farm/door", "in"]],
	"juno": [[0, "pottery/door", "in"], [8.0, "pottery/wheel", "sit"], [12.0, "pottery/seat", "sit"], [13.5, "pottery/wheel", "sit"], [17.0, "66.6,42.4,150", "ground"], [19.0, "pottery/seat", "sit"], [21.0, "pottery/door", "in"]],
	"matthis": [[0, "pottery/door", "in"], [8.5, "pottery/work", "hands"], [12.0, "pottery/seat_2", "sit"], [13.5, "pottery/work_2", "think"], [15.5, "pottery/work", "hands"], [19.0, "pottery/seat_2", "sit"], [21.5, "pottery/door", "in"]],
	"hollis": [[0, "joinery/door", "in"], [7.5, "joinery/work", "hammer", "hammer"], [12.0, "joinery/seat", "sit"], [13.5, "joinery/work", "think"], [15.0, "joinery/work", "hammer", "hammer"], [18.5, "joinery/yard", "idle"], [21.0, "joinery/door", "in"]],
	"saskia": [[0, "joinery/door", "in"], [7.0, "joinery/work_2", "hammer", "hammer"], [12.0, "joinery/seat_2", "sit"], [13.0, "joinery/work_2", "hands"], [17.5, "joinery/seat_2", "sit"], [21.5, "joinery/door", "in"]],
	"pim": [[0, "joinery/door", "in"], [8.0, "joinery/play", "jump"], [10.0, "joinery/yard_2", "ground"], [12.5, "joinery/door", "in"], [14.5, "joinery/play", "ground"], [16.5, "72.4,40.2,20", "jump"], [17.8, "joinery/yard_2", "idle"], [19.0, "joinery/door", "in"]],
	"mirren": [[0, "apiary/door", "in"], [7.0, "apiary/work", "talk"], [10.0, "apiary/hives", "think"], [12.0, "apiary/seat", "sit"], [14.0, "apiary/work", "kneel"], [17.0, "apiary/hives", "idle"], [19.0, "apiary/seat", "sit"], [21.0, "apiary/door", "in"]],
	"tobin": [[0, "apiary/door", "in"], [8.2, "61.0,-15.4,40", "glance"], [12.0, "88.5,9.2,250", "idle"], [14.5, "78.6,6.9,80", "glance"], [16.5, "apiary/yard", "idle"], [20.5, "apiary/door", "in"]],
	"oona": [[0, "apiary/door", "in"], [8.0, "apiary/work_2", "hands"], [12.5, "apiary/seat_2", "sit"], [14.0, "apiary/work_2", "idle"], [17.5, "apiary/yard_2", "idle"], [20.0, "apiary/door", "in"]],
	"joss": [[0, "hull/door", "in"], [6.0, "22.2,-10.4,-90", "ground"], [12.0, "hull/seat", "sit"], [14.0, "18.8,-4.2,-100", "ground"], [18.0, "hull/yard", "idle"], [21.0, "hull/door", "in"]],
	"marit": [[0, "hull/door", "in"], [7.0, "hull/work", "knead"], [10.0, "87.4,6.3,250", "talk"], [12.0, "hull/work_2", "hands"], [15.0, "hull/seat_2", "sit"], [16.0, "hull/work", "knead"], [18.5, "hull/yard_2", "idle"], [20.5, "hull/door", "in"]],
	"sunniva": [[0, "hull/door", "in"], [6.5, "hull/deck", "think"], [10.0, "hull/seat", "sit"], [11.8, "70.4,42.6,60", "idle"], [15.0, "hull/deck", "point"], [16.5, "hull/seat", "sit"], [21.5, "hull/door", "in"]],
}
## In the rain: out in the morning for as long as one's own work is dry, and then behind the window.
const WET := {
	"calla": [[0, "tower/door", "in"], [16.0, "tower/yard", "think"], [18.5, "tower/door", "in"]],
	"joss": [[0, "hull/door", "in"], [8.0, "hull/yard", "idle"], [15.0, "hull/door", "in"]],
	"fenn": [[0, "post_house/door", "in"], [8.0, "post_house/yard", "shake"], [15.0, "post_house/door", "in"]],
	"tobin": [[0, "apiary/door", "in"], [8.0, "apiary/yard", "jump"], [15.0, "apiary/door", "in"]],
	"lunet": [[0, "mill/door", "in"], [8.0, "mill/sky", "point"], [14.0, "mill/door", "in"]],
	"idris": [[0, "tower/door", "in"], [8.0, "tower/work", "think"], [14.0, "tower/door", "in"]],
	"rook": [[0, "tower/door", "in"], [8.0, "tower/work_2", "shiver"], [14.0, "tower/door", "in"]],
	"nessa": [[0, "farm/door", "in"], [8.0, "farm/yard_2", "idle"], [15.0, "farm/door", "in"]],
	"nico": [[0, "farm/door", "in"], [8.0, "farm/hay", "idle"], [15.0, "farm/door", "in"]],
	"tamsin": [[0, "inn/door", "in"], [9.0, "inn/yard_2", "idle"], [16.0, "inn/door", "in"]],
	"corvin": [[0, "library/door", "in"], [9.0, "library/work_2", "write"], [15.0, "library/door", "in"]],
}


## Whoever has nothing written under WET works at home until three.
static func wet_day(id: String) -> Array:
	if WET.has(id):
		return WET[id]
	var home: String = ALL[id].home
	for l: Array in DAY[id]:
		if (l[1] as String).begins_with(home + "/") and l[2] != "in":
			return [[0, home + "/door", "in"], [8.0] + l.slice(1), [15.0, home + "/door", "in"]]
	return [[0, home + "/door", "in"]]
