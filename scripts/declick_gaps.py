"""Fade the hard edges where a generated narration meets its inserted digital silence (clicks at every sentence end).

usage: declick_gaps.py in.wav out.wav [--out-ms 60] [--in-ms 15]
Only samples next to runs of exact zeros change, so word timings stay the same.
Then run strip_tts_grunts.py for the "uh" the TTS puts before each sentence.
"""
import argparse, wave
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("inp"); ap.add_argument("out")
ap.add_argument("--out-ms", type=float, default=60); ap.add_argument("--in-ms", type=float, default=15)
a = ap.parse_args()

w = wave.open(a.inp); sr, ch = w.getframerate(), w.getnchannels(); assert ch == 1 and w.getsampwidth() == 2, "expected 16-bit mono"
x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768; w.close()

def edges(x, sr):
    z = (x == 0).astype(np.int8); d = np.diff(np.r_[0, z, 0])
    return [(s, e) for s, e in zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1)) if e - s > 0.02 * sr]

def jumps(x, sr):   # loudest sample within 1 ms either side of each silence edge
    k = int(0.001 * sr); return max(max(np.abs(x[max(0, s - k):s]).max(initial=0), np.abs(x[e:e + k]).max(initial=0)) for s, e in edges(x, sr))

y = x.copy(); n_out, n_in = int(a.out_ms / 1000 * sr), int(a.in_ms / 1000 * sr)
runs = edges(x, sr)
for s, e in runs:
    if s > 0:
        m = min(n_out, s); y[s - m:s] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, m))
    if e < len(y):
        m = min(n_in, len(y) - e); y[e:e + m] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, m))

before, after = jumps(x, sr), jumps(y, sr)
assert after < 0.01, f"edges still loud after fading: {after:.4f}"   # self-check: no edge louder than -40 dBFS
o = wave.open(a.out, "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr)
o.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); o.close()
print(f"{len(runs)} silence edges faded ({a.out_ms:.0f} ms out, {a.in_ms:.0f} ms in); loudest edge sample "
      f"{20 * np.log10(before + 1e-9):.1f} -> {20 * np.log10(after + 1e-9):.1f} dBFS; length unchanged {len(y) / sr:.2f} s")
