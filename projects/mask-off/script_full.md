# Mask Off: full script with the real-audio inserts (draft 4, 2026-12-09)

`script.txt` holds the narration only (our narrator, VoiceStudio). The real clip lines are inserted between narration
lines at mix time.

**Clip source:** the [original clip](https://www.youtube.com/watch?v=6zVG7r1X8rc) (Zacky Sena, posted 3 Dec 2026,
cut from [Myron Gaines' UCLA debate](https://www.youtube.com/watch?v=0rsQeiNlZfM), 27 Nov 2026). Times below are from
its transcript.

| Insert | Clip time | Who | Words (transcript) | Animated as |
|---|---|---|---|---|
| A0 | ≈0:48–0:50 | Debate Guy | "You don't feel pain?" | Debate Guy leans into his mic |
| A1 | 0:51–0:57 | masked kid | "I don't feel any pain… That's actually what they call me in high school, was the no pain feeler guy." | Dex, deadpan, mask on; crowd phones up |
| A2 | 0:57–1:01 | Debate Guy | "Okay. So, but you got to take the mask off, though." | push-in on the Debate Guy, sunglasses |
| A3 | 1:01–1:08 | masked kid | "Well, I don't know. Then I would just mog you to death. So, I would probably mog you to death if I took the mask off." | slow push on Dex; the crowd gasps on "mog" |

I left out the rest of the clip on purpose: the "slave" lines and the jokes about the student's speech impediment.
They aren't the meme people are sharing, and mocking his stutter punches down at a private student.

## Running order (draft 4, user 2026-12-09: "using it as a hook is a bad idea. Connect them to the story … heard mostly in the start, relate both of them")

No flash-forward. Both memes are part of the story itself and play in the first ~40 s. They are connected: Dex is
the Huss kid (everyone parties, he stays home and trains his face), and that training is why he could mog the Debate
Guy to death. Nothing from the real videos is shown; it's all blocky animation, and only the audio is reused.

**Opening (all real audio lands here, 0:00 → about 0:40)**
- **▶ HUSS_A** (0:00, 5.1 s, Dex's own voice): "In this town, everybody goes out partying except me. Huss huss huss…"
  Night. Dex alone in his room, blue mask on, doing jawline reps in a cracked mirror, panting on each "huss". Out the
  window, the whole street is partying.
1. That's Dex. And nobody in this town has ever seen his face. *(the rule)*
2. He has worn the same blue mask since kindergarten. I sit behind him in math. I have never even seen his ears.
3. Every year, his school photo comes back blurry. Just his. *(plant: cameras can't handle his face)*
4. Then the Debate Guy came to town. A folding table. Two microphones. A sign that says, "Prove me wrong."
5. He made the mayor cry. Twice.
6. Then Dex sat down.
- **▶ A0** "You don't feel pain?"
- **▶ A1** "Probably. I don't feel any pain… they call me… the no pain feeler guy."
7. He's not lying. Dodgeball to the face? He doesn't even blink. *(a 2-shot cutaway that proves the claim)*
- **▶ A2** "Okay, but you got to take the mask off, though."
- **▶ A3** "Well, I don't know. Then I would just mog you to death. So I would probably mog you to death if I took the mask off."

**Pay-off**
8. The Debate Guy laughed and said, "Do it."
9. Dex sighed. And pulled the mask down. One inch.
10. The Debate Guy's sunglasses cracked. *(the cracked mirror, again)*
11. His microphone screamed and died.
12. Every phone filming went black at once. *(pays off the blurry photos)*
13. Two inches, and the Debate Guy was on the ground, whispering, "He's so handsome."
- **▶ HUSS_B** "When did you get so good?" (Debate Guy, from the ground) / "I told him the truth. While you were out
  partying." (Dex) *(closes the Huss loop from 0:00)*
14. Dex pulled the mask back up and walked home. Huss. Huss. Huss.
15. The Debate Guy left town that night. His new sign says, "Prove me wrong. Unless you're wearing a mask."
16. Now I get it. The mask was never there to protect Dex. It's there to protect us. *(twist)*
17. Tomorrow is picture day. And the new photographer just said, "No masks." *(next danger)*

**Length:** 188 narration words ≈ 53 s at 212 wpm, plus 29.8 s of real audio (HUSS_A 5.1, A0 0.9, A1 6.6, A2 4.2,
A3 7.7, HUSS_B 4.6), so about 83 s. 25 of those 29.8 s of real audio fall in the opening.

**Dex's look (from the clip still the user sent):** messy dark-brown hair, black rectangular glasses, a light-blue
surgical mask with tiny white dots (ear loops showing), and an olive-green hoodie. Same light skin tone as the cast.
In the story the mask sits up over his nose, because nobody has seen his face. He is the speaker of both the
Huss line and the "no pain feeler guy" lines.

**Faces:** Dex never shows more than one inch under the mask on screen. The "handsome" face stays off-camera; we
cut to reactions instead (cracking sunglasses, the dying mic, black phone screens). The cast keeps the channel's light
skin tones. The Debate Guy is our own blocky character (sunglasses, folding table), not a likeness.

## Titles (yt-package `title.py`)
| Title | Score | Note |
|---|---|---|
| **He'd Mog You To Death If He Took The Mask Off 😷** (pick) | 76 | exact catchphrase (the /yt-viral finding); mobile cut "…If He Took The…" keeps the phrase |
| The No Pain Feeler Guy Took His Mask Off 😷 | 76 | names the meme; mobile cut loses "Off" |
| In This Town, Nobody Has Seen His Face 😷 | 90 | channel shape, but no catchphrase |
| You Gotta Take The Mask Off… 😷 | 90 | short; Myron's line |
| He Took The Mask Off One Inch… 💀 | 90 | spoils the payoff |

Cover text (3 words, no title repeat): **ONE INCH…**

## Real audio (downloaded 2026-12-09 with the user's OK)
- **Source:** `audio/source/no-pain-feeler_6zVG7r1X8rc.wav`, downloaded with yt-dlp 2026.12.06 (installed in `.venv`)
  from youtu.be/6zVG7r1X8rc. Cut with 30 ms fades at the quietest points (room tone −34 to −49 dB):

| File | From–to (s) | Length | Re-transcribed (Whisper small) |
|---|---|---|---|
| `clip_A0_you-dont-feel-pain.wav` | 49.52–50.40 | 0.88 s | "You don't feel pain?" |
| `clip_A1_no-pain-feeler-guy.wav` | 50.40–56.95 | 6.55 s | "probably. I don't feel any pain. That's actually what they call me in in high school was the no pain feeler guy." |
| `clip_A2_take-the-mask-off.wav` | 56.95–61.18 | 4.23 s | "Okay, but you got to take the mask off though" |
| `clip_A3_mog-you-to-death.wav` | 61.18–68.83 | 7.65 s | "…then I would just mog you to death, so I would probably mog you to death if I took the mask off." (Whisper hears "argue the death"; the published transcript and the meme say "mog") |

- `clips_preview.m4a` plays all four in order (19.3 s).
- **Huss audio** (downloaded 2026-12-09 with the user's OK): `audio/source/huss-original_0Dk1IvE6gaw.wav` (15.1 s,
  from the YouTube reupload "Huss huss huss (original)" by budgetz; the meme started with TikTok @larpniverse). Cuts,
  both re-transcribed clean:
  - `clip_HUSS_A_in-this-town.wav`, 0.00–5.06 s. It fades out over 0.12 s because there is no silence before
    "Even my grandma".
  - `clip_HUSS_B_while-you-were-partying.wav`, 10.58–15.14 s.
- The clip has crowd and room noise. In the mix it will sound like a "recorded on a phone" insert, which suits the
  "forty phones came out" scene.
- **Rights:** this audio comes from a third party (Myron Gaines' debate video, via the clip channel). Content ID or
  TikTok may flag or mute the video.
