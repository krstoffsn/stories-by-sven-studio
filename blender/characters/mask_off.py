# Mask Off cast (2026-12-09): Dex (blue mask, from the user's clip still), the Debate Guy (our own design, not a
# likeness), the Mayor, a photographer and four classmates in colour. New designs, not approved yet.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/mask_off.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import reset, export
from character import build

MASK = {"kind": "mask", "color": "#9cc8ec", "dot": "#ffffff"}
DEX = {"skin": "#f6d8bc", "top": {"kind": "hoodie", "color": "#6b7a48", "stripe": "#87965f"},
       "legs": {"kind": "joggers", "color": "#4d5566", "stripe": "#87965f"},
       "shoes": {"kind": "sneaker", "color": "#f4f1ea", "sole": "#6b7a48"}, "hair": {"kind": "mod", "color": "#2e2420"},
       "accessories": [{"kind": "glasses", "color": "#2b2b33"}, MASK]}
DEBATE = {"skin": "#f3d0ae", "top": {"kind": "buttonShirt", "color": "#8e3b46", "collar": "#f2e6e0"},
          "legs": {"kind": "jeans", "color": "#3d4f78"}, "shoes": {"kind": "boot", "color": "#6a4a32", "sole": "#3a2a1e"},
          "hair": {"kind": "swoop", "color": "#c9a060"}, "accessories": [{"kind": "sunglasses"}]}
MAYOR = {"skin": "#f5d6b8", "top": {"kind": "buttonShirt", "color": "#2f4a7a", "collar": "#f4f1ea", "long": True},
         "legs": {"kind": "jeans", "color": "#3a3f52"}, "shoes": {"kind": "flat", "color": "#4a3428"},
         "hair": {"kind": "buzz", "color": "#b9b4ac"}, "accessories": [{"kind": "scarf", "color": "#d8443a"}]}
PHOTOGRAPHER = {"skin": "#f2d2b4", "top": {"kind": "zipJacket", "color": "#7b5cc4", "inner": "#f4f1ea", "trim": "#5a3e9a"},
                "legs": {"kind": "jeans", "color": "#46629e"}, "shoes": {"kind": "sneaker", "color": "#3a4a8a", "sole": "#f4f1ea"},
                "hair": {"kind": "bun", "color": "#6a4632"}, "accessories": [{"kind": "cap", "color": "#3a4a8a"}]}
KIDS = {   # colour versions of Grey Summer's four grey-only classmates (same specs)
    "kid1": {"skin": "#f2d0b0", "top": {"kind": "tee", "color": "#5aa05a"}, "legs": {"kind": "shorts", "color": "#c8a070"}, "shoes": {"kind": "sneaker", "color": "#e04848", "sole": "#f4f1ea"}, "hair": {"kind": "curly", "color": "#3a2a1e"}},
    "kid2": {"skin": "#f6d8bc", "top": {"kind": "hoodie", "color": "#e8b23a"}, "legs": {"kind": "joggers", "color": "#46508a"}, "shoes": {"kind": "boot", "color": "#7a5a3a", "sole": "#3a2a1e"}, "hair": {"kind": "ponytail", "color": "#b07a3a"}},
    "kid3": {"skin": "#efcba8", "top": {"kind": "zipJacket", "color": "#3a8ac0", "inner": "#f4f1ea"}, "legs": {"kind": "jeans", "color": "#384868"}, "shoes": {"kind": "sneaker", "color": "#f4f1ea", "sole": "#3a8ac0"}, "hair": {"kind": "swoop", "color": "#2e2420"}, "accessories": [{"kind": "cap", "color": "#d04a3a"}]},
    "kid4": {"skin": "#f8dec6", "top": {"kind": "buttonShirt", "color": "#c86ab0", "collar": "#f4f1ea"}, "legs": {"kind": "skirt", "color": "#4a7a4a"}, "shoes": {"kind": "flat", "color": "#3a4a8a"}, "hair": {"kind": "bun", "color": "#d8b060"}, "accessories": [{"kind": "scarf", "color": "#e8b23a"}]},
}


def with_acc(spec, kind, **kw):
    return {**spec, "accessories": [dict(a, **kw) if a["kind"] == kind else a for a in spec["accessories"]]}


def make(name, spec):
    reset()
    build(dict(spec))
    export(f"public/models/characters/{name}.glb")


make("dex", DEX)
make("dex_inch", with_acc(DEX, "mask", drop=0.18))      # "pulled the mask down. One inch."
make("dex_two", with_acc(DEX, "mask", drop=0.36))       # "Two inches"
make("debate_guy", DEBATE)
make("debate_guy_crack", with_acc(DEBATE, "sunglasses", crack=True))
make("mayor", MAYOR)
make("photographer", PHOTOGRAPHER)
for k, s in KIDS.items():
    make(k, s)
