# Video Director Skill (`/video-director`)

> **Master AI Creative Director, Motion Graphics & Hybrid Multimodal Production Suite** for Antigravity, Claude Code, Codex, Cursor, and OpenCode — covering **commercial videos, AI-generated videos & images, paid ad statics, YouTube/Reels thumbnails, Instagram Reels, TikTok, YouTube Shorts, talking-head repurposing, editorial explainers, human-grade voiceover/pronunciation, and Arabic (RTL) + English (LTR) motion graphics**.

---

## What's Inside This Repository

This repository bundles the original **`/video-director`** orchestrator, 12 deep progressive-disclosure production playbooks (`00`–`11`), a portable canonical specialist agent (`agents/video-director.md`), a zero-dependency Python CLI engine (`scripts/video_director.py` + 12 modular helpers), unit tests, and 4 companion video skills ready out of the box:

| Component | Role | Capabilities |
| :--- | :--- | :--- |
| **`video-director`** *(Original)* | Master Creative Director & Orchestrator | Adaptive vague-idea agency interview, immutable Zero-Music Policy (`POLICY_LOCK.md`), 12 domain playbooks (`00`–`11`), 24 Remotion shot cards, 6 editorial explainer grammars, hybrid AI video/image routing (with Pre-Flight Credit Gate), single-take human VO & Arabic Tashkeel pronunciation prep, FFmpeg vocal mastering, audio cadence detection, Anti-PPT & Zero-Music storyboard linting, WhisperX/SRT caption alignment, safe-zone contact sheets, CSV A/B batching, and MP4 QA |
| **`motion-style-packs`** *(Original)* | 7 Reusable Motion Style Packs | Progressive-disclosure visual/motion presets (`editorial-crimson-collage`, `apple-saas-ui-motion`, `bold-brand-app-promo`, `arab-heritage-story`, `obsidian-glow-ui`, `arabic-code-motion`, `digage-white-studio`) with JSON tokens, dual Remotion + HTML `seek(t)` + EffectCraft guidance, and Arabic RTL / Zero-Music rules |
| **`remotion-best-practices`** *(Bundled)* | React Programmatic Video Engine | Official Remotion best practices across 14 modules (`create`, `markup`, `render`, `elements`, `multimedia`, `studio`, `maps`, etc.) |
| **`remotion-captions`** *(Bundled)* | Word-Level Kinetic Captions | Whisper/JSON caption transcription, SRT import, and TikTok/Reels active-word caption rendering |
| **`ffmpeg-skill`** *(Bundled)* | 41 Local FFmpeg Tools | Lossless cuts, silence removal, `9:16` reframing, subtitle burn-in, overlays, EBU R128 loudness, and platform compliance exports — zero cloud, zero API keys |

---

## Modular Knowledge Base (`skills/video-director/references/`)

`/video-director` uses progressive disclosure — loading only the playbook(s) needed for the active brief:

0. **`00-creative-intake-interview.md`** — Adaptive Deep Agency Interview for vague/zero-reference ideas: plain-language `ask_question` translation, 3-direction moodboard pitches, reusable per-system `brand-kit.sample.json` presets (`users`, `initiatives`, `companies`), and token-budget / 2-stage checkpoint rules.
1. **`01-commercial-ad-strategy.md`** — Performance creative briefs, 5 Schwartz awareness levels, short-form ad structures (`PAS`, `AIDA`, `UGC Native`, `Before-After-Bridge`, `Hype Sting`, `Us vs. Them`), **60s commercial arcs**, **motion-only / SFX-only silent spots** (with reading-time math), **brand & anniversary narrative films**, **software workflow explainers**, and production storyboard formats.
2. **`02-reels-shorts-safezones.md`** — Exact pixel safe-zone coordinates for Instagram Reels, TikTok, YouTube Shorts, Universal `9:16` (`x: 60..920`, `y: 250..1440`), `4:5` Meta Feed, `1:1` Square, and `16:9` YouTube/Web Hero, plus retention pacing and seamless loop design.
3. **`03-motion-graphics-craft.md`** — Complete **12 animation principles** (with when-to-use vs. restraint guidance), visual hierarchy & negative space, timing vs. spacing, 3-tier motion hierarchy, eye-trace continuity, 2D/2.5D/3D decision rules, intentional stillness, and accurate software/POS UI representation.
4. **`04-arabic-bilingual-motion.md`** — Production-grade **Arabic (RTL) & Bilingual AR/EN** motion design: curated font pairings (`Cairo`, `IBM Plex Sans Arabic`, `Readex Pro`, `Alexandria`), zero-ligature-break animation (word-stagger & RTL `clip-path` wipes — never per-character splitting), `<bdi dir="ltr">` BiDi isolation for prices/URLs/brands, and RTL motion sweeps.
5. **`05-talking-head-and-sound.md`** — Talking-head Reels pipeline + **4-category Zero-Music sound design** (`vo-sfx`, `sfx-only` motion-only, and `silent` modes) + measured `-16 LUFS` / `<= -4 dBFS` 2-pass vocal mastering.
6. **`06-batch-ab-and-qa.md`** — Data-driven CSV A/B ad factory (`1 parameterized template × CSV = N variants`), alpha/transparency & folder handoff standards, Creative + Editorial QA gate, exact-seek safe-zone contact sheets, and full exported MP4 technical QA (`BT.709`, `fps`, loudness, mono collapse, visual slop).
7. **`07-shot-recipe-catalog.md`** — 28 canonical Remotion shot recipe cards (`HOOK-*`, `UI-*`, `PROOF-*`, `TRANS-*`, `TALK-*`, `CTA-*`, `STORY-*`) with RTL mirroring & safe-zone anchors, `<Sequence>`-safe 2.5D `CameraRig.tsx`, and reference-animation porting rules.
8. **`08-art-styles-and-explainers.md`** — 6 offline-ready editorial & artistic explainer philosophies (`kurzgesagt-flat`, `3b1b-math`, `vox-editorial`, `keynote-minimal`, `finance-chart`, `tactile-art-print`) + the mandatory Storyboard-First Anti-PPT Gate.
9. **`09-generative-video-and-images.md`** — Generate vs. post-production boundary matrix, anti-overload shot prompt template, 3-tier generation fallback ladder, hybrid AI router (`image-generator`, `gemini-api`, `kling-ai`, `invideo`, `canva`, Remotion/FFmpeg), and Strict Pre-Flight Credit Approval Gate.
10. **`10-image-and-thumbnail-craft.md`** — Standalone ad statics, YouTube thumbnails, Reels `1:1` center-crop cover safety, character/product consistency packs, and the Text-Free Plate → Vector Typography Overlay rule.
11. **`11-human-voiceover-and-pronunciation.md`** — Single-Take Master Track workflow, Arabic full-Tashkeel & dialect locking, `pronunciation-map.json` brand/number expansion, `acrossfade` retake bridging, FFmpeg vocal chain, and back-transcription pronunciation QA.

---

## Installation

### Option 1 — Team Onboarding & Self-Contained Antigravity Plugin (Recommended)

This repository includes `plugin.json`, `rules/AGENTS.md` (Immutable Zero-Music Policy), `scripts/setup-windows.ps1`, `scripts/setup-mac.sh`, and a ready-to-paste AI agent onboarding prompt in **[`TEAM_SETUP.md`](./TEAM_SETUP.md)**.

```powershell
# Windows (PowerShell 5.1+) — installs runtimes, plugin, 6 CC0 SFX companion skills, Playwright & EffectCraft MCP
git clone https://github.com/Muaz-Aldalil/video-director-skill.git "$env:USERPROFILE\.gemini\config\plugins\video-director"
powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\.gemini\config\plugins\video-director\scripts\setup-windows.ps1"
```

```bash
# macOS / Linux (Bash)
git clone https://github.com/Muaz-Aldalil/video-director-skill.git "$HOME/.gemini/config/plugins/video-director"
bash "$HOME/.gemini/config/plugins/video-director/scripts/setup-mac.sh"
```

Pull future updates in one command: `git -C ~/.gemini/config/plugins/video-director pull --ff-only`. See [`TEAM_SETUP.md`](./TEAM_SETUP.md) for the copy-paste prompt teammates can hand directly to their AI agents, ArtCraft Suite setup (5 approved apps — never `LoopCraft`), and team licensing notes.

### Option 2 — Skills CLI (Claude Code, Codex, Cursor, OpenCode, Antigravity)

```bash
# Install the entire 5-skill video suite globally
npx skills add Muaz-Aldalil/video-director-skill -g -y

# Or install only the master /video-director orchestrator
npx skills add Muaz-Aldalil/video-director-skill@video-director -g -y
```

### Option 3 — Manual Copy From Clone

```bash
git clone https://github.com/Muaz-Aldalil/video-director-skill.git
cd video-director-skill
```

Copy `skills/*` into your agent's skill directory:
- **Antigravity:** `.agents/skills/` (project) or `~/.gemini/config/skills/` (global)
- **Claude Code:** `.claude/skills/` (project) or `~/.claude/skills/` (global)
- **Codex:** `.agents/skills/` (project) or `~/.agents/skills/` (global)
- **OpenCode:** `.opencode/skills/` (project) or `~/.config/opencode/skills/` (global)

### Optional Companion Skills (Recommended Add-Ons)

For one-shape talking-head B-roll, local SAM 2 subject isolation, HTML launch explainers, and CC0 `-16 LUFS` sound design, pair this suite with [`Barty-Bart/motion-graphics`](https://github.com/Barty-Bart/motion-graphics):

```bash
npx skills add Barty-Bart/motion-graphics@sound-effects
npx skills add Barty-Bart/motion-graphics@motion-broll
npx skills add Barty-Bart/motion-graphics@explainer-high-energy
```

---

## Deterministic Local CLI (`scripts/video_director.py`)

Zero mandatory external Python dependencies (Python 3.10+ stdlib core; `ffmpeg` + `ffprobe` required for `qa-check` and PCM fallback; optional `uv run --with librosa` for studio-grade beat tracking and optional local `whisperx` CLI for forced word alignment). Every command writes structured JSON/SVG artifacts to `--output`:

```bash
# 0. Check local binaries, optional librosa/whisperx & gemini-api auth readiness
python scripts/video_director.py doctor

# 1. Export platform safe zones + generate a visual QA overlay SVG
python scripts/video_director.py specs \
  --platform universal-9x16 \
  --output out/specs.json \
  --svg-guide out/safezone-9x16.svg

# 2. List reusable motion style packs & scaffold a styled bilingual creative brief & beat-locked scene sheet
python scripts/video_director.py styles
python scripts/video_director.py brief-init \
  --title "SaaS Launch Reel" \
  --format reel \
  --platform reels \
  --locale bilingual \
  --duration 15 \
  --bpm 128 \
  --style arabic-code-motion \
  --brand-kit skills/video-director/templates/brand-kit.sample.json \
  --audience users \
  --output out/project

# 3. Compute exact cadence grid OR analyze real speech phrase pauses & transient hits (zero music)
python scripts/video_director.py beat-grid \
  --bpm 128 --duration 15 --fps 30 --beats-per-scene 4 \
  --output out/beat_grid.json
python scripts/video_director.py audio-beats \
  --input assets/vo_raw.wav --mode cadence --fps 30 \
  --output out/speech_cadence.json

# 4. Run Anti-PPT, Zero-Music, Arabic RTL & beat-alignment lint on beat_sheet.json before coding scenes
python scripts/video_director.py storyboard-lint \
  --input out/project/beat_sheet.json \
  --beats out/audio_beats.json \
  --output out/lint_report.json

# 5. Prepare a single-take phonetic/Tashkeel voiceover pack & master audio (-16 LUFS, zero music)
python scripts/video_director.py voice-prep \
  --beat-sheet out/project/beat_sheet.json \
  --pronunciation-map skills/video-director/templates/pronunciation-map.sample.json \
  --locale bilingual --dialect gulf --duration 15 \
  --output out/voice_pack
python scripts/video_director.py vocal-master \
  --input out/vo_raw.wav \
  --output out/vo_master.wav --report out/vo_report.json

# 6. Align WhisperX / SRT captions into Remotion @remotion/captions JSON
python scripts/video_director.py align-captions \
  --from-whisperx out/raw_whisperx.json \
  --output out/aligned.json \
  --remotion-out public/captions.json

# 7. Validate an A/B CSV batch & emit per-variant --props JSON files (flags confounded tests, music violations & BiDi hazards)
python scripts/video_director.py ab-matrix \
  --csv skills/video-director/templates/ab-variants.sample.csv \
  --props-dir out/props \
  --output out/render_manifest.json

# 8. Extract safe-zone annotated PNG contact sheet & validate final exported MP4
python scripts/video_director.py contact-sheet \
  --input out/final.mp4 \
  --platform universal-9x16 \
  --output out/qa_contact_sheet.png \
  --report out/contact_report.json
# Measure & validate the final exported MP4 (resolution, H.264, yuv420p, AAC 48kHz, LUFS, true peak, black/frozen-frame slop)
python scripts/video_director.py qa-check \
  --input out/final.mp4 \
  --platform reels \
  --output out/qa_report.json
```

---

## Running Tests

```bash
python -m unittest discover -s tests -v
```

Requires Python 3.10+. If `ffmpeg` and `ffprobe` are on `PATH`, the suite also encodes real temporary test MP4s to verify both `PASS` and `FAIL` paths of `qa-check`.

---

## Example Prompts

- *"/video-director Create a 15-second bilingual Arabic/English Instagram Reel commercial for our SaaS launch at 128 BPM with 3 A/B hook variants."*
- *"/video-director Turn `raw_founder.mp4` into a 30-second TikTok Reel: remove dead silences, reframe to 9:16, add kinetic captions inside the universal safe zone, and master audio to -16 LUFS."*
- *"/video-director Build a parameterized Remotion ad template and generate a render manifest from `variants.csv` across 9:16 and 4:5 placements."*

---

## Licensing & Attribution

- Original `/video-director` skill, 12 playbooks (`00`–`11`), portable agent definition (`agents/video-director.md`), templates, CLI (`scripts/video_director.py` + helpers), and tests: **MIT License** — see [`LICENSE`](./LICENSE).
- Bundled third-party companion skills (`ffmpeg-skill`, `remotion-best-practices`, `remotion-captions`): full upstream credits and license terms are documented in [`THIRD_PARTY_LICENSES.md`](./THIRD_PARTY_LICENSES.md).
