"""Everything one does with this project apart from playing it.

    python tools/dev.py                       says what is installed and what can be done
    python tools/dev.py play                  starts the game
    python tools/dev.py edit                  opens it in the Godot editor

    python tools/dev.py check                 compiles every script and shader
    python tools/dev.py test [rules] [story]  the tests, a few seconds
    python tools/dev.py bot [1 56]            somebody plays the whole year by themselves, a quarter of an hour
    python tools/dev.py scene 2 "Is Someone There?"     films one conversation, with a sheet of all its pictures
    python tools/dev.py film orders.txt       films whatever the orders say (tests/harness.gd knows them all)

    python tools/dev.py import                after adding or changing files
    python tools/dev.py models people:sym animals:pear village:forge items nature
    python tools/dev.py paint [village/home]  lays the concept art on freshly built models (models does it by itself)
    python tools/dev.py materials             after changing tools/make_materials.gd
    python tools/dev.py textures [faces]      textures, faces, ui, visions, sky, world
    python tools/dev.py pictures              the icons in the satchel and the portraits in the songbook
    python tools/dev.py music [autumn ...]    plays the music again (fetches 1 GB of instruments the first time)
    python tools/dev.py sounds [bell ...]
    python tools/dev.py everything            all of the above, in the right order

    python tools/dev.py build [windows] [linux] [macos]     a game to give away, in build/, also as a zip

Only Godot is needed to play and to change the story or the code. Blender is for models and
sounds; Python's numpy and Pillow are for textures, music and contact sheets. If a program
lives in an unusual place, say where in the environment variables GODOT and BLENDER.
"""
import concurrent.futures as cf
import glob
import os
import shutil
import subprocess
import sys
import time
import zipfile

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WINDOWS, MAC = sys.platform == "win32", sys.platform == "darwin"
GODOT_WANTED, BLENDER_WANTED = "4.8", "5.3"
PAINTERS = {"textures": "make_textures", "faces": "make_faces", "ui": "make_ui", "visions": "make_visions", "sky": "make_sky", "world": "make_world"}
QUIET = ("Godot Engine v", "Vulkan ", "OpenGL ", "D3D12 ", "   at: ", "     GDScript backtrace", "WARNING: ObjectDB", "WARNING: 1", "WARNING: 2")


def newest(pattern):
    return next(iter(sorted(glob.glob(os.path.expandvars(os.path.expanduser(pattern))), reverse=True)), None)


def godot():
    places = [r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\GodotEngine.GodotEngine_*\Godot_v4*_console.exe", r"%ProgramFiles%\Godot*\Godot_v4*_console.exe",
              r"%USERPROFILE%\Downloads\Godot_v4*\Godot_v4*_console.exe"] if WINDOWS else ["/Applications/Godot.app/Contents/MacOS/Godot", "~/Applications/Godot.app/Contents/MacOS/Godot", "/opt/godot*/Godot_v4*"]
    return os.environ.get("GODOT") or next(filter(None, map(newest, places)), None) or shutil.which("godot") or shutil.which("godot4")


def blender():
    places = [r"%ProgramFiles%\Blender Foundation\Blender 5*\blender.exe"] if WINDOWS else ["/Applications/Blender.app/Contents/MacOS/Blender", "/opt/blender*/blender"]
    return os.environ.get("BLENDER") or next(filter(None, map(newest, places)), None) or shutil.which("blender")


def need(what, path):
    if not path:
        sys.exit(f"I can't find {what}. Install it (tools/setup.cmd does that on Windows), or say where it is in the environment variable {what.upper()}.")
    return path


def version(path):
    try:
        out = subprocess.run([path, "--version"], capture_output=True, text=True, errors="replace", timeout=60).stdout
        return next((l.strip() for l in out.splitlines() if l.strip()), "?")
    except (OSError, subprocess.TimeoutExpired):
        return "does not start"


def run(cmd, seconds=None, show=None):
    """Runs something in the project folder, repeats what matters, and gives back (exit code, everything it said)."""
    p = subprocess.Popen(cmd, cwd=HERE, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    until, said, before = time.time() + seconds if seconds else None, [], set()
    with cf.ThreadPoolExecutor(1) as watch:
        if until:
            def stop():
                while p.poll() is None and time.time() < until:
                    time.sleep(0.2)
                if p.poll() is None:
                    print(f"(stopped after {seconds} s)")
                    p.kill()
            watch.submit(stop)
        for line in p.stdout:
            line = line.rstrip()
            said.append(line)
            if line and not line.startswith(QUIET) and "resources still in use" not in line and "instances were leaked" not in line and (show is None or show(line)) and line not in before:
                before.add(line)
                print("  " + line[:300])
    return p.wait(), said


def trouble(line):
    return any(w in line for w in ("ERROR", "WARNING", "error:", "Error:", "Traceback", "BROKEN"))


def game(*args, seconds=None, show=None):
    if not os.path.isdir(os.path.join(HERE, ".godot", "imported")) and "--import" not in args:
        print("The first time, Godot has to read all the pictures, models and music. That takes a few minutes.")
        game("--headless", "--import", show=trouble)
    return run([need("Godot", godot()), "--path", HERE, *args], seconds, show)


def python(script, *args):
    print(f"{script} {' '.join(args)}")
    return run([sys.executable, "-I", os.path.join(HERE, *script.split("/")), *args])


# --- what one can ask for --------------------------------------------------------------------

def hello():
    g, b = godot(), blender()
    print(__doc__)
    print(f"Godot    {version(g) + '   ' + g if g else 'not found (needed)'}")
    print(f"Blender  {version(b) + '   ' + b if b else 'not found (only for models and sounds)'}")
    if g and not version(g).startswith(GODOT_WANTED):
        print(f"         This was made with Godot {GODOT_WANTED}. A newer one will offer to convert the project; an older one can't open it.")
    if b and BLENDER_WANTED not in version(b):
        print(f"         The models were made with Blender {BLENDER_WANTED}. Others may work.")
    for name in ("numpy", "PIL"):
        try:
            print(f"{name:8} {__import__(name).__version__}")
        except ImportError:
            print(f"{name:8} not found (only for textures, music and contact sheets): python -m pip install numpy Pillow")
    if not os.path.isdir(os.path.join(HERE, ".godot", "imported")):
        print("\nNothing has been imported yet. `play`, `edit` or `import` does that, once, in a few minutes.")


def play(*args):
    game(*args)


def edit():
    subprocess.Popen([need("Godot", godot()), "--path", HERE, "-e"], cwd=HERE)


def import_():
    code, _ = game("--headless", "--import", show=lambda l: trouble(l) and "main.tscn" not in l)
    print("imported" if code == 0 else f"the import stopped with code {code}")
    return code


def check():
    code, _ = game("--headless", "--script", "tools/check_scripts.gd", show=lambda l: trouble(l) or "checked" in l)
    return code


def test(*names):
    with cf.ThreadPoolExecutor() as pool:
        jobs = [pool.submit(game, "--headless", "--audio-driver", "Dummy", "--script", "tests/run.gd", "--", n) for n in names or ("rules", "story")]
    return max(j.result()[0] for j in jobs)


def fresh(*parts):
    """An empty folder in build/, where Godot doesn't look for things to import."""
    out = os.path.join(HERE, "build", *parts)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    open(os.path.join(HERE, "build", ".gdignore"), "a").close()
    return out


def _film(orders, name, seconds, cols):
    out = fresh("film", name)
    file = os.path.join(out, "orders.txt")
    with open(file, "w", encoding="utf-8") as f:
        f.write(orders)
    code, _ = game("--audio-driver", "Dummy", "--", "--test", "do=" + file.replace("\\", "/"), "out=" + out.replace("\\", "/"), "size=1600x900", seconds=seconds, show=lambda l: not l.startswith("saved"))
    sheets = sheet(out, cols)
    print(f"{len(glob.glob(os.path.join(out, '*.png')))} pictures in {out}" + (", all of them on " + ", ".join(sheets) if sheets else ""))
    return code


def sheet(folder, cols=4, wide=600, rows=6):
    """All the pictures in a folder, small, on as few big ones as possible."""
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return []
    files, made = sorted(glob.glob(os.path.join(folder, "*.png")), key=os.path.getmtime), []
    high = wide * 9 // 16
    for k in range(0, len(files), cols * rows):
        part = files[k:k + cols * rows]
        page = Image.new("RGB", (cols * wide, (len(part) + cols - 1) // cols * high), (30, 20, 30))
        pen = ImageDraw.Draw(page)
        for i, f in enumerate(part):
            x, y = i % cols * wide, i // cols * high
            page.paste(Image.open(f).convert("RGB").resize((wide, high), Image.LANCZOS), (x, y))
            pen.text((x + 6, y + 4), os.path.basename(f)[:-4], fill=(255, 240, 90))
        made.append(os.path.join(folder, f"sheet_{len(made)}.jpg"))
        page.save(made[-1], quality=88)
    return [os.path.basename(m) for m in made]


def film(orders, seconds="240", cols="4"):
    with open(orders, encoding="utf-8") as f:
        return _film(f.read(), os.path.splitext(os.path.basename(orders))[0], int(seconds), int(cols))


def scene(day, title, seconds="240"):
    return _film(f"day {day}\nstop\nsettle\nscene 1 {title}\n", "scene", int(seconds), 5)


def bot(first="1", last="56"):
    out = fresh("bot")
    file = os.path.join(out, "orders.txt")
    with open(file, "w", encoding="utf-8") as f:
        f.write(f"year {first} {last}\n")
    code, said = game("--headless", "--audio-driver", "Dummy", "--", "--test", "do=" + file.replace("\\", "/"), "out=" + out.replace("\\", "/"), show=lambda l: l.startswith(("DAY", "BOT", "YEAR")) or trouble(l))
    return code or (0 if any(l.startswith("YEAR done") and ", 0 complaints" in l for l in said) else 1)


def models(*groups):
    b = need("Blender", blender())
    jobs = []
    for g in groups or ("people", "animals", "nature", "village", "items"):
        kind, _, names = g.partition(":")
        if kind == "people":                     # one Blender for each of them, a few at a time
            names = names or ",".join(sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(HERE, "assets", "models", "people", "*.glb"))))
            jobs += [f"people:{n}" for n in names.split(",")]
        else:
            jobs.append(g)

    def one(job):
        t = time.time()
        code, said = run([b, "-b", "--factory-startup", "-P", os.path.join("art", "blender", "build_all.py"), "--", job], show=trouble)
        broken = code != 0 or any("Traceback" in l for l in said)
        print(f"{job}: {'BROKEN, see above' if broken else 'done'} ({time.time() - t:.0f} s)")
        return broken
    with cf.ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 4) // 4))) as pool:
        broken = list(pool.map(one, jobs))
    # Blender places the eyes and mouth on the new skull. Refresh their material
    # coordinates too, even when only one person was rebuilt.
    if not any(broken) and any(job.startswith("people:") for job in jobs):
        code, _ = game("--headless", "--script", "tools/make_materials.gd", "--", "faces")
        if code:
            return code
    return paint(*{job.partition(":")[0] for job in jobs} & {"people", "village", "items", "nature"}) or int(any(broken))


def paint(*which):
    """art/concept/props has bodies made from pictures (Pixal3D on TRELLIS.2), *_paint.webp the paintings for everything else."""
    b, root = need("Blender", blender()), os.path.join(HERE, "assets", "models")
    names = [os.path.relpath(f, root).replace(os.sep, "/")[:-len("_paint.webp")] for f in glob.glob(os.path.join(root, "*", "*_paint.webp"))]

    def one(name):
        model, body = os.path.join(root, *name.split("/")) + ".glb", os.path.join(HERE, "art", "concept", "props", name.split("/")[1] + ".glb")
        if os.path.exists(body):
            shutil.copyfile(body, model)
            return False
        code, said = run([b, "-b", "--factory-startup", "-P", os.path.join("art", "blender", "dressing.py" if name.startswith("people/") else "painting.py"), "--", "lay", model, model, model[:-4] + "_paint.webp"], show=lambda l: trouble(l) or l.startswith("LAID"))
        return code != 0 and not any("LAID already" in l for l in said)
    with cf.ThreadPoolExecutor(max(1, min(6, (os.cpu_count() or 4) // 4))) as pool:
        broken = list(pool.map(one, [n for n in names if not which or n in which or n.split("/")[0] in which] if which or len(sys.argv) < 3 else []))
    return import_() or int(any(broken))


def materials():
    """The materials go into a model while it is being imported, so every model has to be imported again."""
    import_()
    code, _ = game("--headless", "--script", "tools/make_materials.gd", show=lambda l: trouble(l) or "written" in l)
    for f in glob.glob(os.path.join(HERE, ".godot", "imported", "*.glb-*")):
        os.remove(f)
    return import_() or code


def textures(*which):
    for w in which or PAINTERS:
        if w not in PAINTERS:
            sys.exit(f"There is no '{w}'. There are: {', '.join(PAINTERS)}")
        if python(f"art/{PAINTERS[w]}.py")[0]:
            return 1
    return import_()


def pictures():
    shutil.rmtree(os.path.join(HERE, "art", ".cache", "icons"), ignore_errors=True)
    game("--audio-driver", "Dummy", "--script", "tools/make_icons.gd", show=trouble)
    game("--audio-driver", "Dummy", "res://tools/make_portraits.tscn", show=trouble)
    return python("art/make_icons.py")[0] or import_()


def music(*names):
    if python("art/audio/fetch.py")[0] or python("art/audio/score.py", *names)[0]:
        return 1
    run([need("Blender", blender()), "-b", "--factory-startup", "-P", "art/audio/press.py", *(["--", *names] if names else [])], show=lambda l: "Blender" not in l)
    return import_()


def sounds(*names):
    if python("art/audio/fetch.py")[0]:
        return 1
    run([need("Blender", blender()), "-b", "--factory-startup", "-P", "art/audio/sounds.py", *(["--", *names] if names else [])], show=lambda l: "Blender" not in l)
    return import_()


def everything():
    return textures() or models() or materials() or pictures() or music() or sounds() or check() or test()


def build(*platforms):
    names = {"windows": ("Windows", "Sym and Vima.exe"), "linux": ("Linux", "SymAndVima.x86_64"), "macos": ("macOS", "Sym and Vima.zip")}
    for p in platforms or (["windows"] if WINDOWS else ["macos"] if MAC else ["linux"]):
        preset, file = names[p]
        folder = fresh(p)
        code, said = game("--headless", "--export-release", preset, os.path.join(folder, file), show=lambda l: trouble(l) and "main.tscn" not in l)
        if any("No export template" in l or "export templates" in l.lower() for l in said):
            print("Godot needs its export templates once: `edit`, then Editor > Manage Export Templates > Download and Install.")
        if code or not os.path.exists(os.path.join(folder, file)):
            return code or 1
        _papers(folder, p)
        to = os.path.join(HERE, "build", f"Sym-and-Vima-{p}.zip")
        with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(folder)):
                z.write(os.path.join(folder, f), "Sym and Vima/" + f)
        print(f"{to}: {os.path.getsize(to) / 1048576:.0f} MB, ready to give away")
    return 0


def _papers(folder, platform):
    """What has to be written next to a game that one gives away: whose work is in it, and how to play."""
    def read(*parts):
        with open(os.path.join(HERE, *parts), encoding="utf-8") as f:
            return f.read()

    for f in ("LICENSE", "LICENSE-ASSETS.txt", "CREDITS.md"):
        shutil.copy(os.path.join(HERE, f), folder)
    with open(os.path.join(folder, "FONT-LICENSES.txt"), "w", encoding="utf-8") as f:
        f.write(("\n" + "=" * 60 + "\n\n").join(read(p) for p in sorted(glob.glob(os.path.join(HERE, "assets", "fonts", "*-OFL.txt")))))
    game("--headless", "--script", "tools/engine_license.gd", "--", "to=" + os.path.join(folder, "GODOT-LICENSE.txt").replace("\\", "/"), show=trouble)
    if platform == "windows":
        number = next(l.split('"')[1] for l in read("project.godot").splitlines() if l.startswith("config/version="))
        with open(os.path.join(folder, "HOW TO PLAY.txt"), "w", encoding="utf-8", newline="\r\n") as f:
            f.write(read("docs", "HOW-TO-PLAY.txt").replace("{version}", number))


COMMANDS = {"play": play, "edit": edit, "import": import_, "check": check, "test": test, "bot": bot, "scene": scene, "film": film, "models": models, "paint": paint, "materials": materials,
            "textures": textures, "pictures": pictures, "music": music, "sounds": sounds, "everything": everything, "build": build, "help": hello}

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    what = sys.argv[1] if len(sys.argv) > 1 else "help"
    if what not in COMMANDS:
        sys.exit(f"I don't know '{what}'. There are: {', '.join(COMMANDS)}")
    try:
        sys.exit(COMMANDS[what](*sys.argv[2:]) or 0)
    except TypeError as e:
        if "positional argument" in str(e):
            sys.exit(f"{what}: {e}\n{__doc__}")
        raise
    except KeyboardInterrupt:
        sys.exit(130)
