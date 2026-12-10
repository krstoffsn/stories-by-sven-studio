# Design preview for the modern suburban coastal town and the redesigned cast (2026-12-03). Writes cast.json,
# sheet.json (CastSheet props) and preview.json (Final props: one still per shot). No audio, no captions.
import json, math
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_POST = {"toneMapping": "none", "exposure": 0.96, "bloom": {"strength": 0.38, "radius": 0.7, "threshold": 0.86}, "ao": {"radius": 1.4, "intensity": 1.15}, "grade": {"saturation": 1.12, "contrast": 1.08, "lift": [0.01, 0.01, 0.03], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}}
NIGHT_POST = {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.55, "radius": 0.85, "threshold": 0.8}, "ao": {"radius": 1.6, "intensity": 1.1}, "grade": {"saturation": 1.1, "contrast": 1.1, "lift": [0, 0.01, 0.04], "gain": [1.02, 0.97, 1.05], "gamma": 1, "vignette": 0}}

def T(kind, **k): return {"kind": kind, **k}
def C(skin, hair, hc, torso, legs, sleeves=None, extras=(), features=(), fc=None):
    d = {"skin": skin, "hair": {"style": hair, "color": hc}, "outfit": {"torso": torso, "legs": legs}}
    if sleeves: d["outfit"]["sleeves"] = sleeves
    if extras: d["extras"] = [dict(kind=e[0], **({"color": e[1]} if len(e) > 1 else {}), **({"color2": e[2]} if len(e) > 2 else {})) for e in extras]
    if features: d["features"] = list(features)
    if fc: d["featureColor"] = fc
    return d

CAST = {
  # main
  "me":        C("#e8b48c", "curtains", "#3a2418", T("hoodie", color="#e0a43a"), {"color": "#34363c", "style": "joggers", "accent": "#f2f2f2", "shoes": "#f4f2ee", "shoeStyle": "sneaker", "accent": "#2f9a8a"},
                 extras=[("backpack", "#2f7a70", "#f0c030")], features=["freckles"]),
  "mom":       C("#f0c4a0", "wavy", "#4a2a1c", T("cardigan", color="#9ab08a", inner="#f4ecd8", trim="#7a9070"), {"color": "#4a6a9a", "style": "jeans", "shoes": "#c89a6a", "shoeStyle": "flat", "sole": "#7a5a3a"},
                 extras=[("earrings", "#d8b040"), ("watch", "#d8b040", "#f4f2ee")], features=["lashes"]),
  "gran":      C("#e8c0a0", "highBun", "#f2f0ec", T("cardigan", color="#b8a0c8", inner="#f6f2ea", trim="#8a70a0"), {"color": "#8a8a90", "style": "slacks", "shoes": "#6a4a34", "shoeStyle": "loafer"},
                 extras=[("glasses", "#8a5a3a")], features=["wrinkles", "rosy"]),
  "sable":     C("#d8a880", "topHat", "#101014", T("blazer", color="#2a2a30", shirt="#f4f2ee", tie="#6a2a8a", pin="#d8b040"), {"color": "#24242a", "style": "slacks", "shoes": "#101012", "shoeStyle": "loafer"},
                 features=["mustache", "mole"], fc="#101014"),
  "mayor":     C("#c89070", "sidePart", "#141416", T("blazer", color="#1e2e4e", shirt="#cfe0f0", tie="#b02a2a", pin="#d8b040"), {"color": "#1e2e4e", "style": "slacks", "shoes": "#5a3a24", "shoeStyle": "loafer"},
                 extras=[("watch", "#d8b040", "#f4f2ee")], features=["stubble"], fc="#141416"),
  "abernathy": C("#f0c8a8", "quiff", "#2a1c14", T("buttonShirt", color="#dce8f6", check="#9ab8e0", collar="#f4f8fc"), {"color": "#c8b088", "style": "chinos", "shoes": "#6a4026", "shoeStyle": "loafer"},
                 extras=[("glasses", "#1a1a1e"), ("lanyard", "#173a5e", "#f4f2ee")]),
  "penrose":   C("#8a5a3c", "crop", "#2a1a12", T("graphicTee", color="#f4ecd8", ink="#e07a3a", motif="sun"), {"color": "#2e3a52", "style": "jeans", "shoes": "#1e1e22", "shoeStyle": "sneaker", "accent": "#e07a3a"},
                 sleeves={"color": "#f4ecd8", "length": 0.45}, extras=[("apron", "#2f4f4a", "#f6e6c4")], features=["beard"], fc="#1e140e"),
  # support
  "townieA":   C("#f4d0b0", "ponytail", "#8a3a20", T("puffer", color="#e0705a", inner="#4a4a50"), {"color": "#1e1e24", "style": "joggers", "accent": "#e0705a", "shoes": "#f4f2ee", "shoeStyle": "sneaker"},
                 extras=[("headphones", "#f4f2ee", "#e0705a"), ("crossbag", "#a87a4a", "#c8945a")], features=["lashes", "freckles"]),
  "townieB":   C("#6a4028", "afro", "#1a1410", T("zipJacket", color="#5a6a3a", inner="#f2f0ea"), {"color": "#7a9ac0", "style": "jeans", "shoes": "#a87a4a", "shoeStyle": "boot", "sole": "#3a2a1e"},
                 features=["beard"], fc="#1a1410"),
  "ashA":      C("#d0a080", "buzz", "#ecebe6", T("puffer", color="#24344e", inner="#c8c4bc"), {"color": "#5a6040", "style": "chinos", "shoes": "#3a2a1e", "shoeStyle": "boot"},
                 extras=[("cap", "#24344e", "#24344e")], features=["beard", "wrinkles"], fc="#ecebe6"),
  "ashB":      C("#b07850", "bob", "#f0eee8", T("cardigan", color="#3a7a7a", inner="#f4ecd8", trim="#2a5a5a"), {"color": "#4a4a50", "style": "skirt", "shoes": "#2a2a2e", "shoeStyle": "flat", "tights": "#3a3a40"},
                 extras=[("glasses", "#b03a2e"), ("earrings", "#d8b040"), ("scarf", "#e0a43a", "#b03a2e")], features=["wrinkles"]),
  "cardKidA":  C("#5a3420", "braids", "#1a1410", T("graphicTee", color="#b8a0e0", ink="#ffffff", motif="star"), {"color": "#4a6a9a", "style": "jeans", "length": 0.55, "shoes": "#f4f2ee", "shoeStyle": "sneaker", "accent": "#e05a9a"},
                 sleeves={"color": "#b8a0e0", "length": 0.4}, extras=[("backpack", "#e05a9a", "#f4f2ee")]),
  "cardKidB":  C("#f4d4b8", "tufts", "#c0602a", T("buttonShirt", color="#c83a2e", check="#2a2a30"), {"color": "#6a6e76", "style": "joggers", "accent": "#2a2a30", "shoes": "#2a6ad0", "shoeStyle": "sneaker", "accent": "#f4f2ee"},
                 sleeves={"color": "#c83a2e", "length": 0.5}, extras=[("cap", "#2a6ad0", "#f4f2ee")], features=["freckles"]),
  "bald":      C("#e0b090", "bald", "#000000", T("zipJacket", color="#1e1e22", inner="#b02a2a"), {"color": "#1a1a1e", "style": "jeans", "shoes": "#101012", "shoeStyle": "boot"},
                 extras=[("sunglasses", "#101012")], features=["stubble"], fc="#5a4a40"),
}
MAIN = ["me", "mom", "gran", "penrose", "sable", "mayor", "abernathy"]
SUPPORT = ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB", "bald"]

def key_from(pos, tgt):
    dx, dz = pos[0] - tgt[0], pos[2] - tgt[2]; n = math.hypot(dx, dz) or 1
    return [round(dx / n * 0.62 + 0.25, 3), 0.45, round(dz / n * 0.62, 3)]
def look(pos, tgt, night=False):
    if night:
        return {"post": NIGHT_POST, "sky": {"top": "#0c1430", "horizon": "#2a3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.06, "cloudLight": "#5a6a9a", "cloudDark": "#1a2040", "cloudCover": 0.25, "cloudScale": 1.3, "cloudSeed": 5},
                "fog": {"color": "#1a2448", "density": 0.003},
                "lights": {"hemi": {"sky": "#4a5a96", "ground": "#1c1a2a", "intensity": 1.2}, "key": {"color": "#b8c8ff", "intensity": 1.6, "from": key_from(pos, tgt), "shadow": True}}}
    return {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0022}, "post": DAY_POST,
            "lights": {"hemi": {"sky": "#cfdcff", "ground": "#a08a74", "intensity": 0.9}, "key": {"color": "#ffe2b8", "intensity": 3.3, "from": key_from(pos, tgt), "shadow": True}}}

files = {}
def shot(file, label, pos, tgt, actors=(), night=False, fov=47, focus=None, extent=30):
    files.setdefault(file, []).append({"id": f"{len(files.get(file, [])):02d}_{label}", "frames": 1, "set": "suburb", "setParams": {"night": night}, "look": "DAY_SUN",
                  "actors": list(actors), "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
                  "shadow": {"focus": focus or [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": look(pos, tgt, night), "motionBlur": "off"})
def row(ids, xc, z, dx, faces=None, yaw=0):
    x0 = xc - (len(ids) - 1) * dx / 2
    return [{"character": c, "pos": [x0 + i * dx, z], "yaw": yaw, "faces": [{"f": 0, "v": (faces or {}).get(c, "neutralTalk")}], "blink": False} for i, c in enumerate(ids)]

F = {"sable": "smug", "mayor": "smug", "me": "bigHappy", "gran": "happyArcs", "penrose": "dotSmile", "townieA": "bigHappy", "cardKidA": "dotSmile", "bald": "blank"}
Z = -11  # north sidewalk in front of the bank: clear of lamps, tables and planters
# characters (landscape): full bodies, waist-up pairs, shoes, backs
for i, grp in enumerate([MAIN[:4], MAIN[4:], SUPPORT[:4], SUPPORT[4:]]):
    shot("chars", f"full_{i+1}", [0, 3.4, Z + 21], [0, 2.75, Z], row(grp, 0, Z, 4.6, F), fov=30, extent=24)
for i, grp in enumerate([["me", "mom"], ["gran", "penrose"], ["sable", "mayor"], ["abernathy", "townieA"], ["townieB", "ashA"], ["ashB", "bald"], ["cardKidA", "cardKidB"]]):
    shot("chars", f"close_{i+1}", [0, 4.5, Z + 10.5], [0, 4.0, Z], row(grp, 0, Z, 4.6, F), fov=30, extent=14)
shot("chars", "shoes", [0, 1.5, Z + 13], [0, 1.1, Z], row(["me", "mom", "penrose", "townieB"], 0, Z, 4.6), fov=40, extent=16)
shot("chars", "backs", [0, 4.6, Z + 19], [0, 3.2, Z], row(["me", "penrose", "townieA", "ashB"], 0, Z, 4.6, yaw=180), fov=30, extent=20)
# locations (portrait, the video's own format)
shot("places", "town_wide", [300, 62, 75], [30, 0, -10], fov=50, focus=[120, 0, 0], extent=300)
files["places"][-1]["lookOverrides"]["fog"]["density"] = 0.0009
shot("places", "main_street", [-78, 6, 5], [10, 7, -18], row(["townieA", "townieB"], -58, -11, 3.2, yaw=90), focus=[-30, 0, -10], extent=70)
shot("places", "bakery", [-38, 6.5, 12], [-38, 7.5, -20], row(["penrose"], -42, -14, 0, F), extent=40)
shot("places", "bank", [0, 6, 16], [0, 10, -20], row(["abernathy"], 3, -14, 0), extent=45)
shot("places", "store", [40, 6, 13], [40, 5.5, -20], row(["cardKidA", "cardKidB"], 36, -13, 4.4, F), extent=45)
shot("places", "school", [117, 9, 6], [117, 8, -50], row(["me"], 112, -20, 0, F), extent=80)
shot("places", "houses", [-96, 8, -3], [-72, 6, 30], row(["mom"], -80, 16, 0, F, yaw=200), extent=70)
shot("places", "park", [-96, 9, -6], [-122, 4, -44], extent=70)
shot("places", "harbour_pier", [205, 6.5, -21], [272, 3, -22], row(["ashA"], 222, -18.5, 0, yaw=-70), extent=90)
shot("places", "lighthouse", [246, 9, 12], [330, 20, -95], extent=140)
shot("places", "night_street", [-22, 6, 12], [-6, 7, -20], row(["sable"], -6, -13, 0, F), night=True, extent=50)
shot("places", "night_harbour", [212, 5, -12], [330, 26, -95], night=True, extent=140)
json.dump(CAST, open("cast.json", "w"), indent=1)
json.dump({"cast": CAST}, open("sheet.json", "w"))
for f, (w, h) in {"chars": (1600, 900), "places": (900, 1200)}.items():
    json.dump({"shots": {"fps": 30, "width": w, "height": h, "shots": files[f], "cast": CAST}, "captions": []}, open(f + ".json", "w"))
    print(f, len(files[f]), "shots")
