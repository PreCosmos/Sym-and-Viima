# Looking at things without playing up to them

The game can be told what to do by a list of orders. It starts for real, does what the list says, takes
pictures and stops. That is how every scene was looked at while it was being made, and how the pictures in
the README were taken.

```
python tools/dev.py scene 7 "Letters in the Mud"     one conversation, with a sheet of all its pictures
python tools/dev.py film orders.txt                  whatever the file says
```

The pictures go to `build/film/`. A year that somebody is playing is never touched: with `--test`, the game
keeps its own saves and settings.

## Orders

One a line, `#` for remarks. The list is in `tests/harness.gd`, and adding one is easy.

| | |
|---|---|
| `day 9` `clock 17.6` `stop` `go` | which day (the story up to then counts as told; `day 9 story` leaves it open), what time, and whether time passes |
| `sky storm` `sky off` | other weather |
| `settle` | the morning's changes, after `friends`, `home` or `crops` |
| `at lake` `at healer/door` `at 80,12,90` | where Sym stands: a place, or x, z and which way he looks |
| `beside_person thea` `beside pear` | in front of somebody |
| `cam 200 -20 6` | the player's camera: from which side, how far down, how far away |
| `shot 86,3.2,16 80,1.5,8 50` | a camera from here to there. The last number is the lens |
| `ui off` | nothing but the valley |
| `wait 1.5` `photo name` `film 12 0.6 name push` | pictures; `push` turns the pages of a conversation |
| `scene 1 Two Cups` | plays a conversation by itself and photographs every line. `scene 4` every fourth |
| `start Two Cups` `push 3` `tell Two Cups` | begin one, turn its pages, or watch it to the end |
| `stage place vima -10.6,7,180` | any stage direction from [WRITING.md](WRITING.md) |
| `give pear 3` `hold pear` `coins 200` `hearts thea 3` `flag met_vima` | what he has |
| `friends pear@50,20` `home feed_bowl 50 21` `crops` | animals, their things, and a garden in every stage |
| `press interact` `hold_key up 3` `click Settings` | like somebody at the keyboard. The names of the keys are in `keys.gd` |
| `key_down right` … `key_up right` `slow 0.2` | keeps a key down while pictures are taken, and time that passes more slowly |
| `beast pear run 3` | an animal does something, wherever it is |
| `open songbook` `open trade kass` `shut` | the pages |
| `sleep` `wake` `cave` `dance` `fox` `ending` `front` `front finished` | the night, the morning, some special moments, and both title screens |
| `year 1 56` | the automatic player (`tests/bot.gd`) |
| `measure square` | how long a picture takes |
| `playing words` | prints the words and which music is playing |
| `listen name` … `listen off` | what comes out of the loudspeakers, as a `.wav` |

## Good places for a camera

x runs east, z runs south, the lake's surface is y = 0. For `shot`, y counts from the ground.

| What | From, to, lens | When |
|---|---|---|
| The village square | `86,3.2,16 80,1.5,8 50` | any season, also at 18.6 and 21.5 |
| The whole valley | `40,16,62 72,2,8 44` | autumn |
| The road | `62,2.2,12 42,1.6,8.5 46` | day 9 at 9.6, day 25 at 10.4 |
| Kass's wagon | `72,1.7,26.5 69.4,1.6,19.4 44` | day 37 at 13 |
| Thea's cottage | `88.9,1.6,-20.2 86.4,0.9,-23.6 42` | day 2 at 18.6 |
| The bakery | `84.5,2.6,11.5 78.2,1.3,2.6 46` | day 37 at 13 |
| The weaver | `104,2.4,40 92,2.2,31 44` | also at night |
| Home | `66.5,2.0,11.5 61.0,1.5,5.0 46` | 21.5 |
| The garden | `61.5,5.5,38 53,0.8,23 50` | after `crops` |
| Across the lake | `-14.7,0.75,7.9 -11.4,2.2,-5.8 52` | day 50 at 10.5, or 17.5 |
| The lake from the hill | `30,9,34 -8,1.0,-4 46` | day 42 |
| Sym from the water | `-14.6,1.0,-2.6 -12.5,0.95,6.0 38` | |
| Dusk, both of them | `-10.2,1.0,9.6 -14.2,1.75,2.4 50` | day 1 at 20.7, after `stage place sym -11.9,6.1,185`, `stage place vima -13.5,5.7,150`, `stage light at -12.6,-0.4`, `stage light steady` |
| Vima, close | `-10.6,1.45,5.9 -10.6,1.40,7.0 30` | day 9 at 17.6, after `stage place vima -10.6,7.0,180` |
| The waltz | `-15.6,1.35,11.4 -13.4,1.05,8.2 36` | day 42 at 20.8, after `stage place sym -13.2,8.6,270`, `stage place vima -13.66,8.6,90`, `stage pose sym waltz`, `stage pose vima follow` |
| Stars | `-15.0,0.7,-0.8 -15.0,2.6,-9.0 52` | 23, clear nights |

Lenses up to 40 blur what is far away, from 50 everything is sharp. The best light is from 7.0 to 7.6 and from 18.4 to
19.6.
