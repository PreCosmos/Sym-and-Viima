# Sym and Vima

![The title screen: Sym at the lake at dusk, a light on the water, and somebody next to him whom he can't see](docs/screens/title.jpg)

A cosy, cel-shaded year in a valley by a lake. You dig, sow, brew remedies, build homes for wild
animals, and fall in love with somebody you cannot see.

**Sym** is a healer's apprentice who talks to vegetables. **Vima** is one of the unseen Invi. She can't be
seen, heard or touched. But she has a mirror, and there is the sun, and on the second day of autumn a light
on the water answers a question. One flash means yes.

The year begins on the first morning of autumn and ends in the last night of summer.

| | |
|---|---|
| ![Vima, almost clear, in front of red autumn trees](docs/screens/vima.jpg) | ![Sym sits at the lake and asks a light: You're new at this too, aren't you?](docs/screens/first_meeting.jpg) |
| ![Sym and a deer called Pear](docs/screens/deer.jpg) | ![The garden in spring](docs/screens/garden.jpg) |
| ![Sym beside the alphabet he has drawn in the mud, waiting for the light to choose a letter](docs/screens/letters.jpg) | ![The same village square in all four seasons](docs/screens/four_seasons.jpg) |

![Wren, Tamsin, Oona, Bram and Petra in the village square in spring](docs/screens/village.png)

- **A story in fifty scenes**, and 1,886 conversations around it. Some chapters are Vima's, and then you hold the mirror.
- **A garden**, fifteen crops, and a seed that nobody has labelled.
- **Twelve wild neighbours.** Build a home that suits them and somebody moves in. Feed them, and they teach you
  what they know: a badger digs nine tiles at once, an otter waters without a can.
- **Fifty people**, forty-three of them in the village, each with a face, a walk, a daily round, troubles and opinions about bread
  of their own.
- **Forty-three side quests**: a letter that has been lying four steps from the person it is for, a war with a crow, a very good plank.
- **56 days**, each with its own weather. When there is no sun, she can't answer.
- A day takes about twenty-five minutes, or thirteen, or thirty-eight, as you like it.
- Nobody can fail, nothing dies in the garden, and nothing has to be hurried.
- Real hair on everybody, tens of thousands of single strands close up, that hangs, swings and settles.
- Twenty-eight pieces of music that all grow out of the same four notes. Whoever walks past a door hears who lives there.

It is free software, made with free software: [Godot](https://godotengine.org) and [Blender](https://www.blender.org).

## Play it

**On Windows, [download the game](https://github.com/PreCosmos/Sym-and-Viima/releases/latest/download/Sym-and-Vima-windows.zip)**
(533 MB), unpack all of it, and double-click `Sym and Vima.exe`. Allow 1.3 GB of free space for the download
and the unpacked game. Nothing gets installed.

Windows may say that it "protected your PC". It does that with programs it has never met, and this one has no paid
certificate. Choose *More info*, then *Run anyway*.

**On Linux and macOS**, or to look behind the scenes, play it with Godot:

1. Install [Godot 4.8](https://godotengine.org/download). On Windows: `winget install GodotEngine.GodotEngine`
2. [Download the project](https://github.com/PreCosmos/Sym-and-Viima/archive/refs/heads/main.zip) and open
   `project.godot` with it. The first time, it reads all the pictures, models and music. That takes a few minutes.
3. Press **F5**.

A graphics card is a good idea. The game looks at your computer when it first starts and chooses a quality
that suits it.

The settings have six pages: display, graphics (sixteen things, or all of them at once), sound, controls with keys and buttons of
your own, the game (how long a day is, how fast words come, how far away the camera stays) and accessibility (bigger or plainer
letters, strong contrast, help with colours, less movement, softer flashes).

| | Keyboard and mouse | Gamepad |
|---|---|---|
| Move, look around | `W` `A` `S` `D`, mouse | left stick, right stick |
| Stroll | hold `Ctrl` while moving | tilt the left stick gently |
| Sprint, hop | `Shift`, `Space` | `RT`, `B` |
| Talk, pick up, open | `E` | `A` |
| Use what is in your hand, give it, eat it | left click or `F` | `X` |
| Choose what is in your hand | `1` to `0`, wheel | `LB`, `RB` |
| Use a knack, choose another | `Q`, `R` | `Y`, up |
| Satchel, songbook | `Tab`, `J` | `View`, down |
| Turn a piece before putting it down | `T` | right |
| Take a picture | `P` | |
| Menu | `Esc` | `Menu` |

## Go on working on another computer

On Windows, in a terminal:

```powershell
winget install --id Git.Git -e
```
```powershell
winget install --id GitHub.cli -e
```

Close the terminal and open a new one, so that it knows them. Then:

```powershell
gh auth login
```
```powershell
gh repo clone PreCosmos/Sym-and-Viima
```
```powershell
cd Sym-and-Viima
```
```powershell
.\tools\setup.cmd
```

`setup.cmd` installs Godot 4.8, Blender 5.3 and Python, and gets the project ready. If you only want to play, or
to change words and code, `.\tools\setup.cmd godot` is enough. On Linux and macOS, install the same programs
yourself, and `python -m pip install numpy Pillow`.

A year you have begun to play isn't part of the project. It is in
`%APPDATA%\Godot\app_userdata\Sym and Vima\`, if you want to take it along.

## Change things

`python tools/dev.py` says what is installed and what can be done. The most useful of it:

| | |
|---|---|
| `python tools/dev.py play` | start the game |
| `python tools/dev.py edit` | open it in Godot |
| `python tools/dev.py test` | 170,000 little checks, in half a minute |
| `python tools/dev.py scene 7 "Letters in the Mud"` | film a conversation, all of it on one sheet of pictures |
| `python tools/dev.py bot` | somebody plays the whole year by themselves and complains about whatever doesn't work |
| `python tools/dev.py models people:sym` | build a model again after changing its script |
| `python tools/dev.py paint village/home` | lay a painting on a model again after changing it |
| `python tools/dev.py build` | a game for people who don't have Godot, in `build/`, also as a zip |

| Where | What |
|---|---|
| [`dialogue/`](dialogue) | Every word anybody says, in plain text. [How to write more of it](docs/WRITING.md) |
| [`scripts/core/`](scripts/core) | The rules: calendar, crops, animals, shops, hearts. `items.gd`, `neighbours.gd`, `people.gd`, `folk.gd` and `quests.gd` are lists one can simply add to |
| [`scripts/world/`](scripts/world), [`scripts/actors/`](scripts/actors) | The valley, and everybody in it |
| [`scripts/story/`](scripts/story) | What happens when, stage directions, and the parts one plays instead of reads |
| [`scripts/ui/`](scripts/ui), [`shaders/`](shaders) | What is on the screen, and how all of it is drawn |
| [`art/`](art) | The scripts that build the models, textures, icons, the valley itself, the music and the noises |
| [`assets/`](assets), [`materials/`](materials) | What those scripts have built. The game only needs this |
| [`tests/`](tests), [`tools/`](tools) | Tests, the automatic player, and `dev.py` |
| [`docs/`](docs) | [How the game is meant](docs/DESIGN.md), [how people talk](docs/WRITING.md), [who lives on the two new lanes](docs/PEOPLE.md), and [how to take pictures of it all](docs/FILMING.md) |

Before the first `build`, Godot needs its export templates: open the project with `python tools/dev.py edit`, then
*Editor > Manage Export Templates > Download and Install*. On Windows, the automatic player has been through the whole
year. Linux and macOS builds come out of the same command, but nobody has tried them on a real machine yet.

To publish a new version, raise the number in `project.godot` and `export_presets.cfg`, build, push, and then:

```powershell
gh release create v0.6.0 "build/Sym-and-Vima-windows.zip" --title "Sym and Vima 0.6.0" --generate-notes
```

The download link at the top of this page always leads to the newest version, as long as the zip keeps its name.

Building music and noises again fetches about 1 GB of recordings into `art/.cache/`. That folder isn't part of the
project and can be deleted at any time.

The models in `art/blend/` can be opened in Blender, to look at or to borrow from. But they are written by the scripts
in `art/blender/`, and the next build writes them again. So change the script, or give your own version
another name.

Houses, things and clothes wear paintings, the `*_paint.webp` files next to the models. They can be painted over in any
picture program. To have new ones made, change the words in `art/concept/designs.py`, start
[ComfyUI](https://github.com/comfyanonymous/ComfyUI) with FLUX.2 klein, and run `python art/make_concepts.py` or
`python art/make_costumes.py sym`. Nobody needs that to play, build or change anything else.

## Licences

The code is [MIT](LICENSE). Art, music and words are [CC BY-SA 4.0](LICENSE-ASSETS.txt). The story comes from the book
*Fantasia II*, which is not part of this project and not covered by these licences. The full list, with
everybody whose recordings, meshes and fonts are in here: [CREDITS.md](CREDITS.md).

The neighbours of the two new lanes aren't in that folder, because they would double the download. To make one:
`python tools/dev.py models people:linnea`.
