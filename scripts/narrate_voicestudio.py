# Narration in the channel voice (the user's "youtube" profile in VoiceStudio, cloned by Qwen3-TTS Base through MLX-Audio),
# one sentence at a time, joined with real pauses. VoiceStudio must be running (open the app; backend at localhost:3900)
# with MLX-Audio's model set to Qwen3-TTS Base (Model Catalogue, or POST /engines/select).
#   .venv/bin/python scripts/narrate_voicestudio.py projects/<name>/script.txt projects/<name>/audio/narration.wav
# Then align.py and voice_check.py as usual. Whole-paragraph generation runs sentences together with no pauses and
# reads too fast, so each sentence is made on its own.
import argparse, io, re, subprocess, wave
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("script"); ap.add_argument("out")
ap.add_argument("--profile", default="519003f0")   # "youtube" voice profile
ap.add_argument("--speed", type=float, default=0.85); ap.add_argument("--seed", default="4242")
ap.add_argument("--tempo", type=float, default=0.75)   # pitch-kept time stretch: Qwen3-TTS ignores --speed and reads ~258 wpm
ap.add_argument("--gap", type=float, default=0.30); ap.add_argument("--line-gap", type=float, default=0.55)
ap.add_argument("--retries", type=int, default=0)   # re-generate (seed+1, +2...) a sentence whisper doesn't hear word for word: Qwen3 sometimes opens with a loud "Right?"/"I" grunt strip_tts_grunts can't cut, or drops a word ("that night" -> "that") (Mask Off)
ap.add_argument("--url", default="http://localhost:3900"); ap.add_argument("--engine", default="mlx-audio")   # Qwen3-TTS Base (Apache-2.0, user's pick 2026-12-06); OmniVoice: --engine omnivoice --tempo 1
a = ap.parse_args()
SR = 24000

def say(text, seed=None):
    wav = subprocess.run(["curl", "-sf", "-X", "POST", f"{a.url}/generate", "--form-string", f"text={text}", "-F", "language=en", "-F", f"profile_id={a.profile}",
                          "-F", f"speed={a.speed}", "-F", f"seed={seed or a.seed}"] + (["-F", f"engine={a.engine}"] if a.engine else []), capture_output=True, check=True).stdout
    w = wave.open(io.BytesIO(wav)); assert w.getframerate() == SR and w.getnchannels() == 1, "expected 24 kHz mono"
    if a.tempo != 1.0:   # ffmpeg atempo keeps the pitch
        import imageio_ffmpeg
        wav = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", "pipe:0", "-af", f"atempo={a.tempo}", "-ar", str(SR), "-ac", "1", "-f", "wav", "pipe:1"],
                             input=wav, capture_output=True, check=True).stdout
        w = wave.open(io.BytesIO(wav))
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    loud = np.flatnonzero(np.abs(x) > 0.02)   # trim the clip's own silence so the gaps are ours
    if not len(loud): return x
    x = x[max(0, loud[0] - int(0.03 * SR)):loud[-1] + int(0.12 * SR)].copy()
    fi, fo = int(0.015 * SR), int(0.06 * SR)   # fade the cut edges: hard cuts into the inserted silence clicked (Grey Summer)
    x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, fo))
    return x

whisper = None
def words(t): return [w.replace("'", "") for w in re.findall(r"[a-z0-9']+", t.lower())]
def heard(x):
    global whisper
    if whisper is None:
        from faster_whisper import WhisperModel; whisper = WhisperModel("small", device="cpu", compute_type="int8")
    p = np.zeros(int(0.3 * SR), np.float32); y = np.concatenate([p, x, p])
    y = np.interp(np.arange(0, len(y), SR / 16000), np.arange(len(y)), y).astype(np.float32)
    return words(" ".join(s.text for s in whisper.transcribe(y, language="en", beam_size=5)[0]))

def say_checked(text):
    import difflib
    want, best = words(text), None
    for r in range(a.retries + 1):
        x = say(text, int(a.seed) + r)
        if not a.retries: return x
        got = heard(x); score = (got[:1] == want[:1], difflib.SequenceMatcher(None, got, want).ratio())
        if best is None or score > best[0]: best = (score, x)
        if got == want: return x
        print(f"    seed {int(a.seed) + r}: heard {' '.join(got)!r}", flush=True)
    return best[1]   # shortcut: whisper mishears some short words ("Dex" -> "next"), so the closest try is kept; check the log

def sentences(line):   # split after . ! ? (and a closing quote), keeping the punctuation
    return [s for s in re.split(r'(?<=[.!?])["”]?\s+(?=["“]?[A-Z])', line.strip()) if s]

lines = [l for l in open(a.script).read().splitlines() if l.strip()]
parts = []
for li, line in enumerate(lines):
    ss = sentences(line)
    for si, s in enumerate(ss):
        print(f"[{li + 1}/{len(lines)}] {s}", flush=True)
        parts.append(say_checked(s))
        parts.append(np.zeros(int((a.gap if si < len(ss) - 1 else a.line_gap) * SR), np.float32))
y = np.concatenate(parts[:-1])
assert len(y) > SR, "no audio"
w = wave.open(a.out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((np.clip(y, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
print(f"wrote {a.out}: {len(y) / SR:.1f} s, {sum(len(sentences(l)) for l in lines)} sentences")
