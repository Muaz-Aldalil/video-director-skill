# 08 — Editorial Explainer Grammars, Art Styles & Storyboard Anti-PPT Gate

> Load this playbook for **editorial explainers, educational reels, finance/data storytelling, or art-styled launch films**, and ALWAYS run the **Storyboard-First Anti-PPT Gate** before coding scenes.

---

## 1. The 6 Editorial Art-Direction Grammars (Design Philosophies)

> **Grammars vs. Style Packs:** Use this table to choose a timeless **art-direction philosophy** for custom editorial explainers. If you want an executable token JSON + code starter (`brief-init --style <id>`), pick 1 preset from `skills/motion-style-packs/SKILL.md` instead of mixing both.

Choose **ONE dominant visual grammar** per project so typography, geometry, texture, and motion physics stay coherent across all scenes:

| Grammar ID | Best For | Visual & Color Tokens | Typography & Motion Signature | Arabic (RTL) Adaptation |
| :--- | :--- | :--- | :--- | :--- |
| **`kurzgesagt-flat`** | Science, SaaS concepts, bold storytelling | Deep space navy `#0D1224` + saturated vector accents (`#FF5A5F`, `#00D2FF`, `#FFD166`), zero harsh shadows, crisp `3px` vector outlines | Rounded geometric display + `elasticPop` (`damping: 10, stiffness: 220`), concentric ring pulses, celestial orbit arcs | `Cairo` / `Readex Pro` Bold, zero outline clipping, word-level bounce |
| **`3b1b-math`** | Technical explainers, algorithms, AI/dev tools | Slate chalkboard `#11161D` + crisp chalk white `#F4F6F8` + cyan `#58C4DD` & gold `#F4D03F`, faint `1px` coordinate grid | Monospace labels (`JetBrains Mono`) + progressive SVG `strokeDashoffset` path drawing (`editorialGlide`) | Keep formulas/code/axes inside `<bdi dir="ltr">`, Arabic labels in `IBM Plex Sans Arabic` |
| **`vox-editorial`** | Journalism, case studies, cultural/founder stories | Warm paper `#F5F0E6` + newsprint ink `#1A1A1A` + highlighter yellow `#FFE600` or vermilion `#E63946` + SVG paper-grain | Editorial serif/sans contrast + yellow marker `scaleX` highlight sweep + tactile cutout paper shadows | Sweep highlighter `scaleX` with `transformOrigin: "right center"` in RTL |
| **`keynote-minimal`** | Apple-style flagship launches, luxury SaaS | Obsidian `#09090B` or warm alabaster `#FAFAFA`, single pure accent, 45%+ breathing space | Tightly tracked headlines (EN only; `letterSpacing: 0` in AR!) + ultra-smooth `editorialGlide` zoom-throughs | `Alexandria` / `IBM Plex Sans Arabic`, generous `lineHeight >= 1.3` |
| **`finance-chart`** | Fintech, ROI proof, market trend breakdowns | Dark terminal `#0B1118` + emerald `#10B981` / coral `#F43F5E` + subtle hairline grid (`rgba(255,255,255,0.06)`) | Tabular numerals (`tabular-nums`) + animated SVG bezier path + floating callout pin on peak | Wrap all currency/percentages/dates in `<bdi dir="ltr">` |
| **`tactile-art-print`** | Brand manifesto, creative studio, art-forward reels | **Pick 1 sub-style:** (a) **Swiss Bauhaus** (cream `#F4EFE6`, cobalt `#1D4ED8`, crimson `#DC2626`, geometric blocks); (b) **Retro Pixel Parallax** (`imageRendering: "pixelated"`, 3-layer scroll speed `0.2x/0.5x/1.0x`); (c) **Risograph Grain** (duotone halftone + `4%` SVG noise filter) | Stepped or spring-snapped geometric blocks (`snappyUI`), strict 3-color limit + ink/paper | Ensure Arabic glyphs never sit inside narrow diagonal/clipped shapes that slice dots (`نقاط`) |

---

## 2. Tactile Film Grain & SVG Texture Snippet (Zero External Assets)

Include subtle SVG fractal noise on Layer 5 (`2–4%` opacity) so flat digital renders look crafted without downloading textures:

```tsx
export const PaperGrainOverlay: React.FC<{ opacity?: number }> = ({ opacity = 0.035 }) => (
  <svg
    width="100%"
    height="100%"
    style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity, mixBlendMode: "overlay" }}
  >
    <filter id="vd-film-grain">
      <feTurbulence type="fractalNoise" baseFrequency="0.82" numOctaves="3" stitchTiles="stitch" />
    </filter>
    <rect width="100%" height="100%" filter="url(#vd-film-grain)" />
  </svg>
);
```

---

## 3. Mandatory Storyboard-First Anti-PPT Gate (Before Coding Scenes)

AI agents fail when they jump straight from a prompt into React/HTML code — the output turns into a 5-slide PowerPoint deck with linear crossfades. Enforce this deterministic gate before writing scene components:

1. **Extract Real Speech & SFX Cadence (Zero-Music Policy):**
   ```powershell
   python scripts/video_director.py audio-beats --input assets/vo_raw.wav --mode cadence --fps 30 --output out/cadence.json
   ```
   *(Detects natural speech phrase boundaries, breath pauses, and emphatic SFX peaks offline via FFmpeg PCM—or use `--mode beats` when syncing to rhythmic percussive SFX. Never use music tracks per `POLICY_LOCK.md`.)*

2. **Scaffold & Populate `beat_sheet.json`:**
   - Assign a distinct `shot_recipe` from `07-shot-recipe-catalog.md` to every scene.
   - Lock `style_grammar` (`kurzgesagt-flat`, `vox-editorial`, etc.) at the top level.
   - Replace every `crossfade` / `fade` transition with an object-carried transition (`TRANS-ACCENT-FLOOD`, `TRANS-ZOOM-THROUGH`, `TRANS-CARD-MATCH`, `TRANS-WHIP-PAN`).

3. **Run the Deterministic Anti-PPT & RTL Linter:**
   ```powershell
   python scripts/video_director.py storyboard-lint --input out/project/beat_sheet.json --beats out/audio_beats.json --output out/lint_report.json
   ```
   The linter blocks (`FAIL`, exit code `1`) on:
   - Timeline overlaps, dead gaps, or duration mismatches
   - Two or more scenes using banned lazy transitions (`crossfade`, `fade`, `dissolve`, `none`)
   - Any Arabic/bilingual scene requesting character-level text splitting (`split('')`, `letter-by-letter`)

   And warns (`WARN`) on:
   - Static scenes `> 3.5s` on `9:16` vertical video
   - Consecutive duplicate `shot_recipe` or 3+ identical `camera_move` scenes
   - Hook scenes lasting `> 3.5s` or CTA holds `< 1.8s`
   - Copy density `> 12 words` on `9:16`
   - Scene cuts drifting `> 60ms` from detected cadence/speech markers
   - Unwrapped Latin/numeric BiDi tokens inside Arabic copy
   - Silent / `sfx-only` scenes with insufficient reading time (`< 0.35s/word + 0.8s`)

4. **Fix All `FAIL`s & Review `WARN`s** before writing Remotion/HTML code.
