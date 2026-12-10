# QA report: Dinner Wishes Come True 🍽️ (2026-12-02)

**Final score 70.5 / 100** (measured 73.7 × 0.7 + visual 63 × 0.3). First video in this studio's log; goal 85.
Video: `out/dinner-wishes.mp4`, 720×960, 152.3 s, 87 shots, rendered in 5 min 34 s.

## Timing check (`verify_final.py`)
- Captions: 426 of 427 switches exact (max offset 3 frames); no frame without a caption after the first word.
- Cuts: every expected cut found at offset 0.
- Audio: speech ends 151.24 s, silent hold 1.05 s, hard stop at -20.7 dBFS.

## Measured (`qa_score.py score`)
| Category | Score | This video vs target |
|---|---|---|
| camera | 51 | frame-to-frame change median 1.96 vs 9.62 |
| detail | 63 | edge density 9.2 % vs 13.6 % |
| pacing | 72 | mean shot 1.95 s vs 1.46; 30 cuts/min vs 40 |
| colour | 72 | brightness 0.85, saturation 0.73, hue 0.60; luma 96 vs 101, warmth 1.69 vs 1.71 |
| narration | 80 | 170 words/min vs 188; pause median 0.38 s vs 0.36 (the recording, not the edit) |
| captions | 89 | placement exact; 2.8 word changes/s vs 4.6 (follows from the slower voice) |
| arc | 91 | last third brightness ×0.76 (target ×0.74), warmth ×1.44 (×1.69) |
| sound | 98 | hold 1.05 s vs 1.08 |

## Visual review (done by Claude in the main session, not a separate reviewer; no target sheet in this studio, so judged against the written style rules only)
| # | Item | Score | Evidence |
|---|---|---|---|
| 1 | Character style | 8 | Flat blocky cast, distinct colours, faces read in every close-up. |
| 2 | World style | 6 | Cobbles, brick and stone are textured; the kitchen and the tablecloth are large plain areas. |
| 3 | Framing and shot sizes | 6 | Good mix early; the courtyard act repeats one medium framing behind the table for about 25 shots. |
| 4 | Camera angles | 6 | Eye level throughout; almost no high or low angles after the opening aerial. |
| 5 | Camera movement | 4 | Push-ins are too slow to see between neighbouring frames (measured 1.96 vs 9.62); few whips. |
| 6 | Staging | 6 | Crowds fill the courtyard and streets; kitchen and bedroom shots are sparse. |
| 7 | Lighting and colour | 7 | Clear day → sunset → bleached day → night arc; night interiors still read as day. |
| 8 | Effects | 6 | Stars and the lit pumpkin read well, nothing blows out; very few effects overall. |
| 9 | Captions and faces | 8 | Captions clear of faces after the storyboard fixes; expressions change on the words. |
| 10 | Overall | 6 | Same family of look, but calmer and slower than the style. |
| | **Total** | **63** | |

## What to change next time
1. **Camera motion** (camera 51): in `make_story.py` `cam()`, push 0.35 to 0.45 instead of 0.2, add 1.5 to 2 studs of sideways drift on every shot, and a whip-in on about one shot in four. Close-ups: sideways drift of 1.5 studs instead of a push.
2. **More cuts** (pacing 72): plan about 100 shots for 150 s (mean 1.5 s); add cuts on clause starts (", and", ", with") and on punchline words, not only on sentences.
3. **Vary the long location** (visual 3 and 4): when one place carries 25+ shots, rotate the angles: over the shoulder of a diner, high angle down the table, a reverse shot toward the gate, a low angle for the threat.
4. **Detail** (63): dress the kitchen and bedroom with more props (shelves, pots, frames, a clock), give tablecloths a pattern or runner, and avoid close-ups that are mostly plain cloth.
5. **Narration pace** (80): ask for the ElevenLabs speed around 1.1, or offer a pitch-preserving 8 % speed-up, to reach about 188 words per minute.
