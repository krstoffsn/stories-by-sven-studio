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


def top_zipJacket(body, arms, s):
    """open zip jacket over a tee (o: color, inner, trim)"""
    o = s["top"]
    main, inner, trim = C("Top", o["color"]), C("TopInner", o["inner"]), C("TopTrim", o.get("trim", shade(o["color"], -0.1)))
    body.box((2.04, 1.96, 1.06), (0, 3.0, 0), inner, bevel=0.06)
    for sx in (-1, 1):                                                     # two open front panels
        body.box((0.74, 1.94, 1.1), (sx * 0.67, 3.02, 0.01), main, bevel=0.08)
        body.box((0.08, 1.8, 0.06), (sx * 0.31, 3.02, 0.57), trim, bevel=0.02)                    # zip tape
        body.box((0.36, 0.05, 0.05), (sx * 0.64, 2.62, 0.57), trim, bevel=0.015)                 # pocket slit
    body.box((2.1, 0.2, 1.12), (0, 2.1, 0), trim, bevel=0.05)              # hem band
    body.box((1.5, 0.3, 1.12), (0, 4.02, -0.02), main, bevel=0.1)          # stand-up collar
    for s_, arm in arms.items():
        sx = 1 if s_ == "L" else -1
        arm.box((1.08, 1.6, 1.08), (sx * 0.5, -0.8, 0), main, bevel=0.1)
        arm.box((1.1, 0.2, 1.1), (sx * 0.5, -1.52, 0), trim, bevel=0.05)


def top_buttonShirt(body, arms, s):
    """collared shirt, short sleeves unless o.long (o: color, collar optional)"""
    o = s["top"]
    main, col = C("Top", o["color"]), C("TopCollar", o.get("collar", shade(o["color"], 0.12)))
    btn = C("Button", o.get("button", "#f4f1ea"))
    body.box((2.06, 1.98, 1.08), (0, 3.0, 0), main, bevel=0.07)
    body.box((0.2, 1.9, 0.06), (0, 3.0, 0.55), col, bevel=0.02)            # placket
    for k in range(4):
        body.box((0.1, 0.1, 0.05), (0, 3.6 - k * 0.42, 0.59), btn, bevel=0.03)
    for sx in (-1, 1):                                                     # collar points
        body.box((0.55, 0.16, 0.5), (sx * 0.3, 3.98, 0.3), col, bevel=0.05, rot=(0, sx * 20, sx * -12))
    body.box((0.26, 0.24, 0.05), (0.55, 3.55, 0.56), C("TopDark", shade(o["color"], -0.08)), bevel=0.02)   # breast pocket
    for s_, arm in arms.items():
        sx = 1 if s_ == "L" else -1
        if o.get("long"):
            arm.box((1.08, 1.6, 1.08), (sx * 0.5, -0.8, 0), main, bevel=0.08)
            arm.box((1.1, 0.18, 1.1), (sx * 0.5, -1.52, 0), col, bevel=0.04)
        else:
            arm.box((1.1, 0.78, 1.1), (sx * 0.5, -0.37, 0), main, bevel=0.08)
            arm.box((1.12, 0.12, 1.12), (sx * 0.5, -0.72, 0), col, bevel=0.03)
            arm.box((1.0, 0.9, 1.0), (sx * 0.5, -1.2, 0), C("Skin", s["skin"]), bevel=0.06)


TOPS = {"hoodie": top_hoodie, "tee": top_tee, "zipJacket": top_zipJacket, "buttonShirt": top_buttonShirt}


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


def legs_joggers(legs, s):
    o = s["legs"]
    main, cuff, stripe = C("Legs", o["color"]), C("LegsCuff", shade(o["color"], -0.08)), C("LegsStripe", o.get("stripe", "#f4f1ea"))
    for s_, leg in legs.items():
        sx = 1 if s_ == "L" else -1
        leg.box((0.98, 1.66, 1.0), (0, -0.83, 0), main, bevel=0.08)
        leg.box((0.9, 0.22, 0.92), (0, -1.58, 0), cuff, bevel=0.06)        # gathered ankle cuff
        leg.box((0.04, 1.5, 0.14), (sx * 0.5, -0.8, 0), stripe, bevel=0.0)


def legs_shorts(legs, s):
    o = s["legs"]
    main, skin, sock = C("Legs", o["color"]), C("Skin", s["skin"]), C("Sock", o.get("socks", "#f4f1ea"))
    for leg in legs.values():
        leg.box((1.0, 0.85, 1.02), (0, -0.42, 0), main, bevel=0.07)
        leg.box((1.02, 0.1, 1.04), (0, -0.8, 0), C("LegsCuff", shade(o["color"], -0.08)), bevel=0.03)
        leg.box((0.92, 0.9, 0.92), (0, -1.2, 0), skin, bevel=0.05)
        leg.box((0.94, 0.3, 0.94), (0, -1.55, 0), sock, bevel=0.05)


def legs_skirt(legs, s):
    """flared skirt hung on the body (it does not swing); legs below in tights or skin"""
    o = s["legs"]
    under = C("Tights", o["tights"]) if o.get("tights") else C("Skin", s["skin"])
    for leg in legs.values():
        leg.box((0.92, 1.7, 0.94), (0, -0.85, 0), under, bevel=0.05)
    s["_skirt"] = o                                                        # built on the body by build()


LEGS = {"jeans": legs_jeans, "joggers": legs_joggers, "shorts": legs_shorts, "skirt": legs_skirt}


def shoes_boot(legs, s):
    o = s["shoes"]
    up, sole, lace = C("Shoe", o["color"]), C("Sole", o["sole"]), C("ShoeLace", o.get("lace", "#e8d8b8"))
    for leg in legs.values():
        leg.box((1.02, 0.18, 1.26), (0, -1.91, 0.1), sole, bevel=0.05)
        leg.box((1.0, 0.62, 1.16), (0, -1.52, 0.06), up, bevel=0.1)
        leg.box((1.02, 0.12, 1.18), (0, -1.18, 0.06), C("ShoeTop", shade(o["color"], 0.1)), bevel=0.05)
        for k in range(3):
            leg.box((0.4, 0.04, 0.06), (0, -1.3 - k * 0.15, 0.65), lace, bevel=0.015)


def shoes_flat(legs, s):
    o = s["shoes"]
    up = C("Shoe", o["color"])
    for leg in legs.values():
        leg.box((0.98, 0.12, 1.22), (0, -1.94, 0.1), C("Sole", o.get("sole", shade(o["color"], -0.15))), bevel=0.04)
        leg.box((0.96, 0.22, 1.16), (0, -1.79, 0.09), up, bevel=0.09)
        leg.box((0.3, 0.1, 0.12), (0, -1.66, 0.62), C("ShoeBow", o.get("bow", shade(o["color"], 0.15))), bevel=0.04)


SHOES = {"sneaker": shoes_sneaker, "boot": shoes_boot, "flat": shoes_flat}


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


def _hair_mats(s):
    o = s["hair"]
    return C("Hair", o["color"], rough=0.6), C("HairDark", shade(o["color"], -0.05), rough=0.6), C("HairLight", shade(o["color"], 0.07), rough=0.6)


def hair_bob(head, s):
    """chin-length bob with a straight fringe"""
    a, b, c = _hair_mats(s)
    head.dome(0.68, (0, 0.64, -0.02), a, scale=(1.0, 0.98, 1.0), cut=(0.34, 0.6))
    for sx in (-1, 1):
        head.box((0.24, 0.95, 0.95), (sx * 0.6, 0.55, -0.12), b, bevel=0.1)                 # sides to the chin
    head.box((1.24, 0.9, 0.4), (0, 0.55, -0.5), b, bevel=0.14)                              # back
    head.box((1.0, 0.24, 0.3), (0, 1.06, 0.48), c, bevel=0.1)                               # straight fringe above the brows


def hair_ponytail(head, s):
    a, b, c = _hair_mats(s)
    head.dome(0.67, (0, 0.64, -0.03), a, scale=(1.0, 0.98, 1.0), cut=(0.36, 0.55))
    head.box((0.9, 0.26, 0.3), (0.12, 1.1, 0.46), c, bevel=0.1, rot=(-14, 0, -8))           # side-swept fringe
    head.box((0.34, 0.2, 0.3), (0, 0.98, -0.66), C("HairTie", s["hair"].get("tie", "#e9556f")), bevel=0.08)
    head.box((0.42, 0.95, 0.42), (0, 0.48, -0.82), b, bevel=0.18, rot=(-12, 0, 0))          # tail


def hair_curly(head, s):
    a, b, c = _hair_mats(s)
    head.dome(0.66, (0, 0.64, -0.02), b, scale=(1.0, 0.98, 1.0), cut=(0.38, 0.5))
    import math as _m
    for i in range(16):                                                    # curl clusters around the crown
        ang, el = i * 2.4, 0.35 + (i % 4) * 0.28
        x, z = _m.sin(ang) * 0.62 * _m.cos(el), _m.cos(ang) * 0.62 * _m.cos(el)
        if z > 0.35 and el < 0.9:
            continue                                                       # keep the face clear
        head.ball(0.2, (x, 0.64 + _m.sin(el) * 0.62, z - 0.04), a if i % 2 else c, subdiv=1)


def hair_buzz(head, s):
    a, _, _ = _hair_mats(s)
    head.dome(0.625, (0, 0.62, -0.01), a, scale=(1.0, 0.97, 1.0), cut=(0.42, 0.45))


def hair_bun(head, s):
    a, b, c = _hair_mats(s)
    head.dome(0.67, (0, 0.64, -0.03), a, scale=(1.0, 0.98, 1.0), cut=(0.36, 0.58))
    head.box((1.0, 0.22, 0.3), (0, 1.07, 0.47), c, bevel=0.09)
    head.ball(0.3, (0, 1.42, -0.18), b, subdiv=2)


def hair_quiff(head, s):
    """'mog' quiff (Mask Off, 2026-12-09): short faded sides, tall swept-up-and-back top in defined layers, one loose
    strand over the forehead"""
    o = s["hair"]
    a, b = C("Hair", o["color"], rough=0.38), C("HairDark", shade(o["color"], -0.04), rough=0.45)
    c, fade = C("HairLight", shade(o["color"], 0.1), rough=0.32), C("HairFade", shade(o["color"], 0.16), rough=0.7)
    head.dome(0.632, (0, 0.62, -0.01), fade, scale=(1.0, 0.97, 1.0), cut=(0.3, 0.55))      # faded sides and back
    head.dome(0.655, (0, 0.66, -0.04), b, scale=(0.94, 1.0, 1.0), cut=(0.55, 0.35))        # darker top above the fade line
    head.box((1.02, 0.34, 0.98), (0, 1.16, -0.06), a, bevel=0.15)                           # top mass
    hi = C("HairShine", shade(o["color"], 0.2), rough=0.3)
    head.ball(0.5, (0.1, 1.36, 0.08), a, scale=(0.95, 0.62, 1.0), subdiv=3)                 # pompadour volume, heavier to the right
    head.ball(0.3, (0.12, 1.4, 0.46), c, scale=(1.35, 0.85, 0.82), subdiv=3)                # front roll swept up and back
    head.ball(0.24, (-0.32, 1.24, 0.36), b, scale=(1.0, 0.72, 1.15), subdiv=3)              # lower side of the part
    head.box((0.05, 0.08, 0.66), (-0.17, 1.4, 0.18), fade, bevel=0.02, rot=(-10, 0, 0))      # the side part line
    for x in (-0.04, 0.14, 0.32):                                                           # comb grooves over the roll
        head.box((0.045, 0.34, 0.06), (x, 1.47, 0.68), b, bevel=0.02, rot=(-48, 0, (x - 0.14) * 40))
    head.box((0.16, 0.08, 0.5), (0.2, 1.63, 0.16), hi, bevel=0.035, rot=(6, 0, 4))          # shine streak
    head.box((0.17, 0.28, 0.11), (-0.12, 1.1, 0.66), c, bevel=0.05, rot=(8, 0, -24))         # one loose lock over the brow
    for sx in (-1, 1):
        head.box((0.07, 0.3, 0.42), (sx * 0.625, 0.76, -0.06), fade, bevel=0.03)             # sharp sideburns


def hair_mod(head, s):
    """modern 'mod cut' (Mask Off, 2026-12-09): textured mop top, heavy piecey fringe swept to one side down to the
    brows, length over the ears, tapered nape"""
    import math as _m
    o = s["hair"]
    a, b = C("Hair", o["color"], rough=0.42), C("HairDark", shade(o["color"], -0.04), rough=0.5)
    c, hi = C("HairLight", shade(o["color"], 0.1), rough=0.36), C("HairShine", shade(o["color"], 0.2), rough=0.3)
    head.dome(0.67, (0, 0.64, -0.03), b, scale=(1.04, 1.0, 1.03), cut=(0.3, 0.55))          # base cap
    head.ball(0.6, (0, 1.1, -0.04), a, scale=(1.1, 0.6, 1.08), subdiv=3)                    # rounded mop top
    head.box((1.22, 0.62, 0.38), (0, 0.84, -0.54), b, bevel=0.15)                           # back
    head.box((0.9, 0.22, 0.3), (0, 0.48, -0.6), b, bevel=0.09)                              # tapered nape
    for sx in (-1, 1):
        head.box((0.16, 0.44, 0.78), (sx * 0.62, 0.96, -0.1), a, bevel=0.07)                  # over the ears
        for k, z in enumerate((0.2, -0.12, -0.42)):                                          # piecey ends at the sides
            head.box((0.14, 0.24, 0.26), (sx * 0.635, 0.76, z), c if k % 2 else b, bevel=0.08, rot=(0, 0, sx * 8))
    # the fringe: chunky locks across the forehead, all swept to the character's left (+x), tips down to the brows
    for k, x in enumerate((-0.42, -0.21, 0.0, 0.21, 0.42)):
        drop = (0.0, 0.05, 0.02, 0.07, 0.12)[k]                                             # uneven, rising to the swept side
        head.box((0.27, 0.36 - drop, 0.2), (x, 1.16 + drop / 2, 0.6 - abs(x) * 0.22),
                 c if k % 2 else a, bevel=0.08, rot=(14, -x * 30, -14))
    for x, z, ry in ((-0.3, 0.3, 20), (0.05, 0.42, -6), (0.34, 0.24, -28), (-0.12, -0.1, 50), (0.22, -0.3, -60)):
        head.box((0.24, 0.12, 0.44), (x, 1.31, z), hi if x > 0.2 else a, bevel=0.06, rot=(-18, ry, 0))   # texture on top


HAIR = {"swoop": hair_swoop, "bob": hair_bob, "ponytail": hair_ponytail, "curly": hair_curly, "buzz": hair_buzz, "bun": hair_bun, "quiff": hair_quiff, "mod": hair_mod}


# ---------- accessories ----------
def acc_backpack(body, arms, head, o):
    m, d = C("Pack", o["color"]), C("PackDark", shade(o["color"], -0.12))
    body.box((1.5, 1.6, 0.5), (0, 3.0, -0.78), m, bevel=0.14)
    body.box((1.2, 0.7, 0.24), (0, 2.6, -1.08), d, bevel=0.08)            # front pocket
    body.box((0.5, 0.08, 0.1), (0, 2.95, -1.2), C("Zip", o.get("zip", "#f4f1ea")), bevel=0.02)
    for x in (-0.55, 0.55):                                                # straps over the shoulders to the front
        body.box((0.24, 0.12, 1.24), (x, 4.02, -0.02), d, bevel=0.04)
        body.box((0.24, 1.3, 0.1), (x, 3.38, 0.6), d, bevel=0.04)


def acc_glasses(body, arms, head, o):
    """square frames over the engine's painted eyes (x +-0.205, y 0.67 on the face)"""
    f = C("Frames", o.get("color", "#3a3550"), rough=0.4)
    for sx in (-1, 1):
        x = sx * 0.205
        head.box((0.34, 0.04, 0.04), (x, 0.8, 0.63), f, bevel=0.0)
        head.box((0.34, 0.04, 0.04), (x, 0.54, 0.63), f, bevel=0.0)
        for dx in (-0.155, 0.155):
            head.box((0.04, 0.3, 0.04), (x + dx, 0.67, 0.63), f, bevel=0.0)
        head.box((0.04, 0.04, 0.62), (sx * 0.6, 0.74, 0.32), f, bevel=0.0)        # arms to the ears
    head.box((0.1, 0.035, 0.035), (0, 0.72, 0.64), f, bevel=0.0)


def acc_cap(body, arms, head, o):
    m, b = C("Cap", o["color"]), C("CapBrim", o.get("color2", shade(o["color"], -0.1)))
    head.dome(0.66, (0, 0.98, -0.02), m, scale=(1.0, 0.66, 1.02), cut=(0.0, 0.0))
    head.box((0.86, 0.06, 0.42), (0, 1.0, 0.74), b, bevel=0.03, rot=(-16, 0, 0))            # short, tipped-up brim: no face shadow
    head.ball(0.07, (0, 1.42, -0.02), m, subdiv=1)


def acc_headphones(body, arms, head, o):
    m, pad = C("Phones", o["color"], rough=0.5), C("PhonesPad", o.get("color2", "#f4f1ea"))
    head.box((0.8, 0.14, 0.2), (0, 1.3, -0.05), m, bevel=0.06)                              # band over the top
    for sx in (-1, 1):
        head.box((0.14, 0.5, 0.2), (sx * 0.58, 1.06, -0.05), m, bevel=0.06, rot=(0, 0, sx * 28))   # sides lean in
        head.box((0.2, 0.48, 0.48), (sx * 0.68, 0.6, -0.05), m, bevel=0.1)
        head.box((0.06, 0.38, 0.38), (sx * 0.57, 0.6, -0.05), pad, bevel=0.04)


def acc_scarf(body, arms, head, o):
    m, d = C("Scarf", o["color"]), C("ScarfDark", shade(o["color"], -0.1))
    body.box((1.6, 0.35, 1.25), (0, 3.95, 0), m, bevel=0.15)
    body.box((0.4, 1.0, 0.16), (0.42, 3.35, 0.62), d, bevel=0.06, rot=(0, 0, 8))


def acc_mask(body, arms, head, o):
    """Mask Off (2026-12-09): a surgical mask over the lower face, curved round the head in 5 slats, white dots, ear loops.
    o: color, dot, drop (studs the mask has slid down: 0 = up to the glasses, 0.18 = "one inch")"""
    m, pleat, dot, loop = C("Mask", o.get("color", "#9cc8ec")), C("MaskPleat", shade(o.get("color", "#9cc8ec"), 0.07)), C("MaskDot", o.get("dot", "#ffffff")), C("MaskLoop", "#f4f1ea")
    y = 0.27 - o.get("drop", 0.0)                                          # 0.0..0.56: the painted mouth reaches the chin
    for k, a in enumerate((-64, -32, 0, 32, 64)):
        r = math.radians(a)
        x, z = math.sin(r) * 0.625, math.cos(r) * 0.625
        head.box((0.37, 0.56, 0.05), (x, y, z), m, bevel=0.015, rot=(0, a, 0))
        for dy in (-0.12, 0.04):                                           # two pleats
            head.box((0.36, 0.025, 0.02), (math.sin(r) * 0.652, y + dy, math.cos(r) * 0.652), pleat, bevel=0.0, rot=(0, a, 0))
        if abs(a) < 40:
            for j, (u, v) in enumerate(((-0.1, 0.15), (0.08, 0.08), (-0.04, -0.04), (0.11, -0.18), (-0.12, -0.1))):
                du = u + (0.03 if k % 2 else 0)
                head.ball(0.022, (math.sin(r) * 0.655 + math.cos(r) * du, y + v, math.cos(r) * 0.655 - math.sin(r) * du), dot, subdiv=1)
    head.box((0.95, 0.04, 0.5), (0, y - 0.27, 0.37), m, bevel=0.015)       # under the chin, so the mouth never peeks out below
    for sx in (-1, 1):                                                     # ear loops: top and bottom strap to the ear
        for dy in (0.2, -0.2):
            head.box((0.03, 0.03, 0.3), (sx * 0.615, y + dy, 0.02), loop, bevel=0.0)
        head.box((0.03, 0.43, 0.03), (sx * 0.615, y, -0.13), loop, bevel=0.0)


def acc_sunglasses(body, arms, head, o):
    """Mask Off (2026-12-09): dark wraparound shades over the painted eyes; o.crack draws cracks on both lenses"""
    lens, frame = C("Lens", o.get("color", "#262a36"), rough=0.15), C("ShadeFrame", o.get("frame", "#2e3140"), rough=0.4)
    for sx in (-1, 1):
        head.box((0.38, 0.27, 0.05), (sx * 0.21, 0.68, 0.635), lens, bevel=0.03)
        head.box((0.05, 0.05, 0.62), (sx * 0.6, 0.74, 0.32), frame, bevel=0.0)          # arms to the ears
    head.box((0.86, 0.06, 0.06), (0, 0.83, 0.635), frame, bevel=0.0)                   # brow bar
    if o.get("crack"):
        c = C("Crack", "#eef3fa", rough=0.3)
        for sx in (-1, 1):
            for (dx, dy, ln, ang) in ((0.0, 0.02, 0.3, 35), (0.05, -0.03, 0.2, -50), (-0.06, 0.05, 0.16, -15)):
                head.box((ln, 0.018, 0.012), (sx * 0.21 + dx, 0.68 + dy, 0.664), c, bevel=0.0, rot=(0, 0, ang * sx))


ACCESSORIES = {"backpack": acc_backpack, "glasses": acc_glasses, "cap": acc_cap, "headphones": acc_headphones, "scarf": acc_scarf,
               "mask": acc_mask, "sunglasses": acc_sunglasses}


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
    if "_skirt" in spec:                                                   # skirt hangs from the body, flared
        o = spec.pop("_skirt")
        sk, hem = C("Legs", o["color"]), C("LegsCuff", o.get("hem", shade(o["color"], -0.1)))
        body.box((2.06, 0.5, 1.08), (0, 1.85, 0), sk, bevel=0.06)
        body.box((2.3, 0.55, 1.3), (0, 1.35, 0), sk, bevel=0.08)
        body.box((2.34, 0.1, 1.34), (0, 1.08, 0), hem, bevel=0.03)
    for a in spec.get("accessories", []):
        ACCESSORIES[a["kind"]](body, arms, head, a)
    for m in [body, head, *arms.values(), *legs.values()]:
        m.finish()


def grey(spec):
    """2026-12-08 (Grey Summer): the same spec drained to cool greys of a narrow range (luminance 0.25 + 0.5 L)"""
    def g(v):
        if isinstance(v, str) and v.startswith("#") and len(v) == 7:
            r, gg, b = (int(v[i:i + 2], 16) / 255 for i in (1, 3, 5))
            L = 0.25 + 0.5 * (0.2126 * r + 0.7152 * gg + 0.0722 * b)
            return "#%02x%02x%02x" % tuple(round(min(1, c) * 255) for c in (L * 0.97, L * 0.98, L * 1.03))
        if isinstance(v, dict):
            return {k: g(x) for k, x in v.items()}
        if isinstance(v, list):
            return [g(x) for x in v]
        return v
    return g(spec)


assert grey({"a": "#ffffff", "b": ["#000000"], "kind": "hoodie"}) == {"a": "#babbc5", "b": ["#3e3e42"], "kind": "hoodie"}


def grey_materials(skip=("Face",)):
    """2026-12-08: drain every material of the built scene with grey()'s formula (catches the library's built-in
    defaults like laces and zips too). Face is skipped: the engine paints it from the cast entry's grey skin."""
    import bpy
    from blocky import rgb
    srgb = lambda c: c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055
    for m in bpy.data.materials:
        if m.name in skip or not m.node_tree:
            continue
        p = m.node_tree.nodes.get("Principled BSDF")
        r, g, b = (srgb(c) for c in p.inputs["Base Color"].default_value[:3])
        p.inputs["Base Color"].default_value = rgb(grey({"c": "#%02x%02x%02x" % tuple(round(min(1, c) * 255) for c in (r, g, b))})["c"])
