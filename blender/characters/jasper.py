# Jasper (test character, 2026-12-08): an original 11-year-old for the Blender pipeline test.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/jasper.py
# -> public/models/characters/jasper.glb   (cast entry: { ..., "model": "models/characters/jasper.glb" })
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

SPEC = {
    "skin": "#f3d3b4",
    "top": {"kind": "hoodie", "color": "#36b3a2", "stripe": "#f2c14e"},
    "legs": {"kind": "jeans", "color": "#5470b0", "cuff": "#8ea6d8"},
    "shoes": {"kind": "sneaker", "color": "#f6f3ec", "sole": "#f08a3c"},
    "hair": {"kind": "swoop", "color": "#8a5634"},
    "accessories": [{"kind": "backpack", "color": "#e96a4f"}],
}

reset()
build(SPEC)
export("public/models/characters/jasper.glb")
