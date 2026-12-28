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
		{"at": "agda", "goal": "Long ago, on a night in the snow, somebody laid a second plate for Odile. All she has is an old bill. Ask Agda at the post office, who knows every handwriting."},
		{"at": "thea", "goal": "Agda says whoever wrote the bill was taught by the same person as Thea. Ask Thea who that was."},
		{"at": "odile", "goal": "Go back to the inn and tell Odile who it was."}]},
	"soup": {"who": "bram", "title": "Whatever Is Missing", "from": 7, "pay": 50, "gift": {"tea": 1}, "steps": [
		{"at": "bram"},
		{"at": "berit", "goal": "Something is missing from the soup Bram's mother used to make. Ask Berit at the farm. She used to eat it at the inn as a girl."},
		{"at": "bram", "needs": {"mushroom": 2, "wood": 3}, "goal": "Berit remembers mushrooms, and a real wood fire. Bring Bram two mushrooms and three pieces of wood."},
		{"at": "wim", "goal": "Something is still missing from the soup. Ask Wim at the farm. He claims he invented soup. Ask him anyway."},
		{"at": "bram", "goal": "Go back to the inn and tell Bram what Wim said."}]},
	"rhyme": {"who": "tamsin", "title": "Nothing Rhymes with Tablecloth", "from": 9, "pay": 40, "gift": {"feather": 2}, "steps": [
		{"at": "tamsin"},
		{"at": "ottoline", "goal": "Tamsin's song needs a last line, and it has to rhyme with tablecloth. Ask Ottoline at the library. She knows all the words there are."},
		{"at": "aldo", "goal": "Ottoline says there are only bad rhymes for tablecloth. For a really bad one, ask Aldo at the farm."},
		{"at": "spot", "where": "73.2,-15.0", "words": "Sit down and listen", "thing": "songbook", "goal": "Sit at the long table in front of the inn and listen to what people say while they eat."},
		{"at": "tamsin", "goal": "Go back to Tamsin and tell her what you heard at the table."}]},
	# --- the school
	"hooks": {"who": "wren", "title": "Twenty Hooks", "from": 5, "pay": 40, "gift": {"book_blue": 1}, "steps": [
		{"at": "wren"},
		{"at": "wim", "goal": "Wren has twenty hooks at the school and only four pupils. Wim at the farm keeps asking what they do in there. Ask him if he would like to come."},
		{"at": "spot", "where": "80.3,43.2", "words": "Look at Wim's plans", "thing": "list", "goal": "Wim said no very quickly. Go to his machine at the farm and have a look at the plans he keeps there."},
		{"at": "wren", "goal": "Wim's plans are all drawings. Not one word. Go to the school and tell Wren, quietly."},
		{"at": "wim", "goal": "Wren has had an idea. Take Wim at the farm his invitation."}]},
	"crow": {"who": "col", "title": "The War with the Crow", "from": 3, "pay": 50, "gift": {"copper": 1}, "after": [["items/bell", "57.6,-16.6,0", 0.0, 1.6]], "steps": [
		{"at": "col"},
		{"at": "spot", "where": "61.4,-13.4", "words": "Look at the hoard", "thing": "coins", "goal": "The crow has stolen the clapper out of the school bell. It always flies off over the lane, towards the lamp by the bend. Go and look there."},
		{"at": "rook", "goal": "You found the crow's hoard, and everything in it was neatly arranged. Ask Rook, who lives on roofs and knows about birds."},
		{"at": "col", "needs": {"acorn": 3, "feather": 1}, "goal": "Rook says you can't win a war with a crow. You have to make it an offer. Bring Col three acorns and a feather."}]},
	# --- the post
	"geese": {"who": "fenn", "title": "Post for the Farm", "from": 3, "pay": 50, "gift": {"salve": 1}, "steps": [
		{"at": "fenn"},
		{"at": "berit", "goal": "Fenn can't get past the geese. Take the letter to Berit at the farm, south of the weaver's."},
		{"at": "nico", "goal": "Berit says the geese only listen to Nico. Ask Nico how he does it."},
		{"at": "fenn", "needs": {"apple": 1}, "goal": "The biggest goose is called Margaret, and Margaret likes apples. Bring Fenn an apple. (Kass sells them.)"}]},
	"letter": {"who": "agda", "title": "To Whoever Waited by the Bridge", "from": 12, "pay": 0, "gift": {"cup": 1}, "steps": [
		{"at": "agda"},
		{"at": "marit", "goal": "A letter in the post office has been waiting for forty-seven years, and nobody knows who it is for. Ask Marit. She knows everybody's business."},
		{"at": "spot", "where": "-8.0,-41.0", "words": "Look at the railing", "goal": "Marit says people used to scratch things into the railing of the old bridge, north of the lake. Go there and look at the railing."},
		{"at": "col", "goal": "You found two letters on the railing: A and C. Go and ask Col, who is suddenly very busy sweeping."},
		{"at": "agda", "goal": "Go back to the post office. Tell Agda who wrote the letter, or tell her to look at the envelope again."}]},
	# --- the mill
	"crack": {"who": "garrick", "title": "It Will All Come Down", "from": 6, "pay": 60, "gift": {"loaf": 1}, "steps": [
		{"at": "garrick"},
		{"at": "hollis", "goal": "Garrick has found lines on the wall inside the mill, and there are more every year. Ask Hollis the joiner what that means for a wall."},
		{"at": "osk", "goal": "Hollis says cracks don't come in straight lines. Ask Osk, who is in the mill every day."},
		{"at": "garrick", "goal": "Go back to Garrick and tell him what the lines are."}]},
	"kite": {"who": "lunet", "title": "A Kite That Can Read", "from": 10, "pay": 20, "gift": {"feather": 3}, "after": [["items/kite", "72.4,-47.8,150", 13.0, 1.0]], "steps": [
		{"at": "lunet"},
		{"at": "fabian", "goal": "Lunet needs cloth for a very big kite. Ask Fabian the tailor. He has some, and opinions about it."},
		{"at": "lunet", "needs": {"reeds": 3, "yarn": 1}, "goal": "Now the kite needs a frame and a string. Bring Lunet three reeds from the lake and a ball of yarn. (Rhea sells yarn.)"},
		{"at": "spot", "where": "66.2,-36.6", "words": "Let go of the kite", "thing": "kite", "goal": "Take the kite to the grass in front of the mill, and let go when Lunet says so."},
		{"at": "lunet", "goal": "Ask Lunet what she wrote on the kite."}]},
	"wren": {"who": "osk", "title": "Something the Size of a Thumb", "from": 30, "pay": 30, "gift": {"honey": 1}, "steps": [
		{"at": "osk"},
		{"at": "maya", "goal": "There is a very small bird in Osk's flour cup, and Osk is afraid of hurting it with his big hands. Ask Maya what the bird needs."},
		{"at": "osk", "needs": {"hay": 2, "feather": 2}, "goal": "The bird needs warmth, and quiet, and to be held. Bring Osk two armfuls of hay and two feathers."},
		{"at": "osk", "goal": "Give the bird a day. Then go back to Osk and see how it is.", "wait": 1}]},
	# --- the music house
	"violin": {"who": "anselm", "title": "The Sixty-First Violin", "from": 11, "pay": 80, "gift": {"wood": 3}, "steps": [
		{"at": "anselm"},
		{"at": "father", "goal": "One of Anselm's violins won't make a sound. It is pear wood, and your father knows pear wood. Ask him what is wrong with it, and count the Hms."},
		{"at": "anselm", "needs": {"honey": 1}, "goal": "Father says there is nothing wrong with the wood. Anselm wants to try one more coat of varnish. Bring him some honey. (From the bees, or a patient neighbour.)"},
		{"at": "lunet", "goal": "Still not a sound. Anselm wants to give the violin away. Take it to Lunet at the mill, who has always wanted one."},
		{"at": "anselm", "goal": "Go back to Anselm and tell him about Lunet and the violin. He may have heard it already. Everybody has."}]},
	"stage": {"who": "linnea", "title": "An Audience of One", "from": 16, "pay": 50, "gift": {"syrup": 1}, "steps": [
		{"at": "linnea"},
		{"at": "spot", "where": "music/stage", "words": "Stand on the stage", "goal": "Climb up on the little stage beside Linnea's house, and find out what is so bad about standing there."},
		{"at": "rhea", "goal": "Linnea would sing for somebody who can't hear her. Ask Rhea the weaver, who is deaf, if she will come."},
		{"at": "linnea", "ask": "clock 18", "goal": "Rhea says yes. Go to Linnea after six in the evening."}]},
	# --- the library
	"overdue": {"who": "ottoline", "title": "Thirty-One Years Overdue", "from": 8, "pay": 40, "gift": {"book_blue": 1}, "steps": [
		{"at": "ottoline"},
		{"at": "petra", "goal": "A book is missing from the library: How to Finish Things, volume one. The last name on the card is Petra's. Ask Petra about it."},
		{"at": "aldo", "goal": "Petra lent the book to Aldo, when they were both young enough to lend things. Ask Aldo at the farm."},
		{"at": "hollis", "goal": "Aldo passed the book on to Hollis the joiner, as a joke. Hollis did not laugh. Ask Hollis."},
		{"at": "ottoline", "goal": "Hollis has the book. He is on page nine. Go back to the library and tell Ottoline."}]},
	"news": {"who": "corvin", "title": "Nothing Has Happened", "from": 6, "pay": 70, "gift": {"copper": 1}, "steps": [
		{"at": "corvin"},
		{"at": "joss", "goal": "Corvin's newspaper needs three pieces of news. Ask Joss first, down at the lake or in the upturned boat."},
		{"at": "marit", "goal": "Joss caught nothing, for the twentieth year. That is one piece of news. Ask Marit for another. Marit always has something."},
		{"at": "ilo", "goal": "One more piece of news to find. Ask Ilo, who investigates things."},
		{"at": "corvin", "goal": "Go back to Corvin and bring him the news, such as it is."}]},
	# --- the tailor and the clocks
	"coat": {"who": "fabian", "title": "A Coat for Nobody", "from": 15, "pay": 40, "gift": {"scarf": 1}, "steps": [
		{"at": "fabian"},
		{"at": "osk", "goal": "Fabian has made the finest coat of his life, and it fits nobody. Ask Osk to try it on. Carefully."},
		{"at": "bram", "goal": "The coat is too short in the arms for Osk. Ask Bram at the inn to try it on."},
		{"at": "edda", "goal": "The coat is too narrow for Bram, and he cried on the lapel. Ask Edda, who works in the same house as Fabian, whose measurements they are."},
		{"at": "fabian", "goal": "Go back to Fabian and tell him to put the coat on."}]},
	"clocks": {"who": "edda", "title": "Five Minutes", "from": 13, "pay": 60, "gift": {"crystal": 1}, "steps": [
		{"at": "edda"},
		{"at": "spot", "where": "square/dial", "words": "Compare the clocks", "ask": "sun", "goal": "Take Edda's pocket clock to the sundial in the square while the sun is out, and compare the two."},
		{"at": "doro", "goal": "Edda's clock is five minutes slow. So is every clock in the village. Ask Doro, who gets up by one of them, if she has noticed."},
		{"at": "edda", "needs": {"copper": 1}, "goal": "Ask Edda why the clocks are slow. And bring her a lump of copper: the clock in the gable needs a new tooth."}]},
	# --- the tower
	"star": {"who": "calla", "title": "The One That Isn't in the Book", "from": 5, "pay": 40, "gift": {"crystal": 1}, "steps": [
		{"at": "calla"},
		{"at": "spot", "where": "58.2,-35.4", "words": "Look for the small one", "ask": "clock 20", "goal": "Go to the lane in front of the tower after eight in the evening, and look for a very small star, left of the big one."},
		{"at": "ottoline", "goal": "You saw the small star. Go to the library and ask Ottoline if it is in any of the books."},
		{"at": "pim", "goal": "Nobody has ever named the star. Calla wants somebody who isn't used to stars to do it. Ask Pim, who lives at the joiner's."},
		{"at": "calla", "ask": "clock 15.5", "goal": "Go to the tower and tell Calla the star's name. She is up from half past three in the afternoon."}]},
	"blank": {"who": "idris", "title": "The White Bit on the Map", "from": 9, "pay": 70, "gift": {"feather": 2}, "steps": [
		{"at": "idris"},
		{"at": "spot", "where": "gate", "words": "Tie a ribbon to the gate", "thing": "yarn", "goal": "There is a white bit in the middle of Idris's map, and he gets lost whenever he goes there. Tie the first ribbon to the garden gate."},
		{"at": "spot", "where": "72.0,7.4", "words": "Tie a ribbon to the lamp", "thing": "yarn", "goal": "Tie the second ribbon to the lamp where the road comes into the square."},
		{"at": "sunniva", "goal": "The ribbons go round in a circle. Ask Sunniva what that means. She has navigated oceans."},
		{"at": "idris", "goal": "Go back to Idris and tell him what is on the white bit of his map."}]},
	"button": {"who": "rook", "title": "The Lucky Button", "from": 14, "pay": 40, "gift": {"acorn": 5}, "steps": [
		{"at": "rook"},
		{"at": "marit", "goal": "Rook has lost his lucky button and won't go up a ladder without it. Ask Marit, who does the washing and finds things in pockets."},
		{"at": "spot", "where": "64.8,-36.2", "words": "Look in the grass", "thing": "coins", "goal": "The button wasn't in the wash. Look in the grass by the lane between the tower and the mill, where Rook last had it."},
		{"at": "rook", "goal": "Take the button back to Rook. Then ask him which roof that was, the one with the three storms."}]},
	# --- the farm
	"day_off": {"who": "berit", "title": "A Day with Nothing in It", "from": 30, "pay": 60, "gift": {"potato": 3}, "steps": [
		{"at": "berit"},
		{"at": "aldo", "goal": "Berit says she doesn't get tired. She fell asleep in the middle of saying it. Talk to Aldo about her."},
		{"at": "nessa", "goal": "Aldo will do the milking. Now ask Nessa to do the fence."},
		{"at": "nico", "goal": "Nessa will do the fence. Now ask Nico to do the geese."},
		{"at": "berit", "needs": {"tea": 1}, "goal": "Everything is done. Bring Berit a cup of quiet tea and tell her to sit down. (Make it from two sprigs of chamomile at Maya's table.)"}]},
	"laugh": {"who": "aldo", "title": "Nineteen Years", "from": 8, "pay": 30, "gift": {"corn": 1}, "after": [["village/cherry_bench", "89.5,48.9,90", 0.0, 1.0]], "steps": [
		{"at": "aldo"},
		{"at": "kass", "goal": "Berit has not laughed at one of Aldo's jokes in nineteen years. Ask Kass, who sells everything, for a better joke."},
		{"at": "spot", "where": "89.6,47.6", "words": "Go round the barn", "goal": "You told Berit the joke. Nothing. Then she went round behind the barn rather quickly. Go after her and look."},
		{"at": "aldo", "goal": "You know now what Berit does behind the barn. Decide what to say about it, and talk to Aldo."}]},
	"nine": {"who": "nessa", "title": "Nine Minutes Older", "from": 29, "pay": 30, "gift": {"copper": 1}, "steps": [
		{"at": "nessa"},
		{"at": "sunniva", "goal": "Nessa wants one thing that is only hers. She looks at Sunniva's flag a lot. Ask Sunniva if she needs a crew."},
		{"at": "nessa", "needs": {"reeds": 2}, "goal": "Sunniva takes nobody who can't tie a bowline, a sailor's knot. Bring Nessa two reeds to practise on."},
		{"at": "sunniva", "goal": "Nessa has tied the knot four hundred times. Go and tell Sunniva, the captain."},
		{"at": "nessa", "goal": "Go back to Nessa and bring her the captain's answer."}]},
	"needles": {"who": "nico", "title": "A Very Soft Secret", "from": 16, "pay": 20, "gift": {"yarn": 1}, "steps": [
		{"at": "nico"},
		{"at": "rhea", "goal": "Nico's knitting has gone wrong, and nobody may know that he knits. Ask Rhea what to do. She can keep quiet better than anyone."},
		{"at": "nico", "needs": {"yarn": 1}, "goal": "Rhea says Nico should go back four rows and forgive himself. Bring him another ball of yarn."},
		{"at": "nessa", "goal": "Nico's scarf is finished, and it is for Nessa. Take it to her. Nico can't possibly be there when she gets it."},
		{"at": "nico", "goal": "Go back to Nico and tell him what Nessa said."}]},
	"engine": {"who": "wim", "title": "What It Does", "from": 31, "pay": 40, "gift": {"copper": 1}, "steps": [
		{"at": "wim"},
		{"at": "edda", "goal": "Wim has built a machine and has forgotten what it is for. Ask Edda the clockmaker, who understands wheels."},
		{"at": "wim", "needs": {"copper": 1, "bell": 1}, "goal": "Edda says the machine wants to go round, and it wants to ring. Bring Wim a lump of copper and a copper bell. (Petra makes both.)"},
		{"at": "lunet", "goal": "The machine goes round, and it rings, and nobody knows why. Ask Lunet at the mill, who is nine."},
		{"at": "wim", "goal": "Go back to Wim and tell him what his machine is for."}]},
	# --- the pottery
	"frogs": {"who": "juno", "title": "Twelve Soup Bowls", "from": 12, "pay": 70, "gift": {"bowl": 1}, "steps": [
		{"at": "juno"},
		{"at": "matthis", "goal": "Odile has ordered twelve soup bowls. Juno has made twelve frogs. Ask Matthis, who works next to her, if he has noticed anything."},
		{"at": "juno", "needs": {"stone": 4, "reeds": 2}, "goal": "It took Matthis a while, but he said it: the clay. Bring Juno four stones and two reeds for a finer sieve."},
		{"at": "odile", "goal": "Juno has made twelve new bowls, and they all have eyes. Go to the inn and break it gently to Odile."},
		{"at": "juno", "goal": "Go back to Juno and tell her what Odile said."}]},
	"glass": {"who": "matthis", "title": "One Sentence", "from": 32, "pay": 50, "gift": {"crystal": 1}, "steps": [
		{"at": "matthis"},
		{"at": "matthis", "needs": {"crystal": 1}, "goal": "Matthis wants to make something. He won't say who it is for, and he looked at Juno while not saying it. Bring him a cave crystal."},
		{"at": "juno", "goal": "Matthis has made a glass frog. Give it to Juno, and don't say who it is from. That is all he managed to ask."},
		{"at": "matthis", "goal": "Go back to Matthis and tell him what Juno said. All of it. Slowly."}]},
	# --- the joinery
	"eleven": {"who": "hollis", "title": "Eleven Nearly Finished Things", "from": 18, "pay": 60, "gift": {"wood": 6}, "steps": [
		{"at": "hollis"},
		{"at": "hollis", "needs": {"wood": 8}, "goal": "Hollis has run out of wood, or so he says. Bring him eight pieces."},
		{"at": "saskia", "goal": "Nine things are finished, two to go, and Hollis has stopped again. Ask his wife Saskia why he never does the last one."},
		{"at": "spot", "where": "joinery/play", "words": "Look at the little bed", "goal": "The last unfinished thing is a little bed. Go and look at it. It stands by the wooden dragon in front of the joiner's house."},
		{"at": "hollis", "goal": "Go back to Hollis and talk to him about the bed."}]},
	"boat": {"who": "saskia", "title": "Four Days from the Sea", "from": 33, "pay": 90, "gift": {"scarf": 1}, "after": [["village/rowboat", "13.4,-2.4,60", 0.0, 1.0]], "steps": [
		{"at": "saskia"},
		{"at": "saskia", "needs": {"wood": 10, "reeds": 4}, "goal": "Saskia is building a boat. Bring her ten pieces of wood for the planks, and four reeds to make it watertight."},
		{"at": "sunniva", "goal": "The boat is finished, and nobody dares to say that there is no sea here. Ask Sunniva what you do with a boat."},
		{"at": "spot", "where": "15.0,-2.0", "words": "Look at the shore", "goal": "Go to the east shore of the lake, where Joss sits, and find a good place to put a boat in the water."},
		{"at": "saskia", "goal": "Go back to Saskia and tell her it doesn't have to be a big sea."}]},
	"egg": {"who": "pim", "title": "The Egg", "from": 4, "pay": 0, "gift": {"pinecone": 2, "stone": 1}, "steps": [
		{"at": "pim"},
		{"at": "petra", "goal": "Pim has found a dragon's egg, and it has to be kept warm. The warmest place in the village is the forge. Ask Petra to take it in, with a straight face."},
		{"at": "spot", "where": "94.2,10.4", "words": "Look at the egg", "thing": "stone", "ask": "clock 12", "goal": "Go to the forge in the afternoon and look in on the egg."},
		{"at": "pim", "goal": "Go back to Pim, who would like a full report on the egg."}]},
	# --- the bee garden
	"bees": {"who": "mirren", "title": "What the Bees Don't Know", "from": 29, "pay": 40, "gift": {"honey": 2}, "steps": [
		{"at": "mirren"},
		{"at": "tobin", "goal": "Mirren tells the bees everything. There is one thing she hasn't told them, and they have noticed. Ask her son Tobin what it is."},
		{"at": "oona", "goal": "Tobin knows, and went very quiet. Ask Oona the florist which flowers to bring to the bees."},
		{"at": "spot", "where": "59.3,34.4", "words": "Stand by the hives", "needs": {"posy": 1}, "goal": "Bring a bunch of wildflowers to the hives in the bee garden."},
		{"at": "mirren", "goal": "Go to Mirren and tell her you are ready when she is."}]},
	"prank": {"who": "tobin", "title": "The Perfect Prank", "from": 6, "pay": 20, "gift": {"honey": 1}, "steps": [
		{"at": "tobin"},
		{"at": "spot", "where": "mill/yard", "words": "Put it by the mill door", "thing": "loaf", "goal": "Tobin's victim is Garrick, who expects the worst every morning. Go to the mill and leave the parcel by the door, where he will find it."},
		{"at": "garrick", "goal": "Go and see how Garrick is taking the parcel."},
		{"at": "tobin", "goal": "Go back to Tobin and report how the prank went."}]},
	"sneeze": {"who": "oona", "title": "What Does It Smell Of?", "from": 31, "pay": 60, "gift": {"posy": 2}, "steps": [
		{"at": "oona"},
		{"at": "maya", "goal": "Oona has never smelled a flower, because she sneezes first. Ask Maya if anything helps."},
		{"at": "oona", "needs": {"salve": 1, "tea": 1}, "goal": "Maya says: green salve under the nose, and something hot to breathe over. Bring Oona a jar of salve and a cup of quiet tea. (Make both at Maya's table.)"},
		{"at": "spot", "where": "69.7,38.2", "words": "Hand her a flower", "thing": "posy", "goal": "Oona has about one minute to smell flowers. Go to her flower stall and choose one for her."}]},
	# --- the upturned boat
	"hook": {"who": "joss", "title": "The One That Got Away", "from": 5, "pay": 40, "gift": {"tonic": 1}, "steps": [
		{"at": "joss"},
		{"at": "petra", "goal": "Joss has fished for twenty years without catching one fish. Perhaps it is the hook. Ask Petra, who makes good ones."},
		{"at": "spot", "where": "22.4,-12.2", "words": "Look at the line", "goal": "Joss didn't look pleased about the new hook. Go to the east shore of the lake and have a look at his line."},
		{"at": "joss", "goal": "Talk to Joss about what is at the end of his line."}]},
	"sock": {"who": "marit", "title": "One Sock", "from": 11, "pay": 40, "gift": {"scarf": 1}, "steps": [
		{"at": "marit"},
		{"at": "corvin", "goal": "Marit has had one sock left over for nine years. Ask Corvin to put a notice in the paper."},
		{"at": "wren", "goal": "Eleven people have answered, and none of them has lost a sock. It is a question of arithmetic now. Ask Wren at the school."},
		{"at": "kass", "goal": "Who has been here for exactly nine years, and always wears boots? Take the sock to Kass."},
		{"at": "marit", "goal": "Go back to Marit with the socks."}]},
	"log": {"who": "sunniva", "title": "The Captain's Log", "from": 19, "pay": 60, "gift": {"book_blue": 1}, "steps": [
		{"at": "sunniva"},
		{"at": "matthis", "goal": "Captain Sunniva wants to send a message in a bottle, and she needs a bottle. Ask Matthis the glassblower to make one."},
		{"at": "spot", "where": "26.4,16.8", "words": "Let it go in the brook", "goal": "The brook goes to the lake, the lake to the river, the river to the sea. Go to the path by the brook and let the bottle go."},
		{"at": "fenn", "goal": "Don't tell Sunniva yet. Talk to Fenn first. He is looking for you, and he is wet up to the knees."},
		{"at": "sunniva", "goal": "The bottle only got as far as the postman. Go and tell Captain Sunniva."}]},
	# --- and the ones you have always known
	"jar": {"who": "maya", "title": "The Jar without a Label", "from": 15, "pay": 40, "gift": {"salve": 1}, "steps": [
		{"at": "maya"},
		{"at": "mirren", "goal": "There is a jar with no label on Maya's top shelf, and Maya never forgets what is in a jar. Ask Mirren. It might be from the bees."},
		{"at": "bram", "goal": "Mirren smelled the jar and smiled, and said to ask a cook. Ask Bram at the inn."},
		{"at": "maya", "goal": "Go back to Maya and say that you know what is in the jar."}]},
	"plank": {"who": "father", "title": "Two Men and a Plank", "from": 7, "pay": 0, "gift": {"bowl": 1}, "after": [["village/cherry_bench", "59.6,6.9,0", 0.0, 1.0]], "steps": [
		{"at": "father"},
		{"at": "hollis", "goal": "Father has a very good plank for Hollis, and doesn't know what to say to him. Take the plank to Hollis."},
		{"at": "father", "goal": "Hollis said: Hm. Go home and tell your father. Try to get the tone right."},
		{"at": "hollis", "goal": "Father says it is a good Hm. Go and tell Hollis, and ask him what he is going to make out of the plank."},
		{"at": "father", "goal": "Go home to your father, and sit down on what Hollis made."}]},
	"case": {"who": "ilo", "title": "Case No. 44", "from": 3, "pay": 10, "gift": {"acorn": 3, "pinecone": 1}, "steps": [
		{"at": "ilo"},
		{"at": "tobin", "goal": "Somebody takes one biscuit from the bakery every night. Go and question Tobin. The first suspect is always Tobin."},
		{"at": "pim", "goal": "Tobin was asleep, and is insulted. The crumbs lead south, to somebody very small. Talk to Pim."},
		{"at": "spot", "where": "bakery/oven", "words": "Look for crumbs", "goal": "Pim only eats knights. Go to the bakery and look for crumbs near the oven yourself."},
		{"at": "ilo", "goal": "Go back to Ilo and say who took the biscuits. Remember that Ilo has to live there."}]},
	"ending": {"who": "thea", "title": "The Wrong Ending", "from": 20, "pay": 0, "gift": {"tea": 1}, "steps": [
		{"at": "thea"},
		{"at": "ottoline", "goal": "Thea's favourite story has an ending she doesn't believe. Ottoline has the book. Go to the library and ask her."},
		{"at": "wren", "goal": "The last page of the book is missing. Go to Wren at the school, where the four children can have a go at a new one."},
		{"at": "thea", "goal": "Go back to Thea and tell her the four endings."}]},
	"gerald": {"who": "doro", "title": "Where Is Gerald?", "from": 16, "pay": 30, "gift": {"loaf": 2}, "steps": [
		{"at": "doro"},
		{"at": "ilo", "goal": "Gerald is gone. He is a loaf of bread, as hard as a stone, and he was holding the bakery door. Tell Ilo about it."},
		{"at": "col", "goal": "Ilo has found a trail of flour going north. Ask Col what the crow has been up to."},
		{"at": "bram", "goal": "The crow couldn't lift Gerald. But Col saw Bram with something under his arm. Ask Bram at the inn."},
		{"at": "doro", "goal": "Take Gerald home to Doro."}]},
	"honest": {"who": "kass", "title": "An Honest Sale", "from": 12, "pay": 80, "gift": {"bell": 1}, "steps": [
		{"at": "kass"},
		{"at": "odile", "goal": "Every month Odile buys something useless from Kass, and he would like to know why, for professional reasons. Ask Odile at the inn."},
		{"at": "spot", "where": "inn/work_2", "words": "Look through the window", "goal": "Odile says there is a shelf by the window of the inn. Go outside and look at it through the window."},
		{"at": "kass", "goal": "Go back to Kass and tell him what is on the shelf. Sit him down first."}]},
	"steps": {"who": "petra", "title": "Left, Right, Hm", "from": 33, "pay": 60, "gift": {"copper": 2}, "steps": [
		{"at": "petra"},
		{"at": "linnea", "goal": "Petra would like to know how people dance. For somebody else. Who is also called Petra. Ask Linnea."},
		{"at": "petra", "goal": "Take Petra what Linnea put on paper for her. It is a drawing of feet."},
		{"at": "linnea", "goal": "Petra has worn a groove into the floor of the forge. Ask Linnea if that is normal."},
		{"at": "petra", "ask": "clock 11", "goal": "Go to Petra after eleven in the morning, and tell her it is only counting to three."}]},
	"signs": {"who": "rhea", "title": "Good Evening, in Hands", "from": 8, "pay": 50, "gift": {"yarn": 2}, "steps": [
		{"at": "rhea"},
		{"at": "bram", "goal": "Rhea is going to the inn for supper and would like people to talk to her for once. Teach Bram how to sign: Good evening."},
		{"at": "fenn", "goal": "Teach Fenn how to sign: You have post."},
		{"at": "marit", "goal": "Teach Marit how to sign: Have you heard?"},
		{"at": "rhea", "goal": "Go back to Rhea and tell her the village is ready. More or less."}]},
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


## What Sym's notebook says about it.
static func goal(id: String) -> String:
	var s := next(id)
	if People.in_bed(who(s)):
		return "%s is ill in bed. This can wait until the healer's door is open again." % People.called(who(s))
	return s.get("goal", "")


static func who(step: Dictionary) -> String:
	return step.get("at", "")


static func title_of(id: String, n: int) -> String:
	return "quest %s %d" % [id, n]


## What has to be brought.
static func needs(step: Dictionary) -> Dictionary:
	return step.get("needs", {})


static func is_ready(id: String) -> bool:
	var s := next(id)
	if s.is_empty() or People.in_bed(who(s)):
		return false
	if stage(id) == 0:
		if People.in_bed(who(ALL[id].steps[1])):             # nobody is sent to a door that stays shut
			return false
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
