# 04 — Arabic (RTL) & Bilingual Commercial Motion Graphics

> **MANDATORY** whenever a commercial, Reel, caption track, or motion graphic contains Arabic text (`ar`) or dual Arabic + English (`bilingual`) copy. Standard English motion recipes visibly break Arabic scripts unless these rules are enforced.

---

## 1. The #1 Arabic Motion Rule — NEVER Split Connected Letters

Arabic is a cursive contextual-joining script (`م + ر + ح + ب + ا` renders as **`مرحبا`**).

- **STRICTLY BANNED:**
  - `text.split('').map(...)` per-character opacity/translate staggers
  - Applying `letter-spacing` (`tracking`) greater than `0px` on Arabic text (separates connected strokes into ugly broken segments!)
  - `text-transform: uppercase` (meaningless/harmless on Arabic, keep explicit weights instead)
- **REQUIRED Arabic Kinetic Animation Techniques:**
  1. **Word-Level Stagger:** Split by whitespace (`text.trim().split(/\s+/)`) with `inline-block` + `gap` and `3–5 frame` springs per word.
  2. **RTL Clip-Path Wipe (Reading Flow Right → Left):**
     ```tsx
     // Reveals Arabic cleanly from Right to Left without ever breaking ligatures
     const progress = spring({ frame, fps, config: SPRINGS.editorialGlide });
     const leftClip = interpolate(progress, [0, 1], [100, 0], {
       extrapolateLeft: "clamp",
       extrapolateRight: "clamp",
     });
     <div dir="rtl" style={{ clipPath: `inset(0 0 0 ${leftClip}%)` }}>
       إطلاق أسرع بعشر مرات
     </div>
     ```
  3. **Line-Mask Rise (`overflow: hidden`):** Wrap each whole Arabic line in an `overflow: hidden` mask and slide the entire unbroken line upward (`translateY(110%) → 0%`) on a damped spring.
  4. **Highlight Pill Sweep (Right → Left):** Animate a brand-accent highlight box behind the key Arabic word using `transformOrigin: "right center"` and `scaleX(0 → 1)`.

---

## 2. Curated Arabic & Bilingual Font Pairings (Always Embed!)

Headless Chromium/Playwright falls back silently to ugly system Arial/Tahoma if Arabic web fonts aren't embedded. Always load via `@remotion/google-fonts` (e.g., `@remotion/google-fonts/Cairo`) or inline base64 `.woff2` `@font-face`:

| Commercial Tone | Arabic Display Font | Arabic Body / Caption Font | Paired English Font |
| :--- | :--- | :--- | :--- |
| **High-Energy Commercial / Reels** | **Cairo** (`800–900`) or **Alexandria** (`800–900`) | **Cairo** (`600–700`) | **Archivo Black** / **Inter Tight** |
| **Modern SaaS / Tech / Fintech** | **IBM Plex Sans Arabic** (`700`) | **IBM Plex Sans Arabic** (`400–500`) | **Geist** / **IBM Plex Sans** |
| **Editorial / Luxury / Fashion** | **Readex Pro** (`700`) or **Amiri** (`700`) | **Tajawal** (`500–700`) | **Instrument Serif** / **Inter** |
| **Bold Retail / E-Commerce Ads** | **Almarai** (`800`) | **Almarai** (`700`) | **Plus Jakarta Sans** |

- **Line Height & Leading:** Arabic ascenders/descenders and diacritics need slightly taller line-height than English — use **`lineHeight: 1.25–1.35`** for Arabic display headlines (vs. `1.05` for English) and **`1.45–1.6`** for Arabic captions so lines never collide vertically.

---

## 3. Bidirectional (BiDi) Numbers, Prices, Brands & Mixed Copy

Arabic commercials constantly mix Arabic copy with English brand names, URLs, promo codes, percentages, and prices (`$49`, `50%`, `SAR 199`, `DigAge`, `+312%`).

- Set **`dir="rtl"`** and `lang="ar"` on the Arabic root container (or scene wrapper) and **`unicode-bidi: plaintext`** on dynamic text blocks.
- **`inline-block` Word-Caption Trap:** Words wrapped in `display: inline-block` (for per-word scale/translate) become neutral to the BiDi algorithm—if the parent container lacks `dir="rtl"`, Arabic sentences render **backwards left-to-right** even though each word looks intact! When direction is dynamic from props, check majority RTL words (`words.filter(w => /[\u0600-\u06FF]/.test(w)).length > words.length / 2`) rather than only checking the first letter (since Arabic copy often opens with a Latin brand name).
- **Wrap every embedded Latin brand, URL, promo code, phone number, or currency/percentage expression in `<bdi dir="ltr">...</bdi>`:**
  ```tsx
  <p dir="rtl" style={{ fontFamily: "Cairo, sans-serif", letterSpacing: 0 }}>
    وفّر حتى <bdi dir="ltr">50%</bdi> على باقة <bdi dir="ltr">Pro</bdi> عبر{" "}
    <bdi dir="ltr">example.com</bdi>
  </p>
  ```
  *Why:* Without `<bdi dir="ltr">`, punctuation (`+`, `-`, `%`, `/`) and multi-token strings (`Pro 2.0`) reorder backwards in RTL paragraphs.
- **Numeral System Consistency:** Pick ONE numeral style per campaign and hold it consistently across all scenes and A/B variants:
  - **Western Arabic numerals (`0 1 2 3 4 5 6 7 8 9`)** — standard across Gulf/MENA tech, SaaS, fintech, and e-commerce commercials.
  - **Eastern Arabic-Indic numerals (`٠ ١ ٢ ٣ ٤ ٥ ٦ ٧ ٨ ٩`)** — used only when explicitly requested by the brand/region.

---

## 4. RTL Motion Choreography & Logical Layout

Eye tracking in Arabic flows **Right → Left**. Motion direction MUST respect reading direction:

| Visual Element | English (LTR) Motion | Arabic (RTL) Motion |
| :--- | :--- | :--- |
| **Slide-In Entrance** | `translateX(-40px) → 0` (from Left) | **`translateX(+40px) → 0` (from Right)** |
| **Progress Bar / Underline Fill** | `transformOrigin: "left center"` | **`transformOrigin: "right center"`** |
| **Asymmetric 16:9 Split** | Headline Left · Product UI Right | **Headline Right · Product UI Left** |
| **Directional Arrows / Chevrons** | Pointing Right (`→`) | **Mirrored Pointing Left (`←`)** (`scaleX(-1)`) |
| **CSS Spacing & Positioning** | Logical properties (`marginInlineStart`, `paddingInlineEnd`, `insetInlineStart`, `textAlign: "start"`) | Identical logical CSS — works seamlessly for both locales! |

---

## 5. Bilingual (AR + EN) Isolation & Dual-Caption Stacking

- **Zero Cross-Locale Leakage:** When producing separate Arabic (`/ar`) and English (`/en`) ad variants from the same CSV batch (`ab-matrix`), ensure **every UI label, button, toast, HUD tag (`مشهد 02 / 06` vs. `SCENE 02 / 06`—matching your locked numeral system), brand tagline, and CTA** matches the row's `locale`. Never leave `"Done ✓"` or `"Shop Now"` untranslated inside an Arabic commercial unless it's an intentional brand mark.
- **Dual-Subtitle Layout (When One Video Shows Both AR + EN):**
  - Place inside the Universal 9:16 Safe Box (`y: 1120px – 1400px`).
  - **Primary Language (larger, `54–62px`, bold, active-word accent)** on top.
  - **Secondary Language (smaller, `32–38px`, medium, 85% opacity)** directly below inside a unified dark pill so viewers don't scan two separate corners.
  - Give each line its explicit `dir="rtl"` or `dir="ltr"` attribute independently.
