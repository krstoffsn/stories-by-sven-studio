# "Grey Summer" (2026-12-08): story.json from script.txt + words.json + cast.json. The first video made with the
# Blender workflow: every character is a Blender GLB (blender/characters/grey_summer.py), the set is the approved
# Maple Corner GLB, looks DAY_CINE / NIGHT_CINE (+ a STORM override of DAY_CINE for the rain).
#   python3 projects/grey-summer/make_story.py  ->  story.json   (then: npx tsx scripts/build-video.ts projects/grey-summer)
# Places in Maple Corner: the corner shop front (x 10..32, wall z -6), the sidewalk (z -2..6), Jasper's modern house
# (door x -19.8, z -19.9), Vance's yellow house (door x -59, porch deck y 0.7), the park (x 64..96, z -34..-6).
import json, math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")

LINES = [l.split() for l in open(os.path.join(HERE, "script.txt")).read().splitlines() if l.strip()]
LS = [0]
for l in LINES: LS.append(LS[-1] + len(l))
NW = LS[-1]
def W(line, off=0): return LS[line - 1] + off
WJ = json.load(open(os.path.join(HERE, "words.json"))); WT = WJ["words"]
assert len(WT) == NW, (len(WT), NW)
FR = lambda w: round(WT[w]["t"] * 30)
def Wf(w, d=0): return {"__w": w, "d": d}   # a frame given by a word, resolved to the shot's local frame

# ---- looks: STORM = DAY_CINE under a heavy grey sky (the shallow merge needs whole sky / lights / post objects)
src = open(os.path.join(ROOT, "src/engine/looks/index.ts")).read()
DAY = json.loads(re.search(r'looks\.add\("DAY_CINE", (\{.*\})\);', src).group(1))
STORM = json.loads(json.dumps({k: DAY[k] for k in ("sky", "lights", "post", "fog")}))
STORM["sky"].update(top="#5a6578", horizon="#9aa2ae", haze="#a8adb6", cloudLight="#c4c8d0", cloudDark="#6a7080", cloudCover=0.92)
STORM["fog"] = {"color": "#9ea4ae", "density": 0.009}
STORM["lights"]["key"].update(color="#e6ecf6", intensity=1.5, radius=10); STORM["lights"]["fill"].update(color="#c8d4ee", intensity=1.1)
STORM["lights"]["rim"].update(color="#d8e2f2", intensity=1.4); STORM["lights"]["hemi"].update(sky="#c4cede", ground="#6a7060", intensity=1.1)
STORM["post"]["grade"].update(saturation=0.88, contrast=1.06, gain=[0.98, 1.0, 1.04]); STORM["post"]["exposure"] = 1.05
FLASH = json.loads(json.dumps(STORM)); FLASH["post"]["exposure"] = 1.7   # the thunder frame
PAST = {"post": json.loads(json.dumps(DAY["post"]))}                      # second grade: a warm, faded memory
PAST["post"]["grade"].update(saturation=0.75, contrast=0.95, lift=[0.06, 0.04, 0.0], gain=[1.08, 1.0, 0.86], vignette=0.45)
ENV = {"file": "models/environments/maple_corner.glb"}

def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "hollowShock": "blank", "blank": "worried", "deadpan": "blank", "angryFrown": "grittedAngry", "sly": "smug"}

def A(ch, pos, yaw, face="neutralTalk", faces=(), clips=(), talk=None, prop=None, y=None, look_=None, path=None, idle=None, text=None, run=False, wipe=None, shadow=None, blink=None):
    a = {"character": ch, "pos": list(pos), "yaw": yaw, "faces": [{"f": 0, "v": face}] + [({"word": w} if w >= 0 else {"f": -w}) | {"v": v} for w, v in faces]}
    cl = [{"clip": "runLeaning" if run else "walk", "at": -1000}] if path else []
    cl += [({"clip": c, "word": w} if w >= 0 else {"clip": c, "at": -w}) for c, w in clips]
    if cl: a["clips"] = cl
    if path: a["path"] = path
    if talk: a["talk"] = talk
    if prop: a["prop"] = prop
    if text: a["propText"] = text
    if y is not None: a["y"] = y
    if look_: a["look"] = look_
    if idle is not None: a["idle"] = idle
    if wipe: a["wipe"] = wipe
    if shadow is not None: a["contactShadow"] = shadow
    if blink is not None: a["blink"] = blink
    return a
HELD = lambda c: [(c, -0)]
def stroll(p0, d, speed=0.2, pre=60): return [{"f": -pre, "pos": list(p0)}, {"speed": speed, "dir": d, "pre": pre}]
def swap(ch_from, ch_to, pos, yaw, f0, f1, up=True, face="hollowShock", faces=(), **k):
    """a colour wipe on one spot: up=True -> ch_to rises from the shoes; up=False -> ch_to pours down from the head"""
    h0, h1 = (-0.3, 6.2) if up else (6.2, -0.3)
    return [A(ch_from, pos, yaw, face, faces, wipe={"f0": f0, "f1": f1, "keep": "above" if up else "below", "h0": h0, "h1": h1}, **k),
            A(ch_to, pos, yaw, face, faces, wipe={"f0": f0, "f1": f1, "keep": "below" if up else "above", "h0": h0, "h1": h1}, shadow=0, **k)]

def cam(p, t, move="push", amt=0.3, fov=46, lat=1.2, track=None):
    p, t = list(p), list(t)
    d = [t[i] - p[i] for i in range(3)]
    side = [d[2], 0, -d[0]]; n = math.hypot(side[0], side[2]) or 1; side = [side[0] / n, 0, side[2] / n]
    if move == "push": k = [{"u": 0, "pos": p, "target": t, "ease": "linear"}, {"u": 1, "pos": [p[i] + d[i] * amt + side[i] * lat for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "pull": k = [{"u": 0, "pos": [p[i] + d[i] * amt for i in range(3)], "target": t, "ease": "linear"}, {"u": 1, "pos": p, "target": t, "ease": "linear"}]
    elif move == "whip":
        t0 = [t[i] + side[i] * 9 for i in range(3)]
        k = [{"f": -6, "pos": p, "target": t0}, {"f": 0, "pos": p, "target": t, "ease": "easeOutCubic"}, {"u": 1, "pos": [p[i] + d[i] * 0.15 for i in range(3)], "target": t, "ease": "linear"}]
    elif move == "tilt": k = [{"u": 0, "pos": p, "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": [p[0], p[1] + amt * 0.5, p[2]], "target": [t[0], t[1] + amt, t[2]], "ease": "easeInOutSine"}]
    elif move == "crane": k = [{"u": 0, "pos": [p[0], p[1] + amt * 30, p[2]], "target": t, "ease": "easeInOutSine"}, {"u": 1, "pos": p, "target": t, "ease": "easeInOutSine"}]
    else: k = [{"u": 0, "pos": p, "target": t}, {"u": 1, "pos": [p[i] + d[i] * 0.08 for i in range(3)], "target": t}]
    c = {"fov": fov, "keys": k}
    if track: c["track"] = track
    return c
HEAD = {"vance": 4.1, "mom": 4.6, "jasper": 3.7, "theo": 3.7, "pia": 3.6}
def hh(ch): return next((v for k, v in HEAD.items() if ch.startswith(k)), 3.6)
def near(pos, ch, d=(0, 8), up=0.5, low=-0.3, y=0):
    h = hh(ch) + y; return [pos[0] + d[0], h + up, pos[1] + d[1]], [pos[0], h + low, pos[1]]
def props(items): return {"type": "props", "items": items}
def box(x, y, z, w, h, d, color, rotY=0, glow=None):
    it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY, "rotX": 0, "rotZ": 0}
    if glow: it["glow"] = glow
    return it
def cyl(x, y, z, r, h, color): return {"shape": "cyl", "pos": [x, y, z], "size": [r, h], "color": color}
def sign(pos, lines, size=(4, 2), yaw=0, **k): return {"type": "sign", "pos": list(pos), "lines": list(lines), "size": list(size), "yaw": yaw, **k}
def kids(area, n, facing, mood="calm", walk=0.0, seed=1, keep=(), cheer=None):
    d = {"palette": "modern", "count": n, "area": area, "facing": facing, "mood": mood, "walk": walk, "bothWays": True, "walkDir": 90, "seed": seed, "keepOut": [list(k) for k in keep]}
    if cheer is not None: d["cheer"] = cheer
    return d
def fx(t, word=None, at=None, **k):
    d = {"type": t}
    if word is not None: d["word"] = word
    else: d["at"] = at or 0
    d.update(k); return d
def rain(c, n=3600, op=0.55): return {"type": "rain", "centre": list(c), "count": n, "opacity": op}

# ---- places
SHOP = [16, 0.5]                       # in front of the corner shop window
DOOR = [21, -3.0]                      # the shop's glass door (x 21, z -5.9)
HOME = [-19.8, -17.2]                  # Jasper's front door (under the canopy, porch light at x -17.6)
VH = [-59, -16.4]; VY = 0.7            # Vance's front door, on the porch deck
CT = [82.0, -9.2]                      # the staring contest, on the grass between the sand pit and the hedge
JC, VC = [CT[0] - 0.95, CT[1]], [CT[0] + 0.95, CT[1]]
GREYS = ["miraGrey", "theoGrey", "adaGrey", "samGrey", "kid1Grey", "kid2Grey", "kid3Grey", "kid4Grey"]
def ring_crowd(mood="calm", seed=3, n=44, cheer=None, keep=()):
    return kids([70, -27, 94, -13.5], n, 0, mood, 0, seed, [[CT[0], CT[1], 3.5]] + [list(k) for k in keep], cheer)
def greys_at(cx, cz, face="deadpan", yaw=0, n=8, sp=2.1, faces=()):
    """three staggered columns (fits a portrait frame from about 12 studs away)"""
    out = []
    for i, ch in enumerate(GREYS[:n]):
        r, c = divmod(i, 3)
        out.append(A(ch, [cx + (c - 1) * sp + (sp / 2 if r % 2 else 0), cz - r * 2.2], yaw, face, faces))
    return out
CANS = [box(26.2 + 0.9 * i, 2.5, -4.4, 0.9, 0.1, 0.9, "#ebe6da") for i in range(7)] + \
       [cyl(26.2 + 0.9 * i, 2.9, -4.4, 0.36, 0.7, c) for i, c in enumerate(["#e0503c", "#f2c14e", "#4a8ad8", "#5ab05a", "#9a6ad0"])] + \
       [box(26.2 + 0.9 * i, 2.57, -4.4, 0.7, 0.02, 0.7, "#c9c0b0") for i in (5, 6)]   # two empty peach slots
ART = sign([28.9, 4.6, -4.3], ["ART ROOM", "PEACH: SOLD OUT"], (4.4, 1.6), bg="#f8f6ee", ink="#c0392b", border="#e0503c")
TALLY = sign([28.9, 4.6, -4.3], ["OUT OF PEACH", "| | |  this month"], (3.6, 1.4), bg="#f8f6ee", ink="#2a3a8a", border="#e0503c")
RULE = sign([73.0, 5.2, -6.6], ["GREY ON LAST DAY", "= GREY ALL SUMMER"], (4.2, 1.6), bg="#f8f6ee", ink="#3a3a44", border="#8a8c94", post=4.0)
CONTEST = sign([CT[0], 7.6, -18.0], ["STARING CONTEST", "FINAL"], (5.6, 2.0), bg="#2f5a8a", ink="#f8f6ee", border="#f2c14e", post=5.4)
BEE = sign([CT[0], 7.6, -18.0], ["SPELLING BEE", "2nd GRADE FINAL"], (5.6, 2.0), bg="#f2c14e", ink="#2a3a8a", border="#f8f6ee", post=5.4)
PACK = lambda x, y, z: [box(x, y, z, 2.6, 2.2, 1.4, "#7b4fc9"), box(x, y - 0.3, z + 0.75, 1.8, 1.0, 0.2, "#f2c14e"), box(x, y + 1.2, z, 1.2, 0.3, 0.3, "#5a3a9a")]
BOARD = lambda x, z: [box(x, 2.3, z, 2.4, 0.12, 2.4, "#f2ead8")] + [box(x - 0.9 + 0.6 * i, 2.38, z - 0.9 + 0.6 * j, 0.6, 0.04, 0.6, "#c0392b") for i in range(4) for j in range(4) if (i + j) % 2] + \
                      [cyl(x - 0.9 + 0.6 * i, 2.45, z - 0.9 + 0.6 * j, 0.22, 0.1, "#3a3a44" if j < 2 else "#f8f6ee") for i in range(4) for j in (0, 3) if (i + j) % 2]
BENCH = [box(9.2, 1.6, -0.2, 5.0, 0.3, 1.6, "#a0703a"), box(7.4, 0.8, -0.2, 0.3, 1.6, 1.4, "#6a6a70"), box(11.0, 0.8, -0.2, 0.3, 1.6, 1.4, "#6a6a70")]

shots = []
def resolve(o, cue):
    if isinstance(o, dict):
        if "__w" in o: return FR(o["__w"]) - FR(cue) + o["d"]
        return {k: resolve(v, cue) for k, v in o.items()}
    if isinstance(o, list): return [resolve(v, cue) for v in o]
    return o
def S(line, off, camera, actors=(), vfx=(), sfx=(), look="DAY_CINE", lo=None, extent=None, crowds=(), shake=None):
    k0 = camera["keys"][0] if camera["keys"][0].get("f") != -6 else camera["keys"][1]
    p, t = k0["pos"], k0["target"]
    for a in actors:
        if isinstance(a["yaw"], tuple): a["yaw"] = round(yaw_to(a["pos"], [p[0], p[2]]) + a["yaw"][1], 1)
    cue = W(line, off)
    s = {"id": f"{len(shots) + 1:03d}_L{line}", "cue": cue, "set": "model", "setParams": ENV, "look": look, "actors": [resolve(dict(a), cue) for a in actors],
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
NIGHT, STORMY = "NIGHT_CINE", dict(look="DAY_CINE", lo=STORM)
CJ = lambda d=(0.6, 6.0), **k: cam(*near(SHOP, "jasper", d), "push", 0.3, lat=0, **k)

# ================================================================ 1-2: the rule, shown on the first word; Jasper is grey
S(1, 0, cam([17.4, 4.4, 10.4], [16, 2.8, 0.5], "push", 0.3, fov=44, lat=0.4),
  swap("theo", "theoGrey", SHOP, ("cam", 0), Wf(W(1, 2)), Wf(W(1, 9)), face="hollowShock", faces=[(W(1, 10), "sadClosed")]),
  sfx=[fx("whoosh_short", word=W(1, 2), gain=-4), fx("pop_soft", word=W(1, 9), gain=-6)], extent=16)
S(1, 10, cam([36, 6.5, 3.0], [14, 3.0, 1.0], "push", 0.2, fov=48, lat=0),
  [A("jasperGrey", [24, 1.8], 90, "deadpan", path=stroll([24, 1.8], [1, 0], 0.16)), A("kid1Grey", [18, -0.8], 90, "deadpan", path=stroll([18, -0.8], [1, 0], 0.15))],
  crowds=[kids([2, -2.6, 30, 5.0], 16, 90, "calm", 0.7, 4, keep=[[24, 1.8, 3], [18, -0.8, 3], [30, 5, 1.5]])], extent=40, sfx=[fx("transition")])
S(2, 0, CJ(), [A("jasperGrey", SHOP, ("cam", 0), "deadpan", talk=[W(2, 0), W(2, 4)], look_=[0.02, 0])], extent=12)

# ================================================================ 3-4: Vance has never lost; smells like the art room
S(3, 0, cam([CT[0] + 2.2, 2.2, CT[1] + 7.5], [CT[0] + 1.5, 4.4, CT[1]], "push", 0.25, fov=44, lat=0.5),
  [A("vance", [CT[0] + 1.5, CT[1]], ("cam", 0), "smug", [(W(3, 4), "laugh")], clips=[("castUpBoth", W(3, 2))])],
  crowds=[ring_crowd("cheer", 6, cheer=0.6)], extent=20, sfx=[fx("transition"), fx("crowd_cheer", word=W(3, 3), gain=-14, dur=1.4)])
S(3, 6, cam([62, 4.2, -4], [72, 2.8, -12], "push", 0.2, fov=46),
  [A("vance", [64, -16], 120, "laugh", path=[{"f": 0, "pos": [64, -16]}, {"u": 1, "pos": [76, -9]}], run=True),
   A("kid2Grey", [70, -10], 110, "worried", path=[{"f": 0, "pos": [70, -10]}, {"u": 1, "pos": [78, -6.5]}], run=True)], extent=24, sfx=[fx("whoosh_quick", word=W(3, 6))])
S(3, 8, cam([12.4, 4.6, 1.8], [7.6, 3.3, -0.6], "push", 0.25, fov=42, lat=0),
  [A("vance", [7.6, -0.6], 90, "smug", [(W(3, 9), "laugh")]), A("kid3Grey", [10.8, -0.6], -90, "deadpan")], [props(BENCH + BOARD(9.2, -0.2))], extent=10, sfx=[fx("pop_c", word=W(3, 9))])
S(3, 10, cam([21.6, 4.4, 1.8], [17.6, 3.5, -0.1], "push", 0.3, fov=42, lat=0),
  [A("vance", [17.6, 0.0], 90, "smug", [(W(3, 13), "laugh")], clips=[("pushBoth", W(3, 12))]), A("kid4Grey", [19.6, 0.0], -90, "nervous", [(W(3, 13), "sadClosed")], clips=[("pushBoth", W(3, 12))])],
  extent=10, sfx=[fx("click", word=W(3, 12)), fx("click", word=W(3, 13)), fx("pop", word=W(3, 14), gain=-4)])
S(4, 0, cam([CT[0] + 0.2, 4.6, CT[1] + 8.6], [CT[0] + 0.2, 3.7, CT[1]], "push", 0.3, fov=42, lat=0),
  [A("vance", [CT[0] + 1.2, CT[1]], -15, "smug"), A("kid1Grey", [CT[0] - 0.9, CT[1] + 0.4], 60, "disgust", look_=[0.04, 0])], crowds=[ring_crowd("calm", 7, n=30)], extent=12)
S(4, 9, cam(*near([CT[0] - 1.3, CT[1] + 0.4], "kid", (0.2, 5.2)), "push", 0.3, lat=0), [A("kid1Grey", [CT[0] - 1.3, CT[1] + 0.4], ("cam", 0), "blank", clips=[("shrugOut", W(4, 9))])],
  extent=10, sfx=[fx("pop_soft", word=W(4, 10))])

# ================================================================ 5: what being grey is like
S(5, 0, cam([-22.6, 4.4, 9.5], [-24.2, 3.2, 1.5], "static", fov=46, track=(0.121, 0)),
  [A("jasperGrey", [-31.5, 1.5], 90, "deadpan", path=stroll([-31.5, 1.5], [1, 0], 0.12), look_=[0.03, 0])], crowds=[kids([-40, -2.6, -12, 0], 6, 90, "calm", 0.8, 5, keep=[[-25, 1.5, 3], [-30, 5, 1.5]])],
  extent=20, sfx=[fx("transition")])
S(5, 6, CJ((0.4, 5.6)), [A("jasperGrey", SHOP, ("cam", 0), "deadpan", [(W(5, 8), "disgust")], prop="pizza", clips=[("handUpQuick", W(5, 6))])], extent=10, sfx=[fx("chewing", word=W(5, 7), gain=-8)])
S(5, 10, cam([12.6, 3.4, 8.0], [14.4, 2.2, 0.8], "push", 0.25, fov=42, lat=0.4),
  [A("jasperGrey", SHOP, -60, "worried", look_=[-0.03, 0.02])], [{"type": "dog", "pos": [13.2, 0, 1.6], "yaw": 60, "stopAt": Wf(W(5, 12), -4)}], extent=10)
S(5, 14, cam([31, 4.6, 2.6], [17, 3.4, 1.4], "push", 0.2, fov=44, lat=0),
  [A("jasperGrey", [16.4, -0.2], 60, "dotSmile", [(W(5, 18), "sadClosed")], clips=[("wave", W(5, 15))], look_=[0.03, 0]),
   A("mom", [13, 2.4], 90, "neutralTalk", prop="groceryBag", path=[{"f": 0, "pos": [13, 2.4]}, {"u": 1, "pos": [24, 2.6]}])], extent=16, sfx=[fx("pop_soft", word=W(5, 17))])

# ================================================================ 6: the loophole, closed
S(6, 0, cam([CT[0] + 3.6, 4.6, CT[1] + 2.0], [CT[0] - 1.7, 3.0, CT[1]], "push", 0.25, fov=42, lat=0),
  [A("kid2Grey", [CT[0] - 1.7, CT[1]], 90, "sly", clips=[("reachForward", W(6, 4))]), A("theo", [CT[0] + 1.7, CT[1]], -90, "deadpan", look_=[0, 0.04])],
  [props(BOARD(CT[0], CT[1]) + [box(CT[0], 1.1, CT[1], 2.6, 2.2, 2.6, "#a0703a")])], crowds=[ring_crowd("calm", 8, n=26)], extent=12, sfx=[fx("transition")])
S(6, 8, cam(*near([CT[0] - 1.9, CT[1]], "kid", (1.2, 5.0)), "push", 0.3, lat=0),
  [A("kid2Grey", [CT[0] - 1.9, CT[1]], ("cam", 0), "bigHappy", [(W(6, 12), "sadClosed")], clips=[("armsUp", W(6, 8))])], extent=10, sfx=[fx("pop_c", word=W(6, 8)), fx("bell_pop", word=W(6, 12), gain=-6)])
S(6, 13, cam(*near([CT[0] - 1.9, CT[1]], "kid", (0.2, 4.4)), "push", 0.35, lat=0), [A("kid2Grey", [CT[0] - 1.9, CT[1]], ("cam", 0), "deadpan", idle=False)], extent=8)

# ================================================================ 7: Mom has never been grey (game night on the porch)
S(7, 0, cam([HOME[0] + 2.4, 5.0, HOME[1] + 9.5], [HOME[0], 4.2, HOME[1]], "push", 0.3, fov=42), [A("mom", HOME, ("cam", 0), "bigHappy", [(W(7, 4), "smug")], talk=[W(7, 0), W(7, 5)])],
  look=NIGHT, extent=14, sfx=[fx("transition"), fx("crickets", at=0, gain=-16, dur=4)])
S(7, 6, cam(*near(HOME, "mom", (0.8, 7.4), up=0.2, low=-0.9), "push", 0.3, lat=0), [A("mom", HOME, ("cam", 0), "smug", [(W(7, 13), "happyArcs")], prop="card", text="ACE|of|HEARTS")],
  look=NIGHT, extent=10, sfx=[fx("pop_c", word=W(7, 12))])
S(7, 15, cam(*near(HOME, "mom", (-1.2, 6.8), up=0.2, low=-0.9), "push", 0.35, lat=0), [A("mom", HOME, ("cam", 0), "sly", [(W(7, 21), "smug")], prop="card", text="ACE|of|HEARTS", look_=[0.04, 0])],
  look=NIGHT, extent=10, sfx=[fx("pop_soft", word=W(7, 21))])

# ================================================================ 8-10: the race; he trips me; Fwip
RACE = lambda x0, x1, z: [{"f": 0, "pos": [x0, z]}, {"u": 1, "pos": [x1, z]}]
S(8, 0, cam([3, 4.0, 2.4], [-14, 3.0, 0.6], "push", 0.15, fov=44, lat=0),
  [A("jasper", [-26, 1.6], 90, "bigHappy", path=RACE(-26, -5, 1.6), run=True), A("vance", [-24.5, -0.4], 90, "smug", path=RACE(-24.5, -3.5, -0.4), run=True)],
  extent=40, sfx=[fx("transition"), fx("whoosh_air", word=W(8, 3))])
S(8, 9, cam([5.0, 2.2, 0.8], [-1.5, 2.2, -0.2], "push", 0.25, fov=46, lat=0),
  [A("vance", [-1.5, -0.4], 70, "sly", [(W(8, 13), "laugh")], clips=[("reachForward", W(8, 12))], look_=[0.04, 0.03]),
   A("jasper", [-9, 1.6], 90, "bigHappy", path=[{"f": 0, "pos": [-9, 1.6]}, {"u": 1, "pos": [-2.4, 1.6]}], run=True)], extent=12)
S(9, 0, cam([1.6, 3.2, 11.0], [-0.4, 1.2, 1.6], "push", 0.25, fov=46, lat=0.3),
  [A("jasper", [-0.4, 1.6], ("cam", -20), "hollowShock", clips=HELD("hugKnees"), y=-1.15), A("vance", [6.5, -0.6], 90, "laugh", path=[{"f": 0, "pos": [3.5, -0.6]}, {"u": 1, "pos": [9, -0.6]}], run=True)],
  extent=12, shake=SHAKE(9, 0, 1.8, 10), sfx=[fx("pop_b", word=W(9, 1), gain=-2)])
S(9, 4, cam([0.4, 2.2, 9.8], [-0.4, 0.9, 1.6], "tilt", 1.2, fov=40, lat=0),
  swap("jasper", "jasperGrey", [-0.4, 1.6], ("cam", 0), Wf(W(9, 4)), Wf(W(9, 15), 6), face="hollowShock", faces=[(W(9, 9), "worried")], clips=HELD("hugKnees"), y=-1.15),
  extent=8, sfx=[fx("whoosh_short", word=W(9, 4), gain=-2), fx("riser_fear", word=W(9, 5), gain=-14)])
S(10, 0, cam([20.8, 4.6, 9.0], [20.5, 3.8, -1.6], "push", 0.25, fov=42, lat=0),
  [A("vance", [20.5, -1.6], ("cam", 0), "laugh", clips=[("armsUp", W(10, 0))])], extent=12, sfx=[fx("transition")])
S(10, 2, cam([0.6, 3.8, 2.2], [12, 3.2, 1.2], "push", 0.2, fov=46, lat=0),
  [A("theo", [7.4, 2.4], ("cam", 0), "hollowShock"), A("kid4Grey", [9.6, 0.4], ("cam", 0), "hollowShock"), A("pia", [12.2, 2.0], ("cam", 0), "angryFrown")],
  crowds=[kids([10, -2.8, 24, 4.4], 9, -90, "stunned", 0, 9, keep=[[7.4, 2.4, 2], [9.6, 0.4, 2], [12.2, 2.0, 2], [20.5, -1.6, 2.5]])], extent=18, sfx=[fx("crowd_gasp", word=W(10, 2), gain=-12)])
S(10, 5, cam(*near([20.5, -1.6], "vance", (0.4, 5.4)), "push", 0.3, lat=0), [A("vance", [20.5, -1.6], ("cam", 0), "smug", clips=HELD("armsUp"))], extent=10)
S(10, 9, cam(*near([-0.4, 1.6], "jasper", (0.8, 7.4), up=-1.2, low=-2.2)), [A("jasperGrey", [-0.4, 1.6], ("cam", 0), "deadpan", clips=HELD("hugKnees"), y=-1.15)], extent=10)

# ================================================================ 11: Grey Jay; the backpack rule; nine of us
S(11, 0, cam([19.0, 4.4, 9.5], [18.2, 3.6, -0.6], "push", 0.25, fov=42, lat=0.4),
  [A("vance", [19.6, -1.0], -30, "laugh", talk=[W(11, 2), W(11, 4)], clips=[("pointUp", W(11, 2))]), A("jasperGrey", [16.6, 0.4], 40, "sadClosed")], extent=12)
S(11, 6, cam(*near([19.6, -1.0], "vance", (-0.6, 5.6)), "push", 0.3, lat=0), [A("vance", [19.6, -1.0], ("cam", 0), "smug", [(W(11, 10), "sly")], talk=[W(11, 6), W(11, 10)])], extent=10)
S(11, 11, cam([17.2, 4.0, 8.6], [16.8, 4.2, 0.6], "push", 0.25, fov=42, lat=0),
  [A("jasperGrey", [16.8, 0.6], ("cam", 0), "worried", [(W(11, 16), "nervous")], clips=[("holdUp", W(11, 13))])], [props(PACK(16.8, 6.1, 0.9))], extent=10, sfx=[fx("pop_b", word=W(11, 16), gain=-6)])
GZ = [(4 - 2.4 * r, z) for r in range(3) for z in (2.0, 0.2, -1.6)]   # three rows of three, walking toward the camera
S(11, 19, {"fov": 46, "keys": [{"u": 0, "pos": [24, 4.8, 0.6], "target": [4, 3.4, 0.2], "ease": "linear"}, {"u": 1, "pos": [30, 4.8, 0.6], "target": [13, 3.4, 0.2], "ease": "linear"}]},
  [A(ch, [x, z], 90, "deadpan", clips=[("armsUp", -0)], path=[{"f": 0, "pos": [x, z]}, {"u": 1, "pos": [x + 10, z]}]) for ch, (x, z) in zip(["jasperGrey"] + GREYS, GZ)] +
  [A("vance", [8.0, 2.8], 90, "smug", path=[{"f": 0, "pos": [8.0, 2.8]}, {"u": 1, "pos": [18.0, 2.8]}])],
  [dict(props([box(1.6, 6.3, 0.2, 1.4, 2.2, 2.6, "#7b4fc9"), box(2.35, 6.0, 0.2, 0.2, 1.0, 1.8, "#f2c14e"), box(1.6, 7.5, 0.2, 0.3, 0.3, 1.2, "#5a3a9a"),
               box(1.6, 5.1, 0.2, 5.4, 0.3, 0.6, "#5a3a9a")]), follow=4)], extent=30, sfx=[fx("transition")])

# ================================================================ 12: Pia, the last colourful kid
S(12, 0, cam([CT[0], 4.6, CT[1] + 9.5], [CT[0], 3.4, CT[1] - 1.5], "push", 0.25, fov=44, lat=0),
  [A("pia", [CT[0], CT[1] - 1.5], ("cam", 0), "dotSmile", [(W(12, 6), "happyArcs")])] + greys_at(CT[0], CT[1] - 4.2, "deadpan", n=8),
  extent=16, sfx=[fx("transition"), fx("bell_pop", word=W(12, 3), gain=-8)])
S(12, 9, cam(*near([CT[0] + 3, CT[1] + 1], "vance", (-0.8, 5.4)), "push", 0.3, lat=0),
  [A("vance", [CT[0] + 3, CT[1] + 1], ("cam", 0), "angryFrown", [(W(12, 12), "grittedAngry")], look_=[-0.05, 0])], extent=10)
S(12, 14, cam(*near([CT[0], CT[1] - 1.5], "pia", (0.4, 5.0)), "push", 0.3, lat=0), [A("pia", [CT[0], CT[1] - 1.5], ("cam", 0), "deadpan", clips=[("shrugOut", W(12, 15))])], extent=10)

# ================================================================ 13-14: Wednesday rain; Vance hides; out of peach
S(13, 0, cam([-6, 7.5, 24], [6, 3.0, 0], "push", 0.2, fov=52), [], [rain([4, 13, 8], 4200)], crowds=[kids([-20, -2.6, 30, 0], 5, 90, "worried", 1.0, 11)], extent=40,
  sfx=[fx("transition"), fx("rain_heavy", at=0, gain=-10, dur=6), fx("thunder", word=W(13, 3), gain=-12)], **STORMY)
S(13, 4, cam([13.4, 4.4, 9.4], [14.6, 3.4, 0.4], "push", 0.25, fov=44, lat=0.4),
  [A("jasperGrey", [13.6, 0.6], 30, "deadpan", look_=[0.04, 0]), A("pia", [15.8, 0.2], -20, "worried", look_=[-0.04, 0])], [rain([14.5, 10, 4], 2600)], extent=12, **STORMY)
S(13, 9, cam([-58.2, 4.6, -6.0], [-59, 4.2, -16.4], "push", 0.25, fov=40, lat=0),
  [A("vance", VH, ("cam", 0), "nervous", [(W(13, 13), "worried")], y=VY, look_=[0, -0.03])], [rain([-59, 10, -9], 2600)], extent=12, **STORMY)
S(14, 0, cam([28.9, 4.0, 8.2], [28.9, 3.7, -4.4], "push", 0.25, fov=40, lat=0), [], [props(CANS), ART], extent=8, sfx=[fx("transition"), fx("pop_c", word=W(14, 7))])
S(14, 10, cam([28.9, 4.7, 6.0], [28.9, 4.6, -4.3], "push", 0.25, fov=40, lat=0), [], [TALLY], extent=6, sfx=[fx("click", word=W(14, 10)), fx("click", word=W(14, 11)), fx("click", word=W(14, 12))])

# ================================================================ 15-17: the bad news; the staring contest; I signed up
S(15, 0, cam([CT[0] - 3.5, 4.6, CT[1] + 11.5], [CT[0] - 3.5, 3.2, CT[1] - 1.5], "push", 0.25, fov=46, lat=0),
  greys_at(CT[0] - 4, CT[1], "hollowShock", n=8, faces=[(W(15, 4), "worried")]), extent=16, sfx=[fx("transition"), fx("riser_fear", word=W(15, 2), gain=-16)])
S(15, 5, cam([73.0, 3.8, 5.0], [73.0, 4.4, -6.6], "push", 0.25, fov=44, lat=0),
  [A("jasperGrey", [73.0, -4.6], 180, "worried", [(W(15, 15), "nervous")])], [RULE], extent=10)
S(16, 0, cam([CT[0], 8.5, 8], [CT[0], 3.2, -14], "crane", 0.12, fov=50), [], [CONTEST], crowds=[ring_crowd("cheer", 12, cheer=0.4, n=60)], extent=40,
  sfx=[fx("transition"), fx("crowd_cheer", word=W(16, 2), gain=-16, dur=2)])
S(16, 5, cam([CT[0], 5.8, -4.0], [CT[0], 6.8, -18.0], "push", 0.25, fov=42, lat=0), [], [CONTEST], crowds=[ring_crowd("cheer", 12, cheer=0.4, n=60)], extent=20,
  sfx=[fx("pop_c", word=W(16, 12))])
S(17, 0, cam(*near([75.5, -7.6], "jasper", (0.6, 5.6)), "push", 0.3, lat=0),
  [A("jasperGrey", [75.5, -7.6], ("cam", 0), "angryFrown", prop="clipboard", clips=[("handUpQuick", W(17, 2))])], extent=10, sfx=[fx("transition")])
S(17, 5, cam([76.8, 4.4, -0.6], [76.6, 3.6, -7.6], "push", 0.25, fov=42, lat=0),
  [A("pia", [77.8, -7.4], -40, "worried", talk=[W(17, 5), W(17, 9)], clips=[("shrugOut", W(17, 7))]), A("jasperGrey", [75.5, -7.6], 40, "nervous", [(W(17, 11), "worried")])], extent=10)

# ================================================================ 18-20: the contest
TWO = lambda a=0.15: cam([CT[0], 4.1, CT[1] + 11.0], [CT[0], 3.6, CT[1]], "push", a, fov=40, lat=0)
STARE = lambda jf="nervous", jfs=(), vf="hollowShock", vfs=(), **k: [A("jasperGrey", JC, 90, jf, jfs, blink=False, idle=False, **k), A("vance", VC, -90, vf, vfs, blink=False, idle=False)]
S(18, 0, TWO(), STARE(), crowds=[ring_crowd("stunned", 14, n=50)], extent=12, sfx=[fx("transition"), fx("clock_tick", at=0, gain=-14, dur=3)], **STORMY)
S(18, 7, cam([VC[0] - 3.6, 4.3, VC[1] + 2.6], [VC[0], 4.0, VC[1]], "push", 0.4, fov=36, lat=0), STARE(), crowds=[ring_crowd("stunned", 14, n=50)], extent=8, **STORMY)
S(19, 0, TWO(0.3), STARE("worried"), crowds=[ring_crowd("stunned", 14, n=50)], extent=12, sfx=[fx("clock_tick", at=0, gain=-12, dur=3)], **STORMY)
S(19, 4, cam([JC[0] + 3.6, 4.0, JC[1] + 2.6], [JC[0], 3.6, JC[1]], "push", 0.4, fov=36, lat=0), STARE("nervous", [(W(19, 9), "sadClosed")]), extent=8,
  sfx=[fx("drip", word=W(19, 10), gain=-8)], **STORMY)
S(20, 0, cam([JC[0] - 1.8, 4.5, JC[1] + 1.7], [VC[0] - 0.35, 3.9, VC[1]], "push", 0.3, fov=40, lat=0),
  [A("jasperGrey", JC, 90, "nervous", blink=False, idle=False), A("vance", [VC[0] - 0.25, VC[1]], -90, "sly", [(W(20, 4), "whisper")], talk=[W(20, 4), W(20, 8)], blink=False)], extent=8, **STORMY)

# ================================================================ 21-24: thunder; his face runs; grey underneath
S(21, 0, cam([CT[0], 9, 6], [CT[0], 7, -20], "push", 0.15, fov=54), [], [rain([CT[0], 13, -8], 900, 0.4)], crowds=[ring_crowd("worried", 14, n=60)], extent=40,
  sfx=[fx("thunder", word=W(21, 1), gain=-4)], shake=SHAKE(21, 1, 1.4, 12), look="DAY_CINE", lo=FLASH)
S(21, 2, cam(*near(VC, "vance", (-2.6, 3.8), up=0.4, low=0.2)), STARE("nervous", vf="hollowShock"), [props([box(VC[0], 9.0, VC[1], 0.18, 0.4, 0.18, "#cfe6ff")]), rain([CT[0], 10, CT[1] + 2], 700, 0.35)],
  extent=8, sfx=[fx("drip", word=W(21, 6), gain=-2)], **STORMY)
S(22, 0, cam(*near(VC, "vance", (-2.4, 3.6), up=0.3, low=-0.4)),
  [A("jasperGrey", JC, 90, "nervous", blink=False, idle=False)] + swap("vance", "vanceGrey", VC, -90, Wf(W(22, 2)), Wf(W(23, 5), 4), up=False, face="hollowShock", faces=[(W(23, 0), "worried")], blink=False, idle=False),
  [rain([CT[0], 10, CT[1] + 2], 2400, 0.5)], extent=8, sfx=[fx("rain_heavy", word=W(22, 0), gain=-12, dur=8), fx("riser_fear", word=W(22, 3), gain=-12)], **STORMY)
S(23, 6, cam([CT[0], 4.1, CT[1] + 11.0], [CT[0], 3.6, CT[1]], "push", 0.2, fov=40, lat=0),
  [A("jasperGrey", JC, 90, "nervous", blink=False, idle=False), A("vanceGrey", VC, -90, "worried", [(W(23, 8), "hollowShock")], blink=False)],
  [rain([CT[0], 10, CT[1] + 3], 3000)], crowds=[ring_crowd("stunned", 14, n=50)], extent=12, sfx=[fx("crowd_gasp", word=W(23, 7), gain=-10)], **STORMY)
S(23, 10, cam([CT[0] + 2, 5.0, CT[1] + 10], [CT[0] + 0.5, 3.6, CT[1] - 2], "push", 0.2, fov=46),
  [A("vanceGrey", VC, ("cam", 0), "hollowShock")] + greys_at(CT[0] - 1.0, CT[1] - 3.2, "hollowShock", n=8), [rain([CT[0], 10, CT[1] + 3], 3000)], extent=16, **STORMY)
S(24, 0, cam(*near([CT[0] - 4.4, CT[1] + 1.6], "pia", (0.6, 5.0)), "push", 0.35, lat=0),
  [A("pia", [CT[0] - 4.4, CT[1] + 1.6], ("cam", 0), "hollowShock", [(W(24, 2), "neutralTalk")], talk=[W(24, 2), W(24, 3)])], [rain([CT[0] - 4, 9, CT[1] + 5], 2000)], extent=10, **STORMY)

# ================================================================ 25: second grade, the spelling bee (a faded memory)
S(25, 0, cam([CT[0], 5.4, CT[1] + 8.0], [CT[0], 5.2, -17.0], "push", 0.2, fov=46, lat=0), [A("pia", [CT[0] - 1.5, -15.5], ("cam", 0), "bigHappy", clips=[("armsUp", W(25, 3))]), A("vance", [CT[0] + 1.5, -15.5], ("cam", 0), "nervous")],
  [BEE], crowds=[kids([68, -12, 96, -7], 24, 180, "cheer", 0, 21, [[CT[0], -9.5, 3.2]], cheer=0.5)], lo=PAST, extent=20, sfx=[fx("transition"), fx("crowd_cheer", word=W(25, 4), gain=-16, dur=1.6)])
S(25, 5, cam(*near([CT[0] + 1.5, -15.5], "vance", (0.4, 5.2)), "push", 0.3, lat=0),
  swap("vance", "vanceGrey", [CT[0] + 1.5, -15.5], ("cam", 0), Wf(W(25, 7)), Wf(W(25, 10), 6), face="hollowShock", faces=[(W(25, 9), "sadClosed")]),
  [BEE], lo=PAST, extent=10, sfx=[fx("whoosh_short", word=W(25, 7), gain=-4)])
S(25, 11, cam([-58.6, 3.8, -6.0], [-59, 3.2, -16.0], "push", 0.25, fov=42, lat=0),
  [A("vance", VH, ("cam", 0), "sly", [(W(25, 16), "smug")], y=VY, clips=[("handUpQuick", W(25, 13))])],
  [props([cyl(-60.4 + 0.8 * i, 1.05, -15.0, 0.34, 0.7, c) for i, c in enumerate(["#f5d2b0", "#f5d2b0", "#7b4fc9", "#f2c14e"])])], look=NIGHT, extent=12, sfx=[fx("transition")])
S(25, 18, cam(*near(VC, "vance", (-2.2, 4.6))), [A("vanceGrey", VC, -60, "sadClosed")], [rain([CT[0], 10, CT[1] + 2], 2400, 0.5)], extent=8, sfx=[fx("transition")], **STORMY)

# ================================================================ 26-29: he blinks; I don't; colour back, socks first; drop the backpack
S(26, 0, cam(*near(VC, "vance", (-2.6, 4.0))), [A("jasperGrey", JC, 90, "nervous", blink=False, idle=False), A("vanceGrey", VC, -90, "worried", [(W(26, 8), "sadClosed")], clips=[("handUpQuick", W(26, 3))], blink=False)],
  [rain([CT[0], 10, CT[1] + 2], 2400, 0.5)], extent=8, sfx=[fx("pop_c", word=W(26, 8))], **STORMY)
S(27, 0, cam(*near(JC, "jasper", (3.2, 2.9))), [A("jasperGrey", JC, 90, "angryFrown", blink=False, idle=False, look_=[0.03, 0])], [rain([CT[0], 10, CT[1] + 2], 2400, 0.5)], extent=8, **STORMY)
S(28, 0, cam([JC[0] + 0.6, 1.6, JC[1] + 6.0], [JC[0], 1.0, JC[1]], "tilt", 3.0, fov=42, lat=0),
  swap("jasperGrey", "jasper", JC, ("cam", 0), Wf(W(28, 0), 2), Wf(W(28, 8), 4), face="hollowShock", faces=[(W(28, 6), "bigHappy")]),
  [rain([CT[0], 10, CT[1] + 3], 1600, 0.4)], extent=8, sfx=[fx("riser_burst", word=W(28, 1), gain=-8), fx("crowd_cheer", word=W(28, 6), gain=-10, dur=2.4)], **STORMY)
S(29, 0, cam([CT[0] - 3.2, 5.4, CT[1] + 11.5], [CT[0] - 3.7, 3.0, CT[1] - 1.6], "push", 0.2, fov=48, lat=0),
  greys_at(CT[0] - 4.2, CT[1] - 0.4, "deadpan", n=8, faces=[(W(29, 8), "happyArcs")]) + [A("jasper", [CT[0] - 0.6, CT[1] + 1.6], -30, "laugh")],
  [props(PACK(CT[0] - 6.4, 1.1, CT[1] + 1.2))], extent=14, sfx=[fx("pop_b", word=W(29, 7), gain=-2)], **STORMY)

# ================================================================ 30: Vance plays fair now
S(30, 0, cam([5.0, 4.6, 1.8], [10.8, 3.3, -0.6], "push", 0.25, fov=42, lat=0),
  [A("vanceGrey", [7.6, -0.6], 90, "deadpan", [(W(30, 6), "blank")]), A("pia", [10.8, -0.6], -90, "bigHappy", [(W(30, 5), "laugh")], clips=[("armsUp", W(30, 5))])],
  [props(BENCH + BOARD(9.2, -0.2))], extent=10, sfx=[fx("transition"), fx("pop_c", word=W(30, 5))])
S(30, 8, cam(*near([7.6, -0.6], "vance", (1.4, 5.0))), [A("vanceGrey", [7.6, -0.6], ("cam", 0), "dotSmile", clips=[("shrugOut", W(30, 9))])], [props(BENCH + BOARD(9.2, -0.2))], extent=10)

# ================================================================ 31-33: now I watch who runs inside; Mom ran; the grey patch (night, rain)
S(31, 0, cam([HOME[0] + 1.2, 4.2, HOME[1] + 6.2], [HOME[0] - 0.2, 3.6, HOME[1]], "push", 0.25, fov=42, lat=0),
  [A("jasper", HOME, 20, "neutralTalk", [(W(31, 5), "sly")], look_=[0.04, 0], talk=[W(31, 0), W(31, 8)])], [rain([HOME[0], 9, HOME[1] + 6], 2200, 0.45)], look=NIGHT, extent=10,
  sfx=[fx("transition"), fx("rain_light", at=0, gain=-12, dur=6)])
S(32, 0, cam([-12, 6.2, 10], [-17, 3.2, -6], "push", 0.2, fov=48), [], [rain([-17, 12, 0], 4200, 0.5)], look=NIGHT, extent=30, sfx=[fx("rain_heavy", at=0, gain=-10, dur=6), fx("thunder", word=W(32, 1), gain=-14)])
S(32, 4, cam([-14.0, 4.4, 2.0], [-19.0, 3.6, -10.0], "push", 0.2, fov=44, lat=0),
  [A("momReveal", [-15, 4], -160, "worried", prop="groceryBag", path=[{"f": 0, "pos": [-15, 4]}, {"u": 1, "pos": [-19.6, -14.6]}], run=True)],
  [rain([-17, 9, -4], 3000, 0.5)], look=NIGHT, extent=22, sfx=[fx("whoosh_air", word=W(32, 5))])
S(33, 0, cam([HOME[0] + 3.9, 5.0, HOME[1] + 3.9], [HOME[0], 4.2, HOME[1]], "push", 0.25, fov=36, lat=0),
  [A("momReveal", HOME, 90, "dotSmile", [(W(33, 7), "sly")], look_=[-0.04, 0])], [rain([HOME[0], 9, HOME[1] + 4], 1400, 0.35)], look=NIGHT, extent=8,
  sfx=[fx("riser_fear", word=W(33, 4), gain=-10)])

# ---- post: fill in walk ends and camera tracking now that shot lengths are known
END_HOLD = 45
cues = [FR(s["cue"]) for s in shots] + [round(WJ["speech_end"] * 30) + END_HOLD]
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
# ---- every face alive: a second expression halfway through any shot that has only one (not the staring contest)
wc = [s["cue"] for s in shots] + [NW]
for i, s in enumerate(shots):
    mid = (wc[i] + wc[i + 1]) // 2
    for a in s["actors"]:
        if a.get("blink") is False: continue
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR and wc[i + 1] - wc[i] > 3 and "wipe" not in a:
            a["faces"].append({"word": mid, "v": PAIR[a["faces"][0]["v"]]})
        a["blink"] = True
# ---- one transition sound per change of place, not per cut
place = lambda s: (s["look"], json.dumps(s.get("lookOverrides", {}))[:40])
cpos = lambda s: s["camera"]["keys"][0]["pos"] if s["camera"]["keys"][0].get("f") != -6 else s["camera"]["keys"][1]["pos"]
for i in range(1, len(shots)):
    same = place(shots[i]) == place(shots[i - 1]) and math.dist(cpos(shots[i]), cpos(shots[i - 1])) < 25
    if same and "sfx" in shots[i]:
        shots[i]["sfx"] = [x for x in shots[i]["sfx"] if x["type"] != "transition"]
        if not shots[i]["sfx"]: del shots[i]["sfx"]
assert all(wc[i] < wc[i + 1] for i in range(len(shots))), [(shots[i]["id"], wc[i], wc[i + 1]) for i in range(len(shots)) if wc[i] >= wc[i + 1]]

story = {"audio": "audio/grey-summer.wav", "names": ["Vance", "Pia", "Jay", "Grey", "Vance,", "Pia.", "Mom"],
         "sfx": [], "endHoldFrames": END_HOLD, "width": 1080, "height": 1920, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w"), indent=1)
print(len(shots), "shots over", NW, "words")
