# Sam (library sample, adult): buzz cut, long-sleeved blue shirt, dark jeans, boots, cap. Not an approved design.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/sam.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

SPEC = {"skin": "#efcaa8", "top": {"kind": "buttonShirt", "color": "#8fb8e0", "long": True}, "legs": {"kind": "jeans", "color": "#3c4f7a"}, "shoes": {"kind": "boot", "color": "#6a4a36", "sole": "#3a3028"}, "hair": {"kind": "buzz", "color": "#6a5a4a"}, "accessories": [{"kind": "cap", "color": "#2f6b52", "color2": "#24503e"}]}

reset()
build(SPEC)
export("public/models/characters/sam.glb")
