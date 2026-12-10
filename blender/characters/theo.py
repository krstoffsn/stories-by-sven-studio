# Theo (library sample): curly auburn hair, open zip jacket, joggers, boots, glasses. Not an approved design.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/theo.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

SPEC = {"skin": "#f1cfae", "top": {"kind": "zipJacket", "color": "#e0643c", "inner": "#f2ead8"}, "legs": {"kind": "joggers", "color": "#7f8aa0"}, "shoes": {"kind": "boot", "color": "#9a6a44", "sole": "#5a4636"}, "hair": {"kind": "curly", "color": "#a0522d"}, "accessories": [{"kind": "glasses", "color": "#3a3550"}]}

reset()
build(SPEC)
export("public/models/characters/theo.glb")
