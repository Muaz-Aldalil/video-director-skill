# 03 — Motion Graphics Craft, Visual Hierarchy & Accurate UI Direction

> Load this playbook BEFORE storyboarding motion direction or writing Remotion, HTML `seek(t)`, or EffectCraft animation code. Code compiles either way—**intentional timing, spacing, hierarchy, and restraint separate studio-grade motion design from generic AI slop**.

---

## 1. Visual Design, Composition & Hierarchy System

Before animating a single pixel, lock frame composition so every frame works as a strong graphic poster:

1. **One Focal Idea Per Beat (Visual Budget):** Maximum **1 hero object/UI widget + 1 concise display headline + optional 1 micro-kicker/badge**. If two large elements fight for attention at the same frame, dim/blur or remove one.
2. **Intentional Negative Space (`35–45%` Breathing Room):** Empty canvas is not "wasted space"—it creates premium authority, legibility at mobile thumbnail sizes, and clear eye flow.
3. **Typography Scale Hierarchy:** Hold strict visual separation between levels (never make subheads nearly the same size as headlines):
   - **Display Hero (`1.0x`, `700–900` weight):** `68–104px` on `1080×1920` / `72–112px` on `1920×1080`
   - **Supporting Subhead (`0.45–0.55x`, `500–600`):** `34–48px`
   - **UI Labels / Captions / Kickers (`0.30–0.40x`, `500–700`):** `26–34px` minimum for legibility (never `< 24px` on 1080p!)
4. **Color Roles & Contrast (`60 / 30 / 10`):**
   - `60%` Primary canvas/backdrop · `30%` Neutral elevated surfaces & ink · `10%` Single brand accent reserved strictly for focal emphasis, active UI states, and CTAs.
   - Maintain **`>= 4.5:1`** contrast (`>= 3:1` for large display type); use subtle directional scrims over photography rather than muddy gray boxes.
   - **No Same-Color or Uniform Accent Card Borders:** Separate cards via tonal elevation, soft directional shadow, or neutral hairlines (`rgba(255,255,255,0.08)` dark / `rgba(15,23,42,0.08)` light)—never outline cards with their own fill/accent color.
5. **Shape Language Matches Brand Tone:**
   - Sharp rectilinear grids & hairlines -> institutional, finance, B2B precision, architecture
   - Soft rounded capsules (`16–36px` radii) -> modern SaaS, consumer apps, friendly POS/commerce
   - Organic paper grain, geometric ornaments, asymmetric editorial cutouts -> heritage, culture, manifesto

---

## 2. All 12 Animation Principles — When to Use vs. When to Avoid

Do not apply every principle everywhere. Apply each principle **deliberately based on brand tone and communication purpose**:

| # | Principle | Practical Motion Implementation (`fps`-Derived) | Use When | Avoid / Restraint Rule |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Timing** | Scene & beat duration derived from `Math.round(sec * fps)`; entrances `0.45–0.70s` (`14–21f @30fps`), exits faster `0.25–0.38s` (`8–11f`) | Every scene—faster (`1.5–2.5s` beats) for Reels; calmer (`3.0–5.5s`) for 60s explainers/brand films | Never rush silent text faster than `0.35s/word + 0.8s` |
| **2** | **Spacing & Easing** | Never flat linear for UI/type. Fast launch + silky settle `Easing.bezier(0.16, 1, 0.3, 1)` for entrances; accelerating `Easing.bezier(0.55, 0, 1, 0.45)` for exits | Every transform, scale, mask, and camera move | Linear is ONLY valid for continuous constant-speed loops (e.g., slow ticker, rotating star, progress bar) |
| **3** | **Anticipation** | Micro counter-move (`3–4f`: `scale 0.96` or `y +8px`) before a bold jump, button press, or slam | Hero impacts, button clicks, morph launches | Skip on calm corporate/anniversary title reveals (looks jittery) |
| **4** | **Squash & Stretch** | Brief impact deform (`scaleX: 1.14, scaleY: 0.88`, `~70ms`) springing back to `1, 1` | Playful consumer apps, bouncy icons, cartoon/Kurzgesagt explainers | **NEVER** on luxury brands, serious anniversary films, fintech, or realistic POS/SaaS UI |
| **5** | **Follow-Through & Overlapping Action** | Offset child layers behind parent (`Card lands f14 -> Shadow settles f16 -> Inner icon f17 -> Badge f20`) | Multi-element cards, UI dashboards, grouped headlines (`3–6f` staggers) | Never stagger > 5 items individually (becomes tedious—group them) |
| **6** | **Overshoot & Settle** | Underdamped spring (`damping: 12–15`) lets focal headline/badge kiss past target and settle cleanly | High-energy hooks, consumer popups, active caption highlights | Use critically damped (`damping: 24–28`, zero bounce) for B2B UI, tooltips, and dignified brand films |
| **7** | **Arcs** | Move cursors, flying chips, and thrown objects along quadratic curves (`y = lerp - sin(πp) * arcH`) | Cursor paths, icon transfers, card-to-cart motion | Keep strict grids, tables, and masked line rises strictly axial (vertical/horizontal) |
| **8** | **Secondary Action** | Supporting micro-reaction (`2–4f` after primary): button press dip + subtle ripple + checkmark draw | Click interactions, payment confirmation, milestone unlocks | Never let secondary flair compete with primary copy legibility |
| **9** | **Staging & Visual Focus** | Dim/blur background (`opacity: 0.35`, `scale: 0.94`) while spotlighting the 1 active element | Dense UI explainers, comparisons, multi-card layouts | Avoid staging 3 equal-contrast focal widgets simultaneously |
| **10** | **Pose-to-Pose vs. Straight-Ahead** | Lock strong key compositional "poses" (Start, Settle, Climax, End) first, then choreograph transitions between poses | **Pose-to-Pose** for 95% of motion graphics & UI; **Straight-Ahead** only for continuous organic particles/steam | Never improvise frame-by-frame without settled target keyframes |
| **11** | **Solid Drawing (Volume & Depth)** | Keep consistent lighting direction, shadow offset, and perspective vanishing point across 2.5D/3D scenes | Multi-card 2.5D tilts, device mockups, physical product stages | Never mix opposing shadow angles or warped aspect ratios in one scene |
| **12** | **Appeal & Silhouette Clarity** | Elements read cleanly even squinted at `200px` wide (strong silhouette, crisp icons, no visual mud) | Every hero frame, thumbnail, icon, and brand lockup | Never use raw emoji icons where crisp custom/Lucide SVGs belong |

---

## 3. Motion Hierarchy, Eye-Trace Continuity & Intentional Stillness

1. **3-Tier Motion Hierarchy:**
   - **Tier 1 (Focal Lead):** Moves first, largest displacement/contrast (the hero UI action, key headline, or product reveal).
   - **Tier 2 (Supporting Info):** Enters `3–6f` after Tier 1 with subtler motion (subhead, metric label, caption).
   - **Tier 3 (Ambient / Environment):** Barely perceptible drift (`2–4px` or `1.00 -> 1.04` slow drift) OR completely still so Tier 1 reads effortlessly.
2. **Eye-Trace Continuity Across Cuts (Critical for 60s & Silent Ads):**
   - Note where the viewer's eye rests at the end of Scene N (`focal_anchor`, e.g., right-side checkout button). Start Scene N+1's incoming object or motion vector from that **same spatial anchor or momentum direction** so the viewer's eye glides instead of hunting.
3. **Intentional Stillness (Anti-Motion-Sickness Rule):**
   - Do **NOT** bounce, float, or wiggle readable body copy, complex software screens during a user click, or dignified end-cards!
   - Calm breathing (`1.00 -> 1.03` Ken Burns or faint ambient gradient drift) belongs on **backgrounds and photographs**—keep active text crisp and rock-steady once settled.

### Canonical Remotion `spring()` Presets (Copy Into `theme.ts`)
```ts
export const SPRINGS = {
  snappyUI:       { damping: 18, stiffness: 260, mass: 0.8 }, // SaaS toggles, chips, pills, cards
  punchySlam:     { damping: 13, stiffness: 310, mass: 0.9 }, // bold ad headlines (controlled overshoot)
  editorialGlide: { damping: 26, stiffness: 120, mass: 1.0 }, // camera pushes, brand/anniversary films (zero bounce)
  elasticPop:     { damping: 10, stiffness: 220, mass: 0.7 }, // playful active caption words / consumer badges
  heavyHero:      { damping: 20, stiffness: 140, mass: 1.4 }, // 2.5D product cards, device mockups
} as const;
```
*(When mapping an underdamped spring like `punchySlam` with `interpolate()`, omit `extrapolateRight: "clamp"` on transform/scale if you want the physical overshoot, and clamp only `opacity` to `[0, 1]`.)*

---

## 4. 2D vs. 2.5D vs. 3D & Layer Depth Stack

| Dimension | Best Used For | Avoid When |
| :--- | :--- | :--- |
| **Flat 2D Graphic Motion** | Kinetic typography, editorial explainers, crisp icons, fast silent POS graphics, charts | Trying to mimic physical studio product lighting without plates |
| **2.5D Layered Parallax** | SaaS dashboards, tilted UI cards (`perspective(1200px) rotateY(±8deg)`), foreground/midground/background depth | Over-tilting small text (`> 14deg` degrades crispness and readability) |
| **Real 3D (`Three.js`/EffectCraft 3D Nulls)** | Hero hardware rotation, true spatial camera fly-throughs, volumetric product showcases | Simple 2D UI demos where 3D adds render cost/complexity with zero clarity gain |

### 5-Layer Scene Depth Stack (Scale to Visual Restraint)
1. **Layer 1 — Living Canvas:** Tinted brand backdrop + subtle gradient mesh or fine architectural grid (never flat dead `#000`/`#FFF` unless deliberate stark Swiss/Apple contrast).
2. **Layer 2 — Depth Context:** Ghost cards, motif lines, blurred backdrop plates, or spatial connectors.
3. **Layer 3 — Hero Subject & Copy:** The 1 focal idea (crisp vector UI, product, or headline).
4. **Layer 4 — Directional Accent Light:** Subtle sheen or focal spotlight (skip on flat editorial styles).
5. **Layer 5 — Optional Tactile Finish:** `2–3%` SVG film grain or faint edge vignette when warmth/cinema is desired (omit on ultra-clean clinical SaaS UI if it muddies white surfaces).

---

## 5. Transitions Are Objects, Not Generic Cross-Fades

Hard cuts work cleanly on **cadence beats, speech pauses, and rhythmic SFX hits**. For connected narrative beats, use **Object-Carried Transitions** (see full catalog in `07-shot-recipe-catalog.md`):
- **Accent Flood Wipe:** Focal bar/dot scales up to become the next scene's background.
- **Zoom-Through Typography / Portal:** Camera dives through a hero word or UI frame into the next scene.
- **Card-to-Canvas Match Cut:** A small UI card or milestone node expands into the full canvas of the next scene.
- **Directional Whip-Pan:** Fast `8-frame` lateral slide with mid-frame blur + `-2f` pre-cut whoosh SFX.
- **Unifying Motif Carry:** A timeline line, scan beam, or icon physically persists across the cut to anchor continuity.

---

## 6. Accurate Software, App & POS UI Representation Craft

Real screenshots of `12px` software interfaces fail in video—they look blurry, cluttered, and unreadable. Use **Faithful UI Abstraction (Hero-Widget Isolation)**:
1. **Preserve Authentic Brand & Structure:** Keep real brand colors, real icon language, real layout geometry, and accurate real-world workflow steps (never invent fake features or impossible buttons).
2. **Strip Peripheral Noise:** Remove cluttered secondary navbars, tiny footer metadata, and placeholder lorem ipsum so the viewer focuses 100% on the active workflow panel.
3. **Rebuild in Crisp Vector / HTML / React (Never Blurry Raster Zooms):** Render UI components cleanly at native `1080p`/`4K` scale with legible `26–36px` labels and `tabular-nums` on every price, total, or metric.
4. **Choreograph Realistic Interaction Cycles:** Show **Context (1.0x) -> Macro Push-In (1.35–1.55x) -> Arc Cursor Hover -> 3f Click Dip -> Authentic State Feedback (check/badge/toast/counter update) -> Pull-Back to System Payoff**.
5. **Strict Media & Code Hygiene:** Centralize all tokens in one `theme.ts`, derive all timings from `fps`, use `<Video>` from `@remotion/media` (Remotion v4+), embed all fonts deterministically, and inspect rendered contact sheets before delivery.

### Banned Visual Clichés
- Linear opacity-only slides & simultaneous un-staggered pop-ins
- Neon glow slapped onto every border/element; rainbow gradients; `> 3` competing colors per scene
- Emoji icons replacing crisp vector iconography; tiny unreadable UI/body text (`< 24px` at 1080p)
- Same-color or uniform saturated accent borders around cards
- Repetitive shot types on consecutive scenes (pick distinct cards from `07-shot-recipe-catalog.md`)
