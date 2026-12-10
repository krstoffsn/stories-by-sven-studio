# Branding v3 mascot (2026-12-06, the user: "a brand-new character"): an original blocky kid with lavender messy
# hair with a pink streak, pink eyes, a cyan hoodie with the hood down and a pink cross-bag. Rendered on a flat green
# wall with bloom off so finish.sh can cut him out; logo.tsx then composites him with the glow, rays and sparkles.
#   ../../.venv/bin/python make_char.py  ->  char_avatar.json (1080), char_banner.json (1200)
import json, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../say-it-small"))
_spec = importlib.util.spec_from_file_location("sis_preview", "make_preview.py")
sis = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sis)
os.chdir(_cwd)
C, T, premium = sis.C, sis.T, sis.premium

PINK, CYAN, LAV = "#ff5ad8", "#2fd0ff", "#c9b2ff"
sis.MOODS["neon"] = dict(hemi=("#8a7ad8", "#2a1850", 1.0), key=("#fff2fa", float(os.environ.get("KEY", "2.4"))), fill=(PINK, 0.9),
                         rim=(CYAN, 6.0), bloom=(0.0, 0.5, 0.95), vig=0.0, warm=(1.0, 1.0, 1.0))
CAST = {"mascot": C("#f4cfae", os.environ.get("HAIR", "messyWave"), LAV, T("hoodie", color=CYAN, trim="#ffffff"),
                    {"color": "#2a1f5a", "style": "joggers", "shoes": "#ffffff", "shoeStyle": "sneaker", "accent": PINK},
                    extras=[("hood", CYAN), ("crossbag", PINK, "#ffffff")], features=["rosy", "freckles"], fc="#d89068",
                    face={"eyeStyle": "round", "eyeColor": PINK, "browColor": "#7a5ac8", "browStyle": "thick"}, accent=PINK, scale=0.84)}

# MASCOT=v2 swaps in the approved v2 Sven (branding v4 = v3's neon style with him); files get a "v2_" prefix
V2 = os.environ.get("MASCOT") == "v2"
if V2: CAST["mascot"] = json.load(open(os.path.join(HERE, "../branding-v2/cast.json")))["sven"]
PRE = "v2_" if V2 else ""
# the pink fill turned v2's black / white / blue outfit lavender; light him neutral with a blue fill so he stays himself
if V2: sis.MOODS["neon"].update(hemi=("#d8deee", "#2a2c3a", 0.8), fill=("#2f8cff", 0.8), key=("#fff8f2", 2.6))

PX, PZ, PY = 246, -20, 30   # floating 30 m up, so only the green wall is behind him (no deck or ground to cut out)
HEAD = 3.45 + PY
GREEN = "#00ff00"

def still(label, pos, tgt, actor, fov):
    lk = premium(pos, tgt, "neon", base_mode="day")
    lk["post"]["grade"].update(saturation=1.25, contrast=1.08, vignette=0)
    lk.pop("fog", None)
    d = [tgt[i] - pos[i] for i in range(3)]; n = sum(v * v for v in d) ** 0.5
    wall = {"shape": "box", "pos": [tgt[i] + d[i] / n * 25 for i in range(3)], "size": [30, 30, 30], "color": GREEN, "glow": 1.0}
    return {"id": label, "frames": 1, "set": "suburb", "setParams": {}, "look": "DAY_SUN", "actors": [actor],
            "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]}, "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": 12},
            "lookOverrides": lk, "motionBlur": "off", "vfx": [{"type": "props", "items": [wall]}]}

def A(face, **k): return dict({"character": "mascot", "pos": [PX, PZ], "yaw": -100, "y": PY, "faces": [{"f": 0, "v": face}], "blink": False}, **k)

avatar = still("avatar", [PX - 4.4, HEAD - 0.1, PZ - 1.3], [PX, HEAD + 0.15, PZ], A(os.environ.get("FACE", "bigHappy")), 30)
banner = still("banner", [PX - 8.5, HEAD - 0.9, PZ - 2.6], [PX, HEAD - 1.0, PZ - 0.9], A(os.environ.get("FACE", "bigHappy"), clips=[{"clip": "wave", "at": -12}]), 38)

for name, shot, w in [("char_avatar", avatar, 1080), ("char_banner", banner, 1200)]:
    json.dump({"shots": {"fps": 30, "width": w, "height": w, "shots": [shot], "cast": CAST}, "captions": []}, open(os.path.join(HERE, f"{PRE}{name}.json"), "w"))
if not V2: json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w"), indent=1)
print(f"wrote {PRE}char_avatar.json, {PRE}char_banner.json")
