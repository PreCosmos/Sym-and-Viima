# Sym and Vima: game design

A cosy, cel-shaded 3D life sim about two people who cannot touch, and the one
year they spend learning to understand each other. Farming and village life in
the spirit of *Stardew Valley*; habitats, animal friends and learned abilities
in the spirit of *Pokémon Pokopia*; the story of *Sym and Vima* from the book
*Fantasia II*.

## The idea in three sentences

You are **Sym**, twenty-two, a healer's apprentice who can touch everything in the
valley except the woman he is falling in love with. She is **Vima**, one of the unseen
Invi, and all she has is a mirror and the sun. For a year you garden, heal, build
homes for wild animals, and talk to somebody you cannot see.

## Four rules the whole game obeys

1. **Sym never sees Vima until the ending.** To him she is a light on the water.
   The *player* sees a little more: a thin line of light in the reeds, where she is
   standing, listening. So the player always knows how near she is, and he never does.
   Some chapters are hers. Then we look through her eyes, and hold her mirror.
2. **No sun, no voice.** Vima speaks with reflected sunlight. Rain helps the
   garden and silences her. Winter is hard because it is dark, not because it is
   cold. The clock on the screen is a sundial for this reason.
3. **The Invi are ethereal.** They are never drawn as solid people. They are
   almost clear: they bend the light behind them like warm air, with a thin
   glowing contour, and their hair and robes trail off into motes. Vima looks like
   this too, right up to the moment she is Seen.
4. **Nothing is ever killed, and nobody can fail.** The calendar carries the
   story forward. How much you cared decides how *full* the ending is: who comes
   to the shore, what Vima remembers, which animals are standing in the reeds.

## The year

It begins on the first morning of autumn and ends in the last night of summer. A season
is 14 days, so the year is 56 days. A day runs from 06:00 to midnight and lasts
twelve and a half minutes. The clock stands still while people talk, and anybody may go to bed
early. (`scripts/core/calendar.gd` has the days, their titles, and what the sky does on each.)

| Season | What it is about | What happens |
|---|---|---|
| Autumn | Meeting | The deer and the pears. The first flash. Yes and no. Her name. Mother's garden and the seed without a label. I AM GLAD YOU CAME. The storm warning. The child in the well. The Lantern Supper. |
| Winter | Silence | The grey days, when dark means *no* and every question has to be asked the other way round. Moonlight. The deep cave. The carved fox. The Long Table. |
| Spring | Hope | The Invi send questions. "Are you beautiful?" Maya falls ill. Two cups on Thea's table. Blossom Night. |
| Summer | Wanting | "What do you desire most in this world?" A month of wrong guesses. The Sun. The longest night. The gift. Seen. |

There are fifty story scenes (`BEATS` in `scripts/story/story.gd`). Each has a day, a
place and its hours. If the day ends and Sym never went there, it finds him the next
morning, so the story always finishes on the last day of summer, and nobody can miss it.

## What a day is made of

- **The garden.** It was his mother's, and nobody has touched it for seven years. Clear,
  hoe, sow, water, harvest. Fifteen crops, each in its season. What is in the crate by the
  house at night, Kass pays for in the morning.
- **The lake.** Once a day, if there is sun: ask Vima something, sit with her, or show
  her something and describe it. Vima can already *see* the apple. Telling her that it
  is red is polite. Telling her what it does to your teeth is love.
- **The village.** Eight people with their own hours, their own year, five hearts each,
  things they love, and eighteen notes on the board in the square.
- **The healer.** Remedies are brewed on Maya's table, and somebody always has a cough.
- **The wild.** Build a home, somebody moves in, you learn something from them.

## Homes and knacks (the Pokopia half)

Put the right things close together in the right kind of place, and somebody notices by next
morning. The first good meal earns their trust, and each friend teaches Sym one
**knack**, a way of working with the land. Food and a hand on the back make them feel at
home, that makes the valley livelier (**Life**), and the shyer ones only come to a lively valley.
(`scripts/core/neighbours.gd`)

| Friend | Ilo named it | Life | What it wants | Knack |
|---|---|---|---|---|
| Deer | Pear | 0 | woods: 2 tall grass, bowl | **Meadow**: tall grass and flowers grow where you stand |
| Hedgehog | Button | 0 | 2 leaf piles | **Rustle**: clears weeds and gathers everything loose around you |
| Squirrel | Tax | 0 | woods: nest box, bowl | **Cache**: buries a pear, and a tree comes up |
| Hare | Soon | 0 | meadow: 3 clover | **Bound**: run faster, jump higher |
| Badger | Uncle | 3 | woods: sett, path stones | **Dig**: nine tiles at once, and breaks the big stones |
| Owl | Who | 3 | woods, away from lamps: owl house, tall grass | **Hush**: the dark is lighter |
| Fox | Maybe | 3 | woods: den, bowl | **Nose**: finds what is buried |
| Otter | Rumor | 3 | shore: slide, river stones | **Rill**: waters nine tiles without a can |
| Duck | Admiral | 6 | shore: duck house, tall grass | **Paddle**: wade much deeper |
| Frog | Drama | 6 | from spring: pond, tall grass | **Rainsong**: rain tomorrow, and so a day without Vima |
| Bees | The Committee | 6 | from spring: skep, 3 flower beds | **Hum**: nine plants grow a day in a minute |
| Tortoise | Hurry | 9 | from spring, meadow: flat stone, 2 clover | **Patience**: rest anywhere |

## People

From the book: **Sym**, **Vima**, **Maya**, **Elder Sava**, Sym's **father**, the
**child in the well**, the **deer**. The book gives no pronouns for Maya or Sava,
so the dialogue does not either.

Invented for the game, and easy to rename in `dialogue/` and
`scripts/core/people.gd`:

- **Ilo**, eight. The child in the well. Collects evidence. Names every animal.
- **Thea**, seventy-eight. Storyteller, nearly blind. Always sets two cups.
- **Doro**, baker. Has been awake since yesterday. Her husband was lost at sea, and
  there is a loaf that she still talks to: **Gerald**.
- **Kass**, trader. Came for a week, nine years ago. The cart wheel is broken.
- **Petra**, smith. Mended that wheel eight years ago and has not mentioned it.
- **Rhea**, weaver, deaf. The funniest person in the village, in sign. Sym
  already knew a language made of hands, which is why he thought of one made of
  light.
- **Oru**, an Invi who has sat at Thea's table every evening for forty years.
- **Nim**, a young Invi with too many questions. **Bel** and **Hask**, who have
  been playing the same game for three hundred years. **Tobin**, a goatherd long ago,
  who is the reason why Elder Sava is afraid.
- **Sym's mother's garden and the seed without a label.** The book has an abandoned
  garden and a sunflower. The game asks whose garden it was, and who planted it. She died
  seven years ago of the grey fever, which is why Maya's illness frightens him so much.
- His father's eleven kinds of "Hm".
- The festivals: the Lantern Supper, the Long Table, Blossom Night.

How they talk, and how to write more of it: [WRITING.md](WRITING.md).

## Look

Cel shading with two bands of light and coloured shadows, ink outlines on people,
animals and things, painted skies, round trees, soft focus behind whoever is talking. The
season is one number, a global shader parameter from 0 to 4, so the whole valley turns
together: leaves, grass, light, snow, and the reflection in the lake.

Every model is built by a script in `art/blender/`. The people start from a human base mesh, then
get a sculpted head, simulated clothes, hair made of single strands, and about fifty movements.
Faces are drawn, not modelled: eyes, brows and mouths are pictures that change with the mood.

The village lies east of the lake. The sun rises behind it and sets behind the forest.

## Sound

The four notes also exist as a riff in three uneven steps, 3 and 3 and 2: that is how the seasons begin. Six places have a tune
of their own, heard within about nine metres of the door: the bakery (a polka with a bassoon), the forge (seven beats and an anvil),
the weaver (nothing but plucked and struck instruments, because Rhea speaks with her hands), the wagon, the cottage (a music box
asks and a cello answers) and home.

Twenty-eight pieces of music, played note by note on recorded instruments by the scripts in
`art/audio/`. They all grow out of four notes: a phrase that goes up and doesn't resolve
(a question), and the same notes on their way home (the answer). And there is one bell, always the
same A, that means *yes*. When she cannot answer, there is a gap where the bell would be.

## What is not there yet

Ideas that would fit, if anybody wants to go on: more places to walk to, a second year,
translations (the words are in `dialogue/`, `scripts/core/` and `scripts/ui/`), keys that can be
changed, and Rhea's blue goat, who so far is only talked about.
