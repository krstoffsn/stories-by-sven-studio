# Mask Off (2026-12-09): one voice track = our narration with the real clips spliced in between lines (script_full.txt
# order). Narration is cut at the quietest 10 ms between two lines (never right after a word: aligner ends are early),
# clips are levelled to the narration's speech loudness, with short gaps around each insert.
#   .venv/bin/python projects/mask-off/assemble_voice.py   ->  audio/voice_full.wav   (then align.py on it with script_full.txt)
import json, os, wave, subprocess
import numpy as np, imageio_ffmpeg
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(H, "audio"); SR = 48000
def load(p):
    raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
def speech_db(x):   # median loudness of the 50 ms frames that hold speech
    f = x[: len(x) // 2400 * 2400].reshape(-1, 2400); d = 20 * np.log10(np.sqrt((f ** 2).mean(1)) + 1e-9); return float(np.median(d[d > d.max() - 25]))
nar = load(os.path.join(A, "narration_final.wav"))
W = json.load(open(os.path.join(A, "words_narration.json")))["words"]
lines = [l.split() for l in open(os.path.join(H, "script.txt")).read().splitlines() if l.strip()]
assert len(W) == sum(map(len, lines)), (len(W), sum(map(len, lines)))
starts = np.cumsum([0] + [len(l) for l in lines])
def cut_after(li):   # quietest 10 ms between line li's last word and line li+1's first word (1-based li)
    a, b = W[starts[li] - 1]["t"] + 0.15, W[starts[li]]["t"] - 0.03
    if b <= a: a, b = W[starts[li] - 1]["t"], W[starts[li]]["t"]
    ts = np.arange(a, b, 0.005); d = [np.sqrt((nar[int(t * SR):int(t * SR) + 480] ** 2).mean()) for t in ts]
    return int(ts[int(np.argmin(d))] * SR)
ref = speech_db(nar)
def clip(name):
    x = load(os.path.join(A, name)); g = 10 ** ((ref - speech_db(x)) / 20); return np.clip(x * g, -0.98, 0.98)
gap = lambda s: np.zeros(int(s * SR), np.float32)
# (narration line after which the insert goes, clips)   0 = before line 1
INSERTS = [(0, ["clip_HUSS_A_in-this-town.wav"]), (6, ["clip_A0_you-dont-feel-pain.wav", "clip_A1_no-pain-feeler-guy.wav"]),
           (7, ["clip_A2_take-the-mask-off.wav", "clip_A3_mog-you-to-death.wav"]), (13, ["clip_HUSS_B_while-you-were-partying.wav"])]
out, pos = [], 0
for li, names in INSERTS:
    if li:
        c = cut_after(li); out.append(nar[pos:c]); pos = c
    seg = [gap(0.15 if li else 0.0)]
    for i, n in enumerate(names):
        seg += [clip(n), gap(0.22 if i < len(names) - 1 else 0.25)]
    out += seg
out.append(nar[pos:])
y = np.concatenate(out)
assert abs(len(y) - len(nar) - sum(len(load(os.path.join(A, n))) for _, ns in INSERTS for n in ns)) < SR * 3   # only inserts + gaps were added
w = wave.open(os.path.join(A, "voice_full.wav"), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print(f"voice_full.wav: {len(y) / SR:.1f} s (narration {len(nar) / SR:.1f} s); clip gain to {ref:.1f} dB speech")
