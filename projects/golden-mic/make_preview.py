# "Golden Mic" (2026-12-08): cast, character stills and place/prop stills.
#   cd projects/golden-mic && python3 make_preview.py  ->  cast.json, chars.json
# New this video (engine): held props microphone / card / bigCard / micCard / iceCreams / banana (+ propText, propGlow),
# vfx sign / goldMic / lawRing, clips micUp / cardUp / bigCardUp / clapLoop.
import json, os, sys, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind")); sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_spec = importlib.util.spec_from_file_location("ssm_preview", os.path.join(HERE, "../say-it-small/make_preview.py"))
_ssm = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(_ssm)
os.chdir(_cwd)
C, T, premium, LB = _ssm.C, _ssm.T, _ssm.premium, _ssm.LB

KID_FACE = lambda eye, brow, st="thin": {"eyeStyle": "round", "eyeColor": eye, "browColor": brow, "browStyle": st}
# Signature colours (no two alike under warm night light; no purple = Sven, no red-jacket/white-sleeves = the target hero):
# Ezra teal + curtains + mustard scarf; Brock royal blue + gold sleeves + big quiff; Ruby cherry + high bun;
# Tilly lime + pigtails; Mr. Okafor the painter: forest plaid, tan apron, beard.
CAST = {
  # Ezra, 11, narrator, the quiet kid: teal zip jacket over a mustard tee, mustard scarf, sandy-brown curtains, jeans
  "ezra":  C("#f2cfae", "curtains", "#8a5a36", T("zipJacket", color="#2a9a9a", inner="#f0c04a", trim="#1f7a7a"),
             {"color": "#5a76b0", "style": "jeans", "shoes": "#f6f4ee", "shoeStyle": "sneaker", "accent": "#2a9a9a"},
             extras=[("scarf", "#e8b030")], features=["freckles", "rosy"], fc="#c08a66",
             face=KID_FACE("#5a7a3a", "#7a5232"), scale=0.8),
  # Brock, 12, the loudest kid: royal-blue varsity jacket with gold sleeves, cream tee, giant dark-blond quiff, gold watch
  "brock": C("#f0c8a4", "quiff", "#c89a50", T("varsity", color="#2a5ad8", strip="#f6f2e8", trim="#f4c43a"),
             {"color": "#8a8e98", "style": "joggers", "shoes": "#f08a2a", "shoeStyle": "hightop", "accent": "#2a5ad8"},
             sleeves={"color": "#f4c43a", "cuff": "#2a5ad8"}, extras=[("watch", "#f4c43a", "#f4f2ee")], fc="#9a6a40",
             face={"eyeStyle": "small", "eyeColor": "#4a6a9a", "browColor": "#a87a3a", "browStyle": "thick"}, scale=0.96),
  # Ruby, 11, Ezra's best friend: cherry cardigan over a cream tee, auburn high bun, gold hair clip, denim
  "ruby":  C("#f6dcc4", "highBun", "#a8482a", T("cardigan", color="#d83a4a", inner="#f6ecd8", trim="#b02a3a"),
             {"color": "#6a86c0", "style": "jeans", "shoes": "#d83a4a", "shoeStyle": "sneaker"},
             extras=[("hairClip", "#f4c43a", "#f4c43a")], features=["freckles", "rosy"], fc="#c07a5a",
             face=KID_FACE("#4a6a3a", "#9a4a2a"), scale=0.78),
  # Tilly, 9, last year's winner: lime hoodie, blond pigtails, pink bow
  "tilly": C("#f6dcc4", "pigtails", "#e8c060", T("hoodie", color="#8ac83a", trim="#6aa82a"),
             {"color": "#f0a8c0", "style": "jeans", "shoes": "#f6f4ee", "shoeStyle": "sneaker"},
             extras=[("bow", "#f07aa0")], features=["rosy"], fc="#c88a6a", face=KID_FACE("#4a7aa8", "#c89a50"), scale=0.66),
  # Mr. Okafor, the painter: forest-green plaid, tan apron, short brown curls, beard
  "okafor": C("#ecc4a0", "shortCurls", "#6a4a30", T("plaid", color="#3a7a4a", color2="#24502e"),
             {"color": "#7a6a5a", "style": "slacks", "shoes": "#6a4a30", "shoeStyle": "boot"},
             extras=[("apron", "#c8a070")], features=["beard"], fc="#6a4a30",
             face={"eyeStyle": "almond", "eyeColor": "#5a3a24", "browColor": "#6a4a30", "browStyle": "thick"}),
}
CAST["ezraPJ"] = json.loads(json.dumps(CAST["ezra"])); CAST["ezraPJ"]["outfit"] = {"torso": {"kind": "graphicTee", "color": "#7ab8c8", "ink": "#f6f0e0", "motif": "star"},
    "legs": {"color": "#4a6a8a", "style": "pajama", "shoes": "#f4f0e8", "shoeStyle": "slides"}}; CAST["ezraPJ"]["extras"] = []
for k in ["townieA", "townieB", "cardKidA", "cardKidB"]: CAST[k] = json.loads(json.dumps(LB[k]))
for k, sk in {"townieB": "#e8c0a0", "cardKidA": "#f4d8bc"}.items(): CAST[k]["skin"] = sk   # light skin tones only (user, 2026-12-06)
CAST["townieB"]["featureColor"] = "#6a4a34"; CAST["townieB"]["hair"]["color"] = "#5a3a26"

# ---- shared pieces (make_story.py imports these)
def box(x, y, z, w, h, d, color, rotY=0, glow=None, rotX=0, rotZ=0):
    it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY, "rotX": rotX, "rotZ": rotZ}
    if glow: it["glow"] = glow
    return it
def cyl(x, y, z, r, h, color, glow=None):
    it = {"shape": "cyl", "pos": [x, y, z], "size": [r, h], "color": color}
    if glow: it["glow"] = glow
    return it
def sign(pos, lines, size=(4, 2), yaw=0, **k): return {"type": "sign", "pos": list(pos), "lines": list(lines), "size": list(size), "yaw": yaw, **k}
def mic(pos=None, size=1.0, **k): return {"type": "goldMic", "pos": pos, "size": size, **k}
def ring(pos, start=0, radius=60, **k): return {"type": "lawRing", "pos": list(pos), "start": start, "radius": radius, **k}

PAV = [-115, -45]          # the park pavilion = the Shout-Off stage (posts at x +-8, z +-6; roof underside y 8.9)
STAGE_Y = 2.8              # stage top (the pavilion's picnic tables are hidden inside the platform)
def stage(night=False):
    x, z = PAV
    items = [box(x, 1.4, z, 15.4, 2.8, 11.4, "#8a6440"), box(x, 2.82, z + 5.5, 15.4, 0.08, 0.5, "#f4c43a"),
             box(x, 0.45, z + 6.4, 5, 0.9, 1.2, "#7a5434"), box(x, 1.35, z + 6.0, 5, 0.9, 1.0, "#7a5434")]   # gold edge, two steps
    items += [box(x + sx * 7.7, 6.0, z + 6.05, 0.7, 6.2, 0.7, "#f4c43a") for sx in (-1, 1)]   # gold wraps on the front posts
    if night: items += [box(x - 7.5 + i * 1.5, 8.55, z + 6.3, 0.35, 0.35, 0.35, ["#ffd25a", "#ff8a5a", "#8ad8ff"][i % 3], glow=2.2) for i in range(11)]   # string lights
    # dressing (v3 environment pass): a curtain backdrop fills every close-up of the stage, speakers at the back corners,
    # bunting or lights, flower beds, lamp posts, balloons, a lemonade stand, benches and a hedge line outside the crowd area
    g = 1.3 if night else None
    items += [box(x - 7.2 + i * 0.9, 5.85, z - 5.55 + (i % 2) * 0.12, 0.9, 6.1, 0.25, "#2a3e8e" if i % 2 else "#1f2f70") for i in range(17)]
    items += [box(x, 8.55, z - 5.2, 15.4, 0.7, 0.3, "#f4c43a"), box(x, 3.0, z - 5.2, 15.4, 0.25, 0.3, "#f4c43a")]
    items += [box(x + dx, y, z - 5.15, 0.5, 0.5, 0.06, "#f4c43a", glow=g, rotZ=45) for dx, y in ((-5.4, 7.2), (-2.6, 5.6), (0, 7.4), (2.8, 5.8), (5.6, 7.0), (-4.2, 4.2), (4.4, 4.4))]
    for sx in (-1, 1):
        items += [box(x + sx * 6.5, 4.0, z - 4.3, 1.5, 2.4, 1.1, "#1c1c22"), box(x + sx * 6.5, 4.6, z - 3.74, 0.8, 0.8, 0.05, "#4a4a52", rotZ=45),
                  box(x + sx * 6.5, 3.4, z - 3.74, 0.5, 0.5, 0.05, "#4a4a52", rotZ=45)]                           # speakers
        items += [box(x + sx * 5.0, 0.35, z + 6.6, 4.0, 0.7, 1.0, "#6a4a2e")] + \
                 [box(x + sx * 5.0 - 1.6 + j * 0.53, 0.85, z + 6.6 + (j % 2) * 0.2 - 0.1, 0.3, 0.3, 0.3, ["#ff6a8a", "#ffd23a", "#c86aff", "#ff8a3a"][j % 4]) for j in range(7)]   # flower beds
        items += [cyl(x + sx * 7.9 + dx, 9.6 + dy, z + 6.5, 0.42, 0.62, c) for dx, dy, c in ((-0.3, 0.2, "#e83a4a"), (0.35, 0, "#3a8ae8"), (0, 0.65, "#f4c43a"))]   # balloons
    if not night: items += [box(x - 7.2 + i * 0.72, 8.5, z + 6.15, 0.36, 0.36, 0.05, ["#e83a4a", "#f4c43a", "#3a8ae8", "#3ac06a"][i % 4], rotZ=45) for i in range(21)]   # bunting
    for lx, lz in ((x - 12, z + 8.5), (x + 13.0, z + 2.5)):
        items += [cyl(lx, 2.8, lz, 0.14, 5.6, "#2a2a30"), box(lx, 5.85, lz, 0.6, 0.6, 0.6, "#fff0c8" if night else "#e8e4d8", glow=2.5 if night else None)]   # lamp posts
    items += [box(x - 19, 0.8, z + 5, 3.2, 1.6, 1.4, "#f8f2e0"), box(x - 19, 1.62, z + 5, 3.4, 0.08, 1.6, "#f4c43a"),
              box(x - 19, 3.3, z + 5, 3.6, 0.15, 1.8, "#e8503a"), box(x - 20.6, 2.4, z + 5.6, 0.12, 1.7, 0.12, "#8a6440"), box(x - 17.4, 2.4, z + 5.6, 0.12, 1.7, 0.12, "#8a6440")]   # lemonade stand
    items += [cyl(x - 19.6 + i * 0.6, 1.85, z + 5.1, 0.14, 0.4, "#ffe25a") for i in range(3)]
    items += [box(x + 21, 0.55, z + 6 + dz, 3.2, 0.2, 0.9, "#8a5a36") for dz in (0, 5)] + [box(x + 21, 0.95, z + 5.6 + dz, 3.2, 0.6, 0.15, "#8a5a36") for dz in (0, 5)]   # benches
    items += [box(x, 0.8, z - 9, 54, 1.6, 1.4, "#3f7a3a")]   # hedge line behind the pavilion
    v = [{"type": "props", "items": items}, sign([x, 9.75, z + 8.6], ["SHOUT-OFF"], (11, 1.4), bg="#f4c43a", ink="#2a3a8a", frame="#2a3a8a")]
    v.append(sign([x - 19, 3.9, z + 5], ["LEMONADE"], (3.2, 0.8), bg="#fff6d8", ink="#d8a01a", border="#f4c43a"))
    if night: v.append(sign([x + 10.5, 4.2, z + 7], ["11:59"], (3.2, 1.4), bg="#1a1a24", ink="#ff5a4a", frame="#3a3a44", glow=1.4, post=3.5))
    return v
PARK_CROWD = lambda n=60, mood="calm", seed=3, cheer=None: dict({"palette": "modern", "count": n, "area": [-131, -35, -99, -18], "facing": 180, "mood": mood, "walk": 0,
                                                                "seed": seed, "keepOut": [[-115, -34.5, 3.2], [-104, -30, 2.4]]}, **({"cheer": cheer} if cheer is not None else {}))
SHOP = [40, -14.6]         # the freshly painted bench in front of the Corner Mart
WET = [{"type": "props", "items": [box(41, 1.25, -14.8, 5, 0.3, 1.5, "#2ea860"), box(41, 2.3, -15.5, 5, 1.6, 0.25, "#2ea860"),
                                   box(39, 0.6, -14.8, 0.3, 1.2, 1.3, "#3a3a40"), box(43, 0.6, -14.8, 0.3, 1.2, 1.3, "#3a3a40"),
                                   cyl(36.8, 0.25, -14.2, 0.55, 0.5, "#e8e4dc"), cyl(36.8, 0.52, -14.2, 0.5, 0.04, "#2ea860")]},
       sign([35.4, 2.6, -14.0], ["WET", "PAINT"], (2.0, 1.4), bg="#f8f6ee", ink="#d83a2a", border="#d83a2a", post=1.9)]

if __name__ == "__main__":
    def A0(c, x, z, yaw=180, face="neutralTalk", y=None, clips=None, **k):
        a = {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False, **k}
        if y is not None: a["y"] = y
        if clips: a["clips"] = clips
        return a
    def still(label, set_, sp, mood, pos, tgt, actors, fov=30, extent=26, vfx=None, crowds=None, base=None):
        s = {"id": label, "frames": 1, "set": set_, "setParams": sp, "look": "DAY_SUN", "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
             "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": premium(pos, tgt, mood, base), "motionBlur": "off"}
        if vfx: s["vfx"] = vfx
        if crowds: s["crowds"] = crowds
        return s
    X, Z = 118, -26
    lawn_kids = [{"palette": "modern", "count": 14, "area": [X - 22, -46, X + 22, -41], "facing": 0, "mood": "calm", "walk": 0, "seed": 4}]
    F = {"ezra": "neutralTalk", "ruby": "bigHappy", "brock": "smug", "tilly": "laugh", "okafor": "dotSmile"}
    up = lambda clip: [{"clip": clip, "at": -30}]
    shots = [
        still("cast_lineup", "suburb", {}, "day", [X, 3.9, Z + 26], [X, 3.0, Z], [A0(c, X + x, Z, -x * 1.5, F[c]) for c, x in zip(["tilly", "ezra", "ruby", "brock", "okafor"], [-7.6, -3.8, 0, 3.8, 7.8])],
              crowds=lawn_kids),
        still("ezra_close", "suburb", {}, "close", [X - 1.0, 3.4, Z + 8], [X, 2.9, Z - 1], [A0("ezra", X, Z, 15, "dotSmile")], fov=34, extent=14, crowds=lawn_kids),
        still("brock_mic", "suburb", {}, "close", [X + 1.0, 4.0, Z + 9], [X, 3.6, Z - 1], [A0("brock", X, Z, -15, "smug", prop="microphone", clips=up("micUp"), propGlow=1.2)], fov=36, extent=14, crowds=lawn_kids),
        still("props_test", "suburb", {}, "day", [X, 4.2, Z + 22], [X, 3.4, Z], [
            A0("ezra", X - 7.5, Z, 10, "worried", prop="card", propText="Pwease|stop", clips=up("cardUp")),
            A0("ezra", X - 2.8, Z, 0, "dotSmile", prop="bigCard", propText="Dear Brock,|you are the|best king ever", clips=up("bigCardUp")),
            A0("brock", X + 2.2, Z, -5, "smug", prop="micCard", propText="Dear Brock,|you are the|best king", clips=up("micUp")),
            A0("ruby", X + 6.0, Z, -10, "bigHappy", prop="iceCreams", clips=up("cardUp")),
            A0("okafor", X + 9.8, Z, -20, "hollowShock", prop="banana", clips=up("holdUp"))], fov=34, crowds=lawn_kids),
        still("stage_night", "suburb", {"night": True}, "night", [-112, 6.5, -14], [-115, 5.0, -42], [A0("brock", -115, -41.5, 0, "smug", y=STAGE_Y, prop="microphone", clips=up("micUp"))],
              fov=46, extent=40, vfx=stage(True) + [ring([-115, 3.0, -41.5], start=-8, radius=20)], crowds=[PARK_CROWD()]),
        still("stage_day", "suburb", {}, "day", [-108, 9, -6], [-115, 4.0, -42], [A0("brock", -115, -41.5, 0, "scream", y=STAGE_Y)], fov=48, extent=50,
              vfx=stage(False) + [mic([-115, 12, -41.5], 1.6, sparkle=14, glow=1.3)], crowds=[PARK_CROWD(mood="cheer", cheer=0.4)]),
        still("wet_paint", "suburb", {}, "day", [37, 4.2, -2], [38.5, 2.6, -14.5], [A0("okafor", 33.4, -13.4, 20, "hollowShock", prop="banana", clips=up("holdUp"))], fov=42, extent=20, vfx=WET),
        still("town_mic", "suburb", {}, "day", [-40, 60, 110], [20, 18, -20], [], fov=52, extent=120,
              vfx=[mic([18, 30, -18], 7, sparkle=24, glow=1.4), ring([18, 0.6, -18], start=-10, radius=120, rings=3)]),
    ]
    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": shots, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)
    print(len(shots), "stills:", ", ".join(f"{i}={s['id']}" for i, s in enumerate(shots)))
