# Mask Off props (2026-12-09), each a GLB placed with "setParams": {"extra": [{"file", "pos", "yaw"}]}:
#   debate_table   folding table (top y 2.7, 7 wide along x), two table mics (one per side), two folding chairs
#                  (seat centres (0, -2.3) facing +z, (0, 2.3) facing -z) and the "PROVE ME WRONG" easel at x +5.2
#   sign_unless    the Debate Guy's new sign on its easel, origin at the easel's feet
#   class_photo    framed class photo (wall poster, 4 x 3 kids, one blurry), back at z 0, facing +z, bottom y 0
#   picture_day    tripod camera (lens toward +z) and a "PICTURE DAY" stand sign at x +3
#   /Volumes/Blender/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/props/mask_off.py
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import Model, mat, node, reset, export


def mats():
    return {"Top": mat("TableTop", "#ece9e2", 0.7), "Leg": mat("TableLeg", "#7d838c", 0.45, metal=0.3), "Chair": mat("Chair", "#5d6677", 0.6),
            "Mic": mat("Mic", "#3a3d46", 0.35), "Grille": mat("Grille", "#9aa0a8", 0.35, metal=0.4), "Board": mat("Board", "#f7f4ec", 0.85),
            "Ink": mat("Ink", "#c8362e", 0.6), "Ink2": mat("Ink2", "#2b2f3a", 0.6), "Easel": mat("Easel", "#b98150", 0.75),
            "Frame": mat("PhotoFrame", "#3d434e", 0.6), "Paper": mat("Paper", "#e8eef5", 0.9), "Sky": mat("PhotoSky", "#a9cbe8", 0.9)}


def easel(m, M, x, z, w, h, lines, y0=1.8):
    for dx in (-w * 0.35, w * 0.35):
        m.box((0.22, y0 + h + 0.4, 0.22), (x + dx, (y0 + h + 0.4) / 2, z - 0.35), M["Easel"], bevel=0.04, rot=(-8, 0, 0))
    m.box((0.2, y0 + h, 0.2), (x, (y0 + h) / 2, z - 1.1), M["Easel"], bevel=0.04, rot=(18, 0, 0))     # back leg
    m.box((w, h, 0.12), (x, y0 + h / 2, z), M["Board"], bevel=0.04)
    m.box((w + 0.2, 0.18, 0.4), (x, y0 - 0.05, z + 0.12), M["Easel"], bevel=0.04)                   # ledge
    n = len(lines)
    for i, (txt, size, ink) in enumerate(lines):
        m.text(txt, size, (x, y0 + h / 2 + (n - 1) / 2 * size * 1.15 - i * size * 1.15, z + 0.07), M[ink], depth=0.03)


def table_mic(m, M, x, z, face):
    m.box((0.6, 0.08, 0.5), (x, 2.74, z), M["Mic"], bevel=0.03)                                     # base on the table top
    m.cyl(0.05, 0.9, (x, 3.15, z), M["Mic"], segs=8)
    m.cyl(0.09, 0.45, (x, 3.7, z + face * 0.15), M["Mic"], segs=10, rot=(face * 60, 0, 0))
    m.ball(0.14, (x, 3.82, z + face * 0.33), M["Grille"], subdiv=2)


def chair(m, M, x, z, face):
    for dx in (-0.55, 0.55):
        for dz in (-0.5, 0.5):
            m.box((0.12, 1.7, 0.12), (x + dx, 0.85, z + dz), M["Leg"], bevel=0.02)
    m.box((1.4, 0.16, 1.3), (x, 1.72, z), M["Chair"], bevel=0.05)
    m.box((1.4, 1.5, 0.14), (x, 2.55, z - face * 0.62), M["Chair"], bevel=0.05)


# ---------- debate table ----------
reset(); M = mats(); m = Model("DebateTable", node("DebateTable"))
m.box((7.0, 0.16, 2.6), (0, 2.62, 0), M["Top"], bevel=0.05)
for dx in (-3.2, 3.2):
    for dz in (-1.0, 1.0):
        m.box((0.14, 2.55, 0.14), (dx, 1.28, dz), M["Leg"], bevel=0.02)
    m.box((0.12, 0.12, 2.0), (dx, 0.5, 0), M["Leg"], bevel=0.02)
table_mic(m, M, -0.6, -0.75, 1); table_mic(m, M, 0.6, 0.75, -1)
chair(m, M, 0, -2.3, 1); chair(m, M, 0, 2.3, -1)
easel(m, M, 5.2, 0.6, 3.4, 2.4, [("PROVE", 0.62, "Ink2"), ("ME WRONG", 0.62, "Ink")])
m.finish(); export("public/models/props/debate_table.glb")

# ---------- the new sign ----------
reset(); M = mats(); m = Model("SignUnless", node("SignUnless"))
easel(m, M, 0, 0, 3.6, 3.0, [("PROVE ME WRONG", 0.4, "Ink2"), ("UNLESS YOU'RE", 0.4, "Ink"), ("WEARING", 0.4, "Ink"), ("A MASK", 0.4, "Ink")])
m.finish(); export("public/models/props/sign_unless.glb")

# ---------- class photo: 4 x 3 kids, the third in the middle row is a blur ----------
reset(); M = mats(); m = Model("ClassPhoto", node("ClassPhoto"))
W, H = 6.0, 4.4
m.box((W + 0.4, H + 0.4, 0.14), (0, H / 2, 0.07), M["Frame"], bevel=0.05)
m.box((W, H, 0.04), (0, H / 2, 0.16), M["Sky"], bevel=0.0)
m.box((W, 0.9, 0.05), (0, 0.45, 0.18), M["Paper"], bevel=0.0)
m.text("CLASS PHOTO", 0.42, (0, 0.45, 0.22), M["Ink2"], depth=0.02)
SK = ["#f3d3b4", "#f6d8bc", "#efcba8", "#f8dec6"]; HAIRC = ["#4a2e22", "#8a5634", "#c99a48", "#2e2420", "#b07a3a", "#3a2a1e"]
TOPS = ["#36b3a2", "#e85d75", "#5aa05a", "#e8b23a", "#3a8ac0", "#c86ab0", "#7b4fc9", "#f39a3d"]
k = 0
for r, y in enumerate((3.55, 2.45)):
    for c in range(5 if r == 0 else 4):
        x = -2.3 + c * 1.15 if r == 0 else -1.7 + c * 1.15
        if r == 1 and c == 2:          # Dex: smeared ghosts of one face, the camera "could not handle" it
            for g, (dx, dy) in enumerate(((-0.16, 0.04), (-0.06, -0.03), (0.06, 0.05), (0.17, -0.02))):
                m.box((0.62, 0.62, 0.03), (x + dx, y + dy, 0.2 + g * 0.012), mat(f"Blur{g}", ["#d7e1ea", "#c9d6e2", "#bfd0de", "#d0dce6"][g], 0.95), bevel=0.12)
                m.box((0.8, 0.4, 0.03), (x + dx, y - 0.5 + dy, 0.2 + g * 0.012), mat(f"BlurB{g}", ["#b8c6a0", "#aebd96", "#c2cfac", "#b4c39c"][g], 0.95), bevel=0.1)
            continue
        m.box((0.8, 0.42, 0.04), (x, y - 0.5, 0.2), mat(f"PTop{k}", TOPS[k % len(TOPS)], 0.85), bevel=0.08)
        m.box((0.56, 0.56, 0.04), (x, y, 0.21), mat(f"PSkin{k}", SK[k % 4], 0.85), bevel=0.12)
        m.box((0.6, 0.2, 0.04), (x, y + 0.26, 0.22), mat(f"PHair{k}", HAIRC[k % 6], 0.85), bevel=0.06)
        for ex in (-0.12, 0.12):
            m.box((0.07, 0.07, 0.02), (x + ex, y + 0.04, 0.235), M["Ink2"], bevel=0.0)
        m.box((0.2, 0.04, 0.02), (x, y - 0.13, 0.235), M["Ink2"], bevel=0.0)
        k += 1
m.finish(); export("public/models/props/class_photo.glb")

# ---------- picture day: tripod camera + stand sign ----------
reset(); M = mats(); m = Model("PictureDay", node("PictureDay"))
for ang in (0, 120, 240):
    import math
    a = math.radians(ang)
    m.box((0.1, 3.4, 0.1), (math.sin(a) * 0.55, 1.6, math.cos(a) * 0.55), M["Leg"], bevel=0.02, rot=(math.cos(a) * -10, 0, math.sin(a) * 10))
m.box((1.3, 0.9, 0.8), (0, 3.6, 0), M["Mic"], bevel=0.08)
m.cyl(0.32, 0.5, (0, 3.6, 0.6), M["Mic"], segs=16, rot=(90, 0, 0))
m.cyl(0.24, 0.04, (0, 3.6, 0.86), M["Grille"], segs=16, rot=(90, 0, 0))
m.box((0.36, 0.2, 0.3), (0.3, 4.15, -0.1), M["Leg"], bevel=0.04)          # flash
easel(m, M, 3.2, 0, 2.8, 1.6, [("PICTURE", 0.45, "Ink2"), ("DAY", 0.6, "Ink")], y0=1.4)
m.finish(); export("public/models/props/picture_day.glb")
