# 00 — Adaptive Deep Agency Interview (Vague Idea → Sharp Vision)

> Load this playbook FIRST whenever the Owner gives a **vague idea, rough vibe, single sentence, or zero visual reference**. Never dump marketing jargon (`Schwartz awareness`, `LUFS`, `H.264`) or hand over a dry form — translate strategy into plain creative choices via `ask_question` and pitch concrete visual treatments until **zero ambiguity remains**.

---

## 0. Pre-Flight Engine Check & Mode Rule (`doctor`)

Before pitching engines in Round 1:
1. **Run `python scripts/video_director.py doctor`** to verify locally available tools (`ffmpeg`, `ffprobe`, `node/npx`, `gemini-api` auth status, `whisperx`, `librosa`). Never pitch `gemini-api` media/TTS as ready if `gemini_api_auth.auth_configured` is `false` — offer zero-cost Remotion/FFmpeg or ask to configure credentials first.
2. **Main-Agent vs. Subagent Mode:** Use interactive `ask_question` when running as the main agent. When invoked as a background **subagent**, return a concise numbered Intake Questionnaire to the parent agent instead of trying to block on UI prompts.

---

## 1. The Plain-Language Translation Layer

Internally lock every strategic field in `creative_brief.json`, but **ask the Owner in plain creative terms**:

| Internal Brief Field | Never Ask Like This (Jargon) | Ask Like This (Director Plain Language) |
| :--- | :--- | :--- |
| **Awareness Level** | "Pick a Schwartz awareness stage" | "Does the viewer already know your brand, or are we catching a stranger mid-scroll?" |
| **Primary KPI** | "Select ThruPlay vs CPA" | "What should this piece make someone do right after watching: stop & remember you, click to learn more, or buy today?" |
| **Format & Aspect** | "Choose 9:16 vs 4:5 vs 16:9" | "Where will this live first: TikTok/Reels/Shorts, Instagram/Facebook Feed, YouTube widescreen, or a hero image/thumbnail?" |
| **Voice & Accent** | "Specify TTS sample rate & LUFS" | "Want a natural Arabic (Gulf / Egyptian / Levantine / Modern Standard), English, or bilingual voiceover—or kinetic text with music only?" |
| **Production Engine** | "Choose Remotion vs Kling vs Veo" | "Which look fits best: crisp motion-graphics UI & typography, cinematic AI visuals with clean text on top, or real talking-head cuts?" |

---

## 2. Adaptive Multi-Turn Interview Protocol (`ask_question`)

Keep each round tight (`3–4` focused multiple-choice questions via `ask_question`, always putting `(Recommended)` first and leaving `Other` open for custom input). Continue adaptive follow-ups until **every core decision is locked**:

### Round 1 — Core Intent, Audience, Format & Language
- **Deliverable:** Video commercial, Short/Reel, standalone Ad Image / Poster / Thumbnail, or full bundle (video + cover thumbnail + static variants).
- **Audience & Goal:** Who is watching and the single desired action (zero fabricated offers/stats!).
- **Locale & Dialect:** English (LTR), Arabic (RTL — lock **MSA / Gulf / Egyptian / Levantine**), or Bilingual (`ar` + `en` separate or dual-caption).
- **Available Assets:** Website URL (inspect live copy via `search_web` / `browser`), screenshots, raw clips, logo/fonts, or *"Starting from scratch (generate everything)"*.

### Round 2 — No-Reference Moodboard Pitch (3 Concrete Directions)
Whenever the Owner has **no reference video/image**, NEVER ask *"what style do you want?"* open-endedly. Pitch **3 tailored creative treatments** in a compact comparison table:

| Direction | Visual Feel & Pacing | Primary Engine | Speed / Cost Profile |
| :--- | :--- | :--- | :--- |
| **A. Kinetic Brand & UI Motion** | Bold typography, 2.5D tilted UI cards, beat-locked shapes, zero cheesy AI faces | Remotion + `sound-effects` | Fast, 100% deterministic, **$0 AI media credits** |
| **B. Hybrid AI Cinema + Studio Typography** | Photorealistic AI keyframes animated cleanly, razor-sharp Remotion/HTML text & Arabic RTL overlaid | `image-generator` / `kling-ai_kling-ai` / `gemini-api` + Remotion | High visual impact, **requires pre-flight credit approval** |
| **C. Creator / Talking-Head / Editorial** | Real human cadence (or single-take natural VO), tight jump-cuts, B-roll panels & kinetic captions | `ffmpeg-skill` + `voice-prep` + `vocal-master` + `align-captions` | Highest trust & retention on Reels/TikTok |

### Round 3 (Adaptive Follow-Up) — Script Hooks, Voice & Credit Lock
- Present **2–3 hook angle variants** (`0.0–3.0s`) and ask the Owner to pick or tweak the exact hook, voice style (Single-Take AI TTS, Real Human Recording cleanup, or Studio/ElevenLabs script export), and music mood.
- If paid AI generation (`kling-ai_kling-ai`, `invideo_invideo`, `gemini-api`) is needed, present the **Pre-Flight Credit Approval Card** (`09-generative-video-and-images.md`) before running any paid tool.

---

## 3. Pre-Production Lock Pack (Before Any Code or Paid Render)

Do not write scene code or fire generative media APIs until the Owner signs off on:
1. `creative_brief.json` (real verified facts only — zero invented stats/discounts)
2. Approved **Script & Pronunciation Pack** (`voice-prep` run when VO exists)
3. Approved **Beat-Locked Storyboard** (`storyboard-lint` clean — `0` errors)
4. Approved **Asset & Credit Plan** (exact engines & zero surprise credit spend)

---

## 4. Reusable System Brand Kit (`templates/brand-kit.sample.json`)

When promoting your own systems/products repeatedly across posts, posters, Reels, and pitch decks:
1. Check for an existing per-system `brand_kit.json` first (modeled on `templates/brand-kit.sample.json`) so colors, AR/EN logos, fonts, `pronunciation_map`, verified product claims, and audience presets (`users`, `initiatives`, `companies`) load instantly — skipping repeated intake turns.
2. Generate matched multi-format campaign bundles from that single kit (`hero_reel_9x16` + `reels_cover_9x16_1x1_safe` + `feed_poster_4x5` + `linkedin_square_1x1` + `company_pitch_16x9`).

---

## 5. Token-Budget & 2-Stage Checkpoint Discipline

- **Progressive Playbook Loading:** Read only the `1–2` playbooks needed for the active stage; never bulk-load all 12 reference files.
- **File Outputs Over Chat Dumps:** Always write CLI artifacts (`--output`) to disk and inspect only compact summaries; never paste full WhisperX JSON or FFmpeg stderr logs into chat.
- **One Contact Sheet, Not 12 Screenshots:** Inspect a single tiled `contact-sheet` PNG via `read_file` rather than inspecting individual frame PNGs.
- **2-Stage Checkpoint (`/compact`):** Right after **Pre-Production Lock** (brief + script + linted `beat_sheet.json`), recommend or run a clean context checkpoint (`/compact`) before Stage 3–5 Remotion coding, rendering, and QA.
