# Maple Corner (test environment, 2026-12-08): a sunny suburban street corner for the Blender pipeline test.
#   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P blender/environments/maple_corner.py
# -> public/models/environments/maple_corner.glb      (shot: "set": "model", "setParams": {"file": "models/environments/maple_corner.glb"})
#
# Layout (engine studs; +z = toward the default camera; a kid is about 4.2 tall):
#   main road along x at z 6..22, near sidewalk z -2..6 (top at y 0), far sidewalk z 22..28
#   cross road along z at x 40..56; corner shop x 10..32 facing +z at z -6; modern house x -34..-8; gabled house x -72..-46
#   park with playground x 64..96 beyond the cross road; houses across the main road face -z.
import os, sys, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
from blocky import Model, mat, node, reset, export

reset()
R = random.Random(7)
RW = random.Random(11)  # lit windows only: keeps R's sequence (the approved layout) unchanged
root = node("MapleCorner")
M = {k: mat(k, *v) if isinstance(v, tuple) else mat(k, v) for k, v in {
    "Grass": ("#79c254", 0.95), "GrassDark": ("#5faa44", 0.95), "Asphalt": ("#555b66", 0.9), "Paint": ("#f4f1e6", 0.8), "PaintYellow": ("#f2c537", 0.8),
    "Slab": ("#dcd8cf", 0.9), "Slab2": ("#d2cdc3", 0.9), "Curb": ("#c3beb3", 0.9), "Concrete": ("#cfcac0", 0.9),
    "Render": ("#d8d0c1", 0.9), "Plinth": ("#5d626b", 0.8), "Wood": ("#b98150", 0.75), "WoodDark": ("#9c6a40", 0.75), "RoofDark": ("#454a55", 0.8),
    "Frame": ("#3d434e", 0.6), "Glass": ("#9fcfe9", 0.15), "GlassLit": ("#9fcfe9", 0.15), "GlassShop": ("#55779a", 0.12), "Shine": ("#cfe6f5", 0.2), "Teal": ("#2d9690", 0.6), "Metal": ("#9aa0a8", 0.4),
    "Garage": ("#e4e2dc", 0.7), "Yellow": ("#f4da8a", 0.85), "Trim": ("#ebe6da", 0.75), "Terracotta": ("#bd5a41", 0.8), "Shutter": ("#4b8a66", 0.7),
    "DoorRed": ("#d14b3e", 0.6), "Brick": ("#c56a4b", 0.9), "Mortar": ("#e7d4c2", 0.9), "Cream": ("#efe3c9", 0.8), "SignGreen": ("#2f6b52", 0.6),
    "AwnRed": ("#e2473f", 0.8), "AwnWhite": ("#f7f2e7", 0.8), "Crate": ("#b88a55", 0.85), "Apple": ("#e0483e", 0.5), "Orange": ("#f39a32", 0.5),
    "Lime": ("#93c94a", 0.5), "Banana": ("#f5d54a", 0.5), "Bark": ("#8a5f3e", 0.9), "Leaf": ("#57b04a", 0.85), "Leaf2": ("#6cc456", 0.85),
    "Leaf3": ("#4a9e42", 0.85), "Hedge": ("#4f9a45", 0.9), "Soil": ("#7a5a42", 0.95), "Pole": ("#4a5560", 0.5), "Red": ("#d83c34", 0.5),
    "Bin": ("#3f7f5a", 0.6), "BinBlue": ("#3f6fb0", 0.6), "Flower1": ("#f06a8a", 0.7), "Flower2": ("#f8d44a", 0.7), "Flower3": ("#a77be0", 0.7),
    "Flower4": ("#ffffff", 0.7), "Sand": ("#ecd9a8", 0.95), "Slide": ("#f2b632", 0.5), "PlayBlue": ("#3a8ee0", 0.5), "PlayRed": ("#e9553f", 0.5),
    "PastelBlue": ("#a9cbe8", 0.85), "PastelPink": ("#f2c3c6", 0.85), "PastelMint": ("#bfe3c9", 0.85), "RoofBlue": ("#58708f", 0.8), "RoofBrown": ("#8c5c45", 0.8),
}.items()}
M["Lamp"] = mat("Lamp", "#fff4d6", 0.4, emit="#ffe7b0", emit_strength=2.0)
M["AwnWhite"] = mat("AwnWhiteLit", "#f7f2e7", 0.8, emit="#f7f2e7", emit_strength=0.22)  # stays cream in the awning's shade
M["Porch"] = mat("PorchLight", "#fff4d6", 0.4, emit="#ffd890", emit_strength=1.5)


def window(m, x, y0, w, h, zf, f=1, frame="Frame", muntins=True, sill="Trim", glass="Glass"):
    """window on a wall whose face is at z = zf, facing +z (f = 1) or -z (f = -1); y0 = bottom"""
    yc = y0 + h / 2
    m.box((w + 0.4, h + 0.4, 0.2), (x, yc, zf + f * 0.1), M[frame], bevel=0.05)
    if glass == "Glass" and RW.random() < 0.6:
        glass = "GlassLit"                                                           # lit from inside at night
    m.box((w, h, 0.1), (x, yc, zf + f * 0.17), M[glass], bevel=0.0)
    if muntins:
        m.box((0.12, h, 0.08), (x, yc, zf + f * 0.24), M[frame], bevel=0.0)
        m.box((w, 0.12, 0.08), (x, yc + h * 0.12, zf + f * 0.24), M[frame], bevel=0.0)
    if sill:
        m.box((w + 0.8, 0.18, 0.45), (x, y0 - 0.25, zf + f * 0.22), M[sill], bevel=0.04)


def tree(m, x, z, s=1.0):
    m.cyl(0.45 * s, 6 * s, (x, 3 * s, z), M["Bark"], segs=10)
    for dx, dy, dz, r, k in [(0, 8.2, 0, 3.0, "Leaf"), (1.6, 7.0, 0.8, 2.2, "Leaf2"), (-1.5, 7.2, -0.6, 2.3, "Leaf3"), (0.3, 9.8, -0.4, 2.0, "Leaf2"), (-0.6, 7.4, 1.6, 1.9, "Leaf")]:
        m.ball(r * s, (x + dx * s, dy * s, z + dz * s), M[k], scale=(1, 0.9, 1))


LIGHTS = [0]


def light(kind, at):
    """marker empty the engine turns into a warm point light when the look has practicals (night)"""
    LIGHTS[0] += 1
    node(f"Light_{kind}_{LIGHTS[0]}", at, parent=root)


def lamp(m, x, z, f=1):
    m.cyl(0.2, 0.5, (x, 0.25, z), M["Pole"], segs=10, r2=0.16)
    m.cyl(0.14, 9.2, (x, 4.8, z), M["Pole"], segs=10)
    m.box((0.18, 0.18, 1.9), (x, 9.3, z - f * 0.85), M["Pole"], bevel=0.04)
    m.box((0.8, 0.35, 1.1), (x, 9.25, z - f * 1.75), M["Pole"], bevel=0.08)
    m.box((0.62, 0.08, 0.9), (x, 9.04, z - f * 1.75), M["Lamp"], bevel=0.0)
    light("street", (x, 8.6, z - f * 1.75))


def flowers(m, x0, x1, z, y=0.0, depth=0.9):
    m.box((x1 - x0, 0.5, depth), ((x0 + x1) / 2, y + 0.25, z), M["Soil"], bevel=0.05)
    x = x0 + 0.35
    while x < x1 - 0.3:
        m.box((0.32, 0.7, 0.32), (x, y + 0.7, z + R.uniform(-0.2, 0.2)), M["Leaf3"], bevel=0.08)
        m.box((0.42, 0.3, 0.42), (x, y + 1.15, z + R.uniform(-0.2, 0.2)), M[R.choice(["Flower1", "Flower2", "Flower3", "Flower4"])], bevel=0.1)
        x += R.uniform(0.45, 0.7)


def simple_house(m, x, z, w, d, h, wall, roof, f=-1, door="Teal"):
    """background house: front face at z, facing f (-1 = toward -z)"""
    zc = z - f * d / 2
    m.box((w, h, d), (x, h / 2, zc), M[wall], bevel=0.08)
    m.box((w + 0.3, 0.5, d + 0.3), (x, 0.25, zc), M["Plinth"], bevel=0.04)
    m.prism(d + 2, h * 0.55, w + 1.2, (x, h, zc), M[roof], rot=(0, 90, 0))
    m.box((2.6, 6.5, 0.2), (x, 3.25, z + f * 0.1), M[door], bevel=0.05)
    for wx in (x - w * 0.3, x + w * 0.3):
        window(m, wx, 2.4, 3.2, 3.6, z, f)
    window(m, x, h - 4.0, 3.0, 2.6, z, f, sill=None)


# ---------- ground, roads, sidewalks ----------
g = Model("Ground", root)
g.box((600, 0.3, 600), (0, -0.45, 0), M["GrassDark"], bevel=0)                       # base under everything
for (x0, x1, z0, z1) in [(-300, 34, -300, -2), (62, 300, -300, -2), (-300, 300, 28, 300)]:
    g.box((x1 - x0, 0.3, z1 - z0), ((x0 + x1) / 2, -0.17, (z0 + z1) / 2), M["Grass"], bevel=0)   # lots, top -0.02
g.box((600, 0.3, 16), (0, -0.4, 14), M["Asphalt"], bevel=0)                          # main road, top -0.25
g.box((16, 0.3, 300), (48, -0.4, -144), M["Asphalt"], bevel=0)                       # cross road
for x in range(-300, 300, 8):                                                        # centre dashes (gap at the junction)
    if not 38 < x < 58:
        g.box((4, 0.04, 0.35), (x, -0.23, 14), M["PaintYellow"], bevel=0)
for z in range(-296, 0, 8):
    g.box((0.35, 0.04, 4), (48, -0.23, z), M["PaintYellow"], bevel=0)
for z in range(8, 22, 2):                                                            # zebra across the main road
    g.box((5.4, 0.04, 1.0), (37, -0.23, z + 0.5), M["Paint"], bevel=0)
for x in range(41, 56, 2):                                                           # zebra across the cross road
    g.box((1.0, 0.04, 6.0), (x + 0.5, -0.23, 2), M["Paint"], bevel=0)
g.box((16, 0.04, 0.5), (48, -0.23, -1.5), M["Paint"], bevel=0)                       # stop line


def sidewalk_x(x0, x1, z0, z1, curb_z):
    x = x0
    while x < x1:
        step = min(4, x1 - x)
        g.box((step - 0.08, 0.3, z1 - z0 - 0.08), (x + step / 2, -0.15, (z0 + z1) / 2), M["Slab" if int(x // 4) % 3 else "Slab2"], bevel=0.03, segs=1)
        x += step
    g.box((x1 - x0, 0.42, 0.5), ((x0 + x1) / 2, -0.19, curb_z), M["Curb"], bevel=0.05, segs=1)


def sidewalk_z(z0, z1, x0, x1, curb_x):
    z = z0
    while z < z1:
        step = min(4, z1 - z)
        g.box((x1 - x0 - 0.08, 0.3, step - 0.08), ((x0 + x1) / 2, -0.15, z + step / 2), M["Slab" if int(z // 4) % 3 else "Slab2"], bevel=0.03, segs=1)
        z += step
    g.box((0.5, 0.42, z1 - z0), (curb_x, -0.19, (z0 + z1) / 2), M["Curb"], bevel=0.05, segs=1)


sidewalk_x(-140, 40, -2, 6, 6.0)
sidewalk_x(56, 140, -2, 6, 6.0)
sidewalk_x(-140, 140, 22, 28, 22.0)
sidewalk_z(-120, -2, 34, 40, 40.0)
sidewalk_z(-120, -2, 56, 62, 56.0)
g.finish()

# ---------- house A: modern two-storey (x -34..-8, front at z -20) ----------
a = Model("HouseModern", root)
a.box((26, 9, 14), (-21, 4.5, -27), M["Render"], bevel=0.12)
a.box((26.3, 0.7, 14.3), (-21, 0.35, -27), M["Plinth"], bevel=0.05)
a.box((18, 8, 13), (-24, 13, -27.5), M["Wood"], bevel=0.1)
for i in range(29):                                                                  # vertical cladding slats
    x = -32.7 + i * 0.62
    a.box((0.28, 7.8, 0.14), (x, 13, -20.95), M["WoodDark" if i % 2 else "Wood"], bevel=0.03, segs=1)
a.box((19, 0.6, 14), (-24, 17.3, -27.5), M["RoofDark"], bevel=0.06)
a.box((26.6, 0.5, 14.6), (-21, 9.2, -27), M["RoofDark"], bevel=0.06)               # ground-floor roof / balcony edge
for x in (-14.8, -8.2):                                                              # balcony glass rail on the garage roof
    a.box((0.12, 1.4, 6), (x, 10.2, -23.2), M["Metal"], bevel=0.02)
a.box((6.6, 1.2, 0.1), (-11.5, 10.1, -20.3), M["Glass"], bevel=0.0)
a.box((6.8, 0.1, 0.16), (-11.5, 10.8, -20.3), M["Metal"], bevel=0.02)
window(a, -27.5, 2.2, 8, 5.2, -20, sill=None)                                         # picture window
a.box((8.6, 0.25, 0.7), (-27.5, 7.75, -19.7), M["Frame"], bevel=0.04)
window(a, -29.5, 11.0, 4, 3.8, -21, muntins=False, sill=None)
window(a, -20.5, 11.0, 4, 3.8, -21, muntins=False, sill=None)
a.box((3.2, 7.2, 0.22), (-19.8, 3.6, -19.9), M["Frame"], bevel=0.04)                # front door
a.box((2.6, 6.8, 0.2), (-19.8, 3.5, -19.78), M["Teal"], bevel=0.04)
a.box((0.4, 4.6, 0.12), (-18.85, 3.8, -19.64), M["Glass"], bevel=0.0)
a.box((0.12, 1.2, 0.25), (-20.6, 3.4, -19.6), M["Metal"], bevel=0.03)
a.box((5.2, 0.35, 3.0), (-19.8, 7.6, -18.6), M["RoofDark"], bevel=0.05)             # door canopy
a.box((0.4, 0.6, 0.3), (-17.6, 5.4, -19.8), M["Porch"], bevel=0.06)
light("porch", (-17.6, 5.2, -18.6))
a.text("12", 0.9, (-17.6, 6.5, -19.85), M["Frame"], depth=0.1)
a.box((7.0, 6.6, 0.2), (-11.6, 3.5, -19.9), M["Frame"], bevel=0.04)                 # garage
a.box((6.6, 6.3, 0.2), (-11.6, 3.45, -19.8), M["Garage"], bevel=0.03)
for k in range(5):
    a.box((6.5, 0.08, 0.06), (-11.6, 1.0 + k * 1.25, -19.68), M["Plinth"], bevel=0.0)
for x in (-31.5, -24.0):                                                             # planters
    a.box((3.6, 1.1, 1.3), (x, 0.55, -18.6), M["Concrete"], bevel=0.08)
    flowers(a, x - 1.6, x + 1.6, -18.6, y=0.6, depth=0.9)
for z in range(-19, -2, 2):                                                          # stepping-stone path
    a.box((2.2, 0.12, 1.4), (-19.8, 0.0, z + 0.5), M["Slab2"], bevel=0.04)
a.box((7.2, 0.12, 18), (-11.6, 0.0, -11), M["Concrete"], bevel=0.03, segs=1)       # driveway
for x0, x1 in [(-34, -21.5), (-18.2, -15.6)]:                                        # hedge along the sidewalk
    a.box((x1 - x0, 1.6, 1.2), ((x0 + x1) / 2, 0.8, -2.9), M["Hedge"], bevel=0.3)
tree(a, -30, -11, 0.85)
a.cyl(0.12, 3.2, (-22.6, 1.6, -2.5), M["Pole"], segs=8)                              # mailbox
a.box((0.9, 0.8, 1.4), (-22.6, 3.4, -2.5), M["BinBlue"], bevel=0.2)
a.box((0.08, 0.5, 0.2), (-22.1, 3.8, -2.2), M["Red"], bevel=0.02)
for x, col in [(-7.0, "Bin"), (-5.9, "BinBlue")]:                                    # wheelie bins by the drive
    a.box((0.95, 1.6, 1.0), (x, 0.9, -3.0), M[col], bevel=0.08)
    a.box((1.05, 0.14, 1.12), (x, 1.75, -3.05), M[col], bevel=0.05)
    a.cyl(0.18, 0.12, (x, 0.18, -3.4), M["Frame"], segs=10, rot=(0, 0, 90))
a.finish()

# ---------- house B: pastel gabled (x -72..-46, front at z -18) ----------
b = Model("HouseGabled", root)
b.box((26, 13, 14), (-59, 6.5, -25), M["Yellow"], bevel=0.1)
for k in range(23):                                                                  # lap siding
    b.box((26.05, 0.1, 0.1), (-59, 0.9 + k * 0.55, -17.98), M["Trim"] if k % 6 == 0 else M["Mortar"], bevel=0.0)
for x in (-71.9, -46.1):
    b.box((0.5, 13, 0.5), (x, 6.5, -18.1), M["Trim"], bevel=0.05)
b.box((26.4, 0.7, 14.4), (-59, 0.35, -25), M["Plinth"], bevel=0.05)
b.prism(17, 7.5, 28, (-59, 13, -25), M["Terracotta"], rot=(0, 90, 0))
b.box((28.4, 0.4, 0.5), (-59, 13.0, -16.9), M["Trim"], bevel=0.05)
b.box((2.2, 5, 2.2), (-51, 18, -27), M["Brick"], bevel=0.06)                        # chimney
b.box((2.6, 0.4, 2.6), (-51, 20.6, -27), M["Plinth"], bevel=0.05)
for x in (-66.5, -51.5):
    window(b, x, 2.4, 3.6, 4.2, -18)
    for sx in (-1, 1):
        b.box((1.1, 4.6, 0.18), (x + sx * 2.55, 4.5, -17.85), M["Shutter"], bevel=0.04)
    window(b, x, 8.6, 3.2, 3.4, -18)
window(b, -59, 8.6, 3.2, 3.4, -18)
b.box((3.6, 7.6, 0.22), (-59, 3.8, -17.9), M["Trim"], bevel=0.04)                   # front door
b.box((3.0, 7.0, 0.2), (-59, 3.7, -17.78), M["DoorRed"], bevel=0.04)
b.ball(0.16, (-58.0, 3.6, -17.6), M["Banana"])
b.box((13, 0.7, 4.4), (-59, 0.35, -15.8), M["Trim"], bevel=0.06)                     # porch deck, steps, posts, roof
b.box((4, 0.35, 1.2), (-59, 0.18, -13.1), M["Trim"], bevel=0.05)
for x in (-65, -53):
    b.box((0.5, 7, 0.5), (x, 4.2, -14.0), M["Trim"], bevel=0.06)
b.box((14, 0.4, 5.2), (-59, 8.0, -15.6), M["Terracotta"], bevel=0.06, rot=(-8, 0, 0))
flowers(b, -71, -66.5, -16.8)
flowers(b, -51.5, -47, -16.8)
for x in [v * 1.15 - 72 for v in range(23)]:                                         # picket fence with a gate gap
    if -61 < x < -57:
        continue
    b.box((0.4, 2.2, 0.16), (x, 1.1, -2.6), M["Trim"], bevel=0.05)
    b.prism(0.4, 0.3, 0.16, (x, 2.2, -2.6), M["Trim"])
for x0, x1 in [(-72, -61), (-57, -46)]:
    b.box((x1 - x0, 0.2, 0.12), ((x0 + x1) / 2, 0.8, -2.75), M["Trim"], bevel=0.03)
    b.box((x1 - x0, 0.2, 0.12), ((x0 + x1) / 2, 1.7, -2.75), M["Trim"], bevel=0.03)
for z in range(-13, -2, 2):
    b.box((2.4, 0.12, 1.4), (-59, 0.0, z + 0.5), M["Slab"], bevel=0.04)
tree(b, -68, -8, 1.0)
light("porch", (-59, 7.2, -15.2))
b.finish()

# ---------- corner shop (x 10..32, front at z -6) ----------
s = Model("CornerShop", root)
s.box((22, 12, 16), (21, 6, -14), M["Brick"], bevel=0.08)
for k in range(28):                                                                  # mortar courses, front and side
    y = 0.45 + k * 0.42
    s.box((22.04, 0.06, 0.06), (21, y, -5.99), M["Mortar"], bevel=0.0)
    s.box((0.06, 0.06, 16.04), (31.99, y, -14), M["Mortar"], bevel=0.0)
for _ in range(60):                                                                  # a few proud bricks for texture
    s.box((0.8, 0.36, 0.06), (R.uniform(10.6, 31.4), 0.66 + R.randrange(27) * 0.42, -5.97), M["Terracotta"], bevel=0.0)
s.box((22.8, 0.7, 16.8), (21, 12.35, -14), M["Cream"], bevel=0.08)                   # parapet cap and cornice
s.box((22.4, 0.3, 0.4), (21, 11.6, -5.75), M["Cream"], bevel=0.04)
s.box((22.2, 1.0, 0.3), (21, 0.5, -5.85), M["Cream"], bevel=0.04)                    # stall riser
for x0, x1 in [(11.2, 19.0), (23.0, 30.8)]:                                          # shop windows
    window(s, (x0 + x1) / 2, 1.3, x1 - x0, 4.9, -6, frame="Cream", muntins=False, sill=None, glass="GlassShop")
    s.box((x1 - x0 - 0.4, 0.5, 0.06), ((x0 + x1) / 2, 5.6, -5.7), M["Cream"], bevel=0.0)
    for k, (dx, w) in enumerate([(-1.6, 0.5), (-0.7, 0.22), (2.2, 0.4)]):              # reflection streaks
        s.box((w, 5.4, 0.02), ((x0 + x1) / 2 + dx, 3.75, -5.74), M["Shine"], bevel=0.0, rot=(0, 0, -28))
    for k in range(5):                                                               # shelves of goods behind the glass
        s.box((x1 - x0 - 0.6, 0.12, 0.04), ((x0 + x1) / 2, 2.0 + k * 0.9, -5.76), M["Crate"], bevel=0.0)
        for j in range(int((x1 - x0) / 0.7)):
            s.box((0.42, R.uniform(0.35, 0.6), 0.03), (x0 + 0.5 + j * 0.7, 2.3 + k * 0.9, -5.755), M[R.choice(["Apple", "Orange", "Lime", "Banana", "PlayBlue", "Flower3"])], bevel=0.0)
s.box((3.4, 6.9, 0.22), (21, 3.45, -5.9), M["Cream"], bevel=0.04)                   # glass door
s.box((2.8, 6.4, 0.12), (21, 3.35, -5.76), M["GlassShop"], bevel=0.0)
s.box((0.12, 1.4, 0.2), (22.0, 3.4, -5.6), M["Metal"], bevel=0.03)
s.box((1.6, 0.6, 0.06), (21, 4.9, -5.66), M["AwnWhite"], bevel=0.0)
s.text("OPEN", 0.42, (21, 4.9, -5.62), M["Red"], depth=0.04)
for i in range(19):                                                                  # striped awning + scalloped valance
    x = 10.6 + i * 1.15 + 0.575
    col = M["AwnRed" if i % 2 == 0 else "AwnWhite"]
    s.box((1.15, 0.12, 3.6), (x, 7.25, -4.35), col, bevel=0.0, rot=(-22, 0, 0))
    s.box((1.15, 0.55, 0.1), (x, 6.35, -2.65), col, bevel=0.0)
s.box((14.5, 2.5, 0.35), (21, 9.6, -5.8), M["SignGreen"], bevel=0.1)               # sign
s.box((15.0, 2.9, 0.2), (21, 9.6, -5.95), M["Cream"], bevel=0.06)
s.text("CORNER SHOP", 1.5, (21, 9.55, -5.55), M["Cream"], depth=0.16)
for x in (12.0, 30.0):                                                               # wall lamps
    s.box((0.3, 0.8, 0.5), (x, 9.6, -5.6), M["Pole"], bevel=0.05)
    s.box((0.6, 0.5, 0.6), (x, 9.0, -5.25), M["Lamp"], bevel=0.12)
    light("shop", (x, 8.6, -4.6))
for i, k in enumerate(["Apple", "Orange", "Lime", "Banana"]):                         # fruit stand under the awning
    x = 12.2 + i * 1.75
    s.box((1.6, 1.8, 1.5), (x, 0.9, -4.7), M["Crate"], bevel=0.06)
    s.box((1.66, 0.12, 1.56), (x, 1.3, -4.7), M["WoodDark"], bevel=0.02)
    for j in range(6):
        s.ball(0.3, (x - 0.45 + (j % 3) * 0.45, 1.95, -5.0 + (j // 3) * 0.55), M[k], subdiv=1)
s.box((1.6, 2.4, 0.12), (19.6, 1.2, -3.6), M["SignGreen"], bevel=0.04, rot=(-12, 0, 0))   # A-frame board
s.text("SNACKS", 0.36, (19.6, 1.6, -3.42), M["AwnWhite"], depth=0.04, rot=(-12, 0, 0))
for dx in (-0.65, 0.65):                                                             # bench
    s.box((0.2, 1.0, 1.2), (27 + dx * 3, 0.5, -3.6), M["Pole"], bevel=0.03)
for k in range(3):
    s.box((4.6, 0.14, 0.34), (27, 1.05, -4.0 + k * 0.4), M["Wood"], bevel=0.03)
s.box((4.6, 0.34, 0.14), (27, 1.7, -4.25), M["Wood"], bevel=0.03, rot=(-10, 0, 0))
for x in (32.5, 33.3):                                                               # bike rack
    s.cyl(0.08, 1.6, (x, 0.8, -3.0), M["Metal"], segs=8)
s.box((1.0, 0.16, 0.16), (32.9, 1.6, -3.0), M["Metal"], bevel=0.04)
for z in (-9.5, -14, -18.5):                                                         # side windows on the cross-road wall
    s.box((0.2, 3.6, 3.2), (32.1, 7.8, z), M["Cream"], bevel=0.04)
    s.box((0.12, 3.2, 2.8), (32.2, 7.8, z), M["GlassShop"], bevel=0.0)
light("window", (15, 3.6, -3.6))
light("window", (27, 3.6, -3.6))
s.finish()

# ---------- street furniture ----------
st = Model("Street", root)
for x in (-60, -30, 2, 30):
    lamp(st, x, 5.0)
for x in (68, 100):
    lamp(st, x, 5.0)
for x in (-45, -2):  # approved spot; -6 was tried 2026-12-08 and blocked the day walk shot
    st.box((2.4, 0.2, 2.4), (x, 0.02, 4.2), M["Soil"], bevel=0.04)
    tree(st, x, 4.2, 0.9)
st.cyl(0.36, 1.1, (6, 0.55, 4.8), M["Red"], segs=12)                                 # hydrant
st.cyl(0.42, 0.18, (6, 1.15, 4.8), M["Red"], segs=12)
st.ball(0.3, (6, 1.3, 4.8), M["Red"])
st.cyl(0.14, 0.5, (6, 0.7, 4.8), M["Metal"], segs=8, rot=(0, 0, 90))
st.cyl(0.1, 7.5, (38.6, 3.75, 4.6), M["Metal"], segs=8)                              # stop sign
st.cyl(1.0, 0.1, (38.6, 7.4, 4.75), M["Red"], segs=8, rot=(90, 22.5, 0))
st.text("STOP", 0.52, (38.6, 7.4, 4.82), M["AwnWhite"], depth=0.03)
st.box((0.6, 0.6, 0.6), (39, 0.3, -1.4), M["Curb"], bevel=0.1)
st.finish()

# ---------- park with a playground (x 64..96, z -34..-6) ----------
p = Model("Park", root)
for x0, x1 in [(64, 76), (82, 96)]:
    p.box((x1 - x0, 1.4, 1.1), ((x0 + x1) / 2, 0.7, -3.0), M["Hedge"], bevel=0.3)
p.box((18, 0.2, 14), (82, 0.0, -20), M["Sand"], bevel=0.05)
p.box((3, 0.3, 3), (76, 4.0, -20), M["PlayBlue"], bevel=0.06)                         # slide tower
for dx in (-1.3, 1.3):
    for dz in (-1.3, 1.3):
        p.box((0.3, 4.0, 0.3), (76 + dx, 2.0, -20 + dz), M["PlayRed"], bevel=0.05)
p.box((1.6, 0.2, 7.0), (79.4, 2.0, -20), M["Slide"], bevel=0.05, rot=(0, 0, 0)).box((0.2, 0.5, 7.0), (78.6, 2.3, -20), M["Slide"], bevel=0.04)
p.box((1.6, 0.2, 6.2), (78.2, 2.2, -20), M["Slide"], bevel=0.05, rot=(0, 90, -32))
p.prism(3.6, 1.6, 3.6, (76, 4.15, -20), M["PlayRed"])
for x in (84, 92):                                                                   # swing frame
    p.box((0.3, 6, 0.3), (x, 3, -16), M["PlayBlue"], bevel=0.05, rot=(0, 0, 0))
p.box((8.6, 0.3, 0.3), (88, 6, -16), M["PlayBlue"], bevel=0.05)
for x in (86.2, 89.8):
    for dx in (-0.5, 0.5):
        p.cyl(0.04, 4.2, (x + dx, 3.9, -16), M["Metal"], segs=6)
    p.box((1.4, 0.15, 0.6), (x, 1.75, -16), M["PlayRed"], bevel=0.04)
for x, z, sc in [(68, -12, 1.1), (94, -30, 1.2), (70, -32, 1.0), (98, -10, 0.9)]:
    tree(p, x, z, sc)
p.finish()

# ---------- across the road and the skyline ----------
bg = Model("Background", root)
for x, w, wall, roof, door in [(-62, 18, "PastelBlue", "RoofBlue", "DoorRed"), (-36, 16, "PastelPink", "RoofBrown", "Teal"), (-12, 18, "PastelMint", "Terracotta", "DoorRed"),
                               (14, 16, "Yellow", "RoofBlue", "Teal"), (38, 18, "PastelBlue", "RoofBrown", "DoorRed"), (66, 16, "PastelPink", "Terracotta", "Teal")]:
    simple_house(bg, x, 34, w, 12, 10, wall, roof, f=-1, door=door)
    tree(bg, x + w / 2 + 3, 31, 0.8)
for x in range(-140, 160, 14):                                                       # tree line behind the houses
    tree(bg, x + R.uniform(-3, 3), -64 + R.uniform(-6, 6), R.uniform(1.2, 1.7))
for x, w, wall, roof in [(-100, 18, "PastelMint", "RoofBrown"), (-90, 16, "PastelPink", "RoofBlue"), (120, 18, "Yellow", "Terracotta")]:
    simple_house(bg, x, -20 if x < 0 else 34, w, 12, 10, wall, roof, f=1 if x < 0 else -1)
bg.finish()

export("public/models/environments/maple_corner.glb")
