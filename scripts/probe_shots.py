# Render chosen shots of a built project at a few points each and lay them out on contact sheets.
#   .venv/bin/python scripts/probe_shots.py projects/<name> 8,9,11 [0.15,0.5,0.85]  ->  out/<name>_probe_N.jpg
# Shot numbers are 0-based (storyboard frame numbers). Captions are left off so the whole frame shows.
import glob, json, os, shutil, subprocess, sys
import cv2, numpy as np
proj, idx = sys.argv[1].rstrip("/"), [int(x) for x in sys.argv[2].split(",")]
fr = [float(x) for x in (sys.argv[3] if len(sys.argv) > 3 else "0.15,0.5,0.85").split(",")]
name = os.path.basename(proj); fin = json.load(open(f"{proj}/final.json"))
shots, labels = [], []
for i in idx:
    s = fin["shots"]["shots"][i]
    for f in fr:
        shots.append({**{k: v for k, v in s.items() if k != "frames"}, "frames": 1, "startAt": min(s["frames"] - 1, int(s["frames"] * f)), "motionBlur": "off"})
        labels.append(f"{i}@{f}")
props, od = f"{proj}/probe.json", f"out/{name}_probe"
json.dump({"shots": {**fin["shots"], "shots": shots}, "captions": [{"w": "", "f": 0}]}, open(props, "w"))
shutil.rmtree(od, ignore_errors=True)
subprocess.run(["npx", "remotion", "render", "src/index.ts", "Final", od, f"--props={props}", "--sequence", "--image-format=jpeg", "--gl=angle", "--concurrency=2", "--timeout=180000", "--log=error"], check=True)
fs = sorted(glob.glob(f"{od}/*.jpeg"), key=lambda p: int(p.rsplit("-", 1)[1].split(".")[0]))
for old in glob.glob(f"out/{name}_probe_*.jpg"): os.remove(old)
for k in range(0, len(fs), 12):   # 12 frames a sheet, 6 across, 270 x 480 each
    ims = []
    for j, f in enumerate(fs[k:k + 12]):
        im = cv2.resize(cv2.imread(f), (270, 480)); cv2.putText(im, labels[k + j], (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2); ims.append(im)
    while len(ims) % 6: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(f"out/{name}_probe_{k // 12}.jpg", np.vstack([np.hstack(ims[i:i + 6]) for i in range(0, len(ims), 6)]), [cv2.IMWRITE_JPEG_QUALITY, 85])
print(sorted(glob.glob(f"out/{name}_probe_*.jpg")))
