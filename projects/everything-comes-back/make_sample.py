# 10-second visual + motion sample (2026-12-04): six beats in story order, 9:16, placeholder caption timing (no audio yet).
import json, math, io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from make_preview import CAST, L, Lyaw, look
def xz(p): return [p[0], p[2]]
def yaw_to(a, b): return round(math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 1)
def act(c, pos, yaw, faces, path=None, walk=False, prop=None, y=None, clips=(), talk=None):
    a = {"character": c, "pos": pos, "yaw": yaw, "faces": [{"f": f, "v": v} for f, v in faces]}
    cl = ([{"clip": "walk", "at": -1000}] if walk else []) + [{"clip": k, "at": f} for k, f in clips]
    if cl: a["clips"] = cl
    if path: a["path"] = path
    if prop: a["prop"] = prop
    if y is not None: a["y"] = y
    if talk: a["talk"] = talk
    return a
shots = []
def shot(label, frames, set_, sp, mode, keys, actors, fov=47, focus=None, extent=30, vfx=None):
    t = keys[0][2]
    s = {"id": f"{len(shots):02d}_{label}", "frames": frames, "set": set_, "setParams": sp, "look": "DAY_SUN", "actors": actors,
         "camera": {"fov": fov, "keys": [{"f": f, "pos": p, "target": tg, "ease": "easeInOutSine" if len(keys) > 1 else "linear"} for f, p, tg in keys]},
         "shadow": {"focus": focus or [t[0], 0, t[2]], "extent": extent}, "lookOverrides": look(keys[0][1], t, mode)}
    if vfx: s["vfx"] = vfx
    shots.append(s)

LC = "lindenCourt"
# 1. morning: the court, a parcel on every doorstep but Wren's; slow crane down
shot("court_morning", 48, LC, {"packages": [0, 1, 2, 4, 5]}, "day", [(0, [0, 46, -92], [0, 0, 14]), (48, [0, 30, -70], [0, 2, 16])], [], focus=[0, 0, 10], extent=90)
# 2. Wren (muddy high-tops) steps out onto her porch and turns to look at the neighbours' parcels
d0, d1 = L(3, -4, 0, 0.9), L(3, -4, 0, 3.4)
shot("wren_porch", 48, LC, {"packages": [0, 1, 2, 4, 5]}, "day", [(0, L(3, 3.5, 4.2, 12), L(3, -4, 3.0, 2)), (48, L(3, 2.5, 4.0, 10.5), L(3, -4, 3.0, 3))],
     [act("wren_mud", xz(d0), Lyaw(3), [(0, "blank"), (30, "worried")], path=[{"f": 0, "pos": xz(d0)}, {"f": 26, "pos": xz(d1), "yaw": Lyaw(3, 70)}], walk=True, y=0.7)], extent=24)
# 3. moving day: Felix carries a box from the truck; Wren waves from her drive
f0, f1, w = L(4, 10, 0, 11), L(4, 4.5, 0, 11), L(4, -0.5, 0, 12)
shot("moving_day", 42, LC, {"moving": True}, "day", [(0, L(4, 2.6, 4.4, 30), L(4, 2.2, 3.0, 9)), (42, L(4, 2.0, 4.2, 28), L(4, 1.8, 3.0, 9))],
     [act("felix", xz(f0), yaw_to(xz(f0), xz(f1)), [(0, "blank")], path=[{"f": 0, "pos": xz(f0)}, {"f": 42, "pos": xz(f1)}], walk=True, prop="parcel"),
      act("wren", xz(w), yaw_to(xz(w), xz(f0)), [(0, "bigHappy")], clips=[("wave", 4)])], extent=45)
# 4. the park: push in under the slide - the cat is there, asleep
shot("under_slide", 48, "suburb", {}, "day", [(0, [-134.5, 3.0, -12], [-139.5, 1.4, -30]), (48, [-137.2, 1.8, -19.5], [-139.6, 0.8, -30.5])],
     [act("wren_brace", [-133, -21.5], 205, [(0, "neutralTalk"), (26, "hollowShock")], prop="crutches", talk=[[0, 22]]), act("pruitt", [-145, -21], 160, [(0, "worried")])],
     extent=40, vfx=[{"type": "cat", "pos": [-139.5, 0.12, -30.5], "yaw": -60, "color": "#e08a3a", "stripe": "#b0601e"}])
# 5. night: Wren in pyjamas, eyes closed, sack on her shoulder, walks down her path toward the court; camera backs away
n0, n1 = L(3, -4, 0, 5.5), L(3, -4, 0, 15)
shot("sleepwalk", 60, LC, {"night": True, "packages": [0, 1, 2, 4, 5]}, "night", [(0, L(3, 0.5, 4.0, 17), L(3, -4, 3.0, 6)), (60, L(3, 0.5, 4.2, 24), L(3, -4, 3.0, 13))],
     [act("wren_pj", xz(n0), Lyaw(3), [(0, "eyesClosedTalk")], path=[{"f": 0, "pos": xz(n0)}, {"f": 60, "pos": xz(n1)}], walk=True, prop="sack")], extent=40)
# 6. the porch camera: fixed wide view from above the door; a small figure with a sack walks away down the path
c0, c1 = L(3, -4, 0, 5), L(3, -4, 0, 13)
shot("porch_cam", 54, LC, {"night": True, "porchCam": True}, "cam", [(0, L(3, -4, 8.6, 0.6), L(3, -4, 0, 16))],
     [act("wren_pj", xz(c0), Lyaw(3), [(0, "eyesClosedTalk")], path=[{"f": 0, "pos": xz(c0)}, {"f": 54, "pos": xz(c1)}], walk=True, prop="sack", y=0.1)], fov=84, extent=24)
for s in shots: s["motionBlur"] = "auto" if s["camera"]["keys"][-1]["f"] else "off"

# placeholder captions (real timing comes from the voice-over): short script fragments, one word at a time
starts = [0]; [starts.append(starts[-1] + s["frames"]) for s in shots]
lines = ["Keys. Phones. Retainers.", "Not one package, ever.", "Then Felix moves in next door.", "Check under the slide.", "with a sack over her shoulder.", "Her eyes are closed. It's me."]
caps = []
for st, s, line in zip(starts, shots, lines):
    words = line.split(); step = (s["frames"] - 6) / len(words)
    caps += [{"w": wd, "f": round(st + 3 + i * step)} for i, wd in enumerate(words)]
cam = [{"f0": starts[5], "f1": starts[6], "kind": "cam", "label": "FRONT PORCH", "start": "03:12:04"}]
json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": shots, "cast": CAST}, "captions": caps, "overlays": cam}, open("sample.json", "w"))
print(len(shots), "shots,", starts[-1], "frames")
