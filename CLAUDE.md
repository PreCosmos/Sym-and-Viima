# Working on Sym and Vima

A cosy, cel-shaded 3D life sim in Godot 4.8 (GDScript, Forward+), told over one year from autumn to summer. Read
[README.md](README.md) for what is where, [docs/DESIGN.md](docs/DESIGN.md) for how it is meant, and
[docs/WRITING.md](docs/WRITING.md) before touching any dialogue.

## What matters most here

- **The look comes first.** Anime, cel-shaded, as good as it can possibly be. Never judge a picture without looking at it:
  film it (`python tools/dev.py scene …`, [docs/FILMING.md](docs/FILMING.md)) and check faces, hands, poses and what
  is cut off at the edges. Poses have to look natural.
- **The Invi are ethereal, nearly invisible.** A thin glowing contour, the light bending behind them, a few motes.
  Never solid, never blue ghosts. Sym doesn't see Vima until the ending, and nothing may give it away earlier.
- **People talk like people.** Short lines, humour with something underneath, everybody in their own voice. Nobody
  explains the theme. British spelling, no long dashes, about 190 characters at most.
- Pronouns: Maya, Sava, Ilo, Nim, Bel and Hask have none in the dialogue. Write around it.
- Nobody can fail, and the story can't be missed.
- The book *Fantasia II* and its author's name stay out of the repository.

## Commands

```
python tools/dev.py check                 compiles everything, a second or two. After every change
python tools/dev.py test                  rules and story, a few seconds. After every change to rules or dialogue
python tools/dev.py scene <day> "<title>" what a conversation looks like
python tools/dev.py film orders.txt       anything else
python tools/dev.py bot 1 56              the whole year, about a quarter of an hour. Before publishing
python tools/dev.py import                after adding files, and after adding a class_name
python tools/dev.py models village:forge  after changing art/blender/village.py. Also people:sym, animals:pear, nature:oak_a, items
python tools/dev.py paint village/home    lays a painting on a model again. `models` does that by itself
python tools/dev.py materials             after changing tools/make_materials.gd, or materials of models look wrong
python tools/dev.py build windows         a game to give away
```

## How it is put together

- `scripts/core/game.gd` (autoload `Game`) holds everything the game remembers and all the rules, without any
  pictures, so that tests can play a year in a second. The world, the hud and the story listen to its signals.
- `scripts/story/story.gd` decides which of the fifty scenes happens when (`BEATS`). The words and stage directions are in `dialogue/*.dlg`,
  read by `playbook.gd`, performed by `teller.gd` and `world_stage.gd`. What one plays instead of reads is in `interludes.gd`.
- Fifty people: the first fifteen are in `people.gd`, `cast.py` and `characters.py`, the thirty-five of the two lanes in `folk.gd`,
  `art/folk_looks.py` and `art/blender/folk.py`, their houses in `quarters.py`. Who they are: [docs/PEOPLE.md](docs/PEOPLE.md).
- Side quests are data in `scripts/core/quests.gd`, with words in `dialogue/quest_<id>.dlg` and places and lasting things in
  `scripts/world/favours.gd`. The flag `q_<id>` counts the steps done, 99 is finished. In a `when:` line: `quest crow`, `no quest crow`.
- Settings: every setting and its first value is in `scripts/ui/settings.gd`, the pages in `settings_page.gd`, keys in `scripts/core/keys.gd`,
  brightness, colour help and the frame counter in `glass.gd`. Graphics levels are the table `QUALITY`.
- In a scene at the lake, Sym only ever walks towards the water. If he has to leave, fade out and `[place sym …]` him elsewhere.
- `scripts/world/world.gd` builds the valley and lets time pass. The land itself is data from `art/make_world.py`.
- Everything in `assets/models` and `materials` is generated. Change the script in `art/` or `tools/`, never the result.
  A Blender material called `toon` becomes `res://materials/toon.tres` while a model is being imported (`tools/toon_import.gd`).
- Houses, things and clothes are painted with concept art. `art/concept/designs.py` says in words what everything looks like,
  `art/make_concepts.py` (houses, things) and `art/make_costumes.py` (people) have FLUX.2 klein paint over pictures of the model from
  all sides, and the result is `assets/models/*/<name>_paint.webp`. `art/blender/painting.py` and `dressing.py` lay it on the model:
  they write where each corner lies on the painting, and the shaders `toon`, `cloth` and `trim` read it from there. A negative place means that no
  brush reached it, and the old colour stays. The painter is only needed for new paintings, not to build or play.
- Bodies made from a picture (Pixal3D on the pipeline of TRELLIS.2) lie in `art/concept/props`, made to measure by `art/blender/fit.py`. They replace the model of the same name.
- Faces, skin and hair are never taken from a painting: the painter makes dark skin pale. The Invi aren't painted at all, apart from Vima.
- People and houses face −Y in Blender, which is +Z in Godot: yaw 0 looks south, 90 east, 180 north.

## Things that have bitten before

- Lambdas in GDScript copy local variables. To count something in one, use an array or a member.
- Values from `Dictionary`, `Array` and autoloads need an explicit type (`var n: int = d.x`).
- In `--script` runs the name `Game` doesn't exist. Tools that need it are scenes (see `tools/make_portraits.tscn`).
- `RenderingServer.frame_post_draw` never comes in headless runs.
- Shader instance uniforms are numbered by hand, and they are shared: 0 in_sun, 1 presence, 2 made, 3 eyes, 4 mouth, 5 gaze, 6 air,
  7 lit, 8 blush, 9 toss, 10 blink, 11 lip_scale, 12 hair_wind, 13 thinning, 14 invi_detail.
- People move in layers: the clip (`art/blender/anims.py`), then `Seat`, `Arms`, `Life` (weight, breath, mood, feet on the slope) `Gaze` and `Tresses` (hair), in
  that order. A clip in which two people touch belongs in `Life.EXACT`, one without feet on the floor in `Life.NO_FEET`.
- Everybody has a body of their own (`cast.py`, `characters.py`) and ways of their own (`manners.py`: walk, stances, talking, fidgets, and
  which version of a gesture they use). The clips of a person are baked with these, and what the game needs to know about them (pace,
  stances, habits) goes into `assets/models/people/<name>.json`. After changing `anims.py` or `manners.py`, build everybody. Hair sways by `tresses.gd`: long hair on bones called `Hair*`, short hair by
  `toss` in the shaders (instance uniform 9). Everybody's hair is single hairs (`strands()` in `hair.py`, shader `strand`)
  over a thinner dark core (`hair_core`). The model holds one layer. `tresses.gd` draws up to 24 near the camera and thins them gradually with distance.
  The importer centres each guide before skinning. Negative UV2.x indicates a centred guide, with the half width in millimetres.
  A lock runs from UV.y 0 to 1 on the scalp and from -2 to -1 on the beard. Both use the same wind as the valley.
  After a cast rebuild, `tools/dev.py models` also refreshes the eye and mouth placements from the generated face data.
- Under a long skirt go stockings, or whoever walks has no legs between hem and boots. The springs of skirts are in `actor.gd`.
- What lies on a garment has to have the weights of that garment (`weight_on("trunk", p)` for waistcoats), or it sinks in when the arms move.
- Music by day: `Story.choose_music` plays the tune of a house (`DOORS`) near its door, otherwise the season. A new tune belongs in
  `score.py`, `Sound.EVERYDAY` and, if it is a house, in `DOORS`. `A^` in a form is A, a whole step higher.
- An upper arm turns *inwards* with a positive second number. Look at every new pose from the front too.
- `scripts/world/grade.gd` paints the finished picture: brush, shade behind outlines, rim of sunlight, paper. It needs the depth, so whatever
  is transparent (water, the Invi) has none of it.
- Lamps go through `lamplight()` in the shaders, or whatever stands next to one burns out to white.
- The camera and the paths see walls through `Village`. A new house needs its `wall`, `mark` and roof in `art/blender/village.py`.
- Files that are read with `FileAccess` (`.dlg`, `.json`, `.bin`) have to be in `include_filter` in `export_presets.cfg`, or they are
  missing in the finished game.
- Saves of tests stay away from the player's: every automatic start has `--test`.
