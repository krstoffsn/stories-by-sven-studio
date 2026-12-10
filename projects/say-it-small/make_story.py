# "Say It Small" (2026-12-06): story.json from the approved script, cast, visuals, preview and the slowed voice-over.
#   python3 make_story.py  ->  story.json  (then: npx tsx scripts/build-video.ts projects/say-it-small)
# Places: Main Street by day (walks with the line of beans), the bakery cafe (grown-ups' keychain fears), the school lawn
# (Brax, the assembly), the kitchen (Mom), the pier at night (the Lantern Festival, the giant), a hideout under the pier.
# The giant: pier-sized beside the pier while they fight it (G1), lighthouse-sized in the wide shots (G2).
import json, math, os, sys, random
HERE = os.path.dirname(os.path.abspath(__file__))
import importlib.util   # loaded under another name: make_preview.py itself imports left-behind's make_preview
_sp = importlib.util.spec_from_file_location("ssm_preview", os.path.join(HERE, "make_preview.py")); _m = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(_m)
premium, BEANS, GIANT = _m.premium, _m.BEANS, _m.GIANT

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
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "blank": "worried", "deadpan": "blank"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), walk=None, run=False, talk=None, prop=None, propColor=None, y=None, look_=None, path=None):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "runLeaning" if run else "walk", "at": -1000}] if (walk or run or path) else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if walk: a["to"] = list(walk)
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if propColor: a["propColor"] = propColor
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    return a
def back(p, d, speed=0.23, pre=70): return [round(p[0] - d[0] * speed * pre, 2), round(p[1] - d[1] * speed * pre, 2)]   # where a walker starts so it is at p on frame 0
def stroll(p0, p1_dir, speed=0.23, pre=70):   # a walk already under way when the shot starts; the end is filled in once lengths are known
    return [{"f": -pre, "pos": list(p0)}, {"speed": speed, "dir": p1_dir, "pre": pre}]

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
    if track: c["track"] = track   # [dx, dz] per frame: the camera travels with a walker
    return c
HEAD = {"sam": 3.7, "brax": 4.15, "cardKid": 3.75, "ash": 3.75}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 4.6)
def near(pos, ch, d=(0, 8), up=0.5, low=-0.3, y=0):
    """camera d = (dx, dz) from an actor; aimed a little below the head so the face sits in the upper half of the frame"""
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]

def fear(kind, x, y, z, size, color, yaw=0, **k): return {"type": "fear", "kind": kind, "pos": [x, y, z], "size": size, "color": color, "yaw": yaw, **k}
def box(x, y, z, w, h, d, color, rotY=0, glow=None, rotX=0, rotZ=0):
    it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY, "rotX": rotX, "rotZ": rotZ}
    if glow: it["glow"] = glow
    return it
def cyl(x, y, z, r, h, color, glow=None):
    it = {"shape": "cyl", "pos": [x, y, z], "size": [r, h], "color": color}
    if glow: it["glow"] = glow
    return it
def props(items): return {"type": "props", "items": items}
def bench(x, z, c="#8a5a34"): return [box(x, 1.2, z, 5, 0.3, 1.4, c), box(x, 2.0, z - 0.6, 5, 1.0, 0.2, c), box(x - 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40"), box(x + 2.1, 0.6, z, 0.25, 1.2, 1.2, "#3a3a40")]
def planter(x, z, c="#c8643a"): return [box(x, 0.7, z, 2.4, 1.4, 2.4, c), cyl(x, 1.9, z, 1.1, 1.4, "#3e8a3a"), cyl(x - 0.5, 2.6, z + 0.3, 0.25, 0.3, "#f0c040", 0.3), cyl(x + 0.5, 2.5, z - 0.2, 0.25, 0.3, "#f06a8a", 0.3)]
def kids(area, n, facing, mood="calm", walk=0.3, seed=1, y=None, keep=()):
    d = {"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": [list(k) for k in keep]}
    if y is not None: d["y"] = y
    return d
def trail(ai, p0, n, yaw, lag0=7, step=6, size=0.62, k0=0):   # a line of beans waddling after actor ai
    return [dict(fear("bean", p0[0], 0, p0[1], size + 0.05 * ((i + k0) % 3), BEANS[(i + k0) % 8], yaw=yaw, walk=True), follow=ai, lag=lag0 + step * i) for i in range(n)]
def pop_in(w, d=0, v=1): return [{"f": 0, "v": 0}, {"f": Wf(w, d), "v": 0}, {"f": Wf(w, d + 5), "v": v}]

# ---- scenes
SC = lambda set_, sp, mood, base=None: dict(set=set_, setParams=sp, mood=mood, base=base)
STREET = SC("suburb", {}, "day"); STREETC = SC("suburb", {}, "close")
PIER = SC("suburb", {"night": True}, "night")
KITCHEN_N = SC("modernHome", {"room": "kitchen", "night": True}, "close", "inNight"); KITCHEN = SC("modernHome", {"room": "kitchen"}, "close", "in")

# ---- set dressing
R = random.Random(3)
LANTERNS = [cyl(205 + i * 6, 5.4 + (i % 2) * 0.6, -20 + (-2.6 if i % 2 else 2.6), 0.45, 0.8, "#ffb24a", 2.4) for i in range(14)]
STARS = [{"shape": "box", "pos": [R.uniform(300, 700), R.uniform(70, 320), R.uniform(-420, 260)], "size": [s := R.uniform(0.6, 1.6), s, s], "color": "#ffffff", "glow": 4} for _ in range(160)]
STALLS = []
for zx, c1 in [(-30, "#e8483a"), (-12, "#3a8ad8")]:
    STALLS += [box(188, 1.6, zx, 6, 3.2, 4, "#d8c8a8"), box(188, 4.0, zx, 6.6, 0.5, 4.6, c1), box(188, 4.4, zx, 6.6, 0.35, 4.6, "#f4f0e6")] + [cyl(185.5 + j * 2.5, 3.5, zx + 2.4, 0.3, 0.5, "#ffd070", 2.5) for j in range(3)]
def sky(cam_x=None, d=12): return props([l for l in LANTERNS if cam_x is None or abs(l["pos"][0] - cam_x) > d] + STALLS + STARS)
G1, G2 = [240, -4], [258, 30]   # the giant: beside the pier while they fight it; beside the lighthouse (282, 20; 42 tall) when it towers
def giant(at=G2, size=58, **k): return fear("giant", at[0], 0, at[1], size, GIANT, yaw=-130 if at == G2 else 170, glow=0.12, **k)
def mist(at=G2): return {"type": "steam", "pos": [at[0], 1, at[1]], "count": 40, "spread": 14, "rise": 0.05, "size": 6, "color": "#8a9ab8", "opacity": 0.25}
def deck(n, mood, keep=(), seed=8, x0=208, x1=286): return kids([x0, -22.6, x1, -17.4], n, 120, mood, 0, seed, y=0.6, keep=keep)
U, GY = [400, -150], -0.5   # the hideout under the pier (built in open water: the real deck is too low to sit under)
UNDER_P = [box(U[0], GY - 0.5, U[1], 34, 1.0, 16, "#c8b088")] + [box(U[0] - 3 + j * 4, GY + 0.05, U[1] + 3 - j * 2.2, 2.2, 0.5, 1.6, "#7a7a78", 15 * j) for j in range(3)]
UNDER_P += [cyl(U[0] + x, 2.0, U[1] + z, 0.45, 6.6, "#4a3828") for x in range(-15, 16, 6) for z in (-4.2, 4.2)]
UNDER_P += [box(U[0] + x * 1.02, 5.5, U[1], 0.9, 0.5, 10, "#6a5038") for x in range(-16, 17)]
UNDER_P += [box(U[0] + x * 1.02 + 0.51, 5.82, U[1], 0.1, 0.06, 9.6, "#ffb860", 3.0) for x in range(-16, 16)]
UNDER_P += [box(U[0], 5.1, U[1] + z, 34, 0.4, 0.5, "#4a3828") for z in (-4.2, 4.2)]
UNDER = SC("suburb", {"night": True}, "night")
X, Z = 118, -26   # the school lawn
LAWN_P = bench(X - 14, -40) + bench(X + 14, -40) + planter(X - 6, -44) + planter(X + 6, -44)
LAWN_KEEP = [[X - 14, -40, 3.6], [X + 14, -40, 3.6], [X - 6, -44, 2.2], [X + 6, -44, 2.2]]
SX = 60   # Main Street
STREET_P = bench(SX - 22, 12.2, "#2a6a5a")   # no planter: it sat in front of the tracking cameras
CAFE = [-32, -14.8]   # bakery cafe tables are at x -45 (street lamp at -46, -12.4 in front) and -32; stools at +-2.2; chalkboard at (-36.5, -12.8)
CL, CR = [CAFE[0] - 2.2, CAFE[1] + 1.5], [CAFE[0] + 2.2, CAFE[1] + 1.5]   # stand in front of the stools, not in them

shots = []
def resolve(o, cue):
    if isinstance(o, dict):
        if "__w" in o: return FR(o["__w"]) - FR(cue) + o["d"]
        return {k: resolve(v, cue) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, cue) for v in o]
    return o
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d
def S(line, off, scene, camera, actors=(), vfx=(), sfx=(), extent=None, crowds=(), shake=None):
    sc = dict(scene); mood, base = sc.pop("mood"), sc.pop("base")
    k0 = camera["keys"][0] if camera["keys"][0].get("f") != -6 else camera["keys"][1]
    p, t = k0["pos"], k0["target"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    lo = premium(p, t, mood, base)
    if mood == "night": lo["post"]["bloom"]["strength"] = 0.5   # full night bloom turns pier lamps into blobs over faces
    cue = W(line, off)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, **sc, "look": "DAY_SUN", "lookOverrides": lo, "actors": [dict(a) for a in actors],
         "camera": camera, "shadow": {"focus": [t[0], 0, t[2]], "extent": extent or max(16, min(90, math.dist(p, t) * 1.6))}, "motionBlur": "auto"}
    if vfx: s["vfx"] = resolve(list(vfx), cue)
    if crowds: s["crowds"] = list(crowds)
    if shake: s["camera"]["shake"] = resolve(shake, cue)
    sx = list(sfx)
    if any(k.get("f") == -6 for k in camera["keys"]): sx.append(fx("whoosh_air", at=0, lead=0.15))
    if sx: s["sfx"] = sx
    shots.append(s)

# ================================================================ 1: the hook
w0 = [34, 10.5]
S(1, 0, STREET, cam([57.5, 2.6, 19.5], [49.0, 2.4, 10.5], "hold", fov=50, track=[0.23, 0]), [A("sam", w0, 90, "nervous", path=stroll(w0, [1, 0]))],
  trail(0, w0, 10, 90) + [props(bench(SX - 22, 12.2, "#2a6a5a"))], crowds=[kids([SX - 80, -11.5, SX + 80, -7.5], 30, 180, walk=1.0, seed=7)], extent=40,
  sfx=[fx("pop_soft_in", word=W(1, 4))])
s2 = [64, 10.5]
S(1, 7, STREETC, cam([65.5, 2.4, 20.5], [63.6, 2.5, 10.3], "push", 0.15, fov=44, lat=0), [A("sam", s2, 20, "nervous", [(W(1, 9), "dotSmile")], clips=[("shrugOut", W(1, 8))])],
  [fear("bean", s2[0] - 1.2 - (i % 5) * 0.75, 0, s2[1] + 0.9 - (i // 5) * 1.0, 0.62, BEANS[i % 8], yaw=30 + 9 * (i % 3)) for i in range(10)] + [props(planter(SX - 12, 12.5))],
  crowds=[kids([SX - 80, -11.5, SX + 80, -7.5], 30, 180, walk=1.0, seed=7)], extent=16, sfx=[fx("pop_c", word=W(1, 10))])
S(1, 11, PIER, cam([214, 6, -33], [267, 12, 30], "tilt", 16, fov=52), [], [sky(214, 22), giant(scale=[{"f": 0, "v": 0.3}, {"f": 30, "v": 1.0}]), mist()],
  crowds=[deck(36, "panic")], extent=140, sfx=[fx("transition"), fx("riser_burst", word=W(1, 14), lead=1.6, gain=-8)])

# ================================================================ 2-6: the rule
wa, wb, wc = back([30, -10.5], [1, 0], 0.2), back([44, -10.5], [1, 0], 0.2), back([22, 10.5], [1, 0], 0.2)
S(2, 0, STREET, cam([35, 3.0, 1.5], [29.5, 1.6, -10.5], "hold", fov=52, track=[0.2, 0]),
  [A("townieA", wa, 90, "dotSmile", path=stroll(wa, [1, 0], 0.2)), A("cardKidA", wb, 90, "neutralTalk", path=stroll(wb, [1, 0], 0.2)), A("ashB", wc, 90, "bigHappy", path=stroll(wc, [1, 0], 0.2))],
  [dict(fear("spider", wa[0], 0, wa[1], 0.9, "#6a4a9a", yaw=90, walk=True), follow=0, lag=12), dict(fear("bean", wb[0], 0, wb[1], 0.8, BEANS[5], yaw=90, walk=True), follow=1, lag=10),
   dict(fear("goose", wc[0], 0, wc[1], 1.0, "#f4f4ee", yaw=90, walk=True), follow=2, lag=11)], extent=40, sfx=[fx("transition")])
S(2, 7, STREETC, cam([36.5, 1.2, -5.5], [38.5, 0.6, -10.5], "push", 0.2, fov=40, lat=0, track=[0.2, 0]), [A("cardKidA", back([42, -10.5], [1, 0], 0.2, 40), 90, "neutralTalk", path=stroll(back([42, -10.5], [1, 0], 0.2, 40), [1, 0], 0.2, 40))],
  [dict(fear("bean", 42 - 8, 0, -10.5, 0.8, BEANS[5], yaw=90, walk=True), follow=0, lag=20)], extent=16, sfx=[fx("pop_soft", word=W(2, 11))])
sp = back([112, -30], [1, 0], 0.2, 30)
S(3, 0, STREET, cam([121, 3.6, -21], [114, 2.2, -30], "hold", fov=48, track=[0.2, 0]), [A("ashA", sp, 90, "nervous", path=stroll(sp, [1, 0], 0.2, 30))],
  [dict(fear("spider", sp[0], 0, sp[1], 1.1, "#6a4a9a", yaw=90, walk=True), follow=0, lag=10), props(LAWN_P)], crowds=[kids([X - 22, -47, X + 22, -42], 12, 0, seed=4, keep=LAWN_KEEP)], sfx=[fx("transition")])
S(3, 10, STREETC, cam([114.8, 0.9, -26.4], [112.8, 0.6, -30], "push", 0.25, fov=38, lat=0.4), [],
  [fear("spider", 112.8, 0, -30, 1.1, "#6a4a9a", yaw=60, walk=True), props(LAWN_P)], extent=14, sfx=[fx("whoosh_quick", word=W(3, 13))])
DN, GO = [X, -38.5], [X - 1.7, -37.4]
S(4, 0, STREETC, cam(*near(DN, "dunn", (1.0, 8.0)), "push", 0.35), [A("dunn", DN, ("cam", 0), "deadpan", [(W(4, 6), "nervous")], talk=[W(4, 0), W(4, 2)])],
  [fear("goose", GO[0], 0, GO[1], 1.4, "#f4f4ee", yaw=30), props(LAWN_P)], extent=18, sfx=[fx("transition")])
S(4, 8, STREET, cam([X + 3, 11, -20], [X, 3.0, -38.5], "push", 0.2, fov=40), [A("dunn", DN, 0, "neutralTalk", [(W(4, 10), "hollowShock")], talk=[W(4, 8), W(4, 9)])],
  [fear("goose", GO[0], 0, GO[1], 1.4, "#f4f4ee", yaw=20, honk=[Wf(W(4, 10)), Wf(W(4, 11), 4)]), props(LAWN_P)],
  crowds=[kids([X - 10, -36, X + 8, -31], 22, 180, "calm", 0, 11, keep=[[X, -38.5, 4], [X + 5, -31, 4]])], extent=40, sfx=[fx("pop_b", word=W(4, 10)), fx("crowd_cheer", word=W(4, 11), gain=-14, dur=1.4)])
S(5, 0, STREET, cam([X, 7.5, -8], [X, 3.0, -30], "push", 0.2, fov=55),
  [A("cardKidA", [X - 6, -28], ("cam", 10), "neutralTalk"), A("ashB", [X + 5, -30], ("cam", -10), "dotSmile"), A("townieB", [X + 1, -33], ("cam", 0), "neutralTalk")],
  [fear("bean", X - 7.2, 0, -28.6, 0.8, BEANS[2], yaw=20), fear("spider", X + 6.4, 0, -30.4, 0.9, "#6a4a9a", yaw=-20), fear("goose", X + 2.6, 0, -33.4, 1.1, "#f4f4ee"), props(LAWN_P)],
  crowds=[kids([X - 22, -47, X + 22, -40], 14, 0, seed=4, keep=LAWN_KEEP)], extent=40, sfx=[fx("transition")])
S(5, 5, STREETC, cam([X - 0.6, 1.6, -27.0], [X - 0.2, 1.0, -31.4], "push", 0.3, fov=40, lat=0), [],
  [fear("bean", X - 0.2, 0, -31.4, 1.0, BEANS[0], scale=[{"f": 0, "v": 1}, {"f": Wf(W(5, 7)), "v": 1}, {"f": Wf(W(5, 7), 8), "v": 1.35}]), props(LAWN_P)], extent=12,
  sfx=[fx("pop_c", word=W(5, 7))])
S(6, 0, STREET, cam([X + 8, 3.6, -22], [X + 2, 2.6, -32], "push", 0.25, fov=46),
  [A("ashB", [X + 1, -32], 60, "nervous", look_=[0.05, 0]), A("cardKidB", [X + 4, -34], -40, "worried")],
  [fear("bean", X + 0.2, 0, -32.9, 0.62, BEANS[3], yaw=20), props(LAWN_P)], extent=20)
LB = [X + 4.2, 1.2, -39.6]
S(6, 6, STREETC, cam([LB[0] + 1.8, 3.0, LB[2] + 6.2], [LB[0], 1.6, LB[2]], "push", 0.3, fov=40, lat=0), [],
  [props(LAWN_P + [box(LB[0], LB[1] + 0.45, LB[2], 1.6, 0.9, 0.8, "#e0503a"), box(LB[0], LB[1] + 1.06, LB[2] - 0.3, 1.64, 0.1, 0.84, "#f4f0e4", rotX=-35)]),
   fear("bean", LB[0] + 0.1, LB[1] + 0.55, LB[2] + 0.05, 0.5, BEANS[4], scale=pop_in(W(6, 7)))], extent=10, sfx=[fx("pop_soft", word=W(6, 7))])

# ================================================================ 7-8: grown-ups
S(7, 0, STREETC, cam(*near(CL, "mom", (1.6, 8.5)), "whip"), [A("mom", CL, ("cam", 25), "dotSmile")], [], extent=20)
S(8, 0, STREETC, cam([CAFE[0] + 1.2, 3.2, CAFE[1] + 3.0], [CAFE[0] - 0.45, 2.8, CAFE[1] + 0.9], "push", 0.25, fov=44, lat=0), [],   # side-on: the umbrella pole stays out of frame
  [fear("bean", CAFE[0] - 0.7, 2.68, CAFE[1] + 0.8, 0.3, BEANS[1], yaw=40), fear("bean", CAFE[0] - 0.15, 2.68, CAFE[1] + 1.0, 0.26, BEANS[6], yaw=10),
   props([cyl(CAFE[0] - 0.9, 3.0, CAFE[1] + 0.6, 0.22, 0.5, "#f4f0e6"), cyl(CAFE[0] + 0.9, 3.0, CAFE[1] - 0.5, 0.22, 0.5, "#f4f0e6")])], extent=10, sfx=[fx("pop_soft_in", word=W(8, 3))])
S(8, 7, STREETC, cam([CAFE[0] + 2, 4.4, CAFE[1] + 11.5], [CAFE[0], 3.6, CAFE[1] + 1.5], "push", 0.2, fov=56),
  [A("mom", CL, 40, "eyesClosedTalk", [(W(8, 11), "laugh")], talk=[W(8, 7), W(8, 14)]), A("townieA", CR, -40, "laugh")],
  [fear("bean", CAFE[0] - 0.4, 2.68, CAFE[1] + 0.3, 0.3, BEANS[1], yaw=20), fear("bean", CAFE[0] + 0.5, 2.68, CAFE[1] - 0.2, 0.26, BEANS[6], yaw=-20)], extent=18)

# ================================================================ 9-10: Brax
bw = back([X - 6, -30], [1, 0], 0.2, 20)
S(9, 0, STREET, cam([X - 1.5, 4.2, -18.5], [X - 6, 3.4, -30], "hold", fov=46, track=[0.2, 0]),
  [A("brax", bw, 90, "smug", path=stroll(bw, [1, 0], 0.2, 20)), A("cardKidA", [X + 0.5, -35.5], 200, "worried"), A("ashA", [X + 3.5, -34], 230, "worried")],   # behind Brax's line, not in front of the lens
  [fear("bean", X - 0.7, 0, -36.2, 0.8, BEANS[2]), fear("spider", X + 4.6, 0, -34.6, 0.9, "#6a4a9a"), props(LAWN_P)], crowds=[kids([X - 22, -47, X + 22, -41], 12, 0, "worried", seed=5, keep=LAWN_KEEP)],
  sfx=[fx("transition")])
S(9, 10, STREETC, cam(*near([X - 4, -30], "brax", (-1.2, 7.4)), "push", 0.35), [A("brax", [X - 4, -30], ("cam", 0), "smug", [(W(9, 12), "happyArcs")], talk=[W(9, 10), W(9, 13)])],
  [props(LAWN_P)], crowds=[kids([X - 22, -47, X + 22, -41], 12, 0, "worried", seed=5, keep=LAWN_KEEP)], sfx=[fx("pop_b", word=W(9, 13))])
S(10, 0, STREETC, cam([X - 7.5, 3.8, -33.0], [X - 3, 2.8, -30], "push", 0.25, fov=44, track=[0.12, 0]), [A("brax", back([X - 3, -30], [1, 0], 0.12, 10), 90, "smug", path=stroll(back([X - 3, -30], [1, 0], 0.12, 10), [1, 0], 0.12, 10))], [props(LAWN_P)],
  sfx=[fx("transition")])
S(10, 8, STREETC, cam([X - 3.6, 3.0, -32.8], [X - 0.4, 2.7, -30.2], "hold", fov=40), [A("brax", [X, -30], 70, "smug", [(W(10, 10), "nervous")])], [props(LAWN_P)],
  shake=[{"f0": Wf(W(10, 10)), "f1": Wf(W(10, 10), 10), "ampDeg": [1.6, 1.0], "mode": "alt", "decay": 0.6}], sfx=[fx("pop_c", word=W(10, 10)), fx("pop_b", word=W(10, 11))])

# ================================================================ 11-16: Sam and his ducklings
SL = [X + 2, -28]
S(11, 0, STREETC, cam(*near(SL, "sam", (0.8, 6.6)), "push", 0.35), [A("sam", SL, ("cam", 0), "nervous", [(W(11, 2), "dotSmile")], clips=[("wave", W(11, 0))])],
  [props(LAWN_P)], crowds=[kids([X - 22, -47, X + 22, -41], 12, 0, seed=4, keep=LAWN_KEEP)], sfx=[fx("transition")])
S(11, 4, STREET, cam([X + 9, 3.6, -15], [X, 1.6, -29], "pull", 0.3, fov=52), [A("sam", SL, 40, "dotSmile")],
  [fear("bean", SL[0] - 1.4 - (i % 8) * 1.05, 0, SL[1] - 0.4 - (i // 8) * 1.15 + 0.3 * ((i % 8) % 2), 0.6, BEANS[i % 8], yaw=40 + 12 * (i % 3)) for i in range(31)] + [props(LAWN_P)],
  extent=30, sfx=[fx("loading_soft", word=W(11, 6), gain=-6)])
for k, (o, col, kind) in enumerate([(0, "#f8d870", "bees"), (1, "#9ad8f0", "sneeze"), (2, "#f8b888", "bell"), (5, "#f09a9a", "ketchup")]):
    bx = X + 2 - k * 1.3
    cp, fv = [[bx + 0.9, 1.0, -23.5], [bx + 0.3, 3.4, -25.2], [bx - 2.4, 0.6, -25.4], [bx + 0.4, 0.8, -25.4]][k], [38, 40, 40, 32][k]
    S(12, o, STREETC, cam(cp, [bx, 0.5, -27.6], "push", 0.3, fov=fv, lat=0.3 * (1 - 2 * (k % 2))), [],
      [fear("bean", bx, 0, -27.6, 0.7, col, yaw=-10 + 12 * k, scale=pop_in(W(12, o))), fear("bean", bx - 1.2, 0, -28.4, 0.62, BEANS[k + 1], yaw=25), fear("bean", bx + 1.3, 0, -28.6, 0.6, BEANS[k + 3], yaw=-25), props(LAWN_P)],
      extent=10, sfx=[fx(["pop_soft_in", "pop_c", "bell_pop", "pop_b"][k], word=W(12, o))])
w13 = back([41, 10.5], [1, 0])
S(13, 0, STREET, cam([50, 2.2, 8.5], [38, 1.2, 10.0], "hold", fov=44, track=[0.23, 0]), [A("sam", w13, 90, "dotSmile", path=stroll(w13, [1, 0]))],
  trail(0, w13, 12, 90, k0=3) + [props(STREET_P)], crowds=[kids([SX - 80, -11.5, SX + 80, -7.5], 30, 180, walk=1.0, seed=7)], extent=30, sfx=[fx("transition")])
S14 = [62, 9.5]; TB = [64.6, 8.0]
S(14, 0, STREETC, cam([63.3, 4.4, 19.5], [63.3, 3.4, 8.8], "push", 0.3, fov=46),
  [A("sam", S14, yaw_to(S14, TB) - 25, "nervous", clips=[("pointUp", W(14, 7))], talk=[W(14, 7), W(14, 11)]), A("townieB", TB, yaw_to(TB, S14), "neutralTalk", [(W(14, 9), "dotSmile")])],
  [fear("bean", S14[0] - 1.2 - i * 0.8, 0, S14[1] + 0.6 - 0.3 * (i % 2), 0.6, BEANS[i % 8], yaw=60) for i in range(5)]
  + [fear("bean", S14[0] - 0.9, 0, S14[1] + 1.5, 0.6, BEANS[6], yaw=40, scale=pop_in(W(14, 11)))] + [props(STREET_P)], extent=20, sfx=[fx("pop_soft_in", word=W(14, 11))])
S(14, 8, STREETC, cam(*near(S14, "sam", (0.4, 6.2)), "push", 0.35), [A("sam", S14, ("cam", 15), "nervous", clips=[("pointUp", W(14, 9))], talk=[W(14, 8), W(14, 11)])],
  [fear("bean", S14[0] - 0.9, 0, S14[1] + 1.5, 0.6, BEANS[6], yaw=40, scale=pop_in(W(14, 11)))], extent=12)
S(15, 0, STREETC, cam([SX - 8.2, 4.4, 8.0], [SX - 8.2, 0.5, 10.5], "hold", fov=40, track=[0.23, 0]), [A("sam", back([SX - 6, 10.5], [1, 0]), 90, "dotSmile", path=stroll(back([SX - 6, 10.5], [1, 0]), [1, 0]))],
  trail(0, back([SX - 6, 10.5], [1, 0]), 8, 90, lag0=6, step=5), extent=14)
BS, SS = [X - 1, -30.5], [X + 2.2, -29.6]
S(16, 0, STREETC, cam(*near(BS, "brax", (1.0, 7.0)), "push", 0.35), [A("brax", BS, ("cam", 15), "smug", [(W(16, 12), "laugh")], clips=[("pointUp", W(16, 13))], talk=[W(16, 0), W(16, 13)])],
  [props(LAWN_P)], extent=16, sfx=[fx("transition")])
S(16, 5, STREETC, cam(*near(SS, "sam", (-0.8, 6.4)), "push", 0.35), [A("sam", SS, ("cam", -10), "worried", [(W(16, 8), "sadClosed")], look_=[0, 0.04])], [props(LAWN_P)], extent=14)
S(16, 9, STREETC, cam(*near(BS, "brax", (1.6, 6.2)), "push", 0.4), [A("brax", BS, ("cam", 20), "smug", [(W(16, 12), "laugh")], clips=[("pointUp", W(16, 13))], talk=[W(16, 9), W(16, 13)])], [props(LAWN_P)], extent=16)
S(16, 14, STREET, cam([X + 2, 4.8, -20.5], [X + 2, 3.2, -33], "push", 0.25, fov=50),
  [A("cardKidA", [X - 2, -32], ("cam", 20), "laugh", clips=[("pointUp", W(16, 15))]), A("ashA", [X + 5.5, -33], ("cam", -20), "laugh", clips=[("pointUp", W(16, 16))]), A("cardKidB", [X + 2, -35], ("cam", 0), "bigHappy")],
  [props(LAWN_P)], crowds=[kids([X - 22, -47, X + 22, -41], 12, 0, "calm", seed=6, keep=LAWN_KEEP)], extent=30, sfx=[fx("crowd_cheer", word=W(16, 15), gain=-14, dur=1.4)])

# ================================================================ 17-18: Mom
KM, KS = [-8.5, -0.6], [-11.4, 1.2]   # Sam to Mom's left: on her right he stood in front of her
S(17, 0, KITCHEN_N, cam([-9.0, 5.8, 10.5], [-10, 3.0, 0.3], "push", 0.25, fov=56), [A("mom", KM, yaw_to(KM, KS) + 35, "dotSmile", talk=[W(17, 5), W(17, 11)]), A("sam", KS, yaw_to(KS, KM) - 35, "neutralTalk")],
  [fear("bean", KS[0] + 1.0, 0, KS[1] - 0.4, 0.6, BEANS[1], yaw=-60), fear("bean", KS[0] + 1.8, 0, KS[1] + 0.3, 0.6, BEANS[4], yaw=-80)], sfx=[fx("transition")])
S(17, 5, KITCHEN_N, cam(*near(KM, "mom", (-1.5, 9.5)), "push", 0.4), [A("mom", KM, ("cam", 10), "eyesClosedTalk", [(W(17, 9), "dotSmile")], talk=[W(17, 5), W(17, 11)])])
S(18, 0, KITCHEN_N, cam(*near(KS, "sam", (1.2, 6.8)), "push", 0.35), [A("sam", KS, ("cam", -25), "nervous", look_=[0.03, -0.05])], sfx=[fx("pop_soft", word=W(18, 4))])

# ================================================================ 19-24: the Lantern Festival; the backpack
S(19, 0, PIER, cam([198, 5, -26.5], [240, 4, -20], "push", 0.15, fov=50), [], [sky(198, 8)],
  crowds=[deck(40, "calm"), kids([180, -34, 198, -6], 14, 90, "calm", 0, 9, keep=[[188, -30, 4.5], [188, -12, 4.5]])], extent=110, sfx=[fx("transition"), fx("crowd_cheer", at=6, gain=-16, dur=2.2)])
lan = lambda c, x, z, yaw, f, col="#ff8a3a": A(c, [x, z], yaw, f, clips=[("holdUp", -1)], prop="paperLantern", propColor=col, y=0.6)
S(20, 0, PIER, cam([234.5, 4.6, -22.2], [222.6, 3.4, -19.6], "push", 0.15, fov=46),
  [lan("sam", 224.5, -20.6, 70, "bigHappy", "#ffb03a"), lan("mom", 222.4, -18.8, 95, "dotSmile", "#ff6a4a"), lan("cardKidA", 220.2, -21.4, 80, "bigHappy", "#ffd04a")],
  [sky(234, 9)], crowds=[deck(20, "calm", [[228, -20, 9]], 21)], extent=24)
SR, BR0 = [236, -18.4], [240.5, -20.6]
S(21, 0, PIER, cam([236.8, 4.4, -27.5], [237.2, 3.4, -19.2], "hold", fov=46),
  [A("brax", BR0, -90, "smug", walk=[236.8, -19.6]), A("sam", SR, 180, "dotSmile", [(W(21, 3), "hollowShock")], path=[{"f": 0, "pos": SR}, {"word": W(21, 3), "pos": SR}, {"word": W(21, 5), "pos": [235.6, -16.4], "yaw": 180}], prop="paperLantern", propColor="#ffb03a", clips=[("holdUp", -1)])],
  [sky(237, 9)], crowds=[deck(20, "calm", [[237, -19, 6]], 22)], extent=20, sfx=[fx("pop_b", word=W(21, 3))])
S(21, 5, PIER, cam(*near([235.6, -16.4], "sam", (0.6, -5.8), y=0.6), "hold", fov=44), [A("sam", [235.6, -16.4], ("cam", 0), "hollowShock", y=0.6)], [sky(236, 9)],
  shake=[{"f0": 0, "f1": 9, "ampDeg": [2.0, 1.2], "mode": "alt", "decay": 0.5}], extent=14, sfx=[fx("pop_c", at=0)])
BB = [237.0, -19.8]
S(22, 0, PIER, cam([232.0, 4.6, -25.0], [237.0, 3.8, -19.8], "push", 0.3, fov=46), [A("brax", BB, 140, "hollowShock")],
  [sky(233, 9), fear("giant", BB[0] - 0.45, 2.4, BB[1] + 0.54, 24, GIANT, yaw=200, scale=[{"f": 0, "v": 0.001}, {"f": Wf(W(22, 3)), "v": 0.001}, {"f": Wf(W(22, 3), 8), "v": 0.1}])],   # out of the backpack
  crowds=[deck(16, "worried", [[236, -20, 6]], 23)], extent=16, sfx=[fx("riser_fear", word=W(22, 3), dur=3.2, gain=-10)])
S(23, 0, PIER, cam([230, 3.6, -25.6], [236.5, 4.4, -19.5], "push", 0.15, fov=52), [A("brax", BB, 120, "hollowShock", y=0.6), A("sam", [234.4, -18.0], 130, "hollowShock", y=0.6)],
  [sky(232, 9), fear("giant", BB[0] - 1.0, 0.6, BB[1] + 0.6, 24, GIANT, yaw=-60, scale=[{"f": 0, "v": 0.12}, {"f": Wf(W(23, 3)), "v": 0.2}, {"f": Wf(W(23, 6), 6), "v": 0.3}])],
  crowds=[deck(24, "panic", [[236, -19, 5]], 24)], extent=20)
S(24, 0, PIER, cam([214, 6, -33], [267, 14, 30], "tilt", 14, fov=52), [], [sky(214, 22), giant(scale=[{"f": 0, "v": 0.55}, {"f": Wf(W(24, 5)), "v": 1.0}]), mist()],
  crowds=[deck(36, "panic")], extent=140, sfx=[fx("transition")])
S(24, 11, PIER, cam([238, 48, -10], [258, 50, 30], "push", 0.2, fov=40, lat=0), [], [sky(), giant()], extent=60, sfx=[fx("riser", word=W(24, 15), lead=1.8, gain=-8)])

# ================================================================ 25-29: the fight
CO, CH = [241.5, -17.6], [249, -17.8]
grow = lambda a, b, w0, w1: [{"f": 0, "v": a}, {"f": Wf(w0), "v": a}, {"f": Wf(w1, 6), "v": b}]
S(25, 0, PIER, cam([247, 4.6, -27], [240, 13, -6], "hold", fov=56), [A("coach", CO, -10, "grittedAngry", clips=[("castUpBoth", W(25, 1))], y=0.6)],
  [sky(236, 16), giant(G1, 24, scale=grow(1.0, 1.25, W(25, 8), W(25, 9))), {"type": "net", "from": [CO[0], 5, CO[1] + 0.8], "to": [240, 24.6, -4], "radius": 4.6, "height": 9, "start": Wf(W(25, 2)), "flight": 14, "snap": Wf(W(25, 8), 2)}],
  crowds=[deck(16, "panic", [[243, -20, 7]], 23)], extent=40, sfx=[fx("whoosh_air", word=W(25, 2)), fx("pop_b", word=W(25, 9))])
S(26, 0, PIER, cam([267.6, 8, 8.3], [244.5, 11, -10.9], "hold", fov=60), [A("chief", CH, -40, "angryTalk", clips=[("reachForward", -1)], y=0.6), A("coach", CO, 10, "hollowShock", y=0.6)],
  [sky(253, 14), giant(G1, 26, scale=grow(1.0, 1.2, W(26, 8), W(26, 9))), {"type": "spray", "from": [CH[0] - 0.7, 3.4, CH[1] + 1.0], "dir": [-0.58, 0.42, 0.7], "speed": 1.2, "start": Wf(W(26, 3))},
   props([cyl(CH[0] + 0.6 + i * 0.9, 0.75, CH[1] - 0.2 - i * 0.35, 0.16, 0.9, "#c8302a") for i in range(6)])],
  crowds=[deck(20, "panic", [[251, -20, 6]], 22)], extent=40, sfx=[fx("hiss", word=W(26, 3), dur=1.6, gain=-6), fx("splash", word=W(26, 5), gain=-8), fx("pop_c", word=W(26, 9))])
S(27, 0, PIER, cam([216, 7.5, -31], [240, 14, -4], "push", 0.15, fov=56), [A("mom", [226, -20.6], 40, "grittedAngry", clips=[("castForward", W(27, 1))], y=0.6), A("townieA", [229, -19.2], 30, "grittedAngry", clips=[("castForward", W(27, 2))], y=0.6)],
  [sky(216, 12), giant(G1, 30, scale=grow(1.0, 1.2, W(27, 6), W(27, 8))), {"type": "fireballs", "count": 8, "from": [228, 4, -19], "velocity": [0.45, 0.42, 0.6], "every": 4, "spread": [6, 2, 2], "size": 1.2, "life": 40}],
  crowds=[deck(24, "panic", [[226, -20, 6]], 25)], extent=40, sfx=[fx("whoosh_quick", word=W(27, 1)), fx("whoosh_short", word=W(27, 3)), fx("riser_fear", word=W(27, 8), dur=2.4, gain=-8)])
S(27, 9, PIER, cam([254, 7.6, -13.4], [245.6, 1.6, -20], "hold", fov=56), [A("brax", [243.4, -18.2], 60, "hollowShock", y=0.6), A("sam", [243.2, -21.6], 70, "scream", y=0.6)],
  [sky(254, 9), {"type": "crack", "pos": [246, 0.62, -20], "length": 8.4, "start": Wf(W(27, 12)), "sag": Wf(W(28, 0))}], crowds=[deck(16, "panic", [[246, -20, 5]], 24)], extent=24)
S(28, 0, PIER, cam([249.5, 2.6, -16.2], [246.2, 0.6, -20], "hold", fov=46), [A("sam", [243.2, -21.6], 70, "scream", y=0.6)],
  [sky(249, 9), {"type": "crack", "pos": [246, 0.62, -20], "length": 8.4, "start": -20, "sag": 0}],
  shake=[{"f0": 0, "f1": 12, "ampDeg": [2.4, 1.4], "mode": "alt", "decay": 0.5}], extent=14, sfx=[fx("ice_crack", at=0, gain=-2)])
S(29, 0, PIER, cam([214, 6, -31], [266, 22, 30], "push", 0.12, fov=56), [], [sky(214, 18), giant(scale=[{"f": 0, "v": 0.85}, {"f": Wf(W(29, 7)), "v": 1.0}]), mist(),
  {"type": "fireballs", "count": 6, "from": [230, 4, -19], "velocity": [0.5, 0.6, 0.9], "every": 6, "spread": [10, 2, 2], "size": 1.4, "life": 50}],
  crowds=[deck(36, "panic")], extent=140, sfx=[fx("crowd_panic", at=0, dur=2.0, gain=-14)])

# ================================================================ 30-34: the ducklings; understanding
SD = [236.4, -21.2]
S(30, 0, PIER, cam([SD[0] + 0.8, 1.2, SD[1] + 5.0], [SD[0] + 0.5, 2.4, SD[1] + 1.0], "push", 0.2, fov=60, lat=0), [A("sam", SD, 30, "worried", look_=[0, 0.05], y=0.6)],
  [fear("bean", SD[0] + 0.9 + (i % 3) * 0.6, 0.6, SD[1] + 1.0 + (i // 3) * 0.55, 0.55, BEANS[i % 8], yaw=200 + 10 * i) for i in range(6)] + [sky(238, 9)], extent=12, sfx=[fx("transition")])
S(30, 6, PIER, cam([SD[0] + 2.2, 1.3, SD[1] + 4.2], [SD[0] + 1.5, 0.9, SD[1] + 1.3], "push", 0.25, fov=40, lat=0),
  [], [fear("bean", SD[0] + 0.9 + (i % 3) * 0.6, 0.6, SD[1] + 1.0 + (i // 3) * 0.55, 0.55, BEANS[i % 8], yaw=200 + 10 * i) for i in range(6)] + [sky(238, 9)], extent=8, sfx=[fx("pop_soft", word=W(30, 6))])
S(31, 0, PIER, cam(*near(SD, "sam", (0.8, 6.2), y=0.6), "push", 0.45), [A("sam", SD, ("cam", 0), "eyesClosedTalk", [(W(31, 5), "nervous")], y=0.6)], [sky(237, 9)],
  extent=14, sfx=[fx("riser", word=W(32, 0), lead=1.8, gain=-10)])
S(32, 0, PIER, cam(*near(SD, "sam", (0.3, 4.6), y=0.6), "push", 0.3, lat=0), [A("sam", SD, ("cam", 0), "hollowShock", [(W(32, 3), "blank")], y=0.6)], [sky(237, 9)], extent=12,
  sfx=[fx("camera_shutter", word=W(32, 3), gain=-6)])
S(33, 0, PIER, cam([214, 6, -31], [266, 22, 30], "push", 0.12, fov=56), [],
  [sky(214, 18), giant(scale=grow(0.9, 1.0, W(33, 3), W(33, 5))), mist(),
   {"type": "fireballs", "count": 6, "from": [228, 4, -19], "velocity": [0.45, 0.6, 0.6], "every": 5, "spread": [6, 2, 2], "size": 1.2, "life": 40}],
  crowds=[deck(36, "panic")], extent=140, sfx=[fx("transition")])
S(33, 7, PIER, cam([233.0, 4.2, -28.8], [230.5, 3.6, -23.2], "push", 0.25, fov=44), [A("brax", [230.5, -23.2], 180, "worried", look_=[0, 0.05], y=0.6)], [sky(234, 9)],
  crowds=[deck(20, "panic", [[231, -22, 6]], 26)], extent=18)
S(34, 0, PIER, cam([226, 3.4, -22.5], [240, 3.0, -20.5], "hold", fov=50), [A("sam", [244, -20], -90, "angryTalk", run=True, walk=[230.5, -21.2], y=0.6)],
  [sky(226, 9)], crowds=[deck(20, "panic", [[236, -20, 9], [226, -22, 5]], 27)], extent=24, sfx=[fx("whoosh_air", at=0)])

# ================================================================ 35-44: under the pier
BU, SU = [399.4, -151.6], [401.6, -150.4]
UP = props(UNDER_P + STARS)
S(35, 0, UNDER, cam([400.2, 2.3, -140.4], [400.7, 1.6, -151], "push", 0.15, fov=50), [A("brax", BU, 25, "sadClosed", y=GY - 1.5, clips=[("hugKnees", -1)]), A("sam", [406, -150.8], -90, "worried", walk=SU, y=GY)],
  [UP], extent=20, sfx=[fx("transition")])
S(36, 0, UNDER, cam(*near(SU, "sam", (-1.6, -5.2), y=GY), "push", 0.3), [A("sam", SU, ("cam", -30), "worried", talk=[W(36, 0), W(36, 4)], y=GY)], [UP], extent=12)
S(37, 0, UNDER, cam([BU[0] + 2.6, 1.5, BU[1] + 9.5], [BU[0], 1.5, BU[1]], "push", 0.3, fov=40), [A("brax", BU, 25, "sadClosed", [(W(37, 3), "worried")], y=GY - 1.5, clips=[("hugKnees", -1), ("headShake", W(37, 0))], talk=[W(37, 4), W(37, 4)])],
  [UP], extent=10)
S(38, 0, UNDER, cam([400.2, 2.6, -139.0], [400.7, 2.0, -151], "hold", fov=56), [A("brax", BU, 25, "worried", y=GY - 1.5, clips=[("hugKnees", -1)], look_=[0, -0.06]), A("sam", SU, -100, "worried", y=GY, look_=[0, -0.06])], [UP], extent=20,
  shake=[{"f0": 6, "f1": 30, "ampDeg": [1.2, 0.8], "mode": "random", "decay": 0.3}], sfx=[fx("creak", word=W(38, 3), gain=-2)])
S(38, 5, PIER, cam([214, 6, -33], [267, 22, 30], "tilt", 6, fov=56), [], [sky(214, 22), giant(scale=[{"f": 0, "v": 1.0}, {"f": Wf(W(38, 6)), "v": 1.15}]), mist()], crowds=[deck(36, "panic")], extent=140)
S(39, 0, UNDER, cam(*near(SU, "sam", (-1.6, -5.2), y=GY), "push", 0.35), [A("sam", SU, ("cam", -40), "neutralTalk", [(W(39, 4), "dotSmile")], talk=[W(39, 0), W(39, 4)], y=GY)], [UP], extent=12)
S(40, 0, UNDER, cam([BU[0] + 2.2, 1.4, BU[1] + 8.5], [BU[0], 1.6, BU[1]], "push", 0.3, fov=38), [A("brax", BU, 20, "worried", [(W(40, 1), "sadClosed")], y=GY - 1.5, clips=[("hugKnees", -1)])], [UP], extent=10)
wf = [(W(41, 0), "whisper"), (W(41, 1), "sadClosed"), (W(41, 2), "whisper"), (W(41, 3), "sadClosed")] + [(W(41, 4 + i), v) for i, v in enumerate(["whisper", "sadClosed", "whisper", "sadClosed", "whisper"])]
S(41, 0, UNDER, cam([BU[0] + 1.8, 1.4, BU[1] + 7.6], [BU[0], 1.6, BU[1]], "push", 0.25, fov=34, lat=0.3), [A("brax", BU, 20, "sadClosed", wf, y=GY - 1.5, clips=[("hugKnees", -1)])], [UP], extent=8,
  sfx=[fx("riser_fear", word=W(41, 4), dur=3.0, gain=-14)])
S(42, 0, PIER, cam([238, 8, -24], [262, 28, 28], "hold", fov=56), [], [sky(240, 9), giant(), mist()], crowds=[deck(36, "worried", [[240, -20, 8]], 12)], extent=140, sfx=[fx("transition")])
S(43, 0, PIER, cam([240, 8, -22], [258, 30, 30], "tilt", -27, fov=56), [],
  [sky(240, 9), giant(scale=[{"f": 0, "v": 1}, {"f": Wf(W(43, 0)), "v": 1}, {"f": Wf(W(43, 3), 6), "v": 0.55}, {"f": Wf(W(43, 4)), "v": 0.55}, {"f": Wf(W(43, 4), 6), "v": 0.25}, {"f": Wf(W(43, 5)), "v": 0.25}, {"f": Wf(W(43, 5), 6), "v": 0.05}]), mist()],
  crowds=[deck(36, "worried", [[240, -20, 8]], 12)], extent=140, sfx=[fx("pop_soft", word=W(43, 3)), fx("pop_b", word=W(43, 4)), fx("bell_pop", word=W(43, 5))])
GS43 = [{"f": 0, "v": 1}, {"f": Wf(W(43, 0)), "v": 1}, {"f": Wf(W(43, 3), 6), "v": 0.55}, {"f": Wf(W(43, 4)), "v": 0.55}, {"f": Wf(W(43, 4), 6), "v": 0.25}, {"f": Wf(W(43, 5)), "v": 0.25}, {"f": Wf(W(43, 5), 6), "v": 0.05}]
S(43, 3, PIER, cam([238, 3.5, -21], [258, 14, 30], "push", 0.15, fov=50), [], [sky(238, 9), giant(scale=GS43), mist()], crowds=[deck(30, "worried", [[238, -21, 5]], 13)], extent=140)
S(43, 4, PIER, cam([272, 9, -6], [258, 6, 30], "push", 0.2, fov=50), [], [sky(272, 9), giant(scale=GS43), mist()], crowds=[deck(30, "worried", [], 14)], extent=80)
S(43, 5, PIER, cam([258, 2.4, 10], [258, 1.0, 30], "push", 0.3, fov=44), [], [sky(258, 9), giant(scale=GS43), mist()], extent=40)
BS6 = [U[0] - 1, U[1] - 1.8]
S(44, 0, UNDER, cam([BS6[0] + 0.6, GY + 1.3 - 0.6, BS6[1] + 4.5], [BS6[0] - 0.1, GY + 1.0 - 0.6, BS6[1] + 0.2], "hold", fov=58), [A("brax", BS6, 10, "hollowShock", [(W(44, 6), "dotSmile")], y=GY, look_=[0, 0.04])],
  [UP, fear("bean", BS6[0] - 0.45, GY + 0.45, BS6[1] + 0.58, 0.45, GIANT, yaw=10, glow=0.1)], extent=10, sfx=[fx("bell_pop", word=W(44, 3))])
S(45, 0, UNDER, cam([BS6[0] + 0.9, GY + 3.4, BS6[1] + 4.2], [BS6[0], GY + 3.2, BS6[1]], "push", 0.2, fov=48), [A("brax", BS6, 10, "dotSmile", y=GY, look_=[0, 0.04])],
  [UP, fear("bean", BS6[0] - 0.45, GY + 0.45, BS6[1] + 0.58, 0.45, GIANT, yaw=10, glow=0.1)], extent=10)

# ================================================================ 45-51: after
S(45, 3, PIER, cam([252.5, 6.8, -13.0], [244, 2.4, -20], "push", 0.15, fov=56),
  [A("mom", [241, -21.6], 70, "worried", y=0.6, look_=[0, 0.05]), A("coach", [242.6, -18.4], 110, "hollowShock", y=0.6), A("chief", [240, -18.6], 90, "worried", y=0.6)],
  [sky(252, 9), {"type": "crack", "pos": [246, 0.62, -20], "length": 8.4, "start": -30, "sag": -12}], crowds=[deck(24, "worried", [[245, -20, 5]], 28)], extent=24, sfx=[fx("transition")])
CF = [244.6, -18.6]
S(46, 0, PIER, cam(*near(CF, "coach", (1.4, -6.8), y=0.6), "push", 0.35), [A("coach", CF, ("cam", 0), "worried", [(W(46, 4), "eyesClosedTalk")], talk=[W(46, 4), W(46, 8)], y=0.6)],
  [sky(246, 9), fear("bean", CF[0] - 1.5, 0.6, CF[1] - 0.8, 2.8, "#3a7ad8", yaw=200, scale=pop_in(W(46, 6)))], extent=14, sfx=[fx("pop_b", word=W(46, 6))])
S(47, 0, PIER, cam(*near(CF, "coach", (2.2, -8.4), y=0.6), "push", 0.25), [A("coach", CF, ("cam", 0), "eyesClosedTalk", [(W(47, 3), "bigHappy")], y=0.6)],
  [sky(246, 9), fear("bean", CF[0] - 1.5, 0.6, CF[1] - 0.8, 2.8, "#3a7ad8", yaw=200, scale=[{"f": 0, "v": 1}, {"f": Wf(W(47, 3)), "v": 1}, {"f": Wf(W(47, 3), 10), "v": 0.22}])],
  extent=16, sfx=[fx("pop_c", word=W(47, 3))])
S(48, 0, KITCHEN, cam([-9.0, 5.8, 10.5], [-10, 3.0, 0.3], "push", 0.25, fov=56), [A("mom", KM, yaw_to(KM, KS) + 35, "eyesClosedTalk", [(W(48, 6), "laugh")], talk=[W(48, 2), W(48, 6)]), A("sam", KS, yaw_to(KS, KM) - 35, "bigHappy")],
  [fear("bean", KM[0] + 1.4, 0, KM[1] + 1.2, 0.32, BEANS[1], yaw=40), fear("bean", KS[0] + 1.0, 0, KS[1] - 0.4, 0.6, BEANS[3], yaw=-60), fear("bean", KS[0] + 1.8, 0, KS[1] + 0.3, 0.6, BEANS[5], yaw=-80)],
  sfx=[fx("transition")])
S(48, 7, STREET, cam([CAFE[0] + 2, 4.4, CAFE[1] + 11.5], [CAFE[0], 3.6, CAFE[1] + 1.5], "push", 0.2, fov=56),
  [A("townieA", CR, -40, "neutralTalk", [(W(48, 10), "laugh")], talk=[W(48, 7), W(48, 12)]), A("dunn", CL, 40, "dotSmile")],
  [fear("bean", CAFE[0] - 0.4, 2.68, CAFE[1] + 0.3, 0.3, BEANS[1], yaw=20), fear("goose", CAFE[0] + 3.2, 0, CAFE[1] + 2.8, 0.5, "#f4f4ee", yaw=60)], extent=18)
w49 = back([43, 10.5], [1, 0]); b49 = back([33.5, 10.5], [1, 0])
S(49, 0, STREET, cam([53, 3.2, 13.0], [41, 2.4, 9.5], "hold", fov=50, track=[0.23, 0]),
  [A("sam", w49, 90, "dotSmile", path=stroll(w49, [1, 0])), A("brax", b49, 90, "dotSmile", path=stroll(b49, [1, 0]))],
  trail(0, w49, 9, 90, lag0=7, step=5) + [dict(fear("bean", b49[0], 0, 10.5, 0.5, GIANT, yaw=90, walk=True), follow=1, lag=6), props(STREET_P)],
  crowds=[kids([SX - 80, -11.5, SX + 80, -7.5], 30, 180, walk=1.0, seed=7)], extent=30, sfx=[fx("transition")])
S(49, 8, STREETC, cam([66, 1.6, 8.6], [57, 1.8, 10.3], "hold", fov=50, track=[0.23, 0]), [A("brax", back([56, 10.5], [1, 0], 0.23, 20), 90, "dotSmile", [(W(49, 12), "happyArcs")], talk=[W(49, 8), W(49, 13)], path=stroll(back([56, 10.5], [1, 0], 0.23, 20), [1, 0], 0.23, 20))],
  [dict(fear("bean", back([56, 10.5], [1, 0], 0.23, 20)[0], 0, 10.5, 0.5, GIANT, yaw=90, walk=True), follow=0, lag=6)] + [dict(fear("bean", back([56, 10.5], [1, 0], 0.23, 20)[0] + 2.5, 0, 10.5, 0.62, BEANS[i % 8], yaw=90, walk=True), follow=0, lag=-18 + 5 * i) for i in range(3)], extent=16)
S(50, 0, STREET, cam([X, 4.6, -18], [X, 3.4, -32], "push", 0.25, fov=50),
  [A("cardKidA", [X - 3.5, -31], ("cam", 15), "bigHappy", clips=[("wave", W(50, 1))]), A("ashA", [X + 3.5, -31.5], ("cam", -15), "bigHappy", clips=[("wave", W(50, 2))]), A("cardKidB", [X, -33], ("cam", 0), "happyArcs")],
  [fear("spider", X - 4.8, 0, -31.6, 0.9, "#6a4a9a", yaw=20), fear("bean", X + 4.8, 0, -32, 0.62, BEANS[2], yaw=-20), props(LAWN_P)],
  crowds=[kids([X - 22, -47, X + 22, -41], 12, 0, "calm", seed=6, keep=LAWN_KEEP)], extent=30, sfx=[fx("transition")])
SE = [X + 1, -29]
S(51, 0, STREETC, cam(*near(SE, "sam", (0.8, 9.5)), "pull", 0.45), [A("sam", SE, ("cam", 0), "dotSmile", [(W(51, 3), "happyArcs")]), A("brax", [SE[0] + 3.4, SE[1] - 1.6], ("cam", -20), "dotSmile")],
  [fear("bean", SE[0] - 1.3 - (i % 4) * 0.8, 0, SE[1] + 0.4 - (i // 4) * 0.9, 0.62, BEANS[i % 8], yaw=40 - 8 * i) for i in range(8)]
  + [fear("bean", SE[0] + 2.6, 0, SE[1] - 0.6, 0.45, GIANT, yaw=-20), props(LAWN_P)], extent=16, sfx=[fx("bell_pop", word=W(51, 3))])

# ---- post: fill in walk ends and camera tracking now that shot lengths are known
cues = [FR(s["cue"]) for s in shots] + [round(json.load(open(os.path.join(HERE, "words.json")))["speech_end"] * 30) + 32]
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
    for v in s.get("vfx", []):   # scale keys given as {"u": 0, ...} were only markers
        for k in v.get("scale", []): k.pop("u", None)
# the hook camera drifts toward the sidewalk: tracking straight at z 19.5 drove it through the parked car at (71, 20.5)
shots[0]["camera"]["keys"][-1]["pos"][2] = 13.8
assert shots[0]["camera"]["keys"][-1]["pos"][0] > 70
# ---- every face alive
wc = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (wc[i] + wc[i + 1]) // 2
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and wc[i + 1] - wc[i] > 3:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
# ---- one transition sound per change of place, not per cut (21 whooshes read as noise)
place = lambda s: (s["set"], json.dumps(s.get("setParams")))
cpos = lambda s: s["camera"]["keys"][0]["pos"]
for i in range(1, len(shots)):
    same = place(shots[i]) == place(shots[i - 1]) and math.dist(cpos(shots[i]), cpos(shots[i - 1])) < 40
    if same and "sfx" in shots[i]:
        shots[i]["sfx"] = [x for x in shots[i]["sfx"] if x["type"] != "transition"]
        if not shots[i]["sfx"]: del shots[i]["sfx"]
assert all(wc[i] < wc[i + 1] for i in range(len(shots))), [(shots[i]["id"], wc[i], wc[i + 1]) for i in range(len(shots)) if wc[i] >= wc[i + 1]]

story = {"audio": "audio/say-it-small.wav", "names": ["Sam", "Brax", "Holt", "Mom", "Mr.", "Dunn", "Coach", "Reyes", "Duck", "Mother", "Lantern", "Festival"],
         "sfx": [], "endHoldFrames": 32, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
