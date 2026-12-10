# "Mask Off" (2026-12-09, script draft 4 approved): story.json from script_full.txt (narration + the real clips' lines) +
# words.json (aligned on audio/voice_full.wav) + cast.json. Blender cast (blender/characters/mask_off.py), sets: Maple
# Corner (day/night) + the debate table / signs / picture-day props (blender/props/mask_off.py), and the bedroom and
# classroom (blender/environments/mask_off_rooms.py).
#   python3 projects/mask-off/make_story.py  ->  story.json   (then: npx tsx scripts/build-video.ts projects/mask-off)
# Places: debate table in front of the corner shop (table centre (21, 1); Debate Guy's chair (21, -1.3) facing +z, the
# challenger's chair (21, 3.3) facing -z; "PROVE ME WRONG" easel at (26.2, 1.6)); the crowd stands on the road z 6..13;
# the park (dodgeball) at (80, -9); bedroom at the origin (mirror POV), classroom at x 60.
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")

LINES = [l.split() for l in open(os.path.join(HERE, "script_full.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off
WJ = json.load(open(os.path.join(HERE, "words.json"))); WT = WJ["words"]
assert len(WT) == NW, (len(WT), NW)
FR = lambda w: round(WT[w]["t"] * 30)
def Wf(w, d=0): return {"__w": w, "d": d}

src = open(os.path.join(ROOT, "src/engine/looks/index.ts")).read()
DAY = json.loads(re.search(r'looks\.add\("DAY_CINE", (\{.*\})\);', src).group(1))
def post(**k):
    p = json.loads(json.dumps(DAY["post"])); p.update(k); return {"post": p}
FLASH = post(exposure=2.2)                  # light from under the mask
BLACK = post(exposure=0.0)                  # every phone (and the video) goes black

ROOMS = {"file": "models/environments/mask_off_rooms.glb"}
def MC(*extra): return {"file": "models/environments/maple_corner.glb", "extra": list(extra)}
TABLE = {"file": "models/props/debate_table.glb", "pos": [21, 1]}
SIGN2 = {"file": "models/props/sign_unless.glb", "pos": [24, 1.5], "yaw": -15}
PHOTO = {"file": "models/props/class_photo.glb", "pos": [73.9, -2], "y": 3.2, "yaw": -90}
PDAY = {"file": "models/props/picture_day.glb", "pos": [17, 1], "yaw": 10}
DG, DX, SIT = [21, -1.3], [21, 3.3], 0.3          # the two chairs; actor y for sitting on them
DGF, DXF = 4.6, 4.0                                # seated face heights (adult, Dex)
GROUND = [15.6, 3.6]                                # where the Debate Guy ends up
CLASS_DEX, CLASS_JAS, KID_SIT = [60, 2.5], [60, 7.5], 0.2

def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "blank": "worried", "deadpan": "blank", "angryFrown": "grittedAngry",
        "angryTalk": "angryFrown", "grittedAngry": "angryFrown"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), talk=None, prop=None, y=None, look_=None, path=None, idle=None, blink=None, run=False, shadow=None):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "runLeaning" if run else "walk", "at": -1000}] if path else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    if idle is not None: a["idle"] = idle
    if blink is not None: a["blink"] = blink
    if shadow is not None: a["contactShadow"] = shadow
    return a
HELD = lambda c: [(c, -0)]
SAT = lambda *more: [("sit", -0)] + list(more)

def cam(p, t, move="push", amt=0.3, fov=44, lat=0.0, track=None):
    p, t = list(p), list(t)
    d = [t[i] - p[i] for i in range(3)]
    side = [d[2], 0, -d[0]]; n = math.hypot(side[0], side[2]) or 1; side = [side[0] / n, 0, side[2] / n]
    if move == "push": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * amt + side[i] * lat for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "pull": k = [{"u": 0, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "linear"}, {"u": 1, "pos": p, "target": t, "ease": "linear"}]
    elif move == "whip":
        t0 = [t[i] + side[i] * 9 for i in range(3)]
        k = [{"f": -6, "pos": p, "target": t0}, {"f": 0, "pos": p, "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * 0.15 for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "snap":   # fast push in over 8 frames, then hold (the "mog" zoom)
        k = [{"f": 0, "pos": p, "target": t}, {"f": 8, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * (amt + 0.05) for i in range(3)], "target": t, "ease": "linear"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.08 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if track: c["track"] = track
    return c
def kids(area, n, facing, mood="calm", walk=0.0, seed=1, keep=(), cheer=None):
    d = {"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": [list(k) for k in keep]}
    if cheer is not None: d["cheer"] = cheer
    return d
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d
def props(items): return {"type": "props", "items": items}
def ball(x, y, z, r, color, move=None):
    it = {"shape": "ball", "pos": [x, y, z], "size": [r, r, r], "color": color}
    if move: it["move"] = move
    return it

shots = []
def resolve(o, cue):
    if isinstance(o, dict):
        if "__w" in o: return FR(o["__w"]) - FR(cue) + o["d"]
        return {k: resolve(v, cue) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, cue) for v in o]
    return o
def S(line, off, camera, actors=(), vfx=(), sfx=(), env=None, look="DAY_CINE", lo=None, extent=None, crowds=(), shake=None):
    k0 = camera["keys"][0] if camera["keys"][0].get("f") != -6 else camera["keys"][1]
    p, t = k0["pos"], k0["target"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    cue = W(line, off)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, "set": "model", "setParams": env or MC(), "look": look, "actors": [resolve(dict(a), cue) for a in actors],
         "camera": resolve(camera, cue), "shadow": {"focus": [t[0], 0, t[2]], "extent": extent or max(14, min(90, math.dist(p, t) * 1.6))}, "motionBlur": "auto"}
    if lo: s["lookOverrides"] = lo
    if vfx: s["vfx"] = resolve(list(vfx), cue)
    if crowds: s["crowds"] = list(crowds)
    if shake: s["camera"]["shake"] = resolve(shake, cue)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append(fx("whoosh_air", at=0, lead=0.15))
    if sx: s["sfx"] = resolve(sx, cue)
    shots.append(s)
SHAKE = lambda line, off, amp=1.2, n=10: [{"f0": Wf(W(line, off)), "f1": Wf(W(line, off), n), "ampDeg": [amp, amp * 0.6], "mode": "alt", "decay": 0.6}]
NIGHT = "NIGHT_CINE"
PHONES = [("kid1", [16.8, 7.4]), ("kid2", [19.4, 8.2]), ("mira", [22.8, 7.6]), ("kid3", [25.2, 8.4]), ("jasper", [21.0, 9.6])]
def road(mood="stunned"): return kids([13, 7.0, 29, 13.5], 26, 180, mood, 0, 4, keep=[[p[0], p[1], 1.5] for _, p in PHONES] + [[21, 5.5, 2.5]])   # the crowd watching the table from the road
ROAD = road()
def filmers(face="hollowShock", faces=(), prop="phone"):
    return [A(ch, pos, 180, face, faces, clips=HELD("holdUp"), prop=prop) for ch, pos in PHONES]
def dg(face="smug", faces=(), talk=None, ch="debate", clips=()): return A(ch, DG, 0, face, faces, clips=SAT(*clips), talk=talk, y=SIT)
def dx(face="deadpan", faces=(), talk=None, ch="dex", clips=(), look_=None): return A(ch, DX, 180, face, faces, clips=SAT(*clips), talk=talk, y=SIT, look_=look_)
CAM_DG = lambda d=3.6, move="push", amt=0.3, fov=40: cam([DG[0] + 0.3, DGF + 0.2, DG[1] + d], [DG[0], DGF, DG[1]], move, amt, fov)          # on the Debate Guy (from Dex's side)
CAM_DX = lambda d=3.6, move="push", amt=0.3, fov=40: cam([DX[0] + 0.3, DXF + 0.3, DX[1] - d], [DX[0], DXF, DX[1]], move, amt, fov)          # on Dex (from the Debate Guy's side)
BEHIND_DX = cam([DX[0] + 1.4, 5.0, DX[1] + 5.4], [DG[0], DGF - 0.2, DG[1]], "push", 0.2, fov=40)                                           # over Dex's shoulder at the Debate Guy
NODS = lambda line, ws: [("nod", W(line, w)) for w in ws]

# ================================================================ 1: "In this town, everybody goes out partying except me. Huss huss huss" (Dex's voice)
S(1, 0, cam([0, 6.5, -14.0], [0, 5.5, -33.0], "push", 0.15, fov=40), [], env=ROOMS, look=NIGHT, extent=40,
  crowds=[kids([-12, -31, 12, -24], 30, 0, "cheer", 0, 2, cheer=1.0)], sfx=[fx("crowd_cheer", at=0, gain=-16, dur=2.5)])
S(1, 7, cam([0, 4.2, 4.4], [0, 3.6, -1.5], "push", 0.2, fov=46), [A("dex", [0, -1.5], 0, "deadpan", look_=[0, 0])], env=ROOMS, look=NIGHT, extent=12)
S(1, 9, cam([0, 4.0, 3.6], [0, 3.7, -1.5], "push", 0.35, fov=46), [A("dex", [0, -1.5], 0, "grittedAngry", clips=NODS(1, range(9, 15)), blink=False)],
  env=ROOMS, look=NIGHT, extent=12, sfx=[fx("pop_soft", word=W(1, 9), gain=-10)])

# ================================================================ 2-4: who Dex is
S(2, 0, cam([5.6, 4.6, 4.2], [0, 3.6, -1.5], "push", 0.25, fov=44), [A("dex", [0, -1.5], 30, "deadpan", [(W(2, 1), "smug")], look_=[0.04, 0])], env=ROOMS, look=NIGHT, extent=14)
S(2, 2, cam([2.0, 4.6, 14.0], [0, 3.4, 1.0], "push", 0.2, fov=44),
  [A("dex", [0, -6], 0, "deadpan", path=[{"f": 0, "pos": [0, -6]}, {"u": 1, "pos": [0, 4]}]),
   A("kid1", [-4.2, 3.0], 90, "hollowShock"), A("mira", [4.0, 2.2], -90, "blank"), A("kid2", [-4.6, 6.4], 90, "worried")],
  extent=24, sfx=[fx("transition")])
S(3, 0, cam([18.6, 4.0, 6.0], [18.4, 3.5, 1.0], "push", 0.3, fov=36), [A("dex", [18.4, 1.0], 0, "deadpan", [(W(3, 5), "blank")], look_=[0.03, 0])], extent=10)
S(3, 8, cam([63.4, 6.6, 15.0], [60.4, 3.6, 3.0], "push", 0.2, fov=40),
  [A("dex", CLASS_DEX, 180, "deadpan", clips=SAT(), y=KID_SIT), A("jasper", CLASS_JAS, 180, "smug", clips=SAT(), y=KID_SIT),
   A("kid1", [54, 2.5], 180, "happyArcs", clips=SAT(), y=KID_SIT), A("kid3", [66, 7.5], 180, "happyArcs", clips=SAT(), y=KID_SIT), A("kid4", [66, 2.5], 180, "dotSmile", clips=SAT(), y=KID_SIT)],
  env=ROOMS, extent=20, sfx=[fx("transition")])
S(3, 14, cam([63.6, 4.6, 5.6], [60, 3.9, 2.5], "push", 0.25, fov=36), [A("dex", CLASS_DEX, 180, "deadpan", clips=SAT(), y=KID_SIT)], env=ROOMS, extent=10)
S(4, 0, cam([66.0, 5.6, -2.0], [73.9, 5.5, -2.0], "push", 0.2, fov=44), [], env={**ROOMS, "extra": [PHOTO]}, extent=12, sfx=[fx("camera_shutter", at=2, gain=-6)])
S(4, 8, cam([70.0, 5.0, -2.2], [73.9, 5.0, -2.2], "snap", 0.25, fov=36), [], env={**ROOMS, "extra": [PHOTO]}, extent=10, sfx=[fx("pop_b", word=W(4, 8), gain=-6)])

# ================================================================ 5-7: the Debate Guy comes to town
S(5, 0, cam([12.0, 5.2, 16.0], [18.0, 3.8, 2.0], "push", 0.15, fov=46),
  [A("debate", [13, 4.5], 120, "smug", path=[{"f": 0, "pos": [13, 4.5]}, {"u": 1, "pos": [19.0, 2.8]}])], env=MC(TABLE), extent=30, sfx=[fx("transition")])
S(5, 7, cam([23.0, 3.4, 8.0], [21.0, 3.0, 1.0], "push", 0.25, fov=40), [dg("smug")], env=MC(TABLE), extent=12, sfx=[fx("pop", word=W(5, 7), gain=-8)])
S(5, 10, cam([19.8, 4.3, 3.4], [20.4, 3.8, 0.4], "push", 0.25, fov=36), [dg("smug", [(W(5, 11), "laugh")])], env=MC(TABLE), extent=10, sfx=[fx("pop_c", word=W(5, 10), gain=-8)])
S(5, 12, cam([24.4, 3.6, 9.6], [25.6, 3.0, 1.6], "push", 0.25, fov=34), [dg("smug", clips=[("pointUp", W(5, 15))])], env=MC(TABLE), extent=12,
  sfx=[fx("pop_soft", word=W(5, 15), gain=-6)])
S(6, 0, cam([16.8, 6.0, -4.4], [21.0, 4.3, 3.3], "push", 0.2, fov=40), [dg("laugh"), A("mayor", DX, 180, "worried", [(W(6, 3), "nervous")], clips=SAT(), y=SIT)],
  [{"type": "cloud", "pos": [21, 7.9, 3.3], "size": 2.6, "dark": 0.5, "rain": 0.4, "appear": Wf(W(6, 3)), "pour": Wf(W(6, 5)), "vanish": 999}], env=MC(TABLE), extent=14)
S(6, 5, cam([21.3, 5.0, 0.0], [21.0, 4.4, 3.3], "push", 0.3, fov=40), [A("mayor", DX, 180, "scream", clips=SAT(), y=SIT)],
  [{"type": "cloud", "pos": [21, 7.9, 3.3], "size": 2.6, "dark": 0.7, "rain": 1.2, "appear": -30, "pour": 0, "vanish": 999}], env=MC(TABLE), extent=10,
  sfx=[fx("rain_light", at=0, gain=-10, dur=1.2), fx("pop_b", at=0, gain=-8)])
S(7, 0, cam([28.0, 11.0, 17.0], [21.0, 3.5, 1.0], "push", 0.2, fov=40), [dg("smug", [(W(7, 3), "blank")]), dx("deadpan", look_=[0, 0])] + filmers(),
  env=MC(TABLE), crowds=[ROAD], extent=26, sfx=[fx("crowd_gasp", word=W(7, 2), gain=-10)])

# ================================================================ 8-12: the real exchange
S(8, 0, CAM_DG(3.4), [dg("neutralTalk", talk=[W(8, 0), W(8, 3)], clips=[("handUpQuick", W(8, 1))])], env=MC(TABLE), extent=10)
S(9, 0, CAM_DX(3.4), [dx("deadpan", [(W(9, 6), "blank")], talk=[W(9, 0), W(9, 21)], clips=[("nod", W(9, 2))])], env=MC(TABLE), extent=10)
S(9, 8, cam([17.6, 6.4, -1.6], [21.6, 3.4, 8.6], "push", 0.15, fov=46), [dx("deadpan")] + filmers("hollowShock", [(W(9, 18), "laugh")]),
  env=MC(TABLE), crowds=[ROAD], extent=18, sfx=[fx("crowd_gasp", word=W(9, 18), gain=-12)])
S(9, 17, CAM_DX(3.2, "push", 0.2, 38), [dx("deadpan", talk=[W(9, 17), W(9, 21)])], env=MC(TABLE), extent=10)
S(10, 0, cam([20.2, 4.4, 5.8], [21.0, 3.9, 9.6], "push", 0.25, fov=38), [A("jasper", [21.0, 9.6], 180, "neutralTalk", clips=[("nod", W(10, 1))], prop="phone")],
  env=MC(TABLE), crowds=[ROAD], extent=12)
S(10, 3, cam([86.0, 4.0, -4.0], [80.0, 3.6, -9.2], "static", fov=42),
  [A("dex", [80.0, -9.2], 60, "deadpan", blink=False), A("kid3", [88.5, -13.0], -60, "laugh", clips=[("castForward", W(10, 3))])],
  [props([ball(87.6, 4.2, -12.4, 0.55, "#d8443a", {"to": [80.3, 3.75, -8.9], "f0": 2, "f1": Wf(W(10, 5))})])], extent=16,
  sfx=[fx("transition"), fx("whoosh_quick", at=2), fx("pop_b", word=W(10, 5), gain=-2)], shake=SHAKE(10, 5, 2.4, 8))
S(10, 7, cam([81.6, 4.0, -5.0], [80.0, 3.7, -9.2], "push", 0.3, fov=38), [A("dex", [80.0, -9.2], 20, "deadpan", blink=False)],
  [props([ball(80.6, 0.55, -7.6, 0.55, "#d8443a")])], extent=10)
S(11, 0, CAM_DG(3.2, "push", 0.35), [dg("angryTalk", [(W(11, 4), "smug")], talk=[W(11, 0), W(11, 9)], clips=[("handUpQuick", W(11, 4))])], env=MC(TABLE), extent=10)
S(12, 0, CAM_DX(3.4), [dx("deadpan", talk=[W(12, 0), W(12, 11)], look_=[0, 0])], env=MC(TABLE), extent=10)
S(12, 8, CAM_DX(3.2, "push", 0.2, 36), [dx("deadpan", talk=[W(12, 8), W(12, 11)])], env=MC(TABLE), extent=10,
  sfx=[fx("riser_burst", word=W(12, 8), gain=-12)])
S(12, 12, cam([17.6, 6.4, -1.6], [21.6, 3.4, 8.6], "push", 0.15, fov=46), [dx("deadpan", talk=[W(12, 12), W(12, 25)])] + filmers("hollowShock", [(W(12, 16), "scream")]),
  env=MC(TABLE), crowds=[road("panic")], extent=18, sfx=[fx("crowd_gasp", word=W(12, 16), gain=-8)])
S(12, 19, CAM_DG(3.4), [dg("smug", [(W(12, 23), "laugh")])], env=MC(TABLE), extent=10)

# ================================================================ 13-18: "Do it." One inch. Two inches.
S(13, 0, CAM_DG(3.6, "push", 0.25), [dg("laugh", [(W(13, 6), "smug")], talk=[W(13, 6), W(13, 7)], clips=[("shrugOut", W(13, 5))])], env=MC(TABLE), extent=10)
S(14, 0, BEHIND_DX, [dg("smug"), dx("deadpan", clips=[("nod", W(14, 0))])], env=MC(TABLE), extent=12, sfx=[fx("clock_tick", at=0, gain=-10, dur=1.0)])
S(14, 2, BEHIND_DX, [dg("blank", [(W(14, 5), "hollowShock")]), dx("deadpan", ch="dex_inch")], env=MC(TABLE), lo=FLASH, extent=12,
  sfx=[fx("riser_burst", word=W(14, 5), gain=-6)])
S(14, 7, CAM_DG(2.8, "snap", 0.3, 38), [dg("hollowShock")], env=MC(TABLE), lo=FLASH, extent=10,
  shake=SHAKE(14, 7, 1.0, 12))
S(15, 0, CAM_DG(2.6, "push", 0.2, 38), [dg("hollowShock")], env=MC(TABLE), lo=FLASH, extent=10)
S(15, 4, CAM_DG(2.4, "static", fov=38), [dg("hollowShock", ch="debate_crack")], env=MC(TABLE), lo=FLASH, extent=10,
  sfx=[fx("ice_crack", word=W(15, 4), gain=-2)], shake=SHAKE(15, 4, 1.6, 8))
S(16, 0, cam([19.8, 4.3, 3.2], [20.4, 3.8, 0.5], "push", 0.25, fov=36), [dg("scream", ch="debate_crack")],
  [{"type": "embers", "count": 90, "box": [1.2, 1.4, 1.2], "centre": [20.4, 4.2, 0.6], "size": 0.14, "gain": 2.6}], env=MC(TABLE), lo=FLASH, extent=10,
  sfx=[fx("riser_burst", word=W(16, 2), gain=-10), fx("hiss", word=W(16, 4), gain=-6)], shake=SHAKE(16, 2, 1.4, 14))
S(17, 0, cam([21.0, 4.8, 1.4], [21.0, 4.0, 8.8], "push", 0.2, fov=44), filmers("hollowShock"), env=MC(TABLE), crowds=[road("panic")],
  lo=FLASH, extent=18)
S(17, 4, cam([21.0, 4.8, 1.4], [21.0, 4.0, 8.8], "static", fov=44), filmers("hollowShock"), env=MC(TABLE), lo=BLACK, extent=18,
  sfx=[fx("pop_c", word=W(17, 4), gain=-4)])
S(18, 0, BEHIND_DX, [dg("hollowShock", ch="debate_crack"), dx("deadpan", ch="dex_two")], env=MC(TABLE), lo=post(exposure=3.0), extent=12,
  sfx=[fx("riser_burst", at=0, gain=-4)], shake=SHAKE(18, 1, 2.0, 12))
S(18, 2, cam([12.0, 4.6, 11.0], [15.6, 2.4, 3.6], "push", 0.2, fov=42),
  [A("debate_crack", GROUND, ("cam", 0), "blank", clips=HELD("hugKnees"), y=-1.5)], env=MC(TABLE), crowds=[road("stunned")],
  extent=14, sfx=[fx("crowd_gasp", word=W(18, 5), gain=-10)])
S(18, 10, cam([14.0, 1.1, 8.4], [15.6, 2.7, 3.6], "push", 0.25, fov=40),
  [A("debate_crack", GROUND, ("cam", 0), "dotSmile", [(W(18, 12), "happyArcs")], clips=HELD("hugKnees"), y=-1.5, talk=[W(18, 10), W(18, 13)], look_=[0.03, -0.04])],
  env=MC(TABLE), extent=8)

# ================================================================ 19-20: the Huss callback; walking home
S(19, 0, cam([17.4, 1.1, 8.2], [15.6, 2.7, 3.6], "push", 0.2, fov=40),
  [A("debate_crack", GROUND, ("cam", 0), "worried", clips=HELD("hugKnees"), y=-1.5, talk=[W(19, 0), W(19, 5)], look_=[0.02, -0.05])], env=MC(TABLE), extent=8)
S(19, 6, cam([15.2, 2.0, 2.8], [17.4, 3.9, 4.6], "push", 0.2, fov=44),
  [A("dex", [17.4, 4.6], ("cam", 0), "deadpan", [(W(19, 11), "smug")], talk=[W(19, 6), W(19, 15)], look_=[0, 0.04])], env=MC(TABLE), extent=10)
S(20, 0, cam([21.0, 4.6, 14.0], [21.0, 3.6, 4.0], "push", 0.2, fov=44),
  [A("dex", [21.0, 3.6], 0, "deadpan", path=[{"f": 0, "pos": [21.0, 3.6]}, {"u": 1, "pos": [21.0, 9.0]}])], env=MC(TABLE),
  crowds=[kids([12, 7.0, 18.5, 13.5], 12, 90, "stunned", 0, 4), kids([23.5, 7.0, 30, 13.5], 12, -90, "stunned", 0, 5)], extent=18)
S(20, 9, cam([-14.0, 4.4, 13.0], [-14.0, 3.4, 2.0], "static", fov=46),
  [A("dex", [-8.0, 2.0], -90, "grittedAngry", clips=NODS(20, (9, 10, 11)), path=[{"f": 0, "pos": [-8.0, 2.0]}, {"u": 1, "pos": [-20.0, 2.0]}])],
  look=NIGHT, crowds=[kids([-40, 26, 0, 31], 24, 0, "cheer", 0, 7, cheer=1.0)], extent=30,
  sfx=[fx("transition"), fx("crowd_cheer", at=0, gain=-20, dur=3)])

# ================================================================ 21-23: the new sign; the twist; picture day
S(21, 0, cam([11.5, 4.6, 15.0], [18.0, 3.4, 5.0], "push", 0.15, fov=44),
  [A("debate_crack", [22.0, 3.0], -40, "worried", prop="sack", path=[{"f": 0, "pos": [22.0, 3.0]}, {"u": 1, "pos": [15.0, 8.5]}])],
  env=MC(SIGN2), look=NIGHT, extent=24, sfx=[fx("transition"), fx("crickets", at=0, gain=-14, dur=2.5)])
S(21, 7, cam([23.0, 2.6, 10.4], [24.2, 3.0, 1.6], "push", 0.2, fov=40), [], env=MC(SIGN2), look=NIGHT, extent=12, sfx=[fx("pop_soft", word=W(21, 11), gain=-6)])
S(22, 0, cam([60.4, 4.3, 4.2], [60.0, 3.9, 7.5], "push", 0.25, fov=38), [A("jasper", CLASS_JAS, 180, "neutralTalk", [(W(22, 2), "smug")], clips=SAT(), y=KID_SIT, talk=[W(22, 0), W(22, 3)])],
  env=ROOMS, extent=10, sfx=[fx("transition")])
S(22, 4, cam([60.3, 4.0, -1.0], [60.0, 3.9, 2.5], "push", 0.25, fov=38), [A("dex", CLASS_DEX, 180, "deadpan", [(W(22, 9), "blank")], clips=SAT(), y=KID_SIT, look_=[0, 0])],
  env=ROOMS, extent=10)
S(22, 12, cam([60.0, 5.4, -6.0], [60.0, 3.6, 4.5], "push", 0.2, fov=46),
  [A("dex", CLASS_DEX, 180, "deadpan", clips=SAT(), y=KID_SIT), A("jasper", CLASS_JAS, 180, "hollowShock", clips=SAT(), y=KID_SIT),
   A("kid1", [54, 2.5], 160, "hollowShock", clips=SAT(), y=KID_SIT), A("kid4", [66, 2.5], -160, "worried", clips=SAT(), y=KID_SIT),
   A("kid3", [66, 7.5], -160, "hollowShock", clips=SAT(), y=KID_SIT), A("mira", [54, 7.5], 160, "nervous", clips=SAT(), y=KID_SIT)], env=ROOMS, extent=18)
S(23, 0, cam([16.0, 4.6, 11.0], [18.0, 3.4, 1.0], "push", 0.2, fov=40), [], env=MC(PDAY), extent=14, sfx=[fx("transition"), fx("camera_shutter", word=W(23, 3), gain=-4)])
S(23, 4, cam([14.6, 4.8, 6.4], [13.8, 4.4, 1.8], "push", 0.3, fov=38),
  [A("photographer", [13.8, 1.8], 10, "neutralTalk", [(W(23, 9), "angryTalk")], clips=[("handUpQuick", W(23, 9))], talk=[W(23, 9), W(23, 10)])], env=MC(PDAY), extent=10)
S(23, 10, cam([18.6, 3.9, 6.2], [18.4, 3.6, 1.0], "snap", 0.4, fov=36), [A("dex", [18.4, 1.0], 0, "hollowShock", blink=False)], env=MC(PDAY), extent=10,
  sfx=[fx("riser_fear", word=W(23, 10), gain=-8)], shake=SHAKE(23, 10, 1.2, 10))

# ---- post: camera tracking now that shot lengths are known
END_HOLD = 40
cues = [FR(s["cue"]) for s in shots] + [round(WJ["speech_end"] * 30) + END_HOLD]
for i, s in enumerate(shots):
    n = cues[i + 1] - cues[i]
    c = s["camera"]
    if "track" in c:
        dx_, dz = c.pop("track"); last = c["keys"][-1]
        last["pos"] = [round(last["pos"][0] + dx_ * n, 2), last["pos"][1], round(last["pos"][2] + dz * n, 2)]
        last["target"] = [round(last["target"][0] + dx_ * n, 2), last["target"][1], round(last["target"][2] + dz * n, 2)]
        for k in c["keys"]: k["ease"] = "linear"
# ---- every face alive: a second expression halfway through any shot that has only one
wc = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (wc[i] + wc[i + 1]) // 2
    for a in s["actors"]:
        if a.get("blink") is False: continue
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and wc[i + 1] - wc[i] > 3:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
        a["blink"] = True
# ---- one transition sound per change of place, not per cut
place = lambda s: (s["look"], s["setParams"]["file"])
for i in range(1, len(shots)):
    if place(shots[i]) == place(shots[i - 1]) and "sfx" in shots[i]:
        shots[i]["sfx"] = [x for x in shots[i]["sfx"] if x["type"] != "transition"]
        if not shots[i]["sfx"]: del shots[i]["sfx"]
assert all(wc[i] < wc[i + 1] for i in range(len(shots))), [(shots[i]["id"], wc[i], wc[i + 1]) for i in range(len(shots)) if wc[i] >= wc[i + 1]]

story = {"audio": "audio/mask-off.wav", "names": ["Dex", "Dex.", "Dex's", "Debate", "Guy", "Guy's", "Huss.", "Huss,"],
         "sfx": [], "endHoldFrames": END_HOLD, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
