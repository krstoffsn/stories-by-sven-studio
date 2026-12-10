"""Clean the edges of a generated voice (Qwen3 / VoiceStudio, made one sentence at a time) without touching words.

Qwen3 starts each clip with a short "uh" that opens with a sharp spike: heard as a pop at every line end (Grey Summer).
usage: strip_tts_grunts.py narration.wav words.json out.wav    (run declick_gaps.py first; it fades the clip ends)
1. Sentences are separated by runs of exact zeros. After each, every quiet valley (below -30 dBFS, 10 dB under the
   "uh") in the first 0.5 s is a candidate cut, latest first; the "uh" is silenced only if whisper still hears the
   sentence's first two words right after the cut and not the first word inside the cut.
2. Any start still louder than -20 dBFS in its first 8 ms gets a 40-150 ms fade-in that ends before the first word.
Silenced audio is replaced, never removed, so every word keeps its time. Do not cut after the last word: the aligner
puts word ends early, and cuts there clipped "shoes", "Friday" and "counted".
"""
import sys, wave, json, re
import numpy as np
from faster_whisper import WhisperModel

inp, words, out = sys.argv[1:4]
w = wave.open(inp); sr = w.getframerate(); assert w.getnchannels() == 1 and w.getsampwidth() == 2, "expected 16-bit mono"
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close()
W = json.load(open(words))["words"]; starts = np.array([v["t"] for v in W])
model = WhisperModel("small", device="cpu", compute_type="int8")
NUM = {"one": "1", "two": "2", "ten": "10", "thirty": "30"}
def norm(s):
    s = re.sub(r"[^a-z0-9]", "", s.lower().replace("grey", "gray").replace("colour", "color")); return NUM.get(s, s)
words_of = lambda t: [v for v in (norm(q) for q in t.split()) if v]

def hear(seg):
    pad = np.zeros(int(0.3 * sr), np.float32); a = np.concatenate([pad, seg, pad])
    a = np.interp(np.arange(0, len(a), sr / 16000), np.arange(len(a)), a).astype(np.float32)   # whisper wants 16 kHz
    return " ".join(s.text for s in model.transcribe(a, language="en", beam_size=5)[0]).strip()

z = (x == 0).astype(np.int8); d = np.diff(np.r_[0, z, 0])
runs = [(s, e) for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if e - s > 0.02 * sr and e < len(x)]
k, h = int(0.01 * sr), int(0.005 * sr); heads = tails = 0
db_at = lambda a, b: np.array([20 * np.log10(np.sqrt(np.mean(x[j:j + k] ** 2)) + 1e-9) for j in range(a, b - k, h)])
for s, e in runs:
    i0 = np.flatnonzero(starts >= e / sr - 0.02)
    if len(i0):   # the "uh" before the first word: latest valley first
        exp = [norm(W[j]["w"]) for j in i0[:2]]; db = db_at(e, min(len(x), e + int(0.5 * sr)))
        cands = [i for i in range(8, len(db) - 1) if db[i] <= db[i - 1] and db[i] <= db[i + 1] and db[:i].max() - db[i] >= 10 and db[i] < -30]
        for i in sorted(cands, reverse=True):
            cut = e + i * h
            if words_of(hear(x[cut:cut + int(1.4 * sr)]))[:2] == exp and exp[0] not in "".join(words_of(hear(x[e:cut]))):
                x[e:cut] = 0; n = int(0.015 * sr); x[cut:cut + n] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n)); heads += 1
                print(f"{e / sr:7.2f}s  silenced {(cut - e) / sr:.2f}s before '{W[i0[0]]['w']}'"); break
# hard starts (the "uh" left where no cut was safe begins with a spike: the pop the user heard at line ends):
# fade in over most of the stretch before the first word, 40-150 ms
zz = (x == 0).astype(np.int8); dz = np.diff(np.r_[0, zz, 0])
for e in [e for s, e in zip(np.flatnonzero(dz == 1), np.flatnonzero(dz == -1)) if e - s > 0.02 * sr and e < len(x)]:
    if 20 * np.log10(np.abs(x[e:e + int(0.008 * sr)]).max() + 1e-9) > -20:
        nxt = starts[starts >= e / sr - 0.02]; L = int(np.clip(0.7 * ((nxt[0] if len(nxt) else e / sr + 0.06) - e / sr), 0.04, 0.15) * sr)
        x[e:e + L] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, L)); tails += 1
o = wave.open(out, "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
print(f"{heads} of {len(runs)} sentence starts cleaned, {tails} hard starts softened; length {len(x) / sr:.2f} s")
