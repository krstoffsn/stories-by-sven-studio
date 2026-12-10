# "Golden Mic" (2026-12-08): story.json from script.txt, words.json and the cast in make_preview.py.
#   cd projects/golden-mic && python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/golden-mic)
# Places: the town from above (the mic floating over it), the park pavilion = Shout-Off stage (day and night), the
# school lunch yard, Main Street at the Corner Mart (the wet bench), the bakery cafe sidewalk ("a room"), the school
# lawn, Ezra's bedroom at night.
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util   # every project's file is called make_preview: load this one under its own name
_sp = importlib.util.spec_from_file_location("gm_preview", os.path.join(HERE, "make_preview.py")); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
premium, box, cyl, sign, mic, ring, stage, WET, PAV, STAGE_Y = _m.premium, _m.box, _m.cyl, _m.sign, _m.mic, _m.ring, _m.stage, _m.WET, _m.PAV, _m.STAGE_Y

LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off
WT = json.load(open(os.path.join(HERE, "words.json")))["words"]
assert len(WT) == NW, (len(WT), NW)
FR = lambda w: round(WT[w]["t"] * 30)
def Wf(w, d=0): return {"__w": w, "d": d}   # a frame given by a word; resolved to the shot's local frame

def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "blank": "worried", "deadpan": "blank", "angryFrown": "grittedAngry", "sly": "smug"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), talk=None, prop=None, y=None, look_=None, path=None, idle=None, text=None, glow=None):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "walk", "at": -1000}] if path else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if text: a["propText"] = text
    if glow is not None: a["propGlow"] = glow
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    if idle is not None: a["idle"] = idle
    return a
HELD = lambda c: [(c, -0)]   # a pose held from the first frame (pass as clips=)
def back(p, d, speed=0.2, pre=60): return [round(p[0] - d[0] * speed * pre, 2), round(p[1] - d[1] * speed * pre, 2)]
def stroll(p0, d, speed=0.2, pre=60): return [{"f": -pre, "pos": list(p0)}, {"speed": speed, "dir": d, "pre": pre}]

def cam(p, t, move="push", amt=0.3, fov=47, lat=1.2, track=None):
    p, t = list(p), list(t)
    d = [t[i] - p[i] for i in range(3)]
    side = [d[2], 0, -d[0]]; n = math.hypot(side[0], side[2]) or 1; side = [side[0] / n, 0, side[2] / n]
    if move == "push": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * amt + side[i] * lat for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "pull": k = [{"u": 0, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "linear"}, {"u": 1, "pos": p, "target": t, "ease": "linear"}]
    elif move == "whip":
        t0 = [t[i] + side[i] * 9 for i in range(3)]
        k = [{"f": -6, "pos": p, "target": t0}, {"f": 0, "pos": p, "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * 0.15 for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "tilt": k = [{"u": 0, "pos": p, "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": p, "target": [t[0], t[1] + amt, t[2]], "ease": "easeInOutSine"}]
    elif move == "crane": k = [{"u": 0, "pos": [p[0], p[1] + amt * 30, p[2]], "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": p, "target": t, "ease": "easeInOutSine"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.08 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if track: c["track"] = track
    return c
HEAD = {"brock": 4.4, "tilly": 3.05, "ezra": 3.7, "ruby": 3.6, "cardKid": 3.75}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def near(pos, ch, d=(0, 8), up=0.5, low=-0.3, y=0):
    """camera d = (dx, dz) from an actor; aimed a little below the head so the face sits in the upper half of the frame"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]
def props(items): return {"type": "props", "items": items}
def kids(area, n, facing, mood="calm", walk=0.0, seed=1, keep=(), cheer=None):
    d = {"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": [list(k) for k in keep]}
    if cheer is not None: d["cheer"] = cheer
    return d
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d

# ---- scenes
SC = lambda set_, sp, mood, base=None: dict(set=set_, setParams=sp, mood=mood, base=base)
ET = {"duvet": "#2a9a9a", "print": "#f0c04a", "pillow": "#f0c04a", "rug": ["#2a9a9a", "#f4efe6"], "poster": "planet", "lights": True}   # Ezra: teal and mustard
EZRA_N = SC("modernHome", {"room": "bedroom", "sneakers": "none", "theme": ET, "night": True}, "night", "inNight")
DAY = SC("suburb", {}, "day"); CLOSE = SC("suburb", {}, "close"); NIGHT = SC("suburb", {"night": True}, "night")
LUNCH = SC("suburb", {"lunch": True}, "day"); LUNCHC = SC("suburb", {"lunch": True}, "close")

# ---- places
BS = [-115, -41.5]                          # Brock on the stage (y STAGE_Y), facing the crowd (+Z)
EZ, RU = [-117.6, -31.6], [-114.9, -31.4]   # Ezra and Ruby in the front row at the finale
def park_crowd(mood="calm", seed=3, cheer=None, n=70, keep=()):
    k = [[-115, -35, 3.0], [EZ[0], EZ[1], 2.0], [RU[0], RU[1], 2.0], [-104.5, -38.5, 2.2]] + [list(x) for x in keep]
    return kids([-133, -34, -97, -17], n, 180, mood, 0, seed, k, cheer)
STAGE_D, STAGE_N = stage(False), stage(True)
ONSTAGE = lambda: [A("cardKidA", [-120.5, -42.6], 30, "hollowShock", y=STAGE_Y), A("cardKidB", [-109.6, -42.8], -30, "worried", y=STAGE_Y)]
TOWN_MIC = [18, 30, -18]
X = 118                                      # school lawn / lunch yard
T2 = [129, -20]; SERVE = [130.5, -35.2]
TABLES = [[92, -24], [106, -20], [129, -20], [143, -24], [92, -36], [143, -36]]
TKEEP = [[tx, tz, 5.2] for tx, tz in TABLES] + [[130.5, -33, 5.5]]
BROC = lambda tx, tz: [box(tx + dx, 2.5, tz + dz, 1.8, 0.1, 1.2, "#e8a03a") for dx, dz in ((-2, 0.4), (2.2, -0.5))] + \
                      [cyl(tx + dx + 0.25 * j, 2.75, tz + dz, 0.12, 0.35, "#8ac05a") for dx, dz in ((-2, 0.4), (2.2, -0.5)) for j in (-1, 0, 1)] + \
                      [box(tx + dx + 0.25 * j, 3.0, tz + dz, 0.32, 0.26, 0.32, "#3a8a3a") for dx, dz in ((-2, 0.4), (2.2, -0.5)) for j in (-1, 0, 1)]
BROC_ALL = sum((BROC(tx, tz) for tx, tz in TABLES[:4]), [])
PIZZA = lambda tx, tz: [box(tx + dx, 2.5, tz + dz, 1.8, 0.1, 1.2, "#e8a03a") for dx, dz in ((-2, 0.4), (2.2, -0.5))] + \
                       [box(tx + dx, 2.62, tz + dz, 1.1, 0.12, 0.8, "#f2c050") for dx, dz in ((-2, 0.4), (2.2, -0.5))] + \
                       [box(tx + dx + 0.25 * j, 2.7, tz + dz + 0.1 * j, 0.18, 0.04, 0.18, "#d8402c") for dx, dz in ((-2, 0.4), (2.2, -0.5)) for j in (-1, 1)]
PIZZA_ALL = sum((PIZZA(tx, tz) for tx, tz in TABLES[:4]), [])
NO_BROC = sign([X + 12.3, 2.5, -31.4], ["NO BROCCOLI", "(BY LAW)"], (3.8, 1.6), bg="#f8f6ee", ink="#c42a26", border="#c42a26", post=1.7)
CAL = sign([X - 1, 5.0, -33.0], ["MON TUE WED THU", "SAT SAT SUN"], (8.4, 3.0), bg="#f8f6ee", ink="#2a3a8a", border="#f4c43a", post=2.4)
RULES = sign([-104.5, 3.6, -38.5], ["THE GOLDEN MIC", "Keep it: 1 week", "Laws last: 1 year"], (5.6, 3.2), yaw=-25, bg="#2f5a3e", ink="#f4f0e0", border="#f4c43a", font="marker", post=2.0)
CAFE = [-38, -11]                            # the bakery sidewalk (tables at x -45 / -32, z -14.8)
EZ_C, RU_C = [-37.2, -10.4], [-34.9, -10.6]
CLAPPERS = [("townieA", [-44.6, -11.0]), ("townieB", [-41.6, -10.2]), ("cardKidA", [-31.0, -10.8]), ("okafor", [-28.2, -10.0])]
SH = [40, -14.6]                             # the wet bench in front of the Corner Mart
LAWN = lambda seed=4, n=16, mood="calm", walk=0.3: kids([X - 30, -46, X + 30, -40], n, 0, mood, walk, seed)
EZ_L, RU_L, TI_L = [X - 1.4, -27], [X + 1.2, -27.4], [X + 4.2, -26.2]
STAND, DESK = [-1.8, -6.2], [9.6, -6.4]      # Ezra's bedroom
B_WIDE2 = ([1.0, 5.4, 8.5], [-3.6, 3.2, -7.4])

shots = []
def resolve(o, cue):
    if isinstance(o, dict):
        if "__w" in o:
            v = FR(o["__w"]) - FR(cue) + o["d"]
            return round(o["f0"] + (v - o["f0"]) * o["k"]) if "k" in o else v
        return {k: resolve(v, cue) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, cue) for v in o]
    return o
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, crowds=(), shake=None, macro=False, bloom=None):
    sc = dict(scene); mood, base = sc.pop("mood"), sc.pop("base")
    k0 = camera["keys"][0] if camera["keys"][0].get("f") != -6 else camera["keys"][1]
    p, t = k0["pos"], k0["target"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    lo = premium(p, t, mood, base)
    if mood == "night": lo["post"]["bloom"]["strength"] = 0.3 if base == "inNight" else 0.5
    if mood == "night" and (math.dist(p, t) < 9 or base == "inNight"):   # stage string lights: a warm face key so light skin stays light (blue key read as brown)
        lo["lights"]["key"].update(color="#ffe2c4", intensity=2.4); lo["lights"]["fill"].update(color="#ffd0a0", intensity=1.3)
        if base == "inNight": lo["lights"]["fill"]["intensity"] = 2.2; lo["lights"]["hemi"]["intensity"] = lo["lights"]["hemi"].get("intensity", 1) * 1.4
    if macro: lo["post"]["ao"] = {"radius": 0.4, "intensity": 0.9}; lo["post"]["bloom"]["strength"] = min(lo["post"]["bloom"]["strength"], 0.2)
    if bloom is not None: lo["post"]["bloom"]["strength"] = bloom
    cue = W(line, off)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, **sc, "look": "DAY_SUN", "lookOverrides": lo, "actors": [resolve(dict(a), cue) for a in actors],
         "camera": resolve(camera, cue), "shadow": {"focus": [t[0], 0, t[2]], "extent": extent or max(14, min(90, math.dist(p, t) * 1.6))}, "motionBlur": "auto"}
    if vfx: s["vfx"] = resolve(list(vfx), cue)
    if crowds: s["crowds"] = list(crowds)
    if shake: s["camera"]["shake"] = resolve(shake, cue)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append(fx("whoosh_air", at=0, lead=0.15))
    if sx: s["sfx"] = resolve(sx, cue)
    shots.append(s)
LAW = lambda line, off, pos, r=50, **k: ring(pos, start=Wf(W(line, off)), radius=r, **k)   # a law taking effect: the gold ring + a chime
CHIME = lambda line, off: fx("bell_pop", word=W(line, off), gain=-6)
SHAKE = lambda line, off, amp=1.2, n=10: [{"f0": Wf(W(line, off)), "f1": Wf(W(line, off), n), "ampDeg": [amp, amp * 0.6], "mode": "alt", "decay": 0.6}]
def BK(face="smug", faces=(), **k): return A("brock", BS, ("cam", 0), face, faces, y=STAGE_Y, **k)   # Brock on the stage, facing the camera
def BKM(face="smug", faces=(), **k): return BK(face, faces, prop="microphone", **k)

# ================================================================ 1-2: the rule, the villain, the problem (0-9 s)
S(1, 0, DAY, cam([-30, 52, 96], TOWN_MIC, "push", 0.25, fov=50), [], [mic(TOWN_MIC, 9, sparkle=26, glow=1.4), ring([18, 0.6, -18], start=6, radius=130, rings=3)], extent=120,
  sfx=[fx("riser_burst", at=0, lead=0.4, gain=-10), fx("bell_pop", at=8, gain=-4)])
S(1, 3, DAY, cam([-106, 9.5, -12], [-115, 9.5, -42], "push", 0.35, fov=44, lat=0.6), [], STAGE_D + [mic([-115, 13.5, -41.5], 1.8, sparkle=16, glow=1.3)],
  crowds=[park_crowd(keep=[[-108, -17, 7], [-110, -24, 5]])], extent=40, sfx=[fx("transition")])
S(1, 8, CLOSE, cam(*near(BS, "brock", (-3.6, 9.4), y=STAGE_Y), "push", 0.3), [BKM("smug", clips=[("micUp", W(1, 7))], talk=[W(1, 8), W(1, 13)], glow=0.7)],
  STAGE_D + [LAW(1, 12, [-115, 3.0, -41.5], 30)], extent=14, sfx=[CHIME(1, 12)])
S(2, 0, DAY, cam([-109, 11, -12], [-115, 5.5, -42], "push", 0.25, fov=48), [BKM("smug", [(W(2, 5), "happyArcs")], clips=[("castUpBoth", W(2, 5))])] + ONSTAGE(),
  STAGE_D, crowds=[park_crowd("cheer", 5, 0.5, keep=[[-109, -14, 7], [-111, -21, 6], [-112.5, -27, 4]])], extent=50, sfx=[fx("crowd_cheer", word=W(2, 5), gain=-14, dur=1.6)])
S(2, 7, LUNCHC, cam([X + 12.3, 3.5, -20.4], [X + 12.3, 2.1, -31.4], "push", 0.25, fov=44), [A("cardKidB", [X + 12.3, -32.6], ("cam", 0), "hollowShock", [(W(2, 11), "bigHappy")])],
  [NO_BROC], extent=16, sfx=[fx("transition"), CHIME(2, 9)])
S(2, 12, CLOSE, cam(*near([X - 1.4, -27], "ezra", (0.6, 6.4)), "push", 0.35, lat=0), [A("ezra", [X - 1.4, -27], ("cam", 0), "neutralTalk", [(W(2, 15), "scream"), (W(2, 17), "hollowShock")], idle=False)],
  crowds=[LAWN(4)], extent=12, sfx=[fx("transition"), fx("click", word=W(2, 15))])

# ================================================================ 3-4: the Shout-Off, Tilly's menu, two Saturdays
S(3, 0, DAY, cam([-105, 12, -10], [-115, 5.5, -42], "push", 0.3, fov=46), [], STAGE_D + [RULES], crowds=[park_crowd("calm", 6, keep=[[-106, -14, 7], [-108, -20, 6], [-110, -26, 4.5], [-111, -31, 3.5]])], extent=50, sfx=[fx("transition")])
S(3, 7, CLOSE, cam([-113.6, 6.4, -35.6], [-115, 5.6, -41.5], "push", 0.3, fov=40),
  [A("tilly", BS, ("cam", 0), "bigHappy", [(W(3, 11), "neutralTalk")], y=STAGE_Y, prop="micCard", text="LUNCH MENU|Friday:|Pizza Saturday", clips=[("micUp", W(3, 11))], talk=[W(3, 12), W(3, 20)], glow=1.2)],
  STAGE_D, extent=14)
S(3, 14, CLOSE, cam([-115.5, 7.0, -33.6], [-115.3, 5.3, -41.2], "push", 0.25, fov=36, lat=0),
  [A("tilly", BS, ("cam", 0), "neutralTalk", y=STAGE_Y, prop="micCard", text="LUNCH MENU|Friday:|Pizza Saturday", clips=HELD("micUp"), talk=[W(3, 14), W(3, 20)], glow=1.2)],
  STAGE_D + [LAW(3, 19, [-115, 4.0, -41.0], 14)], macro=True, extent=8, sfx=[CHIME(3, 19)])
S(3, 21, LUNCH, cam([X - 1, 5.6, -14], [X - 1, 4.4, -33], "push", 0.3, fov=46), [A("cardKidA", [X - 3.4, -26], ("cam", 0), "laugh")], [CAL], extent=16,
  sfx=[fx("transition"), fx("pop_c", word=W(3, 24))])
S(3, 26, LUNCHC, cam([T2[0] + 0.2, 5.4, T2[1] + 14], [T2[0] + 0.2, 3.4, T2[1] + 2], "push", 0.25, fov=42),
  [A("cardKidB", [T2[0] - 0.9, T2[1] + 3.2], ("cam", 0), "bigHappy", prop="pizza", clips=[("handUpQuick", W(3, 30))]), A("townieB", [T2[0] + 1.4, T2[1] + 2.4], ("cam", -15), "laugh", prop="pizza")],
  [props(PIZZA_ALL)], crowds=[kids([96, -40, 140, -17], 22, 180, "cheer", 0, 13, TKEEP + [[T2[0], T2[1] + 3, 4]])], extent=18, sfx=[fx("chewing", word=W(3, 31), gain=-8)])
S(4, 0, CLOSE, cam([-111.4, 5.0, -33.4], [-113.9, 4.0, -41.0], "push", 0.2, fov=40, lat=0.2), [], STAGE_D + [mic([-115, 4.6, -41.5], 0.9, sparkle=12, glow=1.2), sign([-113.2, 3.3, -40.4], ["1 WEEK"], (1.8, 0.8), yaw=-30, bg="#f4c43a", ink="#2a3a8a")],
  macro=True, extent=10, sfx=[fx("transition"), fx("pop_soft", word=W(4, 6))])
S(4, 8, CLOSE, cam([-97.6, 5.0, -25.0], [-104.5, 3.6, -38.5], "push", 0.3, fov=38), [], STAGE_D + [RULES], crowds=[park_crowd("calm", 6, keep=[[-100, -29, 4], [-98.5, -25.5, 3.5]])], extent=14, sfx=[fx("pop_c", word=W(4, 10))])

# ================================================================ 5-6: Brock wins by shouting, the mic floats down
S(5, 0, DAY, cam([-111, 8, -22], [-115, 6.2, -42], "push", 0.25, fov=46), [BK("scream", clips=[("armsUp", W(5, 6))])] + ONSTAGE(), STAGE_D,
  crowds=[park_crowd("stunned", 7)], extent=40, shake=SHAKE(5, 6, 1.6, 14), sfx=[fx("transition"), fx("riser", word=W(5, 6), lead=0.6, gain=-12)])
S(5, 6, CLOSE, cam(*near(BS, "brock", (-0.6, 5.6), y=STAGE_Y), "push", 0.4, lat=0), [BK("scream", talk=[W(5, 6), W(5, 9)], clips=HELD("armsUp"), idle=False)], STAGE_D,
  extent=10, shake=SHAKE(5, 7, 2.0, 16), sfx=[fx("crowd_gasp", word=W(5, 8), gain=-10)])
S(6, 0, DAY, cam([-110.5, 5.6, -31], [-115, 8.4, -42], "push", 0.2, fov=50), [BK("hollowShock", [(W(6, 4), "bigHappy")], clips=HELD("castUpBoth"))] + ONSTAGE(),
  STAGE_D + [mic(None, 1.5, sparkle=18, glow=1.4, path=[{"f": 0, "pos": [-115, 18, -41.5]}, {"f": Wf(W(6, 5), 2), "pos": [-115, 8.4, -40.6]}])], crowds=[park_crowd("stunned", 7)], extent=34,
  sfx=[fx("whoosh_air", word=W(6, 2)), fx("pop_soft_in", word=W(6, 5))])
S(6, 6, CLOSE, cam(*near(BS, "brock", (0.8, 6.0), y=STAGE_Y), "push", 0.35, lat=0), [BKM("happyArcs", [(W(6, 8), "smug")], clips=[("micUp", W(6, 6))], glow=1.6)], STAGE_D, extent=10,
  sfx=[fx("pop_c", word=W(6, 9))], bloom=0.45)

# ================================================================ 7: broccoli is illegal (the town cheers, so does Ezra)
S(7, 0, CLOSE, cam(*near(BS, "brock", (-1.2, 6.4), y=STAGE_Y), "push", 0.35), [BKM("smug", clips=HELD("micUp"), talk=[W(7, 0), W(7, 2)], glow=1.4)], STAGE_D + [LAW(7, 2, [-115, 3.0, -41.5], 30)],
  extent=12, sfx=[CHIME(7, 2)])
S(7, 3, LUNCH, cam([X - 4, 9, -6], [X + 2, 2.6, -26], "push", 0.2, fov=54), [A("cardKidB", [X + 2, -22.6], ("cam", 0), "bigHappy", clips=HELD("cheerLoop"))],
  [props(BROC_ALL), NO_BROC, ring([X, 0.4, -26], start=-6, radius=70)], crowds=[kids([96, -40, 140, -17], 26, 180, "cheer", 0, 13, TKEEP, cheer=0.8)], extent=40,
  sfx=[fx("transition"), fx("crowd_cheer", word=W(7, 4), gain=-10, dur=2.4)])
S(7, 7, LUNCHC, cam(*near([X + 6.4, -27], "ezra", (1.4, 7.4)), "push", 0.3), [A("ezra", [X + 6.4, -27], ("cam", 0), "bigHappy", clips=HELD("cheerLoop")), A("ruby", [X + 8.6, -27.6], ("cam", -20), "laugh", clips=HELD("cheerLoop"))],
  crowds=[kids([96, -40, 140, -17], 26, 180, "cheer", 0, 13, TKEEP + [[X + 7, -27, 4]], cheer=0.8)], extent=14)
S(7, 10, LUNCHC, cam(*near([X + 6.4, -27], "ezra", (0.4, 5.4)), "push", 0.4, lat=0), [A("ezra", [X + 6.4, -27], ("cam", 0), "nervous", [(W(7, 12), "mouthSmall")], clips=[("shrugOut", W(7, 11))])],
  crowds=[kids([96, -40, 140, -17], 20, 180, "cheer", 0, 13, TKEEP + [[X + 7, -27, 4]])], extent=10)

# ================================================================ 8-9: wet paint for nine days, the gold banana
b8 = back([31.6, -10.6], [1, 0], 0.13, 30)
S(8, 0, DAY, cam([24, 4.6, 0], [31, 3.6, -11], "hold", fov=46, track=[0.13, 0]), [A("brock", b8, 90, "smug", path=stroll(b8, [1, 0], 0.13, 30), prop="microphone", glow=1.2)],
  WET, extent=24, sfx=[fx("transition")])
S(8, 7, CLOSE, cam([34.4, 4.8, 0.4], [34.4, 3.4, -12.0], "push", 0.25, fov=44), [A("brock", [33.6, -9.0], ("cam", -10), "neutralTalk", clips=[("micUp", W(8, 8))], talk=[W(8, 9), W(8, 11)], prop="microphone", glow=1.3)],
  WET + [LAW(8, 10, [33.4, 0.4, -11], 24)], extent=14, sfx=[CHIME(8, 10)])
S(8, 11, CLOSE, cam([40.8, 5.2, -1.0], [41.4, 3.6, -13.6], "push", 0.25, fov=44), [A("okafor", [42.0, -12.2], ("cam", -10), "deadpan", [(W(8, 15), "blank")])],
  WET + [sign([47.6, 3.6, -15.9], ["DAY 9"], (2.2, 1.0), bg="#f8f6ee", ink="#c42a26", border="#c42a26")], extent=14, sfx=[fx("drip", word=W(8, 14), gain=-4)])
S(9, 0, CLOSE, cam([34.9, 5.2, 1.4], [34.9, 3.8, -11.5], "push", 0.2, fov=50),
  [A("okafor", [36.6, -11.8], -90, "grittedAngry", clips=[("reachForward", W(9, 4))]), A("brock", [33.2, -11.2], 90, "smug", prop="microphone", glow=1.2)], WET, extent=16,
  sfx=[fx("whoosh_quick", word=W(9, 5))])
S(9, 8, CLOSE, cam(*near([36.6, -11.8], "okafor", (-1.4, 6.8)), "push", 0.3), [A("okafor", [36.6, -11.8], ("cam", 0), "hollowShock", prop="banana", clips=HELD("holdUp"))], WET, extent=12,
  sfx=[fx("pop_b", word=W(9, 16))])
S(9, 18, CLOSE, cam(*near([36.6, -11.8], "okafor", (1.0, 5.6)), "push", 0.35, lat=0), [A("okafor", [36.6, -11.8], ("cam", 0), "deadpan", prop="banana", clips=HELD("holdUp"))], WET, extent=10)

# ================================================================ 10-12: Tuesday, the clapping law, the ice creams, the silence
b10 = back([-31, -10.4], [-1, 0], 0.12, 30)
CLAP = lambda word: [A(c, p, yaw_to(p, [-33, -10.4]), "bigHappy" if i % 2 else "nervous", clips=[("clapLoop", word)], talk=[W(10, 7), W(10, 9)] if i == 1 else None) for i, (c, p) in enumerate(CLAPPERS)]
S(10, 0, DAY, cam([-24, 5.2, 2.0], [-34, 3.8, -11], "hold", fov=50, track=[-0.12, 0]), [A("brock", b10, -90, "smug", path=stroll(b10, [-1, 0], 0.12, 30), prop="microphone", glow=1.2)] + CLAP(W(10, 5)),
  [LAW(10, 2, [-31, 0.4, -10.4], 40)], extent=30, sfx=[fx("transition"), CHIME(10, 3), fx("crowd_cheer", word=W(10, 5), gain=-14, dur=2.2)])
S(10, 6, CLOSE, cam(*near([-41.6, -10.2], "townieB", (1.6, 6.4)), "push", 0.3), [A("townieB", [-41.6, -10.2], ("cam", 0), "nervous", clips=[("clapLoop", -0)], talk=[W(10, 7), W(10, 9)])],
  extent=12)
S(10, 10, CLOSE, cam([-30, 3.4, -3.6], [-33.4, 4.2, -10.4], "push", 0.3, fov=42), [A("brock", [-33.4, -10.4], ("cam", 20), "smug", [(W(10, 12), "happyArcs")], prop="microphone", glow=1.2)], extent=12)
S(11, 0, DAY, cam([-36.4, 4.4, 0.4], [-36.6, 3.4, -10.6], "push", 0.25, fov=46),
  [A("ezra", EZ_C, ("cam", 0), "deadpan", prop="iceCreams", clips=HELD("cardUp")), A("ruby", RU_C, ("cam", -15), "worried", clips=[("clapLoop", -0)])] + CLAP(-0)[:2], extent=16,
  sfx=[fx("crowd_cheer", at=0, gain=-16, dur=1.4)])
S(11, 4, CLOSE, cam([-36.6, 3.6, -5.4], [-37.2, 2.9, -10.4], "push", 0.3, fov=32, lat=0), [A("ezra", EZ_C, ("cam", 0), "deadpan", prop="iceCreams", clips=HELD("cardUp"))], macro=True, extent=8,
  sfx=[fx("pop_soft", word=W(11, 8))])
S(11, 11, CLOSE, cam(*near(RU_C, "ruby", (-1.0, 6.0)), "push", 0.3), [A("ruby", RU_C, ("cam", 0), "dotSmile", [(W(11, 13), "bigHappy")]), A("ezra", EZ_C, 70, "dotSmile", prop="iceCreams", clips=HELD("cardUp"))],
  extent=12)
b12 = [-30.0, -10.2]
S(12, 0, CLOSE, cam([-36.6, 2.4, -4.6], [-31.6, 4.4, -10.3], "hold", fov=52), [A("brock", b12, -90, "smug", path=[{"u": 0, "pos": b12}, {"u": 1, "pos": [-33.0, -10.3]}], prop="microphone", glow=1.2)],
  extent=14, sfx=[fx("riser_fear", word=W(12, 0), gain=-12, lead=0.5)])
S(12, 5, CLOSE, cam(*near([-33.2, -10.3], "brock", (-2.6, 6.0)), "push", 0.3), [A("brock", [-33.2, -10.3], -80, "smug", clips=[("micUp", W(12, 6))], prop="microphone", glow=1.3)], extent=12)
S(12, 9, CLOSE, cam(*near([-33.2, -10.3], "brock", (-1.2, 5.4)), "push", 0.4, lat=0), [A("brock", [-33.2, -10.3], ("cam", 20), "angryTalk", clips=HELD("micUp"), talk=[W(12, 9), W(12, 16)], prop="microphone", glow=0.7)],
  [LAW(12, 16, [-33.2, 3.4, -10.3], 20, rings=3)], extent=10, sfx=[CHIME(12, 16)])
S(13, 0, CLOSE, cam(*near(EZ_C, "ezra", (0.4, 5.2)), "push", 0.15, lat=0), [A("ezra", EZ_C, ("cam", 0), "hollowShock", prop="iceCreams", clips=HELD("cardUp"), idle=False)],
  [ring([EZ_C[0], 3.0, EZ_C[1]], start=0, radius=10, rings=2, dur=14)], extent=8, shake=[{"f0": 0, "f1": 10, "ampDeg": [1.8, 1.0], "mode": "alt", "decay": 0.5}], sfx=[fx("click", at=0, gain=2)])
S(14, 0, CLOSE, cam(*near(EZ_C, "ezra", (-0.8, 5.8)), "push", 0.3, lat=0), [A("ezra", EZ_C, ("cam", 0), "blank", [(W(14, 1), "scream"), (W(14, 5), "hollowShock")], prop="iceCreams", clips=HELD("cardUp"))], extent=10)
S(14, 5, DAY, cam([-35.6, 4.6, -1.6], [-36.2, 3.4, -10.6], "push", 0.25, fov=44), [A("ezra", EZ_C, ("cam", 0), "hollowShock", prop="iceCreams", clips=HELD("cardUp")), A("ruby", RU_C, 230, "hollowShock"),
  A("brock", [-33.2, -10.3], -80, "laugh", prop="microphone", glow=1.2)], extent=14)

# ================================================================ 15-16: the cards, the baby voice, law six, Ruby reads his face
S(15, 0, CLOSE, cam(*near(EZ_L, "ezra", (0.8, 7.6), low=-0.9), "push", 0.25), [A("ezra", EZ_L, ("cam", 0), "dotSmile", prop="card", text="Hi Ruby!", clips=[("cardUp", W(15, 2))])], crowds=[LAWN(5)], extent=12,
  sfx=[fx("transition"), fx("pop_c", word=W(15, 4))])
S(15, 6, CLOSE, cam(*near([X + 3.6, -29.6], "brock", (-1.4, 6.4)), "push", 0.3), [A("brock", [X + 3.6, -29.6], ("cam", 0), "smug", [(W(15, 7), "happyArcs")], prop="microphone", glow=1.2)], crowds=[LAWN(5)], extent=12)
S(15, 9, DAY, cam([X + 1, 4.4, -18.6], [X + 1.4, 3.6, -28.4], "push", 0.25, fov=46),
  [A("brock", [X + 2.4, -29.6], -60, "laugh", prop="micCard", text="Pwease|stop", clips=[("micUp", W(15, 14))], talk=[W(15, 15), W(15, 23)], glow=1.3), A("ezra", EZ_L, 80, "worried")],
  crowds=[LAWN(5)], extent=16, sfx=[fx("whoosh_quick", word=W(15, 13))])
S(15, 24, CLOSE, cam(*near([X + 2.4, -29.6], "brock", (0.4, 5.2)), "push", 0.35, lat=0), [A("brock", [X + 2.4, -29.6], ("cam", 0), "laugh", prop="micCard", text="Pwease|stop", clips=HELD("micUp"), talk=[W(15, 24), W(15, 25)], glow=1.3)],
  extent=10, sfx=[fx("pop_b", word=W(15, 24))])
S(15, 26, DAY, cam([X, 6.4, -12], [X, 3.4, -34], "push", 0.2, fov=54), [A("cardKidB", [X - 2.2, -23.6], ("cam", 10), "laugh"), A("townieB", [X + 2.4, -24.2], ("cam", -10), "laugh")],
  [LAW(15, 26, [X + 2.4, 0.4, -29.6], 50)], crowds=[LAWN(6, 24, "cheer")], extent=34, sfx=[CHIME(15, 26), fx("crowd_cheer", word=W(15, 27), gain=-12, dur=1.8)])
S(15, 30, CLOSE, cam(*near(EZ_L, "ezra", (-0.6, 7.2), low=-0.9), "push", 0.25, lat=0), [A("ezra", EZ_L, ("cam", 0), "sadClosed", [(W(15, 32), "deadpan")], prop="card", text="Pwease|stop", clips=HELD("cardUp"))], extent=10)
S(16, 0, CLOSE, cam(*near(RU_L, "ruby", (1.2, 6.2)), "push", 0.35), [A("ruby", RU_L, ("cam", 0), "angryFrown", [(W(16, 2), "deadpan")])], crowds=[LAWN(6, 20, "cheer")], extent=12)
S(16, 3, CLOSE, cam([X + 1.4, 4.4, -17.8], [X - 0.1, 3.4, -27.2], "push", 0.3, fov=42), [A("ruby", RU_L, yaw_to(RU_L, EZ_L), "dotSmile", look_=[0.04, 0]), A("ezra", EZ_L, ("cam", 25), "worried")],
  crowds=[LAWN(6)], extent=12)
S(16, 10, CLOSE, cam(*near(EZ_L, "ezra", (0.0, 5.2)), "push", 0.3, lat=0),
  [A("ezra", EZ_L, ("cam", 0), "bigHappy", [(W(16, 11), "worried"), (W(16, 12), "smug"), (W(16, 13), "hollowShock"), (W(16, 14), "laugh"), (W(16, 15), "angryFrown"), (W(16, 16), "happyArcs")])],
  extent=10, sfx=[fx("pop_soft", word=W(16, 12)), fx("pop_soft", word=W(16, 14)), fx("pop_c", word=W(16, 16))])

# ================================================================ 17-19: the poem, page forty
S(17, 0, DAY, cam([X + 0.4, 4.4, -18.4], [X - 0.2, 3.4, -27.2], "push", 0.25, fov=46),
  [A("ruby", RU_L, 200, "neutralTalk", prop="card", text="Ode to an Orange|by Ruby", clips=[("cardUp", W(17, 4))]), A("ezra", EZ_L, 160, "dotSmile")], crowds=[LAWN(7)], extent=14, sfx=[fx("transition")])
S(17, 7, CLOSE, cam([RU_L[0] - 0.2, 4.6, RU_L[1] + 6.0], [RU_L[0], 2.9, RU_L[1]], "push", 0.25, fov=34, lat=0),
  [A("ruby", RU_L, ("cam", 0), "worried", prop="card", text="Oh orange,|you are round...|???", clips=HELD("cardUp"))], macro=True, extent=8)
S(17, 11, CLOSE, cam(*near(RU_L, "ruby", (-0.8, 6.0)), "push", 0.3), [A("ruby", RU_L, ("cam", 0), "sadClosed", [(W(17, 14), "deadpan")], prop="card", text="Oh orange,|you are round...|???", clips=HELD("cardUp"))], extent=10)
S(17, 17, CLOSE, cam(*near(EZ_L, "ezra", (0.2, 5.6)), "push", 0.45, lat=0), [A("ezra", EZ_L, ("cam", 0), "blank", [(W(17, 19), "sly")], look_=[0.05, 0.02], idle=False)], extent=10,
  sfx=[fx("riser", word=W(17, 17), lead=0.5, gain=-14)])
t18 = back([TI_L[0], TI_L[1]], [-1, 0], 0.2, 20)
S(18, 0, DAY, cam([X + 2.7, 4.6, -16.0], [X + 2.7, 3.2, -26.8], "hold", fov=50), [A("tilly", t18, -90, "bigHappy", path=[{"u": 0, "pos": [X + 12, -26.4]}, {"u": 1, "pos": TI_L}], prop="clipboard"),
  A("ezra", EZ_L, yaw_to(EZ_L, TI_L), "neutralTalk"), A("ruby", RU_L, yaw_to(RU_L, TI_L) - 25, "hollowShock")], crowds=[LAWN(8)], extent=18, sfx=[fx("transition")])
S(18, 9, CLOSE, cam([TI_L[0] - 0.2, 4.0, TI_L[1] + 4.2], [TI_L[0], 2.9, TI_L[1]], "push", 0.25, fov=34, lat=0),
  [A("tilly", TI_L, ("cam", 0), "neutralTalk", prop="card", text="PAGE 40|Say \"I KEEP IT\"|at midnight Friday|= yours FOREVER", clips=HELD("cardUp"))], macro=True, extent=8,
  sfx=[fx("pop_soft", word=W(18, 13))])
S(18, 20, CLOSE, cam([X - 0.1, 4.4, -17.6], [X - 0.1, 3.4, -27.2], "push", 0.3, fov=42), [A("ezra", EZ_L, ("cam", 10), "hollowShock"), A("ruby", RU_L, ("cam", -10), "hollowShock")], extent=12,
  sfx=[fx("riser_burst", word=W(18, 24), lead=0.4, gain=-12)])
S(19, 0, CLOSE, cam(*near([-33.2, -10.3], "brock", (1.2, 5.8)), "push", 0.35), [A("brock", [-33.2, -10.3], ("cam", 0), "sly", [(W(19, 4), "smug")], prop="micCard", text="PAGE 40|...FOREVER", glow=1.4)],
  extent=10, sfx=[fx("transition"), fx("riser_fear", word=W(19, 1), gain=-12)])

# ================================================================ 20: that night, the biggest card
S(20, 0, EZRA_N, cam(*B_WIDE2, "push", 0.25, fov=46), [A("ezraPJ", STAND, ("cam", -30), "grittedAngry", [(W(20, 6), "sly")], prop="bigCard", text="Dear Brock,|you are the best king|this town has ever had...", clips=[("bigCardUp", W(20, 5))])],
  extent=20, sfx=[fx("transition"), fx("crickets", at=0, dur="shot", gain=-14)])
S(20, 10, EZRA_N, cam([2.4, 4.6, -1.6], [-1.4, 3.6, -6.4], "push", 0.3, fov=42),
  [A("ruby", [-1.4, -6.4], ("cam", 0), "neutralTalk", [(W(20, 13), "dotSmile")], prop="card", text="cancelled - OK|rhyme - OK|ORANGE - OK", clips=HELD("cardUp") + [("nod", W(20, 12))])], extent=12,
  sfx=[fx("pop_soft", word=W(20, 12)), fx("pop_soft", word=W(20, 13))])

# ================================================================ 21-23: Friday 11:59, the stage, "I keep..."
S(21, 0, NIGHT, cam([-99.2, 4.8, -31.0], [-104.5, 4.2, -38.0], "push", 0.25, fov=40, lat=0), [], STAGE_N, macro=True, extent=10,
  sfx=[fx("transition"), fx("clock_tick", at=0, dur=1.6, gain=-8)])
S(21, 3, NIGHT, cam([-111, 12, -6], [-115, 5, -40], "push", 0.25, fov=50), [BKM("smug", glow=1.4)], STAGE_N, crowds=[park_crowd("calm", 9, n=90)], extent=60)
b21 = [-121, -41.8]
S(21, 10, NIGHT, cam([-120.4, 7.0, -26.0], [-117.0, 6.0, -41.8], "hold", fov=52),
  [A("brock", b21, 90, "smug", path=[{"u": 0, "pos": b21}, {"u": 1, "pos": [-116.0, -41.6], "yaw": 0}], y=STAGE_Y, prop="microphone", glow=1.4)], STAGE_N, extent=16,
  sfx=[fx("creak", word=W(21, 11), gain=-8)])
S(22, 0, NIGHT, cam(*near(BS, "brock", (1.2, 6.6), y=STAGE_Y), "push", 0.3), [BKM("smug", clips=HELD("micUp"), talk=[W(22, 0), W(22, 3)], glow=1.4)], STAGE_N, extent=12)
S(22, 4, NIGHT, cam(*near(BS, "brock", (-0.8, 5.6), y=STAGE_Y), "push", 0.35, lat=0), [BKM("laugh", [(W(22, 5), "smug")], clips=HELD("micUp"), talk=[W(22, 4), W(22, 5)], glow=1.4)], STAGE_N, extent=10)
S(22, 6, NIGHT, cam([-114.4, 7.2, -40.8], [-115.6, 3.6, -27], "push", 0.25, fov=50),
  [A("ezra", EZ, ("cam", 0), "deadpan"), A("ruby", RU, ("cam", 0), "angryFrown")], [LAW(22, 7, [-115, 0.5, -36], 40)], crowds=[park_crowd("cheer", 9, 0.4, n=90)], extent=30,
  sfx=[CHIME(22, 7), fx("crowd_cheer", word=W(22, 6), gain=-12, dur=2.0)])
S(23, 0, NIGHT, cam([-114.4, 4.0, -32.6], [-115, 6.8, -41.5], "push", 0.3, fov=44, lat=0.4), [BKM("smug", clips=[("micUp", W(23, 1))], glow=1.6)], STAGE_N, extent=14,
  sfx=[fx("riser_fear", word=W(23, 0), lead=0.8, gain=-10)])
S(23, 4, NIGHT, cam(*near(BS, "brock", (0.2, 4.6), up=0.2, y=STAGE_Y), "push", 0.25, lat=0), [BKM("grittedAngry", clips=HELD("micUp"), talk=[W(23, 4), W(23, 5)], glow=1.8)], STAGE_N,
  extent=8, bloom=0.4)

# ================================================================ 24-27: the card, the flattery, the reading
S(24, 0, NIGHT, cam(*near(EZ, "ezra", (0.4, -7.4)), "whip"), [A("ezra", EZ, ("cam", 0), "deadpan", [(W(24, 3), "sly")], prop="bigCard", text="Dear Brock,|you are the best king|this town has ever had", clips=[("bigCardUp", W(24, 1))]),
  A("ruby", RU, ("cam", 10), "dotSmile")], crowds=[park_crowd("calm", 9, n=90)], extent=12, sfx=[fx("pop_c", word=W(24, 2))])
S(25, 0, NIGHT, cam([EZ[0], 8.2, EZ[1] - 6.0], [EZ[0], 7.6, EZ[1] + 0.4], "push", 0.25, fov=36, lat=0),
  [A("ezra", EZ, 180, "deadpan", prop="bigCard", text="Dear Brock,|you are the best king|this town has ever had", clips=HELD("bigCardUp"))], macro=True, extent=10)
S(25, 8, NIGHT, cam(*near(BS, "brock", (-0.6, 5.4), y=STAGE_Y), "push", 0.35, lat=0), [BKM("hollowShock", [(W(25, 9), "happyArcs"), (W(25, 12), "bigHappy")], clips=HELD("micUp"), glow=1.5)], STAGE_N, extent=10,
  sfx=[fx("pop_soft", word=W(25, 9))])
S(26, 0, NIGHT, cam([-112.2, 6.4, -33.6], [-115, 5.6, -41.5], "push", 0.3, fov=42),
  [BK("bigHappy", [(W(26, 6), "smug")], prop="micCard", text="Dear Brock,|you are the|best king...", clips=[("micUp", W(26, 7))], glow=1.5)], STAGE_N, extent=14, sfx=[fx("whoosh_quick", word=W(26, 5))])
S(26, 7, NIGHT, cam([-109, 9.5, -18], [-115, 5.6, -41], "push", 0.25, fov=46),
  [BK("bigHappy", prop="micCard", text="Dear Brock,|you are the|best king...", clips=HELD("micUp"), talk=[W(26, 8), W(26, 15)], glow=1.6)], STAGE_N,
  crowds=[park_crowd("calm", 9, n=90)], extent=40)
S(27, 0, NIGHT, cam(*near(BS, "brock", (1.0, 5.6), y=STAGE_Y), "push", 0.35), [BK("bigHappy", prop="micCard", text="Everyone loves you.|Starting now...", clips=HELD("micUp"), talk=[W(27, 0), W(27, 3)], glow=1.6)], STAGE_N, extent=10)
S(27, 3, NIGHT, cam([-115.4, 7.2, -32.4], [-115.3, 5.4, -41.2], "push", 0.2, fov=36, lat=0),
  [BK("neutralTalk", prop="micCard", text="all my laws are|cancelled, and I can|only say words that|rhyme with ORANGE", clips=HELD("micUp"), talk=[W(27, 3), W(27, 10)], glow=1.6)], STAGE_N, macro=True, extent=8)
S(27, 10, NIGHT, cam(*near(BS, "brock", (-0.4, 5.0), y=STAGE_Y), "push", 0.4, lat=0),
  [BK("bigHappy", [(W(27, 15), "worried"), (W(27, 19), "hollowShock")], prop="micCard", text="...rhyme with ORANGE", clips=HELD("micUp"), talk=[W(27, 10), W(27, 19)], glow=1.6)], STAGE_N, extent=8,
  sfx=[fx("riser", word=W(27, 13), lead=0.6, gain=-12)])

# ================================================================ 28-31: too late, Click!, midnight, "Orange.", the mic flies off cold
S(28, 0, NIGHT, cam(*near(BS, "brock", (0.6, 4.8), y=STAGE_Y), "push", 0.15, lat=0), [BK("hollowShock", [(W(28, 3), "blank")], prop="micCard", text="...ORANGE", clips=HELD("micUp"), idle=False, glow=1.6)],
  STAGE_N, extent=8)
S(29, 0, NIGHT, cam([-111, 13, -4], [-115, 4, -40], "push", 0.15, fov=52), [BKM("hollowShock", clips=HELD("micUp"), glow=2.2)],
  STAGE_N + [ring([-115, 3.2, -41.5], start=0, radius=90, rings=4, gap=4, dur=30)], crowds=[park_crowd("stunned", 9, n=90)], extent=60,
  shake=[{"f0": 0, "f1": 14, "ampDeg": [1.6, 1.0], "mode": "alt", "decay": 0.5}], sfx=[fx("click", at=0, gain=3), fx("bell_pop", at=2)], bloom=0.7)
S(30, 0, NIGHT, cam([-99.2, 4.8, -31.0], [-104.5, 4.2, -38.0], "push", 0.25, fov=40, lat=0), [],
  STAGE_N[:2] + [sign([-104.5, 4.2, -38], ["12:00"], (3.2, 1.4), bg="#1a1a24", ink="#ff5a4a", frame="#3a3a44", glow=1.6, post=3.5)], macro=True, extent=10, sfx=[fx("bell_pop", at=0, gain=-2)])
S(30, 4, NIGHT, cam(*near(BS, "brock", (1.2, 5.8), y=STAGE_Y), "push", 0.3), [BKM("grittedAngry", [(W(30, 9), "angryTalk")], clips=[("micUp", W(30, 5))], glow=1.4)], STAGE_N, extent=10)
S(30, 13, NIGHT, cam(*near(BS, "brock", (0.0, 4.6), up=0.2, y=STAGE_Y), "push", 0.35, lat=0), [BKM("angryTalk", [(W(30, 17), "hollowShock")], clips=HELD("micUp"), talk=[W(30, 17), W(30, 17)], glow=1.4)],
  STAGE_N, extent=8, sfx=[fx("pop_b", word=W(30, 17))])
S(31, 0, NIGHT, cam([-113.2, 6.4, -36.6], [-115, 7.0, -41.0], "push", 0.25, fov=40), [BK("hollowShock", clips=HELD("castUpBoth"))],
  STAGE_N + [mic(None, 1.3, glow=0, path=[{"f": 0, "pos": [-115, 8.2, -40.6]}, {"f": 50, "pos": [-115, 12.5, -40.6]}])], extent=12, sfx=[fx("whoosh_short", word=W(31, 4))])
S(31, 4, NIGHT, cam([-104, 6, -14], [-115, 16, -44], "push", 0.15, fov=50), [BK("hollowShock")],
  STAGE_N + [mic(None, 1.6, glow=0, path=[{"f": 0, "pos": [-115, 11, -41]}, {"f": 70, "pos": [-122, 30, -60]}])], crowds=[park_crowd("stunned", 9, n=90)], extent=50,
  sfx=[fx("whoosh_air", word=W(31, 5))])

# ================================================================ 32-35: the new normal (warm day, funny button)
S(32, 0, LUNCH, cam([X - 4, 9, -6], [X + 2, 2.6, -26], "push", 0.2, fov=54), [A("cardKidB", [X + 2, -22.6], ("cam", 0), "disgust")], [props(BROC_ALL)],
  crowds=[kids([96, -40, 140, -17], 26, 180, "worried", 0, 13, TKEEP)], extent=40, sfx=[fx("transition")])
S(32, 4, LUNCHC, cam(*near([T2[0] - 1.6, T2[1] + 3.2], "cardKid", (0.6, 5.6)), "push", 0.35, lat=0),
  [A("cardKidB", [T2[0] - 1.6, T2[1] + 3.2], ("cam", 0), "disgust", [(W(32, 6), "blank")])], [props(BROC(T2[0], T2[1]))], extent=10)
S(33, 0, CLOSE, cam(*near(EZ_L, "ezra", (0.8, 6.0)), "push", 0.3), [A("ezra", EZ_L, ("cam", 0), "neutralTalk", [(W(33, 3), "bigHappy")], talk=[W(33, 0), W(33, 3)])], crowds=[LAWN(11)], extent=12,
  sfx=[fx("transition")])
S(33, 4, CLOSE, cam([X - 0.2, 4.0, -20.4], [X - 0.1, 3.4, -27.2], "push", 0.3, fov=40),
  [A("ezra", EZ_L, yaw_to(EZ_L, RU_L), "neutralTalk", talk=[W(33, 10), W(33, 13)]), A("ruby", RU_L, yaw_to(RU_L, EZ_L), "dotSmile", [(W(33, 12), "bigHappy")])], crowds=[LAWN(11)], extent=12,
  sfx=[fx("pop_soft", word=W(33, 13))])
S(34, 0, DAY, cam([35.4, 4.6, -3.6], [38.0, 3.6, -11.6], "push", 0.25, fov=46),
  [A("brock", [36.6, -11.0], ("cam", 0), "neutralTalk", talk=[W(34, 0), W(34, 3)]), A("townieA", [40.8, -10.4], -100, "hollowShock"), A("okafor", [44.0, -12.4], -110, "deadpan")], WET, extent=16,
  sfx=[fx("transition")])
S(34, 4, CLOSE, cam(*near([36.6, -11.0], "brock", (0.6, 5.6)), "push", 0.35, lat=0), [A("brock", [36.6, -11.0], ("cam", 0), "angryTalk", [(W(34, 8), "grittedAngry")], talk=[W(34, 8), W(34, 8)])], extent=10)
S(34, 9, CLOSE, cam([33.0, 4.6, -2.0], [32.8, 4.2, -10.8], "push", 0.3, fov=42),
  [A("brock", [32.6, -10.8], ("cam", 15), "worried", [(W(34, 12), "neutralTalk")], clips=[("pointUp", W(34, 11))], talk=[W(34, 12), W(34, 13)])], WET, extent=14)
S(35, 0, CLOSE, cam([X - 0.2, 4.0, -21.0], [X - 0.1, 3.4, -27.2], "push", 0.25, fov=40, lat=0),
  [A("ezra", EZ_L, ("cam", 5), "deadpan"), A("ruby", RU_L, ("cam", -5), "deadpan", [(W(35, 1), "dotSmile")])], crowds=[LAWN(12)], extent=12, sfx=[fx("transition")])
S(35, 1, CLOSE, cam(*near([36.6, -11.0], "brock", (-0.4, 5.4)), "push", 0.3, lat=0), [A("brock", [36.6, -11.0], ("cam", 0), "grittedAngry", [(W(35, 3), "angryFrown")], idle=False)], extent=10,
  sfx=[fx("transition"), fx("pop_c", word=W(35, 3))])

# ---- post: fill in walk ends and camera tracking now that shot lengths are known
END_HOLD = 40
cues = [FR(s["cue"]) for s in shots] + [round(json.load(open(os.path.join(HERE, "words.json")))["speech_end"] * 30) + END_HOLD]
for i, s in enumerate(shots):
    n = cues[i + 1] - cues[i]
    for a in s["actors"]:
        if a.get("path") and "speed" in a["path"][-1]:
            k = a["path"].pop(); p0 = a["path"][0]["pos"]; dist = k["speed"] * (k["pre"] + n)
            a["path"].append({"f": n - 1, "pos": [round(p0[0] + k["dir"][0] * dist, 2), round(p0[1] + k["dir"][1] * dist, 2)]})
    c = s["camera"]
    if "track" in c:
        dx, dz = c.pop("track"); last = c["keys"][-1]
        last["pos"] = [round(last["pos"][0] + dx * n, 2), last["pos"][1], round(last["pos"][2] + dz * n, 2)]
        last["target"] = [round(last["target"][0] + dx * n, 2), last["target"][1], round(last["target"][2] + dz * n, 2)]
        for k in c["keys"]: k["ease"] = "linear"
# ---- every face alive: a second expression halfway through any shot that has only one
wc = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (wc[i] + wc[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and wc[i + 1] - wc[i] > 3:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
        a["blink"] = True
# ---- one transition sound per change of place, not per cut
place = lambda s: (s["set"], (s.get("setParams") or {}).get("night"))
cpos = lambda s: s["camera"]["keys"][0]["pos"] if s["camera"]["keys"][0].get("f") != -6 else s["camera"]["keys"][1]["pos"]
for i in range(1, len(shots)):
    same = place(shots[i]) == place(shots[i - 1]) and math.dist(cpos(shots[i]), cpos(shots[i - 1])) < 45
    if same and "sfx" in shots[i]:
        shots[i]["sfx"] = [x for x in shots[i]["sfx"] if x["type"] != "transition"]
        if not shots[i]["sfx"]: del shots[i]["sfx"]
assert all(wc[i] < wc[i + 1] for i in range(len(shots))), [(shots[i]["id"], wc[i], wc[i + 1]) for i in range(len(shots)) if wc[i] >= wc[i + 1]]

story = {"audio": "audio/golden-mic.wav", "names": ["Brock", "Tilly", "Ezra", "Ruby", "Okafor", "Mr.", "Ruby's", "Brock,", "Ezra?", "King", "Golden", "Microphone", "Shout-Off.", "Brock\""],
         "sfx": [], "endHoldFrames": END_HOLD, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
