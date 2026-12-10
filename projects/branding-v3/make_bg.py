# Branding v3 background (2026-12-06): the empty night town from above (Paper Birds shot 065_L26, no people),
# pushed to an over-saturated purple / blue / pink "AI art" grade with heavy bloom. -> town.json (2560 x 1440)
import json, os, copy
HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(os.path.join(HERE, "../paper-birds/final.json")))
s = copy.deepcopy([x for x in src["shots"]["shots"] if x["id"] == "065_L26"][0])
s.update(frames=1, actors=[], motionBlur="off"); s.pop("vfx", None); s.pop("sfx", None)
s["camera"]["keys"] = s["camera"]["keys"][:1]
lo = s["lookOverrides"]
lo["post"]["bloom"] = {"strength": 1.4, "radius": 0.9, "threshold": 0.45}
lo["post"]["grade"].update(saturation=1.5, contrast=1.12, gain=[1.05, 0.92, 1.2], vignette=0.3)
lo["sky"].update(top="#1a0840", horizon="#ff4fb8", haze="#b04ae0", cloudLight="#c070ff", cloudDark="#2a0c5a", cloudCover=0.35)
lo["fog"] = {"color": "#4a1a8a", "density": 0.006}
lo["lights"]["fill"]["color"] = "#ff60c0"
json.dump({"shots": {"fps": 30, "width": 2560, "height": 1440, "shots": [s], "cast": src["shots"]["cast"]}, "captions": []},
          open(os.path.join(HERE, "town.json"), "w"))
print("wrote town.json")
