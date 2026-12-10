# Skills guide (research 2026-12-07)

What Claude Code skills this studio uses, which to add, and which to avoid. Every repo below was checked live on
2026-12-07 through the GitHub API (stars, last push, license) and by reading its SKILL.md files. Re-check before
installing anything months later: skills move fast.

**Status: the user approved all 3 picks on 2026-12-07 and they are installed:** `remotion-best-practices` (remotion-dev/skills @95b307d) and the 6 `threejs-*` skills (CloudAI-X @0e18186, MIT; licence copied to `.claude/skills/threejs-LICENSE.txt`) in the studio's `.claude/skills/`; `systematic-debugging` (obra/superpowers @22f0b46, MIT) in `~/.claude/skills/`. They are wired into the companion table in `blocky-3d-story-video/SKILL.md` with both guardrails. To update one later, re-clone and copy the same folder over it.

## 1. Current setup (keep all of it)

| Skill / plugin | Where | Verdict | Why |
|---|---|---|---|
| `blocky-3d-story-video` | `~/.claude/skills` | **Keep (core)** | The whole pipeline; its "Companion skills" table wires every other skill in |
| `napkin` | `~/.claude/skills` | **Keep** | Studio runbook (`.claude/napkin.md`); identical to upstream [blader/napkin](https://github.com/blader/napkin) (793★, MIT) |
| `storytelling-hooks` | `~/.claude/skills` | **Keep** | Three-layer hooks for Shorts; nothing found online beats it for short-form |
| `channel-formula` | `~/.claude/skills` | **Keep** | Own-data formula check; becomes useful as the channel collects hits and flops |
| `yt-viral`, `yt-package`, `yt-seo`, `yt-retention`, `yt-audit`, `yt-comment`, `yt-plan` | `~/.claude/skills` | **Keep** | Each has a defined place in the pipeline; `title.py`, `swipe.py`, `retention.py` are the useful parts |
| `yt-script/`, `yt-edit/` (no SKILL.md) | `~/.claude/skills` | **Keep, never delete** | Support files that yt-viral, yt-audit and yt-retention load |
| `ponytail` plugin | desktop app | **Keep** | Smallest-change coding style + end-of-reply risk line |
| Built-in: `skill-creator`, `deep-research`, `consolidate-memory`, `/code-review`, `/simplify` | app | **Keep, use more** | Already free; `consolidate-memory` would tidy the long memory index |

No harmful duplicates in the current set. The only overlap is `storytelling-hooks` vs the hook rules inside
`blocky-3d-story-video`, and they are wired to work together (the skill writes the hooks, the pipeline places them).

## 2. Recommended to install (3 picks, ranked)

### 1. Remotion official skill: `remotion-best-practices` (gap: Remotion know-how)
- Source: [remotion-dev/skills](https://github.com/remotion-dev/skills), by the Remotion team. 8,916★, pushed 2026-12-02.
- What it adds: a router skill with rule files for audio, ffmpeg, captions/subtitles, fonts, motion blur, color
  correction, compositions, rendering, Studio and upgrades. These cover the problems the studio hit by hand: the
  ffmpeg/dylib issue, caption fonts, `delayRender`, the zod version warning (`remotion-upgrade`).
- Fit: Remotion 4.0.545 is installed. **Guardrail:** its `3d.md` rule says to wrap 3D in `@remotion/three`
  `<ThreeCanvas>` / React Three Fiber. Our engine deliberately renders through its own `src/remotion/CanvasHost.tsx`
  (frame-driven, `delayRender` per frame). Ignore that rule; never migrate the engine to R3F.
- Install (project-level, this studio only):
  ```bash
  git clone --depth 1 https://github.com/remotion-dev/skills /tmp/remotion-skills && mkdir -p .claude/skills && cp -R /tmp/remotion-skills/skills/remotion-best-practices .claude/skills/
  ```
  Alternative with the skills CLI: `npx skills add remotion-dev/skills --skill remotion-best-practices -a claude-code`
- Note: the repo has no license file. Remotion's own license is free for individuals and companies of up to 3 people.

### 2. Three.js skills: 6 of 13 from `CloudAI-X/threejs-skills` (gap: 3D quality and speed)
- Source: [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills). 4,938★, MIT, pushed 2026-10-19.
  Plain markdown only (no scripts). Targets three.js r186; we run r187 (0.187.0), so the API matches.
- Take only: `threejs-fundamentals`, `threejs-lighting`, `threejs-materials`, `threejs-postprocessing`
  (our `src/engine/post/pipeline.ts` uses EffectComposer, UnrealBloom and GTAO), `threejs-performance`
  (render time per frame), `threejs-animation`.
- Skip: `react-three-fiber`, `interaction`, `loaders`, `asset-pipeline`, `shaders`, `textures`, `geometry`. We don't
  use R3F, input or glTF, and our textures and geometry are procedural in `src/engine/tex` and the avatar code.
- **Guardrail:** its examples run a realtime loop (`requestAnimationFrame`, `THREE.Timer`). In this studio, time is
  always `useCurrentFrame()` / the shot frame; never add realtime clocks to the engine.
- Install (project-level):
  ```bash
  git clone --depth 1 https://github.com/CloudAI-X/threejs-skills /tmp/threejs-skills && mkdir -p .claude/skills && for s in fundamentals lighting materials postprocessing performance animation; do cp -R /tmp/threejs-skills/skills/threejs-$s .claude/skills/; done
  ```

### 3. `systematic-debugging` only, from obra/superpowers (gap: debugging discipline)
- Source: [obra/superpowers](https://github.com/obra/superpowers). 334K★, MIT, pushed 2026-11-28; also in Anthropic's
  official plugin marketplace.
- What it adds: root cause before any fix, a stop-and-rethink rule after 3 failed fixes, and root-cause tracing. That
  fits the studio's long render/debug loops (clipping props, lighting blow-outs, sync bugs).
- Take this one skill folder only, not the whole plugin (see "Avoid"). Two lines in it point to other superpowers
  skills (TDD, verification); without the plugin those are simply skipped.
- Install (global):
  ```bash
  git clone --depth 1 https://github.com/obra/superpowers /tmp/superpowers && cp -R /tmp/superpowers/skills/systematic-debugging ~/.claude/skills/
  ```

### Optional, low priority
- `typescript-lsp` from Anthropic's official marketplace: code intelligence (go-to-definition, type errors) for the
  TypeScript engine. Needs `npm i -g typescript-language-server typescript` first. Install:
  `/plugin install typescript-lsp@claude-plugins-official`. Worth it only if engine work grows.

## 3. Avoid (checked, not worth it here)

| Candidate | Why not |
|---|---|
| [AgriciDaniel/claude-youtube](https://github.com/AgriciDaniel/claude-youtube) (951★) | Duplicates the 7 yt-* skills already wired in; marked Beta; no push since 2026-04-10 |
| [adityaarsharma/youtube-marketing-skills](https://github.com/adityaarsharma/youtube-marketing-skills) (95★) | Duplicates yt-*; needs a Google Cloud project with OAuth for analytics; small user base |
| [danjdewhurst/story-skills](https://github.com/danjdewhurst/story-skills) (500★, MIT, active) | Good quality but built for novels (chapters, books, submission). Its plot-structure skill mentions twists once and short-form barely; our 2-minute format is covered by the blocky skill's measured script style plus storytelling-hooks |
| [badgids/Story-Film-Skills](https://github.com/badgids/Story-Film-Skills) (13★) | Too new and too small to trust |
| Full `superpowers` plugin | Adds a session-start hook and mandatory brainstorm → plan → TDD → git-worktree flows built for software teams. The studio isn't a git repo, the channel brief says run autonomously, and ponytail sets the coding style. Take only `systematic-debugging` |
| `hyperframes` (HeyGen, official marketplace) | A competing HTML-to-video stack; we already have Remotion |
| `remember`, `claude-md-management` (official) | Duplicate the memory files, napkin and CHANNEL_GUIDE.md |
| `playwright`, `chrome-devtools-mcp` (official) | Already have the built-in browser plus Claude in Chrome |
| `frontend-design` (official) | Web-page UI design; not this project |
| `founder-*` skills | Removed by the user on 2026-12-06; never reinstall |
| Mirror listings (skills.sh, tessl, mcpservers.org copies of "remotion-best-practices" etc.) | Third-party re-publishings of unknown freshness; always install from the upstream GitHub repo |

## 4. Where the new skills plug in (once approved)

| When | Skill |
|---|---|
| Any Remotion change: captions, audio mix, render flags, fonts, upgrades (e.g. the zod 3→4 warning) | `remotion-best-practices` |
| Lighting looks, bloom/AO, materials, render speed per frame, rig/animation code in `src/engine` | the 6 `threejs-*` skills |
| Any bug, broken shot or failed render, before touching code | `systematic-debugging` |
| Blender models (2026-12-08): GLB loading, materials, animating rigid-part characters | `threejs-animation`, `threejs-materials`, `threejs-lighting`. No Blender skill exists in the catalog (searched 2026-12-08); `WORKFLOW_BLENDER.md` is the reference |

Add these rows to the "Companion skills" table in `blocky-3d-story-video/SKILL.md` after installing, with the two
guardrails (no `<ThreeCanvas>`/R3F migration; no realtime clocks).

## 5. How this was checked
- Local: `~/.claude/skills` (11 skills + 2 support folders), the plugin store (ponytail), `~/.claude/settings.json`
  (Roblox Studio hooks only), memory notes `skill-setup`, `no-founder-skills`, `channel-brief`, the napkin.
- Online: web searches for Remotion, Three.js, story/screenwriting, YouTube and productivity skills; the GitHub API for
  stars, push dates and licenses; the actual SKILL.md text of each shortlisted skill; Anthropic's official
  marketplace catalog (316 plugins, `anthropics/claude-plugins-official/.claude-plugin/marketplace.json`).
- Not checked: running any of the new skills in a real session; star counts are a popularity signal, not proof of
  quality.

Sources: [remotion-dev/skills](https://github.com/remotion-dev/skills) ·
[CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) ·
[obra/superpowers](https://github.com/obra/superpowers) ·
[anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) ·
[anthropics/skills](https://github.com/anthropics/skills) ·
[danjdewhurst/story-skills](https://github.com/danjdewhurst/story-skills) ·
[AgriciDaniel/claude-youtube](https://github.com/AgriciDaniel/claude-youtube) ·
[adityaarsharma/youtube-marketing-skills](https://github.com/adityaarsharma/youtube-marketing-skills) ·
[travisvn/awesome-claude-skills](https://github.com/travisvn/awesome-claude-skills) ·
[ComposioHQ/awesome-claude-skills](https://github.com/ComposioHQ/awesome-claude-skills) ·
[Claude Code: discover plugins](https://code.claude.com/docs/en/discover-plugins)
