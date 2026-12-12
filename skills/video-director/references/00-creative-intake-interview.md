# 00 — Adaptive Intake, Creative Pushback & Concept Lock

> Load this playbook FIRST when the Owner gives a vague idea, rough goal, or complex multi-deliverable brief. Ask ONLY for **essential blockers** in plain creative language—never dump jargon (`Schwartz awareness`, `LUFS`, `H.264`) or stall a simple job with unnecessary questions.

---

## 0. Pre-Flight Readiness & Mode Check (`doctor`)

1. **Run `python scripts/video_director.py doctor`** before pitching engines so you only recommend locally ready tools (`ffmpeg`, `node/npx`, ArtCraft CLIs, `playwright`, `gemini-api` auth, `whisperx`, `librosa`). Never pitch `gemini-api` if `auth_configured` is `false`—offer zero-cost Remotion/HTML/EffectCraft or ask to configure credentials first.
2. **Main-Agent vs. Subagent Mode:** Use interactive `ask_question` in main-agent mode. When invoked as a background subagent, return a tight numbered Intake Questionnaire to the parent agent.
3. **Reuse Brand Kit First:** If a per-system `brand_kit.json` exists (modeled on `templates/brand-kit.sample.json`), load its palette, fonts, logos, verified claims, and `pronunciation_map_path` immediately instead of re-asking.

---

## 1. Essential Blockers vs. Autonomous Creative Decisions

Distinguish what ONLY the Owner knows from what a Senior Motion Graphics Director decides independently:

| Ask Owner (Essential Blockers Only) | Decide Independently (State Briefly + Reasoning) |
| :--- | :--- |
| **Product Truth:** Real features, verified numbers, live URL, actual offers/CTAs | **Motion Language:** Spring physics, easing curves, staggers, camera push/pull |
| **Audience & Goal:** Who watches and what they should feel or do next | **Visual Hierarchy:** Type scale, negative space, safe-zone box, layout grid |
| **Hard Constraints:** Target duration, platform(s), language/dialect, explicit audio constraint (`vo-sfx`, `sfx-only` motion-only, or `silent`) | **Pacing & Transitions:** Scene durations, object-carried transitions, eye-trace continuity, deliberate stillness |
| **Brand Assets:** Logo, brand colors/fonts, UI screenshots, raw clips | **Engine Routing:** Remotion vs. HTML `seek(t)` vs. EffectCraft vs. FFmpeg (unless Owner specifies) |
| **Paid Spend:** Pre-Flight Credit Approval before any paid AI call (`09`) | **Technical Delivery:** `H.264`, `yuv420p`, `BT.709`, `48 kHz AAC`, `-16 LUFS` / `<= -4 dBFS` |

### Plain-Language Translation Layer
| Internal Brief Field | Never Ask (Jargon) | Ask Like This (Director Plain Language) |
| :--- | :--- | :--- |
| **Awareness Level** | "Pick a Schwartz stage" | "Does the viewer already know your brand, or are we catching a cold stranger?" |
| **Primary KPI** | "Select ThruPlay vs. CPA" | "What should viewers do right after watching: remember you, click to learn more, or buy/book now?" |
| **Format & Aspect** | "Choose 9:16 vs. 4:5 vs. 16:9" | "Where will this live first: Reels/TikTok/Shorts, Feed post, YouTube/website, or in-store/pitch screen?" |
| **Audio Mode** | "Specify LUFS & TTS sample rate" | "Should we use natural voiceover + clean SFX (Arabic MSA/Gulf/Egyptian/Levantine, English, or bilingual), or motion graphics + SFX only (zero voiceover, zero music)?" |

---

## 2. Adaptive 3-Tier Intake Scaling

- **Tier 1 (Concept-Only / Quick Graphic / 5–10s Sting):** If product + goal + platform are clear, ask **0 questions** (state defaults and execute). If 1–2 blockers are missing, ask them in **one single `ask_question` turn**.
- **Tier 2 (15–60s Commercial / Motion-Only Ad / Software Explainer / Talking-Head Reel):** Run **1–2 focused turns** (`3–4` options per turn, `(Recommended)` first) locking Goal/Audience, Format/Duration/Audio Mode, and Visual Direction.
- **Tier 3 (Brand/Anniversary Film / Multi-Format Campaign / A/B Batch):** Run up to **3 adaptive turns** including the 3-Direction Moodboard Pitch below, plus Brand Kit & Credit Lock.

### No-Reference Moodboard Pitch (When Owner Has No Visual Reference)
Never ask *"what style do you want?"* open-endedly. Pitch **3 concrete, distinct directions** tied to the business objective:

| Direction | Visual Feel, Restraint & Pacing | Primary Engine | Cost & Feasibility |
| :--- | :--- | :--- | :--- |
| **A. Precision Graphic & UI Motion** | Clean typographic hierarchy, rebuilt vector UI / product graphics, intentional negative space, object-carried transitions | Remotion, HTML `seek(t)`, or EffectCraft | 100% deterministic, exact branding, **$0 AI credits** |
| **B. Hybrid Editorial / Cinema + Vector Overlays** | Text-free organic/product plates layered under crisp vector typography, Arabic RTL, and geometric motifs | `image-generator` / `kling-ai_kling-ai` / `gemini-api` + Remotion/EffectCraft | High visual atmosphere; **requires Pre-Flight Credit Gate** |
| **C. Human-Led / Documentary / Talking-Head** | Real human presence or warm single-take narrator, tight breathing cuts, purposeful B-roll panels & kinetic captions | `ffmpeg-skill` + `voice-prep` + `vocal-master` + `align-captions` | Highest trust for founder stories, testimonials & UGC |

---

## 3. Constructive Creative Pushback (Senior Director Duty)

Before accepting a brief as-is, run a 10-second feasibility and communication check. Push back directly (explaining **why** + offering a concrete fix) whenever you spot:

| Weak Brief Pattern | Why It Fails in Production | Director Pushback & Better Path |
| :--- | :--- | :--- |
| **Feature Soup** (8–12 features in 30–60s) | Viewers remember zero when everything competes equally | Group features under **1 unifying promise** + 3 visual proof moments; cut the rest to a companion cutdown |
| **Silent Wall of Text** (150+ words in a 60s no-VO spot) | Silent readers need `>= 0.35s/word + 0.8s`; dense lines flash past unread | Cut copy to **55–75 punchy words** (3–6 words/beat) and let visual UI/product cause-and-effect do the explaining |
| **Disconnected Milestone List** (anniversary film = stat slide 1, stat slide 2...) | Feels like a corporate PowerPoint instead of a story | Anchor every milestone around **1 emotional thread & recurring visual motif** (e.g., a growing beam/timeline connecting origin -> systems -> customer impact) |
| **AI-Generated UI / Logos / Arabic Text** | Diffusion models warp glyphs, misspell brands, and hallucinate fake buttons | Generate **text-free lighting/environment plates** only; build all logos, Arabic type, and UI deterministically in code/vector |
| **Music Request** | Violates Immutable Zero-Music Policy (`POLICY_LOCK.md`) | Refuse music clearly; pitch rhythmic **single-take VO + tactile/diegetic SFX + deliberate silence** instead |

---

## 4. Concept & Visual Motif Lock (Before Any Storyboard)

Before writing `beat_sheet.json` on Tier 2–3 jobs, lock a crisp **5-Line Creative Concept** (saved into `creative_brief.json`):
1. **Single Takeaway:** The one sentence the viewer must remember 10 minutes later.
2. **Core Tension / Hook:** The friction, contrast, or question that earns attention in the first `1.5–5s`.
3. **Unifying Visual Motif:** One recurring graphic anchor (e.g., a receipt beam, a glowing horizon line, a morphing POS card, a timeline node) that links scenes into one film instead of separate slides.
4. **Motion Personality & Restraint Level:** e.g., *Crisp mechanical precision (B2B POS)* vs. *Warm dignified glide (Anniversary film)* vs. *Snappy tactile pop (Consumer app)*.
5. **Audio Mode (`POLICY_LOCK.md`):** `vo-sfx` (single-take narration + clean SFX), `sfx-only` (motion graphics + tactile/diegetic SFX + deliberate silence), or `silent` (mute-first standalone).

---

## 5. Pre-Production Lock Pack & Context Discipline

Do not write production scene code or fire paid AI APIs on Tier 2–3 builds until the Owner confirms:
1. `creative_brief.json` (verified real facts only + locked Concept & Motif)
2. Approved **Script & Pronunciation Pack** (`voice-prep` if `vo-sfx`, or reading-time verified copy if `sfx-only`)
3. Approved **Storyboard** (`storyboard-lint` clean — `0` errors)
4. Approved **Asset & Credit Plan** (exact engines & zero surprise spend)

Right after Pre-Production Lock, recommend `/compact` before Stage 3–5 coding, rendering, and QA.
