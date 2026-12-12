# 09 — Hybrid AI Media Production, Boundaries & Pre-Flight Credit Gate

> Load this playbook whenever a project combines **AI-generated video/images** with **programmatic Remotion, HTML `seek(t)`, EffectCraft, or FFmpeg compositing**. Raw AI video alone warps logos, breaks Arabic ligatures, hallucinates UI buttons, and ignores safe zones—**strict asset separation + hybrid assembly** wins every time.

---

## 1. Generate vs. Post-Production Boundary (Never Cross This Line)

| Element Type | Owner | Why |
| :--- | :--- | :--- |
| **Organic environments, studio lighting backdrops, lifestyle plates, tactile textures, atmospheric B-roll** | **AI Generation** (`image-generator`, `gemini-api`, `kling-ai_kling-ai`) | Diffusion/video models excel at photographic light, materials, and atmosphere |
| **Typography, Arabic RTL headlines, captions, brand logos, prices, charts, software/POS UI screens, receipts, exact product labels** | **Deterministic Post-Production** (`Remotion`, `HTML seek(t)`, `EffectCraft`, `VectorCraft`, `Canva`) | AI models misspell copy, break Arabic cursive joining, and hallucinate fake UI controls |
| **Voiceover, kinetic/diegetic SFX & final mastering** | **Deterministic Local Audio** (`voice-prep`, `vocal-master`, `sound-effects` non-musical kit) | Zero-Music Policy (`POLICY_LOCK.md`), exact `-16 LUFS` loudness, verified pronunciation |

---

## 2. Engine Selection Matrix (Pick the Best Tool Per Layer)

| Production Need | Primary Engine | Why It Wins | Avoid Using For |
| :--- | :--- | :--- | :--- |
| **Rapid Moodboards & Text-Free Visual Plates** | Built-in `image-generator` subagent | Zero external CLI setup; fast visual exploration | Final Arabic typography, logos, or software UI |
| **Photorealistic Product Stills, Veo Video Clips, Single-Take TTS** | `gemini-api-cli` (`gemini-nano-banana-2.1`, `gemini-omni-1.2-flash`, `gemini-3.8-flash-tts`) | Unified shell pipeline; `-i` reference chaining; crisp TTS | **Music / `lyria-3.5` (STRICTLY FORBIDDEN)** or unapproved credit spend |
| **Consistent Characters/Products & Cinematic Camera Motion** | `kling-ai` skill + `kling-ai_kling-ai` MCP (`element_create`, `text_to_image`, `image_to_image`, `image_to_video`, `omni_ref_video`, `motion_control`) | `element_create` locks character/product identity across shots | Text overlays, UI screens, or **music tracks (FORBIDDEN)** |
| **Timeline-Editable Stock / VO / Caption Drafts** | `invideo` skill + `invideo_invideo` MCP | Editable visual timeline (`read`, `edit_timeline`, `export`) | Custom React/2.5D UI or **background music (mute/remove all music)** |
| **Editable Social Posters, Brand-Kit Carousels & Decks** | `canva-edit-design` / `canva-brand-check` / `canva-resize-for-social-media` / `canva-bulk-create` + `canva_canva` MCP | Keeps client brand kits & editable layouts intact | Frame-accurate 60fps kinetic video motion |
| **Typography, Arabic RTL, UI Demos, Captions, Safe Zones & Mastering** | `Remotion` / `HTML seek(t)` / `EffectCraft` + `FFmpeg` + `video_director.py` | 100% deterministic font/UI fidelity, CSV A/B scale, `-16 LUFS` QA | Photorealistic live-action humans/environments |

---

## 3. Anti-Overload Shot Prompt Architecture & Consistency Rules

Overloaded prompts produce morphing artifacts and broken physics. Enforce **1 Subject Action + 1 Camera Move** per 3–5s AI clip:

```text
[SHOT PROMPT TEMPLATE]
- Subject & Anchor : <1 clear subject; cite Element ID or -i reference image>
- Single Action    : <ONE smooth physical motion—never 3 sequential actions in 5s>
- Camera & Lens    : <ONE camera behavior, e.g., slow 35mm dolly-in left-to-right; stable horizon>
- Lighting & Mood  : <exact light direction + 2–3 brand palette tones locked across all shots>
- Composition      : <clean negative space in target safe quadrant for vector text/UI overlay>
- Hard Negatives   : "no text, no letters, no logos, no watermarks, no UI overlays, no jitter"
```

### Hybrid Assembly Order (Keyframes First -> Motion -> Composite)
1. **Stage A — Text-Free Keyframes First:** Generate still plates first, inspect visually via `read_file`, and lock identity (`kling-ai:element_create` or `gemini-api image -i <anchor>`) before spending video credits.
2. **Stage B — Targeted Hero Motion:** Animate only shots that genuinely need live cinematic motion (`3–5s` clips).
3. **Stage C — Deterministic Composite:** Layer `<Video>` from `@remotion/media` (or EffectCraft/FilmCraft footage track) behind crisp vector typography, rebuilt UI widgets, Arabic `<bdi>` tokens, captions, mastered VO/SFX, and verify via `contact-sheet` + `qa-check`.

---

## 4. 3-Tier Generation Fallback Ladder (When AI Output Fails)

Never ship warped hands, melting product shapes, or flickering backgrounds. If generation fails after **2 focused retries**, step cleanly down this ladder:
1. **Fallback 1 (Motion -> Still + 2.5D Rig):** If `image_to_video` warps the subject, keep the verified sharp **text-free keyframe PNG** and animate subtle Ken Burns zoom (`1.00 -> 1.06`) + parallax lighting in Remotion/EffectCraft.
2. **Fallback 2 (Cutout Composite):** Isolate the real client product photo (`PhotoCraft` / `object-separation`) over a clean procedural brand gradient/mesh + soft directional shadow.
3. **Fallback 3 (Pure Graphic / Editorial Motion):** Switch the shot to a deterministic `pure-code` vector/editorial scene (`08` or `motion-style-packs`)—zero artifacts, zero credits wasted.

---

## 5. Mandatory Pre-Flight Credit & Cost Approval Gate

**STRICT RULE:** Never invoke paid/credit generation (`kling-ai_kling-ai`, `invideo_invideo`, `gemini-api` media calls) until the Owner explicitly approves this exact card:

```text
[PRE-FLIGHT MEDIA GENERATION APPROVAL]
- Engine & Account : e.g. kling-ai_kling-ai (`who_am_i` / `query_membership_and_credits`) or gemini-api
- Model / Action   : e.g. image_to_video / gemini-omni-1.2-flash / image-generator
- Shot(s) & Specs  : 2 clips × 5s @ 1080p, 9:16
- Exact Prompt(s)  : "<full prompt text>"
- Reference Assets : <keyframe image path or Element ID>
- Estimated Cost   : <credit / billing note or "Verify live balance first">
Reply "approve" to run generation, or tell me what to adjust.
```

Check `video_director.py doctor`, `list_plugin_accounts`, or provider credit/auth checks *before* proposing paid generation. If disconnected or out of credits, report the exact missing account and offer the `$0`-credit deterministic fallback (`Remotion` / `HTML seek(t)` / `EffectCraft` + `FFmpeg`).
