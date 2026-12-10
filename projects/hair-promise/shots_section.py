# ================================================================ Hair Turns White: shots built from the approved 154-shot plan
# (this file is spliced into make_story.py after the shared helpers copied from dinner-wishes)
PLAN = json.load(open(os.path.join(HERE, "shots.json")))
LINES = [l.strip() for l in open(os.path.join(HERE, "script_lines.txt")) if l.strip()]
import re as _re
LINES = [_re.sub(r"\[P\d>?\]\s*", "", l) for l in LINES]
LSTART = {}; _k = 0
for _i, _l in enumerate(LINES, 1): LSTART[_i] = _k; _k += len(_l.split())

# ---- extra scenes: the harbour with a raised pier (deck top y = 1), Ash Lane at night, the town hall by day
DECK = 1.0
SCENES["pier"] = dict(set="nightField", setParams={"houses": {"lit": 0.0}}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -30], "extent": 50})
SCENES["pierN"] = dict(set="nightField", setParams={"houses": {"lit": 0.85}}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -30], "extent": 50})
SCENES["wstreetN"] = dict(set="waterStreet", setParams={"houses": {"lit": 0.85}}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44})
SCENES["courtDay"] = dict(set="fireCourtyard", setParams={"carpet": None, "torches": False}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 50})
def PIER_DRESS(night, lamp=False, ferry_z=None, hat_in_sea=False):
    it = [dict(shape="box", pos=[0, DECK - 0.2, -22], size=[6, 0.4, 62], color="#9a6e48")]
    for z in range(6, -54, -6):
        for x in (-3.2, 3.2): it.append(dict(shape="cyl", pos=[x, 0.2, z], size=[0.3, 3.2], color="#5e4630"))
        it.append(dict(shape="box", pos=[-3.2, DECK + 0.9, z], size=[0.25, 1.8, 0.25], color="#5e4630"))
        if night and z % 12 == 0: it.append(dict(shape="box", pos=[-3.2, DECK + 2.0, z], size=[0.5, 0.6, 0.5], color="#ffd070", glow=2.5))
    it.append(dict(shape="box", pos=[-3.2, DECK + 1.6, -22], size=[0.15, 0.15, 60], color="#6e5238"))
    # lighthouse on its rock: red and white bands, lantern room, cap; the lamp glows once it is switched on
    it += [dict(shape="box", pos=[22, 1.2, -40], size=[13, 2.4, 13], color="#8c8378")]
    for k in range(4): it.append(dict(shape="cyl", pos=[22, 4.4 + k * 4, -40], size=[2.3 - k * 0.12, 4], color=("#f2f0ea", "#c0392b")[k % 2]))
    it += [dict(shape="box", pos=[22, 20.6, -40], size=[3.2, 2.6, 3.2], color="#ffe9a0" if lamp else "#3a4048", **({"glow": 4} if lamp else {})),
           dict(shape="cyl", pos=[22, 22.4, -40], size=[2.4, 1], color="#2a2a30")]
    if ferry_z is not None:
        it += [dict(shape="box", pos=[9, 1.0, ferry_z], size=[5, 2.2, 16], color="#2c4a78"), dict(shape="box", pos=[9, 2.3, ferry_z], size=[5.2, 0.3, 16.2], color="#e8e0cc"),
               dict(shape="box", pos=[9, 4.0, ferry_z + 2], size=[4, 3, 6], color="#f2efe6"), dict(shape="cyl", pos=[9, 6.5, ferry_z + 4], size=[0.5, 2], color="#c0392b")]
    if hat_in_sea: it += [dict(shape="cyl", pos=[1.5, 0.45, -44], size=[0.6, 1.3], color="#5a2a78", rotZ=90), dict(shape="cyl", pos=[1.5, 0.35, -44], size=[1.05, 0.08], color="#5a2a78")]
    vfx = [{"type": "water", "pos": [0, 0.3, -80], "size": [320, 320], **({"deep": "#0f3a4a", "light": "#2a6a80", "line": "#9fd0e0", "lineAmount": 0.38} if night else {})}, props(*it)]
    return vfx
NETS = [x for z in (-12, -26) for x in [dict(shape="box", pos=[-8.6, 1.6, z], size=[0.2, 3.2, 0.2], color="#5e4630"), dict(shape="box", pos=[-8.6, 1.6, z - 4], size=[0.2, 3.2, 0.2], color="#5e4630"),
                                         dict(shape="box", pos=[-8.6, 1.8, z - 2], size=[0.05, 2.6, 3.8], color="#5a7a6a")]]
DRESS["wstreet"] = STREET_DRESS + NETS; DRESS["wstreetN"] = STREET_DRESS + NETS; DRESS["courtDay"] = COURT_DRESS

# ---- who is who at each line: hair changes as the story goes
def who(name, line):
    if name == "sable": return "sable" if line <= 60 else ("sableNoHat" if line <= 66 else "sableWhite")
    if name == "penrose": return "penrose" if line < 39 else ("penroseStreak" if line < 53 else "penroseWhite")
    if name == "abernathy": return "abernathy" if line < 40 else "abernathyWhite"
    if name == "mayor": return "mayor" if line < 45 else "mayorWhite"
    if name == "mom": return "momStrand" if line >= 83 else "mom"
    if name == "townieA": return "townieAStreak" if line == 2 else "townieA"
    return name
def mood(name, line):
    if name == "me":
        return {18: "neutralTalk", 51: "worried", 54: "angryTalk", 55: "angryFrown", 60: "neutralTalk", 66: "smug", 73: "bigHappy", 79: "bigHappy", 81: "nervous"}.get(line,
               "neutralTalk" if line < 27 else "worried" if line < 56 else "angryFrown" if line < 66 else "blank")
    if name == "gran": return "laugh" if line in (70, 71) else "dotSmile"
    if name.startswith("sable"): return "hollowShock" if line in (67, 68, 73) else "smug"
    if name == "mom": return "worried" if line >= 80 else "dotSmile"
    if name == "bald": return "smug"
    if line < 27: return "happyArcs"
    if line < 38: return "bigHappy"
    if line < 46: return "hollowShock" if line in (39, 40, 45) else "angryTalk"
    if line < 56: return "bigHappy" if line in (49, 50) else "worried"
    if 65 <= line <= 69: return "hollowShock"
    return "blank"
SPEAKS = {"me": {18, 60}, "gran": {26, 71}, "sable": {33, 34, 35, 48, 60}}
def act(name, x, z, yaw, line, y=0, **kw):
    ch = who(name, line); a = A(ch, x, z, yaw, mood(name, line), **kw)
    if y: a["y"] = y
    if line not in SPEAKS.get(name.replace("NoHat", "").replace("White", ""), set()) and name != "me": a["talk"] = False
    return a
def towncrowd(line, seed):
    m = "cheer" if line in (16, 36, 49) else "worried" if 38 <= line <= 45 else "stunned" if line >= 84 else "calm"
    return TOWN(seed, cheer=0.5 if m == "cheer" else 0.0, mood=m, walk=0.0 if m == "stunned" else 0.35)
def piercrowd(line, n=16):
    m = "cheer" if line in (36, 49) else "stunned" if 65 <= line <= 69 else "worried" if line >= 56 else "calm"
    return [crowd([-2.6, -40, 2.6, -24], n, "water", 180, 0.4 if m == "cheer" else 0, 40 + line % 7, mood=m, y=DECK)]
def kidscene(line, night): return ("pierN" if 56 <= line <= 77 else "night") if night else "street"
def yfor(scene): return DECK if scene.startswith("pier") else 0
def mc(x, z, y, side=3.0, dist=11.5, h=4.4, ty=3.9): return [x, ty + y, z], [x + side, h + y, z + dist]
def cc(x, z, y, side=1.6, dist=8.0, h=4.8, ty=4.7): return [x, ty + y, z], [x + side, h + y, z + dist]
def top(x, z, y): return [x, y + 4, z], [x + 0.05, y + 17, z + 0.05]

# ---- each setup: scene, actors, (target, camera position), effects, crowds, walkers for TRACK shots
def stage(cam, line, night, k):
    D = lambda d: d * k
    sab = who("sable", line)
    if cam == "C01": return "plaza", [], ([-9.5, 8.5, -18], [-1, 4.5, D(10)]), [], [crowd([-12, -14, 12, -6], 14, "water", 0, 0, 3)]
    if cam == "C02": return "aerial", [], ([0, 0, -520], [0, 190, D(40)]), [], []
    if cam == "C12": return "aerial", [], ([0, 0, -420], [60, 90, D(60)]), [], []
    if cam == "C20": return "street", [act("townieA", 1, -10, 0, line)], ([0.5, 0, -12], [0.55, D(34), -11.95]), [], towncrowd(line, 5)
    if cam == "C03": return "street", [], ([0, 2, -16], [14, D(22), D(14)]), [], towncrowd(line, 6)
    if cam == "C19": return "street", [act("townieB", 2, -8, -15, line, clips=[("pointUp", LSTART[line])] if line in (42, 43) else ())], ([1, 3.6, -14], [5, 4.6, D(6)]), [], towncrowd(line, 7)
    if cam == "SQ-HAIR": t, p = cc(0, -6, 0, dist=D(6), h=5.4, ty=5.2); return "street", [act("townieA", 0, -6, 0, line)], (t, p), [], towncrowd(line, 8)
    if cam == "SQ-PAIR":
        sc = "night" if night else "street"; a = [act("townieA", -1.6, -6, 25, line), act("me" if line == 54 else "townieB", 1.6, -6, -25, line)]
        t, p = mc(0, -6, 0, side=0.5, dist=D(10)); return sc, a, (t, p), [], towncrowd(line, 9)
    if cam == "C04": t, p = mc(0, -6, 0, side=-3, dist=D(12)); return "wstreet", [act("abernathy", 0, -6, 15, line), act("townieA", 3.5, -4, -60, line)], (t, p), [], []
    if cam == "ABER-CU": t, p = cc(0, -6, 0, dist=D(7.6)); return "wstreet", [act("abernathy", 0, -6, 10, line, clips=[("wave", LSTART[line] + 1)] if line == 6 else ())], (t, p), [], []
    if cam == "C05": t, p = mc(-4.5, -7, 0, side=2, dist=D(11)); return "street", [act("penrose", -6, -8, 25, line), act("townieB", -3, -6.5, -70, line, clips=[("reachForward", LSTART[line])] if line == 7 else ())], (t, p), [], towncrowd(line, 10)
    if cam == "BAKE-LOW": return "street", [act("penrose", -6, -8, 25, line)], ([-14, 7, -16], [-2, 2.2, D(6)]), [], towncrowd(line, 11)
    if cam == "ROOF": return "street", [], ([-16, 12, -30], [6, 8, D(-18)]), [], towncrowd(line, 15)
    if cam == "PEN-HAIR":
        sc = "pierN" if night else "street"; y = yfor(sc); t, p = cc(-1.5 if night else -6, -34 if night else -8, y, dist=D(6), h=5.4, ty=5.1)
        return sc, [act("penrose", -1.5 if night else -6, -34 if night else -8, 0 if night else 15, line, y=y)], (t, p), PIER_DRESS(True, lamp=line >= 62) if night else [], []
    if cam == "C06": t, p = mc(0, 0, 0, side=0.5, dist=D(9), h=3.8, ty=3.3); return "plaza", [act("cardKidA", -1.4, 0, 35, line), act("cardKidB", 1.4, 0, -35, line)], (t, p), [], []
    if cam == "CARD-TOP": t, p = top(0, 0, 0); return "plaza", [act("cardKidA", -1.4, 0, 35, line), act("cardKidB", 1.4, 0, -35, line)], (t, [p[0], D(p[1]), p[2]]), [], []
    if cam in ("C07", "MAYOR-CU"):
        lead = "sable" if 46 <= line <= 50 else "mayor"; acts = [act(lead, 0, -2, 0, line, clips=[("armsUp", LSTART[line] + 1)] if line in (10, 48) else ())]
        if lead == "sable": acts.append(act("mayor", 4.5, -3, -20, line))
        t, p = (wide(0, -4, side=3, dist=D(20), h=6, ty=4.2) and None) or (([0, 4.2, -4], [3, 6, D(16)]) if cam == "C07" else cc(0, -2, 0, dist=D(7.6)))
        return "courtDay", acts, (t, p), [], [crowd([-16, -12, -4, 2], 14, "fire", 20, 0.3 if line in (9, 49, 50) else 0, 12, mood="cheer" if line in (9, 49, 50) else "calm"), crowd([4, -12, 16, 2], 14, "water", -20, 0, 13)]
    if cam in ("C08", "ASH-WIDE", "ASH-CU", "ASH-PAIR", "C09", "GRAN-2", "STAIRS"):
        sc = "wstreetN" if night else "wstreet"
        if cam == "C08": return sc, [act("gran", -4, -14, 20, line), act("ashA", 1, -10, -10, line), act("ashB", 4, -16, -30, line)], ([0, 3, -14], [8, 6, D(14)]), [], []
        if cam == "ASH-WIDE": return sc, [act("gran", -5, -9, 30, line), act("ashA", 0, -12, 0, line), act("ashB", 4, -10, -25, line)], ([0, 3.4, -11], [-4, 5, D(12)]), [], []
        if cam == "ASH-CU": t, p = cc(0, -6, 0, dist=D(7.6)); return sc, [act("ashA", 0, -6, 0, line)], (t, p), [], []
        if cam == "ASH-PAIR": t, p = mc(0, -6, 0, side=0.5, dist=D(10)); return sc, [act("ashB", -1.6, -6, 25, line, clips=[("reachForward", LSTART[line])]), act("townieA", 1.6, -6, -110, line)], (t, p), [], []
        if cam == "C09": t, p = cc(0, -6, 0, dist=D(7.6)); return sc, [act("gran", 0, -6, 5, line)], (t, p), [], []
        if cam == "GRAN-2": t, p = mc(0, -6, 0, side=0.5, dist=D(10)); return sc, [act("gran", -1.6, -6, 30, line, clips=[("reachForward", LSTART[line] + 3)] if line == 25 else ()), act("me", 1.6, -6, -30, line)], (t, p), [], []
        if cam == "STAIRS":
            if line == 24: t, p = mc(2, -6, 0, side=-3, dist=D(11)); return sc, [act("me", 2, -6, -20, line)], (t, p), [], []
            who_ = {31: ["townieA", "townieB"], 44: ["ashA", "ashB"], 79: ["me"]}[line]
            acts = [A(who(w, line), 1 + i * 2.5, -30 - i * 3, None, mood(w, line), clips=[("runLeaning" if line != 44 else "walk", -1000)], to=[1 + i * 2.5, -8 - i * 3], talk=False) for i, w in enumerate(who_)]
            return sc, acts, ("TRACK", track([2, 3.9, -26], [5, 4.6, -16], [0, 0, 18])), [], []
    if cam in ("C10", "MOM-CU", "MOM-HAIR", "C24"):
        sc = "night" if night else "street"
        if cam == "C10": t, p = mc(-1.2, -6.5, 0, side=0.5, dist=D(10)); return sc, [act("mom", -2.6, -7, 25, line), act("me", 0.4, -6, -20, line)], (t, p), [], []
        if cam == "MOM-CU": t, p = cc(-2, -7, 0, dist=D(7.6)); return sc, [act("mom", -2, -7, 10, line)], (t, p), [], []
        if cam == "MOM-HAIR": t, p = cc(-2, -7, 0, dist=D(5.8), h=5.4, ty=5.1); return sc, [act("mom", -2, -7, 10, line)], (t, p), [], []
        if cam == "C24": t, p = mc(-2, -7, 0, side=2, dist=D(10)); return sc, [act("mom", -2, -7, 15, line)], (t, p), [], []
    if cam in ("C11", "KID-TOP"):
        sc = kidscene(line, night); y = yfor(sc); x, z = (0, -12) if y else (0, -6)
        vfx = PIER_DRESS(True, lamp=line >= 62) if y else []
        if cam == "C11": t, p = cc(x, z, y, dist=D(7.6)); return sc, [act("me", x, z, 0, line, y=y)], (t, p), vfx, piercrowd(line, 8) if y else []
        t, p = top(x, z, y); return sc, [act("me", x, z, 0, line, y=y)], (t, [p[0], y + D(13), p[2]]), vfx, []
    if cam == "C17":
        return "street", [A("me", 2, -40, None, "bigHappy", clips=[("runLeaning", -1000)], to=[2, -12], talk=False)], ("TRACK", track([2, 3.9, -36], [-2, 4.6, -26], [0, 0, 24])), [], towncrowd(line, 14)
    # ---- the harbour and pier
    sc = "pierN" if night else "pier"; y = DECK
    ferry = -34 if line in (27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 56, 57, 58, 59, 60, 61, 62, 63, 65, 66, 67, 68, 69, 70, 71, 72, 73, 86, 87) else (-60 if line == 78 else None)
    if line == 27 and cam == "C12": ferry = -110
    dress = PIER_DRESS(night, lamp=night and line >= 62, ferry_z=ferry, hat_in_sea=line >= 63 and night)
    sable_a = lambda yaw=0, **kw: act("sable", 0, -46, yaw, line, y=y, **kw)
    if cam == "C16": return sc, [], ([22, 12, -40], [4, 4.5, D(-8)]), dress, []
    if cam == "C13":
        if line == 78: return sc, [A(sab, 0, -44, None, "hollowShock", clips=[("walk", -1000)], to=[6, -38], talk=False, y=y)], ("TRACK", track([3, 4.9, -41], [-6, 5.6, -30], [3, 0, 3])), dress, []
        return sc, ([act("sable", 0, -46, 0, line, y=y)] if line in (27,) else []), ([9, 3, -34], [-4, 4.5, D(-10)]), dress, []
    if cam == "C14": return sc, [], ([0, 4.6, -31], [3, 5.8, D(-51)]), dress, piercrowd(line)
    if cam == "C15": t, p = cc(0, -46, y, dist=D(7.6)); return sc, [sable_a(clips=[("shrugOut", LSTART[line] + 1)] if line in (32, 48) else ())], (t, p), dress, []
    if cam == "SABLE-LOW": return sc, [sable_a()], ([0, 5.8 + y, -46], [1.5, 1.6 + y, D(-39)]), dress, piercrowd(line, 8)
    if cam == "SABLE-HAIR": t, p = cc(0, -46, y, dist=D(6), h=5.5, ty=5.2); return sc, [sable_a()], (t, p), dress, []
    if cam == "SABLE-TOP": t, p = top(0, -46, y); return sc, [sable_a()], (t, [p[0], y + D(13), p[2]]), dress, []
    if cam == "C21": return sc, [], ([0, 2.2, -30], [-13, 1.3, D(-20)]), dress, []
    if cam == "C22": return sc, [], ([1.5, 0.5, -44], [5.5, 2.4, D(-47.5)]), dress + [STEAM((1.5, 0.6, -44), 6, 1.4, "#ffffff", 0.45)], []
    if cam == "C23": return sc, [sable_a()], ([0, 3, -32], [8, 10, D(-2)]), dress, piercrowd(line)
    if cam == "MAINLAND": return sc, [], ([0, 3, -200], [0, 3.5, -48 + (1 - k) * 20]), dress, []
    if cam == "HAT":
        hat = [dict(shape="cyl", pos=[0, 4.6, -43.6], size=[0.6, 1.3], color="#5a2a78"), dict(shape="cyl", pos=[0, 4.0, -43.6], size=[1.05, 0.08], color="#5a2a78"), dict(shape="cyl", pos=[0, 4.15, -43.6], size=[0.62, 0.18], color="#d8b040")]
        return sc, [act("me", -1.3, -42, 160, line, y=y, clips=[("reachForward", -990)]), act("sable", 1.3, -45, -20, line, y=y, clips=[("reachForward", -990)])], ([0, 4.3, -43.6], [2, 4.6, D(-37.5)]), dress + [props(*hat)], []
    if cam == "PIER-WALK": return sc, [A("me", 0, -12, None, "angryFrown", clips=[("walk", -1000)], to=[0, -38], talk=False, y=y)], ("TRACK", track([0, 4.9, -14], [1.8, 5.2, -23], [0, 0, -22])), dress, piercrowd(line, 10)
    if cam == "PIER-2": t, p = mc(0, -43.5, y, side=0.5, dist=D(10)); return sc, [act("me", -1.4, -42, 150, line, y=y, clips=[("reachForward", LSTART[line])] if line == 63 else ()), act("sable", 1.4, -45, -25, line, y=y)], (t, p), dress, []
    if cam == "GRAN-PIER": t, p = cc(-1.5, -30, y, dist=D(7.6)); return sc, [act("gran", -1.5, -30, 0, line, y=y)], (t, p), dress, []
    if cam == "FENCE":
        if line == 77: return "wstreetN", [act("townieA", -2, -8, 10, line), act("townieB", 2, -9, -10, line)], ([0, 4.2, -9], [2, 7, D(4)]), [], towncrowd(line, 21)
        t, p = mc(0, -12, y, side=-3, dist=D(11)); return sc, [act("me", 0, -12, 15, line, y=y)], (t, p), dress, []
    if cam == "BALD-LOW": return sc, [act("bald", 0, -40, 0, line, y=y)], ([0, 0.35 + y, -40], [1.0, 0.9 + y, D(-36.5)]), dress, []
    if cam == "BALD-CU": t, p = cc(0, -40, y, dist=D(7.6)); return sc, [act("bald", 0, -40, 0, line, y=y)], (t, p), dress, []
    raise SystemExit("no staging for " + cam)

# ---- assemble the shots
MANUAL_SFX = {}
def addsfx(cue, *items): MANUAL_SFX.setdefault(cue, []).extend(items)
last_cue, last_scene = -1, None
for s in PLAN:
    line = s["line"]; base = s["cam"].replace("-TIGHT", ""); k = 0.62 if s["cam"].endswith("-TIGHT") else 1.0
    words_before = 0
    for q in PLAN:
        if q is s: break
        if q["line"] == line: words_before += len(q["words"].split())
    cue = LSTART[line] + words_before
    if line == 64: cue = LSTART[63]
    if cue <= last_cue: continue            # an empty half of a split line: its picture is already on screen
    scene, actors, camspec, vfx, crowds = stage(base, line, s["night"], k)
    if isinstance(camspec, tuple) and camspec[0] == "TRACK": camera = camspec[1]
    else:
        target, frm = camspec; mv = s["move"]
        if mv == "PULL":
            near = [target[i] + (frm[i] - target[i]) * 0.78 for i in range(3)]; camera = cam(target, near, to=frm)
        elif mv == "SNAP": camera = cam(target, frm, push=0.28, shake=IMPACT(0))
        elif mv == "HOLD": camera = cam(target, frm, push=0.03)
        elif mv == "WHIP": camera = cam(target, frm, push=0.15, whip=10)
        elif mv == "SPIN": camera = cam(target, frm, push=0.25, whip=-8)
        else: camera = cam(target, frm, push=0.2)
        if mv == "DUTCH": camera["roll"] = 7 if 38 <= line <= 55 or 65 <= line <= 69 else 5
    if scene != last_scene: addsfx(cue, {"type": "transition", "at": 0})
    # key light always from the camera's side (faces lit in reverse angles too), keeping each look's colour and strength
    over = {}
    lo = SCENES[scene].get("lookOverrides") or {}
    if "lights" in lo and scene != "aerial":
        k0 = camera["keys"][0]; tp, cp = k0["target"], k0["pos"]
        dx, dz = cp[0] - tp[0], cp[2] - tp[2]; n = max(1e-6, (dx * dx + dz * dz) ** 0.5)
        L2 = json.loads(json.dumps(lo["lights"])); L2["key"]["from"] = [round(0.75 * dx / n + 0.35, 3), 0.45, round(0.75 * dz / n, 3)]
        over["lookOverrides"] = dict(lo, lights=L2)
    S(f"L{line}_{base.lower()}", cue, scene, actors, camera, vfx=vfx, crowds=crowds, sound="hit" if s["move"] == "SNAP" else None, **over)
    last_cue, last_scene = cue, scene
# story sounds by word
W_ = lambda line, off=0: LSTART[line] + off
for c in (W_(27), ): addsfx(c, {"type": "riser_fear", "at": 0, "lead": 7.15})
addsfx(W_(29, 4), {"type": "crowd_gasp", "word": W_(29, 4)})
for l in (36, 49): addsfx(LSTART[l], {"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -3})
for l in (38, 39, 40, 41): addsfx(LSTART[l], {"type": "clock_tick", "at": 0, "dur": "shot", "gain": -6})
addsfx(LSTART[63], {"type": "splash", "word": LSTART[64]})
addsfx(LSTART[65], {"type": "crowd_gasp", "at": 0})
addsfx(LSTART[67], {"type": "camera_shutter", "word": LSTART[67] + 4})
addsfx(LSTART[62], {"type": "bell_pop", "at": 0})
# re-run the sound placement for the shots whose cue got story sounds after they were built
for s in shots:
    extra = [x for x in MANUAL_SFX.get(s["cue"], []) if x not in s.get("sfx", []) and os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if extra: s["sfx"] = s.get("sfx", []) + extra
