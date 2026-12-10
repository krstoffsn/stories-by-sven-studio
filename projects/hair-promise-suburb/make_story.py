"""Writes story.json for 'Dinner Wishes Come True'. Shots are listed in order with the word index they start on.
usage: python projects/dinner-wishes/make_story.py   (run from the studio folder)"""
import json, os, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_POST = {"toneMapping": "none", "exposure": 0.96, "bloom": {"strength": 0.38, "radius": 0.7, "threshold": 0.86}, "ao": {"radius": 1.4, "intensity": 1.15}, "grade": {"saturation": 1.12, "contrast": 1.08, "lift": [0.01, 0.01, 0.03], "gain": [1.06, 1.0, 0.92], "gamma": 1, "vignette": 0}}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0036}, "post": DAY_POST,
       "lights": {"hemi": {"sky": "#cfdcff", "ground": "#a08a74", "intensity": 0.85}, "key": {"color": "#ffd9a8", "intensity": 3.4, "from": [0.62, 0.42, 0.62], "shadow": True}}}
DUSK = {"sky": {"top": "#6f5a96", "horizon": "#f0a070", "gradientHeight": 0.55, "haze": "#f2b490", "hazeHeight": 0.07, "cloudLight": "#ffc8a0", "cloudDark": "#8f6488", "cloudCover": 0.45, "cloudScale": 1.2, "cloudSeed": 4},
        "fog": {"color": "#e8a890", "density": 0.003},
        "lights": {"hemi": {"sky": "#d0a0a8", "ground": "#4a2a30", "intensity": 1.05}, "key": {"color": "#ffc090", "intensity": 2.4, "from": [0.4, 0.45, 0.8], "shadow": True}},
        "post": {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.32, "radius": 0.7, "threshold": 0.9}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.98, 0.93], "gamma": 1, "vignette": 0}}}
# the endless day: a washed-out, too-bright sky with no clouds and a high harsh sun
HOT = {"sky": {"top": "#8fb8ea", "horizon": "#f2e8d2", "gradientHeight": 0.5, "haze": "#efe6d4", "hazeHeight": 0.1, "cloudLight": "#ffffff", "cloudDark": "#e8dcc8", "cloudCover": 0.04, "cloudScale": 1.3, "cloudSeed": 2},
       "fog": {"color": "#f2e6cc", "density": 0.0042},
       "lights": {"hemi": {"sky": "#fff2dc", "ground": "#b0a088", "intensity": 1.0}, "key": {"color": "#fff0c8", "intensity": 3.3, "from": [0.45, 0.85, 0.55], "shadow": True}},
       "post": {"toneMapping": "none", "exposure": 0.98, "bloom": {"strength": 0.2, "radius": 0.6, "threshold": 0.96}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 0.86, "contrast": 1.0, "lift": [0.03, 0.03, 0.02], "gain": [1.08, 1.04, 0.94], "gamma": 1, "vignette": 0}}}
LATE_POST = {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.28, "radius": 0.6, "threshold": 0.92}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.05, 0.99, 0.92], "gamma": 1, "vignette": 0}}
LATE_IN = {"lights": {"hemi": {"sky": "#e6cfb8", "ground": "#8a6a54", "intensity": 1.45}, "key": {"color": "#ffe0b8", "intensity": 1.9, "from": [0.5, 0.6, 0.7], "shadow": True}}, "post": LATE_POST}
NIGHT_POST = {"toneMapping": "none", "exposure": 0.95, "bloom": {"strength": 0.55, "radius": 0.85, "threshold": 0.8}, "ao": {"radius": 1.6, "intensity": 1.1}, "grade": {"saturation": 1.1, "contrast": 1.1, "lift": [0, 0.01, 0.04], "gain": [1.02, 0.97, 1.05], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#4a5a96", "ground": "#1c1a2a", "intensity": 1.35}, "key": {"color": "#ffc890", "intensity": 2.8, "from": [0.4, 0.5, 0.8], "shadow": True}}}
KITCH_L = {"lights": {"hemi": {"sky": "#e6ddd2", "ground": "#8a7a6a", "intensity": 1.55}, "key": {"color": "#ffe6c0", "intensity": 2.5, "from": [0.35, 0.6, 0.7], "shadow": True}}, "post": DAY_POST}
KITCH_HOT = {"lights": {"hemi": {"sky": "#fff2dc", "ground": "#9a8a70", "intensity": 1.7}, "key": {"color": "#fff0c8", "intensity": 3.0, "from": [0.35, 0.7, 0.6], "shadow": True}}, "post": HOT["post"]}
KITCH_N = {"lights": {"hemi": {"sky": "#3a4a7a", "ground": "#14121c", "intensity": 0.55}, "key": {"color": "#ffc890", "intensity": 1.25, "from": [0.4, 0.55, 0.75], "shadow": True}},
           "post": {"toneMapping": "none", "exposure": 0.85, "bloom": {"strength": 0.5, "radius": 0.8, "threshold": 0.82}, "ao": {"radius": 1.4, "intensity": 1.0}, "grade": {"saturation": 1.0, "contrast": 1.0, "lift": [0, 0, 0.02], "gain": [1, 0.98, 1.02], "gamma": 1, "vignette": 0}}}

ROOM = {"chairs": [], "table": None}
SIGN_NEAR = {"x": -5.2, "y": 6.4, "z": -12.5, "w": 4, "h": 6, "panel": "#786a92", "trim": "#847690", "glyph": "#8f8068", "yaw": 15}
SCENES = {
    "aerial":   dict(set="aerialKingdoms", look="DAY_SUN", shadow={"focus": [0, 0, -600], "extent": 700}),
    "street":   dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "streetHot": dict(set="fireStreet", setParams={"bowls": None}, look="DAY_SUN", lookOverrides=HOT, shadow={"focus": [0, 0, -8], "extent": 44}),
    "wstreet":  dict(set="waterStreet", look="DAY_SUN", lookOverrides=FOG, shadow={"focus": [0, 0, -8], "extent": 44}),
    "night":    dict(set="fireStreet", setParams={"houses": {"lit": 0.8}, "flames": False}, look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -8], "extent": 44}),
    "plaza":    dict(set="tabletPlaza", look="DAY_COOL", lookOverrides={"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0036}, "post": DAY_POST, "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 1.0}, "key": {"color": "#fff0d8", "intensity": 2.8, "from": [0.5, 0.62, 0.62], "shadow": True}}}, shadow={"focus": [0, 0, -4], "extent": 30}),
    "plazaHot": dict(set="tabletPlaza", look="DAY_COOL", lookOverrides=HOT, shadow={"focus": [0, 0, -4], "extent": 30}),
    "kitchen":  dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "kitchenHot": dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_HOT, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "kitchenLate": dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=LATE_IN, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "kitchenN": dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_N, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "bed":      dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_L, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "bedHot":   dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_HOT, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "bedN":     dict(set="kitchen", setParams=ROOM, look="INTERIOR_NEUTRAL", lookOverrides=KITCH_N, shadow={"focus": [-2, 3, -4], "extent": 26}),
    "court":    dict(set="fireCourtyard", setParams={"carpet": None}, look="DUSK_MAGENTA", lookOverrides=DUSK, shadow={"focus": [0, 0, -8], "extent": 50}),
    "courtHot": dict(set="fireCourtyard", setParams={"carpet": None, "torches": False}, look="DAY_SUN", lookOverrides=HOT, shadow={"focus": [0, 0, -8], "extent": 50}),
    "field":    dict(set="nightField", look="NIGHT_EMBER", lookOverrides=NIGHT_L, shadow={"focus": [0, 0, -4], "extent": 30}),
}

# ---------------------------------------------------------------- helpers (from the studio's long-story example)
def A(ch, x, z, yaw=0, face="neutralTalk", faces=(), clips=(), **kw):
    a = {"character": ch, "pos": [x, z], **({} if yaw is None else {"yaw": yaw}), "faces": [{"f": 0, "v": face}] + [{"word": w, "v": v} for w, v in faces]}
    if clips: a["clips"] = [({"clip": c, "word": w} if isinstance(w, int) and w >= 0 else {"clip": c, "at": -w - 1000}) for c, w in clips]
    a.update(kw); return a
TALKERS = {"neutralTalk", "bigHappy", "smug", "angryTalk", "dotSmile", "worried", "deadpan", "happyArcs", "angryFrown", "nervous", "laugh", "eyesClosedTalk"}
PAIR = {"neutralTalk": "eyesClosedTalk", "bigHappy": "laugh", "laugh": "bigHappy", "worried": "nervous", "nervous": "worried", "blank": "worried", "deadpan": "blank", "smug": "happyArcs",
        "dotSmile": "happyArcs", "happyArcs": "dotSmile", "angryFrown": "angryTalk", "angryTalk": "angryFrown", "hollowShock": "blank", "scream": "hollowShock", "grittedAngry": "angryTalk", "disgust": "deadpan"}
HELD = lambda clip: (clip, -990)

def cam(target, frm, push=0.2, whip=None, out=None, shake=None, fov=47, rise=0, pan=None, to=None):
    t = list(target); p0 = list(frm)
    near = math.dist(p0, t) < 9.5
    p1 = list(to) if to else [p0[i] + (t[i] - p0[i]) * (min(push, 0.06) if near else max(push, 0.2) * 1.9) for i in range(3)]; p1[1] += rise
    if not to: p1[0] += (1.5 if near else 1.8) * (1 if p0[0] >= t[0] else -1) * (-1 if len(shots) % 2 else 1)
    keys = []
    if whip: keys += [{"f": -1, "pos": p0, "target": [t[0] + whip, t[1], t[2]]}, {"f": 4, "pos": p0, "target": t, "ease": "easeOutCubic"}]
    else: keys += [{"u": 0, "pos": p0, "target": t}]
    t1 = pan if pan else t
    if out: keys += [{"u": 0.9, "pos": p1, "target": t1, "ease": "linear"}, {"u": 1.07, "pos": p1, "target": [t1[0] + out, t1[1], t1[2]], "ease": "easeInQuart"}]
    else: keys += [{"u": 1, "pos": p1, "target": t1, "ease": "linear"}]
    c = {"fov": fov, "keys": keys}
    if shake: c["shake"] = shake
    return c
def med(x, z, side=3.0, dist=11.5, h=4.4, ty=3.9, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def close(x, z, side=1.6, dist=8.0, h=4.8, ty=4.7, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def wide(x, z, side=7, dist=30, h=8, ty=5, **kw): return cam([x, ty, z], [x + side, h, z + dist], **kw)
def track(target, frm, delta, push=0.1, shake=None):
    """the camera travels with a walker: position and target both move by delta (x, y, z)"""
    t1 = [target[i] + delta[i] for i in range(3)]; p1 = [frm[i] + delta[i] + (t1[i] - frm[i] - delta[i]) * push for i in range(3)]
    c = {"fov": 47, "keys": [{"u": 0, "pos": list(frm), "target": list(target)}, {"u": 1, "pos": p1, "target": t1, "ease": "easeInOutSine"}]}
    if shake: c["shake"] = shake
    return c
WALK = ("walk", -1000)
def walk_in(frm, to, until=0.45, face=0): return dict(path=[{"u": 0, "pos": list(frm)}, {"u": until, "pos": list(to), **({} if face is None else {"yaw": face})}])
IMPACT = lambda f=0: [{"f0": f, "f1": f + 10, "ampDeg": [0.5, 0.5], "mode": "alt", "decay": 0.75}]
TREMBLE = lambda f=0, n=25: [{"f0": f, "f1": f + n, "ampDeg": [0.25, 0.35], "mode": "random"}]

def props(*items): return {"type": "props", "items": [dict(i) for i in items]}
def crowd(area, n, pal="water", facing=0, cheer=0.0, seed=1, **kw): return {"palette": pal, "count": n, "area": list(area), "facing": facing, "cheer": cheer, "seed": seed, **kw}
def TOWN(seed=1, cheer=0.0, z0=-70, z1=-14, mood="calm", walk=0.4):
    walk = min(walk, 0.15)
    w = dict(mood=mood, walk=walk, walkDir=0, bothWays=True)
    return [crowd([-8, z0, 2, z1], 30, "water", 0, cheer, seed, **w), crowd([2.5, z0, 12, z1], 24, "fire", 0, cheer, seed + 7, **w),
            crowd([-8, z0 - 70, 14, z0 - 4], 24, "water", 0, cheer, seed + 3, **w), crowd([7, z1 + 1, 13, z1 + 9], 5, "fire", -40, cheer, seed + 5, mood=mood)]
STEAM = lambda pos, n=5, size=1.2, color="#ffffff", op=0.3: {"type": "steam", "pos": list(pos), "count": n, "spread": 1.2, "rise": 3, "size": size, "color": color, "opacity": op}

# ---------------------------------------------------------------- props
def stall(x, z, col, rot=0):
    return [dict(shape="box", pos=[x, 1.3, z], size=[4.2, 2.6, 2.2], color="#7a5a3c", rotY=rot), dict(shape="box", pos=[x, 2.75, z], size=[4.4, 0.3, 2.4], color="#c9a878", rotY=rot),
            dict(shape="box", pos=[x - 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"), dict(shape="box", pos=[x + 2, 3.6, z - 1], size=[0.25, 7.2, 0.25], color="#5a4030"),
            dict(shape="box", pos=[x, 7.3, z - 0.2], size=[5.2, 0.35, 3.4], color=col, rotX=14, rotY=rot), dict(shape="box", pos=[x - 1, 3.2, z], size=[0.9, 0.7, 0.9], color="#d84a3a"), dict(shape="box", pos=[x + 0.6, 3.2, z], size=[1.1, 0.6, 0.9], color="#e8b83a")]
def barrel(x, z): return [dict(shape="cyl", pos=[x, 0.9, z], size=[0.75, 1.8, 0.65], color="#6a4a30"), dict(shape="cyl", pos=[x, 1.5, z], size=[0.78, 0.14], color="#2a2420")]
def banner(x, z, col): return [dict(shape="cyl", pos=[x, 5, z], size=[0.14, 10], color="#4a3a30"), dict(shape="box", pos=[x + 0.9, 8.2, z], size=[1.7, 3.2, 0.08], color=col)]
STREET_DRESS = stall(-6.6, -24, "#c8382c", 8) + stall(7.5, -32, "#2f8f83", -10) + stall(-6.2, -52, "#e8b83a", 5) + barrel(-8.4, -3) + barrel(-7.2, -3.6) + barrel(9, -15) + banner(-8.8, -12, "#c8382c") + banner(-8.8, -40, "#2f8f83") + banner(11, -24, "#e8b83a") + \
               [dict(shape="box", pos=[-7.8, 0.7, -9], size=[1.4, 1.4, 1.4], color="#8a6a48", rotY=20), dict(shape="box", pos=[-7.6, 1.9, -9.1], size=[1.0, 1.0, 1.0], color="#9a7a54", rotY=-15)]
PLAZA_DRESS = stall(-10.5, -16, "#c8382c", 20) + stall(11, -18, "#2f8f83", -20) + barrel(-6.5, -22) + barrel(-5.2, -23) + barrel(8, -24) + banner(-13.5, -24, "#e8b83a") + banner(13.5, -24, "#c8382c") + \
              [dict(shape="box", pos=[13, 0.8, -10], size=[1.6, 1.6, 1.6], color="#8a6a48", rotY=25), dict(shape="box", pos=[13.2, 2.2, -10.2], size=[1.1, 1.1, 1.1], color="#9a7a54")]
KITCHEN_DRESS = [dict(shape="box", pos=[-10.5, 3.2, -10], size=[5, 6.4, 1.4], color="#8a5a3a"), dict(shape="box", pos=[-10.5, 4.3, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"), dict(shape="box", pos=[-10.5, 2.1, -9.25], size=[4.6, 0.15, 0.2], color="#5a3a26"),
                 dict(shape="box", pos=[3, 1.6, -9.8], size=[3.4, 3.2, 2], color="#3a3a40"), dict(shape="cyl", pos=[2.4, 3.55, -9.8], size=[0.6, 0.7], color="#b0b4ba"), dict(shape="cyl", pos=[3.8, 3.45, -9.8], size=[0.45, 0.5], color="#c8502a"),
                 dict(shape="box", pos=[-3, 7.2, -10.8], size=[2.6, 2, 0.15], color="#e8d8a8"), dict(shape="box", pos=[-3, 7.2, -10.72], size=[2.0, 1.4, 0.1], color="#5a8ab0"),
                 dict(shape="cyl", pos=[8, 0.9, -9.6], size=[0.8, 1.8, 0.7], color="#6a4a30"), dict(shape="box", pos=[10.5, 1.0, -9.6], size=[2, 2, 2], color="#9a7a54", rotY=12),
                 dict(shape="box", pos=[-2, 0.03, -4], size=[11, 0.06, 7], color="#9a3a34"), dict(shape="box", pos=[-2, 0.045, -4], size=[9.6, 0.06, 5.6], color="#c8a46a"),
                 dict(shape="cyl", pos=[-2, 10.6, -5], size=[0.05, 2.6], color="#2a2420"), dict(shape="cyl", pos=[-2, 9.1, -5], size=[0.35, 0.7, 1.0], color="#e8b83a", glow=0.5),
                 dict(shape="box", pos=[8.5, 4.6, -10.6], size=[4.2, 0.2, 0.9], color="#6a4a30"), dict(shape="cyl", pos=[7.4, 5.1, -10.6], size=[0.4, 0.8], color="#4a7a9a"), dict(shape="cyl", pos=[8.6, 5.0, -10.6], size=[0.35, 0.6], color="#d8d0c0"), dict(shape="cyl", pos=[9.7, 5.15, -10.6], size=[0.3, 0.9], color="#5a8a4a")]
# a bedroom built inside the kitchen room: wardrobe, bedside table with a lamp, a poster, a rug
BED_DRESS = [dict(shape="box", pos=[-10.5, 4.2, -9.8], size=[5, 8.4, 1.8], color="#6a7aa0"), dict(shape="box", pos=[-10.5, 4.2, -8.85], size=[0.12, 7.6, 0.1], color="#4a5670"),
             dict(shape="box", pos=[3.2, 1.1, -8.6], size=[1.8, 2.2, 1.6], color="#8a5a3a"), dict(shape="cyl", pos=[3.2, 2.6, -8.6], size=[0.25, 0.8], color="#d8d0c0"), dict(shape="cyl", pos=[3.2, 3.2, -8.6], size=[0.55, 0.6, 0.35], color="#f0c060", glow=0.6),
             dict(shape="box", pos=[-3, 6.6, -10.8], size=[3.2, 2.4, 0.12], color="#34a853"), dict(shape="box", pos=[-3, 6.6, -10.72], size=[2.4, 1.6, 0.1], color="#f1ead8"),
             dict(shape="box", pos=[-2, 0.04, -3], size=[8, 0.06, 5], color="#5a6ab0"), dict(shape="box", pos=[8, 1.4, -9.6], size=[3, 2.8, 1.6], color="#b0532c"), dict(shape="box", pos=[8, 3.1, -9.6], size=[1, 0.6, 0.8], color="#e8b83a")]
COURT_DRESS = banner(-16, -12, "#e8b83a") + banner(16, -12, "#e8b83a") + barrel(-19, -6) + barrel(-18, -7.2) + barrel(19, -6)
DRESS = {"street": STREET_DRESS, "streetHot": STREET_DRESS, "wstreet": STREET_DRESS, "night": STREET_DRESS, "plaza": PLAZA_DRESS, "plazaHot": PLAZA_DRESS,
         "kitchen": KITCHEN_DRESS, "kitchenHot": KITCHEN_DRESS, "kitchenLate": KITCHEN_DRESS, "kitchenN": KITCHEN_DRESS,
         "bed": BED_DRESS, "bedHot": BED_DRESS, "bedN": BED_DRESS, "court": COURT_DRESS, "courtHot": COURT_DRESS}

def DINNER(x, z, dish=True, plates=4):
    """the family table: top, cloth, legs, plates, a candle"""
    it = [dict(shape="box", pos=[x, 2.75, z], size=[9, 0.3, 3], color="#a87a48"), dict(shape="box", pos=[x, 2.92, z], size=[8.4, 0.05, 2.4], color="#e8e0d0")]
    for sx in (-4, 4):
        for sz in (-1.2, 1.2): it.append(dict(shape="box", pos=[x + sx, 1.3, z + sz], size=[0.35, 2.6, 0.35], color="#7a5632"))
    for k in range(plates): it.append(dict(shape="cyl", pos=[x - 3.3 + k * 6.6 / max(1, plates - 1), 3.0, z + 0.3], size=[0.6, 0.06], color="#f6f2ea"))
    it += [dict(shape="cyl", pos=[x, 3.35, z - 0.5], size=[0.12, 0.8], color="#f4ecd8"), dict(shape="cyl", pos=[x, 3.82, z - 0.5], size=[0.07, 0.16], color="#ffd060", glow=1.6)]
    if dish: it += [dict(shape="box", pos=[x - 0.2, 3.17, z], size=[1.3, 0.45, 0.9], color="#b0401e"), dict(shape="box", pos=[x - 0.2, 3.42, z], size=[1.15, 0.08, 0.76], color="#e8b040")]
    return it
def LONG_TABLE(z=-3, x0=-26, x1=26, cloth="#f0e8d8", plates=True):
    """the Big Dinner table: one table right across the courtyard"""
    L = x1 - x0; cx = (x0 + x1) / 2
    it = [dict(shape="box", pos=[cx, 2.75, z], size=[L, 0.3, 3], color="#8a5a32"), dict(shape="box", pos=[cx, 2.92, z], size=[L - 0.4, 0.05, 2.6], color=cloth),
          dict(shape="box", pos=[cx, 2.6, z + 1.32], size=[L - 0.4, 0.6, 0.05], color="#c8382c")]
    for k in range(int(L // 6) + 1):
        lx = x0 + 0.5 + k * (L - 1) / int(L // 6)
        it += [dict(shape="box", pos=[lx, 1.3, z - 1.2], size=[0.35, 2.6, 0.35], color="#6a4428"), dict(shape="box", pos=[lx, 1.3, z + 1.2], size=[0.35, 2.6, 0.35], color="#6a4428")]
    if plates:
        for k in range(int(L // 2.6)):
            px = x0 + 1.4 + k * 2.6
            it += [dict(shape="cyl", pos=[px, 3.0, z + 0.2], size=[0.55, 0.06], color="#f8f6f0"), dict(shape="cyl", pos=[px + 0.9, 3.25, z - 0.5], size=[0.2, 0.5], color="#c8d8e8")]
        for k in range(0, int(L // 6)):
            px = x0 + 3 + k * 6
            it += [dict(shape="cyl", pos=[px, 3.35, z - 0.6], size=[0.12, 0.8], color="#f4ecd8"), dict(shape="cyl", pos=[px, 3.82, z - 0.6], size=[0.07, 0.16], color="#ffd060", glow=1.6)]
    return it
def BOWL(x, y, z, rice=True, tipped=False):
    r = dict(rotZ=70) if tipped else {}
    it = [dict(shape="cyl", pos=[x, y + 0.25, z], size=[0.55, 0.5, 0.4], color="#f4f2ee", **r)]
    if rice and not tipped: it.append(dict(shape="cyl", pos=[x, y + 0.52, z], size=[0.5, 0.1], color="#fbf8ec"))
    return it
def RICE(x0, x1, y, z, n=70, seed=3):
    rnd = random.Random(seed)
    return [dict(shape="box", pos=[x0 + rnd.random() * (x1 - x0), y + 0.03, z - 1.0 + rnd.random() * 2.2], size=[0.14, 0.07, 0.09], color="#fbf8ec", rotY=rnd.random() * 180) for _ in range(n)]
def CRUMBS(x0, x1, y, z, n=50, seed=5):
    rnd = random.Random(seed)
    return [dict(shape="box", pos=[x0 + rnd.random() * (x1 - x0), y + 0.04, z - 0.9 + rnd.random() * 2.0], size=[0.16, 0.1, 0.14], color=rnd.choice(["#c8893a", "#e0b070", "#a8682a"]), rotY=rnd.random() * 180) for _ in range(n)]
def BREAD(x, y, z, broken=False):
    if broken: return [dict(shape="box", pos=[x - 0.4, y + 0.25, z], size=[0.6, 0.5, 0.55], color="#c8893a", rotY=20), dict(shape="box", pos=[x + 0.5, y + 0.25, z + 0.1], size=[0.6, 0.5, 0.55], color="#c8893a", rotY=-25),
                           dict(shape="box", pos=[x + 0.25, y + 0.25, z + 0.1], size=[0.06, 0.4, 0.45], color="#f0d8a0", rotY=-25)]
    return [dict(shape="box", pos=[x, y + 0.25, z], size=[1.3, 0.5, 0.6], color="#c8893a"), dict(shape="box", pos=[x, y + 0.52, z], size=[1.1, 0.06, 0.45], color="#a8682a")]
def PUMPKIN(x, y, z, s=1.0, glow=False, yaw=0):
    """the pumpkin with legs: ribbed orange body, green stem, a carved face (lit at night), two stubby legs"""
    ox, oz = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    face = "#ffd060" if glow else "#2a1a10"; g = dict(glow=2.2) if glow else {}
    b = y + 0.5 * s
    it = [dict(shape="box", pos=[x - 0.3 * s * oz, y + 0.25 * s, z + 0.3 * s * ox], size=[0.22 * s, 0.5 * s, 0.22 * s], color="#3a5a22"),
          dict(shape="box", pos=[x + 0.3 * s * oz, y + 0.25 * s, z - 0.3 * s * ox], size=[0.22 * s, 0.5 * s, 0.22 * s], color="#3a5a22"),
          dict(shape="cyl", pos=[x, b + 0.5 * s, z], size=[0.75 * s, 1.0 * s], color="#e8742a", **({"glow": 0.25} if glow else {})),
          dict(shape="cyl", pos=[x - 0.42 * s * oz, b + 0.5 * s, z + 0.42 * s * ox], size=[0.5 * s, 0.94 * s], color="#d8641e"),
          dict(shape="cyl", pos=[x + 0.42 * s * oz, b + 0.5 * s, z - 0.42 * s * ox], size=[0.5 * s, 0.94 * s], color="#d8641e"),
          dict(shape="cyl", pos=[x, b + 1.12 * s, z], size=[0.1 * s, 0.35 * s], color="#4a7a2a")]
    fx, fz = x + 0.74 * s * ox, z + 0.74 * s * oz
    it += [dict(shape="box", pos=[fx - 0.24 * s * oz, b + 0.68 * s, fz + 0.24 * s * ox], size=[0.2 * s, 0.2 * s, 0.06 * s], color=face, rotY=yaw, **g),
           dict(shape="box", pos=[fx + 0.24 * s * oz, b + 0.68 * s, fz - 0.24 * s * ox], size=[0.2 * s, 0.2 * s, 0.06 * s], color=face, rotY=yaw, **g),
           dict(shape="box", pos=[fx, b + 0.36 * s, fz], size=[0.5 * s, 0.12 * s, 0.06 * s], color=face, rotY=yaw, **g)]
    return it
def BED(x, z, blanket="#34a853"):
    return [dict(shape="box", pos=[x, 0.5, z], size=[3.4, 1.0, 6.0], color="#8a5a3a"), dict(shape="box", pos=[x, 1.25, z], size=[3.2, 0.5, 5.8], color="#f4f2ee"),
            dict(shape="box", pos=[x, 1.6, z - 2.3], size=[2.4, 0.4, 1.0], color="#ffffff"), dict(shape="box", pos=[x, 1.4, z + 0.9], size=[3.3, 0.5, 3.8], color=blanket),
            dict(shape="box", pos=[x, 1.8, z - 3.0], size=[3.4, 2.6, 0.3], color="#7a4a2e")]
def SHOEBOX(x, z):
    """Mrs. Bell's house, now the size of a shoebox"""
    return [dict(shape="box", pos=[x, 0.45, z], size=[1.4, 0.9, 1.0], color="#e8d8c0"), dict(shape="box", pos=[x - 0.38, 1.12, z], size=[0.9, 0.1, 1.15], color="#4a6a9a", rotZ=35),
            dict(shape="box", pos=[x + 0.38, 1.12, z], size=[0.9, 0.1, 1.15], color="#4a6a9a", rotZ=-35), dict(shape="box", pos=[x, 0.25, z + 0.51], size=[0.24, 0.4, 0.04], color="#7a4a2e"),
            dict(shape="box", pos=[x - 0.42, 0.55, z + 0.51], size=[0.22, 0.2, 0.04], color="#9ac8e8"), dict(shape="box", pos=[x + 0.42, 0.55, z + 0.51], size=[0.22, 0.2, 0.04], color="#9ac8e8")]
def ICE_SOUP(x, y, z): return [dict(shape="cyl", pos=[x, y + 0.25, z], size=[0.6, 0.5, 0.42], color="#f4f2ee"), dict(shape="box", pos=[x, y + 0.75, z], size=[0.95, 0.8, 0.95], color="#b8e2f0", rotY=15)]
def SOUP(x, y, z): return [dict(shape="cyl", pos=[x, y + 0.25, z], size=[0.6, 0.5, 0.42], color="#f4f2ee"), dict(shape="cyl", pos=[x, y + 0.5, z], size=[0.55, 0.06], color="#d8902a")]
def HELD_SIGN(x, z, y=2.95): return [dict(shape="box", pos=[x, y, z + 1.1], size=[2.6, 1.5, 0.1], color="#f4f2ee"), dict(shape="box", pos=[x, y, z + 1.04], size=[2.8, 1.7, 0.06], color="#5a3a26"),
                             dict(shape="box", pos=[x, y + 0.35, z + 1.17], size=[2.0, 0.18, 0.02], color="#2a2a40"), dict(shape="box", pos=[x - 0.2, y - 0.05, z + 1.17], size=[1.6, 0.18, 0.02], color="#2a2a40"), dict(shape="box", pos=[x, y - 0.45, z + 1.17], size=[1.9, 0.18, 0.02], color="#2a2a40")]
WORKSHOP = stall(-6.4, -9, "#2f8f83", 10) + [dict(shape="box", pos=[5.5, 0.15 + 0.3 * k, -9 - 0.05 * k], size=[5, 0.28, 1.0], color=("#b08050", "#c89060")[k % 2], rotY=4 * k) for k in range(5)] + \
           [dict(shape="box", pos=[6.5, 2.2, -13], size=[4, 0.3, 2.2], color="#c89060"), dict(shape="box", pos=[4.8, 1.0, -12.2], size=[0.3, 2.1, 0.3], color="#8a5a32"), dict(shape="box", pos=[8.2, 1.0, -12.2], size=[0.3, 2.1, 0.3], color="#8a5a32"),
            dict(shape="box", pos=[8.2, 1.0, -13.8], size=[0.3, 2.1, 0.3], color="#8a5a32"), dict(shape="box", pos=[-3.2, 1.6, -6.4], size=[0.25, 0.25, 1.6], color="#6a4a30", rotX=60)]
def STARS(seed=7, n=110):
    """a star field: small glowing blocks far behind the scene (the sky has no stars of its own)"""
    rnd = random.Random(seed); it = []
    for _ in range(n):
        a = math.radians(rnd.uniform(-70, 70)); d = rnd.uniform(220, 320); y = rnd.uniform(35, 190); s = rnd.uniform(0.7, 1.6)
        it.append(dict(shape="box", pos=[math.sin(a) * d, y, -math.cos(a) * d], size=[s, s, s], color="#fff6dc", glow=3.0, rotY=rnd.random() * 90))
    return props(*it)

# ---------------------------------------------------------------- shot builder
def S(id, cue, scene, actors, camera, vfx=(), crowds=(), sound=None, **over):
    dress = over.pop("dress", True)
    vfx = list(vfx) + ([props(*DRESS[scene])] if scene in DRESS and dress else [])
    for i, a in enumerate(actors):
        if a.get("talk") is False: del a["talk"]
        elif "talk" not in a and i == 0 and a["faces"][0]["v"] in TALKERS: a["talk"] = True
    s = {"id": f"{len(shots) + 1:02d}_{id}", "cue": cue, **json.loads(json.dumps(SCENES[scene])), "actors": actors, "camera": camera}
    if vfx: s["vfx"] = list(vfx)
    crowds = [dict(c) for c in crowds]
    by_area = {}
    for c in crowds: by_area.setdefault(tuple(c["area"]), []).append(c)
    for area, cs in by_area.items():          # crowds sharing one rectangle get side-by-side strips instead
        if len(cs) > 1:
            x0, z0, x1, z1 = area; wdt = (x1 - x0) / len(cs)
            for k, c in enumerate(cs): c["area"] = [x0 + k * wdt, z0, x0 + (k + 1) * wdt - 0.5, z1]
    keep = []
    for a in actors:                          # every actor, along their whole walk
        pts = [a["pos"]] + [q["pos"] for q in a.get("path", [])] + ([a["to"]] if "to" in a else [])
        for q0, q1 in zip(pts, pts[1:] + pts[-1:]):
            for k in range(4): keep.append([q0[0] + (q1[0] - q0[0]) * k / 4, q0[1] + (q1[1] - q0[1]) * k / 4, 2.2])
    for v in vfx:                             # stalls, barrels, crates, tables standing on the ground
        if v["type"] != "props": continue
        for it in v["items"]:
            sz = it["size"]; h = sz[1] if it["shape"] == "box" else sz[-1] if len(sz) == 2 else sz[1]
            foot = max(sz[0], sz[2]) if it["shape"] == "box" else sz[0] * 2
            if it["pos"][1] - h / 2 < 0.4 and h >= 0.5 and foot >= 0.8: keep.append([it["pos"][0], it["pos"][2], foot / 2 + 0.3])
    for c in crowds:
        x0, z0, x1, z1 = c["area"]; near = [k for k in keep if x0 - k[2] - 3 < k[0] < x1 + k[2] + 3 and z0 - k[2] - 3 < k[1] < z1 + k[2] + 3]
        if near: c["keepOut"] = [[round(q, 2) for q in k] for k in near]
    if crowds: s["crowds"] = crowds
    keys = camera["keys"]
    if len(shots) % 4 == 2 and keys[0].get("u") == 0 and "shake" not in camera and scene not in ("aerial",) and len(keys) == 2:
        t0 = keys[0]["target"]; side = 8 if len(shots) % 8 == 2 else -8
        camera["keys"] = [{"f": -1, "pos": keys[0]["pos"], "target": [t0[0] + side, t0[1], t0[2]]}, {"f": 4, "pos": keys[0]["pos"], "target": t0, "ease": "easeOutCubic"}, keys[1]]
        if sound is None and not any(x["type"] == "transition" for x in MANUAL_SFX.get(cue, [])): s["sound"] = "whoosh"
    if sound: s["sound"] = sound
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(s.get(k), dict): s[k] = {**s[k], **v}
        else: s[k] = v
    if scene in ("courtHot", "kitchenHot", "bedHot"):
        for v in s.get("vfx", []):
            if v["type"] != "props": continue
            for it in v["items"]:
                if it.get("color") == "#ffd060": it["color"] = "#3a3028"; it.pop("glow", None)
                elif it.get("color") in ("#f0e8d8", "#e8e0d0"): it["color"] = "#d2c2a2"
                elif it.get("color") in ("#f8f6f0", "#f6f2ea"): it["color"] = "#e2dccc"
    sfx = list(MANUAL_SFX.get(cue, []))
    if s.get("sound") == "whoosh":   # the user's pack instead of the synthesised whoosh, alternating; a place change gets 'transition' only
        del s["sound"]
        if not any(x["type"] == "transition" for x in sfx): sfx.append({"type": ("whoosh_air", "whoosh_short")[WHOOSH[0] % 2], "at": 0}); WHOOSH[0] += 1
    sfx = [x for x in sfx if os.path.exists(os.path.join(HERE, "..", "..", "sfx", x["type"] + ".wav"))]
    if sfx: s["sfx"] = sfx
    shots.append(s)
T = lambda: {"type": "transition", "at": 0}
E = lambda t, w=None, g=0, **k: dict({"type": t, **({"word": w} if w is not None else {"at": 0}), **({"gain": g} if g else {})}, **k)
CRICKETS = lambda g=-8: {"type": "crickets", "at": 0, "dur": "shot", "gain": g}
TICK = {"type": "clock_tick", "at": 0, "dur": "shot", "gain": -5}
MANUAL_SFX = {   # by the shot's cue word (see sfx/usage.md for the user's pack rules)
    3: [E("cutlery_clink", 7, -8)], 12: [E("pop_soft_in")], 23: [E("ice_crack", 28)], 29: [T()], 36: [E("bell_pop", 42)],
    43: [T(), E("click", 46)], 55: [T(), E("cutlery_clink", 57, -9)], 60: [E("click")],
    66: [T(), CRICKETS(-14)], 74: [CRICKETS(-14), E("riser", 78, lead=1.84), E("creak", 78)],
    82: [T(), E("pop_c"), E("chewing", 88, -2)], 90: [E("chewing", 93, -4)], 105: [E("chewing", 106, -2)],
    109: [T(), E("pop_b", 114)], 118: [E("bell_pop", 119)], 120: [E("loading_soft", 122, -4), CRICKETS(-14)],
    126: [T(), {"type": "crowd_cheer", "at": 0, "dur": "shot", "gain": -12}], 132: [E("pop_c", 133)], 140: [E("pop_soft")],
    142: [T()], 155: [E("click", 155)],
    159: [T(), E("riser_burst", 162, lead=2.31)], 164: [E("cutlery_clink", 170, -9)], 175: [E("chewing", 179, -5)],
    181: [E("rice_spill", 182)], 190: [E("whoosh_quick", 191)],
    213: [E("riser_fear", lead=7.15), E("crowd_gasp", None, 2)],
    215: [T(), E("rooster", None, -4)], 221: [TICK], 225: [TICK], 228: [TICK], 230: [TICK], 234: [E("rooster", 235, -2)],
    238: [T()], 276: [E("riser", lead=1.84), E("camera_shutter")], 280: [E("cutlery_clink", None, -6)], 284: [E("chewing")],
    286: [T()], 290: [E("riser_burst", 294, lead=2.31)], 298: [E("creak", None, -4)], 301: [T(), E("rice_spill", None, -4)], 306: [E("creak", 311, -4)],
    323: [E("pop_soft_in"), E("pop_c", 324)], 325: [E("chewing", 328)], 333: [E("chewing", 334, -4)],
    337: [T(), E("bell_pop", 342)], 352: [E("pop_b"), E("pop_soft", 356)], 358: [E("pop_soft", 361)], 362: [E("whoosh_quick", 362)],
    373: [E("riser", lead=1.84), E("creak", None, 3)],
    374: [T(), CRICKETS(-6)], 379: [CRICKETS(-6), E("pop_soft_in")], 381: [CRICKETS(-7)], 390: [CRICKETS(-8)], 392: [CRICKETS(-8)], 395: [CRICKETS(-8)],
    401: [CRICKETS(-9), E("bell_pop", 406)], 407: [T(), E("chewing", 412, -3), E("cutlery_clink", 414, -6)], 415: [E("chewing", 417)],
    419: [T(), CRICKETS(-14)], 424: [CRICKETS(-14), E("bell_pop", 427)],
}
WHOOSH = [0]
L = lambda w: fr(w)   # absolute frame of a word
rel = lambda w, cue: fr(w) - fr(cue)

# common stagings
FAM = lambda faces_me=(), faces_mom=(), me_face="deadpan", mom_face="deadpan", **kw: [A("me", 1.4, -6, 0, me_face, faces_me, talk=False), A("mom", -2.0, -6, 0, mom_face, faces_mom, talk=False)]
COURT_CROWD = lambda mood="calm", seed=3, gap=4.5: [crowd([-24, -11.5, -gap, -5.8], 18, "fire", 0, 0, seed, mood=mood), crowd([gap, -11.5, 24, -5.8], 18, "water", 0, 0, seed + 1, mood=mood),
                                                    crowd([-24, -19, 24, -12], 40, "fire", 0, 0, seed + 2, mood=mood)]
TABLE_Z = -3.0
CT = lambda **kw: props(*LONG_TABLE(TABLE_Z, **kw))
HOTFIELD = None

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

# ================================================================ 2026-12-03 remake: the approved modern coastal town ("suburb" set)
# Every old place is a spot of one town, moved to the shot origin by setParams anchor/rot (see src/engine/sets/suburb.ts).
DECK = 0.6
SIGN = ["IN THIS TOWN,", "YOUR HAIR TURNS WHITE", "WHEN YOU BREAK A PROMISE."]
NIGHT_SUB = dict(NIGHT_L, sky={"top": "#0c1430", "horizon": "#2a3a6a", "gradientHeight": 0.5, "haze": "#3a4a7a", "hazeHeight": 0.06, "cloudLight": "#5a6a9a", "cloudDark": "#1a2040", "cloudCover": 0.25, "cloudScale": 1.3, "cloudSeed": 5},
                 fog={"color": "#1a2448", "density": 0.003})
def SUB(anchor, rot, night=False, lo=None, look=None, focus=(0, 0, -8), extent=44, **k):
    return dict(set="suburb", setParams={"anchor": list(anchor), "rot": rot, "night": night, **k}, look=look or ("NIGHT_EMBER" if night else "DAY_SUN"),
                lookOverrides=lo if lo is not None else (NIGHT_SUB if night else FOG), shadow={"focus": list(focus), "extent": extent})
STREET_A, ASH_A, BANK_A, PLAZA_A, HALL_A, PIER_A = ([-46, -4], 90), ([187, 70], 0), ([0, -6], 0), ([178, 20], 90), ([107, -14], 0), ([202, -20], 90)
SCENES.update({
    "street": SUB(*STREET_A), "streetHot": SUB(*STREET_A, lo=HOT), "night": SUB(*STREET_A, night=True),
    "wstreet": SUB(*ASH_A), "wstreetN": SUB(*ASH_A, night=True), "bank": SUB(*BANK_A),
    "plaza": SUB(*PLAZA_A, lo=SCENES["plaza"]["lookOverrides"], look="DAY_COOL", focus=(0, 0, -4), extent=30, sign=SIGN),
    "plazaHot": SUB(*PLAZA_A, lo=HOT, look="DAY_COOL", focus=(0, 0, -4), extent=30, sign=SIGN),
    "courtDay": SUB(*HALL_A, focus=(0, 0, -8), extent=50),
    "pier": SUB(*PIER_A, focus=(0, 0, -30), extent=50), "pierN": SUB(*PIER_A, night=True, focus=(0, 0, -30), extent=50),
    "aerial": SUB([0, 0], 0, lo=dict(FOG, fog={"color": "#cfdcf2", "density": 0.0009}), focus=(120, 0, 0), extent=300, sign=SIGN),
})
DRESS = {"wstreet": NETS, "wstreetN": NETS}
def PIER_DRESS(night, lamp=False, ferry_z=None, hat_in_sea=False):
    it = []
    if ferry_z is not None:
        it += [dict(shape="box", pos=[9, -0.4, ferry_z], size=[5, 2.2, 16], color="#2c4a78"), dict(shape="box", pos=[9, 0.9, ferry_z], size=[5.2, 0.3, 16.2], color="#e8e0cc"),
               dict(shape="box", pos=[9, 2.6, ferry_z + 2], size=[4, 3, 6], color="#f2efe6"), dict(shape="cyl", pos=[9, 5.1, ferry_z + 4], size=[0.5, 2], color="#c0392b")]
    if hat_in_sea: it += [dict(shape="cyl", pos=[6.5, -0.95, -44], size=[0.6, 1.3], color="#5a2a78", rotZ=90), dict(shape="cyl", pos=[6.5, -1.05, -44], size=[1.05, 0.08], color="#5a2a78")]
    return [props(*it)] if it else []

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
    if cam == "C02": return "aerial", [], ([30, 0, -10], [300, 62, 75]), [], []
    if cam == "C12": return "aerial", [], ([60, 0, -20], [-160, 70, 90]), [], []
    if cam == "C20": return "street", [act("townieA", 1, -10, 0, line)], ([0.5, 0, -12], [0.55, D(34), -11.95]), [], towncrowd(line, 5)
    if cam == "C03": return "street", [], ([0, 2, -16], [14, D(22), D(14)]), [], towncrowd(line, 6)
    if cam == "C19": return "street", [act("townieB", 2, -8, -15, line, clips=[("pointUp", LSTART[line])] if line in (42, 43) else ())], ([1, 3.6, -14], [5, 4.6, D(6)]), [], towncrowd(line, 7)
    if cam == "SQ-HAIR": t, p = cc(0, -6, 0, dist=D(6), h=5.4, ty=5.2); return "street", [act("townieA", 0, -6, 0, line)], (t, p), [], towncrowd(line, 8)
    if cam == "SQ-PAIR":
        sc = "night" if night else "street"; a = [act("townieA", -1.6, -6, 25, line), act("me" if line == 54 else "townieB", 1.6, -6, -25, line)]
        t, p = mc(0, -6, 0, side=0.5, dist=D(10)); return sc, a, (t, p), [], towncrowd(line, 9)
    if cam == "C04": t, p = mc(0, -6, 0, side=-3, dist=D(12)); return "bank", [act("abernathy", 0, -6, 15, line), act("townieA", 3.5, -4, -60, line)], (t, p), [], []
    if cam == "ABER-CU": t, p = cc(0, -6, 0, dist=D(7.6)); return "bank", [act("abernathy", 0, -6, 10, line, clips=[("wave", LSTART[line] + 1)] if line == 6 else ())], (t, p), [], []
    if cam == "C05": t, p = mc(-4.5, -7, 0, side=2, dist=D(11)); return "street", [act("penrose", -6, -8, 25, line), act("townieB", -3, -6.5, -70, line, clips=[("reachForward", LSTART[line])] if line == 7 else ())], (t, p), [], towncrowd(line, 10)
    if cam == "BAKE-LOW": return "street", [act("penrose", -6, -8, 25, line)], ([-14, 7, -16], [-2, 2.2, D(6)]), [], towncrowd(line, 11)
    if cam == "ROOF": return "street", [], ([30, 16, -34], [0, 7, D(-10)]), [], towncrowd(line, 15)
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
    if cam == "C22": return sc, [], ([6.5, -0.8, -44], [10.5, 1.4, D(-47.5)]), dress + [STEAM((6.5, -0.8, -44), 6, 1.4, "#ffffff", 0.45)], []
    if cam == "C23": return sc, [sable_a()], ([0, 3, -32], [8, 10, D(-2)]), dress, piercrowd(line)
    if cam == "MAINLAND": return sc, [], ([0, 3, -200], [0, 3.5, -48 + (1 - k) * 20]), dress, []
    if cam == "HAT":
        hat = [dict(shape="cyl", pos=[0, 4.2, -43.6], size=[0.6, 1.3], color="#5a2a78"), dict(shape="cyl", pos=[0, 3.6, -43.6], size=[1.05, 0.08], color="#5a2a78"), dict(shape="cyl", pos=[0, 3.75, -43.6], size=[0.62, 0.18], color="#d8b040")]
        return sc, [act("me", -1.3, -42, 160, line, y=y, clips=[("reachForward", -990)]), act("sable", 1.3, -45, -20, line, y=y, clips=[("reachForward", -990)])], ([0, 3.9, -43.6], [2, 4.2, D(-37.5)]), dress + [props(*hat)], []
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

GEST = ["handUpQuick", "shrugOut", "pointUp"]   # no reachForward: at a table the arm goes through the top
for i, s in enumerate(shots):
    if s["id"].endswith(("nothing2", "nothing3")): s["sound"] = "hit"
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    for a in s["actors"]:
        if a.get("talk") and not a.get("clips") and nxt - s["cue"] >= 3 and fr(nxt) - fr(s["cue"]) >= 36:
            a["clips"] = [{"clip": GEST[i % len(GEST)], "word": s["cue"] + 1}]

# every face must stay alive: an actor left on one expression gets a second one half-way through the shot
for i, s in enumerate(shots):
    nxt = shots[i + 1]["cue"] if i + 1 < len(shots) else len(W) - 1
    if fr(nxt) - fr(s["cue"]) < 34 or nxt - s["cue"] < 2: continue
    for a in s["actors"]:
        if len(a["faces"]) == 1 and a["faces"][0]["v"] in PAIR:
            a["faces"].append({"word": s["cue"] + (nxt - s["cue"] + 1) // 2, "v": PAIR[a["faces"][0]["v"]]})
            if nxt - s["cue"] >= 6: a["faces"].append({"word": nxt - 1, "v": a["faces"][0]["v"]})

import re as _re2
for s_ in shots:
    if s_.get("set") == "suburb" and s_["setParams"].get("anchor") == list(PIER_A[0]):
        ln = int(_re2.match(r"\d+_L(\d+)_", s_["id"]).group(1)); s_["setParams"]["lamp"] = bool(s_["setParams"]["night"] and ln >= 62)
story = {"audio": "audio/hair-promise.wav", "names": ["Mr", "Mrs", "Abernathy", "Penrose", "Tuttle", "Tuttles", "Sable", "Sables", "Gran", "Grans", "Mom", "Ash", "Lane", "Mister", "Mayor", "Friday", "Saturday", "Sunday", "Monday"], "sfx": ["Splash"], "endHoldFrames": 32, "width": 1080, "height": 1440, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
