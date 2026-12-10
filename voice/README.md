# Channel voice (user's choice, 2026-12-06)

The narrator for every Roblox story video is the user's "youtube" voice profile in VoiceStudio (profile id `519003f0`),
cloned by **Qwen3-TTS Base** (`mlx-community/Qwen3-TTS-12Hz-0.6B-Base-8bit`, MLX-Audio engine, listed as Apache-2.0).
The user picked it on 2026-12-06 after comparing `compare_A_omnivoice_noncommercial.wav` (OmniVoice, liked first, but
its weights are CC-BY-NC) with `compare_B_qwen3_commercial_ok.wav` (Qwen3, chosen for the licence).

- `youtube_ref.mp3`: the profile's reference recording, **the user's own voice** (confirmed 2026-12-06; not an
  ElevenLabs voice) (a backup of
  VoiceStudio's `~/Library/Application Support/OmniVoice/voices/519003f0.mp3`).
- `youtube_profile.json`: the profile as VoiceStudio stores it, including the reference text.
- `youtube_pace_sample.wav`: the first OmniVoice pace test (same as compare A).
- `compare_B_qwen3_commercial_ok.wav`: **the chosen voice and pace** (Qwen3, tempo 0.75, seed 4242, 195 wpm).

Make narration: open VoiceStudio (MLX-Audio's model set to Qwen3-TTS Base in Model Catalogue), then
`.venv/bin/python scripts/narrate_voicestudio.py projects/<name>/script.txt projects/<name>/audio/narration.wav`.

If the profile is ever lost, recreate it in VoiceStudio from `youtube_ref.mp3` with the reference text in the JSON,
then pass its new id with `--profile`.
