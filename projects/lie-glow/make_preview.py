# "The Lie Glow" (2026-12-05): cast, a lineup still (chars.json) and the 10-second preview (preview.json).
#   python3 make_preview.py  ->  cast.json, chars.json, preview.json
# New this video: actor "glow" (red aura around the head on a lie) and shot "cvd" (Rory's red-blind view, 1 = full).
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
from make_preview import C, T, L, Lyaw, look, xz, yaw_to, CAST as LB
os.chdir(_cwd)

CAST = {
  # Rory, 11: copper curls, freckles, a teal zip jacket over a cream tee, grey joggers, green sneakers
  "rory":  C("#f2cca8", "shortCurls", "#b0582a", T("zipJacket", color="#2a8a86", inner="#efe6d2", trim="#1f6a66"),
             {"color": "#6a6e78", "style": "joggers", "shoes": "#3e8a4a", "shoeStyle": "sneaker", "sole": "#e8e4dc"},
             extras=[("backpack", "#e0a030", "#8a5a18")], features=["freckles"], fc="#c0805a",
             face={"eyeStyle": "round", "eyeColor": "#4a7a5a", "browColor": "#8a4020", "browStyle": "thin"}, scale=0.8),
  # Mom (Dana): grocery cashier by day, cleaner by night - dark low bun, green work polo with a name lanyard, tired eyes
  "mom":   C("#c88e64", "bun", "#2a1c14", T("buttonShirt", color="#3e7a52", collar="#2e5e3e"),
             {"color": "#2e3446", "style": "slacks", "shoes": "#1e1e24", "shoeStyle": "flat"},
             sleeves={"color": "#3e7a52", "length": 0.45}, extras=[("lanyard", "#f2f2ee", "#d84a3a"), ("earrings", "#e8d8a0")],
             features=["tired", "lashes"], fc="#9a5e48", face={"eyeStyle": "almond", "eyeColor": "#3a2414", "browColor": "#2a1c14", "browStyle": "arched"}),
  # Jace, 11: the class liar - black spiky hair, royal-blue tracksuit with white stripes, white high-tops
  "jace":  C("#8a5a3c", "spikyTop", "#141014", T("tracksuit", color="#2a4ab8", stripe="#f4f4f0", inner="#f4f4f0"),
             {"color": "#2a4ab8", "style": "joggers", "shoes": "#f4f4f0", "shoeStyle": "hightop", "accent": "#2a4ab8"},
             features=["rosy"], fc="#9a5040", face={"eyeStyle": "small", "eyeColor": "#2a1a10", "browColor": "#141014", "browStyle": "thick"}, scale=0.8),
  # Ms. Park: art teacher - black bob, round glasses, lavender cardigan, paint-spattered apron
  "park":  C("#f0d0b0", "bob", "#18141a", T("cardigan", color="#a890c8", inner="#f4efe6", trim="#8a72aa"),
             {"color": "#3a3a48", "style": "skirt", "tights": "#2a2a32", "shoes": "#5a3a2a", "shoeStyle": "loafer"},
             extras=[("glasses", "#2a2a2a"), ("apron", "#e8e0d0", "#d8a040")], features=["lashes"], fc="#c09080",
             face={"eyeStyle": "almond", "eyeColor": "#2a1a10", "browColor": "#18141a", "browStyle": "thin"}),
  # the school nurse: pale-blue scrubs, honey ponytail, lanyard
  "nurse": C("#e8bc98", "ponytail", "#b8884a", T("scrubs", color="#8ab8d8"),
             {"color": "#8ab8d8", "style": "slacks", "shoes": "#f2f2ee", "shoeStyle": "sneaker"},
             extras=[("lanyard", "#2a5a9a", "#f2f2ee")], fc="#c08070", face={"eyeStyle": "round", "eyeColor": "#4a6a8a", "browColor": "#8a6a3a", "browStyle": "thin"}),
  # two pickup moms who stare
  "momA":  C("#f0c8a4", "long", "#e0c080", T("puffer", color="#e8e2d6"), {"color": "#4a5a78", "style": "jeans", "shoes": "#c8b8a0", "shoeStyle": "boot"},
             extras=[("sunglasses", "#1a1a1a"), ("crossbag", "#8a5a3a")], features=["lashes"], fc="#c09080", face={"eyeStyle": "almond", "browStyle": "arched", "browColor": "#a88a50"}),
  "momB":  C("#7a4a30", "curly", "#1a1210", T("blazer", color="#8a3a5a", shirt="#f4efe6"), {"color": "#2a2a32", "style": "slacks", "shoes": "#1a1a1a", "shoeStyle": "loafer"},
             extras=[("earrings", "#f0c040")], features=["lashes"], fc="#9a5040", face={"eyeStyle": "almond", "browStyle": "arched", "browColor": "#1a1210"}),
}
CAST["roryG"] = dict(CAST["rory"], extras=CAST["rory"]["extras"] + [{"kind": "glasses", "color": "#c83a2a"}])   # the nurse's test glasses (red frames)
for k in ["ashA", "ashB", "cardKidA", "cardKidB"]: CAST[k] = LB[k]

if __name__ == "__main__":
    def A0(c, x, z, yaw=180, face="neutralTalk", glow=0):
        a = {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}
        if glow: a["glow"] = {"keys": [{"f": 0, "v": glow}]}
        return a
    Z = -16; F = {"mom": "dotSmile", "rory": "bigHappy", "roryG": "hollowShock", "jace": "smug", "park": "neutralTalk", "nurse": "dotSmile", "momA": "disgust", "momB": "worried"}
    ids = ["momA", "mom", "rory", "jace", "park", "nurse", "momB"]; xs = [-11, -7.2, -3.6, -0.6, 3.0, 7.0, 10.8]
    def still(label, pos, tgt, actors, fov=30, extent=26, cvd=None):
        s = {"id": label, "frames": 1, "set": "lindenCourt", "setParams": {}, "look": "DAY_SUN", "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
             "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": look(pos, tgt), "motionBlur": "off"}
        if cvd is not None: s["cvd"] = [{"f": 0, "v": cvd}]
        return s
    chars = [still("lineup", [0, 4.4, Z - 32], [0, 3.6, Z], [A0(c, x, Z, 180, F[c]) for c, x in zip(ids, xs)]),
             still("glow", [0, 4.6, Z - 13], [0, 4.0, Z], [A0(c, -5.4 + i * 3.6, Z, 180 + (i - 1.5) * 10, F[c], g) for i, (c, g) in enumerate([("roryG", 0), ("mom", 1), ("jace", 1), ("mom", 2)])], extent=14),
             still("glow_cvd", [0, 4.6, Z - 13], [0, 4.0, Z], [A0(c, -5.4 + i * 3.6, Z, 180 + (i - 1.5) * 10, F[c], g) for i, (c, g) in enumerate([("rory", 0), ("mom", 1), ("jace", 1), ("mom", 2)])], extent=14, cvd=1)]
    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": chars, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)

    shots = []
    def act(c, pos, yaw, faces, glow=None, walk=False, prop=None, y=None, clips=(), talk=None, campos=None, path=None):
        if isinstance(yaw, tuple): yaw = round(yaw_to(pos, xz(campos)) + yaw[1], 1)
        a = {"character": c, "pos": pos, "yaw": yaw, "faces": [{"f": f, "v": v} for f, v in faces]}
        if glow is not None: a["glow"] = {"keys": [{"f": f, "v": v} for f, v in (glow if isinstance(glow, list) else [(0, glow)])]}
        cl = ([{"clip": "walk", "at": -1000}] if walk else []) + [{"clip": k, "at": f} for k, f in clips]
        if cl: a["clips"] = cl
        if path: a["path"] = path
        if prop: a["prop"] = prop
        if y is not None: a["y"] = y
        if talk: a["talk"] = talk
        return a
    def shot(label, frames, set_, sp, mode, keys, actors, fov=47, extent=30, vfx=None, roll=None, cvd=None, lk="DAY_SUN"):
        t = keys[0][2]
        s = {"id": f"{len(shots):02d}_{label}", "frames": frames, "set": set_, "setParams": sp, "look": lk, "actors": actors,
             "camera": {"fov": fov, "keys": [{"f": f, "pos": p, "target": tg, "ease": "easeInOutSine"} for f, p, tg in keys]},
             "shadow": {"focus": [t[0], 0, t[2]], "extent": extent}, "lookOverrides": look(keys[0][1], t, mode), "motionBlur": "auto"}
        if roll: s["camera"]["roll"] = roll
        if vfx: s["vfx"] = vfx
        if cvd is not None: s["cvd"] = [{"f": f, "v": v} for f, v in (cvd if isinstance(cvd, list) else [(0, cvd)])]
        shots.append(s)

    SCH, SP = "suburb", {"lunch": True}
    # 1. the hook, full colour: Jace swears his dog ate his homework - his head flares red, the table points and laughs
    jz = [107.6, -23.5]; c1 = [106.8, 6.4, -13.0]
    shot("hook", 54, SCH, SP, "autumn", [(0, c1, [107.4, 3.0, -23.5]), (54, [107.1, 6.0, -15.6], [107.4, 3.3, -23.5])],
         [act("jace", jz, ("cam", 0), [(0, "smug"), (22, "hollowShock")], glow=[(0, 0), (16, 1.4)], talk=[[2, 16]], campos=c1),
          act("ashA", [104.4, -23.5], ("cam", 25), [(0, "neutralTalk"), (20, "laugh")], campos=c1),
          act("cardKidA", [110.8, -23.5], ("cam", -25), [(0, "neutralTalk"), (19, "laugh")], campos=c1),
          ], extent=30)
    # 2. Rory's world (red-blind): dinner, Mom slides her plate over - "I already ate" - a dull glow he can't see
    m2, r2 = [-9.0, -0.8], [-5.8, 0.9]; c2 = [-3.6, 4.6, 5.6]
    shot("dinner", 50, "modernHome", {"room": "kitchen", "night": True}, "inNight", [(0, c2, [-8.6, 4.4, -0.8]), (50, [-4.4, 4.6, 3.8], [-8.6, 4.5, -0.8])],
         [act("mom", m2, ("cam", 12), [(0, "dotSmile"), (24, "eyesClosedTalk")], glow=1, prop="pizza", clips=[("presentPlate", 6)], talk=[[4, 26]], campos=c2),
          act("rory", r2, yaw_to(r2, m2) - 10, [(0, "neutralTalk")])], extent=18, cvd=1, lk="DAY_SUN")
    # 3. pickup, red-blind: the other moms stare at Mom's head and go quiet
    mp = [117.5, -41]; c3 = [117.2, 5.4, -25.5]
    shot("pickup", 48, SCH, {}, "autumn", [(0, c3, [117.5, 3.2, -40]), (48, [117.3, 5.2, -29.0], [117.5, 3.4, -40])],
         [act("mom", mp, ("cam", 0), [(0, "dotSmile")], glow=1, campos=c3), act("rory", [119.2, -41.6], ("cam", -10), [(0, "bigHappy")], campos=c3),
          act("momA", [115.0, -38.4], yaw_to([115.0, -38.4], mp), [(0, "worried"), (24, "disgust")]),
          act("momB", [120.2, -37.8], yaw_to([120.2, -37.8], mp), [(0, "worried")])], extent=28, cvd=1)
    # 4. the test glasses go on: the world snaps into colour - and behind him, Jace's head is still glowing red
    rg = [124.5, -30.5]; c4 = [123.6, 4.4, -21.0]
    shot("glasses", 56, SCH, SP, "autumn", [(0, c4, [124.6, 3.2, -30.5]), (56, [123.9, 4.3, -23.6], [124.6, 3.4, -30.5])],
         [act("roryG", rg, ("cam", 0), [(0, "hollowShock"), (24, "bigHappy")], campos=c4),
          act("jace", [127.0, -38.5], ("cam", -15), [(0, "laugh")], glow=1.2, campos=c4), act("ashB", [129.2, -37.4], ("cam", -30), [(0, "neutralTalk")], campos=c4)],
         extent=26, cvd=[(0, 1), (10, 1), (16, 0)])
    # 5. home: Mom opens the door - "I already ate, sweetie" - her head is BLAZING
    md = [*L(5, -4, 0, 2.4)]; c5 = L(5, -2.6, 4.6, 12.5)
    shot("door", 54, "lindenCourt", {}, "day", [(0, c5, L(5, -4, 4.0, 2.4)), (54, L(5, -3.0, 4.8, 8.2), L(5, -4, 4.3, 2.4))],
         [act("mom", [md[0], md[2]], ("cam", 0), [(0, "dotSmile")], glow=[(0, 2)], y=0.7, talk=[[6, 30]], campos=c5),
          act("roryG", [L(5, -6.2, 0, 7.4)[0], L(5, -6.2, 0, 7.4)[2]], Lyaw(5, 20), [(0, "hollowShock")])], fov=44, extent=22)
    # 6. tonight: Mom on the phone in the dark kitchen, smiling - "It's nothing, sweetie" - brightest glow yet
    c6 = [-4.8, 5.2, 5.8]
    shot("phone", 44, "modernHome", {"room": "kitchen", "night": True}, "inNight", [(0, c6, [-8.5, 4.2, -0.6]), (44, [-6.0, 5.2, 2.6], [-8.5, 4.4, -0.6])],
         [act("mom", [-8.5, -0.6], ("cam", 10), [(0, "worried"), (16, "dotSmile")], glow=[(0, 0), (18, 2.0)], prop="phone", campos=c6)], fov=42, extent=16, roll=6)

    starts = [0]; [starts.append(starts[-1] + s["frames"]) for s in shots]
    lines = ["Your head glows red when you lie.", "\"I already ate.\"", "The other moms go quiet.", "The world exploded into color.", "Her head was blazing red.", "\"It's nothing, sweetie.\""]
    caps = []
    for st, s, line in zip(starts, shots, lines):
        words = line.split(); step = (s["frames"] - 6) / len(words)
        caps += [{"w": wd, "f": round(st + 3 + i * step)} for i, wd in enumerate(words)]
    json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": shots, "cast": CAST}, "captions": caps}, open("preview.json", "w"))
    print(len(shots), "shots,", starts[-1], "frames")
