# Mira (library sample, 2026-12-08): ponytail, yellow button shirt, navy skirt, red flats. Not an approved design.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/mira.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

SPEC = {"skin": "#f6d7bd", "top": {"kind": "buttonShirt", "color": "#f2c84b", "collar": "#fbf3df"}, "legs": {"kind": "skirt", "color": "#3f5a9a", "tights": "#c7b2e8"}, "shoes": {"kind": "flat", "color": "#d9534f"}, "hair": {"kind": "ponytail", "color": "#5a3a2a", "tie": "#5ec4b0"}}

reset()
build(SPEC)
export("public/models/characters/mira.glb")
