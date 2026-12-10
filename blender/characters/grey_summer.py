# Grey Summer cast (2026-12-08): Vance, Pia, Mom, and the grey twins (Jasper, Vance, the library samples as grey
# classmates, Mom's rain reveal). New designs, not approved yet. Jasper's approved spec is read from jasper.py, never edited.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/characters/grey_summer.py
import ast, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import bpy
from blocky import reset, export, Model
from character import build, grey_materials, C


def spec_of(name):
    tree = ast.parse(open(os.path.join(HERE, f"{name}.py")).read())
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "SPEC")


VANCE = {"skin": "#f5d2b0", "top": {"kind": "zipJacket", "color": "#7b4fc9", "inner": "#f2c14e", "trim": "#f6f3ec"},
         "legs": {"kind": "joggers", "color": "#2f3e6e", "stripe": "#f2c14e"},
         "shoes": {"kind": "sneaker", "color": "#f2c14e", "sole": "#7b4fc9"}, "hair": {"kind": "buzz", "color": "#c99a48"}}
PIA = {"skin": "#f7dcc4", "top": {"kind": "buttonShirt", "color": "#f39a3d", "collar": "#fbf3df"},
       "legs": {"kind": "shorts", "color": "#4b6fb0", "socks": "#fbf3df"},
       "shoes": {"kind": "sneaker", "color": "#e85d75", "sole": "#fbf3df"}, "hair": {"kind": "bob", "color": "#4a2e22"},
       "accessories": [{"kind": "glasses", "color": "#c0392b"}]}
MOM = {"skin": "#f3d3b4", "top": {"kind": "buttonShirt", "color": "#e0708a", "collar": "#f8e6ea", "long": True},
       "legs": {"kind": "jeans", "color": "#46629e"}, "shoes": {"kind": "flat", "color": "#8a5634"},
       "hair": {"kind": "bun", "color": "#8a5634"}}


def make(name, spec, drained=False, patch=False):
    reset()
    build(dict(spec))
    if drained:
        grey_materials()
    if patch:   # Mom after the rain: a grey patch behind her right ear, where the paint washed off
        m = Model("Patch_geo", bpy.data.objects["Head"])
        m.box((0.05, 0.36, 0.3), (-0.6, 0.62, -0.18), C("SkinGrey", "#8e9099"), bevel=0.02)
        m.finish()
    export(f"public/models/characters/{name}.glb")


make("vance", VANCE)
make("vance_grey", VANCE, drained=True)
make("pia", PIA)
make("mom", MOM)
make("mom_reveal", MOM, patch=True)
make("jasper_grey", spec_of("jasper"), drained=True)
for kid in ("mira", "theo", "ada", "sam"):
    make(f"{kid}_grey", spec_of(kid), drained=True)
# four more classmates, only ever seen grey (the "nine of us carrying one backpack")
EXTRA = {
    "kid1": {"skin": "#f2d0b0", "top": {"kind": "tee", "color": "#5aa05a"}, "legs": {"kind": "shorts", "color": "#c8a070"}, "shoes": {"kind": "sneaker", "color": "#e04848", "sole": "#f4f1ea"}, "hair": {"kind": "curly", "color": "#3a2a1e"}},
    "kid2": {"skin": "#f6d8bc", "top": {"kind": "hoodie", "color": "#e8b23a"}, "legs": {"kind": "joggers", "color": "#46508a"}, "shoes": {"kind": "boot", "color": "#7a5a3a", "sole": "#3a2a1e"}, "hair": {"kind": "ponytail", "color": "#b07a3a"}},
    "kid3": {"skin": "#efcba8", "top": {"kind": "zipJacket", "color": "#3a8ac0", "inner": "#f4f1ea"}, "legs": {"kind": "jeans", "color": "#384868"}, "shoes": {"kind": "sneaker", "color": "#f4f1ea", "sole": "#3a8ac0"}, "hair": {"kind": "swoop", "color": "#2e2420"}, "accessories": [{"kind": "cap", "color": "#d04a3a"}]},
    "kid4": {"skin": "#f8dec6", "top": {"kind": "buttonShirt", "color": "#c86ab0", "collar": "#f4f1ea"}, "legs": {"kind": "skirt", "color": "#4a7a4a"}, "shoes": {"kind": "flat", "color": "#3a4a8a"}, "hair": {"kind": "bun", "color": "#d8b060"}, "accessories": [{"kind": "scarf", "color": "#e8b23a"}]},
}
for k, s in EXTRA.items():
    make(f"{k}_grey", s, drained=True)
