# "The Love Counter" (2026-12-04): story.json from the approved 90 s script, cast and preview.
#   python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/love-counter)
# New rules applied (viral research, lab/lessons.md): the rule is on screen in the first frame (a glowing number over
# every head); every scene shows the rule (counters on all actors); the twist turns the rule around; cliffhanger ending.
# Carried over: ("cam", turn) yaws for close/medium actors, cameras 6+ studs away, pushes 0.3+, one picture per ~1.2 s.
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
from make_preview import L, Lyaw, look
os.chdir(_cwd)
CAST = json.load(open(os.path.join(HERE, "cast.json")))
NUMS = {"ashA": 6, "ashB": 3, "cardKidA": 9, "cardKidB": 4, "townieB": 12, "townieA": 7, "gran": 23, "abernathy": 15, "nia": 5, "mom": 1, "theo": 0, "brock": 42, "cousinA": 8, "cousinB": 6}

LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off

def H(i, lx, lz): p = L(i, lx, 0, lz); return [p[0], p[2]]
def Y(i, d=0): return Lyaw(i, d)
def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank",
        "smug": "happyArcs", "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "eyesClosedTalk": "eyesClosedTalk",
        "disgust": "nervous", "grittedAngry": "worried", "mouthSmall": "worried"}
THEO = 0  # Theo's number for the current part of the story (set as the script goes)
def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), walk=None, run=False, talk=None, prop=None, y=None, look_=None, path=None, count=None, dim=False):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "runLeaning" if run else "walk", "at": -1000}] if (walk or run or path) else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if walk: a["to"] = list(walk)
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    base = THEO if ch == "theo" else NUMS.get(ch, 3)
    if count is None: keys = [{"f": 0, "v": base}]
    elif isinstance(count, int): keys = [{"f": 0, "v": count}]
    else: keys = [{"f": 0, "v": count[0]}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in count[1:]]
    a["counter"] = {"keys": keys, **({"dim": True} if dim else {})}
    return a

def cam(p, t, move="push", amt=0.3, fov=47, lat=1.2):
    p, t = list(p), list(t)
    d = [t[i] - p[i] for i in range(3)]
    side = [d[2], 0, -d[0]]; n = math.hypot(side[0], side[2]) or 1; side = [side[0] / n, 0, side[2] / n]
    if move == "push": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * amt + side[i] * lat for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "pull": k = [{"u": 0, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "linear"}, {"u": 1, "pos": p, "target": t, "ease": "linear"}]
    elif move == "whip":
        t0 = [t[i] + side[i] * 9 for i in range(3)]
        k = [{"f": -6, "pos": p, "target": t0}, {"f": 0, "pos": p, "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * 0.15 for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "crane": k = [{"u": 0, "pos": [p[0], p[1] + amt * 30, p[2]], "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": p, "target": t, "ease": "easeInOutSine"}]
    elif move == "dutch": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * 0.3 for i in range(3)], "target": t, "ease": "easeOutCubic"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.08 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if move == "dutch": c["roll"] = 7
    return c

HEAD = {"theo": 3.85, "nia": 3.75, "brock": 4.5, "cousin": 2.8}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def near(pos, ch, d=(0, 8), up=0.6, low=0.1, y=0):
    """camera d = (dx, dz) from a world actor position, aimed a little above the head so the counter stays in frame"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]

def SC(kind, **p):
    if kind == "court": return dict(set="lindenCourt", setParams={"townLine": -150, **({"night": True, "litWindows": 6} if p.get("night") else {})}, mode="night" if p.get("night") else p.get("mode", "autumn"))
    if kind == "home": return dict(set="modernHome", setParams={k: v for k, v in p.items() if k in ("room", "night", "sneakers")}, mode="inNight" if p.get("night") else "in")
    if kind == "town": return dict(set="suburb", setParams={"lunch": True}, mode=p.get("mode", "autumn"))
SCHOOL = SC("town"); KITCHEN = SC("home", room="kitchen"); KNIGHT = SC("home", room="kitchen", night=True)
ROOM = SC("home", room="bedroom", sneakers="none"); RNIGHT = SC("home", room="bedroom", night=True, sneakers="none")
COURT = SC("court"); CNIGHT = SC("court", night=True)
RAIN = lambda c: {"type": "rain", "count": 2600, "box": [30, 24, 30], "centre": [c[0], 12, c[1]], "length": 2.2, "opacity": 0.45}
MB = [9.6, -40]; MAILBOX = {"type": "mailbox", "pos": [MB[0], 0, MB[1]], "yaw": -90}
LETTERS = {"type": "letters", "pos": [-6.5, 2.32, -6.5], "spread": 1.6, "count": 16, "box": [0.8, 1.6]}
TB = (106, -23.5)  # Theo's spot at the lunch table (north side of the table at (106, -20), facing +Z, school behind)

shots = []
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, focus=None):
    sc = dict(scene); mode = sc.pop("mode")
    t = camera["keys"][0]["target"] if camera["keys"][0].get("u") is not None or len(camera["keys"]) < 3 else camera["keys"][1]["target"]
    p = camera["keys"][0]["pos"] if camera["keys"][0].get("f") != -6 else camera["keys"][1]["pos"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": W(line, off), **sc, "look": "DAY_SUN", "lookOverrides": look(p, t, mode),
         "actors": [dict(a) for a in actors], "camera": camera, "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent or max(16, min(90, math.dist(p, t) * 1.6))}}
    if vfx: s["vfx"] = list(vfx)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append({"type": "whoosh_air", "at": 0, "lead": 0.15})
    if sx: s["sfx"] = sx
    shots.append(s)
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d
KIDS = [("cardKidA", 127.5, -23.5), ("ashA", 130.5, -23.5), ("cardKidB", 141.5, -27.5), ("ashB", 144.5, -27.5), ("townieB", 92, -27.5)]
def kids(face="neutralTalk", dim=False): return [A(c, [x, z], 0, face, dim=dim) for c, x, z in KIDS]

# ================================================================ 1-4: the rule, Theo's zero
c = [128.5, 5.4, -15.5]
S(1, 0, SCHOOL, cam([129, 5.6, -12.5], [129, 5.2, -23.5], "push", 0.3, lat=0), [A("cardKidA", [127.5, -23.5], ("cam", 15), "bigHappy"), A("ashA", [130.5, -23.5], ("cam", -15), "laugh")], sfx=[fx("pop_soft_in")])
S(1, 4, SCHOOL, cam([127, 11, -6], [129, 3, -24], "pull", 0.2), kids("bigHappy") + [A("brock", [123.5, -26], 0, "smug"), A("nia", [112.5, -25.5], 0, "dotSmile")], extent=70, sfx=[fx("transition")])
S(1, 14, SCHOOL, cam([142, 5.6, -18.5], [143, 5.0, -27.5], "whip"), [A("cardKidB", [141.5, -27.5], ("cam", 20), "happyArcs", clips=[("pointUp", W(1, 15))]), A("ashB", [144.5, -27.5], ("cam", -20), "laugh", look_=[0, -0.05])])
S(2, 0, SCHOOL, cam(*near(TB, "theo", (-1.2, 7.0)), "whip"), [A("theo", TB, ("cam", 0), "blank", [(W(2, 5), "worried")], look_=[0, -0.04])], sfx=[fx("pop_soft", word=W(2, 5))])
S(2, 6, SCHOOL, cam([96, 12, 4], [104, 2, -22], "push", 0.25), [A("theo", TB, 20, "worried")] + kids(), extent=50)
S(3, 0, SCHOOL, cam([107.2, 5.8, -11.5], [107.6, 4.0, -23.5], "push", 0.3, lat=0), [A("theo", TB, ("cam", 0), "neutralTalk", [(W(3, 6), "worried")], prop="tray", clips=[("pushBoth", -1000)]),
  A("ashA", [108.6, -23.5], 0, "disgust", path=[{"u": 0, "pos": [108.6, -23.5]}, {"u": 0.25, "pos": [108.6, -23.5]}, {"u": 1, "pos": [114, -27]}]),
  A("cardKidB", [110.8, -23.5], 0, "worried", path=[{"u": 0, "pos": [110.8, -23.5]}, {"u": 0.15, "pos": [110.8, -23.5]}, {"u": 1, "pos": [117, -26]}])], extent=34)
S(3, 5, SCHOOL, cam([120, 5.2, -12], [114, 3.6, -25.5], "push", 0.3), [A("ashA", [111, -24.5], 60, "disgust", walk=[116, -27.5]), A("cardKidB", [113, -24], 70, "nervous", walk=[118.5, -26])], sfx=[fx("whoosh_quick")])
S(4, 0, COURT, cam(L(1, -2.2, 5.0, 11.5), L(1, -4, 4.6, 2.4), "push", 0.3), [A("theo", H(1, -4, 2.4), ("cam", 15), "dotSmile", y=0.7, talk=True)], sfx=[fx("transition")])
S(4, 5, KITCHEN, cam([-2.5, 5.4, 7.5], [-6.8, 4.2, -3.2], "push", 0.35), [A("mom", [-9.4, -6.8], ("cam", 20), "dotSmile", talk=True), A("theo", [-4.2, -0.6], ("cam", -30), "dotSmile")])

# ================================================================ 5-10: the three plants
S(5, 0, KNIGHT, cam([-5, 5.2, 4.5], [-9.4, 4.6, -6.8], "push", 0.35), [A("mom", [-9.4, -6.8], ("cam", 10), "neutralTalk", [(W(5, 3), "eyesClosedTalk")], prop="lunchbox", clips=[("presentPlate", W(5, 5))])], sfx=[fx("transition"), fx("clock_tick", dur=2.0, gain=-8)])
S(5, 11, KNIGHT, cam([-8.2, 3.4, -0.4], [-9.4, 6.2, -6.8], "push", 0.3, fov=44), [A("mom", [-9.4, -6.8], ("cam", 0), "dotSmile")], sfx=[fx("pop_soft_in", word=W(5, 15))])
S(5, 17, KNIGHT, cam([-2.6, 4.6, 5.2], [-4.6, 4.4, -0.4], "push", 0.3), [A("theo", [-4.6, -0.4], ("cam", 20), "dotSmile", [(W(5, 20), "happyArcs")], look_=[-0.03, -0.03])])
S(6, 0, SCHOOL, cam([119, 4.8, -2], [117, 4.2, -14], "whip"), [A("brock", [117, -16], 0, "smug", walk=[117, -11]), A("cardKidA", [114, -12], 120, "hollowShock", run=True, walk=[108, -8]), A("ashB", [120.5, -12.5], -120, "nervous", run=True, walk=[126, -9])], sfx=[fx("pop_b")])
S(6, 8, SCHOOL, cam(*near([117, -11], "brock", (1.6, 7.5), up=-2.8, low=1.6), "push", 0.3), [A("brock", [117, -11], ("cam", 0), "smug", [(W(6, 10), "laugh")])], sfx=[fx("pop_soft_in", word=W(6, 10))])
br, t7 = [112, -12], [109.6, -12.4]
S(7, 0, SCHOOL, cam([110.8, 4.8, -3.8], [110.8, 4.0, -12.2], "push", 0.3), [A("theo", t7, ("cam", -55), "neutralTalk", [(W(7, 1), "hollowShock")], prop="tray", clips=[("pushBoth", -1000)]),
  A("brock", br, ("cam", 55), "smug", [(W(7, 2), "laugh")], clips=[("castForward", W(7, 0))])], sfx=[fx("cutlery_clink", word=W(7, 2))])
S(7, 3, SCHOOL, cam([105.5, 2.6, -2.5], [110.6, 4.0, -12.8], "push", 0.35), [A("brock", br, ("cam", -20), "laugh", talk=True), A("theo", [108.6, -13.4], ("cam", 40), "hollowShock", [(W(7, 5), "worried")])],
  vfx=[{"type": "spill", "pos": [110.4, 0, -13], "yaw": 20, "kind": "tray"}], sfx=[fx("crowd_gasp", gain=-12)])
# pickup: the cousins stand on the end of a lunch bench so Brock can tie their shoes
PB = [(109.2, -17.4), (107.8, -17.4)]; BP = [111.4, -17.4]
S(8, 0, SCHOOL, cam([124, 6.5, -4], [112, 2.6, -16], "push", 0.25), [A("brock", BP, -90, "dotSmile", clips=[("reachForward", -4)]), A("cousinA", list(PB[0]), 90, "laugh", y=1.42), A("cousinB", list(PB[1]), 90, "bigHappy", y=1.42),
  A("theo", [121, -10], -120, "worried", look_=[0.03, 0])], extent=36, sfx=[fx("transition")])
S(8, 6, SCHOOL, cam([109.6, 4.2, -8.5], [109.8, 2.8, -17.4], "push", 0.35), [A("brock", BP, ("cam", 55), "dotSmile", [(W(8, 13), "happyArcs")], clips=[("reachForward", -2)]), A("cousinA", list(PB[0]), ("cam", -50), "laugh", y=1.42),
  A("cousinB", list(PB[1]), ("cam", -40), "happyArcs", y=1.42)], extent=20, sfx=[fx("pop_soft", word=W(8, 13))])
S(9, 0, SCHOOL, cam([107, 5.0, -15.5], [107.3, 3.6, -23.5], "push", 0.3), [A("theo", TB, ("cam", -20), "dotSmile", [(W(9, 6), "laugh")]), A("nia", [108.6, -23.5], ("cam", 20), "laugh", talk=True)],
  sfx=[fx("transition")])
NIA_H = [-58, 18]
S(9, 10, SC("town", mode="day"), cam([-55.5, 4.6, 9.5], [-58, 3.6, 18], "push", 0.35), [A("nia", NIA_H, ("cam", 15), "dotSmile", [(W(9, 14), "happyArcs")], prop="letter", clips=[("presentPlate", W(9, 11))])])
S(10, 0, ROOM, cam([4.5, 4.6, 5.5], [-1.5, 3.0, -4.2], "push", 0.3), [A("theo", [-1.6, -4.2], ("cam", 20), "blank", prop="shoebox")], vfx=[], sfx=[fx("transition")])
S(10, 10, ROOM, cam([1.2, 4.6, 2.5], [-1.6, 4.0, -4.2], "push", 0.4), [A("theo", [-1.6, -4.2], ("cam", 0), "blank", [(W(10, 12), "deadpan")], prop="shoebox")])

# ================================================================ 11-14: trying to be loved
S(11, 0, ROOM, cam([1.0, 3.2, 2.0], [-1.6, 6.0, -4.2], "push", 0.3, fov=44), [A("theo", [-1.6, -4.2], ("cam", 0), "grittedAngry", look_=[0, -0.05])], sfx=[fx("pop_soft_in")])
S(12, 0, SCHOOL, cam([136.5, 4.8, -16.5], [129, 3.6, -21.8], "push", 0.3), [A("theo", [129, -20.2], ("cam", -60), "bigHappy", prop="tray", clips=[("pushBoth", -1000)], talk=[W(12, 0), W(12, 6)]),
  A("cardKidA", [127.5, -23.5], 0, "deadpan", [(W(12, 4), "disgust")]), A("ashA", [130.5, -23.5], 0, "blank")], sfx=[fx("transition")])
S(12, 7, SCHOOL, cam([112.8, 4.8, -3.8], [112.8, 4.0, -12.2], "push", 0.35), [A("theo", [111.4, -12], ("cam", -55), "nervous", clips=[("reachForward", W(12, 9))]), A("brock", [114.2, -12.4], ("cam", 55), "smug", [(W(12, 12), "laugh")])], sfx=[fx("money", word=W(12, 12), gain=-6)])
S(13, 0, SCHOOL, cam(*near([114.2, -12.4], "brock", (-2.4, 7.0)), "push", 0.4), [A("brock", [114.2, -12.4], ("cam", 0), "laugh", [(W(13, 2), "smug")], talk=[W(13, 2), W(13, 5)])])
S(14, 0, SCHOOL, cam([111, 18, -2], [111, 1, -12], "pull", 0.3), [A("theo", [111, -12], 200, "worried", look_=[0, 0.05])], sfx=[fx("pop_soft")])

# ================================================================ 15-22: the letters stop; the mailbox
S(15, 0, COURT, cam(L(1, 1.5, 4.4, 10.5), L(1, -4, 3.6, 2), "push", 0.3), [A("theo", H(1, -4, 2), ("cam", 25), "worried", y=0.7, look_=[0, 0.05])], sfx=[fx("transition")])
S(16, 0, COURT, cam(L(1, 3.5, 5.0, 14), L(1, -4, 3.4, 2), "hold"), [A("theo", H(1, -4.5, 2), ("cam", 30), "worried", y=0.7)], sfx=[fx("clock_tick", dur=0.6, gain=-6)])
S(16, 2, SC("court", mode="day"), cam(L(1, 3.5, 5.0, 14), L(1, -4, 3.4, 2), "hold"), [A("theo", H(1, -3.5, 2), ("cam", 10), "nervous", y=0.7)], sfx=[fx("clock_tick", dur=0.6, gain=-6)])
S(16, 4, CNIGHT, cam(L(1, 3.5, 5.0, 14), L(1, -4, 3.4, 2), "push", 0.15), [A("theo", H(1, -4, 2), ("cam", 20), "blank", y=0.7)], sfx=[fx("clock_tick", dur=0.8, gain=-6)])
S(17, 0, RNIGHT, cam([4.5, 5.0, 6], [-1.6, 3.2, -4.2], "push", 0.3), [A("theo", [-1.6, -4.2], ("cam", 20), "worried", prop="shoebox")], sfx=[fx("transition")])
S(17, 6, RNIGHT, cam([5.5, 5.2, 6], [-3, 3.2, -4.5], "push", 0.3), [A("theo", [-1.8, -4.2], ("cam", 25), "worried", [(W(17, 9), "nervous")], prop="letter", clips=[("presentPlate", W(17, 7))])], vfx=[LETTERS])
S(18, 0, RNIGHT, cam([0.6, 4.6, 2.8], [-1.8, 3.8, -4.2], "push", 0.4, fov=42), [A("theo", [-1.8, -4.2], ("cam", 0), "worried", prop="letter", clips=[("presentPlate", -1)], look_=[0, 0.05])], vfx=[LETTERS])
S(18, 4, SC("town", mode="day"), cam([-56, 4.4, 11], [-58, 3.6, 18], "push", 0.4), [A("nia", NIA_H, ("cam", 10), "worried", [(W(18, 9), "nervous")], prop="letter", clips=[("presentPlate", -1)], talk=[W(18, 4), W(18, 13)])])
S(18, 9, RNIGHT, cam([0.4, 4.6, 2.2], [-1.8, 4.0, -4.2], "push", 0.45, fov=42), [A("theo", [-1.8, -4.2], ("cam", 0), "hollowShock", prop="letter", clips=[("presentPlate", -1)])], vfx=[LETTERS], sfx=[fx("riser", word=W(18, 12), lead=0.6, gain=-6)])
S(19, 0, RNIGHT, cam([11, 4.6, -0.5], [5.6, 3.6, -6], "push", 0.3), [A("theo", [5.6, -6], 90, "nervous", [(W(19, 4), "grittedAngry")], prop="letter", clips=[("reachForward", -1)])], sfx=[fx("transition")])
S(19, 7, RNIGHT, cam(*near([5.6, -6], "theo", (4.5, 5.0)), "push", 0.35), [A("theo", [5.6, -6], ("cam", 40), "eyesClosedTalk", [(W(19, 12), "dotSmile")], talk=[W(19, 7), W(19, 14)])])
S(20, 0, CNIGHT, cam([18, 9, -22], [4, 2, -38], "push", 0.25), [A("theo", [3.5, -24], 180, "grittedAngry", run=True, walk=[6.5, -36])], vfx=[RAIN([6, -30]), MAILBOX], extent=40, sfx=[fx("rain_heavy", dur=4.0, gain=-6), fx("thunder", gain=-6)])
S(20, 3, CNIGHT, cam([2.8, 3.6, -44], [5.2, 3.4, -30], "push", 0.3), [A("theo", [5.4, -28], 180, "grittedAngry", run=True, walk=[6.6, -37])], vfx=[RAIN([5, -36]), MAILBOX])
T4 = [7.4, -40]
S(21, 0, CNIGHT, cam([8.0, 4.4, -31.5], [8.4, 4.3, -40], "push", 0.3), [A("theo", T4, 62, "worried", [(W(21, 6), "hollowShock")], prop="letter", clips=[("reachForward", W(21, 2))], count=(0, (W(21, 7), 1)))],
  vfx=[RAIN([7, -40]), MAILBOX], extent=18, sfx=[fx("click", word=W(21, 4)), fx("bell_pop", word=W(21, 7))])
THEO = 1
S(21, 8, CNIGHT, cam([7.9, 2.9, -33.5], [7.4, 5.6, -40], "push", 0.3, fov=44), [A("theo", T4, ("cam", 0), "hollowShock", [(W(22, 0), "bigHappy")], look_=[0, -0.05])], vfx=[RAIN([7, -40]), MAILBOX], extent=18)
S(22, 0, CNIGHT, cam([4.6, 1.4, -36.2], [7.4, 4.6, -40], "pull", 0.35, fov=44), [A("theo", T4, ("cam", 0), "bigHappy", [(-12, "laugh")], clips=[("armsUp", -6)])], vfx=[RAIN([7, -40]), MAILBOX], extent=18, sfx=[fx("riser_burst", lead=0.6, gain=-6)])

# ================================================================ 23-27: the rule turns around
S(23, 0, CNIGHT, cam(*near(T4, "theo", (-1.6, 6.5)), "push", 0.35), [A("theo", T4, ("cam", 0), "bigHappy", [(W(23, 3), "hollowShock")], look_=[0, -0.05])], vfx=[RAIN([7, -40]), MAILBOX], extent=18)
S(24, 0, SCHOOL, cam([127, 10, -6], [129, 3.4, -24], "push", 0.25), kids("dotSmile") + [A("brock", [123.5, -26], 0, "neutralTalk")], extent=70, sfx=[fx("transition")])
S(24, 8, CNIGHT, cam(*near(T4, "theo", (-0.6, 5.8)), "push", 0.4), [A("theo", T4, ("cam", 0), "hollowShock", [(W(24, 12), "dotSmile")])], vfx=[RAIN([7, -40]), MAILBOX], extent=16, sfx=[fx("pop_soft_in", word=W(24, 12))])
S(25, 0, SCHOOL, cam([124, 6.5, -4], [112, 2.6, -16], "push", 0.3), [A("brock", BP, -90, "dotSmile", clips=[("reachForward", -2)]), A("cousinA", list(PB[0]), 90, "laugh", y=1.42), A("cousinB", list(PB[1]), 90, "bigHappy", y=1.42)], extent=30, sfx=[fx("transition")])
S(25, 6, SCHOOL, cam([109.6, 4.2, -8.5], [109.8, 2.8, -17.4], "push", 0.35), [A("brock", BP, ("cam", 55), "happyArcs", [(W(25, 9), "laugh")]), A("cousinA", list(PB[0]), ("cam", -50), "laugh", y=1.42), A("cousinB", list(PB[1]), ("cam", -40), "bigHappy", y=1.42)], extent=20)
S(26, 0, RNIGHT, cam([3.5, 4.4, 4.5], [-1.6, 3.2, -4.2], "push", 0.35), [A("theo", [-1.6, -4.2], ("cam", 20), "blank", prop="shoebox", count=0)], sfx=[fx("transition")])
S(26, 6, SCHOOL, cam([104.8, 5.2, -15.5], [106, 4.6, -23.5], "push", 0.35), [A("theo", TB, ("cam", 0), "deadpan", prop="tray", clips=[("pushBoth", -1000)], count=0)])
S(26, 10, SCHOOL, cam([107, 5.0, -15.5], [107.3, 3.6, -23.5], "push", 0.3), [A("theo", TB, ("cam", -20), "blank", count=0), A("nia", [108.6, -23.5], ("cam", 20), "dotSmile", [(W(26, 12), "worried")])])
S(27, 0, KNIGHT, cam([-5.2, 4.2, 3.8], [-9.4, 5.4, -6.8], "push", 0.35), [A("mom", [-9.4, -6.8], ("cam", 10), "dotSmile", [(W(27, 5), "happyArcs")], prop="lunchbox", clips=[("presentPlate", -1)])], sfx=[fx("transition")])

# ================================================================ 28-30: home
S(28, 0, CNIGHT, cam(L(1, -2.2, 4.8, 1.2), L(1, -4, 3.4, 14), "push", 0.2), [A("theo", H(1, -4, 17), Y(1), "laugh", run=True, walk=H(1, -4, 7.5))], vfx=[RAIN(H(1, -4, 10))], extent=30, sfx=[fx("transition"), fx("rain_heavy", dur=2.0, gain=-8)])
M5, T5 = [-6.2, -1.6], [-4.0, -1.6]
S(28, 6, KNIGHT, cam([-3.2, 4.8, 6.5], [-7.4, 4.4, -2.6], "whip"), [A("mom", [-7.4, -2.6], ("cam", 10), "neutralTalk", [(W(28, 9), "hollowShock")], prop="groceryBag")])
S(28, 9, KNIGHT, cam([-5.6, 5.0, 8.5], [-5.1, 4.6, -1.6], "push", 0.35), [A("mom", M5, yaw_to(M5, T5) - 30, "hollowShock", [(W(28, 12), "eyesClosedTalk")]), A("theo", T5, yaw_to(T5, M5) + 30, "eyesClosedTalk", clips=[("pushBoth", -2)])],
  vfx=[{"type": "spill", "pos": [-6.0, 0, 1.0], "yaw": -30, "kind": "groceries"}], extent=18, sfx=[fx("rice_spill", word=W(28, 12), gain=-4)])
S(29, 0, KNIGHT, cam(*near(M5, "mom", (1.6, 6.8), up=0.2, low=0.4), "push", 0.4), [A("mom", M5, ("cam", -20), "worried", [(W(29, 6), "eyesClosedTalk")], look_=[0.04, -0.05]), A("theo", T5, yaw_to(T5, M5) + 30, "eyesClosedTalk", clips=[("pushBoth", -1)])],
  vfx=[{"type": "spill", "pos": [-6.0, 0, 1.0], "yaw": -30, "kind": "groceries"}], extent=16)
S(30, 0, KNIGHT, cam([-3.2, 5.2, 5.0], [-4.0, 6.2, -1.6], "push", 0.35, fov=44), [A("theo", T5, ("cam", 20), "eyesClosedTalk", [(-10, "bigHappy")], count=(1, (-4, 2))), A("mom", M5, yaw_to(M5, T5) - 30, "eyesClosedTalk")],
  vfx=[{"type": "spill", "pos": [-6.0, 0, 1.0], "yaw": -30, "kind": "groceries"}], extent=16, sfx=[fx("bell_pop", at=4)])
THEO = 2

# ================================================================ 31-32: now; the next danger
S(31, 0, ROOM, cam([11, 4.6, -0.5], [5.6, 3.8, -6], "push", 0.3), [A("theo", [5.6, -6], ("cam", 50), "bigHappy", prop="letter", clips=[("presentPlate", -1)])], sfx=[fx("transition")])
S(31, 4, SC("town", mode="day"), cam([-56, 4.4, 11], [-58, 3.8, 18], "push", 0.35), [A("nia", NIA_H, ("cam", 10), "bigHappy", [(W(31, 6), "laugh")], prop="letter", clips=[("presentPlate", -1)])])
S(32, 0, CNIGHT, cam(L(1, 2, 6.5, 30), L(1, -1, 4, 0), "push", 0.3), extent=50, sfx=[fx("transition"), fx("crickets", dur=2.5, gain=-10)])
S(32, 5, KNIGHT, cam([-3.8, 5.4, 6.5], [-8.5, 5.0, -0.5], "push", 0.25), [A("mom", [-8.5, -0.6], ("cam", 10), "dotSmile")], sfx=[fx("riser_fear", dur=3.0, gain=-4)])
S(32, 10, KNIGHT, cam([-5.0, 5.2, 5.6], [-8.5, 5.6, -0.6], "dutch", fov=42), [A("mom", [-8.5, -0.6], ("cam", 10), "dotSmile", [(W(32, 13), "blank")], count=(1, (W(32, 13), 0)))], sfx=[fx("riser_burst", word=W(32, 13), lead=1.2, gain=-2)])

# ---- every face alive
cues = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (cues[i] + cues[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and PAIR[a["faces"][0]["v"]] != a["faces"][0]["v"] and cues[i + 1] - cues[i] > 2:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
assert all(cues[i] < cues[i + 1] for i in range(len(shots))), [(shots[i]["id"], cues[i], cues[i + 1]) for i in range(len(shots)) if cues[i] >= cues[i + 1]]

story = {"audio": "audio/love-counter.wav", "names": ["Theo", "Mom", "Mom's", "Brock", "Nia", "Nia's", "Friday", "Monday", "Sunday"],
         "sfx": [], "endHoldFrames": 32, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
