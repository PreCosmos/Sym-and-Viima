class_name Quests
## What people in the village need help with: one small story for everybody one can visit.
##
## A quest is a row of steps. Step 1 is somebody asking. "at" is who to talk to, or "spot"
## for a place in the valley (then "where" says which, "words" what the button says, and
## "thing" what lies there). "needs" is brought along and handed over, "ask" is a condition
## as in dialogue ("clock 19"). "goal" is the line in the songbook. The conversation of step
## 3 of "crow" is called "quest crow 3" and is written in dialogue/quest_crow.dlg.
##
## from is the first day (1..56). Nothing ever runs out and nobody can fail. How far one has
## come is kept in Game.flags as q_<id>: the number of the step just done, or 99 for all of them.
## "after" is what stays in the valley for good: [model, "x,z,yaw", height, size].

const ALL := {
	# --- the inn
	"chair": {"who": "odile", "title": "The Chair by the Door", "from": 4, "pay": 60, "gift": {"loaf": 1}, "steps": [
		{"at": "odile"},
		{"at": "agda", "goal": "Somebody once laid a second plate for Odile, on a night in the snow. All she has is an old bill. Agda at the post office knows every handwriting."},
		{"at": "thea", "goal": "Agda says that whoever wrote the bill was taught by the same person as Thea. Ask Thea."},
		{"at": "odile", "goal": "Tell Odile who it was."}]},
	"soup": {"who": "bram", "title": "Whatever Is Missing", "from": 7, "pay": 50, "gift": {"tea": 1}, "steps": [
		{"at": "bram"},
		{"at": "berit", "goal": "Bram's mother made a soup, and his has something missing. Berit at the farm used to eat there as a girl."},
		{"at": "bram", "needs": {"mushroom": 2, "wood": 3}, "goal": "Berit remembers mushrooms, and a real wood fire. Bring both to Bram."},
		{"at": "wim", "goal": "Still something missing. Wim at the farm claims he invented soup. Ask him anyway."},
		{"at": "bram", "goal": "Tell Bram what Wim said."}]},
	"rhyme": {"who": "tamsin", "title": "Nothing Rhymes with Tablecloth", "from": 9, "pay": 40, "gift": {"feather": 2}, "steps": [
		{"at": "tamsin"},
		{"at": "ottoline", "goal": "Tamsin's song has no last line. Ottoline knows all the words there are."},
		{"at": "aldo", "goal": "Ottoline says there is no rhyme, only bad ones. For bad ones, ask Aldo at the farm."},
		{"at": "spot", "where": "73.2,-15.0", "words": "Sit down and listen", "thing": "songbook", "goal": "Sit at the long table in front of the inn and listen to what people say while they eat."},
		{"at": "tamsin", "goal": "Tell Tamsin what you heard at the table."}]},
	# --- the school
	"hooks": {"who": "wren", "title": "Twenty Hooks", "from": 5, "pay": 40, "gift": {"book_blue": 1}, "steps": [
		{"at": "wren"},
		{"at": "wim", "goal": "Wren has four pupils and twenty hooks. Wim keeps asking what they are doing in there. Ask him if he would like to come."},
		{"at": "spot", "where": "80.3,43.2", "words": "Look at Wim's plans", "thing": "list", "goal": "Wim said no very quickly. He keeps his plans by his machine at the farm. Have a look at them."},
		{"at": "wren", "goal": "Wim's plans are all drawings. Not one word. Tell Wren, quietly."},
		{"at": "wim", "goal": "Wren has had an idea. Bring Wim his invitation."}]},
	"crow": {"who": "col", "title": "The War with the Crow", "from": 3, "pay": 50, "gift": {"copper": 1}, "after": [["items/bell", "57.6,-16.6,0", 0.0, 1.6]], "steps": [
		{"at": "col"},
		{"at": "spot", "where": "61.4,-13.4", "words": "Look at the hoard", "thing": "coins", "goal": "The crow has stolen the clapper out of the school bell. It always flies off over the lane, towards the lamp by the bend."},
		{"at": "rook", "goal": "There was a hoard, and everything in it was arranged. Rook lives on roofs and knows about birds."},
		{"at": "col", "needs": {"acorn": 3, "feather": 1}, "goal": "Rook says one does not win a war with a crow, one makes an offer. Bring Col three acorns and a feather."}]},
	# --- the post
	"geese": {"who": "fenn", "title": "Post for the Farm", "from": 3, "pay": 50, "gift": {"salve": 1}, "steps": [
		{"at": "fenn"},
		{"at": "berit", "goal": "Fenn cannot get past the geese. Take the letter to Berit at the farm, south of the weaver's."},
		{"at": "nico", "goal": "Berit says the geese only listen to Nico. Ask Nico how it is done."},
		{"at": "fenn", "needs": {"apple": 1}, "goal": "The biggest goose is called Margaret, and Margaret likes apples. Bring Fenn one. (Kass sells them.)"}]},
	"letter": {"who": "agda", "title": "To Whoever Waited by the Bridge", "from": 12, "pay": 0, "gift": {"cup": 1}, "steps": [
		{"at": "agda"},
		{"at": "marit", "goal": "One letter in the post office has never been collected. It is forty-seven years old. Marit knows everybody's business. Start there."},
		{"at": "spot", "where": "-8.0,-41.0", "words": "Look at the railing", "goal": "Marit says that people used to scratch things into the railing of the old bridge, north of the lake."},
		{"at": "col", "goal": "Two letters in the railing: A and C. Go and ask Col, who is suddenly very busy sweeping."},
		{"at": "agda", "goal": "Tell Agda who wrote it. Or tell her to look at the envelope again."}]},
	# --- the mill
	"crack": {"who": "garrick", "title": "It Will All Come Down", "from": 6, "pay": 60, "gift": {"loaf": 1}, "steps": [
		{"at": "garrick"},
		{"at": "hollis", "goal": "Garrick has found lines on the wall inside the mill, and every year there are more. Ask Hollis what that means for a wall."},
		{"at": "osk", "goal": "Hollis says cracks do not come in straight lines. Osk is in the mill every day. Ask Osk."},
		{"at": "garrick", "goal": "Tell Garrick what the lines are."}]},
	"kite": {"who": "lunet", "title": "A Kite That Can Read", "from": 10, "pay": 20, "gift": {"feather": 3}, "after": [["items/kite", "72.4,-47.8,150", 13.0, 1.0]], "steps": [
		{"at": "lunet"},
		{"at": "fabian", "goal": "Lunet needs cloth for a very big kite. Fabian has some, and opinions about it."},
		{"at": "lunet", "needs": {"reeds": 3, "yarn": 1}, "goal": "Now a frame and a line: three reeds from the lake and a ball of yarn. (Rhea sells yarn.)"},
		{"at": "spot", "where": "66.2,-36.6", "words": "Let go of the kite", "thing": "kite", "goal": "Take the kite to the grass in front of the mill, and let go when she says."},
		{"at": "lunet", "goal": "Ask Lunet what she wrote on it."}]},
	"wren": {"who": "osk", "title": "Something the Size of a Thumb", "from": 30, "pay": 30, "gift": {"honey": 1}, "steps": [
		{"at": "osk"},
		{"at": "maya", "goal": "There is a very small bird in Osk's flour cup, and Osk is afraid of his own hands. Ask Maya what it needs."},
		{"at": "osk", "needs": {"hay": 2, "feather": 2}, "goal": "Warmth, and quiet, and to be held. Bring Osk two armfuls of hay and two feathers."},
		{"at": "osk", "goal": "Go and see how the bird is. Give it a day.", "wait": 1}]},
	# --- the music house
	"violin": {"who": "anselm", "title": "The Sixty-First Violin", "from": 11, "pay": 80, "gift": {"wood": 3}, "steps": [
		{"at": "anselm"},
		{"at": "father", "goal": "One of Anselm's violins will not sing. It is pear wood. Your father knows pear wood. Ask him, and count the Hms."},
		{"at": "anselm", "needs": {"honey": 1}, "goal": "Father says there is nothing wrong with the wood. Anselm wants to try one more coat of varnish. Bring him some honey. (The bees, or a patient neighbour.)"},
		{"at": "lunet", "goal": "Not a sound. Anselm says to take it away, to anybody. Lunet at the mill has always wanted one."},
		{"at": "anselm", "goal": "Go and tell Anselm. He may have heard it already. Everybody has."}]},
	"stage": {"who": "linnea", "title": "An Audience of One", "from": 16, "pay": 50, "gift": {"syrup": 1}, "steps": [
		{"at": "linnea"},
		{"at": "spot", "where": "music/stage", "words": "Stand on the stage", "goal": "Stand on Linnea's stage yourself and find out what is so bad about it."},
		{"at": "rhea", "goal": "Linnea would sing for somebody who cannot hear her. You know somebody. Ask Rhea."},
		{"at": "linnea", "ask": "clock 18", "goal": "Rhea says yes. Go to Linnea after six in the evening."}]},
	# --- the library
	"overdue": {"who": "ottoline", "title": "Thirty-One Years Overdue", "from": 8, "pay": 40, "gift": {"book_blue": 1}, "steps": [
		{"at": "ottoline"},
		{"at": "petra", "goal": "A book is missing from the library: How to Finish Things, volume one. The last name on the card is Petra's."},
		{"at": "aldo", "goal": "Petra lent it to Aldo, when they were both young enough to lend things."},
		{"at": "hollis", "goal": "Aldo passed it on to Hollis, as a joke. Hollis did not laugh."},
		{"at": "ottoline", "goal": "Hollis has it. He is on page nine. Bring Ottoline the news."}]},
	"news": {"who": "corvin", "title": "Nothing Has Happened", "from": 6, "pay": 70, "gift": {"copper": 1}, "steps": [
		{"at": "corvin"},
		{"at": "joss", "goal": "The Leth Observer needs three pieces of news. Try Joss, down at the lake or in the upturned boat."},
		{"at": "marit", "goal": "Joss caught nothing, for the twentieth year. Marit will have something. Marit always has something."},
		{"at": "ilo", "goal": "One more. Ilo investigates things. Ask Ilo."},
		{"at": "corvin", "goal": "Bring Corvin the news, such as it is."}]},
	# --- the tailor and the clocks
	"coat": {"who": "fabian", "title": "A Coat for Nobody", "from": 15, "pay": 40, "gift": {"scarf": 1}, "steps": [
		{"at": "fabian"},
		{"at": "osk", "goal": "Fabian has made the finest coat of his life, and it fits nobody. Ask Osk to try it on. Carefully."},
		{"at": "bram", "goal": "Too short in the arms. Try Bram, at the inn."},
		{"at": "edda", "goal": "Too narrow, and he cried on the lapel. Edda works in the same house. She might know whose measurements they are."},
		{"at": "fabian", "goal": "Tell Fabian to put it on."}]},
	"clocks": {"who": "edda", "title": "Five Minutes", "from": 13, "pay": 60, "gift": {"crystal": 1}, "steps": [
		{"at": "edda"},
		{"at": "spot", "where": "square/dial", "words": "Compare the clocks", "ask": "sun", "goal": "Compare Edda's pocket clock with the sundial in the square, while the sun is out."},
		{"at": "doro", "goal": "It is five minutes slow. So is every clock in the village. Doro gets up by one of them. Ask her if she has noticed."},
		{"at": "edda", "needs": {"copper": 1}, "goal": "Ask Edda why. And bring a lump of copper, the clock in the gable needs a new tooth."}]},
	# --- the tower
	"star": {"who": "calla", "title": "The One That Isn't in the Book", "from": 5, "pay": 40, "gift": {"crystal": 1}, "steps": [
		{"at": "calla"},
		{"at": "spot", "where": "58.2,-35.4", "words": "Look for the small one", "ask": "clock 20", "goal": "Go to the lane in front of the tower after eight in the evening, and look for a very small star, left of the big one."},
		{"at": "ottoline", "goal": "You saw it. Ask Ottoline whether it is in any of the books."},
		{"at": "pim", "goal": "Nobody has ever named it. Calla says you should ask somebody who isn't used to them. Pim lives at the joiner's."},
		{"at": "calla", "ask": "clock 15.5", "goal": "Tell Calla the name. She is up from half past three."}]},
	"blank": {"who": "idris", "title": "The White Bit on the Map", "from": 9, "pay": 70, "gift": {"feather": 2}, "steps": [
		{"at": "idris"},
		{"at": "spot", "where": "gate", "words": "Tie a ribbon to the gate", "thing": "yarn", "goal": "There is a white bit in the middle of the map. Idris gets lost whenever he goes there. Tie one ribbon to the garden gate."},
		{"at": "spot", "where": "72.0,7.4", "words": "Tie a ribbon to the lamp", "thing": "yarn", "goal": "Tie the second ribbon where the road comes into the square."},
		{"at": "sunniva", "goal": "The ribbons go round in a circle. Sunniva has navigated oceans. Ask her."},
		{"at": "idris", "goal": "Tell Idris what is on the white bit."}]},
	"button": {"who": "rook", "title": "The Lucky Button", "from": 14, "pay": 40, "gift": {"acorn": 5}, "steps": [
		{"at": "rook"},
		{"at": "marit", "goal": "Rook has lost a lucky button and will not go up a ladder without it. Marit does the washing. She finds things in pockets."},
		{"at": "spot", "where": "64.8,-36.2", "words": "Look in the grass", "thing": "coins", "goal": "Not in the wash. Rook was last seen with it on the lane between the tower and the mill."},
		{"at": "rook", "goal": "Bring Rook the button. Then ask which roof that was, the one with the three storms."}]},
	# --- the farm
	"day_off": {"who": "berit", "title": "A Day with Nothing in It", "from": 30, "pay": 60, "gift": {"potato": 3}, "steps": [
		{"at": "berit"},
		{"at": "aldo", "goal": "Berit says she does not get tired. Berit fell asleep in the middle of saying it. Talk to Aldo."},
		{"at": "nessa", "goal": "Aldo will do the milking. Ask Nessa to do the fence."},
		{"at": "nico", "goal": "Ask Nico to do the geese."},
		{"at": "berit", "needs": {"tea": 1}, "goal": "Everything is done. Bring Berit a cup of quiet tea and tell her to sit down. (Two sprigs of chamomile at Maya's table.)"}]},
	"laugh": {"who": "aldo", "title": "Nineteen Years", "from": 8, "pay": 30, "gift": {"corn": 1}, "after": [["village/cherry_bench", "89.5,48.9,90", 0.0, 1.0]], "steps": [
		{"at": "aldo"},
		{"at": "kass", "goal": "Berit has not laughed at one of Aldo's jokes in nineteen years. Kass sells everything. Ask for a better joke."},
		{"at": "spot", "where": "89.6,47.6", "words": "Go round the barn", "goal": "You told it to Berit. Nothing. Then she went round the back of the house rather quickly. Go and look."},
		{"at": "aldo", "goal": "You have a decision to make. Talk to Aldo."}]},
	"nine": {"who": "nessa", "title": "Nine Minutes Older", "from": 29, "pay": 30, "gift": {"copper": 1}, "steps": [
		{"at": "nessa"},
		{"at": "sunniva", "goal": "Nessa wants one thing that is only hers. She looks at Sunniva's flag a lot. Ask Sunniva if she needs a crew."},
		{"at": "nessa", "needs": {"reeds": 2}, "goal": "Sunniva takes nobody who cannot tie a bowline. Bring Nessa some reeds to practise on."},
		{"at": "sunniva", "goal": "Nessa has tied it four hundred times. Tell the captain."},
		{"at": "nessa", "goal": "Bring Nessa the captain's answer."}]},
	"needles": {"who": "nico", "title": "A Very Soft Secret", "from": 16, "pay": 20, "gift": {"yarn": 1}, "steps": [
		{"at": "nico"},
		{"at": "rhea", "goal": "Nico has knitted himself into a corner, and nobody may know. Rhea will know what to do, and Rhea can keep quiet better than anyone."},
		{"at": "nico", "needs": {"yarn": 1}, "goal": "Rhea says to go back four rows and forgive yourself. Bring Nico another ball of yarn."},
		{"at": "nessa", "goal": "It is finished. It is for Nessa. Nico cannot possibly be there when she gets it."},
		{"at": "nico", "goal": "Tell Nico what she said."}]},
	"engine": {"who": "wim", "title": "What It Does", "from": 31, "pay": 40, "gift": {"copper": 1}, "steps": [
		{"at": "wim"},
		{"at": "edda", "goal": "Wim has built a machine and has forgotten what for. Edda understands wheels."},
		{"at": "wim", "needs": {"copper": 1, "bell": 1}, "goal": "Edda says it wants to go round, and it wants to ring. Bring Wim a lump of copper and a copper bell. (Petra makes both.)"},
		{"at": "lunet", "goal": "It goes round, and it rings, and nobody knows why. Ask somebody who is nine."},
		{"at": "wim", "goal": "Tell Wim what it is for."}]},
	# --- the pottery
	"frogs": {"who": "juno", "title": "Twelve Soup Bowls", "from": 12, "pay": 70, "gift": {"bowl": 1}, "steps": [
		{"at": "juno"},
		{"at": "matthis", "goal": "Odile has ordered twelve soup bowls. Juno has made twelve frogs. Matthis works next to her. Ask if he has noticed anything."},
		{"at": "juno", "needs": {"stone": 4, "reeds": 2}, "goal": "It took him a while, but he said: The clay. Bring Juno stones and reeds for a finer sieve."},
		{"at": "odile", "goal": "Twelve new bowls. They all have eyes. Break it gently to Odile."},
		{"at": "juno", "goal": "Tell Juno what Odile said."}]},
	"glass": {"who": "matthis", "title": "One Sentence", "from": 32, "pay": 50, "gift": {"crystal": 1}, "steps": [
		{"at": "matthis"},
		{"at": "matthis", "needs": {"crystal": 1}, "goal": "Matthis wants to make something. He will not say for whom, and he looked at her while not saying it. Bring him a cave crystal."},
		{"at": "juno", "goal": "It is a glass frog. Give it to Juno, and do not say who it is from. That is all he managed to ask."},
		{"at": "matthis", "goal": "Tell Matthis what she said. All of it. Slowly."}]},
	# --- the joinery
	"eleven": {"who": "hollis", "title": "Eleven Nearly Finished Things", "from": 18, "pay": 60, "gift": {"wood": 6}, "steps": [
		{"at": "hollis"},
		{"at": "hollis", "needs": {"wood": 8}, "goal": "Hollis has run out of wood, or so he says. Bring him eight pieces."},
		{"at": "saskia", "goal": "Nine finished, two to go. He has stopped again. Ask Saskia why he never does the last one."},
		{"at": "spot", "where": "joinery/play", "words": "Look at the little bed", "goal": "The last one is a bed. It stands by the dragon in front of the house."},
		{"at": "hollis", "goal": "Talk to Hollis about the bed."}]},
	"boat": {"who": "saskia", "title": "Four Days from the Sea", "from": 33, "pay": 90, "gift": {"scarf": 1}, "after": [["village/rowboat", "13.4,-2.4,60", 0.0, 1.0]], "steps": [
		{"at": "saskia"},
		{"at": "saskia", "needs": {"wood": 10, "reeds": 4}, "goal": "Ten pieces of wood for the planks, and four reeds to make it tight."},
		{"at": "sunniva", "goal": "The boat is finished, and nobody dares to say that there is no sea. Ask Sunniva what one does with a boat."},
		{"at": "spot", "where": "15.0,-2.0", "words": "Look at the shore", "goal": "Find a good place to put a boat in, on the east shore of the lake, where Joss sits."},
		{"at": "saskia", "goal": "Tell Saskia that it doesn't have to be a big sea."}]},
	"egg": {"who": "pim", "title": "The Egg", "from": 4, "pay": 0, "gift": {"pinecone": 2, "stone": 1}, "steps": [
		{"at": "pim"},
		{"at": "petra", "goal": "Pim has found a dragon's egg. It has to be kept warm. The warmest place in the village is the forge. Ask Petra, with a straight face."},
		{"at": "spot", "where": "94.2,10.4", "words": "Look at the egg", "thing": "stone", "ask": "clock 12", "goal": "Look in on the egg by the forge in the afternoon."},
		{"at": "pim", "goal": "Pim would like a full report."}]},
	# --- the bee garden
	"bees": {"who": "mirren", "title": "What the Bees Don't Know", "from": 29, "pay": 40, "gift": {"honey": 2}, "steps": [
		{"at": "mirren"},
		{"at": "tobin", "goal": "Mirren tells the bees everything. There is one thing she hasn't told them, and they have noticed. Ask Tobin."},
		{"at": "oona", "goal": "Tobin knows, and went very quiet. Ask Oona what flowers one brings."},
		{"at": "spot", "where": "59.3,34.4", "words": "Stand by the hives", "needs": {"posy": 1}, "goal": "Bring a bunch of wildflowers to the hives in the bee garden."},
		{"at": "mirren", "goal": "Tell Mirren you are ready when she is."}]},
	"prank": {"who": "tobin", "title": "The Perfect Prank", "from": 6, "pay": 20, "gift": {"honey": 1}, "steps": [
		{"at": "tobin"},
		{"at": "spot", "where": "mill/yard", "words": "Put it by the mill door", "thing": "loaf", "goal": "The victim is Garrick, who expects the worst every morning. Go to the mill and leave the parcel where he will find it."},
		{"at": "garrick", "goal": "See how Garrick is taking it."},
		{"at": "tobin", "goal": "Report to Tobin."}]},
	"sneeze": {"who": "oona", "title": "What Does It Smell Of?", "from": 31, "pay": 60, "gift": {"posy": 2}, "steps": [
		{"at": "oona"},
		{"at": "maya", "goal": "Oona has never smelled a flower. She sneezes first. Ask Maya if there is anything one can do."},
		{"at": "oona", "needs": {"salve": 1, "tea": 1}, "goal": "Maya says: green salve under the nose, and something hot to breathe over. Bring Oona a jar of salve and a cup of quiet tea. (Both can be brewed at Maya's table.)"},
		{"at": "spot", "where": "69.7,38.2", "words": "Hand her a flower", "thing": "posy", "goal": "She has about one minute. Go to the flower stall and choose."}]},
	# --- the upturned boat
	"hook": {"who": "joss", "title": "The One That Got Away", "from": 5, "pay": 40, "gift": {"tonic": 1}, "steps": [
		{"at": "joss"},
		{"at": "petra", "goal": "Twenty years and not one fish. Perhaps it is the hook. Petra makes good ones."},
		{"at": "spot", "where": "22.4,-12.2", "words": "Look at the line", "goal": "Joss didn't look pleased about the new hook. Have a look at his line, on the east shore of the lake."},
		{"at": "joss", "goal": "Talk to Joss about what is at the end of the line."}]},
	"sock": {"who": "marit", "title": "One Sock", "from": 11, "pay": 40, "gift": {"scarf": 1}, "steps": [
		{"at": "marit"},
		{"at": "corvin", "goal": "Marit has had one sock left over for nine years. Put a notice in the paper."},
		{"at": "wren", "goal": "Eleven people have answered. None of them has lost a sock. Wren says it is a question of arithmetic."},
		{"at": "kass", "goal": "Nine years. Who has been here for exactly nine years, and always wears boots?"},
		{"at": "marit", "goal": "Go back to Marit. With the sock."}]},
	"log": {"who": "sunniva", "title": "The Captain's Log", "from": 19, "pay": 60, "gift": {"book_blue": 1}, "steps": [
		{"at": "sunniva"},
		{"at": "matthis", "goal": "The captain wants to send a message in a bottle, and she needs a bottle. Matthis blows them."},
		{"at": "spot", "where": "26.4,16.8", "words": "Let it go in the brook", "goal": "The brook goes to the lake, the lake goes to the river, the river goes to the sea. Let the bottle go from the path by the brook."},
		{"at": "fenn", "goal": "Tell Sunniva? Not yet. Fenn is looking for you, and he is wet up to the knees."},
		{"at": "sunniva", "goal": "The bottle got as far as the postman. Tell the captain."}]},
	# --- and the ones you have always known
	"jar": {"who": "maya", "title": "The Jar without a Label", "from": 15, "pay": 40, "gift": {"salve": 1}, "steps": [
		{"at": "maya"},
		{"at": "mirren", "goal": "There is a jar on Maya's top shelf with no label. Maya never forgets what is in a jar. Ask Mirren, it might be from the bees."},
		{"at": "bram", "goal": "Mirren smelled it and smiled, and said to ask a cook."},
		{"at": "maya", "goal": "Go and tell Maya that you know what is in the jar."}]},
	"plank": {"who": "father", "title": "Two Men and a Plank", "from": 7, "pay": 0, "gift": {"bowl": 1}, "after": [["village/cherry_bench", "59.6,6.9,0", 0.0, 1.0]], "steps": [
		{"at": "father"},
		{"at": "hollis", "goal": "Father has a very good plank and doesn't know what to say to Hollis. Take it to him."},
		{"at": "father", "goal": "Hollis said: Hm. Tell your father. Try to get the tone right."},
		{"at": "hollis", "goal": "Father said it is a good Hm. He would like to know what Hollis is going to make out of it."},
		{"at": "father", "goal": "Go home and sit down on what Hollis made."}]},
	"case": {"who": "ilo", "title": "Case No. 44", "from": 3, "pay": 10, "gift": {"acorn": 3, "pinecone": 1}, "steps": [
		{"at": "ilo"},
		{"at": "tobin", "goal": "Somebody takes one biscuit from the bakery every night. The first suspect is Tobin. The first suspect is always Tobin."},
		{"at": "pim", "goal": "Tobin was asleep, and is insulted. The crumbs lead south, to somebody very small."},
		{"at": "spot", "where": "bakery/oven", "words": "Look for crumbs", "goal": "Pim only eats knights. Look for crumbs near the oven yourself."},
		{"at": "ilo", "goal": "Tell Ilo who it was. Remember that Ilo has to live there."}]},
	"ending": {"who": "thea", "title": "The Wrong Ending", "from": 20, "pay": 0, "gift": {"tea": 1}, "steps": [
		{"at": "thea"},
		{"at": "ottoline", "goal": "Thea's favourite story has an ending she doesn't believe. Ottoline has the book."},
		{"at": "wren", "goal": "The last page is missing. Four children in the school have a go at a new one. Ask Wren."},
		{"at": "thea", "goal": "Tell Thea the four endings."}]},
	"gerald": {"who": "doro", "title": "Where Is Gerald?", "from": 16, "pay": 30, "gift": {"loaf": 2}, "steps": [
		{"at": "doro"},
		{"at": "ilo", "goal": "Gerald is gone. He is a loaf of bread, he is as hard as a stone, and he was holding the door. Ilo will want to hear about this."},
		{"at": "col", "goal": "Ilo has found a trail of flour going north. Ask Col what the crow has been up to."},
		{"at": "bram", "goal": "The crow couldn't lift him. Col did see Bram with something under his arm."},
		{"at": "doro", "goal": "Bring Gerald home."}]},
	"honest": {"who": "kass", "title": "An Honest Sale", "from": 12, "pay": 80, "gift": {"bell": 1}, "steps": [
		{"at": "kass"},
		{"at": "odile", "goal": "Every month Odile buys something useless from Kass. He would like to know, for professional reasons, why."},
		{"at": "spot", "where": "inn/work_2", "words": "Look through the window", "goal": "Odile says to look on the shelf by the window of the inn."},
		{"at": "kass", "goal": "Tell Kass. Sit him down first."}]},
	"steps": {"who": "petra", "title": "Left, Right, Hm", "from": 33, "pay": 60, "gift": {"copper": 2}, "steps": [
		{"at": "petra"},
		{"at": "linnea", "goal": "Petra would like to know how one dances. For somebody else. Who is also called Petra. Ask Linnea."},
		{"at": "petra", "goal": "Bring Petra what Linnea wrote down. It is a drawing of feet."},
		{"at": "linnea", "goal": "Petra has worn a groove into the forge. Ask Linnea whether that is normal."},
		{"at": "petra", "ask": "clock 11", "goal": "Tell Petra that it is only counting to three."}]},
	"signs": {"who": "rhea", "title": "Good Evening, in Hands", "from": 8, "pay": 50, "gift": {"yarn": 2}, "steps": [
		{"at": "rhea"},
		{"at": "bram", "goal": "Rhea is going to the inn for supper and would like to be talked to for once. Teach Bram how to sign: Good evening."},
		{"at": "fenn", "goal": "Teach Fenn how to sign: You have post."},
		{"at": "marit", "goal": "Teach Marit how to sign: Have you heard?"},
		{"at": "rhea", "goal": "Tell Rhea the village is ready. More or less."}]},
}


const A_DAY := 2                        ## how many people may begin to ask for something on one day


static func stage(id: String) -> int:
	var v: Variant = Game.flags.get("q_" + id, 0)
	return mini(int(v), ALL[id].steps.size())


static func is_done(id: String) -> bool:
	return int(Game.flags.get("q_" + id, 0)) == 99


## Everything Sym has been asked and has not finished.
static func running() -> Array:
	return ALL.keys().filter(func(id: String) -> bool: return stage(id) > 0 and not is_done(id))


static func done() -> Array:
	return ALL.keys().filter(is_done)


## The step that comes next, or an empty one.
static func next(id: String) -> Dictionary:
	var s: Array = ALL[id].steps
	return s[stage(id)] if stage(id) < s.size() and not is_done(id) else {}


static func who(step: Dictionary) -> String:
	return step.get("at", "")


static func title_of(id: String, n: int) -> String:
	return "quest %s %d" % [id, n]


## What has to be brought.
static func needs(step: Dictionary) -> Dictionary:
	return step.get("needs", {})


static func is_ready(id: String) -> bool:
	var s := next(id)
	if s.is_empty():
		return false
	if stage(id) == 0:
		var asks: String = ALL[id].who                  # nobody asks a stranger for help, and two favours a day are plenty
		if Game.day < int(ALL[id].from) or int(Game.hearts.get(asks, 0)) < 20 or int(Game.flags.get("asked_on", 0)) == Game.day and int(Game.flags.get("asked_times", 1)) >= A_DAY:
			return false
	if s.has("wait") and Game.day < int(Game.flags.get("since_" + id, 0)) + int(s.wait):
		return false
	return Playbook.holds(s.get("ask", ""), who(s)) and Game.can_afford_parts(needs(s))


## The quest for which somebody is waiting to talk to Sym right now.
static func waiting_for(person: String) -> String:
	var fresh := ""
	for id: String in ALL:
		if who(next(id)) == person and is_ready(id):
			if stage(id) > 0:
				return id
			fresh = id
	return fresh


## After the conversation: hands over what was needed and goes on to the next step.
## Returns true if that was the last one.
static func move_on(id: String) -> bool:
	var s := next(id)
	var give := needs(s)
	for k: String in give:
		Game.take(k, give[k])
	if stage(id) == 0:
		Game.set_flag("asked_times", int(Game.flags.get("asked_times", 1)) + 1 if int(Game.flags.get("asked_on", 0)) == Game.day else 1)
		Game.set_flag("asked_on", Game.day)
	Game.set_flag("since_" + id, Game.day)
	var n := stage(id) + 1
	if n < ALL[id].steps.size():
		Game.set_flag("q_" + id, n)
		return false
	Game.set_flag("q_" + id, 99)
	Game.like(ALL[id].who, 130)
	if ALL[id].pay > 0:
		Game.earn(ALL[id].pay)
	for k: String in ALL[id].gift:
		Game.present(k, ALL[id].gift[k])
	Game.count_up("quests", 1)
	return true


## Where a step happens that is about a place.
static func place(id: String) -> Vector3:
	var at: String = next(id).get("where", "")
	if "," in at:
		var p := at.split_floats(",")
		return Vector3(p[0], Land.floor_at(p[0], p[1]), p[1])
	return Village.mark(at)
