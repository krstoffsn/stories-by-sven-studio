# Blender pipeline test (2026-12-08): Jasper (Blender GLB) in Maple Corner (Blender GLB), animated by the existing engine.
#   python3 projects/blender-test/make_test.py  ->  projects/blender-test/final.json
#   npx remotion render src/index.ts Final out/blender-test/blender-test.mp4 --props=projects/blender-test/final.json --gl=angle --crf=16 --concurrency=2 --timeout=180000
import json, os
D = os.path.dirname(os.path.abspath(__file__))
gm = json.load(open(os.path.join(D, "..", "golden-mic", "final.json")))["shots"]
# v3 (2026-12-08): the DAY_CINE look preset (src/engine/looks/index.ts) replaces the Golden Mic DAY_SUN overrides
ENV = {"file": "models/environments/maple_corner.glb"}
cast = {
    # body, clothes and hair come from the GLB; skin + face settings still drive the live face texture
    "jasper": {"skin": "#f3d3b4", "hair": {"style": "crop", "color": "#8a5634"}, "scale": 0.82,
               "face": {"eyeStyle": "round", "eyeColor": "#4a7a5a", "browColor": "#7a4a2c", "browStyle": "thick"},
               "outfit": {"torso": {"kind": "plain", "color": "#36b3a2"}, "legs": {"color": "#5470b0"}},
               "features": ["freckles"], "featureColor": "#c99470", "model": "models/characters/jasper.glb"},
    "ezra": gm["cast"]["ezra"],  # an approved procedural character, for the side-by-side
}

def shot(id_, frames, actors, keys, fov=46, focus=(0, 0, 0), extent=40, blur="auto", look="DAY_CINE"):
    return {"id": id_, "frames": frames, "set": "model", "setParams": ENV, "look": look,
            "shadow": {"focus": list(focus), "extent": extent}, "motionBlur": blur, "actors": actors,
            "camera": {"fov": fov, "keys": [dict(k, ease="easeInOutSine") for k in keys]}}

shots = [
    # 1. establishing: Jasper walks toward camera along the sidewalk past the modern house; the camera cranes down ahead of him
    shot("01_walk", 84, [{"character": "jasper", "pos": [-24, 1.5], "yaw": 90, "clips": [{"clip": "walk", "at": -1000}],
                          "path": [{"f": 0, "pos": [-24, 1.5]}, {"f": 84, "pos": [-11, 1.5]}],
                          "faces": [{"f": 0, "v": "dotSmile"}, {"f": 40, "v": "happyArcs"}], "look": [0.02, 0]}],
         [{"f": 0, "pos": [4, 7.5, 15], "target": [-22, 2.8, 1.5]}, {"f": 83, "pos": [-1, 5.2, 11], "target": [-11.5, 2.8, 1.5]}], fov=46, focus=(-16, 0, -4), extent=60),
    # 2. talk: in front of the corner shop, mouth on, a gesture and two face swaps on the beat
    shot("02_talk", 84, [{"character": "jasper", "pos": [16, 0.5], "yaw": 8, "talk": [[4, 70]],
                          "clips": [{"clip": "shrugOut", "at": 30}, {"clip": "pointUp", "at": 58}],
                          "faces": [{"f": 0, "v": "neutralTalk"}, {"f": 30, "v": "bigHappy"}, {"f": 58, "v": "hollowShock"}]}],
         [{"f": 0, "pos": [17.6, 4.6, 14.0], "target": [16, 2.9, 0.5]}, {"f": 83, "pos": [17.1, 4.4, 11.6], "target": [16, 3.0, 0.5]}], fov=40, focus=(16, 0, -2), extent=24),
    # 3. run: low tracking shot as he sprints toward the crossing
    shot("03_run", 60, [{"character": "jasper", "pos": [4, 2], "yaw": 90, "clips": [{"clip": "runLeaning", "at": -1000}],
                         "path": [{"f": 0, "pos": [4, 2]}, {"f": 60, "pos": [22, 2]}], "faces": [{"f": 0, "v": "laugh"}]}],
         [{"f": 0, "pos": [11, 3.6, 15], "target": [6, 2.4, 2]}, {"f": 59, "pos": [28, 3.6, 14], "target": [23, 2.4, 2]}], fov=46, focus=(14, 0, 0), extent=40, blur="off"),
    # 4. side by side with an approved procedural character (consistency check)
    shot("04_pair", 60, [{"character": "ezra", "pos": [-61, -9], "yaw": 25, "talk": [[6, 30]], "faces": [{"f": 0, "v": "happyArcs"}]},
                         {"character": "jasper", "pos": [-57, -9], "yaw": -25, "talk": [[32, 56]], "faces": [{"f": 0, "v": "bigHappy"}]}],
         [{"f": 0, "pos": [-59, 5.4, 8.0], "target": [-59, 3.0, -9]}, {"f": 59, "pos": [-59, 5.2, 6.0], "target": [-59, 3.1, -9]}], fov=44, focus=(-59, 0, -10), extent=30),
    # 5. night (NIGHT_CINE): walking toward camera under the street lamp (backlight), lit houses across the road behind
    shot("05_night_walk", 84, [{"character": "jasper", "pos": [22, 1], "yaw": 90, "clips": [{"clip": "walk", "at": -1000}],
                                "path": [{"f": 0, "pos": [22, 1]}, {"f": 84, "pos": [32.5, 1]}],
                                "faces": [{"f": 0, "v": "worried"}, {"f": 50, "v": "dotSmile"}], "look": [0.03, 0]}],
         [{"f": 0, "pos": [42, 5.0, -3.2], "target": [23, 3.0, 1.5]}, {"f": 83, "pos": [40.5, 4.3, -1.8], "target": [32.5, 3.0, 1.2]}], fov=46, focus=(30, 0, 2), extent=30, look="NIGHT_CINE"),
    # 6. night close-up at the shop window: warm window light on the face, cool moon rim
    shot("06_night_shop", 72, [{"character": "jasper", "pos": [16, 0.5], "yaw": 8, "talk": [[4, 56]],
                                "clips": [{"clip": "shrugOut", "at": 26}],
                                "faces": [{"f": 0, "v": "nervous"}, {"f": 26, "v": "happyArcs"}]}],
         [{"f": 0, "pos": [17.6, 4.6, 14.0], "target": [16, 2.9, 0.5]}, {"f": 71, "pos": [17.1, 4.4, 11.6], "target": [16, 3.0, 0.5]}], fov=40, focus=(16, 0, -2), extent=24, look="NIGHT_CINE"),
]
words = [("MEET", 2), ("JASPER", 20), ("BUILT", 90), ("IN", 104), ("BLENDER", 114), ("RUNNING", 176), ("IN", 196), ("THREE.JS", 206), ("SAME", 240), ("WORLD", 262), ("AND", 292), ("AT", 306), ("NIGHT", 318), ("SAME", 376), ("JASPER", 394)]
final = {"shots": {"fps": 30, "width": 1080, "height": 1920, "shots": shots, "cast": cast},
         "captions": [{"w": w, "f": f} for w, f in words], "audio": "audio/blender-test.wav"}
json.dump(final, open(os.path.join(D, "final.json"), "w"), indent=1)
print("frames", sum(s["frames"] for s in shots))
