# Mask Off rooms (2026-12-09): Dex's bedroom (night) and the math classroom (day), one GLB, far apart.
#   /Volumes/Blender/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/environments/mask_off_rooms.py
# -> public/models/environments/mask_off_rooms.glb
# Layout (engine studs, open toward +z = the camera; no ceiling, no front wall):
#   BEDROOM at the origin: floor x -10..10, z -8..6; back wall z -8 with a wide window (x -4..4, y 3..8) looking at a
#     party house across the street (z -34, lit windows, string lights); bed x 4..9, desk + lamp x -9..-5.
#     Cracked mirror: frame at z 3.2 facing -z, opening x -1.9..1.9, y 1.2..6.6. Stand Dex at (0, -1.5) yaw 0 and put the
#     camera just behind the mirror (0, 4.2, 4.2) looking at (0, 4.0, -2): the view is "from inside the mirror".
#   CLASSROOM at x 60: floor x 46..74, z -12..10; chalkboard on the back wall z -12; window wall x 46; desks in 3 rows x 3
#     at x 54/60/66, z -4/1/6 (desk tops y 2.3, chair seat tops y 1.43 at desk z + 1.5, facing -z). Kids sit with the
#     "sit" clip at y 0.2 (scale 0.82). Class photo hangs on the right wall x 74 (see props/class_photo).
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import Model, mat, node, reset, export

reset()
R = random.Random(5)
root = node("MaskOffRooms")
M = {k: mat(k, *v) for k, v in {
    "Floor": ("#b98a5e", 0.8), "Floor2": ("#a87a50", 0.8), "Wall": ("#c9d4e6", 0.9), "WallB": ("#e8dcc4", 0.9), "Trim": ("#ebe6da", 0.75),
    "Frame": ("#3d434e", 0.6), "Glass": ("#3a4a6a", 0.15), "Bed": ("#4a6aa8", 0.85), "Sheet": ("#f2efe6", 0.9), "Wood": ("#9c6a40", 0.75),
    "Rug": ("#7a5aa8", 0.95), "Poster1": ("#e85d75", 0.8), "Poster2": ("#f2c14e", 0.8), "Crack": ("#eef3fa", 0.3), "Mirror": ("#c6ccd6", 0.4),
    "Grass": ("#3f6a3a", 0.95), "Night": ("#2a3550", 0.9), "House": ("#d8c8b0", 0.9), "Roof": ("#58708f", 0.8), "Board": ("#2f5a46", 0.85),
    "Chalk": ("#f4f1e6", 0.9), "Desk": ("#d9b98a", 0.7), "Steel": ("#7d838c", 0.45), "Seat": ("#3a8ac0", 0.6), "Clock": ("#f7f4ec", 0.6),
    "Sky": ("#a9cbe8", 0.9), "Lawn": ("#79c254", 0.95), "Tree": ("#57b04a", 0.85),
}.items()}
M["Lamp"] = mat("Lamp", "#fff4d6", 0.4, emit="#ffe7b0", emit_strength=2.0)
M["Party"] = mat("GlassShop", "#ffcf8a", 0.12, emit="#ffb860", emit_strength=1.6)
M["PartyPink"] = mat("PartyPink", "#ff7ab0", 0.3, emit="#ff5aa0", emit_strength=2.4)
M["PartyBlue"] = mat("PartyBlue", "#7ad0ff", 0.3, emit="#5ab8ff", emit_strength=2.4)
LIGHTS = [0]


def light(kind, at):
    LIGHTS[0] += 1
    node(f"Light_{kind}_{LIGHTS[0]}", at, parent=root)


# ================= BEDROOM =================
b = Model("Bedroom", root)
b.box((20, 0.4, 14), (0, -0.2, -1), M["Floor"], bevel=0.02)
for i in range(-9, 10, 2):
    b.box((0.06, 0.02, 14), (i, 0.01, -1), M["Floor2"], bevel=0.0)
b.box((9, 0.06, 6), (0, 0.04, -2), M["Rug"], bevel=0.03)
for x0, x1 in ((-10, -4.4), (4.4, 10)):                              # back wall around the window
    b.box((x1 - x0, 10, 0.5), ((x0 + x1) / 2, 5, -8.25), M["Wall"], bevel=0.02)
b.box((8.8, 3.0, 0.5), (0, 1.5, -8.25), M["Wall"], bevel=0.02)
b.box((8.8, 1.8, 0.5), (0, 9.1, -8.25), M["Wall"], bevel=0.02)
b.box((8.8, 0.3, 0.3), (0, 3.0, -7.95), M["Trim"], bevel=0.05)
for x in (-4.3, 0, 4.3):
    b.box((0.22, 5.2, 0.22), (x, 5.6, -8.15), M["Frame"], bevel=0.03)
b.box((8.8, 0.22, 0.22), (0, 8.15, -8.15), M["Frame"], bevel=0.03)
for sx in (-1, 1):
    b.box((0.5, 10, 14), (sx * 10.25, 5, -1), M["Wall"], bevel=0.02)
b.box((2.2, 2.8, 0.06), (-6.5, 6.2, -7.97), M["Poster1"], bevel=0.02)
b.box((1.8, 2.4, 0.06), (7.0, 6.4, -7.97), M["Poster2"], bevel=0.02)
b.box((5, 1.4, 8), (7, 0.9, -4), M["Wood"], bevel=0.08)              # bed
b.box((4.8, 0.6, 7.8), (7, 1.9, -4), M["Bed"], bevel=0.15)
b.box((3.4, 0.5, 1.4), (7, 2.4, -7.2), M["Sheet"], bevel=0.2)
b.box((4.4, 0.22, 2.4), (-7, 2.6, -6.6), M["Wood"], bevel=0.05)      # desk
for dx in (-2.0, 2.0):
    b.box((0.2, 2.5, 2.2), (-7 + dx, 1.25, -6.6), M["Wood"], bevel=0.03)
b.cyl(0.35, 0.12, (-8.2, 2.78, -7.0), M["Steel"], segs=12)          # desk lamp
b.cyl(0.06, 1.2, (-8.2, 3.4, -7.0), M["Steel"], segs=8)
b.cyl(0.45, 0.5, (-8.0, 4.0, -6.8), M["Steel"], segs=12, r2=0.2, rot=(30, 0, 0))
b.ball(0.18, (-8.0, 3.8, -6.6), M["Lamp"])
light("window", (-7.6, 4.2, -6.2))
light("window", (0, 9.0, 0))                                         # the room's ceiling light
# the cracked mirror, seen from behind its glass (camera inside it): frame + cracks across the opening
mm = Model("Mirror", root)
for sx in (-1, 1):
    mm.box((0.5, 5.9, 0.3), (sx * 2.15, 3.9, 3.2), M["Wood"], bevel=0.06)
for y in (0.95, 6.85):
    mm.box((4.8, 0.5, 0.3), (0, y, 3.2), M["Wood"], bevel=0.06)
for (x, y, ln, ang) in ((0.6, 5.2, 2.6, 38), (-0.4, 4.6, 1.9, -24), (1.1, 3.3, 1.6, -62), (-1.2, 2.2, 1.7, 50), (0.2, 6.2, 1.1, 10), (-1.4, 5.9, 0.9, -70)):
    mm.box((ln, 0.035, 0.02), (x, y, 3.1), M["Crack"], bevel=0.0, rot=(0, 0, ang))
mm.finish()
# across the street: the party house, lawn, string lights (glow at night)
p = Model("Party", root)
p.box((70, 0.2, 30), (0, -0.1, -30), M["Grass"], bevel=0.0)
p.box((26, 12, 10), (0, 6, -38), M["House"], bevel=0.1)
p.prism(28, 6, 12, (0, 15, -38), M["Roof"])
for x in (-9, -3, 3, 9):
    for y in (3.5, 8.5):
        p.box((3.2, 2.6, 0.2), (x, y, -32.9), M["Party"], bevel=0.04)
for i in range(22):                                                  # string lights along the eaves
    x = -12 + i * 24 / 21
    p.ball(0.28, (x, 11.6 - 0.6 * abs((i % 6) - 2.5) / 2.5, -32.5), M["PartyPink" if i % 2 else "PartyBlue"], subdiv=1)
light("shop", (0, 11, -30)); light("porch", (-6, 4, -30)); light("porch", (6, 4, -30))
p.box((120, 40, 1), (0, 20, -60), M["Night"], bevel=0.0)              # night backdrop
p.finish()
b.finish()

# ================= CLASSROOM (x 60) =================
c = Model("Classroom", root)
X = 60
c.box((28, 0.4, 22), (X, -0.2, -1), M["Floor"], bevel=0.02)
c.box((28, 11, 0.5), (X, 5.5, -12.25), M["WallB"], bevel=0.02)
c.box((0.5, 11, 22), (X + 14.25, 5.5, -1), M["WallB"], bevel=0.02)
c.box((0.5, 3, 22), (X - 14.25, 1.5, -1), M["WallB"], bevel=0.02)     # window wall: low wall + glass band + top
c.box((0.5, 2.6, 22), (X - 14.25, 9.7, -1), M["WallB"], bevel=0.02)
c.box((0.3, 5.4, 22), (X - 14.35, 5.7, -1), M["Sky"], bevel=0.0)
for z in range(-11, 10, 4):
    c.box((0.3, 5.4, 0.25), (X - 14.1, 5.7, z), M["Frame"], bevel=0.03)
c.box((16, 5, 0.2), (X, 5.8, -11.95), M["Frame"], bevel=0.05)
c.box((15.4, 4.4, 0.2), (X, 5.8, -11.85), M["Board"], bevel=0.02)
c.text("MATH", 0.9, (X - 4.5, 7.2, -11.72), M["Chalk"], depth=0.02)
c.text("x + 7 = 12", 0.6, (X + 2.5, 6.9, -11.72), M["Chalk"], depth=0.02)
c.text("2x = 18", 0.6, (X + 2.5, 5.6, -11.72), M["Chalk"], depth=0.02)
c.text("x = ?", 0.6, (X - 3.5, 5.0, -11.72), M["Chalk"], depth=0.02)
c.cyl(0.8, 0.15, (X + 10, 8.6, -11.9), M["Clock"], segs=20, rot=(90, 0, 0))
for dx in (-6, 0, 6):
    for dz in (-4, 1, 6):
        x, z = X + dx, dz
        c.box((3.0, 0.18, 2.0), (x, 2.3, z), M["Desk"], bevel=0.04)
        for ex in (-1.3, 1.3):
            c.box((0.14, 2.2, 0.14), (x + ex, 1.1, z), M["Steel"], bevel=0.02)
        c.box((1.5, 0.16, 1.4), (x, 1.35, z + 1.5), M["Seat"], bevel=0.04)
        c.box((1.5, 1.4, 0.14), (x, 2.2, z + 2.15), M["Seat"], bevel=0.04)
        for ex in (-0.6, 0.6):
            c.box((0.12, 1.3, 0.12), (x + ex, 0.65, z + 1.5), M["Steel"], bevel=0.02)
c.finish()
# outside the classroom window: lawn and trees (day)
o = Model("SchoolYard", root)
o.box((40, 0.2, 60), (X - 40, -0.1, -1), M["Lawn"], bevel=0.0)
for z in (-20, -6, 8, 22):
    o.cyl(0.5, 6, (X - 26, 3, z), M["Wood"], segs=8)
    o.ball(3.2, (X - 26, 8, z), M["Tree"])
o.finish()
export("public/models/environments/mask_off_rooms.glb")
