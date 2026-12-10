# Paper Birds — packaging (2026-12-06)

Video: `out/paper-birds.mp4` (158 s, 1080 × 1920). Cover: `out/paper-birds_cover.png` (a clean frame with no text; add
the cover text in each app so it uses that platform's font and safe area).

## Title

Ten candidates were scored with `yt-package/title.py`. All passed the length and repetition checks except two
41-character titles, which are cut on mobile. The tool's one flag ("no number") is ignored on purpose, as with Say It
Small: the niche leaders don't use numbers.

| Rank | Title | Why |
|---|---|---|
| 1 | **Who Sent The Bird? 🕊️** | A mystery question in 4 words and the leaders' short-title shape. It is the question the video answers at 1:47 (Otis). It is our A/B test against Say It Small's rule title. |
| 2 | Never Talk Behind Their Back 🕊️ | The rule as a warning, the same shape as "Never Feed Your Fear". Use it if the short shape underperforms. |
| 3 | Paper Birds 🕊️ | The story's name. Only lands after watching, so it is weak cold. |

Use #1 on all three platforms, so one name makes comments and duets findable.

## Cover

- **Image:** Juno sitting up in bed at dawn, hugging her knees. A paper bird has just landed on her pillow (shot 5
  of the storyboard, 0:05).
- **Text (3 words): IN YOUR VOICE.** Large white block letters with a thick dark outline, upper third, on the warm
  wall above the headboard. The title asks "who"; the cover gives the creepy rule. They use different words.
- Why it works: a small kid and a bird that talks is an instant contrast, and "your voice" makes every viewer imagine
  what their own bird would say.

## On-screen hook (TikTok and Reels only)

Over the first 2 seconds, top third, the same style as the cover text:
**"The meanest kid in my school has never gotten a single bird."**
The voice says the rule while the text teases the bully: two hooks at once (`hooks.md` #5). Leave YouTube clean: Shorts
covers the top of the frame with its own UI.

## YouTube Shorts

**Title:** Who Sent The Bird? 🕊️

**Description:**
```
In this town, if you talk behind someone's back, a paper bird tells them. In your voice.

What would your bird say about your best friend? Tell me in the comments 👇

#shorts #animation #story #storytime #blocky
```

## TikTok

**Cover text:** IN YOUR VOICE
**Caption:**
```
in this town if you talk behind someone's back a paper bird tells them 🕊️ in your voice. who sent juno's bird? #animation #storytime #fyp #blocky #3danimation
```

## Instagram Reels

**Cover:** `out/paper-birds_cover.png` + "IN YOUR VOICE" (set the grid crop to the middle so Juno and the bird both
show).
**Caption:**
```
In this town, a paper bird tells them. In your voice. 🕊️
Who sent Juno's bird?

Comment what your bird would say 👇

#animation #storytime #reels #3danimation #blockystory
```

## First comment to pin (all platforms)

```
Mine would say "she hums when she does math" 🕊️ what would yours say?
```

This is the story's own nice-bird line turned into an easy, kid-safe reply. It is a guess, not measured: compare
comment counts with videos that had no pinned comment. Nothing here claims views or results, or that the story is
true.

---

## Update 2026-12-07: final YouTube packaging (yt-viral + yt-seo, the user asked)

**yt-viral** (public, logged-out channel pages, 319 Shorts from 10 niche channels; multiple = views ÷ that channel's
median): the outliers state the town's rule in the title. Kip "In This Town, Never Tell It Your Name" 16.8×, Spok "In
This World, EVERYONE Has a Dragon" 22.5×, Gnarlywords "In This World, You Must Say 'Yes' To The King" 66.7×, Timmy "In
this town, you shouldn't be outside when the siren goes off" 18.5×, Loops "In This World, EARTH is Deadly" 17.1×. No
question title ("Who…?") is among the top 30. Our own best video (8.3K) is also a rule title. So the question title
"Who Sent The Bird?" is dropped for YouTube. (Multiples were computed in the page, same maths as `swipe.py`.)

**Title (YouTube):** In This Town, Never Talk Behind Their Back 🕊️
(title.py 80/100: 45 chars; mobile cut "…Never Talk Behind Their…" keeps the rule; no repeat with the cover text IN YOUR VOICE)

**Description (yt-seo; Shorts live on the feed, so the first two lines are written for the viewer, not search):**
```
In this town, if you talk behind someone's back, a paper bird tells them. In your voice.
Juno gets the same mean bird every morning… until a kind one arrives in a voice nobody knows. An animated "in this town" story with a twist.

What would your bird say about your best friend? 👇

#shorts #inthistown #animatedstory #storytime #plottwist
```

**Tags:** in this town, in this town story, animated story, blocky animation, 3d animated short, paper bird, talk
behind your back, plot twist, storytime, stories by sven, bully story, kindness story

**Query test:** "in this town story" (title + line 1), "talk behind someone's back" (title + line 1), "animated
story twist" (line 2). All three sets of words are in the title or the first two lines.

TikTok and Reels captions above are unchanged.
