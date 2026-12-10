# Channel branding v2 (2026-12-06, the user's brief): black, white and electric blue; cinematic, mystery and twists.
#   cd projects/branding-v2 && ../../.venv/bin/python make_branding.py  ->  avatar.json (1080x1080), banner.json (2560x1440)
# Render and finish: see README.md here. v1 (purple Sven, projects/branding/) is kept unchanged.
import json, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../say-it-small"))
_spec = importlib.util.spec_from_file_location("sis_preview", "make_preview.py")   # its own import of left-behind's make_preview needs the name free
sis = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sis)
os.chdir(_cwd)
C, T, premium = sis.C, sis.T, sis.premium

BLUE, INK, WHITE = "#2f8cff", "#0b0c10", "#f2f4f8"
# blue-black night: cold key, electric-blue fill from below (the glowing book) and a hard blue rim; warm colours pulled down
sis.MOODS["mystery"] = dict(hemi=("#2a3a70", "#05060c", 0.3), key=("#fff4ea", float(os.environ.get("KEY", "1.7"))), fill=(BLUE, 0.8), rim=("#3aa8ff", 7.0),
                            bloom=(0.7, 0.8, 0.76), vig=0.36, warm=(0.94, 0.98, 1.1))

CAST = {
  # Sven, the storyteller: white crop with one electric-blue streak, black zip jacket with blue trim over a white tee,
  # white headphones, electric-blue eyes, a knowing half-smile
  "sven": C("#f4cfae", os.environ.get("HAIR", "fauxhawk"), os.environ.get("HAIRC", "#16181e"), T("zipJacket", color=INK, inner=WHITE, trim=BLUE),
            {"color": "#1a1c22", "style": "joggers", "shoes": WHITE, "shoeStyle": "sneaker", "accent": BLUE},
            extras=[("headphones", WHITE, BLUE)], features=["freckles"], fc="#d89068",
            face={"eyeStyle": "almond", "eyeColor": "#2fa4ff", "browColor": "#16181e", "browStyle": "thick"}, scale=0.84),
}
CAST["sven"]["hair"]["accent"] = BLUE

def look(pos, tgt):
    lk = premium(pos, tgt, "mystery", base_mode="night")
    lk["post"]["grade"].update(saturation=0.82, lift=[0, 0, 0], contrast=1.16)   # keep the palette black / white / blue
    return lk

def A0(c, x, z, yaw, face, **k): return dict({"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}, **k)
def still(label, pos, tgt, actors, fov, extent, vfx=None):
    s = {"id": label, "frames": 1, "set": "suburb", "setParams": {"night": True}, "look": "DAY_SUN", "actors": actors,
         "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]}, "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent},
         "lookOverrides": look(pos, tgt), "motionBlur": "off"}
    if vfx: s["vfx"] = vfx
    return s
def box(x, y, z, w, h, d, color, rotY=0, glow=None):
    it = {"shape": "box", "pos": [x, y, z], "size": [w, h, d], "color": color, "rotY": rotY}
    if glow: it["glow"] = glow
    return it

fog = lambda x, z, n=30, spread=10: {"type": "steam", "pos": [x, 0.5, z], "count": n, "spread": spread, "rise": 0.02, "size": 5, "color": "#7aa8ff", "opacity": 0.16}
PX, PZ, PY = 246, -20, 0.6   # on the pier (deck top y 0.6), facing back toward town; water and night sky behind
HEAD = float(os.environ.get("HEAD", "3.45")) + PY
YAW = float(os.environ.get("YAW", "-100")); FACE = os.environ.get("FACE", "sly")
lantern = dict(prop="paperLantern", propColor=BLUE, clips=[{"clip": "holdUp", "at": -30}], y=PY)
stars = [box(PX + 140 + (i * 37) % 160, 30 + (i * 53) % 90, PZ - 120 + (i * 71) % 220, 0.5, 0.5, 0.5, "#ffffff", glow=4) for i in range(45)]

# profile: Sven's head, three-quarter, a knowing half-smile, black-blue sky behind, blue rim on the hair
# a plain glowing electric-blue wall behind him (2026-12-06 research: every leading Roblox story channel's avatar is the
# mascot on one bright flat colour, which still reads at 36 px; a dark night sky did not)
backdrop = box(PX + 4.4 * 3, HEAD, PZ + 1.3 * 3, 12, 12, 12, BLUE, glow=float(os.environ.get("BGGLOW", "0.55")))
avatar = still("avatar", [PX - 4.4, HEAD - 0.1, PZ - 1.3], [PX, HEAD + 0.15, PZ], [A0("sven", PX, PZ, YAW, FACE, y=PY)], fov=30, extent=12,
               vfx=[{"type": "props", "items": [backdrop]}])

# banner: Sven on the right with a glowing blue lantern at the end of the pier; the title goes on the left later
D, OFF = float(os.environ.get("D", "10")), float(os.environ.get("OFF", "2.3"))
banner = still("banner", [PX - D, 4.55, PZ - OFF], [PX, 4.45, PZ - OFF], [A0("sven", PX, PZ, YAW, FACE, **lantern)], fov=40, extent=30,
               vfx=[{"type": "props", "items": stars}, fog(PX + 4, PZ, 30, 12)])

for name, shot, w, h in [("avatar", avatar, 1080, 1080), ("banner", banner, 2560, 1440)]:
    json.dump({"shots": {"fps": 30, "width": w, "height": h, "shots": [shot], "cast": CAST}, "captions": []}, open(os.path.join(HERE, f"{name}.json"), "w"))
json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w"), indent=1)
print("wrote avatar.json, banner.json, cast.json")
