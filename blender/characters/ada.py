# Ada (library sample): blonde bob, lavender tee, teal shorts, headphones. Not an approved design.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/ada.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

SPEC = {"skin": "#f8dcc4", "top": {"kind": "tee", "color": "#b79be0"}, "legs": {"kind": "shorts", "color": "#3a9a8a"}, "shoes": {"kind": "sneaker", "color": "#f6f3ec", "sole": "#f06a8a"}, "hair": {"kind": "bob", "color": "#e2b866"}, "accessories": [{"kind": "headphones", "color": "#6cc4a8"}]}

reset()
build(SPEC)
export("public/models/characters/ada.glb")
