"""Writes story.json for 'Dinner Wishes Come True'. Shots are listed in order with the word index they start on.
usage: python projects/dinner-wishes/make_story.py   (run from the studio folder)"""
import json, os, math, random

HERE = os.path.dirname(os.path.abspath(__file__))
W = json.load(open(os.path.join(HERE, "words.json"), encoding="utf-8"))["words"]
fr = lambda i: round(W[i]["t"] * 30)
shots = []

# ---------------------------------------------------------------- looks
BLUE_SKY = {"top": "#4f86d8", "horizon": "#b4d2f4", "gradientHeight": 0.5, "haze": "#e2edf9", "hazeHeight": 0.06, "cloudLight": "#ffffff", "cloudDark": "#aebcd8", "cloudCover": 0.36, "cloudScale": 1.3, "cloudSeed": 5}
DAY_POST = {"toneMapping": "none", "exposure": 1.0, "bloom": {"strength": 0.3, "radius": 0.6, "threshold": 0.92}, "ao": {"radius": 1.2, "intensity": 1.0}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1, 1, 1], "gamma": 1, "vignette": 0}}
FOG = {"sky": BLUE_SKY, "fog": {"color": "#cfdcf2", "density": 0.0036}, "post": DAY_POST,
       "lights": {"hemi": {"sky": "#dfe6ff", "ground": "#9a948c", "intensity": 0.95}, "key": {"color": "#fff0d8", "intensity": 3.2, "from": [0.55, 0.62, 0.6], "shadow": True}}}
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
NIGHT_POST = {"toneMapping": "none", "exposure": 1, "bloom": {"strength": 0.4, "radius": 0.8, "threshold": 0.9}, "ao": {"radius": 1.5, "intensity": 1}, "grade": {"saturation": 1.05, "contrast": 1.0, "lift": [0, 0, 0], "gain": [1.0, 0.98, 1.0], "gamma": 1, "vignette": 0}}
NIGHT_L = {"post": NIGHT_POST, "lights": {"hemi": {"sky": "#7a6a90", "ground": "#2a2030", "intensity": 1.45}, "key": {"color": "#ffe6d0", "intensity": 2.6, "from": [0.35, 0.6, 0.8], "shadow": True}}}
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

# ================================================================ A. the law (0-60)
S("world", 0, "aerial", [], cam([0, 0, -320], [0, 190, 40], push=0.2), sound="whoosh")
S("dinner", 3, "kitchen", FAM(faces_me=[(9, "blank")]), cam([0, 4.0, -6], [0.6, 4.7, 8.2], push=0.14), vfx=[props(*DINNER(0, -3.4))])
S("yousee", 12, "kitchen", [A("oaks", -1.0, -6, 0, "dotSmile", faces=[(14, "neutralTalk")], look=[0.02, 0.04])], cam([-1, 4.1, -6], [2.2, 4.6, 6.5], push=0.15), vfx=[props(*DINNER(0, -3.4, dish=False), *SOUP(-1.0, 2.92, -3.0)), STEAM((-1.0, 3.6, -3.0))])
S("cold", 16, "kitchen", [A("oaks", -1.0, -6, 0, "worried", faces=[(19, "neutralTalk"), (22, "worried")], look=[0, 0.05])], close(-1.0, -6, side=1.0), vfx=[props(*DINNER(0, -3.4, dish=False), *SOUP(-1.0, 2.92, -3.0))])
S("ice", 23, "kitchenHot", [A("oaks", -1.0, -6, 0, "worried", faces=[(28, "hollowShock")], look=[0, 0.05], talk=False)], cam([-1, 3.6, -4], [0.6, 5.4, 3.2], push=0.12, shake=IMPACT(rel(28, 23))),
  vfx=[props(*DINNER(0, -3.4, dish=False), *ICE_SOUP(-1.0, 2.92, -3.0))], sound=None)
S("bell", 29, "wstreet", [A("bell", 0.5, -6, None, "neutralTalk", faces=[(33, "worried")], clips=[WALK, ("shrugOut", 34)], **walk_in((4.5, -11), (0.5, -6), face=15))], track([3.5, 3.9, -10], [0.5, 4.4, 1.5], [-2.5, 0, 3.6]), crowds=TOWN(2))
S("shoebox", 36, "wstreet", [A("bell", -1.4, -6, 25, "blank", faces=[(42, "hollowShock")], look=[0.03, 0.05], talk=False)], cam([0.2, 2.7, -5.6], [2.8, 1.9, 5.0], push=0.1, shake=IMPACT(rel(42, 36))),
  vfx=[props(*SHOEBOX(0.6, -5.4))], crowds=TOWN(2), sound="hit")
S("rule", 43, "plaza", [A("teacher", -1.2, -10, -25, "angryTalk", clips=[("pointUp", 45)])], cam([-3.2, 4.2, -11], [1.6, 4.8, 4.5], push=0.2, whip=8), setParams={"sign": SIGN_NEAR},
  crowds=[crowd([-12, -3, -3, 3], 12, "water", 30, 0, 4), crowd([4, 0, 12, 4], 8, "fire", -30, 0, 5)], sound="whoosh")
S("never", 48, "plaza", [A("teacher", -1.2, -10, -10, "angryTalk", faces=[(51, "angryFrown"), (53, "angryTalk")], clips=[("handUpQuick", 51)])], med(-1.2, -10, side=3, push=0.22), setParams={"sign": SIGN_NEAR})
S("notalk", 55, "kitchen", [A("grandpa", -3.6, -6, 0, "deadpan", talk=False), A("mom", -1.2, -6, 0, "deadpan", look=[0.04, 0], talk=False), A("me", 1.2, -6, 0, "deadpan", look=[-0.04, 0], talk=False)],
  cam([-1.2, 3.9, -6], [-0.4, 4.8, 9.5], push=0.18), vfx=[props(*DINNER(-1.2, -3.4))])
S("ever", 60, "kitchen", [A("me", 1.2, -6, 0, "deadpan", look=[-0.05, 0], talk=False)], close(1.2, -6, side=-1.2), vfx=[props(*DINNER(-1.2, -3.4))])

# ================================================================ B. the weird part (61-82)
S("weird", 61, "plaza", [A("me", 0, 0, 10, "smug", clips=[("shrugOut", 63)])], med(0, 0, whip=9, push=0.22), crowds=[crowd([-12, -14, 12, -6], 14, "water", 0, 0, 7)], sound="whoosh")
S("tables", 66, "kitchenN", [], cam([0, 2.9, -3.4], [3.5, 3.6, 4.2], push=0.25, pan=[-1, 3.1, -3.4]), vfx=[props(*DINNER(0, -3.4, plates=0, dish=False))])
S("creak", 74, "kitchenN", [A("me", 3.6, -7.2, -35, "worried", faces=[(78, "hollowShock")], look=[-0.05, 0.03], talk=False)], cam([1.0, 3.3, -4.6], [-3.8, 2.4, 4.2], push=0.18, shake=TREMBLE(rel(78, 74), 18)),
  vfx=[props(*DINNER(0, -3.4, plates=0, dish=False))])

# ================================================================ C. the narrator (82-158)
S("me", 82, "kitchen", [A("me", 1.2, -6, 0, "bigHappy")], med(1.2, -6, side=-2, push=0.22), vfx=[props(*DINNER(0, -3.4), *BOWL(1.2, 2.92, -3.0))])
S("full", 84, "kitchen", [A("me", 1.2, -6, 0, "laugh", faces=[(87, "bigHappy")])], close(1.2, -6, side=1.2), vfx=[props(*DINNER(0, -3.4), *BOWL(1.2, 2.92, -3.0))])
S("goat", 90, "kitchen", [A("mom", -2.6, -6, 25, "angryTalk", faces=[(95, "disgust")], clips=[("pointUp", 93)]), A("me", 1.6, -6, -10, "bigHappy", look=[-0.05, 0], talk=False)],
  cam([-0.4, 4.0, -6], [0.2, 4.7, 7.8], push=0.15), vfx=[props(*DINNER(0, -3.4), *RICE(0.4, 2.8, 2.92, -3.4, 30))])
S("puppy", 97, "kitchen", [A("me", 1.2, -6, 0, "neutralTalk", faces=[(101, "bigHappy")])], med(1.2, -6, side=2.5, push=0.22), vfx=[props(*DINNER(0, -3.4), *BOWL(1.2, 2.92, -3.0))])
S("wamp", 105, "kitchen", [A("me", 1.2, -6, 0, "eyesClosedTalk", faces=[(106, "neutralTalk"), (108, "laugh")])], close(1.2, -6, side=-1.0), vfx=[props(*DINNER(0, -3.4), *BOWL(1.2, 2.92, -3.0))])
S("pumpkin", 109, "bed", [A("me", 2.4, -4.6, -40, "blank", faces=[(114, "hollowShock")], look=[-0.05, 0.03], talk=False)], cam([0.4, 2.8, -5.6], [4.8, 4.8, 5.4], push=0.15, shake=IMPACT(rel(114, 109))),
  vfx=[props(*BED(-1.2, -6.0), *PUMPKIN(-1.2, 1.5, -5.4, 1.0, yaw=20))], sound="hit")
S("legs", 118, "bed", [], cam([-1.2, 1.9, -5.4], [0.4, 1.9, -1.2], push=0.05), vfx=[props(*BED(-1.2, -6.0), *PUMPKIN(-1.2, 1.5, -5.4, 1.0, yaw=20))])
S("glows", 120, "bedN", [A("me", 2.4, -4.6, -40, "deadpan", faces=[(122, "blank")], look=[-0.05, 0.03], talk=False)], cam([0.4, 2.8, -5.6], [4.8, 4.8, 5.4], push=0.18),
  vfx=[props(*BED(-1.2, -6.0), *PUMPKIN(-1.2, 1.5, -5.4, 1.0, glow=True, yaw=20))])
S("school", 126, "plaza", [A("me", 0, 0, None, "deadpan", clips=[WALK], talk=False, **walk_in((-5.5, 2.5), (0, 0), 0.6, face=5)), A("tobi", 4.4, -2.5, -35, "laugh", clips=[("pointUp", 129)])], track([-2.5, 3.9, 0], [-4.5, 4.4, 13.5], [3.5, 0, -0.5]),
  crowds=[crowd([-13, -12, 13, -5], 22, "water", 0, 0.5, 8, mood="cheer"), crowd([-13, -12, 13, -5], 12, "fire", 0, 0.5, 9, mood="cheer")], sound="whoosh")
S("tobi", 132, "plaza", [A("tobi", 0, 0, -10, "smug", faces=[(134, "laugh")], clips=[("handUpQuick", 133)])], med(0, 0, push=0.22, whip=9), crowds=[crowd([-13, -14, 13, -6], 16, "fire", 0, 0.3, 10)])
S("brave", 135, "plaza", [A("tobi", 0, 0, -10, "smug", clips=[("shrugOut", 137)])], close(0, 0, side=-1.4))
S("hesays", 140, "plaza", [A("tobi", 0, 0, -10, "nervous", look=[0.04, -0.03], talk=False)], cam([0, 4.6, 0], [0.8, 3.8, 6.2], push=0.05), sound=None)
S("grandpa", 142, "wstreet", [A("grandpa", 0, -6, 15, "dotSmile", faces=[(145, "neutralTalk")], clips=[("presentPlate", 144)])], med(0, -6, side=3.5, push=0.22, whip=-8), vfx=[props(*WORKSHOP)], crowds=TOWN(11, z0=-80, z1=-24), dress=False, sound="whoosh")
S("onething", 149, "wstreet", [A("grandpa", 0, -6, 15, "neutralTalk", clips=[("pointUp", 151)])], close(0, -6, side=1.4), vfx=[props(*WORKSHOP)], dress=False)
S("feedfirst", 155, "wstreet", [A("grandpa", 0, -6, 15, "eyesClosedTalk", faces=[(156, "dotSmile")], clips=[HELD("pointUp")])], close(0, -6, side=-1.2, dist=7.6), vfx=[props(*WORKSHOP)], dress=False)

# ================================================================ D. the turn: the Big Dinner (159-215)
S("bigdinner", 159, "court", [], cam([0, 3.2, -6], [0.5, 4.2, 2.0], to=[4, 14, 34], push=0), vfx=[CT()], crowds=COURT_CROWD(gap=0.5) , sound="whoosh")
S("onceayear", 164, "court", [A("mayor", 0, -5.6, 0, "dotSmile", talk=False)], cam([-6, 3.6, -5], [24, 7, 10], push=0.15), vfx=[CT()], crowds=COURT_CROWD())
S("longtable", 170, "court", [], cam([0, 3.2, -3], [-30, 5.2, 0.5], push=0.12, pan=[12, 3.2, -3]), vfx=[CT()], crowds=COURT_CROWD(gap=0.5))
S("sat", 175, "court", [A("me", -1.6, -5.6, 5, "bigHappy", faces=[(179, "laugh")], talk=False), A("tobi", 1.6, -5.6, -5, "deadpan", look=[-0.05, 0], talk=False)],
  cam([0, 3.9, -5.6], [0.4, 4.6, 7.6], push=0.15), vfx=[CT(), props(*BOWL(-1.6, 2.92, -3.0))], crowds=COURT_CROWD())
S("spilled", 181, "court", [A("me", -1.6, -5.6, 5, "bigHappy", faces=[(183, "hollowShock")], clips=[("presentPlate", 181)], talk=False)],
  cam([-0.4, 3.0, -3.0], [2.6, 5.6, 3.2], push=0.12, shake=IMPACT(rel(183, 181))), vfx=[CT(), props(*BOWL(-1.0, 2.92, -3.0, tipped=True), *RICE(-0.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD(), sound="hit")
S("allofit", 187, "court", [A("tobi", 1.6, -5.6, -5, "disgust", look=[-0.05, 0.05], talk=False)], close(1.6, -5.6, side=1.0), vfx=[CT(), props(*RICE(-1.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD())
S("jumped", 190, "court", [A("tobi", 1.6, -6.4, 0, "grittedAngry", faces=[(193, "angryFrown")], clips=[("armsUp", 191)], talk=False)],
  cam([1.6, 3.7, -6.4], [2.6, 2.3, 3.6], push=0.15), vfx=[CT(), props(*RICE(-1.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD())
S("sunset", 195, "court", [A("tobi", 1.6, -6.4, 0, "angryFrown", faces=[(199, "grittedAngry")], talk=False)], cam([1.6, 4.0, -6.4], [2.6, 3.4, 1.6], push=0.05), vfx=[CT()], crowds=COURT_CROWD())
S("shouted", 202, "court", [A("tobi", 1.6, -6.4, 0, "angryTalk", faces=[(205, "scream")], clips=[("pointUp", 205)])], med(1.6, -6.4, side=-2, dist=11, push=0.25), vfx=[CT(), props(*RICE(-1.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD())
S("wish", 208, "court", [A("tobi", 1.6, -6.4, 0, "scream", clips=[HELD("pointUp")])], close(1.6, -6.4, side=-1.0, dist=7.6, shake=TREMBLE(rel(211, 208), 20)), vfx=[CT()], crowds=COURT_CROWD())
S("nobody", 213, "court", [A("mayor", -6, -5.6, 10, "hollowShock", talk=False), A("me", -1.6, -5.6, 15, "hollowShock", talk=False), A("tobi", 1.6, -6.4, 0, "blank", talk=False)],
  wide(-1, -7, side=4, dist=22, h=6.5, ty=4.2, push=0.18), vfx=[CT(), props(*RICE(-1.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD("stunned"), sound="hit")

# ================================================================ E. the endless day (215-269)
S("sunup", 215, "streetHot", [], cam([2, 5, -20], [4, 3.2, 10], push=0.1, pan=[3, 20, -80]), crowds=TOWN(12, mood="calm", walk=0.3), sound="whoosh")
S("stayed", 221, "streetHot", [A("oaks", 0, -14, None, "worried", look=[0, -0.05], clips=[WALK], to=[0, -7], talk=False)], track([0, 3.9, -14], [-3, 4.4, -2.5], [0, 0, 7]), crowds=TOWN(12, mood="worried", walk=0.2))
S("oneday", 225, "kitchenHot", [A("me", 1.2, -6, 0, "deadpan", look=[-0.05, -0.03], talk=False), A("mom", -2.0, -6, 10, "worried", talk=False)], cam([-0.4, 4.0, -6], [0.2, 4.7, 7.8], push=0.15), vfx=[props(*DINNER(0, -3.4, plates=0, dish=False))])
S("five", 228, "plazaHot", [A("teacher", 0, 0, 5, "deadpan", look=[0, -0.05], talk=False)], med(0, 0, side=3, push=0.25), crowds=[crowd([-13, -12, 13, -4], 18, "water", 0, 0, 11, mood="worried")])
S("ten", 230, "streetHot", [], wide(0, -16, side=8, dist=34, h=10, push=0.2), crowds=TOWN(13, mood="stunned", walk=0.15))
S("slept", 232, "bedHot", [A("me", 1.6, -4.2, -20, "deadpan", faces=[(233, "blank")], talk=False)], close(1.6, -4.2, side=-1.4), vfx=[props(*BED(-1.8, -6.0), *PUMPKIN(-1.8, 1.5, -5.6, 1.0, yaw=20))])
S("roosters", 234, "streetHot", [A("oaks", -2, -6, 20, "deadpan", talk=False), A("bell", 2.2, -6.5, -20, "deadpan", faces=[(236, "blank")], talk=False)], med(0, -6, side=2, dist=13, push=0.2), crowds=TOWN(14, mood="stunned", walk=0.1))
S("fix", 238, "courtHot", [A("mayor", 0, -5.6, 0, "worried", talk=False)], wide(0, -7, side=-5, dist=24, h=7.5, ty=4.2, push=0.2, whip=8), vfx=[CT()], crowds=COURT_CROWD("worried"), sound="whoosh")
S("speech", 245, "courtHot", [A("mayor", 0, -5.6, 0, "bigHappy", faces=[(250, "angryTalk")], clips=[("armsUp", 247)])], med(0, -5.6, side=2.5, push=0.22), vfx=[CT()], crowds=COURT_CROWD("calm"))
S("nothing1", 253, "courtHot", [A("mayor", 0, -5.6, 0, "deadpan", clips=[HELD("armsUp")], look=[0, -0.05], talk=False)], med(0, -5.6, side=-2.5, ty=4.1, h=4.6, dist=12.5, push=0.2), vfx=[CT()], crowds=COURT_CROWD("worried"), sound="hit")
S("teacher", 254, "courtHot", [A("teacher", -6, -5.6, 5, "neutralTalk", faces=[(258, "bigHappy")])], med(-6, -5.6, side=-2.5, push=0.22, whip=-8), vfx=[CT(), props(*HELD_SIGN(-6, -5.6))], crowds=COURT_CROWD(), sound="whoosh")
S("nothing2", 262, "courtHot", [A("teacher", -6, -5.6, 5, "deadpan", look=[0, -0.05], talk=False)], close(-6, -5.6, side=1.2), vfx=[CT(), props(*HELD_SIGN(-6, -5.6))], crowds=COURT_CROWD())
S("sorry", 263, "courtHot", [A("tobi", 1.6, -5.6, -5, "worried", faces=[(266, "nervous")])], close(1.6, -5.6, side=-1.2), vfx=[CT()], crowds=COURT_CROWD())
S("nothing3", 268, "courtHot", [A("tobi", 1.6, -5.6, -5, "blank", look=[0, -0.05], talk=False)], close(1.6, -5.6, side=1.0), vfx=[CT()], crowds=COURT_CROWD("worried"))

# ================================================================ F. the reframe (269-314)
NEAT = lambda: props(*LONG_TABLE(TABLE_Z))
S("looked", 269, "courtHot", [A("me", -1.6, -5.6, 5, "worried", look=[0.02, 0.05], faces=[(272, "blank")], talk=False)], med(-1.6, -5.6, side=-2.5, push=0.22), vfx=[CT()], crowds=COURT_CROWD())
S("spotless", 276, "courtHot", [], cam([4, 2.9, -3.0], [4.6, 9.5, 0.6], push=0.12), vfx=[CT()], sound="hit")
S("crumb", 277, "courtHot", [], cam([-6, 3.0, -3.0], [-1, 5.0, 3.5], push=0.15, pan=[-12, 3.0, -3]), vfx=[CT()], crowds=COURT_CROWD())
S("neatly", 280, "courtHot", [A("bell", -4.2, -5.6, 0, "happyArcs", talk=False), A("oaks", 4.2, -5.6, 0, "happyArcs", talk=False), A("mayor", 0, -5.6, 0, "dotSmile", talk=False)],
  med(0, -5.6, side=1, dist=15, h=5.4, ty=4.0, push=0.2), vfx=[CT()], crowds=COURT_CROWD(gap=6))
S("exceptme", 284, "courtHot", [A("me", -1.6, -5.6, 5, "smug", talk=False)], close(-1.6, -5.6, side=-1.2), vfx=[CT(), props(*RICE(-3.0, -0.2, 2.92, -3.0, 40, 9), *BREAD(-1.0, 2.92, -2.6))], crowds=COURT_CROWD())
S("feed2", 286, "wstreet", [A("grandpa", 0, -6, 15, "eyesClosedTalk", faces=[(288, "dotSmile")], clips=[HELD("pointUp")])], close(0, -6, side=1.4, dist=7.6), vfx=[props(*WORKSHOP)], dress=False)
S("listening", 290, "courtHot", [A("me", -1.6, -5.6, 5, "blank", faces=[(294, "hollowShock")], talk=False)], cam([-1.6, 4.7, -5.6], [-0.6, 4.8, 2.4], push=0.05, shake=IMPACT(rel(294, 290))), vfx=[CT()], crowds=COURT_CROWD(), sound="hit")
S("hungry", 298, "courtHot", [], cam([0, 2.9, -3.0], [3.0, 3.1, 2.2], push=0.2, shake=TREMBLE(4, 20)), vfx=[CT()])
S("fedone", 301, "court", [A("me", -1.6, -5.6, 5, "bigHappy", clips=[HELD("presentPlate")], talk=False), A("tobi", 1.6, -5.6, -5, "disgust", talk=False)],
  cam([0, 3.2, -3.0], [0.8, 6.4, 5.6], push=0.15), vfx=[CT(), props(*BOWL(-1.0, 2.92, -3.0, tipped=True), *RICE(-0.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD(), sound="whoosh")

S("wholebowl", 306, "court", [], cam([0.6, 2.9, -3.0], [2.8, 4.6, 1.6], push=0.12, shake=TREMBLE(rel(311, 306), 16)), vfx=[CT(), props(*BOWL(-1.0, 2.92, -3.0, tipped=True), *RICE(-0.6, 3.4, 2.92, -3.0, 80))], crowds=COURT_CROWD())

# ================================================================ G. the act (314-374)
S("broke", 314, "courtHot", [A("me", -1.6, -5.6, 5, "angryFrown", clips=[("presentPlate", 316)], talk=False), A("tobi", 3.4, -5.6, -25, "worried", look=[-0.05, 0], talk=False)],
  med(0, -5.6, side=1, dist=12.5, push=0.2, whip=-8), vfx=[CT(), props(*BREAD(-1.6, 2.92, -2.6, broken=True))], crowds=COURT_CROWD("worried"), sound="whoosh")
S("crumbs", 323, "courtHot", [], cam([-1.4, 2.9, -3.0], [0.6, 5.6, 0.8], push=0.15), vfx=[CT(), props(*CRUMBS(-4.0, 1.4, 2.92, -3.0, 60), *BREAD(-1.6, 2.92, -2.6, broken=True))])
S("mouthfull", 325, "courtHot", [A("me", -1.6, -5.6, 5, "neutralTalk", faces=[(329, "eyesClosedTalk")])], med(-1.6, -5.6, side=2.5, push=0.22), vfx=[CT(), props(*CRUMBS(-4.0, 1.4, 2.92, -3.0, 60))], crowds=COURT_CROWD("worried"))
S("wiff", 333, "courtHot", [A("me", -1.6, -5.6, 5, "eyesClosedTalk", faces=[(334, "neutralTalk"), (336, "bigHappy")])], close(-1.6, -5.6, side=-1.2), vfx=[CT(), props(*CRUMBS(-4.0, 1.4, 2.92, -3.0, 60))], crowds=COURT_CROWD())
S("knight", 337, "kitchenHot", [A("knight", 1.2, -6.4, None, "blank", faces=[(342, "happyArcs")], clips=[WALK, ("wave", 343)], talk=False, **walk_in((7.5, -7.0), (1.2, -6.4), 0.55, face=-10)), A("mom", -3.0, -5.4, 35, "hollowShock", look=[0.05, 0], talk=False)],
  cam([-0.6, 4.0, -6], [0.4, 4.8, 9.0], push=0.18), vfx=[props(*DINNER(-1.0, -3.2, dish=False))], sound="hit")
S("sunny", 346, "kitchenHot", [A("knight", 1.2, -6.4, -10, "deadpan", talk=False)], close(1.2, -6.4, side=-1.4), vfx=[props(*DINNER(-1.0, -3.2, dish=False))])
S("again", 348, "courtHot", [A("me", -1.6, -5.6, 5, "angryFrown", faces=[(353, "angryTalk")], clips=[("presentPlate", 353)], talk=False)], med(-1.6, -5.6, side=-2.8, push=0.22, whip=8),
  vfx=[CT(), props(*BREAD(-1.6, 2.92, -2.6, broken=True), *BREAD(-3.4, 2.92, -2.8), *CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))], crowds=COURT_CROWD("worried"), sound="whoosh")
S("morecrumbs", 352, "courtHot", [], cam([-2.0, 2.9, -3.0], [0.4, 5.2, 1.6], push=0.15), vfx=[CT(), props(*BREAD(-1.6, 2.92, -2.6, broken=True), *BREAD(-3.4, 2.92, -2.8), *CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))])
S("swallowed", 358, "courtHot", [A("me", -1.6, -5.6, 5, "eyesClosedTalk", faces=[(361, "deadpan")], talk=False)], close(-1.6, -5.6, side=1.2), vfx=[CT(), props(*CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))], crowds=COURT_CROWD())
S("wiped", 362, "courtHot", [A("me", -1.6, -5.6, 5, "deadpan", faces=[(365, "neutralTalk")], clips=[("handUpQuick", 362), ("rest", 364)], talk=False)], med(-1.6, -5.6, side=2.6, push=0.22), vfx=[CT(), props(*CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))], crowds=COURT_CROWD("worried"))
S("iwish", 369, "courtHot", [A("me", -1.6, -5.6, 5, "angryTalk", faces=[(372, "angryFrown")])], close(-1.6, -5.6, side=-0.8, dist=7.6), vfx=[CT(), props(*CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))], crowds=COURT_CROWD())
S("creak2", 373, "courtHot", [A("me", -1.6, -5.6, 5, "hollowShock", talk=False)], cam([-1.0, 2.9, -3.0], [3.2, 3.2, 3.4], push=0.1, shake=IMPACT(2)), vfx=[CT(), props(*CRUMBS(-5.0, 2.0, 2.92, -3.0, 110, 6))], crowds=COURT_CROWD("stunned"), sound="hit")

# ================================================================ H. night (374-407)
S("dark", 374, "night", [], wide(0, -30, side=10, dist=40, h=12, push=0.15), vfx=[STARS()], crowds=TOWN(16, z0=-90, z1=-30, mood="stunned", walk=0), sound="whoosh")
S("stars", 379, "night", [], cam([0, 30, -60], [2, 3.5, 8], push=0.05, pan=[0, 90, -200]), vfx=[STARS()])
S("families", 381, "night", [A("mom", -2.4, -6, None, "happyArcs", look=[0, -0.05], clips=[WALK], talk=False, **walk_in((-2.4, -12), (-2.4, -6), 0.55, face=10)), A("grandpa", 2.4, -6.5, None, "bigHappy", look=[0, -0.05], clips=[WALK], talk=False, **walk_in((2.4, -13), (2.4, -6.5), 0.6, face=-10))],
  track([0, 3.9, -10], [2, 4.6, 4], [0, 0, 3.5]), vfx=[STARS()], crowds=TOWN(17, mood="stunned", walk=0))
S("excepttobi", 390, "field", [A("tobi", 0, -4, 10, "worried", look=[0.04, -0.04], talk=False)], med(0, -4, side=-3, push=0.22, whip=8), vfx=[STARS(9)], sound="whoosh")
S("shaking", 392, "field", [A("tobi", 0, -4, 10, "nervous", talk=False)], close(0, -4, side=1.2, shake=TREMBLE(0, 40)), vfx=[STARS(9)])
S("scared", 395, "field", [A("tobi", 0, -4, 10, "hollowShock", faces=[(399, "nervous")], talk=False)], close(0, -4, side=-1.2, dist=7.6), vfx=[STARS(9)])
S("gave", 401, "field", [A("me", -2.0, -3.6, None, "dotSmile", clips=[WALK, ("reachForward", 402)], talk=False, **walk_in((-6.5, -2.6), (-2.0, -3.6), 0.3, face=55)), A("tobi", 2.0, -4, -50, "nervous", faces=[(405, "dotSmile")], talk=False)],
  med(0, -3.8, side=0.5, dist=10.5, ty=3.7, push=0.2), vfx=[STARS(9), {**props(*PUMPKIN(-4.6, 2.2, -1.9, 0.9, glow=True, yaw=30)), "follow": 0, "lag": 0}])

# ================================================================ I. coda (407-428)
S("now", 407, "kitchenLate", [A("grandpa", -4.0, -6, 0, "laugh", talk=False), A("mom", -1.4, -6, 0, "bigHappy", talk=[408, 414]), A("me", 1.2, -6, 0, "laugh", talk=False), A("knight", 3.8, -6, 0, "happyArcs", talk=False)],
  cam([-0.4, 3.9, -6], [0.2, 4.8, 10.5], push=0.18), vfx=[props(*DINNER(-0.4, -3.4), *CRUMBS(-3.4, 2.6, 2.92, -3.4, 50, 11), *BREAD(1.6, 2.92, -3.2, broken=True))], sound="whoosh")
S("mouths", 415, "kitchenLate", [A("me", 1.2, -6, 0, "laugh", faces=[(417, "bigHappy")])], close(1.2, -6, side=1.2), vfx=[props(*DINNER(-0.4, -3.4), *CRUMBS(-3.4, 2.6, 2.92, -3.4, 50, 11))])
S("tobibed", 419, "bedN", [A("tobi", 2.2, -4.6, None, "happyArcs", look=[-0.05, 0.03], clips=[WALK], talk=False, **walk_in((6.5, -1.5), (2.2, -4.6), 0.55, face=-35))], cam([0.8, 3.3, -5.4], [4.4, 4.7, 7.8], push=0.15),
  vfx=[props(*BED(-1.2, -6.0, "#2f6fd6"), *PUMPKIN(-1.2, 1.5, -5.4, 1.0, glow=True, yaw=20))])
S("haslegs", 424, "bedN", [], cam([-1.2, 1.9, -5.4], [0.6, 2.0, -1.4], push=0.05), vfx=[props(*BED(-1.2, -6.0, "#2f6fd6"), *PUMPKIN(-1.2, 1.5, -5.4, 1.0, glow=True, yaw=20))])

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

story = {"audio": "audio/dinner-wishes.wav", "names": ["Oaks", "Bell", "Mr", "Mrs", "Tobi", "Pumpkin", "Grandpa", "Big", "Dinner", "Dinner,", "Mom"], "sfx": ["Creak"], "endHoldFrames": 32, "width": 1080, "height": 1440, "shots": shots}
json.dump(story, open(os.path.join(HERE, "story.json"), "w", encoding="utf-8"), indent=1)
print(f"{len(shots)} shots -> story.json; mean shot {W[-1]['end'] / len(shots):.2f} s")
