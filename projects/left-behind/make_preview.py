# "Left Behind" (2026-12-04): cast, geometry helpers, looks, a cast lineup still (chars.json) and the 10-second preview (preview.json).
#   python3 make_preview.py  ->  cast.json, chars.json, preview.json
# Own copies of the Linden Court helpers (importing the Everything Comes Back generator would rewrite that project's cast.json).
import json, math

BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_POST = {"toneMapping": "none", "exposure": 0.96, "bloom": {"strength": 0.38, "radius": 0.7, "threshold": 0.86}, "ao": {"radius": 1.4, "intensity": 1.15}, "grade": {"saturation": 1.12, "contrast": 1.08, "lift": [0.01, 0.01, 0.03], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}}
NIGHT_POST = {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.45, "radius": 0.8, "threshold": 0.85}, "ao": {"radius": 1.6, "intensity": 1.0}, "grade": {"saturation": 1.1, "contrast": 1.08, "lift": [0.01, 0.02, 0.05], "gain": [1.04, 0.99, 1.05], "gamma": 1, "vignette": 0}}
NIGHT_SKY = {"top": "#0c1430", "horizon": "#2a3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.06, "cloudLight": "#5a6a9a", "cloudDark": "#1a2040", "cloudCover": 0.25, "cloudScale": 1.3, "cloudSeed": 5}
# autumn afternoon: warmer, lower sun (the story runs late summer -> autumn)
AUTUMN_SKY = {"top": "#5a8ad4", "horizon": "#e8d2b4", "gradientHeight": 0.5, "haze": "#f0e2cc", "hazeHeight": 0.07, "cloudLight": "#fff6ea", "cloudDark": "#c0b0a8", "cloudCover": 0.4, "cloudScale": 1.3, "cloudSeed": 9}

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
def V(base, **over):
    d = json.loads(json.dumps(CAST[base]))
    for k, v in over.items():
        if k == "legs": d["outfit"]["legs"].update(v)
        elif k == "torso": d["outfit"]["torso"] = v
        elif k == "sleeves": d["outfit"]["sleeves"] = v
        elif k == "addExtras": d["extras"] = d.get("extras", []) + [dict(kind=e[0], **({"color": e[1]} if len(e) > 1 else {}), **({"color2": e[2]} if len(e) > 2 else {})) for e in v]
        elif k == "dropExtras": d["extras"] = [e for e in d.get("extras", []) if e["kind"] not in v]
        else: d[k] = v
    return d

AVA_FACE = {"eyeStyle": "round", "eyeColor": "#3a2418", "browColor": "#2a1a14", "browStyle": "thick"}
CAST = {
  # Ava, 11: long straight dark hair with heavy bangs and a coral clip, mustard zip jacket, denim, red sneakers, blue backpack
  "ava":   C("#e2ad84", "longBangs", "#2a1a14", T("zipJacket", color="#f0b838", inner="#f6f2e8", trim="#d89a20"),
             {"color": "#4a6a9a", "style": "jeans", "shoes": "#e05a50", "shoeStyle": "sneaker", "sole": "#f6f6f2"},
             extras=[("backpack", "#3a7ac0", "#f0b838")], features=["rosy"], fc="#d88a7a", face=AVA_FACE, scale=0.82, accent="#ff7a6a"),
  # Jonah, 11: tight dark curls, round glasses, green varsity jacket, charcoal joggers, white high-tops
  "jonah": C("#8a5a3c", "shortCurls", "#18120e", T("varsity", color="#2e7a52", strip="#f4f0e4", trim="#f0b838"),
             {"color": "#34343e", "style": "joggers", "shoes": "#f6f6f2", "shoeStyle": "hightop", "accent": "#2e7a52"},
             extras=[("glasses", "#2a2a30")], face={"eyeStyle": "round", "eyeColor": "#2a1a10", "browColor": "#18120e", "browStyle": "thick"}, scale=0.85),
  # Mom (a copy): dark hair in a high bun, terracotta cardigan, striped apron, always cooking
  "mom":   C("#e2ad84", "highBun", "#2a1a14", T("cardigan", color="#c8654e", inner="#f4ece0", trim="#a84e3a"),
             {"color": "#4a4a5a", "style": "slacks", "shoes": "#6a4a34", "shoeStyle": "flat"},
             extras=[("apron", "#f2efe6", "#8ab0c8"), ("earrings", "#f0c040")], features=["lashes"], fc="#a87a70",
             face={"eyeStyle": "almond", "eyeColor": "#3a2418", "browColor": "#2a1a14", "browStyle": "arched"}),
  # Dad (a copy): short dark crop, stubble, chambray check shirt, khakis, watch
  "dad":   C("#e2ad84", "shortCrop", "#2a1a14", T("buttonShirt", color="#7a9ac0", check="#5a7aa0", collar="#9ab4d4"),
             {"color": "#c8b490", "style": "chinos", "shoes": "#4a3a2e", "shoeStyle": "loafer"},
             extras=[("watch", "#2a2a2e", "#d8d8d8")], features=["stubble"], fc="#3a2a20",
             face={"eyeStyle": "small", "eyeColor": "#3a2418", "browColor": "#2a1a14", "browStyle": "thick"}),
  # Mrs. Chen's copy: silver bun, straw garden hat, sage cardigan, glasses
  "chen":  C("#eccaa6", "highBun", "#bcbcc2", T("cardigan", color="#8ab07a", inner="#f6f2ea", trim="#6a905a"),
             {"color": "#6a6a74", "style": "slacks", "shoes": "#3a3a40", "shoeStyle": "flat"},
             extras=[("brimHat", "#e8d6a0", "#8ab07a"), ("glasses", "#8a5a3a")], features=["wrinkles", "rosy"],
             face={"eyeStyle": "small", "eyeColor": "#2a1a14", "browColor": "#9a9aa0", "browStyle": "thin"}),
}
# the real Ava who moved away: same face and hair, different clothes (lavender tee, grey cargos, white shoes, no backpack)
CAST["ava_real"] = V("ava", torso=T("graphicTee", color="#b8a8e8", ink="#f6f2e8", motif="heart"), sleeves={"color": "#b8a8e8", "length": 0.45},
                     legs={"color": "#7a7a84", "style": "cargo", "shoes": "#f6f6f2", "shoeStyle": "hightop", "accent": "#b8a8e8"}, dropExtras=["backpack"])
# story extras added after the preview (2026-12-04): the lunch lady and Jonah's mom
CAST["lunchLady"] = C("#f0c8a8", "shortCurls", "#c8c4c0", T("plain", color="#f4f2ee"), {"color": "#3a4a6a", "style": "slacks", "shoes": "#f2f2ee", "shoeStyle": "sneaker"},
                      sleeves={"color": "#f4f2ee", "length": 0.4}, extras=[("apron", "#4a8ac0", "#f4f2ee"), ("glasses", "#c83a6a")], features=["wrinkles", "rosy"],
                      face={"eyeStyle": "small", "eyeColor": "#3a5a8a", "browColor": "#a8a4a0", "browStyle": "arched"})
CAST["jonahMom"] = C("#8a5a3c", "puffCurls", "#1a1412", T("cardigan", color="#e0b04a", inner="#f6f0e4", trim="#c8902a"), {"color": "#4a3a5a", "style": "slacks", "shoes": "#2a2a2e", "shoeStyle": "flat"},
                     extras=[("earrings", "#f0c040")], features=["lashes"], fc="#5a3a2a", face={"eyeStyle": "almond", "eyeColor": "#2a1a10", "browColor": "#1a1412", "browStyle": "arched"}, accent="#e0503a")
OLD = json.load(open("../suburb-design/cast.json"))
for k in ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB", "gran", "abernathy"]: CAST[k] = OLD[k]

# ---- Linden Court geometry (mirrors src/engine/sets/lindenCourt.ts). House 0 Jonah, house 1 Ava, house 5 Mrs. Chen.
ANG = [-135, -80, -25, 30, 85, 140]; RAD = 46
TOWN_LINE = -150
def L(i, lx, ly, lz):
    a = math.radians(ANG[i]); return [round(RAD * math.sin(a) - lx * math.cos(a) - lz * math.sin(a), 2), ly, round(RAD * math.cos(a) + lx * math.sin(a) - lz * math.cos(a), 2)]
def Lyaw(i, local_yaw=0): return ANG[i] + 180 + local_yaw
def xz(p): return [p[0], p[2]]
def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)

def key_from(pos, tgt):
    dx, dz = pos[0] - tgt[0], pos[2] - tgt[2]; n = math.hypot(dx, dz) or 1
    return [round(dx / n * 0.62 + 0.25, 3), 0.45, round(dz / n * 0.62, 3)]
def look(pos, tgt, mode="day"):
    if mode == "night":  # brighter than Everything Comes Back (lesson: night parcel drops were too dark)
        return {"post": NIGHT_POST, "sky": NIGHT_SKY, "fog": {"color": "#1a2448", "density": 0.004},
                "lights": {"hemi": {"sky": "#5a6aa6", "ground": "#24223a", "intensity": 1.5}, "key": {"color": "#c0d0ff", "intensity": 1.9, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "in":
        return {"post": DAY_POST, "lights": {"hemi": {"sky": "#f2ebe0", "ground": "#9a8a78", "intensity": 1.45}, "key": {"color": "#ffeccc", "intensity": 2.4, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "inNight":
        return {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#5a6a9a", "ground": "#2a2230", "intensity": 1.2}, "key": {"color": "#ffd0a0", "intensity": 1.7, "from": key_from(pos, tgt), "shadow": True}}}
    if mode == "autumn":
        return {"sky": AUTUMN_SKY, "fog": {"color": "#e8dccc", "density": 0.0026}, "post": DAY_POST,
                "lights": {"hemi": {"sky": "#e0dcf0", "ground": "#a08060", "intensity": 0.95}, "key": {"color": "#ffd29a", "intensity": 3.2, "from": key_from(pos, tgt), "shadow": True}}}
    return {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0022}, "post": DAY_POST,
            "lights": {"hemi": {"sky": "#cfdcff", "ground": "#a08a74", "intensity": 0.9}, "key": {"color": "#ffe2b8", "intensity": 3.3, "from": key_from(pos, tgt), "shadow": True}}}

if __name__ == "__main__":
    # ---------------- cast lineup still (landscape)
    def A0(c, x, z, yaw=180, face="neutralTalk"): return {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}
    Z = -16; F = {"ava": "bigHappy", "jonah": "laugh", "mom": "dotSmile", "dad": "happyArcs", "chen": "dotSmile", "ava_real": "smug"}
    ids = ["dad", "mom", "ava", "jonah", "ava_real", "chen"]; x0 = -(len(ids) - 1) * 4.5 / 2
    def still(label, pos, tgt, actors, fov=30, extent=26):
        return {"id": label, "frames": 1, "set": "lindenCourt", "setParams": {}, "look": "DAY_SUN", "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
                "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": look(pos, tgt), "motionBlur": "off"}
    chars = [still("lineup", [0, 3.4, Z - 28], [0, 2.9, Z], [A0(c, x0 + i * 4.5, Z, 180, F[c]) for i, c in enumerate(ids)]),
             still("close", [0, 4.0, Z - 12], [0, 3.5, Z], [A0(c, -5 + i * 3.4, Z, 180 + (i - 1.5) * 12, F[c]) for i, c in enumerate(["ava", "jonah", "ava_real", "mom"])], extent=14),
             still("hair_3q", [0, 4.2, Z - 12], [0, 3.6, Z], [A0(c, -3.8 + i * 3.8, Z, yw, "neutralTalk") for i, (c, yw) in enumerate([("ava", 130), ("ava", 0), ("jonah", 230)])], extent=14)]
    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": chars, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)

    # ---------------- 10-second preview (portrait, 300 frames, placeholder captions, no audio)
    shots = []
    def act(c, pos, yaw, faces, path=None, walk=False, prop=None, y=None, clips=(), talk=None, campos=None):
        if isinstance(yaw, tuple): yaw = round(yaw_to(pos, xz(campos)) + yaw[1], 1)  # ("cam", turn): face the camera, then turn
        a = {"character": c, "pos": pos, "yaw": yaw, "faces": [{"f": f, "v": v} for f, v in faces]}
        cl = ([{"clip": "walk", "at": -1000}] if walk else []) + [{"clip": k, "at": f} for k, f in clips]
        if cl: a["clips"] = cl
        if path: a["path"] = path
        if prop: a["prop"] = prop
        if y is not None: a["y"] = y
        if talk: a["talk"] = talk
        return a
    def shot(label, frames, sp, mode, keys, actors, fov=47, extent=30, vfx=None, focus=None):
        t = keys[0][2]
        s = {"id": f"{len(shots):02d}_{label}", "frames": frames, "set": "lindenCourt", "setParams": sp, "look": "DAY_SUN", "actors": actors,
             "camera": {"fov": fov, "keys": [{"f": f, "pos": p, "target": tg, "ease": "easeInOutSine"} for f, p, tg in keys]},
             "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent}, "lookOverrides": look(keys[0][1], t, mode), "motionBlur": "auto"}
        if vfx: s["vfx"] = vfx
        shots.append(s)
    BASE = {"leafCar": 1, "townLine": TOWN_LINE}

    # 1. Mrs. Chen's copy waves from her porch (house 5); strong push in
    c1p, c1t = L(5, -1.5, 5.2, 16), L(5, -4, 4.4, 1.5)
    chen = L(5, -4, 0, 1.6)
    shot("chen_wave", 45, BASE, "day", [(0, c1p, c1t), (45, L(5, -2.8, 4.9, 9.5), c1t)],
         [act("chen", xz(chen), ("cam", 0), [(0, "dotSmile"), (24, "happyArcs")], y=0.7, clips=[("wave", 10)], campos=c1p)], extent=24)
    # 2. Ava on her drive (house 1), Dad's leaf-covered car behind her; push + drift
    ava2 = L(1, 10.5, 0, 12.5); c2p = L(1, 6.5, 4.4, 21.5)
    shot("ava_intro", 45, BASE, "autumn", [(0, c2p, L(1, 13, 3.1, 9)), (45, L(1, 8.2, 4.1, 18.5), L(1, 12.5, 3.1, 9.5))],
         [act("ava", xz(ava2), ("cam", 25), [(0, "bigHappy"), (26, "dotSmile")], talk=[[2, 30]], campos=c2p)], extent=26)
    # 3. the town line: neighbours watch from behind; Jonah steps over the line, turns, grins
    j0, j1, j2 = [-1.5, TOWN_LINE + 3.5], [-1.5, TOWN_LINE - 3.2], [-1.5, TOWN_LINE - 3.4]
    crowd = [("townieA", -8.5, -140.5), ("gran", -10.5, -138.5), ("ashA", 2.5, -141), ("abernathy", 4.5, -139.5), ("cardKidA", 3.5, -142.8), ("townieB", -6.5, -137.5)]
    c3p = [-2.0, 11, -108]
    shot("town_line", 60, BASE, "autumn", [(0, c3p, [-7.2, 2.6, -151]), (60, [-2.4, 9.5, -115], [-6.8, 2.8, -151])],
         [act("jonah", j0, 180, [(0, "nervous"), (40, "laugh")], path=[{"f": 0, "pos": j0}, {"f": 34, "pos": j1}, {"f": 44, "pos": j2, "yaw": 20}], walk=True),
          act("ava", [-4.2, TOWN_LINE + 4.5], 175, [(0, "worried"), (42, "bigHappy")])]
         + [act(c, [x, z], yaw_to([x, z], j1) , [(0, "worried"), (44, "bigHappy")], clips=[("cheerLoop", 46)] if c in ("ashA", "cardKidA") else ()) for c, x, z in crowd], fov=44, extent=40)
    # 4. Ava steps forward and hits nothing: seen from the far side, through the wall; hands up against it
    a0, a1 = [0.2, TOWN_LINE + 4.0], [0.2, TOWN_LINE + 0.75]
    c4p = [1.6, 3.5, TOWN_LINE - 9.5]
    shot("ava_hits", 60, BASE, "autumn", [(0, c4p, [0.1, 3.1, TOWN_LINE + 1]), (60, [1.2, 3.5, TOWN_LINE - 8.4], [0.1, 3.2, TOWN_LINE + 1])],
         [act("ava", a0, 180, [(0, "dotSmile"), (16, "hollowShock")], path=[{"f": 0, "pos": a0}, {"f": 15, "pos": a1}], walk=True, clips=[("reachForward", 28)]),
          act("jonah", [-3.6, TOWN_LINE - 3.4], 30, [(0, "bigHappy"), (18, "worried")])],
         fov=40, extent=18, vfx=[{"type": "barrier", "pos": [0, 6, TOWN_LINE], "width": 24, "height": 12, "yaw": 0,
                                  "hits": [{"f": 15, "x": -0.1, "y": -2.4}, {"f": 30, "x": 0.5, "y": -3.0}, {"f": 42, "x": -0.6, "y": -1.6}]}])
    # 5. a moving truck at Ava's house; a girl climbs out with a box - she has Ava's face
    MV = {**BASE, "moving": True, "movingAt": 1, "leafCar": None}
    MV = {k: v for k, v in MV.items() if v is not None}
    r0, r1 = L(1, 12.6, 0, 9.0), L(1, 9.6, 0, 5.2); c5p = L(1, 4.0, 4.0, 1.0)
    shot("her_face", 45, MV, "autumn", [(0, c5p, L(1, 11.5, 3.0, 8)), (45, L(1, 5.6, 3.8, 2.2), L(1, 10.0, 3.0, 6))],
         [act("ava_real", xz(r0), yaw_to(xz(r0), xz(r1)), [(0, "dotSmile"), (30, "smug")], path=[{"f": 0, "pos": xz(r0)}, {"f": 38, "pos": xz(r1), "yaw": yaw_to(xz(r1), xz(c5p))}], walk=True, prop="parcel")], fov=42, extent=26)
    # 6. Ava on her porch: the shock, fast push in
    ava6 = L(1, -4, 0, 1.6); c6p = L(1, -1.0, 4.4, 10.5)
    shot("ava_porch", 45, MV, "autumn", [(0, c6p, L(1, -4, 3.9, 1.6)), (45, L(1, -2.6, 4.2, 7.4), L(1, -4, 4.0, 1.6))],
         [act("ava", xz(ava6), ("cam", 30), [(0, "worried"), (10, "hollowShock")], y=0.7, campos=c6p)], fov=40, extent=18)

    starts = [0]; [starts.append(starts[-1] + s["frames"]) for s in shots]
    lines = ["Her copy still waves from the porch.", "I'm Ava. I live on Linden Court.", "Jonah steps over the line.", "And my nose hits something hard.", "The girl climbing out of it", "has my face."]
    caps = []
    for st, s, line in zip(starts, shots, lines):
        words = line.split(); step = (s["frames"] - 6) / len(words)
        caps += [{"w": wd, "f": round(st + 3 + i * step)} for i, wd in enumerate(words)]
    json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": shots, "cast": CAST}, "captions": caps}, open("preview.json", "w"))
    print(len(shots), "shots,", starts[-1], "frames")
