# Writing for the valley

Everything anybody says is in plain text files in `dialogue/`. Nothing needs to be
compiled: change a line, start the game, and somebody says it.

After changing anything here, run the story test. It reads every file, walks
through every branch, and tells you about misspelt names, places that don't exist
and choices that lead nowhere:

```
python tools/dev.py test story
```

And to see what it looks like, film the conversation. Day 7 is the day on which it happens,
and all the pictures end up on one sheet in `build/film/scene`:

```
python tools/dev.py scene 7 "Letters in the Mud"
```

| File | What is in it |
| --- | --- |
| `story_1_autumn` … `story_5_ending` | The story, in the order in which it happens. `BEATS` in `scripts/story/story.gd` says on which day and where |
| `lake`, `lake_ask`, `lake_sit`, `lake_dark` | Ordinary days at the lake: questions, sitting still, and days without sun |
| `lake_show` | What Sym says about the things he brings along |
| `people_*` | Everyday conversations, one file for each villager |
| `gifts` | What people say when they are given something |
| `gifts_*` | The same, for each neighbour on [the two new lanes](PEOPLE.md): love, like, other, turnip |
| `quest_*` | Side quests, one file each. The steps are called `quest <id> <number>` and belong to `scripts/core/quests.gd` |
| `animals` | Meeting the animals, and what they are like |
| `little_things` | Waking up, going to bed, looking at places |

## How to write

- Short lines, up to about 190 characters. People don't make speeches here.
- Say it the way somebody would say it out loud, to somebody they know.
- Nobody explains the theme. If a line is about love, it should mention bread.
- Everybody is allowed to be funny, and everybody is funny in their own way.
- British spelling, and no long dashes.
- Vima's chapters are told by "I". Sym's chapters are told to "you", and Vima has no
  words in them, only light. After they touch, in the ending, it is "we".

| Who | How they talk |
| --- | --- |
| **Sym** | Thinks aloud, corrects himself, apologises to vegetables |
| **Vima** | Curious, quick, precise, impatient with vagueness. Very funny when cross |
| **Father** | "Hm." There are eleven kinds. The first is saved for the ending |
| **Maya** | Few words, all of them exact. Asks instead of telling |
| **Thea** | Gives orders, knows everything, admits to nothing |
| **Doro** | Hasn't slept. Thinks in bread |
| **Kass** | Patter, bargains, and leaving tomorrow for nine years now |
| **Petra** | Blunt. Secretly the softest person in the village |
| **Rhea** | Signs, and is the wittiest of them all. Her mood always has `sign` in it |
| **Ilo** | Eight years old. Collects evidence |
| **Sava** | Formal, very old, very tired, kind |
| **Nim** | "Why?" |

## A conversation

```
=== Two Cups ===
when: spring, hearts 2, evening
[camera two sym thea]
Thea (soft, nod): You've brought the *wind* in with you.
- "Sorry."
    Thea: Don't be sorry. Shut the door.
- {has pear} (gives her a pear)
    [take pear]
    Thea (happy): Now that is how one comes in.
if flag knows_oru:
    She has already put out the second cup.
else:
    There are two cups on the table. You decide not to ask.
> Another Conversation
```

- `=== Title ===` starts a conversation. Titles are unique in the whole valley.
- `when:` says when it may happen (see below). Without it, always.
- `Name (mood, clip): words`. Mood and gesture are both optional.
- A line without a name is the narrator.
- `*stars*` lean on a word.
- `- ` is something Sym can say or do. A choice in brackets is something he does, and
  is shown in italics. `{...}` in front: only offered if that is true.
- `[...]` is a stage direction, one a line.
- `> Title` goes on somewhere else.
- Four spaces for each step inwards. `#` starts a remark, on a line of its own.

A conversation happens once, unless `when:` says `daily` or `always`. `urgent` ones
come first. `never` ones are only reached by `>`.

### When

`autumn` `winter` `spring` `summer` · `morning` `day` `evening` `night` · `day 12`
· `day 3-9` · `from 5` · `until 9` · `after 9` · `clock 17` · `before 9.5` · `sun`
`rain` `storm` `snow` `grey` · `voice` (there is enough sun for Vima to talk) ·
`hearts 3` or `hearts thea 3` · `life 9` (how alive the valley is) · `friend pear` ·
`friends 4` · `has pear 2` · `coins 50` · `knack frogsong` · `errand mill` ·
`told apple 2` (what Sym said about it) · `flag x` or `flag x value` · `today x` ·
`heard Two Cups` · `random 0.3`. Put `no` in front of any of them. Commas mean "and".

`quest crow` means that this side quest is finished, `quest crow 2` that at least two steps of it are done, `no quest crow` that
it isn't finished. A conversation that would give a quest away, or that its ending makes untrue, needs one of these.

### Moods

calm, happy, joy, bright, soft, sad, tears, glad_tears, shock, awe, worry, stern,
cross, pout, think, tired, sleep, peace, laugh, sly, flat, wink, focus, shy (goes red)

### Gestures and poses

Once: bow cheer chop eat facepalm glance hoe jump nod pick point rock scratch shake shield shrug sow stretch
water wave

Until they stop: carry carve clap cradle dance embrace feed float ground hammer hands
idle kiss knead kneel knit laugh lie lounge mirror offer pet petal raise reach read run
sad shiver sign sing sit sweep talk tea think touch walk weave wish write

- `sit`, `weave`, `knit` and `carve` want a seat 44 cm high. `ground`, `tea`, `lounge`
  and `write` happen on the ground.
- `feed` crouches down to an animal. For having a bite of something: `eat`.
- `touch` is a hand laid flat on the water, `petal` is one knee and a flower in both
  hands, `cradle` is something long and precious in the crook of the left arm.
- Some of them bring what they need: `write` a book and a pencil, `read` a book, `knit`
  needles, `carve` a piece of wood, `mirror` the mirror.
- For a hug, two people stand 0.32 m apart, face each other and both `embrace`. For the
  kiss it is 0.30 m, and she stands 4.5 cm higher. Film both from the side.

## Stage directions

### What the game remembers

| | |
| --- | --- |
| `[give pear 2]` `[take pear]` | into the bag, out of the bag |
| `[flag x]` `[flag x value]` `[unflag x]` | remember something |
| `[hearts thea 20]` | friendship; a heart is 100 points |
| `[coins 30]` `[coins -30]` `[rest 20]` | money and strength |
| `[hours 2]` `[clock 18]` | time passes |
| `[shown apple 2]` | which description of the apple Sym chose |
| `[fact ...]` | a sentence for the songbook |
| `[knack x]` `[errand x]` `[today x]` | something learnt, done, done for today |

### Where people are

| | |
| --- | --- |
| `[place who where]` | is there at once |
| `[walk who where]` | walks there, and everybody waits. `slowly`, `run`, and `go` to not wait |
| `[turn who whom]` `[look who whom]` | the whole body, or only the head. `look` also knows `nobody`, `away`, `dawn`, `sky`, and `you`, which is the player |
| `[act who clip]` | a gesture. `3s` how long, `go` to not wait |
| `[pose who clip]` | what they go on doing |
| `[feel who mood]` | a face, without a word |
| `[hold who thing left]` `[hold who nothing]` | right hand, unless it says left |
| `[carry who cradle]` | their arms stay full, whatever else they do |
| `[hang who thing#hook]` | their lantern goes from the hand to the hook |
| `[show who 1]` `[hide who 1]` | fade in, fade out |
| `[gather everybody where]` `[follow who whom]` `[leave who]` | crowds, and going home |
| `[animal pear where clip]` | the same for animals |
| `[put thing where name]` `[remove name]` | props. `[glow name 0.8]` for lanterns |

**Where** can be `x,z`, `x,z,yaw`, `x,z,yaw,height` (`+0.4` is above the ground) · a
place in the village like `home/seat` or `square/dial` · `lake` `shore` `middle` ·
`near thea` `beside sym` `behind sym` `left of sym` `right of sym` (`behind sym 3` is three metres) · `lights#hook_3`, a
place on something that was put there. Yaw 0 looks south, 90 east, 180 north.

Whoever isn't mentioned in a scene steps aside if they stand in the picture.

### The camera

| | |
| --- | --- |
| `[camera auto thea sym]` | what an ordinary conversation does |
| `[camera two sym thea]` `[camera pair ...]` `[camera over ...]` | both of them |
| `[camera close thea tight]` `[camera on thea 20]` | one of them |
| `[camera wide thea]` `[camera behind sym x,z]` | with the place around them |
| `[camera at x,y,z x,y,z 34]` | from here to there; the last number is the lens |
| `[camera drift 0.05,0,0]` | the picture doesn't stand still |
| `[camera eyes x,z,yaw]` | through Vima's eyes. `low` if she is sitting down, `both` if it is somebody else who is looking |

- End with `4s` and the camera travels there from the last picture. So cut first, then travel.
- `y` counts from the ground, or from the water.
- Long lenses (up to 40) blur what is far away. Wide ones (from 50) keep everything sharp.
- Faces belong a little above the middle. The words cover the lowest fifth.
- A scene that starts with `camera`, `place`, `fade` or `play` directs itself.
- Every hard cut takes the last line off the screen, so nobody reads one thing and sees another.
- If a choice starts with "(light", it is answered with the mirror. That needs `[camera eyes]`,
  or nobody can see the mirror.

### Light on the water

`[light yes]` `[light no]` `[light again]` `[light laugh]` `[light confused]`
`[light danger]` `[light shaken]` are the words of the book: one flash, darkness, two
flashes, a long beam, a wandering circle, three pulses. `[light steady]` stays until
`[light off]`. `[light circle 1.7]`, `[light pieces 1.5]` and `[light climb x,z height]`
are for special days.

`[light at x,z]` says where it falls. A number is how wide it is. `here` keeps the camera
where it is, and `wordless` keeps the little sign at the top away.

### Everything else

| | |
| --- | --- |
| `[wait 1.2]` | longer than 1.4 and the text box steps aside as well |
| `[fade out 1]` `[fade in 1]` `[fade white 1]` | |
| `[hour 18.5]` `[hour 7.4 9s]` `[hour off]` | the sun, for this scene only |
| `[weather rain]` `[weather off]` | |
| `[sound bell]` `[music lake]` `[music off]` `[quiet 2]` | |
| `[title big | small]` `[caption words]` | |
| `[snapshot well]` | one for the songbook. The captions are in `polaroids.gd` |
| `[ring where]` `[splash where]` `[burst where]` | water, water, glitter |
| `[play name ...]` | something to do instead of something to read: `scripts/story/interludes.gd` |

And for the ending: `[seen vima]` `[comes true vima 7s]` `[reveal sava]`
`[fireflies rise]` `[ray vima x,z]` `[melt vima]` `[heaven on]` `[vision thrones]`
`[skylight 2.4s]` `[bridge maya sava]`. They live in `scripts/story/wonders.gd`.

## The light in the sky

The sun rises over the village, as seen from the lake, and sets behind the forest. In
autumn and at the end of summer it clears the hill at about 7.2. The best hours are 7.0
to 7.6 and 18.4 to 19.6, and it is properly dark from 21.
