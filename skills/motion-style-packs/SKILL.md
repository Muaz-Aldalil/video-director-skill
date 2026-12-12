---
name: motion-style-packs
description: >-
  Seven reusable commercial and editorial motion-graphics visual style packs
  extracted from proven Reels and promo formats: editorial-crimson-collage,
  apple-saas-ui-motion, bold-brand-app-promo, arab-heritage-story,
  obsidian-glow-ui, arabic-code-motion, and digage-white-studio. Supports
  Remotion (React), deterministic standalone HTML/JS seek(t), and ArtCraft
  EffectCraft (Engine C) rendering, Arabic (RTL) and English (LTR) typography,
  and strict Zero-Music voiceover + SFX compliance.
---

# `/motion-style-packs` — 7 Reusable Motion-Graphics Style Packs

Load **ONLY 1 style pack** (`styles/<style_id>.md` + `presets/<style_id>.json`) per project so typography, palette tokens, spring/easing curves, and object-carried transitions stay coherent across every scene.

---

## 1. Style Pack Selector (Progressive Disclosure)

| Style ID | Visual Archetype | Engine Fit | Default Canvas / FPS / BPM | Load When Building |
| :--- | :--- | :--- | :--- | :--- |
| **`editorial-crimson-collage`** | Dark Editorial B&W Mixed-Media Collage | `hybrid-plates` | `9:16` · `24fps` · `118 BPM` | Bold manifesto reels, brand-visibility hooks, high-contrast B&W cutouts over crimson/paper/yellow |
| **`apple-saas-ui-motion`** | Clean Light-Studio SaaS & App UI Motion | `pure-code` | `16:9` · `30fps` · `126 BPM` | App walkthroughs, delivery/SaaS product demos, morphing pills, cursor clicks, iOS notifications |
| **`bold-brand-app-promo`** | Vibrant Brand-Flood App Commercial | `pure-code` | `16:9` · `30fps` · `128 BPM` | High-energy consumer promos, coral/brand background flips, circle/ribbon wipes, fanned app screens |
| **`arab-heritage-story`** | Warm Arab Heritage Storytelling | `hybrid-plates` | `9:16` · `30fps` · `96 BPM` | Heritage F&B, artisanal/luxury Arab brands, terracotta film grain, geometric stars, calligraphy emblems |
| **`obsidian-glow-ui`** | Dark Volumetric Glow & 3D Macro UI | `pure-code` | `16:9` · `30fps` · `124 BPM` | AI/developer launches, obsidian aurora glow, 3D macro dropdown zooms, blur-to-sharp streaming type |
| **`arabic-code-motion`** | Clean Alabaster Code-Driven Arabic Motion | `pure-code` | `9:16` · `30fps` · `116 BPM` | Arabic explainers, creator tech reels, alabaster UI cards, live code-to-preview, Arabic-Indic counters |
| **`digage-white-studio`** | Digital Age White-Studio Zero-Slop Swiss RTL | `pure-code` | `9:16` & `16:9` · `30fps` · `122 BPM` | Digital Age & clean editorial Arabic promos: pure white studio + Cyan/Magenta air washes, true symmetric center (`CX=540/960`), zero pill badges/card slop, optical text centering, Sudanese `Charon` VO + non-musical SFX |

> **CLI Integration:** List presets via `python scripts/video_director.py styles`, inspect one via `python scripts/video_director.py styles --id <style_id>`, and scaffold a pre-styled brief + beat sheet via `python scripts/video_director.py brief-init --style <style_id> ...`.

---

## 2. Tri-Engine Implementation Contract

Every style pack maps cleanly to **all three** programmatic engines (Remotion & HTML `seek(t)` code starters live inside each `styles/<style_id>.md`; EffectCraft MCP/CLI mapping lives in Engine C below):

### Engine A — Remotion (React + TypeScript)
1. Import color, font, and spring tokens directly from `presets/<style_id>.json` into a single `theme.ts`.
2. Drive 100% of motion from `useCurrentFrame()`, `useVideoConfig()`, `spring()`, and clamped `interpolate()`.
3. Wrap scenes in the 5-layer depth stack (`references/03-motion-graphics-craft.md` in `video-director`) and deterministic `CameraRig.tsx` (`references/07-shot-recipe-catalog.md`).
4. Never use CSS transitions, `requestAnimationFrame()`, or `Math.random()`.

### Engine B — Standalone HTML/JS `seek(t)` Engine
1. Start from [`engines/html-seek-starter.html`](engines/html-seek-starter.html).
2. Drive **100% of DOM/CSS/SVG transforms, opacities, counters, and clip-paths** inside `window.seek(t)` using deterministic `seg(t, startSec, endSec)` + pure easing math (`easeOutCubic`, `easeOutBack`, `easeInCubic`).
3. **Why pure `seg(t)` is default:** Zero library overhead, zero wall-clock timer drift, and instant frame-exact scrubbing.
4. **Optional GSAP Paused-Scrubber Rule:** If you ever use GSAP inside Engine B, you MUST construct a single master timeline with `gsap.timeline({ paused: true })` and advance it **strictly** via `masterTl.time(t)` inside `window.seek(t)` — never unpaused auto-play, never `setTimeout`, and never CSS `@keyframes` or `transition`.
5. **Headless Capture → MP4 (`yuv420p`):**
   - Open `index.html?render=1` in headless Chromium/Playwright at exact `width × height`.
   - Step `t = frame / fps` for `frame = 0 .. Math.round(durationSec * fps) - 1`, call `await page.evaluate(t => window.seek(t), t)`, screenshot PNG frames, and mux with mastered audio (`-16 LUFS`) via FFmpeg (`-c:v libx264 -pix_fmt yuv420p -colorspace bt709 -c:a aac -ar 48000`).

### Engine C — ArtCraft Suite (EffectCraft MCP/CLI + Companion Apps)
Use when you want an editable After Effects-class project (`.ecproj`) with native H.264 `yuv420p` `bt709` export (`effectcraft-cli`), real 3D layer rigs, GPU/float Glow & Gaussian Blur, or visual NLE assembly:
1. **Comp & Layers (`effectcraft` MCP):** Create composition with `command_run comp.new`, then build layers via `layer.newSolid`, `layer.newShape`, `layer.newText`, `layer.newNull`, or `edit.pasteSvg` (for custom SVG icons, emblems, Islamic stars, ribbons, and cursors).
2. **Signature Mechanics Mapping:**
   - **Sweeping Arcs / Ribbons:** Add Trim Paths via `layer.addShapeItem {kind: "trim"}` + Round Cap (`contents/group/contents/stroke/cap = 1`).
   - **3D UI Tilt Rigs (`UI-25D-FLOAT`):** Enable `layer.setSwitch {switch: "threeD", value: true}` on a parent Null + child layers, parent with `layer.setParent {compensate: true}`, and animate `transform/rotationY`, `transform/rotationX`, and `vec3` `transform/scale` (`[x, y, 100]`).
   - **Typewriter / Streaming Text:** Use `layer.addTextAnimator {properties: ["opacity"]}` (set `smoothness: 0`, animate range selector `start: 0 -> 100`) or staggered `Gaussian Blur` + `opacity` + `position` keyframes with `interpolation: "easyEaseOut"`.
   - **Ember/Neon Glow Hue Guard:** On saturated orange/amber text (`#FF7A3D`), switch `Glow` (`ec.stylize.glow`) to `colors: 1` (`A & B Colors`), `colorA: "#FF7A3D"`, `colorB: "#D94E28"`, `operation: 0` (`On Top`), `intensity: 0.7` so additive glow does not clip orange into yellow.
   - **Arabic RTL in EffectCraft:** Pass `direction: "rtl"` on `layer.newText`; verify connected ligatures in `render_preview {times: [...]}` contact sheets after every scene.
3. **Font Availability & Fallbacks:** Call `list_fonts` first. If style-pack Google Fonts are not installed locally, map cleanly and report the substitution:
   - `Newsreader` → `Sitka` (`Display`) or `Georgia`
   - `Amiri` / `IBM Plex Sans Arabic` / `Cairo` / `Readex Pro` → `Dubai` (`Medium`/`Bold`) or `Segoe UI`
   - `Inter` / `JetBrains Mono` → installed or `Segoe UI` / `Consolas`
4. **Companion ArtCraft Apps (Zero-Music Compliant Only):**
   - **PhotoCraft (`photocraft-cli` / MCP):** Non-destructive B&W cutouts, masking, and text-free photo plates for `editorial-crimson-collage` and `arab-heritage-story`.
   - **VectorCraft (`vectorcraft-cli` / MCP):** Tracing client PNG logos into clean SVG or building complex layered vector art imported via `edit.pasteSvg`.
   - **FilmCraft (`filmcraft-cli` / MCP):** Multi-clip NLE assembly, color grading, and laying mastered Voiceover + non-musical SFX (`-16 LUFS`) under EffectCraft renders.
   - **SoundCraft (`soundcraft-cli` / MCP):** Optional manual human voiceover recording/cleanup (FFmpeg `vocal-master` remains default for automated runs).
   - **NEVER install or invoke LoopCraft** (music workstation — strictly forbidden by `POLICY_LOCK.md`).
5. **Save, Render & QA:** Call `save_project {path: "<out>.ecproj"}`, render via `effectcraft-cli render --project <file.ecproj> --comp Main --out <file.mp4> --format h264 --quality best --audio off --progress` (then mux mastered VO/SFX via FFmpeg or FilmCraft), and verify with `video_director.py qa-check` + `contact-sheet`. Keep Engine A (Remotion) and Engine B (HTML `seek(t)`) as production fallbacks since ArtCraft apps are alpha.

---

## 3. Non-Negotiable Guardrails (All 7 Styles)

1. **IMMUTABLE ZERO-MUSIC POLICY:** Never generate, attach, mix, or suggest background music, melodies, musical instruments, or songs. Deliver **Human Voiceover + Clean Non-Musical UI/Motion SFX only** (`impact`, `whoosh`, `click`, `pop`, `riser`, `ambience`).
2. **Arabic (RTL) Ligature & BiDi Safety:**
   - **NEVER** split Arabic text character-by-character (`split('')`). Animate by **word stagger**, **line mask**, or **RTL `clip-path` wipe**.
   - Keep `dir="rtl"`, `letter-spacing: 0`, `line-height >= 1.25`, and wrap Latin brands, URLs, and numbers in `<bdi dir="ltr">...</bdi>`.
   - Expressive Arabic word stretching (as in `editorial-crimson-collage` and `arab-heritage-story`) must use **real Arabic Tatweel/Kashida (`ـ`)** or an inline SVG bar bridging connected letters — never CSS `letter-spacing`.
3. **Universal `9:16` Safe Box:** Keep all titles, UI cards, and CTAs inside `x: 60..920`, `y: 250..1440` on `1080×1920` vertical canvases.
4. **No Same-Color Card Borders:** Separate elevated cards using tonal surface contrast, soft directional depth shadows, or whisper-quiet neutral hairlines (`rgba(255,255,255,0.08)` on dark, `rgba(15,23,42,0.08)` on light) — never wrap cards in saturated borders matching their own fill/accent.
5. **Hybrid Plates (`editorial-crimson-collage` & `arab-heritage-story`):** Generate or source **text-free** photographic/cutout plates with generous negative space, then composite crisp vector typography, geometric ornaments, and film grain programmatically on top.
