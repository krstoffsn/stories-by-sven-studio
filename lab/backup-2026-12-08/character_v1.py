# Blocky character builder: a spec dict -> a rigid-part GLB the engine's Avatar class drives (no skinning).
#
# Node contract (names and pivots match src/engine/avatar/build.ts, so every clip, pose, face and hand prop works):
#   Torso  at (0, 0, 0)         children in body space: torso y 2..4, front +z      -> Avatar "lean" group
#   Arm_L  at ( 1, 4, 0)        shoulder pivot; arm hangs to y -2, hand at the end  -> shoulder L ("L" = character's left = +x)
#   Arm_R  at (-1, 4, 0)
#   Leg_L  at ( 0.5, 2, 0)      hip pivot; foot sole at y -2                         -> hip L
#   Leg_R  at (-0.5, 2, 0)
#   Head   at (0, 3.96, 0)      head 0..1.2 tall, radius 0.6, chin at 0             -> head group
#   the head skin uses the material named "Face": the engine paints its live face texture (expressions, talk, blink) on it.
import math
from blocky import Model, mat, node

HEAD_PROFILE = [(0, 0), (0.36, 0), (0.52, 0.06), (0.59, 0.18), (0.6, 0.3), (0.6, 0.92), (0.57, 1.06), (0.48, 1.16), (0.32, 1.2), (0, 1.2)]
MIN_L = 0.24  # same floor as the engine's lightDef: no black clothes or hair


def C(name, hex_, **kw):
    return mat(name, hex_, min_l=MIN_L, **kw)


def shade(hex_, k):
    """lighten (k > 0) or darken (k < 0) an sRGB hex by k in HSL lightness"""
    import colorsys
    h = hex_.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, ll, ss = colorsys.rgb_to_hls(r, g, b)
    r, g, b = colorsys.hls_to_rgb(hh, max(0, min(1, ll + k)), ss)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


# ---------- tops ----------
def top_hoodie(body, arms, s):
    o = s["top"]
    main, dark, stripe = C("Top", o["color"]), C("TopDark", shade(o["color"], -0.08)), C("TopStripe", o.get("stripe", shade(o["color"], 0.15)))
    body.box((2.08, 1.86, 1.1), (0, 3.06, 0), main, bevel=0.1)
    body.box((2.12, 0.24, 1.14), (0, 2.12, 0), dark, bevel=0.06)          # ribbed hem
    body.box((2.1, 0.2, 1.12), (0, 3.42, 0), stripe, bevel=0.04)           # chest stripe
    body.box((1.25, 0.62, 0.08), (0, 2.62, 0.56), dark, bevel=0.04)        # kangaroo pocket
    body.box((1.0, 0.06, 0.1), (0, 2.92, 0.59), main, bevel=0.02)          # pocket lip
    body.box((1.5, 0.5, 0.56), (0, 3.98, -0.4), dark, bevel=0.2)           # hood rolled behind the neck
    body.box((1.38, 0.14, 1.02), (0, 3.99, 0.02), dark, bevel=0.06)        # collar
    lace = C("Lace", o.get("lace", "#f4f1ea"))
    for x in (-0.22, 0.22):                                                # drawstrings with tips
        body.box((0.07, 0.52, 0.05), (x, 3.62, 0.58), lace, bevel=0.015)
        body.box((0.1, 0.12, 0.08), (x, 3.32, 0.58), lace, bevel=0.03)
    for s_, arm in arms.items():
        sx = 1 if s_ == "L" else -1
        arm.box((1.08, 1.6, 1.08), (sx * 0.5, -0.8, 0), main, bevel=0.1)
        arm.box((1.1, 0.2, 1.1), (sx * 0.5, -0.5, 0), stripe, bevel=0.04)
        arm.box((1.1, 0.2, 1.1), (sx * 0.5, -1.52, 0), dark, bevel=0.05)  # cuff


def top_tee(body, arms, s):
    o = s["top"]
    main, dark = C("Top", o["color"]), C("TopDark", shade(o["color"], -0.08))
    body.box((2.06, 1.98, 1.08), (0, 3.0, 0), main, bevel=0.08)
    body.box((1.0, 0.1, 1.0), (0, 3.98, 0.03), dark, bevel=0.03)
    for s_, arm in arms.items():
        sx = 1 if s_ == "L" else -1
        arm.box((1.08, 0.75, 1.08), (sx * 0.5, -0.36, 0), main, bevel=0.08)
        arm.box((1.02, 0.85, 1.0), (sx * 0.5, -1.15, 0), C("Skin", s["skin"]), bevel=0.06)


TOPS = {"hoodie": top_hoodie, "tee": top_tee}


# ---------- legs and shoes ----------
def legs_jeans(legs, s):
    o = s["legs"]
    main, cuff = C("Legs", o["color"]), C("LegsCuff", o.get("cuff", shade(o["color"], 0.14)))
    for leg in legs.values():
        leg.box((0.96, 1.72, 0.98), (0, -0.86, 0), main, bevel=0.05)
        leg.box((1.0, 0.2, 1.02), (0, -1.56, 0), cuff, bevel=0.05)


def shoes_sneaker(legs, s):
    o = s["shoes"]
    up, sole, lace = C("Shoe", o["color"]), C("Sole", o["sole"]), C("ShoeLace", o.get("lace", "#f4f1ea"))
    for leg in legs.values():
        leg.box((1.0, 0.16, 1.28), (0, -1.92, 0.12), sole, bevel=0.05)
        leg.box((0.96, 0.3, 1.2), (0, -1.7, 0.1), up, bevel=0.11)
        leg.box((0.8, 0.12, 0.3), (0, -1.78, 0.62), up, bevel=0.06)       # toe cap
        for k in range(3):
            leg.box((0.42, 0.04, 0.07), (0, -1.54, 0.2 + k * 0.13), lace, bevel=0.015)


LEGS = {"jeans": legs_jeans}
SHOES = {"sneaker": shoes_sneaker}


# ---------- hair ----------
def hair_swoop(head, s):
    o = s["hair"]
    a, b, c = C("Hair", o["color"], rough=0.6), C("HairDark", shade(o["color"], -0.05), rough=0.6), C("HairLight", shade(o["color"], 0.07), rough=0.6)
    head.dome(0.67, (0, 0.64, -0.03), a, scale=(1.0, 0.98, 1.0), cut=(0.32, 0.55))          # cap: open over the face, low at the back
    head.box((1.2, 0.55, 0.36), (0, 0.62, -0.5), b, bevel=0.15)                            # nape
    for sx in (-1, 1):
        head.box((0.18, 0.45, 0.62), (sx * 0.6, 0.82, -0.08), b, bevel=0.07)               # sideburn blocks over the ears
    # the swoop: chunky locks swept to the character's left (+x), sitting above the brows
    head.box((0.62, 0.3, 0.42), (-0.2, 1.12, 0.42), c, bevel=0.12, rot=(-18, 0, -10))
    head.box((0.56, 0.3, 0.42), (0.22, 1.1, 0.44), a, bevel=0.12, rot=(-18, 0, -18))
    head.box((0.38, 0.28, 0.36), (0.52, 1.0, 0.36), b, bevel=0.1, rot=(-12, 25, -32))
    head.box((0.36, 0.22, 0.5), (-0.05, 1.32, 0.12), c, bevel=0.1, rot=(-30, 0, 12))         # crown tuft


HAIR = {"swoop": hair_swoop}


# ---------- accessories ----------
def acc_backpack(body, arms, head, o):
    m, d = C("Pack", o["color"]), C("PackDark", shade(o["color"], -0.12))
    body.box((1.5, 1.6, 0.5), (0, 3.0, -0.78), m, bevel=0.14)
    body.box((1.2, 0.7, 0.24), (0, 2.6, -1.08), d, bevel=0.08)            # front pocket
    body.box((0.5, 0.08, 0.1), (0, 2.95, -1.2), C("Zip", o.get("zip", "#f4f1ea")), bevel=0.02)
    for x in (-0.55, 0.55):                                                # straps over the shoulders to the front
        body.box((0.24, 0.12, 1.24), (x, 4.02, -0.02), d, bevel=0.04)
        body.box((0.24, 1.3, 0.1), (x, 3.38, 0.6), d, bevel=0.04)


ACCESSORIES = {"backpack": acc_backpack}


def build(spec):
    """build the character nodes into the current (empty) Blender scene"""
    torso = node("Torso")
    body = Model("Torso_geo", torso)
    arms = {s: Model(f"Arm_{s}_geo", node(f"Arm_{s}", ((1 if s == "L" else -1) * 1, 4, 0))) for s in "LR"}
    legs = {s: Model(f"Leg_{s}_geo", node(f"Leg_{s}", ((1 if s == "L" else -1) * 0.5, 2, 0))) for s in "LR"}
    head = Model("Head_geo", node("Head", (0, 3.96, 0)))

    skin = C("Skin", spec["skin"])
    body.box((1.96, 1.96, 0.96), (0, 3, 0), skin, bevel=0.04)             # body under the clothes (never seen; fills gaps)
    for s_, arm in arms.items():
        arm.box((0.92, 0.46, 0.92), ((1 if s_ == "L" else -1) * 0.5, -1.78, 0), skin, bevel=0.1)   # hand
    head.lathe(HEAD_PROFILE, 40, mat("Face", spec["skin"], rough=0.7))

    TOPS[spec["top"]["kind"]](body, arms, spec)
    LEGS[spec["legs"]["kind"]](legs, spec)
    SHOES[spec["shoes"]["kind"]](legs, spec)
    HAIR[spec["hair"]["kind"]](head, spec)
    for a in spec.get("accessories", []):
        ACCESSORIES[a["kind"]](body, arms, head, a)
    for m in [body, head, *arms.values(), *legs.values()]:
        m.finish()
