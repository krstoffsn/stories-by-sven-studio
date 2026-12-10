# "Paper Birds" (2026-12-06): story.json from script.txt, words.json and the cast in make_preview.py.
#   cd projects/paper-birds && python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/paper-birds)
# Places: Juno's bedroom (dawn and night), the principal's and Dex's bedrooms (other themes of the same room), the school
# lawn (roll call), the lunch yard (picnic tables, setParams lunch), a bus stop on the south sidewalk, the crossing in the
# rain, house fronts on the south side (birds through the upstairs glass), the town from above at 7 a.m.
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util   # every project's file is called make_preview: load this one under its own name
_sp = importlib.util.spec_from_file_location("pb_preview", os.path.join(HERE, "make_preview.py")); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
premium, bird = _m.premium, _m.bird

LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off
WT = json.load(open(os.path.join(HERE, "words.json")))["words"]
FR = lambda w: round(WT[w]["t"] * 30)
def Wf(w, d=0): return {"__w": w, "d": d}   # a frame given by a word; resolved to the shot's local frame

def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "blank": "worried", "deadpan": "blank", "angryFrown": "grittedAngry"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), talk=None, prop=None, y=None, look_=None, path=None, idle=None):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "walk", "at": -1000}] if path else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    if idle is not None: a["idle"] = idle
    return a
def back(p, d, speed=0.2, pre=60): return [round(p[0] - d[0] * speed * pre, 2), round(p[1] - d[1] * speed * pre, 2)]   # where a walker starts so it is at p on frame 0
def stroll(p0, d, speed=0.2, pre=60): return [{"f": -pre, "pos": list(p0)}, {"speed": speed, "dir": d, "pre": pre}]   # end filled in once lengths are known
SIT = lambda ch: 0.0 if ch.startswith("dex") else 0.25   # root y of a sitter on a 1.43 bench (legs rigid, pointing forward)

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
HEAD = {"dex": 4.35, "pip": 2.8, "juno": 3.7, "otis": 3.65, "mate": 3.7, "cardKid": 3.75}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def near(pos, ch, d=(0, 8), up=0.5, low=-0.3, y=0):
    """camera d = (dx, dz) from an actor; aimed a little below the head so the face sits in the upper half of the frame"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]

def box(x, y, z, w, h, d, color, rotY=0, glow=None, rotX=0, rotZ=0):
    it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY, "rotX": rotX, "rotZ": rotZ}
    if glow: it["glow"] = glow
    return it
def cyl(x, y, z, r, h, color, glow=None):
    it = {"shape": "cyl", "pos": [x, y, z], "size": [r, h], "color": color}
    if glow: it["glow"] = glow
    return it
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
def rain(c, n=2600): return {"type": "rain", "centre": c, "box": [44, 30, 40], "count": n, "opacity": 0.5}

# ---- scenes
SC = lambda set_, sp, mood, base=None: dict(set=set_, setParams=sp, mood=mood, base=base)
THEME = lambda duvet, pr, pillow, rug, poster, lights: {"duvet": duvet, "print": pr, "pillow": pillow, "rug": rug, "poster": poster, "lights": lights}
JT = THEME("#6a7ed0", "#f4ecdc", "#f08a7a", ["#f08a7a", "#f4efe6"], "sun", False)          # Juno: periwinkle and coral
GT = THEME("#3a4e7e", "#e8c060", "#f4f0e6", ["#c8a46a", "#f4efe6"], "planet", False)       # the principal: navy and gold
DT = THEME("#6a4ac0", "#f4c832", "#f4c832", ["#6a4ac0", "#f4efe6"], "planet", True)        # Dex: purple and yellow, string lights
JUNO_B = SC("modernHome", {"room": "bedroom", "sneakers": "none", "theme": JT}, "close", "in")
JUNO_N = SC("modernHome", {"room": "bedroom", "sneakers": "none", "theme": JT, "night": True}, "night", "inNight")
GRANT_B = SC("modernHome", {"room": "bedroom", "sneakers": "none", "theme": GT}, "close", "in")
DEX_B = SC("modernHome", {"room": "bedroom", "sneakers": "clean", "theme": DT}, "close", "in")
STREET = SC("suburb", {}, "day"); STREETC = SC("suburb", {}, "close")
LUNCH = SC("suburb", {"lunch": True}, "day"); LUNCHC = SC("suburb", {"lunch": True}, "close")
NIGHT = SC("suburb", {"night": True}, "night")

# ---- places
PIL, PIL2, PIL3 = [-5.0, 3.45, -9.4], [-7.6, 3.45, -9.3], [-6.3, 3.5, -8.3]   # spots on the pillows
WIN_IN = [[3.6, 7.6, -15], [2.0, 6.8, -11.0], [-1.0, 5.4, -9.8]]                 # outside the bedroom window, the glass, inside
def fly_in(land, f0, f1):   # f1 may be a word frame (Wf): the middle keys are then fractions of the way to it
    mid = lambda k: dict(f1, k=k, f0=f0) if isinstance(f1, dict) else round(f0 + (f1 - f0) * k)
    return [{"f": f0, "pos": WIN_IN[0]}, {"f": mid(0.3), "pos": WIN_IN[1]}, {"f": mid(0.65), "pos": WIN_IN[2]}, {"f": f1, "pos": land}]
BEDSIT = [-6.6, -5.4]   # sitting up in bed, hugging the knees (y 1.0 on the mattress for a kid of scale 0.8)
STAND = [-1.8, -6.2]    # standing beside the bed
B_WIDE = ([-1.5, 5.2, 9], [-6, 2.8, -7]); B_WIDE2 = ([1.0, 5.4, 8.5], [-3.6, 3.2, -7.4]); B_MACRO = ([-2.6, 4.6, -5.6], [-5.0, 3.4, -9.4])
X, Z = 118, -26   # school lawn
RC = {"hale": [118, -35]}   # roll call: Mr. Hale faces the rows; front row z -29, back row z -26
ROW1 = {"mateA": [111.5, -29], "juno": [115.5, -29], "mateB": [119.5, -29], "mateC": [123.5, -29]}
ROW2 = {"mateD": [111.5, -26], "otis": [115.5, -26], "cardKidB": [119.5, -26], "cardKidA": [123.5, -26]}
T2 = [129, -20]   # the picnic table where it all happens (top y 2.3, benches at z +-2.6, seat top 1.43)
SERVE = [130.5, -35.2]   # the lunch lady behind the serving table (130.5, -33)
TABLES = [[92, -24], [106, -20], [129, -20], [143, -24], [92, -36], [143, -36]]
TKEEP = [[tx, tz, 5.2] for tx, tz in TABLES] + [[130.5, -33, 5.5]]
BUS = [-108, 9.8]   # the bus stop on the south sidewalk (mailbox at -123.5, lamp at -97)
STOP_P = ([box(-111.4, 3.6, 12.4, 0.3, 7.2, 0.3, "#3a5a7a"), box(-104.6, 3.6, 12.4, 0.3, 7.2, 0.3, "#3a5a7a"), box(-108, 7.3, 11.8, 7.6, 0.3, 3.0, "#4a6a8a"),
           box(-108, 3.8, 12.6, 6.6, 4.6, 0.12, "#bcd6e8"), box(-108, 1.4, 12.0, 5.4, 0.25, 1.0, "#c8945a"), box(-102.6, 4.2, 10.6, 0.2, 8.4, 0.2, "#5a5e66"),
           box(-102.6, 8.0, 10.6, 1.6, 1.2, 0.12, "#f4c43a"), box(-102.6, 8.0, 10.53, 1.2, 0.35, 0.02, "#2a5a9a")])
CROSS = [113, -10.6]   # the crossing guard on the north sidewalk by the school
UMB = [cyl(CROSS[0] + 0.9, 5.4, CROSS[1], 0.06, 3.0, "#e8e4dc"), cyl(CROSS[0] + 0.5, 7.1, CROSS[1], 1.8, 0.3, "#e0567e"), cyl(CROSS[0] + 0.5, 7.35, CROSS[1], 0.25, 0.25, "#f4c43a")]
HOUSE_WIN = [-80, 14.5, 28]   # an upstairs window (house at x -80, front face z 28): Dex's house
FRIES = [box(T2[0] - 0.4, 2.62, T2[1] + 0.6, 0.8, 0.35, 0.5, "#d8382a")] + [box(T2[0] - 0.65 + 0.12 * i, 2.95, T2[1] + 0.6, 0.08, 0.5, 0.08, "#f4c84a") for i in range(5)]
TRAYS = [box(tx + dx, 2.5, tz + dz, 1.8, 0.1, 1.2, "#e8a03a") for tx, tz in TABLES[:4] for dx, dz in ((-2, 0.4), (2.2, -0.5))]
def flock(n=70, area=(10, 9, -50, 150, 30, 30), vel=(0.35, 0, -0.1), size=3.2): return bird(None, size, count=n, area=list(area), vel=list(vel))

shots = []
def resolve(o, cue):
    if isinstance(o, dict):
        if "__w" in o:
            v = FR(o["__w"]) - FR(cue) + o["d"]
            return round(o["f0"] + (v - o["f0"]) * o["k"]) if "k" in o else v
        return {k: resolve(v, cue) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, cue) for v in o]
    return o
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, crowds=(), shake=None, macro=False, dim=None):
    sc = dict(scene); mood, base = sc.pop("mood"), sc.pop("base")
    k0 = camera["keys"][0] if camera["keys"][0].get("f") != -6 else camera["keys"][1]
    p, t = k0["pos"], k0["target"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    lo = premium(p, t, mood, base)
    if mood == "night": lo["post"]["bloom"]["strength"] = 0.3 if base == "inNight" else 0.5   # the night window glares at 0.5
    if macro:   # white paper clips under the close-up key light
        for v in vfx:
            if v["type"] == "paperBird": v.setdefault("color", "#e6dccb")
    if macro: lo["post"]["ao"] = {"radius": 0.4, "intensity": 0.9}; lo["post"]["bloom"]["strength"] = min(lo["post"]["bloom"]["strength"], 0.12)   # a 1.8 AO radius draws a dark halo round a small object; full bloom blows out white paper
    if dim: lo["post"]["exposure"] = round(lo["post"].get("exposure", 1) * dim, 3); lo["post"]["grade"]["saturation"] = 0.85   # the rain
    cue = W(line, off)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, **sc, "look": "DAY_SUN", "lookOverrides": lo, "actors": [dict(a) for a in actors],
         "camera": camera, "shadow": {"focus": [t[0], 0, t[2]], "extent": extent or max(14, min(90, math.dist(p, t) * 1.6))}, "motionBlur": "auto"}
    if vfx: s["vfx"] = resolve(list(vfx), cue)
    if crowds: s["crowds"] = list(crowds)
    if shake: s["camera"]["shake"] = resolve(shake, cue)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append(fx("whoosh_air", at=0, lead=0.15))
    if sx: s["sfx"] = resolve(sx, cue)
    shots.append(s)
LAWN_KIDS = lambda seed=4, n=16, mood="calm", walk=0.3: kids([X - 30, -46, X + 30, -40], n, 0, mood, walk, seed)
def sitter(ch, x, face="neutralTalk", faces=(), side=1):   # side 1 = the south bench (faces -Z), -1 = the north bench
    return A(ch, [x, T2[1] + 2.6 * side], 180 if side > 0 else 0, face, faces, clips=[("sit", -0)], y=SIT(ch))

# ================================================================ 1-2: the rule (opens on the picture: a bird on a pillow)
S(1, 0, JUNO_B, cam(*B_MACRO, "push", 0.25, fov=36, lat=0.3), [], [bird(PIL, 2.2, yaw=40, path=[{"f": 0, "pos": [-3.9, 4.7, -8.9]}, {"f": 14, "pos": PIL}])], macro=True, extent=8,
  sfx=[fx("whoosh_short", at=0, gain=-8), fx("pop_soft", at=14)])
S(1, 4, STREETC, cam([120.5, 3.4, -18], [118.4, 3.0, -28], "push", 0.25, fov=40, lat=0.6),
  [A("mateA", back([121.5, -22.5], [0, 1], 0.12, 20), 0, "dotSmile", path=stroll(back([121.5, -22.5], [0, 1], 0.12, 20), [0, 1], 0.12, 20)),
   A("mateB", [116.6, -29], 60, "whisper", talk=[W(1, 4), W(1, 8)]), A("mateD", [118.6, -29.4], -60, "smug", [(W(1, 7), "laugh")])],
  crowds=[LAWN_KIDS()], extent=20, sfx=[fx("transition")])
S(1, 9, STREET, cam([-78, 9.5, 10], [-80, 14, 28], "push", 0.2, fov=46), [],
  [bird(None, 1.4, path=[{"f": 0, "pos": [-62, 22, 8]}, {"f": Wf(W(1, 12)), "pos": [-78, 15.5, 22]}, {"f": Wf(W(1, 13), 6), "pos": [-80, 14.5, 31]}], land=False), flock(30, (-160, 24, -10, 20, 40, 40), (0.3, 0, 0.05), 2.4)],
  extent=40, sfx=[fx("transition"), fx("whoosh_quick", word=W(1, 12))])
S(1, 14, JUNO_B, cam(*B_MACRO, "push", 0.3, fov=34, lat=0), [], [bird(PIL, 2.2, yaw=40, say=[[0, Wf(W(1, 16), 12)]], glow=0.08)], macro=True, extent=8, sfx=[fx("transition")])
S(2, 0, JUNO_B, cam(*B_WIDE, "push", 0.2, fov=46), [A("junoPJ", BEDSIT, 15, "blank", [(W(2, 8), "hollowShock")], clips=[("hugKnees", -0)], y=1.0)],
  [bird(PIL, 2.2, yaw=40, path=fly_in(PIL, 0, Wf(W(2, 6))))] + [props([box(-12.5, 3.3, -9.6, 1.6, 1.0, 0.9, "#f4f0e6"), box(-12.5, 3.35, -9.13, 1.2, 0.5, 0.02, "#e0443a", glow=1.6)])],
  sfx=[fx("clock_tick", at=0, dur=1.4, gain=-10), fx("bell_pop", word=W(2, 8))])
S(2, 11, JUNO_B, cam([-1, 6.0, -2], [2, 6.6, -11], "push", 0.25, fov=44), [A("junoPJ", [0.6, -8.8], 160, "worried", clips=[("pushBoth", W(2, 12))])],
  [bird(None, 1.3, path=[{"f": 0, "pos": [9, 9, -20]}, {"f": Wf(W(2, 16), 2), "pos": [3.0, 7.0, -13]}], land=False)], extent=16, sfx=[fx("creak", word=W(2, 12), gain=-6)])
S(2, 17, STREET, cam([-74, 12.5, 16], [-80, 14.5, 28], "push", 0.25, fov=40, lat=0.4), [],
  [bird(None, 2.0, path=[{"f": 0, "pos": [-77.5, 15.2, 19.5]}, {"f": Wf(W(2, 20)), "pos": [-79, 14.6, 26.5]}, {"f": Wf(W(2, 22), 4), "pos": [-81, 14.4, 32]}], land=False)],
  extent=24, sfx=[fx("transition"), fx("whoosh_short", word=W(2, 19)), fx("pop_soft", word=W(2, 21))])

# ================================================================ 3-4: Mr. Hale and the lasagna tie
S(3, 0, STREET, cam([X + 4, 4.4, -12], [X, 3.4, -30], "push", 0.2, fov=48),
  [A("hale", [X - 2.2, -28], 70, "neutralTalk", talk=[W(3, 0), W(3, 3)]), A("lunch", [X + 1.4, -28.6], -70, "dotSmile"),
   A("grant", back([X + 10, -34], [-1, 0], 0.14, 30), -90, "deadpan", path=stroll(back([X + 10, -34], [-1, 0], 0.14, 30), [-1, 0], 0.14, 30))],
  crowds=[LAWN_KIDS(5)], extent=30, sfx=[fx("transition")])
S(3, 4, STREETC, cam(*near([X - 2.2, -28], "hale", (3.2, 7.5)), "push", 0.3), [A("hale", [X - 2.2, -28], ("cam", 30), "eyesClosedTalk", [(W(3, 11), "laugh")], talk=[W(3, 4), W(3, 12)], clips=[("shrugOut", W(3, 10))])],
  crowds=[LAWN_KIDS(5)], extent=14)
S(3, 9, STREETC, cam([X + 3.2, 3.6, -31], [X + 3.6, 3.1, -35], "push", 0.35, fov=32, lat=0), [A("grant", [X + 3.6, -35], ("cam", 0), "deadpan")], crowds=[LAWN_KIDS(5)], extent=10,
  sfx=[fx("pop_c", word=W(3, 12))])
S(3, 13, GRANT_B, cam(*B_WIDE2, "push", 0.2, fov=46), [A("grant", STAND, ("cam", -40), "deadpan", [(W(3, 23), "hollowShock")])],
  [bird(PIL, 2.2, yaw=40, path=fly_in(PIL, 0, Wf(W(3, 17), 4)), say=[[Wf(W(3, 22)), 400]])], extent=20, sfx=[fx("transition"), fx("whoosh_short", word=W(3, 15), gain=-6)])
S(3, 24, GRANT_B, cam(*near(STAND, "grant", (3.5, 6.5)), "push", 0.35), [A("grant", STAND, ("cam", -30), "hollowShock", [(W(3, 27), "angryFrown")], clips=[("handUpQuick", W(3, 26))])],
  [bird(PIL, 2.2, yaw=40, say=[[0, 400]])], extent=14)
S(4, 0, STREET, cam([X + 1, 4.6, -32], [X - 3.5, 3.8, -41.5], "push", 0.25, fov=46),
  [A("hale", [X - 3.5, -41.5], ("cam", 0), "bigHappy", clips=[("nod", W(4, 3))]), A("grant", back([X + 2, -44.5], [-1, 0], 0.14, 20), -90, "deadpan", path=stroll(back([X + 2, -44.5], [-1, 0], 0.14, 20), [-1, 0], 0.14, 20))],
  extent=22, sfx=[fx("transition")])
S(4, 6, STREETC, cam(*near([X - 3.5, -41.5], "hale", (2.0, 6.5)), "push", 0.35), [A("hale", [X - 3.5, -41.5], ("cam", 10), "nervous", [(W(4, 7), "bigHappy")], clips=[("nod", W(4, 6))])], extent=12,
  sfx=[fx("pop_soft", word=W(4, 8))])

# ================================================================ 5-7: Juno, the same bird every day, and Dex
S(5, 0, STREETC, cam(*near([X, -27], "juno", (0.8, 8.0)), "push", 0.3), [A("juno", [X, -27], ("cam", 0), "bigHappy", clips=[("wave", W(5, 0))])], crowds=[LAWN_KIDS(6)], extent=14,
  sfx=[fx("transition"), fx("pop_c", word=W(5, 1))])
S(5, 4, JUNO_B, cam([-3.4, 5.0, 3.0], [-6.4, 3.4, -6.4], "push", 0.25, fov=42), [A("junoPJ", BEDSIT, 15, "deadpan", [(W(5, 9), "blank")], clips=[("hugKnees", -0)], y=1.0)],
  [bird(PIL, 2.2, yaw=40, path=fly_in(PIL, 0, Wf(W(5, 10))))], extent=14, sfx=[fx("transition")])
S(5, 12, JUNO_B, cam(*B_MACRO, "push", 0.3, fov=34, lat=0.2), [], [bird(PIL, 2.2, yaw=40)], macro=True, extent=8)
S(6, 0, JUNO_B, cam([-4.0, 4.4, -4.6], [-5.0, 3.5, -9.4], "push", 0.35, fov=32, lat=0), [], [bird(PIL, 2.2, yaw=20, say=[[0, Wf(W(6, 2), 14)]], glow=0.08)], macro=True, extent=8,
  sfx=[fx("pop_b", word=W(6, 2), gain=-4)])
S(7, 0, STREETC, cam(*near([X + 2, -30], "dex", (-1.0, 9.0)), "pull", 0.35), [A("dex", [X + 2, -30], ("cam", 0), "smug", [(W(7, 1), "happyArcs")])], crowds=[LAWN_KIDS(7)], extent=14,
  sfx=[fx("transition"), fx("riser_burst", word=W(7, 1), lead=0.8, gain=-12)])
dx7 = back([X + 1, -30], [0, 1], 0.17, 30)
S(7, 2, STREET, cam([X + 1, 4.6, -12], [X + 1, 3.6, -28], "hold", fov=48, track=[0, 0.17]),
  [A("dex", dx7, 0, "smug", path=stroll(dx7, [0, 1], 0.17, 30)), A("mateB", [X - 3.2, -24], 140, "worried", look_=[0.04, 0]), A("mateC", [X + 4.6, -23], -140, "nervous"),
   A("cardKidA", [X - 4.5, -20], 120, "hollowShock")],
  [flock(12, (X - 40, 12, -60, X + 40, 22, -10), (0.3, 0, 0.1), 1.6)], crowds=[LAWN_KIDS(8)], extent=30)
S(7, 14, STREETC, cam([X - 6, 3.8, -16], [X - 8.5, 3.2, -24], "push", 0.3, fov=40),
  [A("mateA", [X - 9.6, -24], 60, "whisper", [(W(7, 17), "hollowShock")], talk=[W(7, 14), W(7, 16)]), A("mateD", [X - 7.6, -24.4], -60, "laugh", [(W(7, 17), "hollowShock")]),
   A("dex", [X - 3.5, -27], -50, "smug")], crowds=[LAWN_KIDS(8)], extent=16, sfx=[fx("pop_soft", word=W(7, 18))])
S(7, 20, STREETC, cam(*near([X - 9.6, -24], "mateA", (1.6, 6.5)), "push", 0.3), [A("mateA", [X - 9.6, -24], ("cam", 10), "mouthSmall", clips=[("headShake", W(7, 21))])], extent=12)
S(7, 25, STREETC, cam(*near([X - 3.5, -27], "dex", (-0.8, 7.0)), "push", 0.35), [A("dex", [X - 3.5, -27], ("cam", 0), "smug", [(W(7, 27), "happyArcs")], clips=[("pointUp", W(7, 26))])], extent=12,
  sfx=[fx("pop_c", word=W(7, 26))])

# ================================================================ 8-12: the second bird, the umbrella
S(8, 0, JUNO_B, cam(*B_WIDE, "push", 0.2, fov=46), [A("junoPJ", BEDSIT, 15, "deadpan", clips=[("hugKnees", -0)], y=1.0)], [bird(PIL, 2.2, yaw=40)], sfx=[fx("transition")])
S(8, 3, JUNO_B, cam([-2, 6.2, -1], [1.6, 6.6, -11], "push", 0.25, fov=46), [A("junoPJ", BEDSIT, 15, "hollowShock", clips=[("hugKnees", -0)], y=1.0)],
  [bird(PIL, 2.2, yaw=40), bird(PIL2, 1.8, yaw=-30, path=fly_in(PIL2, 0, Wf(W(9, 1), 4)))], extent=16, sfx=[fx("whoosh_short", word=W(8, 5))])
S(9, 0, JUNO_B, cam([-2.6, 6.0, -0.6], [-5.9, 4.1, -9.3], "push", 0.2, fov=36, lat=0.2), [], [bird(PIL, 2.2, yaw=40), bird(PIL2, 1.8, yaw=-30, path=fly_in(PIL2, -20, Wf(W(9, 1), 4)))],
  macro=True, extent=8, sfx=[fx("pop_soft", word=W(9, 1))])
S(9, 7, JUNO_B, cam([-6.6, 4.4, -5.0], [-7.6, 3.5, -9.3], "push", 0.35, fov=32, lat=0), [], [bird(PIL2, 1.8, yaw=-10, say=[[0, Wf(W(9, 12), 10)]], glow=0.08), bird(PIL, 2.2, yaw=40)], macro=True, extent=8)
S(9, 13, JUNO_B, cam(*near(BEDSIT, "juno", (1.4, 6.8), y=1.0), "push", 0.3), [A("junoPJ", BEDSIT, ("cam", -20), "hollowShock", [(W(9, 15), "bigHappy")], clips=[("hugKnees", -0)], y=1.0, look_=[-0.04, 0])],
  [bird(PIL2, 1.8, yaw=-10, say=[[0, Wf(W(9, 19), 10)]], glow=0.08)], extent=12, sfx=[fx("pop_c", word=W(9, 15))])
S(10, 0, JUNO_B, cam(*near(BEDSIT, "juno", (-1.0, 6.4), y=1.0), "push", 0.3), [A("junoPJ", BEDSIT, ("cam", 25), "worried", [(W(10, 5), "deadpan")], clips=[("hugKnees", -0)], y=1.0, look_=[-0.05, 0])],
  extent=12)
S(10, 5, JUNO_B, cam([-5.6, 4.5, -5.0], [-7.2, 3.7, -9.3], "push", 0.3, fov=34, lat=0), [], [bird(PIL2, 1.8, yaw=-10), bird(PIL, 2.2, yaw=40)], macro=True, extent=8)
S(11, 0, JUNO_B, cam(*B_WIDE, "push", 0.2, fov=46), [A("junoPJ", BEDSIT, 15, "deadpan", [(W(11, 3), "blank")], clips=[("hugKnees", -0)], y=1.0)],
  [bird(PIL, 2.2, yaw=40), bird(PIL2, 1.8, yaw=-30), bird(PIL3, 1.6, yaw=10, path=fly_in(PIL3, 0, Wf(W(11, 4), 4)), say=[[Wf(W(11, 5)), 400]])], sfx=[fx("whoosh_short", word=W(11, 2))])
S(11, 5, STREETC, cam([CROSS[0] + 3.2, 4.0, CROSS[1] + 8], [CROSS[0] + 0.8, 3.6, CROSS[1]], "push", 0.25, fov=42),
  [A("ruiz", CROSS, 70, "hollowShock", [(W(11, 10), "laugh")]), A("juno", [CROSS[0] + 2.2, CROSS[1] + 0.6], -100, "bigHappy", clips=[("presentPlate", W(11, 6))])],
  [props(UMB), rain([CROSS[0], 13, CROSS[1] + 2])], dim=0.82, extent=14, sfx=[fx("transition"), fx("rain_heavy", at=0, dur="shot", gain=-10)])
j11 = back([CROSS[0] - 4, -10.8], [-1, 0], 0.2, 20)
S(11, 13, STREETC, cam([CROSS[0] - 10, 3.6, -3], [CROSS[0] - 4, 3.2, -10.8], "hold", fov=44, track=[-0.2, 0]),
  [A("juno", j11, -90, "dotSmile", [(W(11, 17), "happyArcs")], path=stroll(j11, [-1, 0], 0.2, 20))], [rain([CROSS[0] - 8, 13, -8])], dim=0.82, extent=16,
  sfx=[fx("rain_heavy", at=0, dur="shot", gain=-10)])
S(12, 0, STREET, cam([BUS[0] + 2, 4.4, -3], [BUS[0], 3.4, 10.4], "push", 0.2, fov=48),
  [A("juno", [BUS[0] - 1.5, BUS[1]], ("cam", 10), "neutralTalk"), A("mateD", [BUS[0] - 4.5, BUS[1] + 0.3], ("cam", 20), "dotSmile"), A("otis", [BUS[0] + 4.2, BUS[1] + 0.8], ("cam", -30), "blank"),
   A("cardKidB", [BUS[0] + 1.6, BUS[1] + 1.4], ("cam", -10), "laugh")], [props(STOP_P)], extent=24, sfx=[fx("transition")])
S(12, 5, STREETC, cam(*near([BUS[0] + 4.2, BUS[1] + 0.8], "otis", (-2.2, -8.0)), "push", 0.3), [A("otis", [BUS[0] + 4.2, BUS[1] + 0.8], ("cam", 30), "blank", look_=[-0.05, 0]),
   A("juno", [BUS[0] - 1.5, BUS[1]], 90, "neutralTalk")], [props(STOP_P)], extent=14)

# ================================================================ 13-14: one voice missing
S(13, 0, STREETC, cam(*near(ROW1["juno"], "juno", (-1.2, -7.5)), "push", 0.3), [A("juno", ROW1["juno"], ("cam", 0), "deadpan", [(W(13, 3), "worried")], look_=[0.05, 0], clips=[("handUpQuick", W(13, 2))])],
  crowds=[LAWN_KIDS(9)], extent=12, sfx=[fx("transition")])
rowA = [A(c, p, 180 + (p[0] - 117) * 2, "neutralTalk", talk=[W(13, 4), W(13, 10)] if c in ("mateA", "mateC", "mateD") else None) for c, p in list(ROW1.items()) + list(ROW2.items()) if c not in ("juno", "otis")]
S(13, 4, STREET, cam([117.5, 4.8, -40], [117.5, 3.2, -27], "push", 0.2, fov=50),
  rowA + [A("juno", ROW1["juno"], 180, "worried", look_=[0.05, 0]), A("otis", ROW2["otis"], 180, "blank")], crowds=[LAWN_KIDS(9, 14)], extent=22)
S(13, 11, STREETC, cam(*near(ROW2["otis"], "otis", (0.6, -6.5)), "push", 0.35), [A("otis", ROW2["otis"], ("cam", 0), "blank", [(W(13, 13), "worried")]),
   A("juno", ROW1["juno"], 0, "neutralTalk")], extent=10, sfx=[fx("pop_soft", word=W(13, 14))])
S(14, 0, STREETC, cam([ROW1["juno"][0] - 1.2, 4.0, -35.5], [ROW1["juno"][0], 3.4, -27], "push", 0.25, fov=42),
  [A("juno", ROW1["juno"], 180, "neutralTalk"), A("otis", ROW2["otis"], 180, "blank"), A("mateA", ROW1["mateA"], 180, "dotSmile"), A("mateB", ROW1["mateB"], 180, "neutralTalk")], extent=14)
S(14, 5, STREET, cam([137, 4.4, -19], [135.5, 3.4, -9.4], "push", 0.2, fov=46), [A("otis", [136.5, -9.4], ("cam", 0), "blank"), A("juno", [133.0, -9.8], ("cam", 20), "neutralTalk")],
  extent=20, sfx=[fx("transition")])
S(14, 10, STREETC, cam(*near([136.5, -9.4], "otis", (0.8, -7.0)), "push", 0.35), [A("otis", [136.5, -9.4], ("cam", 0), "blank", clips=[("headShake", W(14, 18))])], extent=10)
S(14, 22, STREET, cam([RC["hale"][0] - 4, 4.8, -40.5], [ROW2["otis"][0], 3.3, -26], "push", 0.2, fov=46),
  [A("hale", RC["hale"], 10, "neutralTalk", talk=[W(14, 22), W(14, 27)], prop="clipboard")] + [A(c, p, 180 + (p[0] - 117) * 2, "neutralTalk") for c, p in list(ROW1.items()) + list(ROW2.items()) if c != "otis"]
  + [A("otis", ROW2["otis"], 190, "blank", clips=[("nod", W(14, 29))])], crowds=[LAWN_KIDS(10, 12)], extent=24, sfx=[fx("transition")])

# ================================================================ 15-17: Dex gets a bird
S(15, 0, STREETC, cam(*near([X, -27], "juno", (-0.6, 6.5)), "push", 0.4), [A("juno", [X, -27], ("cam", 0), "deadpan", look_=[0, 0.02])], crowds=[LAWN_KIDS(11)], extent=10, sfx=[fx("transition")])
S(15, 5, DEX_B, cam(*B_WIDE2, "push", 0.2, fov=46), [A("dex", STAND, -70, "smug", [(W(15, 9), "hollowShock")])],
  [bird(PIL, 2.2, yaw=40, path=fly_in(PIL, 0, Wf(W(15, 10), 4)))], extent=20, sfx=[fx("transition"), fx("whoosh_short", word=W(15, 8))])
S(15, 12, DEX_B, cam(*near(STAND, "dex", (3.4, 6.2)), "push", 0.4), [A("dex", STAND, ("cam", -35), "hollowShock", [(W(15, 16), "blank")])], [bird(PIL, 2.2, yaw=40)], extent=12)
S(16, 0, DEX_B, cam([-3.2, 4.4, -5.0], [-5.0, 3.5, -9.4], "push", 0.35, fov=32, lat=0), [], [bird(PIL, 2.2, yaw=20, say=[[0, Wf(W(16, 2), 14)]], glow=0.08)], macro=True, extent=8,
  sfx=[fx("pop_b", word=W(16, 2), gain=-4)])
S(17, 0, DEX_B, cam(*near(STAND, "dex", (2.6, 5.4)), "push", 0.4), [A("dex", STAND, ("cam", -30), "blank", [(W(17, 5), "angryFrown")], look_=[-0.05, 0])], extent=10)
S(17, 7, STREET, cam([X + 8.5, 4.8, -19], [X - 3, 3.4, -30], "push", 0.25, fov=46),
  [A("dex", [X + 4.5, -23.5], yaw_to([X + 4.5, -23.5], [X - 3, -30]), "grittedAngry"), A("otis", [X - 3, -30], 60, "blank"), A("juno", [X - 5.5, -28.6], 80, "worried")], crowds=[LAWN_KIDS(12)], extent=24,
  sfx=[fx("transition"), fx("pop_c", word=W(17, 11))])

# ================================================================ 18-25: the lunch yard
S(18, 0, LUNCH, cam([X - 4, 9, -6], [X + 2, 2.6, -26], "push", 0.2, fov=54),
  [A("lunch", SERVE, 0, "dotSmile"), sitter("mateB", T2[0] - 2, "laugh"), sitter("mateC", T2[0] + 2.4, "bigHappy", side=-1)],
  [props(TRAYS)], crowds=[kids([96, -40, 140, -17], 26, 180, "calm", 0, 13, TKEEP)], extent=40, sfx=[fx("transition"), fx("cutlery_clink", at=0, gain=-12)])
d18 = [[108, -21.5], [117, -26]]
S(18, 2, LUNCH, cam([X + 1, 5.0, -12], [113, 3.0, -24], "hold", fov=48),
  [A("dex", d18[0], 120, "grittedAngry", path=[{"u": 0, "pos": d18[0]}, {"u": 1, "pos": d18[1]}], prop="tray"),
   A("otisB", [d18[0][0] - 2.2, d18[0][1] + 1.0], 120, "worried", path=[{"u": 0, "pos": [d18[0][0] - 2.2, d18[0][1] + 1.0]}, {"u": 1, "pos": [d18[1][0] - 2.0, d18[1][1] + 0.9]}])],
  [props(TRAYS)], crowds=[kids([96, -40, 140, -17], 26, 180, "worried", 0, 13, TKEEP + [[113, -24, 6]])], extent=26)
DX, OT = [117, -26], [115, -25.1]
S(19, 0, LUNCHC, cam([OT[0] - 2.0, 3.8, OT[1] + 5.4], [DX[0], 4.2, DX[1]], "push", 0.25, fov=40, lat=0.4),
  [A("dex", DX, yaw_to(DX, OT), "angryTalk", talk=[W(19, 0), W(19, 7)], prop="tray"), A("otisB", OT, yaw_to(OT, DX), "worried")],
  crowds=[kids([96, -40, 140, -17], 26, 180, "worried", 0, 13, TKEEP + [[116, -25.5, 6]])], extent=14)
S(19, 7, LUNCHC, cam(*near(DX, "dex", (-1.6, 4.6)), "push", 0.45, lat=0), [A("dex", DX, ("cam", -20), "scream", talk=[W(19, 7), W(19, 7)], prop="tray")], extent=10,
  shake=[{"f0": Wf(W(19, 7)), "f1": Wf(W(19, 7), 10), "ampDeg": [1.2, 0.8], "mode": "alt", "decay": 0.6}], sfx=[fx("pop_b", word=W(19, 7))])
S(20, 0, LUNCHC, cam(*near(OT, "otis", (1.0, 5.6)), "push", 0.45, lat=0), [A("otisB", OT, ("cam", 10), "hollowShock", idle=False)], extent=10)
S(20, 2, LUNCH, cam([X + 2, 4.6, -8], [X, 3.0, -24], "push", 0.2, fov=54),
  [A("dex", DX, yaw_to(DX, OT), "smug", prop="tray"), A("otisB", OT, yaw_to(OT, DX), "hollowShock"), sitter("mateB", T2[0] - 2, "laugh"), sitter("mateC", T2[0] + 2.4, "laugh", side=-1)],
  [props(TRAYS)], crowds=[kids([96, -40, 140, -17], 26, 180, "cheer", 0, 13, TKEEP + [[116, -25.5, 6]], cheer=0.0)], extent=30, sfx=[fx("crowd_cheer", word=W(20, 3), gain=-14, dur=2.0)])
S(20, 5, LUNCHC, cam(*near(SERVE, "lunch", (2.6, 6.4), up=-0.3), "push", 0.3), [A("lunch", SERVE, 0, "worried", [(W(20, 8), "sadClosed")], look_=[0.05, 0])], extent=12)
JL = [T2[0] - 1.6, T2[1] - 2.6]
S(21, 0, LUNCHC, cam(*near(JL, "juno", (-1.2, -6.6)), "push", 0.35), [A("juno", JL, ("cam", 0), "angryFrown", clips=[("handUpQuick", W(21, 2))])], extent=10, sfx=[fx("pop_soft", word=W(21, 1))])
S(21, 3, LUNCHC, cam(*near(OT, "otis", (-1.4, 5.4)), "whip"), [A("otisB", OT, ("cam", 0), "hollowShock", [(W(21, 5), "angryFrown")])], extent=10)
S(22, 0, LUNCHC, cam(*near(OT, "otis", (0.6, 4.6)), "push", 0.45, lat=0), [A("otisB", OT, ("cam", -15), "angryTalk", talk=[W(22, 0), W(22, 2)])],
  extent=8, sfx=[fx("riser", word=W(22, 0), lead=0.6, gain=-14)])
S(23, 0, LUNCHC, cam(*near(JL, "juno", (1.0, -6.0)), "push", 0.35), [A("juno", JL, ("cam", 0), "hollowShock", [(W(23, 4), "dotSmile")])], extent=10)
S(23, 4, LUNCHC, cam([OT[0] + 4.0, 3.9, OT[1] + 3.0], [OT[0], 3.4, OT[1]], "push", 0.3, fov=42), [A("otisB", OT, yaw_to(OT, JL), "blank", [(W(23, 6), "dotSmile")]), A("dex", DX, yaw_to(DX, OT), "hollowShock", prop="tray")],
  extent=12)
S(24, 0, LUNCHC, cam(*near(DX, "dex", (1.6, 5.6)), "push", 0.4), [A("dex", DX, ("cam", 20), "hollowShock", prop="tray", idle=False)], extent=10)
S(24, 4, LUNCHC, cam([DX[0] - 3.5, 3.2, DX[1] + 7.0], [DX[0] - 0.4, 2.6, DX[1] + 0.4], "push", 0.1, fov=46, lat=0), [A("dex", DX, yaw_to(DX, OT), "hollowShock", idle=False)],
  [{"type": "spill", "kind": "tray", "pos": [DX[0] + 0.4, 0, DX[1] + 0.9]}], extent=10,
  shake=[{"f0": 0, "f1": 10, "ampDeg": [2.0, 1.2], "mode": "alt", "decay": 0.5}], sfx=[fx("ice_crack", at=0, gain=-2), fx("cutlery_clink", at=1), fx("rice_spill", at=2, gain=-6)])
S(25, 0, LUNCH, cam([X + 1, 5.6, -10], [X, 3.0, -25], "push", 0.15, fov=52),
  [A("dex", DX, yaw_to(DX, OT), "blank", idle=False), A("otisB", OT, yaw_to(OT, DX), "blank"), sitter("mateB", T2[0] - 2, "hollowShock"), sitter("mateC", T2[0] + 2.4, "blank", side=-1)],
  [props(TRAYS), {"type": "spill", "kind": "tray", "pos": [DX[0] + 0.4, 0, DX[1] + 0.9]}], crowds=[kids([96, -40, 140, -17], 26, 180, "stunned", 0, 13, TKEEP + [[116, -25.5, 6]])], extent=30)

# ================================================================ 26-30: that night, the nicest bird
S(26, 0, JUNO_N, cam([3.6, 5.4, 6.5], [-1.4, 3.4, -7.6], "push", 0.2, fov=46), [A("junoPJ", [0.4, -7.6], 160, "deadpan")], extent=20, sfx=[fx("transition"), fx("crickets", at=0, dur="shot", gain=-14)])
S(26, 7, NIGHT, cam([-30, 40, 70], [-70, 8, 24], "push", 0.15, fov=50), [], extent=90, sfx=[fx("crickets", at=0, dur="shot", gain=-12)])
S(26, 13, JUNO_N, cam([4.6, 4.8, -5.4], [0.4, 4.0, -7.6], "push", 0.35, fov=40), [A("junoPJ", [0.4, -7.6], ("cam", 0), "whisper", talk=[W(26, 13), W(26, 16)])], extent=10)
S(27, 0, STREET, cam([BUS[0] + 2, 4.4, -3], [BUS[0], 3.4, 10.4], "push", 0.2, fov=48), [A("juno", [BUS[0] - 1.5, BUS[1]], 110, "dotSmile"), A("mateD", [BUS[0] - 4.5, BUS[1] + 0.3], ("cam", 20), "neutralTalk")],
  [props(STOP_P)], extent=24, sfx=[fx("transition")])
dp = back([BUS[0] + 6, 8.6], [-1, 0], 0.13, 20); pp = [dp[0] - 0.6, dp[1] - 1.6]
S(27, 8, STREET, cam([BUS[0] + 4.4, 3.6, -2], [BUS[0] + 5.6, 2.8, 8.0], "hold", fov=46, track=[-0.13, 0]),
  [A("dexPip", dp, -90, "dotSmile", path=stroll(dp, [-1, 0], 0.13, 20)), A("pipB", pp, -90, "bigHappy", path=stroll(pp, [-1, 0], 0.13, 20))], [props(STOP_P)], extent=20)
S(27, 17, STREETC, cam([BUS[0] - 1.5, 3.2, -1.5], [BUS[0] + 1.4, 3.0, 4.4], "push", 0.3, fov=40, lat=0), [A("dexPip", [BUS[0] + 1.6, 4.6], -120, "happyArcs"), A("pipB", [BUS[0] + 1.8, 2.4], -100, "laugh")],
  [props(STOP_P)], extent=12)
dr = back([CROSS[0] - 4, -10.8], [-1, 0], 0.13, 20)
S(27, 20, STREETC, cam([CROSS[0] - 6.5, 3.4, -3.5], [CROSS[0] - 4.6, 2.8, -10.0], "hold", fov=44, track=[-0.13, 0]),
  [A("dexPip", dr, -90, "dotSmile", path=stroll(dr, [-1, 0], 0.13, 20)), A("pip", [dr[0] - 0.4, dr[1] + 2.0], -90, "bigHappy", path=stroll([dr[0] - 0.4, dr[1] + 2.0], [-1, 0], 0.13, 20))],
  [rain([CROSS[0] - 10, 13, -8])], dim=0.82, extent=16, sfx=[fx("transition"), fx("rain_light", at=0, dur="shot", gain=-10)])
S(28, 0, JUNO_N, cam(*near([0.4, -7.6], "juno", (4.6, 1.6)), "push", 0.35), [A("junoPJ", [0.4, -7.6], ("cam", 0), "worried", look_=[0, 0.03])], extent=10, sfx=[fx("transition")])
S(28, 5, JUNO_N, cam(*near([0.4, -7.6], "juno", (4.2, 0.6)), "push", 0.4, lat=0), [A("junoPJ", [0.4, -7.6], ("cam", 0), "deadpan", [(W(28, 7), "dotSmile")], clips=[("nod", W(28, 6))])], extent=10)
S(29, 0, JUNO_N, cam([-2.4, 5.0, -3.0], [0.6, 4.4, -8.6], "push", 0.3, fov=42), [A("junoPJ", [0.4, -7.6], 170, "neutralTalk", [(W(29, 5), "bigHappy")], talk=[W(29, 0), W(29, 9)])],
  [bird([0.9, 5.2, -9.4], 1.3, yaw=180, scale=[{"f": 0, "v": 0}, {"f": Wf(W(29, 3)), "v": 0}, {"f": Wf(W(29, 3), 8), "v": 1}], glow=0.2)], extent=10, sfx=[fx("pop_soft_in", word=W(29, 3))])
S(29, 6, JUNO_N, cam([-2.0, 6.0, -4.0], [2.0, 6.6, -11], "push", 0.25, fov=44), [A("junoPJ", [0.4, -7.6], 170, "bigHappy")],
  [bird(None, 1.3, path=[{"f": 0, "pos": [0.9, 5.2, -9.4]}, {"f": 14, "pos": WIN_IN[1]}, {"f": 34, "pos": [5, 9, -20]}], land=False, glow=0.2)], extent=14, sfx=[fx("whoosh_short", at=4)])
S(30, 0, STREET, cam([-20, 44, 60], [-60, 10, 10], "push", 0.15, fov=54), [],
  [flock(90, (-170, 22, -60, 120, 46, 50), (0.4, 0, 0.12), 3.0), bird(None, 3.2, path=[{"f": 0, "pos": [10, 30, -40]}, {"f": 120, "pos": [-80, 16, 26]}], land=False, glow=0.2)],
  extent=90, sfx=[fx("transition"), fx("bell_pop", word=W(30, 2)), fx("whoosh_air", word=W(30, 5))])
S(30, 8, STREET, cam([-74, 12.5, 16], [-80, 14.5, 28], "push", 0.25, fov=40, lat=0.4), [],
  [bird(None, 2.0, path=[{"f": 0, "pos": [-77.5, 15.2, 19.5]}, {"f": Wf(W(30, 10)), "pos": [-79.6, 14.6, 26.5]}, {"f": Wf(W(30, 11), 6), "pos": [-80.5, 14.4, 32]}], land=False, glow=0.2)],
  extent=24, sfx=[fx("whoosh_short", word=W(30, 9)), fx("pop_soft", word=W(30, 11))])

# ================================================================ 31-34: the new rule
dx31 = back([X + 1.5, -31.5], [-1, 0], 0.15, 20)
S(31, 0, STREETC, cam([X - 2.6, 4.0, -18], [X - 0.6, 3.4, -28], "push", 0.25, fov=42),
  [A("juno", [X - 1.8, -28.6], 90, "worried", [(W(31, 6), "dotSmile")]), A("dexPip", dx31, -90, "blank", [(W(31, 5), "dotSmile")], path=stroll(dx31, [-1, 0], 0.15, 20), clips=[("nod", W(31, 4))])],
  crowds=[LAWN_KIDS(14)], extent=16, sfx=[fx("transition")])
S(31, 9, LUNCHC, cam([T2[0] + 0.5, 4.4, T2[1] - 9.5], [T2[0] + 0.6, 3.2, T2[1] + 2.6], "push", 0.25, fov=42),
  [sitter("otis", T2[0] - 0.6, "blank", [(W(31, 13), "dotSmile")]), sitter("dexPip", T2[0] + 2.0, "dotSmile")], [props(FRIES + TRAYS)], extent=14, sfx=[fx("transition")])
S(31, 16, LUNCHC, cam([T2[0] + 0.4, 3.6, T2[1] - 4.6], [T2[0] - 0.4, 2.8, T2[1] + 1.2], "push", 0.35, fov=38, lat=0),
  [sitter("otis", T2[0] - 0.6, "dotSmile", [(W(31, 18), "bigHappy")]), sitter("dexPip", T2[0] + 2.0, "happyArcs")], [props(FRIES)], extent=10, sfx=[fx("chewing", word=W(31, 19), gain=-8)])
S(32, 0, STREET, cam([X, 7.0, -6], [X, 4.0, -28], "push", 0.2, fov=56),
  [A("mateA", [X - 4, -27], ("cam", 10), "bigHappy"), A("mateC", [X + 3.6, -26], ("cam", -10), "laugh"), A("hale", [X + 0.4, -31], ("cam", 0), "dotSmile")],
  [flock(18, (X - 40, 10, -50, X + 40, 20, -10), (0.3, 0, 0.12), 1.6)], crowds=[LAWN_KIDS(15, 20, "cheer")], extent=34, sfx=[fx("transition")])
S(32, 8, STREETC, cam([120.5, 3.4, -18], [118.4, 3.0, -28], "push", 0.25, fov=40, lat=0.6),
  [A("mateA", [121.5, -23.6], 0, "dotSmile", [(W(32, 13), "bigHappy")]), A("mateB", [116.6, -29], 60, "whisper", [(W(32, 12), "bigHappy")], talk=[W(32, 8), W(32, 15)]), A("mateD", [118.6, -29.4], -60, "laugh")],
  [bird(None, 1.0, path=[{"f": 0, "pos": [112, 9, -36]}, {"f": Wf(W(32, 13), 4), "pos": [121.5, 4.75, -23.6]}])], crowds=[LAWN_KIDS()], extent=18,
  sfx=[fx("pop_soft", word=W(32, 14))])
S(33, 0, STREETC, cam([BUS[0] + 1.6, 3.2, -0.5], [BUS[0] + 1.8, 2.6, 6.0], "push", 0.3, fov=42),
  [A("pipB", [BUS[0] + 1.8, 6.4], ("cam", 0), "bigHappy", [(W(33, 6), "laugh")], clips=[("castUpBoth", W(33, 5))]), A("dexPip", [BUS[0] + 4.2, 7.4], ("cam", -25), "happyArcs")],
  [props(STOP_P), bird(None, 0.9, path=[{"f": 0, "pos": [BUS[0] - 6, 9, 2]}, {"f": Wf(W(33, 6), 4), "pos": [BUS[0] + 1.8, 3.4, 6.2]}])], extent=12, sfx=[fx("transition"), fx("bell_pop", word=W(33, 6))])
S(33, 9, STREETC, cam([ROW2["otis"][0] - 1.0, 3.9, -19.5], [ROW2["otis"][0], 3.3, -26], "push", 0.3, fov=40),
  [A("otis", ROW2["otis"], ("cam", 0), "blank", [(W(33, 12), "dotSmile")], clips=[("nod", W(33, 13))]), A("juno", ROW1["juno"], 180, "neutralTalk")], crowds=[LAWN_KIDS(16)], extent=12)
S(34, 0, JUNO_B, cam(*B_WIDE2, "push", 0.2, fov=46), [A("junoB", STAND, ("cam", -40), "dotSmile")],
  [bird(PIL2, 1.8, yaw=-30, path=fly_in(PIL2, 0, Wf(W(34, 4), 2)), say=[[Wf(W(34, 5)), 400]], glow=0.08)], extent=20, sfx=[fx("transition"), fx("whoosh_short", word=W(34, 2))])
S(34, 5, JUNO_B, cam(*near(STAND, "juno", (1.6, 5.8)), "push", 0.3, lat=0), [A("junoB", STAND, -40, "dotSmile", [(W(34, 6), "happyArcs")], look_=[-0.05, 0])],
  [bird(PIL2, 1.8, yaw=-30, say=[[0, 400]], glow=0.08)], extent=12, sfx=[fx("bell_pop", word=W(34, 7), gain=-6)])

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
place = lambda s: (s["set"], json.dumps((s.get("setParams") or {}).get("theme")), (s.get("setParams") or {}).get("night"))   # the street, the school lawn and the lunch yard are one place
cpos = lambda s: s["camera"]["keys"][0]["pos"]
for i in range(1, len(shots)):
    same = place(shots[i]) == place(shots[i - 1]) and (shots[i]["set"] == "suburb" or math.dist(cpos(shots[i]), cpos(shots[i - 1])) < 40)
    if same and "sfx" in shots[i]:
        shots[i]["sfx"] = [x for x in shots[i]["sfx"] if x["type"] != "transition"]
        if not shots[i]["sfx"]: del shots[i]["sfx"]
assert all(wc[i] < wc[i + 1] for i in range(len(shots))), [(shots[i]["id"], wc[i], wc[i + 1]) for i in range(len(shots)) if wc[i] >= wc[i + 1]]

story = {"audio": "audio/paper-birds.wav", "names": ["Juno", "Dex", "Otis", "Hale", "Hale's", "Mr.", "Juno's"],
         "sfx": [], "endHoldFrames": END_HOLD, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
