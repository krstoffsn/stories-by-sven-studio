# "Left Behind" (2026-12-04): story.json from the approved script, cast, sets and preview.
#   python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/left-behind)
# Shots are cut on word cues (about one picture a second), each with a camera move, living faces and sounds.
# Lessons applied: close-ups turn the actor toward the camera ("cam", turn); cameras stay 6+ studs from actors;
# bigger pushes (amt 0.3+); waves are staged 3/4 to the camera; brighter nights.
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
from make_preview import CAST, L, Lyaw, look, TOWN_LINE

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
def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), walk=None, run=False, talk=None, prop=None, y=None, look_=None, path=None):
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
    elif move == "truck": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + side[i] * amt * 10 for i in range(3)], "target": [t[i] + side[i] * amt * 10 for i in range(3)], "ease": "linear"}]
    elif move == "dutch": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * 0.35 for i in range(3)], "target": t, "ease": "easeOutCubic"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.08 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if move == "dutch": c["roll"] = 7
    return c

HEAD = {"ava": 3.75, "jonah": 3.9}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def front(i, lx, lz, ch, dist=8, side=1.6, up=0.5, low=0.3, y=0):
    h = hh(ch) + y; return L(i, lx + side, h + up, lz + dist), L(i, lx, h - low, lz)
def near(pos, ch, d=(0, 8), up=0.5, low=0.3, y=0):
    """camera d = (dx, dz) away from a world actor position, aimed at the head"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h - low, pos[1]]

# ---- scenes
def SC(kind, **p):
    if kind == "court":
        sp = {"townLine": TOWN_LINE, "leafCar": 1}
        sp.update({k: v for k, v in p.items() if k in ("moving", "movingAt", "night", "litWindows")})
        if p.get("moving") and p.get("movingAt") == 1: sp.pop("leafCar")
        return dict(set="lindenCourt", setParams=sp, mode="night" if p.get("night") else p.get("mode", "autumn"))
    if kind == "home": return dict(set="modernHome", setParams={k: v for k, v in p.items() if k in ("room", "night")}, mode="inNight" if p.get("night") else "in")
    if kind == "town": return dict(set="suburb", setParams={"lunch": True} if p.get("lunch") else {}, mode=p.get("mode", "autumn"))
SUMMER = SC("court", mode="day")
COURT = SC("court")
LINE = SC("court")  # the town line lives on the court's entry road
SCHOOL = SC("town", lunch=True)
KITCHEN = SC("home", room="kitchen")
KNIGHT = SC("home", room="kitchen", night=True)
TL = TOWN_LINE
def BAR(*hits): return {"type": "barrier", "pos": [0, 6, TL], "width": 24, "height": 12, "yaw": 0, "hits": [{"f": f, "x": x, "y": y} for f, x, y in hits]}
BIKES = [{"type": "bike", "pos": [5.5, 0.06, TL + 6], "yaw": 70, "color": "#3a7ac0", "lying": True}, {"type": "bike", "pos": [7.5, 0.06, TL + 8], "yaw": 100, "color": "#e05a50", "lying": True}]
CROWD = [("townieA", -8.5, TL + 9.5), ("gran", -10.5, TL + 11.5), ("jonahMom", -5.5, TL + 8.5), ("ashA", 3.5, TL + 9), ("abernathy", 6.5, TL + 10.5), ("cardKidA", 4.5, TL + 7.2), ("townieB", -6.5, TL + 12.5), ("ashB", 9, TL + 12)]

shots = []
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, focus=None):
    cue = W(line, off)
    sc = dict(scene); mode = sc.pop("mode")
    t = camera["keys"][0]["target"] if camera["keys"][0].get("u") is not None or len(camera["keys"]) < 3 else camera["keys"][1]["target"]
    p = camera["keys"][0]["pos"] if camera["keys"][0].get("f") != -6 else camera["keys"][1]["pos"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, **sc, "look": "DAY_SUN", "lookOverrides": look(p, t, mode),
         "actors": [dict(a) for a in actors], "camera": camera,
         "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent or max(16, min(90, math.dist(p, t) * 1.6))}}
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

# ================================================================ 1-4: the rule
MOVE4 = SC("court", moving=True, mode="day")
S(1, 0, MOVE4, cam([0, 34, -78], [0, 2, 14], "crane", 0.5), extent=90, focus=[0, 0, 10], sfx=[fx("transition")])
b0, b1 = H(4, 0.5, 9), H(4, 5.5, 11)  # the real neighbour carries a box to the truck, his copy waves from the porch
S(1, 5, MOVE4, cam(L(4, 0, 6.0, 27), L(4, 1, 3, 6), "push", 0.3), [A("townieA", b0, yaw_to(b0, b1), "dotSmile", walk=b1, prop="parcel"),
  A("townieA", H(4, -4, 1.6), Y(4, 30), "happyArcs", clips=[("wave", W(1, 7))], y=0.7)], extent=40, sfx=[fx("pop_soft_in", word=W(1, 8))])
S(1, 11, MOVE4, cam(*front(4, -4, 1.6, "townieA", 7, side=-1.4, y=0.7), "push", 0.35), [A("townieA", H(4, -4, 1.6), ("cam", 0), "bigHappy", clips=[("wave", W(1, 12))], y=0.7)])
p, t = L(4, -1, 4.8, 13), L(4, -4, 4.4, 1.6)
S(2, 0, SC("court", mode="day"), cam(p, t, "push", 0.35), [A("townieA", H(4, -5.8, 1.6), ("cam", 20), "dotSmile", y=0.7), A("townieA", H(4, -2.2, 1.6), ("cam", -20), "dotSmile", y=0.7)], sfx=[fx("pop_b")])
S(2, 7, SC("court", mode="day"), cam(*front(4, -2.2, 1.6, "townieA", 6.5, side=-1.2, y=0.7), "push", 0.3), [A("townieA", H(4, -2.2, 1.6), ("cam", 0), "neutralTalk", talk=True, y=0.7)])
S(2, 10, SC("court", mode="day"), cam(L(4, 4, 4.2, 24), L(4, -4, 3.6, 1.6), "pull", 0.35), [A("townieA", H(4, -4, 1.6), ("cam", 25), "bigHappy", clips=[("wave", W(2, 12))], y=0.7)], sfx=[fx("pop_soft", word=W(2, 12))])
c0, c1 = H(5, 4, 6), H(5, 12, 12)
S(3, 0, SC("court", mode="day"), cam(L(5, 2, 5.2, 25), L(5, 8, 3, 9), "push", 0.3), [A("chen", c0, yaw_to(c0, c1), "dotSmile", walk=c1, prop="parcel")], extent=36, sfx=[fx("whoosh_quick")])
S(3, 5, COURT, cam(*front(5, 3, 4, "chen", 8, side=-2.2), "push", 0.35), [A("chen", H(5, 3, 4), Y(5, -60), "dotSmile", [(W(3, 9), "happyArcs")], prop="wateringCan")], sfx=[fx("transition"), fx("drip", word=W(3, 8), gain=-6)])
S(4, 0, COURT, cam([0, 18, -52], [0, 2, 12], "push", 0.25), [A("chen", H(5, -4, 1.6), Y(5), "dotSmile", y=0.7), A("townieA", H(4, -4, 1.6), Y(4), "dotSmile", y=0.7)], extent=70, focus=[0, 0, 10])
S(4, 8, KITCHEN, cam([-6, 5.4, 6.5], [-12.6, 4.0, -3.5], "push", 0.35), [A("townieB", [-12.6, -3.5], ("cam", 5), "deadpan", prop="pizza")], sfx=[fx("cutlery_clink"), fx("pop_soft_in", word=W(4, 10))])
S(4, 11, LINE, cam([3, 6.5, TL + 22], [-5, 4.5, TL - 2], "push", 0.35), extent=40, sfx=[fx("whoosh_short")])

# ================================================================ 5-10: Ava, Jonah moves away, Jonah at school
S(5, 0, SUMMER, cam(*front(1, 10.5, 12.5, "ava", 8, side=-1.8), "whip"), [A("ava", H(1, 10.5, 12.5), ("cam", 20), "bigHappy", clips=[("wave", W(5, 0))], talk=[W(5, 0), W(5, 3)])], sfx=[fx("pop_b", word=W(5, 1))])
S(5, 4, SUMMER, cam([12, 30, -48], [-30, 1, 10], "push", 0.25), [A("ava", H(1, 10.5, 12.5), Y(1, 20), "bigHappy")], extent=70)
S(5, 9, SUMMER, cam(*front(1, 10.5, 12.5, "ava", 6.8, side=1.4), "push", 0.35), [A("ava", H(1, 10.5, 12.5), ("cam", -15), "dotSmile", [(W(5, 11), "happyArcs")], talk=[W(5, 9), W(5, 12)])])
ja, aa = H(0, 9, 13), H(0, 5.5, 13)
S(6, 0, SUMMER, cam(L(0, 7, 4.4, 22), L(0, 7.3, 3.4, 13), "push", 0.35), [A("jonah", ja, ("cam", -35), "laugh"), A("ava", aa, ("cam", 35), "bigHappy")], sfx=[fx("transition")])
MOVE0 = SC("court", moving=True, movingAt=0, mode="day")
j0, j1 = H(0, 6, 4), H(0, 13, 8.5)
S(6, 5, MOVE0, cam(L(0, -6, 5.2, 26), L(0, 8, 3.2, 8), "push", 0.3), [A("jonah", j0, yaw_to(j0, j1), "worried", walk=j1, prop="parcel"), A("ava", H(0, 0, 13), Y(0, 135), "worried", [(W(6, 7), "nervous")])], extent=45)
S(7, 0, SCHOOL, cam([118, 9, 4], [118, 8, -48], "crane", 0.3), [A(c, [x, z], 180, "neutralTalk", walk=[x, z - 6]) for c, x, z in [("cardKidA", 112, -16), ("ashA", 124, -18), ("cardKidB", 106, -20)]], extent=70, sfx=[fx("transition")])
S(7, 4, SCHOOL, cam([121, 4.6, -10], [118, 3.6, -22], "push", 0.35), [A("jonah", [118, -18], ("cam", 0), "bigHappy", walk=[118.5, -21.5]),
  A("cardKidA", [113, -22], ("cam", 30), "hollowShock"), A("ashB", [123.5, -23], ("cam", -30), "hollowShock")], sfx=[fx("crowd_gasp", word=W(7, 8), gain=-10)])
S(8, 0, SCHOOL, cam([104, 4.6, -9], [103, 3.8, -18], "push", 0.35), [A("cardKidA", [101.4, -18], ("cam", 30), "worried", talk=True), A("cardKidB", [104.8, -18.5], ("cam", -25), "smug", [(W(8, 3), "nervous")])])
TB = (106, -23.5)  # where Jonah stands: north side of his table at (106, -20), facing +Z (school behind him)
S(9, 0, SCHOOL, cam([111, 9, 2], [106.5, 2, -23], "push", 0.25),
  [A("jonah", TB, 0, "worried")] + [A(c, [x, z], 0, "neutralTalk") for c, x, z in [("cardKidA", 127.5, -23.5), ("ashA", 130.5, -23.5), ("cardKidB", 141.5, -27.5), ("ashB", 144.5, -27.5), ("townieB", 92, -27.5)]],
  extent=50, sfx=[fx("transition")])
S(9, 3, SCHOOL, cam([TB[0] + 1, 5.4, TB[1] + 8], [TB[0], 3.4, TB[1]], "push", 0.35), [A("jonah", TB, ("cam", 0), "worried", [(W(9, 4), "nervous")], look_=[0, 0.05])])
a0, a1 = [TB[0] + 8, TB[1]], [TB[0] + 2.6, TB[1]]
S(10, 0, SCHOOL, cam([TB[0] + 2, 6, TB[1] + 11], [TB[0] + 2, 3.2, TB[1]], "push", 0.3), [A("jonah", [TB[0] - 0.6, TB[1]], 0, "worried", [(W(10, 3), "hollowShock")]),
  A("ava", a0, -90, "dotSmile", walk=a1, prop="lunchbox")], sfx=[fx("pop_soft", word=W(10, 2))])
S(10, 5, SCHOOL, cam([TB[0] + 1, 5.2, TB[1] + 7.5], [TB[0] + 1, 3.4, TB[1]], "push", 0.35), [A("jonah", [TB[0] - 0.6, TB[1]], ("cam", 25), "bigHappy"),
  A("ava", [TB[0] + 2.6, TB[1]], ("cam", -25), "dotSmile", [(W(10, 8), "happyArcs")], talk=[W(10, 5), W(10, 8)])])
S(10, 9, SCHOOL, cam(*near([TB[0] - 0.6, TB[1]], "jonah", (-1.4, 6.8)), "push", 0.4), [A("jonah", [TB[0] - 0.6, TB[1]], ("cam", 0), "bigHappy", [(W(10, 11), "laugh")])])

# ================================================================ 11-13: the three plants
S(11, 0, KITCHEN, cam([-4, 5.4, 6], [-8, 3.6, -1.6], "push", 0.35), [A("ava", [-7, -0.6], ("cam", 10), "neutralTalk", [(W(11, 3), "worried")], prop="lunchbox")], sfx=[fx("transition"), fx("pop_soft_in", word=W(11, 4))])
S(11, 6, KITCHEN, cam([-1.5, 5.8, 5], [-9.5, 4.2, -7.8], "push", 0.3), [A("mom", [-10, -7.8], ("cam", 0), "dotSmile", [(W(11, 8), "smug")], talk=[W(11, 6), W(11, 9)]),
  A("ava", [-5.2, -0.2], 210, "deadpan")])
S(11, 10, KITCHEN, cam([-4, 5.6, 3.5], [-10, 4.0, -8], "push", 0.35), [A("mom", [-10, -7.8], ("cam", -10), "happyArcs", talk=[W(11, 10), W(11, 13)]), A("ava", [-5.2, -0.2], 210, "worried")])
S(11, 14, KITCHEN, cam([-7.5, 5.2, -0.5], [-10, 4.3, -7.8], "push", 0.35), [A("mom", [-10, -7.8], ("cam", 0), "dotSmile", [(W(11, 17), "laugh")], talk=[W(11, 14), W(11, 20)])], sfx=[fx("cutlery_clink", word=W(11, 17), gain=-4)])
S(12, 0, SCHOOL, cam([127, 5.5, -24], [136, 3, -6], "push", 0.25), [A(c, [x, -9], yaw_to([x, -16], [x, -9]), "bigHappy", walk=[x + 1, -7.5]) for c, x in [("cardKidA", 131), ("ashA", 134), ("cardKidB", 137)]]
  + [A("ava", [140, -9.5], 200, "neutralTalk", prop="lunchbox")], extent=40, sfx=[fx("transition")])
S(12, 3, SCHOOL, cam(*near([140, -9.5], "ava", (-1.6, -7.5)), "push", 0.35), [A("ava", [140, -9.5], ("cam", 0), "nervous", [(W(12, 5), "disgust")])], sfx=[fx("pop_soft_in", word=W(12, 5))])
S(12, 8, LINE, cam([2, 5, TL + 30], [-4, 4.5, TL - 2], "push", 0.35), extent=40, sfx=[fx("whoosh_short")])
S(12, 12, SCHOOL, cam([118, 6, -6], [118, 3, -40], "pull", 0.3), [A("ava", [118, -36], ("cam", 0), "worried", [(W(12, 16), "blank")])], extent=50)
S(13, 0, COURT, cam(L(1, 8, 5.2, 25), L(1, 13, 3.2, 10), "push", 0.3), [A("dad", H(1, 10, 13), ("cam", 20), "happyArcs", clips=[("wave", W(13, 1))])], extent=36, sfx=[fx("transition")])
S(13, 7, COURT, cam(L(1, 15.5, 7.2, 15.5), L(1, 15.5, 3.2, 7.5), "push", 0.35, fov=42), sfx=[fx("pop_soft", word=W(13, 9))])

# ================================================================ 14-19: pizza; "I never moved"
S(14, 0, SCHOOL, cam([TB[0] - 4, 7, TB[1] + 15], [TB[0] - 2, 2.8, TB[1]], "push", 0.3),
  [A("jonah", [TB[0] - 0.6, TB[1]], 0, "neutralTalk"), A("ava", [TB[0] + 2.6, TB[1]], 0, "dotSmile", prop="lunchbox")]
  + [A(c, [x, z], 0, "neutralTalk") for c, x, z in [("cardKidA", 90.5, -27.5), ("ashA", 93.5, -27.5)]], extent=36, sfx=[fx("transition")])
S(14, 5, SCHOOL, cam(*near([TB[0] - 0.6, TB[1]], "jonah", (0.8, 6.5)), "push", 0.4), [A("jonah", [TB[0] - 0.6, TB[1]], ("cam", 0), "bigHappy", [(W(14, 9), "laugh")], clips=[("presentPlate", W(14, 5))], prop="pizza", talk=True)],
  sfx=[fx("chewing", word=W(14, 7))])
S(15, 0, SCHOOL, cam([94, 4.6, -19.5], [92, 3.4, -27.5], "whip"), [A("cardKidA", [90.5, -27.5], ("cam", 25), "hollowShock"), A("ashA", [93.5, -27.5], ("cam", -20), "hollowShock")], sfx=[fx("crowd_gasp", gain=-4)])
S(16, 0, SCHOOL, cam(*near([130.5, -35.4], "lunchLady", (0.6, 8.5)), "push", 0.45), [A("lunchLady", [130.5, -35.4], ("cam", 0), "hollowShock", prop="ladle")], sfx=[fx("cutlery_clink", word=W(16, 3))])
S(17, 0, SCHOOL, cam([112, 5, -8], [116, 3.4, -18], "push", 0.3), [A("ava", [115, -17.5], 140, "neutralTalk", prop="lunchbox"), A("jonah", [122, -20], -100, "worried", run=True, walk=[117.6, -18.6])], sfx=[fx("whoosh_quick", word=W(17, 3))])
S(17, 6, SCHOOL, cam(*near([117.6, -18.6], "jonah", (-2.2, 6.5)), "push", 0.35), [A("jonah", [117.6, -18.6], ("cam", 0), "worried", [(W(17, 10), "nervous")], talk=True)])
S(17, 10, SCHOOL, cam(*near([115, -17.5], "ava", (2.2, 7)), "push", 0.35), [A("ava", [115, -17.5], ("cam", 0), "worried")])
S(18, 0, SCHOOL, cam(*near([115, -17.5], "ava", (1.8, 6.5)), "push", 0.3), [A("ava", [115, -17.5], ("cam", 0), "worried", [(W(18, 1), "dotSmile")], talk=[W(18, 0), W(18, 2)])])
S(18, 3, SCHOOL, cam(*near([115, -17.5], "ava", (1.2, 6.2)), "push", 0.45), [A("ava", [115, -17.5], ("cam", 10), "smug", talk=[W(18, 3), W(18, 9)])], sfx=[fx("pop_b", word=W(18, 8))])
S(19, 0, LINE, cam([-8.5, 5.6, TL + 9], [-11.8, 6.4, TL + 1.5], "push", 0.35), sfx=[fx("transition")], extent=24)
S(19, 5, SCHOOL, cam([116.5, 4.8, -9.5], [116.4, 3.5, -18], "push", 0.35), [A("ava", [115, -17.5], ("cam", 30), "smug"), A("jonah", [117.8, -18.6], ("cam", -30), "worried", [(W(19, 8), "bigHappy")])])

# ================================================================ 20-25: the town line
r0, r1 = [-2.2, TL + 44], [-2.2, TL + 16]
S(20, 0, LINE, cam([3, 4.2, TL + 8], [-1.2, 3.0, TL + 30], "push", 0.3), [A("jonah", r0, 180, "bigHappy", run=True, walk=r1), A("ava", [r0[0] + 3.4, r0[1] + 2], 180, "laugh", run=True, walk=[r1[0] + 3.4, r1[1] + 1])],
  extent=40, sfx=[fx("transition"), fx("whoosh_quick", word=W(20, 3))])
S(20, 7, LINE, cam([1, 11, TL + 34], [-3, 2, TL], "push", 0.25), [A("jonah", [-1.6, TL + 7], 180, "neutralTalk"), A("ava", [1.6, TL + 7.5], 180, "neutralTalk")], vfx=BIKES, extent=40)
S(20, 12, LINE, cam([-6.5, 5.0, TL + 11], [-11.8, 6.2, TL + 1.5], "push", 0.4, lat=-1.2), [A("ava", [-4.6, TL + 5.2], 200, "neutralTalk", look_=[0, 0.05])], sfx=[fx("pop_soft", word=W(20, 16))], extent=24)
S(21, 0, LINE, cam([2, 7, TL + 3], [-2, 3, TL + 30], "push", 0.25), [A(c, [x, z + 14], 180, "neutralTalk", walk=[x, z]) for c, x, z in CROWD], extent=46, sfx=[fx("transition")])
S(22, 0, LINE, cam(*near([-1.5, TL + 2.2], "jonah", (1.6, -7.5)), "push", 0.35), [A("jonah", [-1.5, TL + 2.2], ("cam", 0), "nervous", [(W(22, 2), "eyesClosedTalk")])], vfx=BIKES, sfx=[fx("riser", word=W(22, 3), lead=0.5, gain=-6)])
j0, j1, j2 = [-1.5, TL + 2.4], [-1.5, TL - 3.2], [-1.5, TL - 3.4]
S(22, 5, LINE, cam([-2.0, 11, TL + 42], [-7.2, 2.6, TL - 1], "push", 0.2), [A("jonah", j0, 180, "nervous", path=[{"u": 0, "pos": j0}, {"u": 0.9, "pos": j1, "yaw": 180}])]
  + [A(c, [x, z], yaw_to([x, z], j1), "worried") for c, x, z in CROWD] + [A("ava", [-4.4, TL + 4.5], 175, "worried")], vfx=BIKES, extent=46)
S(23, 0, LINE, cam([-2.0, 10, TL + 40], [-6.0, 2.6, TL - 2], "push", 0.2), [A("jonah", j2, 0, "nervous")] + [A(c, [x, z], yaw_to([x, z], j2), "worried") for c, x, z in CROWD]
  + [A("ava", [-4.4, TL + 4.5], 175, "worried")], vfx=BIKES, extent=46)
S(23, 2, LINE, cam([0.5, 5.2, TL + 5.5], [-1.5, 3.6, TL - 3.4], "push", 0.3), [A("jonah", j2, ("cam", 0), "nervous", [(W(23, 2), "dotSmile"), (W(23, 7), "bigHappy")])], sfx=[fx("pop_soft_in")])
S(24, 0, LINE, cam([-1, 6.5, TL - 12], [-1, 4, TL + 10], "push", 0.25), [A(c, [x, z], yaw_to([x, z], j2), "bigHappy", clips=[("cheerLoop", W(24, 0))]) for c, x, z in CROWD]
  + [A("ava", [-4.4, TL + 4.5], 175, "bigHappy", clips=[("armsUp", W(24, 0))])], vfx=BIKES, extent=40, sfx=[fx("crowd_cheer", gain=-6)])
jm = [-5.5, TL + 8.5]
S(24, 2, LINE, cam(*near(jm, "jonahMom", (1.8, -8.8), up=0.8), "push", 0.3), [A("jonahMom", jm, ("cam", 0), "eyesClosedTalk", [(W(24, 4), "laugh")], clips=[("handUpQuick", W(24, 3))])])
S(25, 0, LINE, cam(*near(j2, "jonah", (0.8, 6.8)), "push", 0.35), [A("jonah", j2, ("cam", 0), "bigHappy", clips=[("wave", W(25, 0))], talk=[W(25, 0), W(25, 2)])])

# ================================================================ 26-29: the wall
w0, w1 = [0.2, TL + 5], [0.2, TL + 0.75]
S(26, 0, LINE, cam([3.4, 4.4, TL + 11], [0.2, 3.0, TL + 1], "push", 0.25), [A("ava", w0, 180, "dotSmile", path=[{"u": 0, "pos": w0}, {"u": 1, "pos": [0.2, TL + 2.4]}]), A("jonah", j2, 0, "bigHappy")])
S(26, 6, LINE, cam([1.4, 3.5, TL - 9.5], [0.1, 3.1, TL + 1], "push", 0.35, fov=40), [A("ava", [0.2, TL + 2.0], 180, "dotSmile", [(-3, "hollowShock")], path=[{"f": 0, "pos": [0.2, TL + 2.0]}, {"f": 3, "pos": w1}]),
  A("jonah", [-3.6, TL - 3.4], 30, "bigHappy", [(-6, "worried")])], vfx=[BAR((3, -0.1, -2.4))], sfx=[fx("ice_crack", at=3), fx("riser_fear", dur=4.0, gain=-6)], extent=18)
S(27, 0, LINE, cam([5.5, 4.0, TL + 4.5], [0.2, 3.4, TL + 0.4], "push", 0.3, fov=42), [A("ava", w1, 180, "hollowShock", clips=[("reachForward", -4)])], vfx=[BAR((8, 0.1, -3.0), (22, 0.3, -2.2))], sfx=[fx("pop_soft_in", at=8)])
S(27, 3, LINE, cam([7, 4.2, TL - 18], [0, 4, TL], "push", 0.2), [A("ava", w1, 180, "hollowShock", clips=[("reachForward", -1)]), A("jonah", [-3.6, TL - 3.4], 30, "worried")],
  vfx=[BAR((4, 0.2, -2.6), (16, 0.2, -2.4))], extent=30)
S(28, 0, LINE, cam([1.2, 3.6, TL - 8.2], [0.2, 3.3, TL + 1], "push", 0.4, fov=40), [A("ava", w1, 180, "grittedAngry", clips=[("pushBoth", -2)])], vfx=[BAR((4, -0.9, -2.9), (10, 0.9, -2.9), (24, 0, -2.4))], sfx=[fx("ice_crack", at=4, gain=-3)])
S(28, 5, LINE, cam(*near([-3.6, TL - 3.4], "jonah", (2.4, -6.5)), "push", 0.35), [A("jonah", [-3.6, TL - 3.4], ("cam", -10), "worried", [(W(28, 7), "nervous")])])
S(29, 0, LINE, cam([-1, 5.6, TL - 6], [-1, 4, TL + 10], "push", 0.3), [A(c, [x, z], yaw_to([x, z], w1), "hollowShock") for c, x, z in CROWD], extent=36, sfx=[fx("crowd_gasp", gain=-8)])

# ================================================================ 30-34: the payoffs, the twist
S(30, 0, KITCHEN, cam([-5.4, 4.8, 6.2], [-7, 3.2, -0.6], "dutch", fov=42), [A("ava", [-7, -0.6], ("cam", 10), "blank", prop="lunchbox")], sfx=[fx("transition"), fx("whoosh_short")])
S(31, 0, SCHOOL, cam(*near([140, -9.5], "ava", (-1.6, -7)), "dutch"), [A("ava", [140, -9.5], ("cam", 0), "disgust")], sfx=[fx("whoosh_short")])
S(31, 6, LINE, cam([1.4, 3.5, TL - 9.5], [0.1, 3.1, TL + 1], "push", 0.3, fov=40), [A("ava", w1, 180, "hollowShock", clips=[("pushBoth", -1)])], vfx=[BAR((2, -0.8, -2.8), (12, 0.8, -2.6))])
S(32, 0, COURT, cam(L(1, 15.5, 7.2, 15.5), L(1, 15.5, 3.2, 7.5), "dutch", fov=42), sfx=[fx("whoosh_short")])
S(33, 0, LINE, cam(*near(w1, "ava", (0.4, -6.4)), "push", 0.4, fov=40), [A("ava", w1, ("cam", 0), "hollowShock", [(W(33, 3), "blank")])], vfx=[BAR((2, 0, -2.4))], sfx=[fx("riser", word=W(33, 3), lead=1.0, gain=-3)])
S(33, 3, SC("court", mode="autumn"), cam([0, 18, -40], [-30, 2, 8], "crane", 0.6), extent=80, focus=[-20, 0, 8])
MOVE1S = SC("court", moving=True, movingAt=1, mode="day")
f0, f1 = H(1, 2, 6), H(1, 11, 10)
S(34, 0, MOVE1S, cam(L(1, -6, 5.6, 27), L(1, 6, 3.2, 8), "push", 0.3), [A("dad", f0, yaw_to(f0, f1), "dotSmile", walk=f1, prop="parcel"), A("mom", [f0[0] + 1, f0[1] + 2], yaw_to(f0, f1), "dotSmile", walk=[f1[0] + 1, f1[1] + 2]),
  A("ava_real", H(1, 6, 4), yaw_to(H(1, 6, 4), f1), "bigHappy", walk=H(1, 12, 8.5), prop="parcel")], extent=46, sfx=[fx("transition")])
S(34, 4, MOVE1S, cam(*front(1, 9, 6.5, "ava", 7, side=-1.6), "push", 0.35), [A("ava_real", H(1, 9, 6.5), ("cam", 30), "bigHappy", prop="parcel")])
S(34, 7, MOVE1S, cam(L(1, 2.5, 5.4, 17.5), L(1, -4, 4.0, 1.6), "push", 0.3), [A("dad", H(1, -6.8, 1.6), ("cam", 25), "dotSmile", clips=[("wave", W(34, 9))], y=0.7),
  A("mom", H(1, -1.4, 1.6), ("cam", -10), "dotSmile", clips=[("wave", W(34, 10))], y=0.7), A("ava", H(1, -4, 2.2), ("cam", 10), "dotSmile", clips=[("wave", W(34, 11))], y=0.7)], sfx=[fx("riser_fear", word=W(34, 9), dur=3.0, gain=-6)])

# ================================================================ 35-38: home; Jonah eats her lunch
h0, h1 = [1.2, -90], [1.2, -62]
S(35, 0, SC("court", mode="autumn"), cam([4, 4.6, -112], [1.4, 3, -80], "push", 0.25), [A("jonah", h0, 0, "worried", walk=h1), A("ava", [h0[0] + 2.6, h0[1]], 0, "blank", walk=[h1[0] + 2.6, h1[1]])], extent=40, sfx=[fx("transition")])
S(35, 5, SC("court", mode="autumn"), cam([4.2, 4.6, -66], [2.5, 3.4, -78], "pull", 0.3), [A("jonah", [1.2, -76], 0, "worried", path=[{"u": 0, "pos": [1.2, -78.5]}, {"u": 1, "pos": [1.2, -74.5]}]),
  A("ava", [3.8, -76], 0, "blank", [(W(35, 8), "worried")], path=[{"u": 0, "pos": [3.8, -78.5]}, {"u": 1, "pos": [3.8, -74.5]}])])
NC = SC("court", night=True, litWindows=6)
S(36, 0, NC, cam(L(1, 2, 6.5, 30), L(1, -1, 4, 0), "push", 0.3), extent=50, sfx=[fx("transition"), fx("crickets", dur=3.0, gain=-10)])
S(36, 5, KNIGHT, cam([-2, 5.8, 7], [-10, 4.2, -7.8], "push", 0.35), [A("mom", [-10, -7.8], ("cam", 0), "eyesClosedTalk", [(W(36, 8), "dotSmile")])], sfx=[fx("cutlery_clink", word=W(36, 6), gain=-6)])
S(37, 0, KNIGHT, cam([-3.8, 4.4, 5.6], [-6, 3.6, -0.6], "push", 0.35), [A("ava", [-6, -0.6], ("cam", 10), "worried", [(W(37, 4), "blank")], look_=[0, 0.03])])
S(37, 5, KNIGHT, cam([-6.5, 5.6, -0.8], [-10, 4.4, -7.8], "push", 0.3), [A("mom", [-10, -7.8], ("cam", -15), "dotSmile", [(W(37, 8), "happyArcs")])])
S(38, 0, SCHOOL, cam(*near([TB[0] + 1, TB[1]], "jonah", (0, 8.5)), "push", 0.35), [A("jonah", [TB[0] - 0.6, TB[1]], ("cam", 20), "bigHappy", [(W(38, 4), "laugh")], prop="pizza", talk=True),
  A("ava", [TB[0] + 2.6, TB[1]], ("cam", -25), "dotSmile", prop="lunchbox")], sfx=[fx("transition"), fx("chewing", word=W(38, 2))])
S(38, 7, SCHOOL, cam([114, 9, 2], [114, 2, -24], "pull", 0.25), [A("jonah", [TB[0] - 0.6, TB[1]], 0, "laugh", prop="pizza"), A("ava", [TB[0] + 2.6, TB[1]], 20, "happyArcs")]
  + [A(c, [x, z], 0, "neutralTalk", talk=True) for c, x, z in [("cardKidA", 127.5, -23.5), ("ashA", 130.5, -23.5), ("townieB", 92, -27.5)]], extent=46)

# ================================================================ 39-41: the next danger
MOVE1 = SC("court", moving=True, movingAt=1)
S(39, 0, MOVE1, cam([10, 34, -60], [-30, 2, 10], "crane", 0.4), extent=80, focus=[-30, 0, 8], sfx=[fx("transition")])
S(39, 3, MOVE1, cam(L(1, 3.5, 4.4, 10.5), L(1, -4, 4.0, 1.6), "push", 0.35, fov=42), [A("ava", H(1, -4, 1.6), ("cam", 30), "neutralTalk", [(W(39, 6), "worried")], y=0.7)], sfx=[fx("riser_fear", dur=4.0, gain=-4)])
r0, r1 = H(1, 12.6, 9.0), H(1, 9.6, 5.2); c5 = L(1, 4.0, 4.0, 1.0)
S(40, 0, MOVE1, cam(c5, L(1, 11.5, 3.0, 8), "push", 0.3, fov=42), [A("ava_real", r0, yaw_to(r0, r1), "dotSmile", path=[{"u": 0, "pos": r0}, {"u": 0.85, "pos": r1, "yaw": yaw_to(r1, [c5[0], c5[2]])}], prop="movingBox")], extent=26)
S(40, 7, MOVE1, cam(*near(r1, "ava_real", (0, 0)), "hold"), [])  # placeholder, replaced below
shots.pop()
rc = L(1, 4.6, hh("ava") + 0.5, 0.6)
S(40, 7, MOVE1, cam(rc, [r1[0], hh("ava") - 0.3, r1[1]], "push", 0.4, fov=40), [A("ava_real", r1, ("cam", 0), "dotSmile", [(W(40, 8), "smug")], prop="movingBox")], sfx=[fx("pop_soft_in", word=W(40, 8))])
S(41, 0, MOVE1, cam(L(1, -1.0, 4.4, 10.5), L(1, -4, 3.9, 1.6), "push", 0.5, fov=40), [A("ava", H(1, -4, 1.6), ("cam", 30), "hollowShock", y=0.7)], sfx=[fx("whoosh_short")])
S(41, 3, MOVE1, cam(L(1, 5.0, 3.0, 0.0), [r1[0], 2.2, r1[1]], "dutch", fov=38), [A("ava_real", r1, ("cam", 0), "smug", prop="movingBox")], sfx=[fx("riser_burst", lead=1.8, gain=-2), fx("camera_shutter", word=W(41, 7))])

# ---- every face alive: an actor left on one expression gets its pair in the middle of the shot
cues = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (cues[i] + cues[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and PAIR[a["faces"][0]["v"]] != a["faces"][0]["v"] and cues[i + 1] - cues[i] > 2:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
assert all(cues[i] < cues[i + 1] for i in range(len(shots))), [(shots[i]["id"], cues[i], cues[i + 1]) for i in range(len(shots)) if cues[i] >= cues[i + 1]]

story = {"audio": "audio/left-behind.wav", "names": ["Ava", "Jonah", "Mom", "Mrs", "Mrs.", "Chen", "Florida", "Dad's", "Monday", "Saturday", "Linden", "Court", "Road", "Bayview", "Ava's"],
         "sfx": [], "endHoldFrames": 32, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
