# 03 — High-End Motion Graphics Craft & Anti-AI-Slop Standards

> Load this playbook BEFORE writing any Remotion React composition or HTML/Canvas motion scene. Code compiles either way — **motion craft is the difference between a \$5,000 agency commercial and generic AI slop**.

---

## 1. The 10 Non-Negotiable Anti-AI-Slop Rules

Apply EVERY rule to every composition:

1. **ZERO Linear Interpolation for Motion:** Never use flat linear `interpolate()` for UI or typography movement. Use `spring()` for physical entrances/impacts and cubic-bezier easing (`Easing.bezier(0.16, 1, 0.3, 1)` expo-out) for camera pans. Always clamp: `{ extrapolateLeft: "clamp", extrapolateRight: "clamp" }`.
2. **Multi-Property Entrances (2–3 Properties Always):** A lone `opacity: 0 → 1` fade is forbidden. Pair `opacity` + `translateY` (or `translateX`) + `scale` (or `clip-path` mask reveal).
3. **Stagger Everything (3–6 Frame Offsets at 30fps):** Headlines, sublines, cards, list items, and badges NEVER pop in on the exact same frame. Cascade entrances by `3–6 frames` (`100–200ms`).
4. **Exits Exist and Are Faster Than Entrances:** Entrances settle in `14–22 frames` (`0.45–0.75s`); exits snap out in `8–12 frames` (`0.25–0.40s`) with accelerating easing so momentum pushes into the next scene.
5. **Mandatory 5-Layer Scene Depth Stack (Bottom → Top):**
   - **Layer 1 — Living Background:** Deep tinted canvas + slow-drifting radial light mesh or faint architectural dot/line grid (never a flat dead `#000000` or `#FFFFFF` slab).
   - **Layer 2 — Media / Depth Props:** Product UI cards, footage, ghost stacked cards, subtle parallax shapes.
   - **Layer 3 — Hero Typography & Primary UI:** Razor-sharp focal point (only ONE focal idea per scene).
   - **Layer 4 — Color Grade / Accent Lighting:** Subtle directional sheen, vignette, or brand glow anchored to the hero.
   - **Layer 5 — Tactile Film Texture:** Subtle seeded film grain (`2–4%` opacity) + soft radial vignette (`12–18%` edge darkening) so digital vectors feel cinematic.
6. **Every Still Image Moves (Ken Burns):** No static frozen PNG/JPG for > 0.5s. Apply slow continuous zoom (`1.0 → 1.07`) + slight pan (`12–24px`) or 3D tilt parallax.
7. **Idle Elements Breathe:** Anything remaining on screen > `2.0s` gets subtle sinusoidal life (`Math.sin(frame / fps * 2.2) * 4px` float or `1.0 + 0.012 * sin(...)` scale).
8. **All Timing Derives From `fps` (`useVideoConfig()`):** Never hardcode magic frame numbers like `45` or `90` without deriving from `Math.round(seconds * fps)`.
9. **One Centralized Theme Token Object:** Define `THEME = { colors, fonts, springs, radii, safeZones }` in one `theme.ts` file. Never scatter magic hex colors or random easing numbers across components.
10. **Strict Media & Visual QA:** Use `<Video>` from `@remotion/media` (Remotion v4+ standard — never raw HTML `<video>`; use `<OffthreadVideo>` only on legacy Remotion v3), embed all fonts deterministically (`@remotion/google-fonts` or base64 `@font-face`), and **inspect rendered contact-sheet frames before delivering**.

---

## 2. The 12 Animation Principles Mapped to Code (Remotion & CSS/GSAP)

| Motion Principle | Remotion / JS Implementation | Exact Tuning |
| :--- | :--- | :--- |
| **Anticipation** | Micro counter-move before launch (`scale 0.96` or `y +8px` for 3 frames before flying up) | `3–4 frames` before primary spring |
| **Squash & Stretch** | On impact, widen X & compress Y (`scaleX: 1.18, scaleY: 0.84`), spring back to `1, 1` | Duration `~60–90ms` |
| **Follow-Through & Overshoot** | Lower damping slightly (`damping: 12–15`) on hero slams so text/cards kiss past target and settle | Never overshoot UI tooltips (`damping: 24+`) |
| **Slow In / Slow Out** | `Easing.bezier(0.22, 1, 0.36, 1)` (fast launch, silky landing) for entrances; `Easing.bezier(0.55, 0, 1, 0.45)` for exits | Avoid symmetric `easeInOut` for snappy ad hits |
| **Arcs** | Move cursors and flying hero badges along quadratic Bézier curves, not straight diagonal lines | `y(t) = lerp + sin(πt) * -arcHeight` |
| **Secondary Action** | When a button clicks, add a `1px` press dip + expanding brand ripple ring + checkmark icon morph | Offset by `2–4 frames` after click |
| **Staging (One Idea Per Scene)** | Keep ≥ 35–45% clean breathing space; blur/dim background ghost cards (`opacity: 0.35`, `scale: 0.92`) | Max 3 colors per scene (excluding ink & white) |
| **Timing & Rhythm** | Lock every scene boundary and hero impact to `beat_grid.json` (1/1, 1/2, or 1/4 beat divisions) | Tolerance `≤ ±33ms` (±1 frame @ 30fps) |

### Canonical Remotion `spring()` Presets (Copy Into `theme.ts`)

```ts
export const SPRINGS = {
  snappyUI:       { damping: 18, stiffness: 260, mass: 0.8 }, // toggles, chips, pills, badges
  punchySlam:     { damping: 12, stiffness: 320, mass: 0.9 }, // bold headline slams (slight overshoot)
  editorialGlide: { damping: 26, stiffness: 120, mass: 1.0 }, // smooth camera push, zero bounce
  elasticPop:     { damping: 10, stiffness: 220, mass: 0.7 }, // active caption word / sticker pop
  heavyHero:      { damping: 20, stiffness: 140, mass: 1.4 }, // 3D product card / dashboard reveal
} as const;
```

---

## 3. Transitions Are Objects, Not Generic Cross-Fades

Hard cuts belong on musical downbeats (and sparingly). Elevate commercials with **Object-Carried Transitions**:
- **Accent Flood Wipe:** A thin accent bar or punctuation dot expands rapidly (`scale 1 → 45`) to flood the entire frame, becoming the next scene's background color.
- **Zoom-Through Typography:** The hero word scales straight past the camera (`scale 1 → 14`, opacity ramps out in final 4 frames) revealing the product UI behind it.
- **Card-to-Canvas Match Cut:** A small feature badge in Scene 2 expands smoothly into the full-frame container of Scene 3.
- **Whip-Pan Motion Blur:** Fast horizontal/vertical slide (`8 frames`) paired with directional blur (`blur(12px)` on mid-frames only) + whoosh SFX starting 2 frames early.

---

## 4. High-Converting Visual Scene Library (Shot Recipes)

Pick 5–7 distinct shot types per 15–30s commercial so no two consecutive scenes look identical:

1. **Brand / Hook Slam:** Oversized grotesk display type (`800–900` weight), masked line-by-line reveal on 1/8 beats, small tracked mono kicker above (`INTRODUCING — 2026`).
2. **Kinetic Value Triplet:** 3 punchy phrases (2 beats each) cycling hard across 3 contrasting backgrounds (Ink → Cream → Brand Accent) on the beat.
3. **3D Floating UI Micro-Moment:** Rebuilt clean vector UI card tilted slightly (`perspective(1200px) rotateY(-8deg) rotateX(4deg)`), two ghost depth cards behind it, realistic cursor glide → click dip → progress fill → `Done ✓` toast.
4. **Proof / Metric Count-Up:** Only with real verified numbers (`lerp` formatted with tabular numerals `font-variant-numeric: tabular-nums`), paired with rising staggered bars or glowing trend line.
5. **Split-Screen Comparison:** Clean dividing rule with `"OLD WAY"` desaturated vs. `"NEW WAY"` vibrant brand accent, live race animation.
6. **End-Card Lockup (Hold ≥ 2.0s):** Crisp logo/wordmark + accent mark + concise tagline + clean CTA pill/URL + hairline rule.

### Banned Visual Clichés
- Neon purple/cyan glow slapped onto every element
- Emoji icons replacing real crisp vector icons (`lucide-react` / custom SVG)
- Rainbow gradients or > 3 colors in a single scene
- Tiny unreadable body paragraphs (`< 28px` on 1080p)
- Generic PowerPoint fade-in-fade-out slides
