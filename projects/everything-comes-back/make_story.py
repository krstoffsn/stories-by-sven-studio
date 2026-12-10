# "Everything Comes Back" (2026-12-04): story.json from the approved script, cast, sets and sample.
#   python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/everything-comes-back)
# Shots are cut on word cues (one picture about every second), each with a camera move, living faces and sounds.
import json, math, io, contextlib, os
HERE = os.path.dirname(os.path.abspath(__file__))
with contextlib.redirect_stdout(io.StringIO()):
    from make_preview import CAST, L, Lyaw, look

# ---- word index of every script line (script.txt words == words.json words, one to one)
LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off  # global word index of word `off` in script line `line` (1-based)

# ---- helpers
def H(i, lx, lz): p = L(i, lx, 0, lz); return [p[0], p[2]]
def Y(i, d=0): return Lyaw(i, d)
def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank",
        "smug": "happyArcs", "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "eyesClosedTalk": "eyesClosedTalk"}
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

def cam(p, t, move="push", amt=0.2, fov=47, lat=1.2):
    p, t = list(p), list(t)
    d = [t[i] - p[i] for i in range(3)]
    side = [d[2], 0, -d[0]]; n = math.hypot(side[0], side[2]) or 1; side = [side[0] / n, 0, side[2] / n]
    if move == "push": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * amt + side[i] * lat for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "pull": k = [{"u": 0, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "linear"}, {"u": 1, "pos": p, "target": t, "ease": "linear"}]
    elif move == "whip":
        t0 = [t[i] + side[i] * 9 for i in range(3)]
        k = [{"f": -6, "pos": p, "target": t0}, {"f": 0, "pos": p, "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * 0.1 for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "crane": k = [{"u": 0, "pos": [p[0], p[1] + amt * 30, p[2]], "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": p, "target": t, "ease": "easeInOutSine"}]
    elif move == "truck": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + side[i] * amt * 10 for i in range(3)], "target": [t[i] + side[i] * amt * 10 for i in range(3)], "ease": "linear"}]
    elif move == "dutch": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * 0.3 for i in range(3)], "target": t, "ease": "easeOutCubic"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.06 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if move == "dutch": c["roll"] = 7
    return c

# head heights: adults ~4.6, kids (scale 0.82) ~3.8
HEAD = {"wren": 3.75, "felix": 3.9}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def front(i, lx, lz, ch, dist=9, side=1.6, up=0.5, low=0.3):
    """camera in front of someone standing at house i local (lx, lz) facing the circle"""
    h = hh(ch); return L(i, lx + side, h + up, lz + dist), L(i, lx, h - low, lz)

# ---- scenes
def SC(kind, **p):
    if kind == "court": return dict(set="lindenCourt", setParams={k: v for k, v in p.items() if k in ("packages", "moving", "porchCam", "night")}, mode="night" if p.get("night") else "day")
    if kind == "cam": return dict(set="lindenCourt", setParams={"night": True, "porchCam": True, **({"packages": p["packages"]} if "packages" in p else {})}, mode="cam")
    if kind == "home": return dict(set="modernHome", setParams={k: v for k, v in p.items() if k in ("room", "night", "sneakers", "crutches")}, mode="inNight" if p.get("night") else "in")
    if kind == "town": return dict(set="suburb", setParams={"night": True} if p.get("night") else {}, mode="night" if p.get("night") else "day")
PK_ALL, PK_NONE = [0, 1, 2, 3, 4, 5], []
PK_NEIGH = [0, 1, 2, 4, 5]  # everyone but Wren
CAT = {"type": "cat", "pos": [-139.5, 0.12, -30.5], "yaw": -60, "color": "#e08a3a", "stripe": "#b0601e"}

shots = []
POPS = ["pop_soft_in", "pop_b", "pop_c", "pop_soft"]
def S(line, off, scene, camera, actors=(), vfx=(), crowds=(), sfx=(), overlay=None, extent=None, focus=None):
    cue = W(line, off)
    sc = dict(scene); mode = sc.pop("mode")
    t = camera["keys"][0]["target"] if camera["keys"][0].get("u") is not None or len(camera["keys"]) < 3 else camera["keys"][1]["target"]
    p = camera["keys"][0]["pos"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, **sc, "look": "DAY_SUN", "lookOverrides": look(p, t, mode),
         "actors": [dict(a) for a in actors], "camera": camera,
         "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent or max(16, min(90, math.dist(p, t) * 1.6))}}
    if vfx: s["vfx"] = list(vfx)
    if crowds: s["crowds"] = list(crowds)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append({"type": "whoosh_air", "at": 0, "lead": 0.15})
    if sx: s["sfx"] = sx
    if overlay: s["overlay"] = overlay
    s["_mode"] = mode
    shots.append(s)
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d

D = SC("court", packages=PK_ALL)
# ================================================================ 1-6: the rule
S(1, 0, D, cam([0, 34, -78], [0, 2, 14], "crane", 0.5), extent=90, focus=[0, 0, 10], sfx=[fx("transition")])
p, t = L(2, -2.5, 2.5, 7), L(2, -4, 0.9, 1.6)
S(1, 6, D, cam(p, t, "push", 0.35), sfx=[fx("pop_soft_in", word=W(1, 7))])
p, t = L(0, -3.0, 4.2, 6.2), L(0, -3.6, 1.0, 1.6)
S(2, 0, D, cam(p, t, "push", 0.25, fov=40))
S(2, 8, D, cam(*front(2, -4, 1.4, "pruitt", 7.5), "push"), [A("pruitt", H(2, -4, 1.4), Y(2), "dotSmile", [(W(2, 11), "bigHappy")], prop="parcel", y=0.7)])
S(3, 0, D, cam(*front(0, -4, 1.4, "townieA", 6.5), "whip"), [A("townieA", H(0, -4, 1.4), Y(0), "bigHappy", prop="parcel", y=0.7)], sfx=[fx("pop_b")])
S(3, 1, D, cam(*front(1, -4, 1.4, "townieB", 6.5, side=-1.4), "push"), [A("townieB", H(1, -4, 1.4), Y(1), "happyArcs", prop="phone", y=0.7)], sfx=[fx("pop_c")])
S(3, 2, D, cam(*front(5, -4, 1.4, "cardKidB", 6.5), "push"), [A("cardKidB", H(5, -4, 1.4), Y(5), "bigHappy", [(W(3, 3), "laugh")], y=0.7)], sfx=[fx("pop_soft")])
p, t = L(1, -2, 3.2, 9), L(1, -4, 1.9, 2.2)
S(3, 3, SC("court", packages=PK_NONE), cam(p, t, "push", 0.3), [A("townieB", H(1, -6.5, 1.0), Y(1, 30), "hollowShock", [(W(3, 7), "laugh")], y=0.7)],
  vfx=[{"type": "dog", "pos": L(1, -3.6, 0.7, 2.0), "yaw": Y(1), "scale": 0.95}], sfx=[fx("bell_pop", word=W(3, 6))])
S(4, 0, D, cam(L(1, 6, 2.6, 22), L(1, 11, 1.2, 12), "push", 0.25), [A("cardKidA", H(1, 7, 13), Y(1, 160), "dotSmile", walk=H(1, 4, 17))],
  vfx=[{"type": "bike", "pos": L(1, 12, 0.06, 11), "yaw": Y(1, 80), "color": "#e05a9a", "lying": True}])
S(4, 5, D, cam(L(5, -1, 4.6, 25), L(5, -1, 3.6, 14.5), "push", 0.15), [A("ashA", H(5, 2, 14.5), Y(5, -90), "happyArcs", walk=H(5, -4, 14.5))])
N = SC("court", night=True, packages=PK_ALL)
S(5, 0, N, cam([0, 30, -70], [0, 2, 20], "push", 0.18), extent=90, focus=[0, 0, 10], sfx=[fx("transition"), fx("riser_fear", dur=4.0, gain=-6)])
S(6, 0, SC("court", night=True, packages=PK_NONE), cam(*front(0, -4, 1.4, "gran", 7), "push"), [A("gran", H(0, -4, 1.4), Y(0), "deadpan", [(W(6, 3), "smug")], clips=[("pointUp", W(6, 2))], y=0.7, talk=True)])
p, t = L(2, -3, 2.0, 12), L(2, -4, 2.5, 0)
S(6, 4, SC("court", night=True, packages=PK_NONE), cam(p, t, "push", 0.4), sfx=[fx("click", word=W(6, 9))])

# ================================================================ 7-11: Wren, Mom, muddy sneakers (P1)
DW = SC("court", packages=PK_NEIGH)
S(7, 0, DW, cam(*front(3, -4, 10, "wren", 8), "whip"), [A("wren", H(3, -4, 10), Y(3), "bigHappy", clips=[("wave", W(7, 0))])], sfx=[fx("pop_b", word=W(7, 1))])
S(7, 5, DW, cam(*front(3, -4, 10, "wren", 5.8, side=0.8), "push", 0.15), [A("wren", H(3, -4, 10), Y(3), "smug", [(W(7, 9), "happyArcs")])])
d0, d1 = H(3, -4, 0.9), H(3, -4, 3.4)
S(8, 0, DW, cam(L(3, 3.5, 4.2, 12), L(3, -4, 3.0, 2), "push", 0.15), [A("wren", d0, Y(3), "blank", [(W(8, 2), "worried")], path=[{"u": 0, "pos": d0}, {"u": 0.6, "pos": d1, "yaw": Y(3, 70)}], y=0.7)])
DUSK = SC("court", night=True, packages=PK_NONE)
m0, m1 = H(3, -4, 3), H(3, 6, 12)
S(9, 0, DUSK, cam(L(3, -8, 4.6, 22), L(3, 1, 3.8, 7), "truck", 0.4), [A("mom", m0, yaw_to(m0, m1), "dotSmile", [(W(9, 4), "eyesClosedTalk")], walk=m1, clips=[("wave", W(9, 5))]),
     A("wren", H(3, -4.5, 1.2), Y(3), "dotSmile", [(W(9, 5), "worried")], y=0.7)], sfx=[fx("transition")])
LN = SC("home", room="kitchen", night=True)
S(9, 7, LN, cam([4, 6.2, 12], [12, 3.4, -2], "push", 0.22), [A("wren", [12, -1], ("cam", 35), "blank", [(W(9, 10), "worried")], prop="phone", look_=[0, 0.04])])
BM = SC("home", room="bedroom", sneakers="muddy")
S(10, 0, BM, cam([7, 5.6, 10], [0, 3.2, -5], "push", 0.2), [A("wren_pj", [0.6, -5.5], ("cam", 40), "eyesClosedTalk", [(W(10, 4), "deadpan")])], sfx=[fx("transition")])
S(10, 6, BM, cam([0.5, 1.6, 4.5], [-1.6, 0.4, -1], "push", 0.3, fov=42), sfx=[fx("pop_soft_in", word=W(10, 10))])
S(10, 11, BM, cam([3.2, 4.4, -1.5], [0.6, 3.4, -5.5], "push", 0.15), [A("wren_pj", [0.6, -5.5], ("cam", 15), "worried", [(W(10, 14), "nervous")], look_=[0.03, 0.03])])
K = SC("home", room="kitchen")
S(11, 0, K, cam([-1, 6.0, 9], [-9, 4.0, -7], "push", 0.2), [A("mom_scrubs", [-10, -7.8], 15, "laugh"), A("wren_mud", [-4.4, 0.4], 205, "deadpan", [(W(11, 4), "worried")])], sfx=[fx("transition")])
S(11, 2, K, cam([-8.5, 5.6, -1.2], [-10, 4.3, -7.8], "push", 0.12), [A("mom_scrubs", [-10, -7.8], 15, "dotSmile", [(W(11, 6), "happyArcs")], talk=True)])

# ================================================================ 12-15: Felix
MV = SC("court", moving=True, packages=PK_NONE)
S(12, 0, MV, cam(L(4, -24, 9, 52), L(4, 10, 3, 14), "push", 0.2), [A("felix", H(4, 9, 7), Y(4, 90), "blank")], extent=60, sfx=[fx("transition")])
f0, f1, w = H(4, 10, 11), H(4, 4.5, 11), H(4, -0.5, 12)
S(12, 3, MV, cam(L(4, 2.6, 4.4, 30), L(4, 2.2, 3.0, 9), "truck", -0.2), [A("felix", f0, yaw_to(f0, f1), "blank", walk=f1, prop="parcel"), A("wren", w, yaw_to(w, f0), "bigHappy", clips=[("wave", W(12, 3))])])
FN = SC("court", night=True, packages=PK_NONE)
S(13, 0, FN, cam(*front(4, -4, 2.2, "felix_hood", 6.5), "push", 0.25), [A("felix_hood", H(4, -4, 2.2), Y(4), "blank", [(W(13, 3), "deadpan")], prop="phone", y=0.7, look_=[0, 0.03])], sfx=[fx("transition")])
F14 = SC("court", packages=PK_NONE)
fp, wp = H(3, 12, 13.5), H(3, 16.6, 13.5)
S(14, 0, F14, cam(L(3, 14.3, 4.3, 25), L(3, 14.3, 3.4, 13.5), "push", 0.2), [A("felix", fp, Y(3, 90), "deadpan", talk=True), A("wren", wp, Y(3, -90), "dotSmile", [(W(14, 8), "worried")])], sfx=[fx("transition")])
S(14, 7, F14, cam(L(3, 15.4, 4.4, 18), L(3, 12, 3.6, 13.5), "push", 0.15), [A("felix", fp, Y(3, 60), "deadpan", [(W(14, 9), "blank")], talk=True, look_=[0.03, 0])])
S(15, 0, F14, cam(L(3, 13.6, 4.2, 18.5), L(3, 12, 3.6, 13.5), "push", 0.1), [A("felix", fp, Y(3, 50), "blank", [(W(15, 2), "deadpan")], talk=True)])
g0, g1 = [-22, 6], [14, -4]
S(15, 3, SC("court", night=True, packages=PK_NONE), cam([2, 26, -52], [0, 1, 4], "push", 0.12), [A("wren_pj", g0, yaw_to(g0, g1), "eyesClosedTalk", walk=g1, prop="sack")], extent=70, sfx=[fx("riser_fear", dur=3.0, gain=-4)])

# ================================================================ 16-19: things stop coming back
E = SC("court", packages=PK_NONE)
S(16, 0, E, cam([0, 30, -74], [0, 2, 14], "push", 0.15), extent=90, focus=[0, 0, 10], sfx=[fx("transition")])
S(16, 4, E, cam(*front(0, -4, 1.4, "townieA", 7), "push"), [A("townieA", H(0, -4, 1.4), Y(0), "worried", [(W(16, 6), "nervous")], y=0.7, look_=[0, 0.05])])
S(17, 0, E, cam(L(2, 8, 4.8, 19), L(2, 13, 3.8, 8), "push", 0.2), [A("pruitt", H(2, 12, 9.5), Y(2, -40), "worried", [(W(17, 4), "angryFrown")], clips=[("shrugOut", W(17, 4))])], sfx=[fx("pop_c", word=W(17, 2))])
OKN = dict(CAST["okafor"]); OKN["extras"] = [e for e in CAST["okafor"]["extras"] if e["kind"] != "satchel"]; CAST["okafor_nobag"] = OKN
S(18, 0, E, cam(*front(5, 2, 14, "okafor", 7.5), "push"), [A("okafor_nobag", H(5, 2, 14), Y(5), "worried", [(W(18, 4), "nervous")], clips=[("shrugOut", W(18, 3))])])
S(18, 6, E, cam(L(1, -8.3, 4.6, 24), L(1, -8.3, 3.6, 13.8), "push", 0.2), [A("townieB", H(1, -6.2, 13.6), ("cam", 25), "worried", [(W(18, 9), "nervous")]), A("ashB", H(1, -10.6, 14.2), ("cam", -25), "worried")],
  sfx=[fx("click", word=W(18, 7))])
S(18, 12, SC("town"), cam([117, 7, 4], [117, 6, -40], "push", 0.22), [A("cardKidA", [113, -20], 160, "worried", [(W(18, 15), "nervous")]), A("cardKidB", [119, -20.5], 200, "hollowShock")], extent=70, sfx=[fx("transition")])
S(19, 0, E, cam(*front(2, -10, 12, "ashB", 7, side=-1.4), "push"), [A("ashB", H(2, -10, 12), Y(2), "nervous", [(W(19, 3), "worried")], clips=[("shrugOut", W(19, 1))])], sfx=[fx("transition")])
S(19, 5, E, cam(L(1, 9, 2.4, 20), L(1, 11, 1.4, 12), "push", 0.25), [A("cardKidA", H(1, 8.5, 11), Y(1, 80), "worried", [(W(19, 8), "nervous")])],
  vfx=[{"type": "bike", "pos": L(1, 11.5, 0.06, 11), "yaw": Y(1, 0), "color": "#e05a9a", "lock": True}], sfx=[fx("click", word=W(19, 8))])

# ================================================================ 20-24: the park meeting, the cat (P2)
PARK = SC("town")
MEET = [("townieA", -121, -29, 170), ("ashA", -116.5, -28, 180), ("gran", -112, -29, 190), ("abernathy", -123.5, -25, 165), ("ashB", -118.5, -24, 175), ("townieB", -114, -24.5, 190), ("cardKidA", -109.5, -27, 200)]
crowd = {"palette": "modern", "count": 12, "area": [-130, -22, -100, -15], "facing": 180, "mood": "worried", "seed": 4}
def meet(face="worried", faces=()): return [A(c, [x, z], y, face, faces) for c, x, z, y in MEET]
S(20, 0, E, cam(*front(2, -4, 6, "pruitt", 6.5), "whip"), [A("pruitt", H(2, -4, 6), Y(2), "angryTalk", clips=[("handUpQuick", W(20, 1))])], sfx=[fx("transition")])
S(20, 4, PARK, cam([-96, 9, -6], [-114, 3, -34], "push", 0.2), [A("pruitt", [-115, -38], 10, "angryTalk")] + meet("blank", [(W(20, 6), "worried")]) + [A("felix", [-106, -32], 250, "blank")], crowds=[crowd], extent=50, sfx=[fx("transition")])
S(21, 0, PARK, cam([-112.6, 6.2, -47], [-115, 3.8, -27], "push", 0.15), [A("pruitt", [-115, -38], 0, "angryTalk", talk=True)] + meet("worried", [(W(21, 4), "nervous")]), crowds=[crowd], extent=40)
S(21, 8, PARK, cam([-117.5, 5.4, -30.5], [-115, 4.4, -38], "push", 0.12), [A("pruitt", [-115, -38], 25, "angryFrown", clips=[("reachForward", W(21, 9))])], extent=24)
S(21, 11, PARK, cam([-107.3, 4.4, -26], [-106, 3.6, -32], "whip"), [A("felix", [-106, -32], ("cam", 20), "blank", [(W(21, 12), "worried")])], extent=20)
S(22, 0, PARK, cam([-107.8, 4.2, -26.8], [-106, 3.6, -32], "push", 0.2), [A("felix_hood", [-106, -32], ("cam", 15), "worried", [(W(22, 4), "blank")], look_=[0, 0.04])], extent=20)
S(23, 0, PARK, cam([-136, 5.4, -10], [-142, 4, -22], "push", 0.2), [A("pruitt", [-142.5, -22.5], 160, "worried", [(W(23, 3), "nervous")], talk=[W(23, 0), W(23, 4)])], vfx=[CAT], extent=30, sfx=[fx("transition")])
S(23, 5, PARK, cam([-130.6, 3.4, -16], [-132.5, 3.0, -21.5], "push", 0.15), [A("wren_brace", [-132.5, -21.5], ("cam", 20), "deadpan", [(W(23, 9), "blank")], prop="crutches", talk=[W(23, 10), W(23, 13)])], vfx=[CAT], extent=20)
S(23, 10, PARK, cam([-136, 2.6, -12], [-139.5, 1.2, -30], "push", 0.45), [A("wren_brace", [-132.5, -21.5], 200, "blank", prop="crutches")], vfx=[CAT], extent=30, sfx=[fx("riser", word=W(23, 10), lead=0.0, gain=-4)])
S(24, 0, PARK, cam([-138.2, 1.4, -25], [-139.5, 0.5, -30.5], "push", 0.3, fov=40), [A("pruitt", [-142.2, -27.5], 120, "hollowShock", [(W(24, 2), "bigHappy")])], vfx=[CAT], extent=16, sfx=[fx("bell_pop")])
S(24, 5, PARK, cam([-130.4, 3.6, -16.5], [-132.5, 3.0, -21.5], "pull", 0.25), [A("wren_brace", [-132.5, -21.5], ("cam", -15), "worried", [(W(24, 8), "nervous")], prop="crutches", look_=[-0.03, 0])] + [A(c, [x - 14, z + 3], 120, "hollowShock") for c, x, z, _ in MEET[:2]], vfx=[CAT], extent=24)

# ================================================================ 25-28: crutches (P3), the petition, the plan
w0, w1 = H(3, -7, 13.5), H(3, -1, 13.5)
S(25, 0, E, cam(L(3, -4, 4.4, 25), L(3, -4, 2.8, 13.5), "push", 0.15), [A("wren_brace", w0, Y(3, 90), "deadpan", [(W(25, 3), "worried")], walk=w1, prop="crutches")], sfx=[fx("transition")])
S(25, 6, PARK, cam([-123.5, 3.0, -21.5], [-128, 2.3, -28.5], "push", 0.2), [A("wren_brace", [-128, -28.5], ("cam", 20), "worried", prop="crutches")], extent=18, sfx=[fx("pop_soft", word=W(25, 8))])
PET = SC("court", packages=PK_NONE)
S(26, 0, PET, cam(L(4, -1, 4.8, 12), L(4, -4, 4.2, 2.5), "push", 0.15), [A("pruitt", H(4, -4, 3.2), Y(4, 180), "angryTalk", [(W(26, 6), "smug")], prop="clipboard", y=0.7)] +
  [A(c, H(4, x, z), Y(4, 170), "angryFrown") for c, x, z in [("townieA", -8, 8), ("ashA", -1, 8.5), ("gran", -4.5, 10)]], sfx=[fx("transition"), fx("pop_b", word=W(26, 6))])
S(26, 8, PET, cam(*front(4, -4, 1.6, "felix_hood", 5.8, side=-0.6), "push", 0.25), [A("felix_hood", H(4, -4, 1.6), Y(4), "worried", [(W(26, 11), "blank")], y=0.7, look_=[0, 0.04])])
BD = SC("home", room="bedroom", sneakers="muddy", crutches=True)
S(27, 0, BD, cam([4.6, 4.8, -1.6], [0.6, 3.6, -5.5], "dutch"), [A("wren_brace", [0.6, -5.5], ("cam", 25), "smug", [(W(27, 3), "happyArcs")])], sfx=[fx("transition"), fx("click", word=W(27, 4))])
BN = SC("home", room="bedroom", night=True, sneakers="clean", crutches=True)
S(28, 0, BN, cam([6, 6, 11], [0.6, 3.0, -5.5], "push", 0.25), [A("wren", [0.6, -5.5], ("cam", 20), "bigHappy", [(W(28, 3), "smug")], clips=[("armsUp", W(28, 4))])], sfx=[fx("transition"), fx("pop_soft_in", word=W(28, 5))])
PC = SC("court", night=True, porchCam=True, packages=PK_NONE)
S(28, 6, PC, cam(L(3, -2.5, 3.2, 7.5), L(3, -1.4, 6.4, 0.4), "push", 0.25), [A("wren", H(3, -2.4, 1.6), Y(3, 180), "smug", clips=[("handUpQuick", W(28, 7))], y=0.7)])
S(28, 14, PC, cam(L(3, -1.4, 7.2, 2.6), L(3, -1.4, 7.3, 0.35), "push", 0.35, fov=40), sfx=[fx("camera_shutter", word=W(28, 15))])

# ================================================================ 29-31: everything is back
S(29, 0, SC("court", packages=PK_ALL), cam([0, 34, -78], [0, 2, 14], "crane", 0.5), extent=90, focus=[0, 0, 10], sfx=[fx("transition"), fx("riser_burst", word=W(29, 6), lead=1.6, gain=-4)])
S(29, 6, SC("court", packages=PK_ALL), cam(L(1, -3.0, 4.4, 6.6), L(1, -3.6, 1.0, 1.6), "whip", fov=42), sfx=[fx("bell_pop", word=W(29, 9))])
BACK = SC("court", packages=PK_NONE)
S(30, 0, BACK, cam(*front(2, 12, 9.5, "pruitt", 6.5), "whip"), [A("pruitt", H(2, 12, 9.5), Y(2), "bigHappy", [(W(30, 1), "laugh")], prop="parcel")], sfx=[fx("pop_b")])
S(30, 1, BACK, cam(*front(5, 2, 14, "okafor", 6.5, side=-1.4), "push"), [A("okafor", H(5, 2, 14), Y(5), "happyArcs", [(W(30, 2), "bigHappy")])], sfx=[fx("pop_c")])
S(30, 2, SC("town"), cam([116, 5.4, -7], [116, 3.4, -20], "push", 0.2), [A("cardKidA", [113.6, -20], ("cam", 15), "bigHappy", prop="parcel"), A("cardKidB", [118.4, -20.5], ("cam", -15), "laugh", clips=[("handUpQuick", W(30, 2))])], extent=24, sfx=[fx("pop_soft")])
S(30, 3, BACK, cam([0, 9, -42], [0, 4, -18], "push", 0.2), [A(c, [x, z], y, "bigHappy", clips=[("cheerLoop", W(30, 3))]) for c, x, z, y in
  [("townieA", -9, -18.5, 170), ("ashA", -4.5, -19.5, 175), ("gran", 0, -20, 180), ("abernathy", 4.5, -19.5, 185), ("ashB", 9, -18.5, 190), ("cardKidB", -2.2, -16, 180), ("townieB", 2.4, -16, 180)]],
  sfx=[fx("crowd_cheer", gain=-8)], extent=40)
r0, r1 = H(3, -4, 14.5), H(3, -4, 4.8)
S(31, 0, BACK, cam(L(3, 3, 4.2, 22), L(3, -4, 3.2, 8), "push", 0.2), [A("wren", r0, Y(3, 180), "bigHappy", run=True, walk=r1)], sfx=[fx("whoosh_quick")])
L31 = SC("home", room="kitchen")
S(31, 4, L31, cam([8.8, 4.6, 6.8], [12, 3.3, -1], "push", 0.25), [A("wren", [12, -1], ("cam", 15), "dotSmile", [(W(31, 6), "neutralTalk")], prop="phone", look_=[0, 0.05])], sfx=[fx("transition"), fx("click", word=W(31, 5))])

# ================================================================ 32-38: the video - it's me; the payoffs
CAMOV = lambda s0: {"kind": "cam", "label": "FRONT PORCH", "start": s0}
CAMP, CAMT = L(3, -4, 8.6, 0.6), L(3, -4, 0, 16)
S(32, 0, SC("cam"), cam(CAMP, CAMT, "hold", fov=84), overlay=CAMOV("03:11:58"), sfx=[fx("transition"), fx("riser_fear", dur=5.0, gain=-3)])
S(32, 5, SC("cam"), cam(CAMP, CAMT, "hold", fov=84), [A("wren_pj", H(3, -4, 1.2), Y(3), "eyesClosedTalk", prop="sack", y=0.7)], overlay=CAMOV("03:12:00"), sfx=[fx("creak", gain=-4)])
c0, c1 = H(3, -4, 5), H(3, -4, 13)
S(33, 0, SC("cam"), cam(CAMP, CAMT, "hold", fov=84), [A("wren_pj", c0, Y(3), "eyesClosedTalk", walk=c1, prop="sack", y=0.1)], overlay=CAMOV("03:12:03"))
n0, n1 = H(3, -4, 5.5), H(3, -4, 15)
S(33, 10, SC("court", night=True, packages=PK_NEIGH), cam(L(3, -3.2, 3.6, 10), L(3, -4, 3.5, 5.5), "pull", 0.2), [A("wren_pj", n0, Y(3), "eyesClosedTalk", walk=n1, prop="sack")], sfx=[fx("riser", word=W(33, 13), lead=1.0, gain=-3)])
S(34, 0, L31, cam([12.6, 4.2, 3.4], [12, 3.6, -1], "whip", fov=42), [A("wren", [12, -1], ("cam", 0), "hollowShock", prop="phone")], sfx=[fx("camera_shutter")])
g0, g1 = [-26, 2], [-6, 20]
S(35, 0, SC("court", night=True, packages=PK_NEIGH), cam([-34, 8, -26], [-16, 2, 10], "push", 0.25), [A("wren_pj", g0, yaw_to(g0, g1), "eyesClosedTalk", walk=g1, prop="sack")], extent=50, sfx=[fx("transition")])
S(35, 8, SC("court", night=True, packages=[0, 1, 4, 5]), cam(L(2, -10.5, 4.0, 0.3), L(2, -4, 3.0, 2.6), "push", 0.1, lat=0), [A("wren_pj", H(2, -4, 2.6), ("cam", 35), "eyesClosedTalk", clips=[("reachForward", W(35, 9))], prop="parcel", y=0.7)])
S(36, 0, SC("court", night=True, packages=PK_NEIGH), cam(L(3, -3, 1.0, 13), L(3, -4, 0.4, 7), "pull", 0.3, fov=40), [A("wren_pj", H(3, -4, 8), Y(3), "eyesClosedTalk", walk=H(3, -4, 11.5), prop="sack")], sfx=[fx("pop_soft_in", word=W(36, 4))])
PN = SC("town", night=True)
S(37, 0, PN, cam([-147, 4, -13], [-140.5, 1.6, -27.5], "push", 0.2), [A("wren_pj", [-146.5, -22], 160, "eyesClosedTalk", walk=[-143.5, -28], prop="sack")], vfx=[CAT], extent=28, sfx=[fx("transition")])
S(38, 0, SC("court", night=True, packages=PK_NONE), cam([0, 30, -70], [0, 2, 20], "pull", 0.2), extent=90, focus=[0, 0, 10], sfx=[fx("transition")])
S(38, 6, SC("home", room="bedroom", night=True, sneakers="clean", crutches=True), cam([6.5, 6, 9], [-4, 3, -6], "push", 0.2), [A("wren_brace", [-1, -1.5], ("cam", 10), "eyesClosedTalk")], sfx=[fx("clock_tick", dur=2.0, gain=-6)])

# ================================================================ 39-44: Felix, the twist, the next danger
T = SC("court", packages=PK_NONE)
S(39, 0, T, cam(L(3, 14.3, 4.3, 24), L(3, 14.3, 3.4, 13.5), "push", 0.2), [A("felix", fp, Y(3, 90), "blank", prop="phone"), A("wren", wp, Y(3, -90), "worried", [(W(39, 2), "nervous")])], sfx=[fx("transition")])
S(39, 3, T, cam(L(3, 13.0, 4.1, 17), L(3, 12, 3.7, 13.5), "push", 0.2), [A("felix", fp, Y(3, 40), "deadpan", [(W(39, 8), "blank")], prop="phone", look_=[0, 0.05])], sfx=[fx("clock_tick", dur=2.2, gain=-6)])
S(40, 0, T, cam(L(3, 13.4, 4.3, 18), L(3, 12, 3.7, 13.5), "push", 0.15), [A("felix", fp, Y(3, 50), "worried", talk=True, prop="phone")])
S(40, 3, SC("cam"), cam(CAMP, CAMT, "push", 0.12, fov=84), [A("wren_pj", H(3, -4, 6), Y(3), "eyesClosedTalk", walk=H(3, -4, 11), prop="sack", y=0.1)], overlay=CAMOV("03:12:05"), sfx=[fx("transition")])
S(40, 9, T, cam(L(3, 17.6, 4.2, 18.5), L(3, 16.6, 3.6, 13.5), "push", 0.15, fov=44), [A("wren", wp, ("cam", -20), "hollowShock", [(W(40, 12), "worried")])], sfx=[fx("transition")])
LNN = SC("home", room="kitchen", night=True)
S(41, 0, LNN, cam([12, 5, 11], [12, 3.4, -1], "push", 0.2), [A("felix_hood", [10.3, -1], ("cam", 25), "deadpan", [(W(41, 5), "blank")], look_=[0.03, 0.05]), A("wren", [13.7, -1], ("cam", -25), "worried", prop="phone", look_=[-0.02, 0.05])], sfx=[fx("transition")])
S(42, 0, SC("cam", packages=[4]), cam(CAMP, CAMT, "hold", fov=84), [A("wren_pj", H(3, -4, 5), Y(3), "eyesClosedTalk", walk=H(3, -4, 12), prop="sack", y=0.1)], overlay=CAMOV("02:47:31"), sfx=[fx("transition"), fx("riser_fear", dur=4.0, gain=-3)])
S(43, 0, SC("court", night=True, packages=[4]), cam(L(4, 2.5, 4.0, 0.3), L(4, -4, 3.0, 2.8), "push", 0.1, lat=0), [A("wren_pj", H(4, -4, 2.8), ("cam", -35), "eyesClosedTalk", clips=[("reachForward", W(43, 2))], y=0.7)])
S(43, 4, SC("court", night=True, packages=[4]), cam(L(4, -3.2, 3.6, 6.0), L(4, -3.6, 1.0, 1.6), "push", 0.25, fov=40), sfx=[fx("bell_pop", word=W(43, 5))])
S(44, 0, SC("court", packages=[4]), cam(L(4, -5.6, 2.8, 0.9), L(4, -2.6, 3.4, 7), "push", 0.2), [A("felix", H(4, -2.6, 7), Y(4, 180), "blank", [(W(44, 2), "worried")], look_=[0, 0.05])], sfx=[fx("transition")])
S(44, 4, SC("court", packages=[4]), cam(L(4, -3.0, 4.2, 6.2), L(4, -3.6, 1.0, 1.6), "dutch", fov=40), sfx=[fx("riser_burst", lead=1.8, gain=-2), fx("camera_shutter", at=2)])

# ---- every face alive: an actor left on one expression gets its pair at the middle of the shot
cues = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (cues[i] + cues[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and PAIR[a["faces"][0]["v"]] != a["faces"][0]["v"] and cues[i + 1] - cues[i] > 2:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
    s.pop("_mode")

story = {"audio": "audio/everything-comes-back.wav", "names": ["Wren", "Felix", "Mom", "Mrs.", "Pruitt", "Pruitt's", "Mr.", "Okafor's", "Felix's", "Sunday", "Friday"], "sfx": [],
         "endHoldFrames": 32, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
