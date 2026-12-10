# "The Lie Glow" (2026-12-05): story.json from the approved script, cast and preview.
#   python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/lie-glow)
# Visual rules of this video: line 1 is full colour (the rule is on screen at once: a red glow on a liar's head).
# Lines 2-12 are Rory's red-blind world (shot cvd = 1): Mom glows the whole time, but he (and nearly the viewer) can't see
# it. Line 13 snaps to colour as the test glasses go on. Line 18 re-shows Mom's lies in full colour. Mom's head goes dark
# on her one true line ("I'm sorry, Rory"), then blazes brighter than ever on the last line.
# Carried over: ("cam", turn) yaws, cameras 6+ studs away, pushes 0.3+, actors in FRONT of the kitchen island.
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
from make_preview import L, Lyaw, look
os.chdir(_cwd)

LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off

HOUSE = 5   # Rory's house: green door (house 3's red door fights the glow)
def H(lx, lz): p = L(HOUSE, lx, 0, lz); return [p[0], p[2]]
def HL(lx, ly, lz): return L(HOUSE, lx, ly, lz)
def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank",
        "smug": "happyArcs", "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "eyesClosedTalk": "eyesClosedTalk", "disgust": "nervous", "mouthSmall": "worried"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), walk=None, run=False, talk=None, prop=None, y=None, look_=None, path=None, glow=None):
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
    if glow is not None:   # a number, or (start, (word | -frame, v), ...)
        g = [glow] if not isinstance(glow, tuple) else list(glow)
        a["glow"] = {"keys": [{"f": 0, "v": g[0]}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in g[1:]]}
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

HEAD = {"rory": 3.75, "jace": 3.75}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def near(pos, ch, d=(0, 8), up=0.5, low=-0.3, y=0):
    """camera d = (dx, dz) from an actor; aimed a little below the head so the face sits in the upper half of the frame"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]

def SC(kind, **p):
    if kind == "court": return dict(set="lindenCourt", setParams={**({"night": True, "litWindows": 6} if p.get("night") else {})}, mode="night" if p.get("night") else p.get("mode", "autumn"))
    if kind == "home": return dict(set="modernHome", setParams={k: v for k, v in p.items() if k in ("room", "night", "sneakers")}, mode="inNight" if p.get("night") else "in")
    if kind == "town": return dict(set="suburb", setParams={"lunch": True}, mode=p.get("mode", "autumn"))
SCHOOL = SC("town"); KITCHEN = SC("home", room="kitchen"); KNIGHT = SC("home", room="kitchen", night=True)
COURT = SC("court"); CNIGHT = SC("court", night=True)

# places
JZ, RL, KA = [107.6, -23.5], [104.0, -23.5], [110.8, -23.5]              # lunch table at (106, -20): Jace, Rory, a classmate
AR, PK = [128.0, -23.5], [131.4, -23.0]                                   # art at the (129, -20) table: Rory, Ms. Park
MP, RP, MA, MB2 = [117.5, -40], [119.2, -41.6], [116.0, -38.2], [119.3, -37.9]   # pickup at the school front
NU, RN = [123.0, -37.5], [123.4, -33.6]                                   # the nurse and Rory, lawn by the school
KM, KR = [-8.5, -0.6], [-5.6, 1.4]                                        # kitchen: Mom in front of the island, Rory
MD = H(-4, 2.4)                                                           # Mom on the doorstep (porch top y 0.7)

shots = []
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, focus=None, cvd=None):
    sc = dict(scene); mode = sc.pop("mode")
    t = camera["keys"][0]["target"] if camera["keys"][0].get("u") is not None or len(camera["keys"]) < 3 else camera["keys"][1]["target"]
    p = camera["keys"][0]["pos"] if camera["keys"][0].get("f") != -6 else camera["keys"][1]["pos"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": W(line, off), **sc, "look": "DAY_SUN", "lookOverrides": look(p, t, mode),
         "actors": [dict(a) for a in actors], "camera": camera, "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent or max(16, min(90, math.dist(p, t) * 1.6))}}
    if cvd is not None: s["cvd"] = [{"f": 0, "v": cvd}] if not isinstance(cvd, list) else [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in cvd]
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
def table_kids(face="laugh", point=None):
    out = [A("cardKidA", [127.5, -23.5], 0, face), A("ashA", [130.5, -23.5], 0, face), A("cardKidB", [141.5, -27.5], 0, face), A("ashB", [144.5, -27.5], 0, face)]
    if point is not None:
        for a in out[:2]: a.setdefault("clips", []).append({"clip": "pointUp", "word": point})
    return out
G = 1.0   # Mom's everyday glow (a lie a minute)

# ================================================================ 1: the rule, full colour
c1 = [106.8, 6.0, -14.0]
S(1, 0, SCHOOL, cam(*near(JZ, "jace", (-0.6, 8.0)), "push", 0.35, lat=0), [A("jace", JZ, ("cam", 0), "smug", [(W(1, 6), "hollowShock")], talk=[W(1, 0), W(1, 4)], glow=(0, (W(1, 2), 1.4)))],
  sfx=[fx("riser_burst", word=W(1, 2), lead=0.3, gain=-8)])
S(1, 7, SCHOOL, cam([138.5, 7.5, -13], [143, 3.2, -27], "pull", 0.2), [A("jace", JZ, 20, "hollowShock", glow=1.2), A("ashB", [144.5, -27.5], 0, "nervous", glow=1.0), A("cardKidA", [127.5, -23.5], 0, "laugh"), A("ashA", [130.5, -23.5], 0, "laugh"), A("cardKidB", [141.5, -27.5], 0, "bigHappy")],
  extent=70, sfx=[fx("transition")])
S(1, 11, SCHOOL, cam([128.4, 5.6, -13.0], [129, 3.6, -23.5], "whip"), [A("cardKidA", [127.5, -23.5], ("cam", 20), "laugh", clips=[("pointUp", W(1, 12))]), A("ashA", [130.5, -23.5], ("cam", -20), "nervous", glow=1.1, look_=[0, -0.04])])

# ================================================================ 2-12: Rory's red-blind world (cvd 1)
S(2, 0, COURT, cam(HL(-1.0, 4.6, 13.5), HL(-4.4, 3.4, 3.4), "push", 0.3), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, glow=G), A("rory", H(-5.6, 4.6), ("cam", 30), "bigHappy")], cvd=1, sfx=[fx("transition")])
S(2, 6, COURT, cam(HL(-3.4, 5.6, 9.0), HL(-4, 4.6, 2.4), "push", 0.4, lat=0.4), [A("mom", MD, ("cam", 0), "happyArcs", y=0.7, glow=G)], cvd=1, sfx=[fx("pop_soft", word=W(2, 7))])
S(3, 0, COURT, cam(HL(-1.4, 4.8, 24), HL(-5, 3.4, 10), "hold"), [A("mom", H(-5.8, 5.5), Lyaw(HOUSE, 0), "dotSmile", walk=H(-5.8, 13.5), glow=G), A("rory", H(-3.8, 5.5), Lyaw(HOUSE, 0), "bigHappy", walk=H(-3.8, 13.5))], cvd=1)
S(3, 5, CNIGHT, cam(HL(-2.2, 4.8, 1.8), HL(-4, 3.6, 13), "push", 0.3), [A("mom", H(-4, 15), Lyaw(HOUSE, 180), "worried", walk=H(-4, 8), prop="groceryBag", glow=G)], cvd=1, sfx=[fx("crickets", dur=2.0, gain=-12)])
S(4, 0, SCHOOL, cam(*near(JZ, "jace", (-1.2, 8.5)), "push", 0.35), [A("jace", JZ, ("cam", 0), "smug", talk=[W(4, 1), W(4, 7)], glow=(0, (W(4, 2), 1.3))), A("rory", RL, ("cam", 30), "neutralTalk")], cvd=1, sfx=[fx("transition")])
S(4, 8, SCHOOL, cam([106.0, 7.4, -7.5], [106.0, 3.0, -23.5], "push", 0.25), [A("jace", JZ, ("cam", -10), "nervous", glow=1.3), A("rory", RL, ("cam", 15), "neutralTalk", [(W(4, 16), "laugh")]), A("ashA", [100.8, -23.5], ("cam", 30), "laugh", clips=[("pointUp", W(4, 11))]), A("cardKidA", [111.0, -23.5], ("cam", -30), "laugh", clips=[("pointUp", W(4, 11))])], cvd=1, extent=34, sfx=[fx("crowd_cheer", word=W(4, 15), gain=-12, dur=1.6)])
S(4, 17, SCHOOL, cam(*near(RL, "rory", (-1.0, 7.5)), "push", 0.35), [A("rory", RL, ("cam", 0), "neutralTalk", [(W(4, 19), "laugh")], look_=[0.05, 0])], cvd=1)
S(5, 0, SCHOOL, cam(*near(PK, "park", (1.4, 8.5)), "push", 0.35), [A("park", PK, ("cam", -30), "neutralTalk", [(W(5, 5), "worried")], talk=[W(5, 4), W(5, 11)]), A("rory", AR, ("cam", 45), "bigHappy", prop="clipboard", clips=[("presentPlate", -1)])], cvd=1, sfx=[fx("transition")])
S(5, 7, SCHOOL, cam(*near(AR, "rory", (-0.8, 7.2)), "push", 0.35), [A("rory", AR, ("cam", 10), "bigHappy", [(W(5, 11), "happyArcs")], prop="clipboard", clips=[("presentPlate", -1)])], cvd=1)
S(6, 0, KNIGHT, cam([-2.2, 6.6, 9.5], [-7.2, 3.0, -0.6], "push", 0.25), [A("mom", KM, yaw_to(KM, KR) - 20, "dotSmile", glow=G), A("rory", KR, yaw_to(KR, KM) + 25, "neutralTalk")], cvd=1, sfx=[fx("transition"), fx("cutlery_clink", at=6, gain=-10)])
S(6, 4, KNIGHT, cam([-3.6, 4.6, 5.6], [-8.6, 4.2, -0.6], "push", 0.3), [A("mom", KM, ("cam", 12), "dotSmile", [(W(6, 7), "eyesClosedTalk")], talk=[W(6, 5), W(6, 7)], glow=G), A("rory", KR, yaw_to(KR, KM) - 10, "neutralTalk")], cvd=1)
S(6, 8, KNIGHT, cam([-7.4, 5.0, 8.2], [-7.2, 3.6, 0.2], "push", 0.3), [A("mom", KM, ("cam", 20), "dotSmile", prop="pizza", clips=[("presentPlate", W(6, 9))], glow=G), A("rory", KR, ("cam", -40), "bigHappy")], cvd=1)
S(7, 0, KNIGHT, cam(*near(KR, "rory", (1.2, 7.0)), "push", 0.35), [A("rory", KR, ("cam", -25), "worried", talk=[W(7, 1), W(7, 5)], look_=[-0.05, -0.04])], cvd=1)
S(7, 6, KNIGHT, cam(*near(KM, "mom", (0.8, 7.5)), "push", 0.4), [A("mom", KM, ("cam", 10), "eyesClosedTalk", [(W(7, 10), "dotSmile")], talk=[W(7, 8), W(7, 11)], glow=G)], cvd=1)
S(8, 0, SCHOOL, cam([117.2, 5.4, -25.5], [117.5, 3.2, -40], "push", 0.3), [A("mom", MP, ("cam", 0), "dotSmile", glow=G), A("rory", RP, ("cam", -10), "bigHappy"), A("momA", MA, yaw_to(MA, MP), "worried"), A("momB", MB2, yaw_to(MB2, MP), "worried")], cvd=1, sfx=[fx("transition")])
S(8, 3, SCHOOL, cam([117.6, 5.0, -47.5], [117.6, 3.8, -38.1], "push", 0.3), [A("momA", MA, yaw_to(MA, MP), "disgust", look_=[0.04, -0.06]), A("momB", MB2, yaw_to(MB2, MP), "worried", look_=[-0.04, -0.06])], cvd=1)
S(8, 10, SCHOOL, cam(*near(MP, "mom", (0.4, 7.5)), "push", 0.4), [A("mom", MP, ("cam", 0), "dotSmile", glow=G)], cvd=1, sfx=[fx("pop_soft", word=W(8, 12))])
S(9, 0, SCHOOL, cam(*near(RP, "rory", (1.0, 7.0)), "push", 0.35), [A("rory", RP, ("cam", -20), "smug", look_=[-0.05, 0])], cvd=1)
S(9, 5, SCHOOL, cam([118.4, 6.2, -24.0], [118.4, 3.4, -38.0], "hold"), [A("mom", [117.4, -40], 0, "dotSmile", walk=[117.4, -31.5], glow=G), A("rory", [119.0, -40], 0, "bigHappy", walk=[119.0, -31.5])], cvd=1)
S(10, 0, SCHOOL, cam([121.0, 6.4, -24.0], [123.2, 3.2, -36.5], "push", 0.3), [A("nurse", NU, yaw_to(NU, RN), "dotSmile", prop="clipboard"), A("rory", RN, yaw_to(RN, NU) + 20, "nervous"), A("cardKidA", [120.6, -33.0], 160, "neutralTalk"), A("ashB", [119.4, -32.2], 160, "neutralTalk")],
  cvd=1, sfx=[fx("transition")])
S(11, 0, SCHOOL, cam([126.8, 5.4, -28.6], [123.0, 3.8, -37.5], "push", 0.35), [A("nurse", NU, ("cam", 0), "neutralTalk", [(W(11, 9), "worried")], prop="clipboard", clips=[("presentPlate", W(11, 2))]), A("rory", RN, yaw_to(RN, NU), "neutralTalk")], cvd=1)
S(11, 11, SCHOOL, cam(*near(NU, "nurse", (0.6, 7.2)), "push", 0.4), [A("nurse", NU, ("cam", 0), "worried", talk=[W(11, 11), W(11, 16)], prop="clipboard")], cvd=1)
S(11, 15, SCHOOL, cam([122.2, 4.2, -43.6], [123.4, 3.4, -33.6], "push", 0.35), [A("rory", RN, ("cam", 0), "hollowShock")], cvd=1, sfx=[fx("pop", word=W(11, 16))])
S(12, 0, SCHOOL, cam([121.6, 4.8, -26.0], [123.3, 3.4, -35.4], "push", 0.35), [A("nurse", NU, yaw_to(NU, RN), "dotSmile", clips=[("reachForward", W(12, 1))]), A("rory", RN, ("cam", 40), "nervous")], cvd=1)

# ================================================================ 13: the glasses - colour
RG = [124.6, -30.5]
S(13, 0, SCHOOL, cam([123.6, 4.4, -21.0], [124.6, 3.2, -30.5], "push", 0.3, lat=0.3), [A("roryG", RG, ("cam", 0), "hollowShock", [(W(13, 3), "bigHappy")]),
  A("jace", [127.0, -38.5], ("cam", -15), "laugh", glow=1.2), A("ashB", [129.2, -37.4], ("cam", -30), "neutralTalk")],
  cvd=[(0, 1), (W(13, 2), 0)], sfx=[fx("riser_burst", word=W(13, 2), lead=0.6, gain=-4), fx("bell_pop", word=W(13, 2))])
S(13, 5, SCHOOL, cam([117.5, 5.5, -12], [117.5, 6, -48], "crane", 0.15), [A("cardKidA", [115.6, -27], ("cam", 15), "bigHappy"), A("ashA", [119.6, -29], ("cam", -15), "laugh"), A("cardKidB", [117.8, -33], ("cam", 0), "happyArcs")], extent=60, sfx=[fx("whoosh_quick")])
S(13, 8, SCHOOL, cam(*near(JZ, "jace", (1.0, 8.0)), "whip"), [A("jace", JZ, ("cam", -10), "laugh", [(W(13, 11), "smug")], glow=1.3), A("ashA", [104.4, -23.5], ("cam", 30), "bigHappy")])
S(14, 0, COURT, cam(HL(-2.2, 4.4, 4.6), HL(-4, 3.2, 18), "push", 0.25), [A("roryG", H(-4, 22), Lyaw(HOUSE, 180), "bigHappy", run=True, walk=H(-4, 10.5))], extent=30, sfx=[fx("transition"), fx("whoosh_short", at=8)])

# ================================================================ 15-22: the truth
S(15, 0, COURT, cam(HL(-2.6, 4.6, 12.5), HL(-4, 4.0, 2.4), "push", 0.3), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, glow=(G, (W(15, 6), 2.0))), A("roryG", H(-6.2, 7.4), Lyaw(HOUSE, 20), "bigHappy")], extent=22, sfx=[fx("creak", at=2)])
S(15, 6, COURT, cam(HL(-3.6, 5.4, 9.2), HL(-4, 4.6, 2.4), "push", 0.4, lat=0.3), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, talk=[W(15, 6), W(15, 9)], glow=2.0)], sfx=[fx("riser", word=W(15, 6), dur=1.5, gain=-8)])
S(16, 0, COURT, cam(HL(-5.2, 4.4, 3.2), HL(-6.2, 3.4, 7.4), "push", 0.35), [A("roryG", H(-6.2, 7.4), ("cam", 0), "hollowShock")], sfx=[fx("pop", word=W(16, 4))])
S(16, 3, COURT, cam(HL(-4.2, 5.6, 8.0), HL(-4, 4.8, 2.4), "dutch", fov=42), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, glow=2.2)])
S(17, 0, SCHOOL, cam([117.2, 5.4, -25.5], [117.5, 3.2, -40], "push", 0.3), [A("mom", MP, ("cam", 0), "dotSmile", glow=1.6), A("rory", RP, ("cam", -10), "bigHappy"), A("momA", MA, yaw_to(MA, MP), "worried"), A("momB", MB2, yaw_to(MB2, MP), "worried")], sfx=[fx("transition")])
S(18, 0, KNIGHT, cam(*near(KM, "mom", (0.8, 7.5)), "push", 0.4), [A("mom", KM, ("cam", 10), "eyesClosedTalk", talk=[W(18, 0), W(18, 2)], glow=1.6)], sfx=[fx("pop_b", word=W(18, 3))])
S(18, 4, CNIGHT, cam(HL(-2.4, 4.6, 12.0), HL(-4, 4.2, 6.0), "push", 0.35), [A("mom", H(-4, 6.4), ("cam", 0), "dotSmile", prop="groceryBag", talk=[W(18, 4), W(18, 5)], glow=1.6)], sfx=[fx("pop_b", word=W(18, 6))])
S(18, 7, KNIGHT, cam([-7.4, 5.0, 8.2], [-7.2, 3.8, 0.2], "push", 0.3), [A("mom", KM, ("cam", 20), "dotSmile", prop="pizza", clips=[("presentPlate", -1)], talk=[W(18, 7), W(18, 11)], glow=1.6), A("rory", KR, ("cam", -40), "bigHappy")], sfx=[fx("pop_b", word=W(18, 12))])
S(19, 0, SCHOOL, cam([117.6, 5.0, -47.5], [117.6, 3.8, -38.1], "push", 0.3), [A("momA", MA, yaw_to(MA, MP), "worried", look_=[0.04, -0.06]), A("momB", MB2, yaw_to(MB2, MP), "worried", look_=[-0.04, -0.06]), A("mom", MP, 180, "dotSmile", glow=1.6)])
S(19, 4, COURT, cam(*near(H(-6.2, 7.4), "rory", (-1.4, -4.2)), "push", 0.35), [A("roryG", H(-6.2, 7.4), ("cam", 0), "worried")])
S(20, 0, COURT, cam(HL(-5.2, 4.8, 12.6), HL(-4, 4.2, 2.4), "push", 0.35), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, glow=2.0), A("roryG", H(-7.2, 6.4), Lyaw(HOUSE, 25), "worried")], extent=20)
S(20, 9, COURT, cam(HL(-3, 5, 22), HL(-4, 4, 2.4), "crane", 0.3), [A("mom", MD, ("cam", 0), "dotSmile", y=0.7, glow=2.2), A("roryG", H(-5.6, 6.8), Lyaw(HOUSE, 20), "worried")], extent=40, sfx=[fx("whoosh_air")])
S(21, 0, KNIGHT, cam([-3.6, 4.6, 5.6], [-8.6, 4.2, -0.6], "push", 0.35), [A("mom", KM, ("cam", 12), "eyesClosedTalk", prop="pizza", clips=[("presentPlate", -1)], glow=1.6), A("rory", KR, yaw_to(KR, KM) - 10, "bigHappy")], sfx=[fx("transition")])
S(22, 0, SCHOOL, cam([117.6, 5.0, -47.5], [117.6, 3.8, -38.1], "push", 0.35), [A("momA", MA, yaw_to(MA, MP), "worried", [(W(22, 5), "mouthSmall")]), A("momB", MB2, yaw_to(MB2, MP), "worried")])
S(22, 7, SCHOOL, cam(*near(MB2, "momB", (-1.6, -7.2)), "push", 0.4), [A("momB", MB2, ("cam", 0), "worried", [(W(22, 8), "eyesClosedTalk")])])

# ================================================================ 23-25: the hug; her one true line
HM, HR = H(-4.6, 7.0), H(-3.0, 7.9)
S(23, 0, COURT, cam(HL(-1.0, 4.8, 16.5), HL(-3.8, 3.8, 7.4), "push", 0.35), [A("mom", HM, yaw_to(HM, HR) - 25, "hollowShock", [(W(23, 3), "eyesClosedTalk")], glow=2.0), A("roryG", HR, yaw_to(HR, HM) + 30, "eyesClosedTalk", clips=[("pushBoth", W(23, 1))])], extent=20, sfx=[fx("transition")])
S(23, 5, COURT, cam(HL(-7.4, 4.4, 10.4), HL(-3.0, 3.4, 7.9), "push", 0.35), [A("roryG", HR, ("cam", 25), "eyesClosedTalk", talk=[W(23, 5), W(23, 11)], clips=[("pushBoth", -1)]), A("mom", HM, yaw_to(HM, HR) - 25, "eyesClosedTalk", glow=2.0)])
S(24, 0, COURT, cam(*near(HM, "mom", (-0.6, 7.0)), "push", 0.4), [A("mom", HM, ("cam", -15), "worried", [(W(24, 3), "eyesClosedTalk")], talk=[W(24, 3), W(24, 5)], glow=(2.0, (W(24, 3), 0)))], sfx=[fx("riser_fear", word=W(24, 3), dur=1.2, gain=-14)])
S(24, 6, COURT, cam(HL(-2.2, 5.4, 15.0), HL(-3.8, 4.2, 7.4), "push", 0.35), [A("mom", HM, yaw_to(HM, HR) - 25, "eyesClosedTalk"), A("roryG", HR, yaw_to(HR, HM) + 30, "bigHappy", clips=[("pushBoth", -1)])], sfx=[fx("bell_pop", word=W(24, 8))])
S(25, 0, KITCHEN, cam([-2.2, 6.6, 9.5], [-7.2, 3.0, -0.6], "push", 0.3), [A("mom", KM, yaw_to(KM, KR) - 20, "laugh", prop="pizza"), A("roryG", KR, yaw_to(KR, KM) + 25, "bigHappy", prop="pizza")], sfx=[fx("transition"), fx("cutlery_clink", at=6, gain=-10)])
S(25, 5, KITCHEN, cam(*near(KM, "mom", (1.0, 7.5)), "push", 0.4), [A("mom", KM, ("cam", 10), "bigHappy", prop="pizza", clips=[("presentPlate", -1)])])

# ================================================================ 26-28: the next danger
S(26, 0, CNIGHT, cam(HL(4, 6.5, 32), HL(-1, 4, 0), "push", 0.3), extent=50, sfx=[fx("transition"), fx("crickets", dur=2.5, gain=-10)])
S(26, 3, KNIGHT, cam(*near(KM, "mom", (1.2, 7.5)), "push", 0.35), [A("mom", KM, ("cam", 15), "worried", prop="phone", look_=[0.03, 0.02])], sfx=[fx("riser_fear", dur=2.5, gain=-6)])
S(27, 0, KNIGHT, cam(*near(KR, "rory", (1.6, 7.0)), "push", 0.35), [A("roryG", KR, ("cam", -30), "worried", look_=[-0.05, -0.02])])
S(27, 3, KNIGHT, cam([-4.8, 5.2, 5.8], [-8.5, 4.2, -0.6], "push", 0.3), [A("mom", KM, ("cam", 10), "worried", [(W(27, 3), "dotSmile")], prop="phone", talk=[W(27, 6), W(27, 8)], glow=(0, (W(27, 6), 1.6)))])
S(28, 0, KNIGHT, cam([-5.0, 5.0, 4.2], [-8.5, 4.6, -0.6], "dutch", fov=42), [A("mom", KM, ("cam", 10), "dotSmile", glow=(1.6, (W(28, 4), 2.6)))], sfx=[fx("riser_burst", word=W(28, 5), lead=1.2, gain=-2)])

# ---- every face alive
cues = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (cues[i] + cues[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and PAIR[a["faces"][0]["v"]] != a["faces"][0]["v"] and cues[i + 1] - cues[i] > 2:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
assert all(cues[i] < cues[i + 1] for i in range(len(shots))), [(shots[i]["id"], cues[i], cues[i + 1]) for i in range(len(shots)) if cues[i] >= cues[i + 1]]

story = {"audio": "audio/lie-glow.wav", "names": ["Mom", "Jace", "Jace's", "Ms.", "Park", "Rory"],
         "sfx": [], "endHoldFrames": 32, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
