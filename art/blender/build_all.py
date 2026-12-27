"""Rebuild every model.

    blender -b --factory-startup -P art/blender/build_all.py -- [group[:name,name]] ...

Groups: people, animals, nature, village, items. No arguments builds everything.
"""
import importlib
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
GROUPS = {"people": "characters", "animals": "animals", "nature": "nature", "village": "village", "items": "items"}
args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for arg in args or GROUPS:
    group, _, names = arg.partition(":")
    importlib.import_module(GROUPS[group]).build_all(names.split(",") if names else None)
