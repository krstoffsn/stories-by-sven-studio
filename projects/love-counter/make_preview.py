# "The Love Counter" (2026-12-04): cast, a lineup still (chars.json) and the 10-second preview (preview.json).
#   python3 make_preview.py  ->  cast.json, chars.json, preview.json
# Geometry and looks are reused from Left Behind's generator (safe to import: its file writing is under __main__).
import json, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../left-behind"))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../left-behind"))
from make_preview import C, T, L, Lyaw, look, xz, yaw_to, CAST as LB
os.chdir(_cwd)

CAST = {
  # Theo, 12: messy brown hair, freckles, blue-grey eyes, a slate hoodie a size too big, dark jeans, worn white sneakers - muted on purpose
  "theo":  C("#f0c8a4", "messyWave", "#5a3e26", T("hoodie", color="#55627e", trim="#46526c"),
             {"color": "#2e3a56", "style": "jeans", "shoes": "#e4e0d8", "shoeStyle": "sneaker", "sole": "#c8c4bc"},
             extras=[("backpack", "#6a7244", "#3a3e2a")], features=["freckles"], fc="#c08a6a",
             face={"eyeStyle": "round", "eyeColor": "#5a7a9a", "browColor": "#4a3220", "browStyle": "thin"}, scale=0.84),
  # Mom (Jess): diner waitress on double shifts - honey-blonde claw-clip updo, pink uniform shirt, white apron, tired eyes
  "mom":   C("#f0c8a4", "clawUpdo", "#b08a4a", T("buttonShirt", color="#e8a0a8", collar="#f6f2ee"),
             {"color": "#2a2a30", "style": "slacks", "shoes": "#f2f2ee", "shoeStyle": "sneaker", "sole": "#d8d8d4"},
             sleeves={"color": "#e8a0a8", "length": 0.4}, extras=[("apron", "#f6f2ee", "#e8a0a8"), ("earrings", "#f0c040")],
             features=["tired", "lashes"], fc="#a87a70", face={"eyeStyle": "almond", "eyeColor": "#5a7a9a", "browColor": "#8a6a3a", "browStyle": "thin"}, accent="#e05a7a"),
  # Nia, 12: big curly puff with a yellow scrunchie, sunshine tee, denim skirt over white tights, red flats
  "nia":   C("#6a4430", "puffCurls", "#1a1210", T("graphicTee", color="#f2c030", ink="#e05a7a", motif="sun"),
             {"color": "#4a6aa8", "style": "skirt", "tights": "#f4f2ee", "shoes": "#d8402c", "shoeStyle": "flat"},
             sleeves={"color": "#f2c030", "length": 0.45}, features=["rosy"], fc="#a8504a",
             face={"eyeStyle": "almond", "eyeColor": "#2a1a10", "browColor": "#1a1210", "browStyle": "arched"}, scale=0.82, accent="#f2e040"),
  # Brock, 13: the biggest kid in school - blond buzz cut, backwards cap, red varsity jacket, khaki cargos, black high-tops
  "brock": C("#e8b890", "shortCrop", "#d8b060", T("varsity", color="#b8302a", strip="#f4f0e4", trim="#2a2a30"),
             {"color": "#a89a74", "style": "cargo", "shoes": "#1e1e22", "shoeStyle": "hightop", "accent": "#b8302a"},
             extras=[("cap", "#2a2a30", "#b8302a")], features=["rosy"], fc="#d88a7a",
             face={"eyeStyle": "small", "eyeColor": "#4a6a3a", "browColor": "#b8904a", "browStyle": "thick"}, scale=0.98),
}
# Brock's little cousins (scaled-down kids from the approved suburb cast) and classmates
for k, src in [("cousinA", "cardKidA"), ("cousinB", "cardKidB")]: CAST[k] = dict(LB[src], scale=0.6)
for k in ["townieA", "townieB", "ashA", "ashB", "cardKidA", "cardKidB", "gran", "abernathy"]: CAST[k] = LB[k]

# school lawn (suburb, lunch tables at (92,-24) (106,-20) (129,-20) (143,-24) (92,-36) (143,-36)); kids stand on the
# north side of a table (z - 3.5) facing +Z with the school behind them
NUMS = {"ashA": 6, "ashB": 3, "cardKidA": 9, "cardKidB": 4, "townieB": 12, "townieA": 7, "gran": 23, "abernathy": 15, "nia": 5, "mom": 1, "theo": 0, "brock": 42, "cousinA": 8, "cousinB": 6}
def CNT(c, *keys, dim=False):
    ks = [{"f": 0, "v": NUMS.get(c, 3)}] if not keys else [{"f": f, "v": v} for f, v in keys]
    return {"keys": ks, **({"dim": True} if dim else {})}

if __name__ == "__main__":
    def A0(c, x, z, yaw=180, face="neutralTalk"): return {"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False, "counter": CNT(c)}
    Z = -16; F = {"theo": "worried", "mom": "dotSmile", "nia": "bigHappy", "brock": "smug", "cousinA": "laugh", "cousinB": "bigHappy"}
    ids = ["mom", "theo", "nia", "brock", "cousinA", "cousinB"]; xs = [-9, -4.6, -0.6, 4, 7.6, 9.8]
    def still(label, pos, tgt, actors, fov=30, extent=26):
        return {"id": label, "frames": 1, "set": "lindenCourt", "setParams": {}, "look": "DAY_SUN", "actors": actors, "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]},
                "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent}, "lookOverrides": look(pos, tgt), "motionBlur": "off"}
    chars = [still("lineup", [0, 4.4, Z - 30], [0, 3.6, Z], [A0(c, x, Z, 180, F[c]) for c, x in zip(ids, xs)]),
             still("close", [0, 4.6, Z - 13], [0, 4.0, Z], [A0(c, -5.4 + i * 3.6, Z, 180 + (i - 1.5) * 10, F[c]) for i, c in enumerate(["theo", "nia", "brock", "mom"])], extent=14)]
    json.dump({"shots": {"fps": 30, "width": 1600, "height": 900, "shots": chars, "cast": CAST}, "captions": []}, open("chars.json", "w"))
    json.dump(CAST, open("cast.json", "w"), indent=1)

    shots = []
    def act(c, pos, yaw, faces, path=None, walk=False, prop=None, y=None, clips=(), talk=None, campos=None, counter=None):
        if isinstance(yaw, tuple): yaw = round(yaw_to(pos, xz(campos)) + yaw[1], 1)
        a = {"character": c, "pos": pos, "yaw": yaw, "faces": [{"f": f, "v": v} for f, v in faces], "counter": counter or CNT(c)}
        cl = ([{"clip": "walk", "at": -1000}] if walk else []) + [{"clip": k, "at": f} for k, f in clips]
        if cl: a["clips"] = cl
        if path: a["path"] = path
        if prop: a["prop"] = prop
        if y is not None: a["y"] = y
        if talk: a["talk"] = talk
        return a
    def shot(label, frames, set_, sp, mode, keys, actors, fov=47, extent=30, vfx=None, roll=None):
        t = keys[0][2]
        s = {"id": f"{len(shots):02d}_{label}", "frames": frames, "set": set_, "setParams": sp, "look": "DAY_SUN", "actors": actors,
             "camera": {"fov": fov, "keys": [{"f": f, "pos": p, "target": tg, "ease": "easeInOutSine"} for f, p, tg in keys]},
             "shadow": {"focus": [t[0], 0, t[2]], "extent": extent}, "lookOverrides": look(keys[0][1], t, mode), "motionBlur": "auto"}
        if roll: s["camera"]["roll"] = roll
        if vfx: s["vfx"] = vfx
        shots.append(s)

    SCH, SP = "suburb", {"lunch": True}
    # 1. lunch: every kid has a glowing number; Theo (0) sits down and the two kids at his table get up and leave
    th = [106, -23.5]; c1 = [104.5, 5.6, -12.5]
    shot("lunch_zero", 50, SCH, SP, "autumn", [(0, c1, [108, 3.6, -23.5]), (50, [105.2, 5.0, -15.5], [108, 3.8, -23.5])],
         [act("theo", th, ("cam", 0), [(0, "neutralTalk"), (20, "worried")], prop="tray", clips=[("pushBoth", -1000)], campos=c1),
          act("ashA", [108.6, -23.5], 0, [(0, "disgust")], path=[{"f": 0, "pos": [108.6, -23.5]}, {"f": 12, "pos": [108.6, -23.5]}, {"f": 50, "pos": [114, -27]}], walk=True),
          act("cardKidB", [110.8, -23.5], 0, [(0, "worried")], path=[{"f": 0, "pos": [110.8, -23.5]}, {"f": 8, "pos": [110.8, -23.5]}, {"f": 50, "pos": [117, -26]}], walk=True),
          act("cardKidA", [127.5, -23.5], 0, [(0, "laugh")]), act("ashB", [130.5, -23.5], 0, [(0, "bigHappy")]), act("townieB", [92, -27.5], 0, [(0, "neutralTalk")])], extent=40)
    # 2. Brock (42) over Theo, the tray on the ground; low angle
    br, t2 = [112, -12], [108.6, -13.4]; c2 = [105.5, 2.6, -2.5]
    shot("brock", 45, SCH, SP, "autumn", [(0, c2, [110.6, 4.0, -12.8]), (45, [106.8, 2.8, -5.2], [110.6, 4.2, -12.8])],
         [act("brock", br, ("cam", -20), [(0, "smug"), (20, "laugh")], talk=[[4, 26]], campos=c2), act("theo", t2, ("cam", 40), [(0, "hollowShock"), (24, "worried")], campos=c2)],
         fov=50, extent=22, vfx=[{"type": "spill", "pos": [110.4, 0, -13], "yaw": 20, "kind": "tray"}])
    # 3. night, Theo's room: the shoebox open on the bed, every letter out; he holds the last one
    c3 = [5.5, 5.2, 6]
    shot("letters", 45, "modernHome", {"room": "bedroom", "night": True, "sneakers": "none"}, "inNight", [(0, c3, [-3, 3.2, -4.5]), (45, [3.6, 4.6, 3.2], [-3, 3.2, -4.5])],
         [act("theo", [-1.8, -4.2], ("cam", 25), [(0, "worried"), (24, "nervous")], prop="letter", clips=[("presentPlate", 4)], campos=c3)],
         extent=20, vfx=[{"type": "letters", "pos": [-6.5, 2.32, -6.5], "spread": 1.6, "count": 16, "box": [0.8, 1.6]}])
    # 4. pouring rain at the mailbox: the letter goes in - and his number lights up, 0 -> 1
    mb, t4 = [9.6, -40], [7.4, -40]; c4 = [8.0, 4.4, -31.5]
    shot("mailbox", 66, "lindenCourt", {"night": True, "townLine": -150}, "night", [(0, c4, [8.4, 4.3, -40]), (66, [8.2, 4.6, -34.2], [8.4, 4.5, -40])],
         [act("theo", t4, 62, [(0, "worried"), (24, "hollowShock"), (40, "bigHappy")], prop="letter", clips=[("reachForward", 10)], counter=CNT("theo", (0, 0), (22, 1)))],
         fov=44, extent=18, vfx=[{"type": "mailbox", "pos": [mb[0], 0, mb[1]], "yaw": -90},
                                 {"type": "rain", "count": 2600, "box": [26, 24, 26], "centre": [7, 12, -40], "length": 2.2, "opacity": 0.45}])
    # 5. the kitchen: he hugs Mom, the groceries hit the floor; 1 -> 2
    m5, t5 = [-6.2, -1.6], [-4.0, -1.6]; c5 = [-5.6, 5.0, 8.5]
    shot("hug", 54, "modernHome", {"room": "kitchen"}, "in", [(0, c5, [-5.1, 4.4, -1.6]), (54, [-5.4, 4.8, 5.2], [-5.1, 4.6, -1.6])],
         [act("mom", m5, yaw_to(m5, t5) - 30, [(0, "hollowShock"), (16, "eyesClosedTalk")], counter=CNT("mom", (0, 1))),
          act("theo", t5, yaw_to(t5, m5) + 30, [(0, "eyesClosedTalk"), (30, "bigHappy")], clips=[("pushBoth", 2)], counter=CNT("theo", (0, 1), (26, 2)))],
         extent=18, vfx=[{"type": "spill", "pos": [-6.0, 0, 1.0], "yaw": -30, "kind": "groceries"}])
    # 6. tonight: Mom alone in the dark kitchen, her number drops 1 -> 0; slow dutch push
    c6 = [-3.8, 5.4, 6.5]
    shot("mom_zero", 40, "modernHome", {"room": "kitchen", "night": True}, "inNight", [(0, c6, [-8.5, 5.0, -5.5]), (40, [-5.8, 5.3, 2.0], [-8.5, 5.2, -5.5])],
         [act("mom", [-8.5, -5.5], ("cam", 10), [(0, "dotSmile"), (16, "blank")], counter=CNT("mom", (0, 1), (14, 0)), campos=c6)], fov=42, extent=16, roll=6)

    starts = [0]; [starts.append(starts[-1] + s["frames"]) for s in shots]
    lines = ["Zeros are bad luck.", "Zeros can't buy love.", "I read every single one.", "My head lit up. One.", "She dropped the groceries. Two.", "Mom's number dropped to zero."]
    caps = []
    for st, s, line in zip(starts, shots, lines):
        words = line.split(); step = (s["frames"] - 6) / len(words)
        caps += [{"w": wd, "f": round(st + 3 + i * step)} for i, wd in enumerate(words)]
    json.dump({"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": shots, "cast": CAST}, "captions": caps}, open("preview.json", "w"))
    print(len(shots), "shots,", starts[-1], "frames")
