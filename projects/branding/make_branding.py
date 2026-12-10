# Channel branding (2026-12-06): the mascot "Sven", the profile picture, the banner background and the watermark source.
#   cd projects/branding && ../../.venv/bin/python make_branding.py  ->  avatar.json (1080x1080), banner.json (2560x1440)
# Then render stills from the studio root (see README.md here) and add the text with ffmpeg (finish.sh).
import json, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
_cwd = os.getcwd(); os.chdir(os.path.join(HERE, "../say-it-small"))
_spec = importlib.util.spec_from_file_location("sis_preview", "make_preview.py")   # its own import of left-behind's make_preview needs the name free
sis = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(sis)
C, T, premium, BEANS = sis.C, sis.T, sis.premium, sis.BEANS
os.chdir(_cwd)

def cast(project, key): return json.load(open(os.path.join(HERE, f"../{project}/cast.json")))[key]

CAST = {
  # Sven, the channel's storyteller: blond fauxhawk, purple zip jacket (no hero has worn purple), brown satchel of stories
  "sven": C("#f4cfae", "fauxhawk", "#e8c468", T("zipJacket", color="#6a4ab8", inner="#f4ecdc", trim="#4e3490"),
            {"color": "#2e3a5a", "style": "jeans", "shoes": "#f4f4f0", "shoeStyle": "sneaker", "accent": "#6a4ab8"},
            extras=[("satchel", "#8a5a34")], features=["freckles", "rosy"], fc="#d89068",
            face={"eyeStyle": "round", "eyeColor": "#3a7ab8", "browColor": "#c8a050", "browStyle": "thin"}, scale=0.84),
  # heroes of earlier videos, unchanged
  "sam": cast("say-it-small", "sam"), "theo": cast("love-counter", "theo"), "juno": cast("paper-birds", "juno"), "rory": cast("lie-glow", "rory"),
}

def A0(c, x, z, yaw, face, **k): return dict({"character": c, "pos": [x, z], "yaw": yaw, "faces": [{"f": 0, "v": face}], "blink": False}, **k)
def still(label, mood, pos, tgt, actors, fov, extent, vfx=None):
    s = {"id": label, "frames": 1, "set": "suburb", "setParams": {}, "look": "DAY_SUN", "actors": actors,
         "camera": {"fov": fov, "keys": [{"f": 0, "pos": pos, "target": tgt}]}, "shadow": {"focus": [tgt[0], 0, tgt[2]], "extent": extent},
         "lookOverrides": premium(pos, tgt, mood), "motionBlur": "off"}
    if vfx: s["vfx"] = vfx
    return s

X, Z = 118, -26   # the school lawn (Say It Small)
HEAD = float(os.environ.get("HEAD", "3.45"))   # Sven's head height, tuned on test renders

# profile picture: Sven's face centred for YouTube's circle crop, a little below eye level, looking out toward the
# street and sky (not the busy brick wall)
avatar = still("avatar", "close", [X + 1.3, HEAD - 0.1, Z - 4.6], [X, HEAD + 0.15, Z], [A0("sven", X, Z, 165, "bigHappy")], fov=30, extent=12)

# banner: Sven and three earlier heroes, each with their story's thing, packed into the right half of YouTube's
# mobile-safe band (1546 x 423 in the middle of 2560 x 1440); the title goes on the left half later
BX, D = X + 6, 19
heroes = [("sam", -3.9, 0.0, 18, "nervous"), ("theo", -1.3, -1.6, 8, "dotSmile"), ("sven", 1.3, 0.0, -4, "bigHappy"), ("juno", 3.9, -1.6, -14, "happyArcs")]
acts = [A0(c, BX + x, Z + z, yaw, f) for c, x, z, yaw, f in heroes]
acts[1]["counter"] = {"keys": [{"f": 0, "v": 1}]}
bird = {"type": "paperBird", "pos": [BX + 4.9, 5.7, Z - 0.9], "size": 1.1, "yaw": -40}
beans = [{"type": "fear", "kind": "bean", "pos": [BX - 5.6 - i * 0.75, 0, Z + 0.6 - i * 0.45], "size": 0.5, "color": BEANS[i % 8], "yaw": 30, "walk": False} for i in range(4)]
CX = BX - 4.6   # puts the group's centre about 400 px right of the frame centre at this distance
banner = still("banner", "close", [CX, 4.0, Z + D], [CX, 4.0, Z], acts, fov=45, extent=34, vfx=[bird] + beans)

for name, shot, w, h in [("avatar", avatar, 1080, 1080), ("banner", banner, 2560, 1440)]:
    json.dump({"shots": {"fps": 30, "width": w, "height": h, "shots": [shot], "cast": CAST}, "captions": []}, open(os.path.join(HERE, f"{name}.json"), "w"))
json.dump(CAST, open(os.path.join(HERE, "cast.json"), "w"), indent=1)
print("wrote avatar.json, banner.json, cast.json")
