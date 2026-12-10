# Design preview for "Everything Comes Back" (2026-12-04): the five-person cast (plus story variants), Linden Court,
# Wren's house inside, and the park. Writes cast.json, chars.json (landscape stills) and places.json (portrait stills).
import json, math, sys
sys.path.insert(0, "../suburb-design")
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_POST = {"toneMapping": "none", "exposure": 0.96, "bloom": {"strength": 0.38, "radius": 0.7, "threshold": 0.86}, "ao": {"radius": 1.4, "intensity": 1.15}, "grade": {"saturation": 1.12, "contrast": 1.08, "lift": [0.01, 0.01, 0.03], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}}
NIGHT_POST = {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.45, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.6, "intensity": 1.1}, "grade": {"saturation": 1.1, "contrast": 1.1, "lift": [0, 0.01, 0.04], "gain": [1.02, 0.97, 1.05], "gamma": 1, "vignette": 0}}
CAM_POST = {"toneMapping": "none", "exposure": 1.25, "bloom": {"strength": 0.6, "radius": 0.9, "threshold": 0.7}, "ao": {"radius": 1.4, "intensity": 0.9}, "grade": {"saturation": 0.0, "contrast": 1.25, "lift": [0.03, 0.03, 0.03], "gain": [0.95, 1.0, 0.95], "gamma": 1, "vignette": 0.55}}

def T(kind, **k): return {"kind": kind, **k}
def C(skin, hair, hc, torso, legs, sleeves=None, extras=(), features=(), fc=None, face=None, scale=None, accent=None):
    d = {"skin": skin, "hair": {"style": hair, "color": hc}, "outfit": {"torso": torso, "legs": legs}}
    if accent: d["hair"]["accent"] = accent
    if sleeves: d["outfit"]["sleeves"] = sleeves
    if extras: d["extras"] = [dict(kind=e[0], **({"color": e[1]} if len(e) > 1 else {}), **({"color2": e[2]} if len(e) > 2 else {})) for e in extras]
    if features: d["features"] = list(features)
    if fc: d["featureColor"] = fc
    if face: d["face"] = face
    if scale: d["scale"] = scale
    return d
def V(base, **over):  # a story variant: deep-copied base with replaced parts
    d = json.loads(json.dumps(CAST[base]))
    for k, v in over.items():
        if k == "legs": d["outfit"]["legs"].update(v)
        elif k == "torso": d["outfit"]["torso"] = v
        elif k == "sleeves": d["outfit"]["sleeves"] = v
        elif k == "addExtras": d["extras"] = d.get("extras", []) + [dict(kind=e[0], **({"color": e[1]} if len(e) > 1 else {}), **({"color2": e[2]} if len(e) > 2 else {})) for e in v]
        elif k == "dropExtras": d["extras"] = [e for e in d.get("extras", []) if e["kind"] not in v]
        else: d[k] = v
    return d

CAST = {
  # Wren, 11: copper curls in a high puff with a sunflower scrunchie, freckles, mint windbreaker over a striped tee, olive cargos, white high-tops
  "wren":   C("#f4cba8", "puffCurls", "#b4532a", T("windbreaker", color="#7cc8b0", color2="#f4f0e4", inner="#f4ead6", innerStripe="#e0603a"),
              {"color": "#6a7244", "style": "cargo", "shoes": "#f6f6f2", "shoeStyle": "hightop", "accent": "#f2c030"},
              features=["freckles", "rosy"], fc="#c0703a", face={"eyeStyle": "round", "eyeColor": "#4a8a4a", "browColor": "#8a3a1a", "browStyle": "thin"}, scale=0.82, accent="#f2c030"),
  # Dana (Mom): night-shift nurse - auburn claw-clip updo, tired eyes, oatmeal long cardigan over teal scrubs, hospital lanyard, white clogs
  "mom":    C("#f0c4a0", "clawUpdo", "#7a3420", T("cardigan", color="#d8ccb4", inner="#2f8a8a", trim="#c4b89e"),
              {"color": "#2f8a8a", "style": "slacks", "shoes": "#f2f2ee", "shoeStyle": "loafer", "sole": "#d8d8d4"},
              extras=[("coatTails", "#d8ccb4"), ("lanyard", "#2f6ab0", "#f4f2ee"), ("watch", "#2a2a2e", "#f4f2ee")], features=["tired", "lashes"], fc="#a87a70",
              face={"eyeStyle": "almond", "eyeColor": "#4a7a4a", "browColor": "#5a2416", "browStyle": "thin"}, accent="#c8843a"),
  # Felix, 12: never sleeps - messy black wavy fringe, dark circles, oversized charcoal hoodie, orange headphones, moon-print pyjama pants, socks and slides
  "felix":  C("#dcae88", "messyWave", "#17161a", T("hoodie", color="#3a3c44", trim="#2e3038"),
              {"color": "#283054", "style": "pajama", "accent": "#f2d870", "shoes": "#1e1e22", "shoeStyle": "slides", "tights": "#d8d4cc"},
              extras=[("headphones", "#e8762a", "#2a2a2e")], features=["tired"], fc="#8a6a5a",
              face={"eyeStyle": "sleepy", "eyeColor": "#5a3e2a", "browColor": "#141418", "browStyle": "thick"}, scale=0.85),
  # Mrs. Pruitt: the street's self-appointed captain - sleek silver bob, white visor, magenta tracksuit, whistle, fanny pack, purple glasses
  "pruitt": C("#f2d0b8", "silverBob", "#d4d4da", T("tracksuit", color="#c8327a", stripe="#f4f2ee", inner="#f4f2ee"),
              {"color": "#c8327a", "style": "joggers", "accent": "#f4f2ee", "shoes": "#f6f6f2", "shoeStyle": "sneaker", "sole": "#e8e8e4"},
              extras=[("visor", "#f4f2ee", "#f4f2ee"), ("glasses", "#6a2a6a"), ("whistle", "#c8ccd0", "#f4f2ee"), ("fannyPack", "#2a2a30", "#c8ccd0")],
              features=["wrinkles", "lashes"], face={"eyeStyle": "small", "eyeColor": "#3a5a8a", "browColor": "#a8a8b0", "browStyle": "arched"}),
  # Mr. Okafor: the mail carrier - grey crop and grey beard, light-blue short-sleeve shirt, navy shorts, knee socks, mail satchel, wide-brim hat
  "okafor": C("#7a4a30", "shortCrop", "#a8a6a2", T("buttonShirt", color="#a8c8e8", collar="#e8f0f8"),
              {"color": "#24345a", "style": "chinos", "length": 0.45, "tights": "#24345a", "shoes": "#1e1e22", "shoeStyle": "sneaker", "sole": "#f2f2ee"},
              sleeves={"color": "#a8c8e8", "length": 0.4}, extras=[("satchel", "#6a4a30", "#d8b040"), ("brimHat", "#d8ccb0", "#24345a")],
              features=["beard"], fc="#b8b6b0", face={"eyeStyle": "round", "eyeColor": "#3a2418", "browColor": "#a8a6a2", "browStyle": "thick"}),
}
# story variants (same person, story-driven changes only)
CAST["wren_mud"] = V("wren", legs={"mud": True})
CAST["wren_brace"] = V("wren", addExtras=[("brace", "#2a2a30", "#9aa0a8")])
CAST["wren_pj"] = V("wren", torso=T("graphicTee", color="#b8b0e8", ink="#f2c030", motif="star"), sleeves={"color": "#b8b0e8", "length": 1},
                    legs={"style": "pajama", "color": "#9ab0e0", "accent": "#f4f2ea", "mud": True})
CAST["felix_hood"] = V("felix", addExtras=[("hoodUp", "#3a3c44", "#d8d4cc")], dropExtras=["headphones"])
CAST["mom_scrubs"] = V("mom", torso=T("scrubs", color="#2f8a8a"), sleeves={"color": "#2f8a8a", "length": 0.4}, dropExtras=["coatTails"])
# neighbours reused unchanged from the approved suburb cast
OLD = json.load(open("../suburb-design/cast.json"))
for k in ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB", "gran", "abernathy"]: CAST[k] = OLD[k]

# ---- Linden Court geometry (mirrors src/engine/sets/lindenCourt.ts)
ANG = [-135, -80, -25, 30, 85, 140]; RAD = 46
def L(i, lx, ly, lz):
    a = math.radians(ANG[i]); return [round(RAD * math.sin(a) - lx * math.cos(a) - lz * math.sin(a), 2), ly, round(RAD * math.cos(a) + lx * math.sin(a) - lz * math.cos(a), 2)]
def Lyaw(i, local_yaw=0): return ANG[i] + 180 + local_yaw  # an actor facing local +Z (toward the circle) at house i

def key_from(pos, tgt):
    dx, dz = pos[0] - tgt[0], pos[2] - tgt[2]; n = math.hypot(dx, dz) or 1
    return [round(dx / n * 0.62 + 0.25, 3), 0.45, round(dz / n * 0.62, 3)]
NIGHT_SKY = {"top": "#0c1430", "horizon": "#2a3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.06, "cloudLight": "#5a6a9a", "cloudDark": "#1a2040", "cloudCover": 0.25, "cloudScale": 1.3, "cloudSeed": 5}
def look(pos, tgt, mode="day"):
    if mode == "night":
        return {"post": NIGHT_POST, "sky": NIGHT_SKY, "fog": {"color": "#1a2448", "density": 0.004},
                "lights": {"hemi": {"sky": "#4a5a96", "ground": "#1c1a2a", "intensity": 1.2}, "key": {"color": "#b8c8ff", "intensity": 1.5, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "cam":  # porch camera: night vision greyscale, blown highlights, heavy vignette
        return {"post": CAM_POST, "sky": NIGHT_SKY, "fog": {"color": "#1a2448", "density": 0.006},
                "lights": {"hemi": {"sky": "#8a96b0", "ground": "#3a3a40", "intensity": 1.6}, "key": {"color": "#ffffff", "intensity": 2.2, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "in":
        return {"post": DAY_POST, "lights": {"hemi": {"sky": "#f2ebe0", "ground": "#9a8a78", "intensity": 1.45}, "key": {"color": "#ffeccc", "intensity": 2.4, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "inNight":
        return {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#4a5a8a", "ground": "#2a2230", "intensity": 0.9}, "key": {"color": "#ffd0a0", "intensity": 1.3, "from": key_from(pos, tgt), "shadow": True}}}
    return {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0022}, "post": DAY_POST,
            "lights": {"hemi": {"sky": "#cfdcff", "ground": "#a08a74", "intensity": 0.9}, "key": {"color": "#ffe2b8", "intensity": 3.3, "from": key_from(pos, tgt), "shadow": True}}}

files = {}
def shot(file, label, pos, tgt, actors=(), mode="day", fov=47, focus=None, extent=30, set_="lindenCourt", sp=None, vfx=None):
    s = {"id": f"{len(files.get(file, [])):02d}_{label}", "frames": 1, "set": set_, "setParams": sp or {}, "look": "DAY_SUN",
         "actors": list(actors), "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
         "shadow": {"focus": focus or [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": look(pos, tgt, mode), "motionBlur": "off"}
    if vfx: s["vfx"] = vfx
    files.setdefault(file, []).append(s)
def A(c, x, z, yaw=0, face="neutralTalk", y=None, prop=None):
    a = {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}
    if y is not None: a["y"] = y
    if prop: a["prop"] = prop
    return a
def row(ids, xc, z, dx, faces=None, yaw=0):
    x0 = xc - (len(ids) - 1) * dx / 2
    return [A(c, x0 + i * dx, z, yaw, (faces or {}).get(c, "neutralTalk")) for i, c in enumerate(ids)]

F = {"wren": "bigHappy", "mom": "dotSmile", "felix": "blank", "pruitt": "smug", "okafor": "happyArcs", "wren_pj": "eyesClosedTalk", "felix_hood": "worried", "wren_brace": "worried", "mom_scrubs": "neutralTalk", "wren_mud": "worried"}
Z = -16   # south part of the turning circle; the camera looks toward +Z (the island tree and houses behind the cast)
MAIN = ["mom", "wren", "felix", "pruitt", "okafor"]
shot("chars", "lineup", [0, 3.6, Z - 26], [0, 3.1, Z], row(MAIN, 0, Z, 4.7, F, 180), fov=30, extent=26)
shot("chars", "variants", [0, 3.4, Z - 26], [0, 2.9, Z], row(["wren_mud", "wren_brace", "wren_pj", "felix_hood", "mom_scrubs"], 0, Z, 4.7, F, 180), fov=30, extent=26)
for i, grp in enumerate([["wren", "felix"], ["mom", "pruitt"], ["okafor", "wren_pj"]]):
    shot("chars", f"close_{i+1}", [0, 4.4, Z - 11], [0, 3.85, Z], row(grp, 0, Z, 4.7, F, 180), fov=30, extent=14)
shot("chars", "hair_3q", [0, 4.6, Z - 13], [0, 4.0, Z], row(["wren", "mom", "felix", "pruitt"], 0, Z, 4.4, F, 130), fov=30, extent=16)
shot("chars", "hair_back", [0, 4.8, Z - 13], [0, 4.1, Z], row(["wren", "mom", "felix", "pruitt"], 0, Z, 4.4, None, 0), fov=30, extent=16)
shot("chars", "shoes", [0, 1.4, Z - 13], [0, 1.0, Z], row(["wren_mud", "felix", "pruitt", "okafor"], 0, Z, 4.7, None, 180), fov=40, extent=16)
shot("chars", "props", [0, 3.6, Z - 20], [0, 3.0, Z], [A("wren_pj", -6, Z, 200, "eyesClosedTalk", prop="sack"), A("okafor", -1.5, Z, 170, "happyArcs", prop="parcel"), A("wren_brace", 3.5, Z, 180, "worried", prop="crutches"), A("felix", 8, Z, 160, "blank", prop="phone")], fov=30, extent=22)

# places (portrait, the video's own format)
P = dict(set_="lindenCourt")
shot("places", "court_wide", [0, 52, -100], [0, 0, 12], focus=[0, 0, 10], extent=90, sp={"packages": "all"}, **P)
door3 = L(3, -4, 0.7, 1.5)
shot("places", "doorstep_parcels", L(3, 1, 5.2, 19), L(3, -4.5, 2.6, 1), [A("wren_mud", *[L(3, -5.5, 0, 6.5)[i] for i in (0, 2)], Lyaw(3, -20), "worried")], extent=30, sp={"packages": "all"}, **P)
shot("places", "moving_day", L(4, -26, 9, 50), L(4, 9, 4, 14), [A("felix", *[L(4, 6, 0, 12)[i] for i in (0, 2)], Lyaw(4, -60), "blank"), A("wren", *[L(4, -3, 0, 17)[i] for i in (0, 2)], Lyaw(4, 120), "bigHappy")], extent=45, sp={"moving": True}, **P)
shot("places", "court_night", L(3, 2, 6, 30), L(3, -2, 4, 0), [A("wren_pj", *[L(3, -2, 0, 9)[i] for i in (0, 2)], Lyaw(3, 0), "eyesClosedTalk", prop="sack")], mode="night", extent=50, sp={"night": True}, **P)
shot("places", "porch_cam", L(3, -1.4, 8.4, 0.5), L(3, -4, 0, 13), [A("wren_pj", *[L(3, -4, 0, 11)[i] for i in (0, 2)], Lyaw(3, 5), "eyesClosedTalk", prop="sack")], mode="cam", fov=95, extent=20, sp={"night": True, "porchCam": True}, **P)
H = dict(set_="modernHome")
shot("places", "kitchen", [3, 6.2, 15], [-7, 4.3, -6], [A("mom", -10, -7.8, 15, "dotSmile"), A("wren", -5.5, 0.6, 200, "bigHappy")], mode="in", focus=[-6, 0, -4], extent=28, sp={"room": "kitchen"}, **H)
shot("places", "living_night", [-12, 6, 14], [10, 3.5, -4], [A("felix", 14, -0.5, -90, "blank", prop="phone"), A("wren", 9, 1.5, 90, "worried")], mode="inNight", focus=[10, 0, -2], extent=26, sp={"room": "kitchen", "night": True}, **H)
shot("places", "bedroom_morning", [7, 5.4, 10], [-3, 2.4, -4], [A("wren", 0.6, -5.5, -60, "worried")], mode="in", focus=[-3, 0, -4], extent=22, sp={"room": "bedroom", "sneakers": "muddy"}, **H)
shot("places", "bedroom_night", [6, 6, 11], [-5, 3, -6], [], mode="inNight", focus=[-4, 0, -5], extent=22, sp={"room": "bedroom", "night": True, "sneakers": "muddy", "crutches": True}, **H)
S = dict(set_="suburb")
shot("places", "park_slide", [-136, 2.6, -12], [-139.5, 1.4, -30], [A("wren_brace", -132.5, -21, 200, "worried", prop="crutches"), A("pruitt", -145, -21, 160, "hollowShock")], extent=40,
     vfx=[{"type": "cat", "pos": [-139.5, 0.12, -30.5], "yaw": -60, "color": "#e08a3a", "stripe": "#b0601e"}], **S)
CROWD = [("townieA", -121, -29, 170), ("ashA", -116.5, -28, 180), ("gran", -112, -29, 190), ("abernathy", -123.5, -25, 165), ("ashB", -118.5, -24, 175), ("townieB", -114, -24.5, 190), ("cardKidA", -109.5, -27, 200)]
shot("places", "park_meeting", [-96, 6.5, -42], [-116, 3.5, -30], [A("pruitt", -115, -38, 10, "angryTalk")] + [A(c, x, z, y, "worried") for c, x, z, y in CROWD] + [A("felix", -106, -32, 250, "blank")], extent=40, **S)
shot("places", "school", [117, 9, 6], [117, 8, -50], [A("felix", 113, -20, 160, "blank"), A("wren", 118, -20, 200, "bigHappy")], extent=80, **S)

json.dump(CAST, open("cast.json", "w"), indent=1)
for f, (w, h) in {"chars": (1600, 900), "places": (900, 1200)}.items():
    json.dump({"shots": {"fps": 30, "width": w, "height": h, "shots": files[f], "cast": CAST}, "captions": []}, open(f + ".json", "w"))
    print(f, len(files[f]), "shots")
