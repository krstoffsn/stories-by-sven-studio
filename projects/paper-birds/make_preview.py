# "Paper Birds" (2026-12-06): cast, character stills (chars.json, landscape) and place stills with the new paperBird effect.
#   python3 make_preview.py  ->  cast.json, chars.json
import json, sys, os, math, random
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util   # load Say It Small's helpers under their own name (every project's file is called make_preview)
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
_spec = importlib.util.spec_from_file_location("ssm_preview", os.path.join(HERE, "../say-it-small/make_preview.py"))
_ssm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_ssm)
os.chdir(_cwd)
C, T, premium, LB = _ssm.C, _ssm.T, _ssm.premium, _ssm.LB

# 2026-12-06 v2 (user: more detail, never black, recognizable silhouettes, outfit and hair variety). Every lead keeps a
# signature colour and hair silhouette across outfits: Juno raspberry + space buns, Otis forest green + ginger curls and
# round glasses, Dex purple + spiky fauxhawk, Pip sunshine yellow.
KID_FACE = lambda eye, brow, st="thin": {"eyeStyle": "round", "eyeColor": eye, "browColor": brow, "browStyle": st}
CAST = {
  # Juno, 11, narrator. A: raspberry windbreaker, yellow backpack, star hair clip. B: light-denim overalls over a raspberry tee
  "juno":  C("#eab894", "spaceBuns", "#5a3a26", T("windbreaker", color="#e0567e", color2="#f8ecd8"),
             {"color": "#6a86c0", "style": "jeans", "shoes": "#f6f4ee", "shoeStyle": "sneaker", "accent": "#e0567e"},
             extras=[("backpack", "#f4c43a", "#d8a024"), ("hairClip", "#f4c43a", "#7ad0e8")], features=["freckles", "rosy"], fc="#b8785a", accent="#f4c43a",
             face=KID_FACE("#7a4a2a", "#5a3a26"), scale=0.8),
  "junoB": C("#eab894", "spaceBuns", "#5a3a26", T("overalls", color="#8aa8dc", inner="#e8607e", button="#f4c43a"),
             {"color": "#8aa8dc", "style": "jeans", "shoes": "#f6f4ee", "shoeStyle": "sneaker", "accent": "#e8607e"},
             extras=[("hairClip", "#f4c43a", "#7ad0e8")], features=["freckles", "rosy"], fc="#b8785a", accent="#f4c43a",
             face=KID_FACE("#7a4a2a", "#5a3a26"), scale=0.8),
  # Otis, 11, never talks. A: an oversized forest-green cardigan. B: an open green flannel over a cream tee. Ginger curls, round glasses
  "otis":  C("#f6d6ba", "curlyTop", "#d8743a", T("cardigan", color="#4a8a5e", inner="#f2e8d2", trim="#3a7048"),
             {"color": "#cdb48e", "style": "chinos", "shoes": "#8a5a3a", "shoeStyle": "boot"},
             extras=[("glasses", "#8a5a3a")], features=["freckles"], fc="#d89068",
             face={"eyeStyle": "sleepy", "eyeColor": "#5a8a4a", "browColor": "#c8642e", "browStyle": "thin"}, scale=0.78),
  "otisB": C("#f6d6ba", "curlyTop", "#d8743a", T("flannel", color="#4a8a5e", color2="#2e5a3c", inner="#f2e8d2"),
             {"color": "#cdb48e", "style": "chinos", "shoes": "#8a5a3a", "shoeStyle": "boot"},
             extras=[("glasses", "#8a5a3a"), ("backpack", "#c8643a", "#a84e2a")], features=["freckles"], fc="#d89068",
             face={"eyeStyle": "sleepy", "eyeColor": "#5a8a4a", "browColor": "#c8642e", "browStyle": "thin"}, scale=0.78),
  # Dex, 12, the bully: tall, spiky fauxhawk, purple number-23 jersey with yellow trim, grey joggers, red high-tops
  "dex":   C("#f0c8a4", "fauxhawk", "#5a3a28", T("jersey", color="#6a4ac0", color2="#f4c832", number=23),
             {"color": "#8a8e98", "style": "joggers", "shoes": "#e0443a", "shoeStyle": "hightop", "accent": "#6a4ac0"},
             extras=[("watch", "#f4c832", "#f4f2ee")], fc="#8a5a3a", face={"eyeStyle": "small", "eyeColor": "#5a3a24", "browColor": "#5a3a28", "browStyle": "thick"}, scale=0.95),
  "dexPip": None,
  # Pip, 7: rain day = yellow hat and raincoat, red boots; dry day = afro puffs with pink bows and a heart tee
  "pip":   C("#f0c8a4", "rainHat", "#f4c430", T("coat", color="#f4c430", trim="#f8f2e0"),
             {"color": "#6a86c0", "style": "jeans", "shoes": "#e0443a", "shoeStyle": "boot"},
             features=["rosy"], fc="#8a5a3a", face=KID_FACE("#5a3a24", "#4a3020"), scale=0.6),
  "pipB":  C("#f0c8a4", "afroPuffs", "#4a3020", T("graphicTee", color="#f4c430", ink="#f07aa0", motif="heart"),
             {"color": "#6a86c0", "style": "jeans", "shoes": "#f07aa0", "shoeStyle": "sneaker"},
             features=["rosy"], fc="#8a5a3a", face=KID_FACE("#5a3a24", "#4a3020"), scale=0.6, accent="#f07aa0"),
  # Mr. Hale: wavy brown hair, beard, butter-yellow check shirt, a knitted vest on cold days
  "hale":  C("#f0c8a4", "wavy", "#7a5236", T("vest", color="#c8a46a", inner="#f2e4b0"),
             {"color": "#7a6450", "style": "slacks", "shoes": "#6a4a30", "shoeStyle": "loafer"},
             extras=[("watch", "#8a6a3a", "#f4f2ee")], features=["beard"], fc="#7a5236",
             face={"eyeStyle": "almond", "eyeColor": "#5a3a24", "browColor": "#7a5236", "browStyle": "thick"}),
  # Principal Grant: silver bob, red glasses, navy blazer and THE tie (lasagna orange)
  "grant": C("#f2d2b8", "silverBob", "#dcdce2", T("blazer", color="#3a4e7e", shirt="#f6f4ee", tie="#e8782e"),
             {"color": "#3a4e7e", "style": "skirt", "shoes": "#5a4a6a", "shoeStyle": "flat", "tights": "#6a6a74"},
             extras=[("glasses", "#c83a3a"), ("earrings", "#e8c050")], features=["lashes"], fc="#8a5a40",
             face={"eyeStyle": "almond", "eyeColor": "#5a3a24", "browColor": "#b0b0b8", "browStyle": "arched"}),
  # Mrs. Ruiz, crossing guard: hi-vis coat, navy brim hat, whistle
  "ruiz":  C("#ecc4a0", "shortCurls", "#5a4030", T("coat", color="#e0e84a", trim="#f6f6f0"),
             {"color": "#4a5a7a", "style": "slacks", "shoes": "#5a4a40", "shoeStyle": "boot"},
             extras=[("brimHat", "#4a5a7a"), ("whistle", "#e8e8e8")], features=["wrinkles"], fc="#6a4a30",
             face={"eyeStyle": "almond", "eyeColor": "#5a3a24", "browColor": "#5a4030", "browStyle": "arched"}),
  # the lunch lady: red bun with a headband, mint top, white apron
  "lunch": C("#f0c8a8", "bun", "#b8442a", T("plain", color="#9ad0b8"),
             {"color": "#6a6a80", "style": "slacks", "shoes": "#f6f6f0", "shoeStyle": "sneaker"},
             extras=[("apron", "#f6f6f0"), ("headband", "#f07a6a")], features=["rosy"], fc="#b06a50",
             face=KID_FACE("#4a6a8a", "#b8442a")),
  # classmates with the new hair and outfits (variety in the class and lunch-yard scenes)
  "mateA": C("#f6dcc4", "boxBraids", "#4a2e22", T("jersey", color="#2a9a8a", color2="#f6f4ee", number=11),
             {"color": "#e8e0cc", "style": "joggers", "shoes": "#2a9a8a", "shoeStyle": "sneaker"}, features=["rosy"], fc="#c88a6a",
             face=KID_FACE("#4a2e22", "#4a2e22"), scale=0.8, accent="#f4c43a"),
  "mateB": C("#f2d0b0", "sideBraid", "#e0b860", T("flannel", color="#d8604a", color2="#8a2e24", inner="#f6f0e0"),
             {"color": "#5a76b0", "style": "jeans", "shoes": "#f6f4ee", "shoeStyle": "sneaker"}, extras=[("bow", "#d8604a")], features=["freckles"], fc="#c88a60",
             face=KID_FACE("#4a7aa8", "#c89a50"), scale=0.78, accent="#d8604a"),
  "mateC": C("#eec09c", "afroPuffs", "#5a3a26", T("overalls", color="#f0a8c0", inner="#f6f4ee"),
             {"color": "#f0a8c0", "style": "jeans", "shoes": "#9ad0e8", "shoeStyle": "sneaker"}, features=["rosy"], fc="#c88a6a",
             face=KID_FACE("#5a3a24", "#5a3a26"), scale=0.76, accent="#9ad0e8"),
  "mateD": C("#e8c0a0", "curlyTop", "#6a4a34", T("vest", color="#f08a3a", inner="#5a8ad8"),
             {"color": "#4a5a7a", "style": "cargo", "shoes": "#f6f4ee", "shoeStyle": "hightop"}, extras=[("bandana", "#f4c43a")], fc="#b07a5a",
             face=KID_FACE("#3a6a3a", "#6a4a34"), scale=0.82),
}
CAST["dexPip"] = json.loads(json.dumps(CAST["dex"])); CAST["dexPip"]["extras"] = [{"kind": "backpack", "color": "#f0a0c8", "color2": "#d878a8"}, {"kind": "watch", "color": "#f4c832", "color2": "#f4f2ee"}]
# Juno in pyjamas (the bedroom at 7 a.m.): lavender star tee, periwinkle pyjama trousers, buns down to a messy morning look
CAST["junoPJ"] = json.loads(json.dumps(CAST["juno"])); CAST["junoPJ"]["outfit"] = {"torso": {"kind": "graphicTee", "color": "#c8b8f0", "ink": "#f8f0e0", "motif": "star"},
    "legs": {"color": "#8a9ad8", "style": "pajama", "shoes": "#f4f0e8", "shoeStyle": "slides"}}; CAST["junoPJ"]["extras"] = []
for k in ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB"]: CAST[k] = json.loads(json.dumps(LB[k]))
for k, sk in {"townieB": "#e8c0a0", "ashA": "#f0d0b4", "ashB": "#ecc6a6", "cardKidA": "#f4d8bc"}.items(): CAST[k]["skin"] = sk   # user 2026-12-06: light skin tones only
CAST["townieB"]["featureColor"] = "#6a4a34"; CAST["townieB"]["hair"]["color"] = "#5a3a26"

def bird(pos, size=1.0, yaw=0, **k):   # a folded paper bird (new effect, src/engine/vfx/index.ts)
    return {"type": "paperBird", "pos": pos, "size": size, "yaw": yaw, **k}

if __name__ == "__main__":
    def A0(c, x, z, yaw=180, face="neutralTalk", y=None, clips=None):
        a = {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}
        if y is not None: a["y"] = y
        if clips: a["clips"] = clips
        return a
    def still(label, set_, sp, mood, pos, tgt, actors, fov=30, extent=26, vfx=None, crowds=None, lk="DAY_SUN", base=None):
        s = {"id": label, "frames": 1, "set": set_, "setParams": sp, "look": lk, "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
             "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": premium(pos, tgt, mood, base), "motionBlur": "off"}
        if vfx: s["vfx"] = vfx
        if crowds: s["crowds"] = crowds
        return s
    def box(x, y, z, w, h, d, color, rotY=0, glow=None):
        it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY}
        if glow: it["glow"] = glow
        return it
    def bench(x, z, rotY=0, c="#8a5a34"):
        return [box(x, 1.2, z, 5, 0.3, 1.4, c, rotY), box(x, 2.0, z - 0.6, 5, 1.0, 0.2, c, rotY), box(x - 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40", rotY), box(x + 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40", rotY)]
    X, Z = 118, -26   # the school lawn
    KEEP = [[X - 14, -40, 3.6], [X + 14, -40, 3.6]]
    kids = lambda area, n, facing, mood="calm", walk=0.0, seed=1: {"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": KEEP}
    lawn = bench(X - 14, -40) + bench(X + 14, -40)
    school_kids = [kids([X - 22, -46, X + 22, -41], 14, 0, seed=4)]
    F = {"juno": "neutralTalk", "otis": "blank", "dex": "smug", "pip": "bigHappy", "hale": "dotSmile", "grant": "deadpan", "ruiz": "happyArcs", "lunch": "dotSmile"}
    kidsL = ["pip", "juno", "otis", "dex"]; adults = ["hale", "grant", "ruiz", "lunch"]
    F.update({"dexPip": "smug", "junoB": "bigHappy", "otisB": "dotSmile", "pipB": "laugh", "mateA": "bigHappy", "mateB": "smug", "mateC": "dotSmile", "mateD": "neutralTalk"})
    shots = [
        # 0. the kids, full body, by the school doors
        still("kids_lineup", "suburb", {}, "day", [X, 3.6, Z + 24], [X, 2.8, Z], [A0(c, X + x, Z, -x * 1.5, F[c]) for c, x in zip(kidsL, [-6.0, -2.4, 1.2, 5.0])],
              fov=30, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
        # 1. the grown-ups, full body
        still("adults_lineup", "suburb", {}, "day", [X, 4.4, Z + 26], [X, 3.6, Z], [A0(c, X + x, Z, -x * 1.2, F[c]) for c, x in zip(adults, [-6.3, -2.1, 2.1, 6.3])],
              fov=30, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
        # 2. close-ups: Juno, Otis, Dex with Pip's backpack
        still("juno_close", "suburb", {}, "close", [X - 1.0, 3.4, Z + 8], [X, 2.9, Z - 1], [A0("juno", X, Z, 15, "neutralTalk")], fov=34, extent=14, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
        still("otis_close", "suburb", {}, "close", [X + 1.0, 3.3, Z + 8], [X, 2.8, Z - 1], [A0("otis", X, Z, -15, "worried")], fov=34, extent=14, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
        still("dex_pip", "suburb", {}, "close", [X + 3.0, 3.8, Z + 10], [X, 2.9, Z], [A0("dexPip", X + 1.0, Z, -20, "dotSmile"), A0("pip", X - 1.4, Z + 0.4, 20, "bigHappy")],
              fov=36, extent=14, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
    ]
    shots.append(still("variants", "suburb", {}, "day", [X, 3.6, Z + 24], [X, 2.8, Z], [A0(c, X + x, Z, -x * 1.5, F[c]) for c, x in zip(["pipB", "junoB", "otisB", "dexPip"], [-6.0, -2.4, 1.2, 5.0])],
              fov=30, vfx=[{"type": "props", "items": lawn}], crowds=school_kids))
    shots.append(still("classmates", "suburb", {}, "day", [X, 3.6, Z + 24], [X, 2.8, Z], [A0(c, X + x, Z, -x * 1.5, F[c]) for c, x in zip(["mateA", "mateB", "mateC", "mateD"], [-5.4, -1.8, 1.8, 5.4])],
              fov=30, vfx=[{"type": "props", "items": lawn}], crowds=school_kids))
    shots.append(still("hair_backs", "suburb", {}, "day", [X, 4.0, Z - 14], [X, 3.0, Z], [A0(c, X + x, Z, x * 4, "neutralTalk") for c, x in zip(["mateA", "mateB", "mateC", "juno", "otis", "dex"], [-7.5, -4.5, -1.5, 1.5, 4.5, 7.5])],
              fov=32, vfx=[{"type": "props", "items": lawn}]))
    # 5. Juno's bedroom at 7 a.m.: a bird folded on the pillow, talking; a second flying in through the window
    BED = {"room": "bedroom", "sneakers": "none", "theme": {"duvet": "#6a7ed0", "print": "#f4ecdc", "pillow": "#f08a7a", "rug": ["#f08a7a", "#f4efe6"], "poster": "sun", "lights": False}}
    shots.append(still("bedroom_bird", "modernHome", BED, "close", [-1.5, 5.2, 9], [-6, 2.8, -7], [A0("junoPJ", -1.8, -6.2, -70, "hollowShock")], fov=44, extent=20, base="in",
                       vfx=[bird([-5.0, 3.45, -9.4], 2.2, yaw=60, say=[[0, 99]]), bird([1.5, 6.5, -10.0], 1.3, path=[{"f": 0, "pos": [1.5, 6.5, -10.0]}, {"f": 30, "pos": [-2, 5, -8]}])]))
    # 6. the bird itself, macro on the pillow (model check)
    shots.append(still("bird_macro", "modernHome", BED, "close", [-2.6, 4.6, -5.6], [-5.0, 3.4, -9.4], [], fov=36, extent=8, base="in",
                       vfx=[bird([-5.0, 3.45, -9.4], 2.2, yaw=40)]))
    shots[-1]["lookOverrides"]["post"]["ao"] = {"radius": 0.4, "intensity": 0.9}   # macro scale: a 1.8 AO radius draws a dark halo round the bird
    # 7. seven a.m. over the street: a flock crossing the roofs, kids on the sidewalk looking up
    shots.append(still("town_flock", "suburb", {}, "day", [40, 2.2, 6], [70, 14, -8], [A0("juno", 47, 2.0, -110, "bigHappy"), A0("otis", 50, 3.5, -120, "blank")], fov=56, extent=40,
                       vfx=[bird(None, 3.2, count=70, area=[10, 9, -50, 150, 30, 30], vel=[0.35, 0, -0.1])]))
    mt = still("motion", "suburb", {}, "close", [X + 1.5, 3.8, Z + 11], [X, 3.0, Z], [dict(A0("juno", X - 1.4, Z, 15, "neutralTalk"), blink=True, talk=[[f, f + 7] for f in range(4, 90, 9)], faces=[{"f": 0, "v": "neutralTalk"}, {"f": 30, "v": "bigHappy"}, {"f": 64, "v": "hollowShock"}], clips=[{"clip": "pointUp", "at": 60}]),
         dict(A0("dex", X + 2.2, Z - 0.5, -20, "smug"), blink=True)], fov=36, extent=14, vfx=[{"type": "props", "items": lawn}])
    mt["frames"] = 90
    json.dump({"shots": {"fps": 30, "width": 540, "height": 960, "shots": [mt], "cast": CAST}, "captions": []}, open("motion.json", "w"))
    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": shots, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)
    print(len(shots), "stills:", ", ".join(s["id"] for s in shots))
