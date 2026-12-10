# "Say It Small" (2026-12-06): cast, character stills (chars.json, landscape) and wide place stills.
#   python3 make_preview.py  ->  cast.json, chars.json
# New this video: vfx "fear" (bean / spider / goose / giant creatures; see src/engine/vfx/index.ts).
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
from make_preview import C, T, look, CAST as LB
import math, random
os.chdir(_cwd)

CAST = {
  # Sam, 11: scared of everything, so he dresses for every weather - sandy crop, sky-blue puffer, yellow beanie, red rain boots
  "sam":   C("#f2cfae", "beanie", "#e8b830", T("puffer", color="#7ab8e6"),
             {"color": "#c8b89a", "style": "chinos", "shoes": "#d8402e", "shoeStyle": "boot"},
             extras=[("crossbag", "#3a6a9a"), ("scarf", "#e8603a")], features=["rosy"], fc="#d09080",
             face={"eyeStyle": "round", "eyeColor": "#3a6a9a", "browColor": "#b08a40", "browStyle": "thin"}, scale=0.8),
  # Brax Holt, 12: the toughest kid - blond buzz, navy hoodie, black joggers, white high-tops, a heavy olive backpack
  "brax":  C("#e8b890", "buzz", "#d8b060", T("hoodie", color="#26365e"),
             {"color": "#1e1e24", "style": "joggers", "shoes": "#f4f4f0", "shoeStyle": "hightop", "accent": "#26365e"},
             extras=[("backpack", "#5a6a34", "#3a4420")], fc="#b07a60",
             face={"eyeStyle": "small", "eyeColor": "#5a7a9a", "browColor": "#a88a40", "browStyle": "thick"}, scale=0.9),
  # Mom: warm brown skin, dark curls, a teal cardigan, a travel mug in hand at the coffee scene
  "mom":   C("#a8724e", "puffCurls", "#20140e", T("cardigan", color="#2e8a82", inner="#f4ecdc", trim="#22706a"),
             {"color": "#3e5478", "style": "jeans", "shoes": "#b88a5a", "shoeStyle": "flat"},
             extras=[("earrings", "#e8c050"), ("watch", "#e8c050", "#f4f2ee")], features=["lashes"], fc="#8a5038",
             face={"eyeStyle": "almond", "eyeColor": "#2a1a10", "browColor": "#20140e", "browStyle": "arched"}),
  # Mr. Dunn, principal: bald, grey moustache, glasses, grey blazer, mustard tie
  "dunn":  C("#f0c8a8", "bald", "#8a8a8a", T("blazer", color="#6a6e78", shirt="#f4f2ee", tie="#d8a030"),
             {"color": "#4a4e58", "style": "slacks", "shoes": "#2a1e16", "shoeStyle": "loafer"},
             extras=[("glasses", "#2a2a2a"), ("lanyard", "#2a5a9a", "#f2f2ee")], features=["mustache", "wrinkles"], fc="#9a9a9a",
             face={"eyeStyle": "small", "eyeColor": "#3a3a3a", "browColor": "#9a9a9a", "browStyle": "thick"}),
  # Coach Reyes: black crop, beard, green tracksuit, whistle, cap
  "coach": C("#c89064", "crop", "#18120e", T("tracksuit", color="#2e7a3e", stripe="#f4f4f0", inner="#f4f4f0"),
             {"color": "#2e7a3e", "style": "joggers", "shoes": "#1e1e22", "shoeStyle": "sneaker", "accent": "#f4f4f0"},
             extras=[("whistle", "#d8d8d8"), ("cap", "#2e7a3e")], features=["beard"], fc="#18120e",
             face={"eyeStyle": "almond", "eyeColor": "#2a1a10", "browColor": "#18120e", "browStyle": "thick"}),
  # the fire chief: dark-red coat with yellow bands, black brimmed helmet, black boots
  "chief": C("#e0b090", "shortCrop", "#6a4a30", T("coat", color="#9a2420", trim="#f0c030"),
             {"color": "#24242a", "style": "slacks", "shoes": "#141414", "shoeStyle": "boot"},
             extras=[("brimHat", "#f0c030")], features=["stubble"], fc="#6a4a30",
             face={"eyeStyle": "almond", "eyeColor": "#3a2a1a", "browColor": "#6a4a30", "browStyle": "thick"}),
}
for k in ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB"]: CAST[k] = LB[k]

# ---- premium lighting (2026-12-06): key from the camera's right, a soft cool fill from its left, a strong rim from behind
MOODS = {
    "day":   dict(hemi=("#dfeaff", "#7f9a5e", 1.0), key=("#fff0d8", 2.4), fill=("#b8d0ff", 0.7), rim=("#fff4e0", 4.2), bloom=(0.32, 0.7, 0.86), vig=0.14, warm=(1.06, 1.0, 0.93)),
    "close": dict(hemi=("#ffe9d0", "#8a8a5a", 1.0), key=("#ffe0b0", 2.6), fill=("#a8c4ff", 0.75), rim=("#ffd8a0", 3.4), bloom=(0.38, 0.7, 0.84), vig=0.18, warm=(1.08, 1.0, 0.9)),
    "night": dict(hemi=("#4a5a9a", "#1c1a30", 1.25), key=("#a8c0ff", 1.7), fill=("#ffb060", 1.1), rim=("#8ad8ff", 3.6), bloom=(0.85, 0.85, 0.72), vig=0.22, warm=(1.0, 0.98, 1.06)),
}
def premium(pos, tgt, mood, base_mode=None):
    m = MOODS[mood]; base = look(pos, tgt, base_mode or ("night" if mood == "night" else "day"))
    cx, cz = pos[0] - tgt[0], pos[2] - tgt[2]; n = math.hypot(cx, cz) or 1; cx, cz = cx / n, cz / n; px, pz = cz, -cx   # toward camera; its right
    key = [round(cx * 0.55 + px * 0.6, 3), 0.6, round(cz * 0.55 + pz * 0.6, 3)]
    fill = [round(cx * 0.7 - px * 0.6, 3), 0.22, round(cz * 0.7 - pz * 0.6, 3)]
    rim = [round(-cx + px * 0.45, 3), 0.3, round(-cz + pz * 0.45, 3)]   # low, so it edges the characters without flooding the ground
    base["lights"] = {"hemi": {"sky": m["hemi"][0], "ground": m["hemi"][1], "intensity": m["hemi"][2]},
                      "key": {"color": m["key"][0], "intensity": m["key"][1], "from": key, "shadow": True, "radius": 7},
                      "fill": {"color": m["fill"][0], "intensity": m["fill"][1], "from": fill}, "rim": {"color": m["rim"][0], "intensity": m["rim"][1], "from": rim}}
    post = json.loads(json.dumps(base["post"]))
    post["bloom"] = {"strength": m["bloom"][0], "radius": m["bloom"][1], "threshold": m["bloom"][2]}
    post["ao"] = {"radius": 1.8, "intensity": 1.4}
    post["grade"]["vignette"] = m["vig"]; post["grade"]["gain"] = list(m["warm"])
    base["post"] = post
    return base

BEANS = ["#f2a6c0", "#9ad8f0", "#b8e08a", "#f8d870", "#c8a8f0", "#f8b888", "#8ae0c8", "#f09a9a"]   # Sam's 31 fears cycle these
GIANT = "#6e747e"

if __name__ == "__main__":
    def A0(c, x, z, yaw=180, face="neutralTalk", y=None):
        a = {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}
        if y is not None: a["y"] = y
        return a
    def fear(kind, x, y, z, size, color, yaw=0, walk=False, **k): return {"type": "fear", "kind": kind, "pos": [x, y, z], "size": size, "color": color, "yaw": yaw, "walk": walk, **k}

    def still(label, set_, sp, mood, pos, tgt, actors, fov=30, extent=26, vfx=None, crowds=None, lk="DAY_SUN"):
        s = {"id": label, "frames": 1, "set": set_, "setParams": sp, "look": lk, "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
             "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": premium(pos, tgt, mood), "motionBlur": "off"}
        if vfx: s["vfx"] = vfx
        if crowds: s["crowds"] = crowds
        return s
    # ---- set dressing
    def box(x, y, z, w, h, d, color, rotY=0, glow=None):
        it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY}
        if glow: it["glow"] = glow
        return it
    def cyl(x, y, z, r, h, color, glow=None):
        it = {"shape": "cyl", "pos": [x, y, z], "size": [r, h], "color": color}
        if glow: it["glow"] = glow
        return it
    def bench(x, z, rotY=0, c="#8a5a34"):
        return [box(x, 1.2, z, 5, 0.3, 1.4, c, rotY), box(x, 2.0, z - 0.6, 5, 1.0, 0.2, c, rotY), box(x - 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40", rotY), box(x + 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40", rotY)]
    def planter(x, z, c="#c8643a"):
        return [box(x, 0.7, z, 2.4, 1.4, 2.4, c), cyl(x, 1.9, z, 1.1, 1.4, "#3e8a3a"), cyl(x - 0.5, 2.6, z + 0.3, 0.25, 0.3, "#f0c040", 0.3), cyl(x + 0.5, 2.5, z - 0.2, 0.25, 0.3, "#f06a8a", 0.3)]
    def hydrant(x, z): return [cyl(x, 0.9, z, 0.45, 1.8, "#d8382a"), cyl(x, 1.9, z, 0.35, 0.4, "#d8382a"), box(x, 1.2, z, 1.3, 0.3, 0.3, "#b82a20")]
    def bag(x, z, c, r=0): return [box(x, 0.5, z, 1.2, 1.0, 0.6, c, r), box(x, 0.35, z + 0.32, 0.9, 0.5, 0.1, "#2a2a30", r)]
    X, Z = 118, -26   # the school lawn
    KEEP = [[X - 14, -40, 3.6], [X + 14, -40, 3.6], [X - 6, -44, 2.2], [X + 6, -44, 2.2], [X, -45, 2.5]]   # benches, planters, the door path: no one stands in them
    kids = lambda area, n, facing, mood="calm", walk=0.3, seed=1, y=None, keep=None: dict({"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": keep if keep is not None else KEEP}, **({"y": y} if y is not None else {}))

    F = {"mom": "dotSmile", "brax": "smug", "sam": "nervous", "dunn": "deadpan", "coach": "bigHappy", "chief": "neutralTalk"}
    ids = ["mom", "brax", "sam", "dunn", "coach", "chief"]; xs = [-9.5, -5.6, -1.9, 1.9, 5.7, 9.6]
    lawn = bench(X - 14, -40) + bench(X + 14, -40) + planter(X - 6, -44) + planter(X + 6, -44) + bag(X + 16, -34, "#d84a3a", 20) + bag(X - 17, -35, "#3a7ad8", -15)
    school_kids = [kids([X - 22, -46, X + 22, -41], 14, 0, seed=4)]
    shots = [
        # 0. full-body lineup: kids by the school doors behind, benches and planters between
        still("lineup", "suburb", {}, "day", [X, 4.4, Z + 30], [X, 3.6, Z], [A0(c, X + x, Z, -x * 1.2, F[c]) for c, x in zip(ids, xs)],
              vfx=[{"type": "props", "items": lawn}]),
        # 1. Sam close: beanie, scarf, puffer, crossbag, his ducklings behind; a planter in the foreground corner
        still("sam_close", "suburb", {}, "close", [X - 1.2, 3.4, Z + 9], [X, 2.6, Z - 1], [A0("sam", X, Z, 20, "nervous")], fov=34, extent=14,
              vfx=[fear("bean", X - 1.6 - i * 0.9, 0, Z - 1.2 - i * 0.55, 0.55 + 0.04 * (i % 3), BEANS[i % 8], yaw=25) for i in range(7)]
                  + [{"type": "props", "items": lawn + planter(X + 3.6, Z + 4.2)}], crowds=school_kids),
        # 2. Brax close: buzz, hoodie, the zipped heavy backpack (three-quarter from behind), kids watching from the steps
        still("brax_close", "suburb", {}, "close", [X + 3.5, 4.2, Z + 8], [X, 3.4, Z], [A0("brax", X, Z, 150, "smug")], fov=34, extent=14,
              vfx=[{"type": "props", "items": lawn}], crowds=[kids([X - 20, -46, X + 4, -40], 10, 40, "worried", 0.1, 5)]),
        # 3. the grown-ups, head and shoulders
        still("adults_close", "suburb", {}, "close", [X, 5.0, Z + 15], [X, 4.6, Z], [A0(c, X + x, Z, 0, F[c]) for c, x in zip(["mom", "dunn", "coach", "chief"], [-6, -2, 2, 6])],
              fov=30, extent=18, vfx=[{"type": "props", "items": lawn}], crowds=school_kids),
        # 4. the fears: spider, goose, a bean, and Brax's faceless giant for scale; a dropped backpack in the foreground
        still("fears", "suburb", {}, "close", [X, 3.2, Z + 16], [X, 2.4, Z - 2],
              [A0("sam", X - 5.5, Z, 40, "hollowShock"), A0("brax", X + 5.5, Z - 1, -40, "worried")], fov=36, extent=24,
              vfx=[fear("spider", X - 2.4, 0, Z + 2, 1.0, "#6a4a9a"), fear("goose", X - 0.6, 0, Z + 2, 1.1, "#f4f4ee"), fear("bean", X + 1.2, 0, Z + 2, 0.9, BEANS[0]),
                   fear("giant", X + 3.2, 0, Z - 6, 11.0, GIANT), {"type": "props", "items": lawn + bag(X + 4.2, Z + 9.5, "#e0a030", 30)}],
              crowds=[kids([X - 22, -47, X + 22, -42], 12, 0, "worried", 0, 6)]),
    ]
    # 5. Main Street by day: Sam and his line of fears in the middle, walkers across the road, a hydrant and planter up front
    sx = 60
    street = hydrant(sx + 6.2, 13.0) + [box(58.5, 0.7, 18.4, 9.0, 1.4, 1.5, "#3e7a34"), box(58.5, 1.5, 18.4, 8.6, 0.4, 1.2, "#5aa648")] + [cyl(55.5 + j * 2.0, 1.75, 18.4 + (j % 2) * 0.3, 0.18, 0.2, ("#f06a8a", "#f8f0f0", "#f0c040")[j % 3], 0.25) for j in range(4)] + planter(sx - 12, 12.5) + bench(sx - 22, 12.2, 0, "#2a6a5a")
    shots.append(still("wide_street", "suburb", {}, "day", [sx + 9, 3.0, 19], [sx - 4, 1.6, 9.5],
                       [A0("sam", sx, 10.5, 75, "nervous"), A0("townieA", sx - 16, 3, 90, "dotSmile"), A0("ashA", sx - 24, 11.5, 90, "neutralTalk")],
                       fov=50, extent=50, vfx=[fear("bean", sx - 1.6 - i * 1.0, 0, 10.5 - i * 0.12, 0.7, BEANS[i % 8], yaw=80) for i in range(10)] + [{"type": "props", "items": street}],
                       crowds=[kids([sx - 40, -12.5, sx + 10, -9.5], 10, 180, walk=0.7, seed=7, keep=[])]))
    # 6. the Lantern Festival at night: stalls on the plaza, a crowd on the pier, lanterns, stars, and the giant over the water
    R = random.Random(3)
    lanterns = [cyl(205 + i * 6, 5.4 + (i % 2) * 0.6, -20 + (-2.6 if i % 2 else 2.6), 0.45, 0.8, "#ffb24a", 2.4) for i in range(14)]
    stars = [{"shape": "box", "pos": [R.uniform(300, 700), R.uniform(70, 320), R.uniform(-420, 260)], "size": [s := R.uniform(0.6, 1.6), s, s], "color": "#ffffff", "glow": 4} for _ in range(160)]
    stalls = []
    for k, (zx, c1) in enumerate([(-30, "#e8483a"), (-12, "#3a8ad8")]):
        stalls += [box(188, 1.6, zx, 6, 3.2, 4, "#d8c8a8"), box(188, 4.0, zx, 6.6, 0.5, 4.6, c1), box(188, 4.4, zx, 6.6, 0.35, 4.6, "#f4f0e6")] + [cyl(185.5 + j * 2.5, 3.5, zx + 2.4, 0.3, 0.5, "#ffd070", 2.5) for j in range(3)]
    near = [cyl(201, 2.5, 11, 0.12, 5, "#2a2a30"), cyl(201, 5.3, 11, 0.6, 1.0, "#ffb24a", 3.0)]   # a lantern post right by the camera
    pier_people = [A0(c, 214 + i * 7, -20 + (1.6 if i % 2 else -1.6), 100 + 25 * (i % 2), f, y=0.6) for i, (c, f) in
                   enumerate([("townieA", "hollowShock"), ("ashB", "scream"), ("coach", "hollowShock"), ("cardKidA", "scream"), ("mom", "worried"), ("brax", "hollowShock"), ("sam", "hollowShock")])]
    shots.append(still("wide_pier", "suburb", {"night": True}, "night", [196, 9, 18], [262, 14, -30], pier_people, fov=55, extent=110,
                       vfx=[{"type": "props", "items": lanterns + stalls + stars}, fear("giant", 258, 0, -46, 52, GIANT, yaw=-60, glow=0.12),
                            {"type": "steam", "pos": [258, 1, -46], "count": 40, "spread": 14, "rise": 0.05, "size": 6, "color": "#8a9ab8", "opacity": 0.25}],
                       crowds=[kids([208, -22.6, 286, -17.4], 36, 120, "panic", 0, 8, y=0.6, keep=[]), kids([180, -34, 198, -6], 14, 90, "worried", 0, 9, keep=[[188, -30, 4.5], [188, -12, 4.5]])]))

    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": shots, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)
    print(len(shots), "stills:", ", ".join(s["id"] for s in shots))

    # ================= the 10-second preview (preview.json, 1080x1920, silent, captions timed by frame)
    pv = []
    def act(c, pos, yaw, faces, y=None, clips=(), talk=None, path=None, look=None, walk=False):
        a = {"character": c, "pos": pos, "yaw": yaw, "faces": [{"f": f, "v": v} for f, v in faces]}
        cl = ([{"clip": "walk", "at": -1000}] if walk else []) + [{"clip": k, "at": f} for k, f in clips]
        if cl: a["clips"] = cl
        if path: a["path"] = path; a.pop("yaw")
        if y is not None: a["y"] = y
        if talk: a["talk"] = talk
        if look: a["look"] = look
        return a
    def shot(label, frames, sp, mood, keys, actors, fov=47, extent=30, vfx=None, crowds=None, ease="easeInOutSine"):
        t = keys[0][2]
        s = {"id": f"{len(pv):02d}_{label}", "frames": frames, "set": "suburb", "setParams": sp, "look": "DAY_SUN", "actors": actors,
             "camera": {"fov": fov, "keys": [{"f": f, "pos": q, "target": tg, "ease": ease} for f, q, tg in keys]},
             "shadow": {"focus": [t[0], 0, t[2]], "extent": extent}, "lookOverrides": premium(keys[0][1], t, mood), "motionBlur": "auto"}
        if mood == "night": s["lookOverrides"]["post"]["bloom"]["strength"] = 0.5   # v3: full night bloom turned pier lamps into blobs over faces
        if vfx: s["vfx"] = vfx
        if crowds: s["crowds"] = crowds
        pv.append(s)
    NIGHT = {"night": True}
    sky = {"type": "props", "items": lanterns + stalls + stars}
    mist = {"type": "steam", "pos": [258, 1, -46], "count": 40, "spread": 14, "rise": 0.05, "size": 6, "color": "#8a9ab8", "opacity": 0.25}
    deck = lambda n, mood, keep, seed=8: kids([208, -22.6, 286, -17.4], n, 120, mood, 0, seed, y=0.6, keep=keep)

    # 1. "In this town, your fears follow you." Sam walks Main Street, ten jellybeans waddling after him in a line
    walk0 = [34, 10.5]
    shot("hook", 60, {}, "day", [(0, [57.5, 2.6, 19.5], [49.0, 2.4, 10.5]), (60, [71.3, 2.6, 19.5], [62.8, 2.6, 10.5])],
         [act("sam", walk0, 0, [(0, "nervous")], walk=True, path=[{"f": -70, "pos": walk0}, {"f": 60, "pos": [63.9, 10.5]}])],
         extent=40, ease="linear", fov=50, vfx=[dict(fear("bean", walk0[0], 0, walk0[1], 0.62 + 0.05 * (i % 3), BEANS[i % 8], yaw=90, walk=True), follow=0, lag=7 + 6 * i) for i in range(10)]
                       + [{"type": "props", "items": bench(sx - 22, 12.2, 0, "#2a6a5a")}],
         crowds=[kids([sx - 40, -12.5, sx + 20, -9.5], 12, 180, walk=0.7, seed=7, keep=[])])
    # 2. "Mine are the smallest." Sam stops, turns, shrugs; the line bunches up behind him, blinking
    s2 = [64, 10.5]
    shot("smallest", 42, {}, "close", [(0, [65.5, 2.4, 20.5], [63.6, 2.5, 10.3]), (42, [65.1, 2.5, 18.6], [63.6, 2.7, 10.3])],
         [act("sam", s2, 20, [(0, "nervous"), (24, "dotSmile")], clips=[("shrugOut", 20)])], fov=44, extent=16,
         vfx=[fear("bean", s2[0] - 1.2 - (i % 5) * 0.75, 0, s2[1] + 0.9 - (i // 5) * 1.0, 0.62, BEANS[i % 8], yaw=30 + 9 * (i % 3)) for i in range(10)]
             + [{"type": "props", "items": planter(sx - 12, 12.5)}], crowds=[kids([sx - 40, -12.5, sx + 20, -9.5], 12, 180, walk=0.7, seed=7, keep=[])])
    # v2: the giant stands left of the lighthouse (both in frame); lanterns near a camera are dropped (they blew out faces)
    G = [258, 30]   # v3: in the harbour beside the lighthouse (282, 20; 42 tall), so "taller than the lighthouse" reads
    giant = lambda **k: fear("giant", G[0], 0, G[1], 58, GIANT, yaw=-130, glow=0.12, **k)
    mist = dict(mist, pos=[G[0], 1, G[1]])
    sky_far = lambda cx, d=8: {"type": "props", "items": [l for l in lanterns if abs(l["pos"][0] - cx) > d] + stalls + stars}
    # 3. "His is taller than the lighthouse." Night, the pier: the giant climbs to full height, the camera tilts up with it
    shot("taller", 48, NIGHT, "night", [(0, [196, 6, -33], [267, 12, 30]), (48, [195.4, 6.2, -34], [267, 28, 30])],
         [], fov=52, extent=140, vfx=[dict(sky, items=[l for l in sky["items"] if l["pos"][0] > 218 or l in stalls or l in stars]), giant(scale=[{"f": 0, "v": 0.3}, {"f": 30, "v": 1.0}]), mist], crowds=[deck(36, "panic", [])])
    # 4. "I'm scared everyone leaves." Brax whispers, eyes shut; Sam listens. Shot along the deck, nothing in between
    bx, sm = [236, -20.6], [233.2, -18.4]
    wf = [(0, "worried")] + [(f, v) for w in (3, 13, 24, 34) for f, v in ((w, "whisper"), (w + 5, "sadClosed"))]
    shot("whisper", 48, NIGHT, "night", [(0, [230.2, 4.3, -18.4], [236, 4.1, -20.9]), (48, [231.0, 4.3, -18.8], [236, 4.2, -20.9])],
         [act("brax", bx, -55, wf, y=0.6)], fov=38, extent=20,   # v3: a single; Sam's shoulder in front was clutter
         vfx=[dict(sky_far(230), items=[l for l in sky_far(230)["items"] if not (l in lanterns and l["pos"][0] < 248)]), giant(), mist], crowds=[deck(30, "worried", [[233, -20.5, 6]], 11)])
    # 5. "Smaller. Smaller. Smaller." From above the crowd: the giant shrinks one step per word, the camera tilts down after it
    shot("smaller", 42, NIGHT, "night", [(0, [240, 8, -22], [258, 30, 30]), (42, [240.6, 7.4, -22.6], [258, 3, 30])],
         [], fov=56, extent=140,
         vfx=[sky_far(240), giant(scale=[{"f": 0, "v": 1}, {"f": 3, "v": 1}, {"f": 9, "v": 0.55}, {"f": 15, "v": 0.55}, {"f": 21, "v": 0.25}, {"f": 27, "v": 0.25}, {"f": 33, "v": 0.05}]), mist],
         crowds=[deck(36, "worried", [[240, -20, 8]], 12)])
    # 6. "Until a grey jellybean sat on his shoe." Low on the deck: a tiny grey bean on Brax's shoe, then up to his face
    b6 = [240, -21.8]
    shot("shoe", 60, NIGHT, "night", [(0, [240.6, 1.3, -17.3], [239.9, 1.0, -21.6]), (28, [240.5, 1.3, -18.0], [239.8, 1.0, -21.6]), (60, [240.9, 3.9, -17.2], [240.0, 3.8, -21.8])],   # v4: push in on the shoe through "jellybean", then tilt up
         [act("brax", b6, 10, [(0, "hollowShock"), (38, "dotSmile")], y=0.6, look=[0, 0.04]), act("sam", [237.8, -21.2], 40, [(0, "hollowShock"), (42, "bigHappy")], y=0.6)],
         fov=58, extent=16, vfx=[sky_far(240), fear("bean", 239.55, 1.05, -21.22, 0.45, GIANT, yaw=10, glow=0.1)], crowds=[deck(24, "worried", [[240, -20, 5]], 13)])

    # ================= full-video effects test (fxtest.json, 40 frames a shot; render single frames): lanterns in hand,
    # hose spray, the net throw, the pier crack, and the hiding place under the pier
    if len(sys.argv) > 1 and sys.argv[1] == "fx":
        pv.clear()
        small = lambda **k: fear("giant", 240, 0, -4, 24, GIANT, yaw=170, glow=0.12, **k)   # early in the fight: still pier-sized
        lan = lambda c, x, z, yaw, f, col="#ff8a3a": dict(act(c, [x, z], yaw, [(0, f)], y=0.6, clips=[("holdUp", -20)]), prop="paperLantern", propColor=col)
        shot("lanterns", 40, NIGHT, "night", [(0, [234.5, 4.6, -22.2], [222.6, 3.4, -19.6]), (40, [233.8, 4.6, -22.0], [222.6, 3.5, -19.6])],
             [lan("sam", 224.5, -20.6, 70, "bigHappy", "#ffb03a"), lan("mom", 222.4, -18.8, 95, "dotSmile", "#ff6a4a"), lan("cardKidA", 220.2, -21.4, 80, "bigHappy", "#ffd04a")],
             fov=46, extent=24, vfx=[sky_far(234)], crowds=[deck(20, "calm", [[228, -20, 9]], 21)])
        chief, coach = [249, -17.8], [236.5, -17.6]
        shot("hose", 40, NIGHT, "night", [(0, [267.6, 8, 8.3], [244.5, 11, -10.9])],   # side on to the stream, so the arc crosses the frame
             [dict(act("chief", chief, -40, [(0, "angryTalk")], y=0.6, clips=[("reachForward", -20)])), act("coach", coach, 10, [(0, "hollowShock")], y=0.6)],
             fov=60, extent=40, vfx=[sky_far(253, 14), small(), {"type": "spray", "from": [chief[0] - 0.7, 3.4, chief[1] + 1.0], "dir": [-0.58, 0.42, 0.7], "speed": 1.2, "start": 4},
                                     {"type": "props", "items": [cyl(chief[0] + 0.6 + i * 0.9, 0.75, chief[1] - 0.2 - i * 0.35, 0.16, 0.9, "#c8302a") for i in range(6)]}],
             crowds=[deck(20, "panic", [[251, -20, 6]], 22)])
        shot("net", 40, NIGHT, "night", [(0, [247, 4.6, -27], [240, 13, -6])],   # from the east: the pier lamp at x 234 sat on the giant's head
             [act("coach", [241.5, coach[1]], -10, [(0, "grittedAngry")], y=0.6, clips=[("castUpBoth", 0)])],
             fov=56, extent=40, vfx=[sky_far(236, 16), small(), {"type": "net", "from": [241.5, 5, coach[1] + 0.8], "to": [240, 24.6, -4], "radius": 4.6, "height": 9, "start": 4, "flight": 14}],
             crowds=[deck(16, "panic", [[243, -20, 7]], 23)])
        shot("crack", 40, NIGHT, "night", [(0, [254, 7.6, -13.4], [245.6, 1.6, -20])],
             [act("brax", [243.4, -18.2], 60, [(0, "hollowShock")], y=0.6), act("sam", [243.2, -21.6], 70, [(0, "scream")], y=0.6)],
             fov=56, extent=24, vfx=[sky_far(254), {"type": "crack", "pos": [246, 0.62, -20], "length": 8.4, "start": 4, "sag": 18}],
             crowds=[deck(16, "panic", [[246, -20, 5]], 24)])
        # under the pier: built where the bay is open (the real deck is 1.7 studs above the water, too low to sit under)
        U, gy = [400, -150], -0.5
        under = [box(U[0], gy - 0.5, U[1], 34, 1.0, 16, "#c8b088")] + [box(U[0] - 3 + j * 4, gy + 0.05, U[1] + 3 - j * 2.2, 2.2, 0.5, 1.6, "#7a7a78", 15 * j) for j in range(3)]
        under += [cyl(U[0] + x, 2.0, U[1] + z, 0.45, 6.6, "#4a3828") for x in range(-15, 16, 6) for z in (-4.2, 4.2)]
        under += [box(U[0] + x * 1.02, 5.5, U[1], 0.9, 0.5, 10, "#6a5038") for x in range(-16, 17)]
        under += [box(U[0] + x * 1.02 + 0.51, 5.82, U[1], 0.1, 0.06, 9.6, "#ffb860", 3.0) for x in range(-16, 16)]   # lantern light through the gaps
        under += [box(U[0], 5.1, U[1] + z, 34, 0.4, 0.5, "#4a3828") for z in (-4.2, 4.2)]
        shot("underpier", 40, NIGHT, "night", [(0, [400.2, 2.3, -140.4], [400.7, 1.6, -151]), (40, [400.2, 2.2, -141.6], [400.7, 1.6, -151])],
             [dict(act("brax", [399.4, -151.6], 25, [(0, "sadClosed")], y=gy - 1.5, clips=[("hugKnees", -20)])), act("sam", [401.6, -150.4], -100, [(0, "worried")], y=gy)],
             fov=50, extent=20, vfx=[{"type": "props", "items": under + stars}])
        json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": pv, "cast": CAST}, "captions": []}, open("fxtest.json", "w"))
        print(len(pv), "fx test shots"); sys.exit()

    starts = [0]; [starts.append(starts[-1] + s["frames"]) for s in pv]
    lines = ["In this town, your fears follow you.", "Mine are the smallest.", "His is taller than the lighthouse.",
             "I'm scared everyone leaves.", "Smaller. Smaller. Smaller.", "Until a grey jellybean sat on his shoe."]
    caps = []
    for st, s, line in zip(starts, pv, lines):
        words = line.split(); step = (s["frames"] - 6) / len(words)
        caps += [{"w": wd, "f": round(st + 3 + i * step)} for i, wd in enumerate(words)]
    json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": pv, "cast": CAST}, "captions": caps}, open("preview.json", "w"))
    print(len(pv), "preview shots,", starts[-1], "frames")
