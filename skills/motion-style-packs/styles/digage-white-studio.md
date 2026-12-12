# Style Pack: `digage-white-studio`

> **Archetype:** Clean White-Studio Editorial & Product UI Motion (`pure-code`, Zero AI-Slop) · **Default:** `9:16` (`1080×1920`) & `16:9` (`1920×1080`) · `30 fps` · `122 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/digage-white-studio.json`  
> **Reference Implementation:** `04-one-year-progress-showcase/project/build_ar_white_9x16.py`, `build_ar_white_16x9.py`, `ec_helpers.py`, `prep_assets_light.py`

---

## 1. Visual DNA & Anti-Slop Design Grammar

- **Studio Surface:** Luminous porcelain-white plate (`#FAFBFC` → `#FFFFFF` center, subtle cool-pearl edges) with whisper-soft Digital Age Cyan (`#00BCD4`) and Magenta (`#E91E63`) ambient washes + fine organic micro-grain (eliminates gradient banding and keeps `freezedetect` clean).
- **Typography & Contrast:** Deep slate ink `#0B1220` (`18.5:1` contrast), secondary slate `#334155`, muted slate `#64748B`, crisp Cyan `#0097B2` / `#00BCD4` and Magenta `#E91E63` accents, and Swiss hairlines (`#CBD5E1` / `#E2E8F0`).
  - **Arabic:** `Dubai` (`Bold`, `Medium`, `Regular`), `direction: "rtl"`, `tracking: 0`, `ligatures: true`, word-level animation only (`basedOn: 2`).
  - **Latin URLs / Phone / Tech Indices:** Isolated `direction: "ltr"` layers in `Inter` (`SemiBold`/`Bold`) and `JetBrains Mono` (`Regular`).
- **Strict Anti-Slop Rules (Non-Negotiable):**
  1. **Zero Pill Badges:** Never wrap dates, kickers, pipeline steps (`الفكرة — المشروع — سير العمل`), passive row statuses (`• نشط`, `• متزامن`), or CTA footers in rounded pill boxes.
  2. **Zero Generic Boxed Feature Cards:** Replace rounded dark/grey boxes with **Swiss architectural hairline grids**, **open hairline-divided columns**, and **borderless floating icon + text constellations**.
  3. **Purposeful Elevation Only:** Reserve elevated pure-white surfaces (`#FFFFFF` + soft diffused drop shadow `blur: 40–56`, `opacity: 10–16%`) strictly for realistic functional objects: at most **1 interactive app window** (divider-separated rows, never nested cards), **1 minimalist white/silver laptop + floating search pill**, and **sharp-cornered paper sheets** (`#FFFDF9`) for "Before" paperwork beats.

---

## 2. True Centering & Optical Text Calibration (EffectCraft Engine C)

1. **True Geometric Centering:**
   - Lock **`CX = 540.0`** on `9:16` (`1080×1920`) and **`CX = 960.0`** on `16:9` (`1920×1080`) so left and right margins are completely symmetric on every viewer. Do not shift the full `9:16` layout left to `490.0`.
2. **Empirically Probed Vertical Ink Centering (`add_centered_text`):**
   - EffectCraft anchors `layer.newText` at the **top** of `box: [x, y, w, h]`, NOT vertically centered inside `h`.
   - Use the measured optical midpoint ratios so text inside buttons, rows, and search pills sits dead-center (`±0.5px`):
     ```python
     # Dubai optical core = +0.390 * size | Inter / JetBrains Mono = +0.438 * size
     first_line_mid = size * (0.390 if font == "Dubai" else 0.438)
     total_mid_offset = first_line_mid + (n_lines - 1) * eff_leading * 0.5
     box_y = round(cy - total_mid_offset, 1)
     box_h = max(int(n_lines * eff_leading + size * 1.4), 72)
     box_x = round(cx - w / 2.0, 1)
     ```
3. **3D Rig & Z-Separation Rules:**
   - Always parent children to `new_rig(...)` **before** animating parent Rig `scale` / `rotationY` / `rotationX`.
   - Separate Z planes on tilted 3D windows (`shadow: +12`, `window: +8`, `interactive button: +2`, `text & icons: 0`, `cursor: -6`) to eliminate coplanar Z-fighting.
   - Use light-mode SVGs (`assets/svg_light/`: crisp `#0B1220`/`#00A8C2`/`#E91E63` strokes, light pastel tints, dark `#0B1220` macOS cursor with `#FFFFFF` outline) and keep the Digital Age emblem clean with zero white washout glow.

---

## 3. Signature Voice-First Sudanese Narration & Zero-Music Audio Pipeline

1. **Script & Vocalization:** Write a single continuous script (~70–75 Arabic words per ~40–43s spot) with **full Tashkeel (`>= 75%`)** and phonetic brand spelling (`دِيجِتَالْ أَيْجْ`, `دِيجْ إِيجْ سُولُوشِنْز دُوتْ كُومْ`). Validate via `video_director.py voice-prep` (`0 warnings`).
2. **Gemini API Single-Take TTS:**
   - Model: `gemini-3.8-flash-tts` · Voice: `Charon` · Locale: `ar-XA`
   - Style Prompt:
     > `Warm, confident, authentic Sudanese Arabic tech commercial narrator (لهجة سودانية احترافية مهذبة وقريبة من الناس), natural Khartoum educated business tone, clear energetic flow with brief natural pauses between sentences, studio close-mic warmth, never exaggerated or comedic`
3. **Voice-First Timing Lock:** Transcribe the raw take via `gemini-3.5-transcribe` (`--format srt`), ear-audit the WAV directly, then lock every scene window and SFX hit to the exact spoken SRT beats.
4. **Strict Zero-Music Mix & QA:**
   - **NO** background music, melodies, instruments, or LoopCraft — ever.
   - Process raw VO via `video_director.py vocal-master`, mix with clean procedural non-musical SFX (`riser`, `whoosh`, `click`, `pop`, `typing`, `impact`) to **`-16.0 LUFS` / true peak `<= -4.0 dBFS`** (apply `alimiter=limit=0.58:attack=2:release=35:level=disabled` before AAC encoding if AAC bounces peaks).
   - Render via `effectcraft-cli.exe render --format h264 --quality best --audio off --progress` (CPU compositor, sequentially for `9:16` and `16:9`), mux with `-c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart`, and verify **13/13 `PASS`** via `qa-check` + visual inspection of both `render_preview` and `contact-sheet`.
