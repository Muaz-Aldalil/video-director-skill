# 09 — Full Hybrid Media Production Router & Pre-Flight Credit Gate

> Load this playbook whenever a project combines **AI-generated video/images**, **stock/timeline editing**, or **programmatic Remotion/FFmpeg compositing**. Raw AI video alone breaks text, mangles Arabic ligatures, and ignores platform safe zones — **Hybrid Assembly** wins every time.

---

## 1. Engine Selection Matrix (Pick the Best Tool Per Layer)

| Production Need | Primary Engine | Why It Wins | Avoid Using For |
| :--- | :--- | :--- | :--- |
| **Rapid Moodboards & Text-Free Visual Plates** | Built-in `image-generator` subagent | Zero external CLI/API setup friction; fast visual exploration | Final Arabic typography or dense UI screenshots |
| **Photorealistic Product Stills, Veo Video Clips, Music, Multi-Speaker TTS** | `gemini-api-cli` (`gemini-nano-banana-2.1`, `gemini-omni-1.2-flash`, `lyria-3.5`, `gemini-3.8-flash-tts`) | Unified shell pipeline; `-i` image-to-image reference chaining; crisp TTS | Unchecked credit spend without user OK |
| **Consistent Characters/Products & Cinematic Camera Motion** | `kling-ai` skill + `kling-ai_kling-ai` MCP (`element_create`, `text_to_image`, `image_to_image`, `image_to_video`, `omni_ref_video`, `motion_control`) | `element_create` locks character/product identity across shots; precise motion control | Text overlays inside generated pixels |
| **Timeline-Editable Stock / VO / Caption Drafts** | `invideo` skill + `invideo_invideo` MCP | Person can open and adjust the visual timeline directly (`read`, `edit_timeline`, `export`) | Pixel-level custom React/2.5D UI animations |
| **Editable Social Posters, Brand-Kit Carousels & Decks** | `canva-edit-design` / `canva-brand-check` / `canva-resize-for-social-media` / `canva-bulk-create` + `canva_canva` MCP (`create-design-from-brand-template`, `edit-design`, `export-design`) | Keeps brand kits & editable client templates intact | Frame-accurate 60fps kinetic video motion |
| **Typography, Arabic RTL, UI Demos, Captions, Safe Zones & Mastering** | `Remotion` + `FFmpeg` + `video_director.py` | 100% deterministic font rendering, unbroken Arabic ligatures, CSV A/B scale, `-16 LUFS` QA | Photorealistic live-action humans/environments |

---

## 2. The Hybrid Assembly Golden Rule (Text-Free Plates → Motion → Programmatic Composite)

Never ask an AI video/image generator to render final marketing headlines, prices, URLs, or Arabic text directly inside the video frames:

1. **Stage A — Keyframes First (Cheap & Controllable):**
   - Generate clean, **text-free** hero frames/plates first (explicitly prompt: *"clean negative space for typography, no text, no watermark, no logos"*).
   - Verify lighting, brand palette, and character/product consistency (`element_create` in Kling or `-i` reference chaining in `gemini-api image`) **before** generating any video clips.
2. **Stage B — Targeted Hero Motion:**
   - Animate only the hero keyframes that genuinely need cinematic motion (`kling-ai_kling-ai` `image_to_video` / `gemini-api video`). Keep shots 3–5 seconds per beat segment.
3. **Stage C — Programmatic Composite & Mastering (Remotion + FFmpeg):**
   - Layer `<Video>` from `@remotion/media` behind crisp Remotion typography (`Cairo`/`IBM Plex Sans Arabic`/`Inter`), `<bdi dir="ltr">` BiDi tokens, 2.5D UI cards, kinetic word captions (`align-captions`), single-take human VO (`voice-prep` + `vocal-master`), CC0 SFX (`sound-effects`), and `-16 LUFS` mastering.
   - Verify with `contact-sheet` (safe-zone boxes burned on top) + `qa-check`.

---

## 3. Mandatory Pre-Flight Credit & Cost Approval Gate

**STRICT RULE:** Never invoke paid or credit-consuming generation (`kling-ai_kling-ai`, `invideo_invideo`, `gemini-api` media calls) until the Owner explicitly approves this exact Pre-Flight Card:

```text
[PRE-FLIGHT MEDIA GENERATION APPROVAL]
- Engine & Account : e.g. kling-ai_kling-ai (check `who_am_i` / `query_membership_and_credits`) or gemini-api
- Model / Action   : e.g. image_to_video / gemini-omni-1.2-flash / image-generator
- Shot(s) & Specs  : 2 clips × 5s @ 1080p, 9:16
- Exact Prompt(s)  : "<full prompt text>"
- Reference Assets : <keyframe image path or Element ID>
- Estimated Cost   : <credit / billing note or "Verify live balance first">
Reply "approve" to run generation, or tell me what to adjust.
```

- Always check `list_plugin_accounts`, `video_director.py doctor`, or `kling-ai_kling-ai:query_membership_and_credits` / `invideo_invideo:current_user` when using those tools so auth & quota issues surface *before* the pipeline starts.
- If a credit balance is insufficient or auth is disconnected, report the exact missing account/provider and offer the zero-credit fallback (`Remotion` + `explainer-*` + local `FFmpeg` + CC0 assets).
