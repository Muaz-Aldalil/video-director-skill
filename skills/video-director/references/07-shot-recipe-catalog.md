# 07 — Remotion Shot Recipe Catalog, 2.5D Camera Rig & Reference Porting

> Load this playbook during **Stage 2 (Storyboarding)** and **Stage 3 (Remotion Build)** to pick non-repetitive shot IDs (`shot_recipe`), drive deterministic 2.5D camera motion, and safely port external CSS/GSAP/Framer Motion animations into frame-accurate Remotion code.

---

## 1. 28 Canonical Shot Recipe Cards

Never repeat the same `shot_recipe` on two consecutive scenes. Every card respects the Universal `9:16` Safe Box (`x: 60..920, y: 250..1440`) and Arabic RTL ligature rules (`04-arabic-bilingual-motion.md`).

### A. Hook Shots (`HOOK-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`HOOK-SLAM`** | Bold 3–5 word scroll-stop claim | 2–4 beats | Fast zoom `1.10 → 1.00` + `1px` impact shake | `punchySlam` | Center inside safe box; never split Arabic chars | Using linear fade instead of mask + spring |
| **`HOOK-KINETIC-TRIPLET`** | Rapid 3-beat contrast problem/promise | 6 beats (2/ea) | Hard beat cut + `12px` directional kick | `snappyUI` | Flip horizontal kick direction in RTL (`+x` → `-x`) | Same background color across all 3 beats |
| **`HOOK-MASK-WIPE`** | Masked headline reveal over motion mesh | 3–4 beats | Slow `1.00 → 1.04` push-in | `editorialGlide` | Animate `clipPath` from `inline-start` (`right` in RTL) | Clipping Arabic ascenders/descenders (`lineHeight < 1.25`) |
| **`HOOK-SPLIT-RACE`** | "Old Way" vs "New Way" instant contrast | 4–6 beats | Divider sweep + slight camera drift | `snappyUI` | Swap "Old/New" side order for RTL (`Old` right, `New` left) | Cluttering both halves with > 6 words each |

### B. Product & SaaS UI Shots (`UI-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`UI-25D-FLOAT`** | Hero dashboard / app window showcase | 4–8 beats | `rotateY(-8deg) rotateX(4deg)` + slow orbit | `heavyHero` | Flip `rotateY` sign (`+8deg`) for RTL reading flow | Low-DPI screenshot instead of crisp vector/rebuilt UI |
| **`UI-CURSOR-CLICK`** | Show feature action & instant outcome | 4–6 beats | Quadratic arc cursor glide + micro-zoom `1.0 → 1.12` | `snappyUI` | Mirror cursor entry edge (`end` → `start`) in RTL | Straight-line robot cursor movement |
| **`UI-STACK-FAN`** | Reveal 3 feature cards from behind hero | 4–6 beats | Dolly back `1.08 → 0.98` as cards fan | `heavyHero` | Reverse fan stagger order for RTL (`dir="rtl"`) | Cards fanning outside `x: 60..920` on `9:16` |
| **`UI-PHONE-SCROLL`** | Mobile app feed walkthrough inside frame | 6–8 beats | Gentle vertical pan + subtle `rotateX(3deg)` | `editorialGlide` | Center device mockup within `y: 260..1420` | Un-clamped scroll overshooting mockup bezel |
| **`UI-WORKFLOW-MAP`** | Spatial overview of 3-step software/POS flow | 6–10 beats | Establish `1.0x` -> push `1.4x` to active node -> pull back | `editorialGlide` | Flow nodes Right-to-Left in RTL | Cramming 6+ tiny unreadable nodes onto one frame |
| **`UI-STATE-FEEDBACK`** | Cause-and-effect UI action -> instant confirmation | 4–6 beats | Macro focus on button/scanner -> ripple + check morph | `snappyUI` | Mirror icon/label order with logical CSS; `<bdi>` on totals | Skipping processing/confirmation feedback (feels fake) |

### C. Proof, Metrics & Data Shots (`PROOF-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`PROOF-COUNTER-BAR`** | Verified KPI count-up + rising bar chart | 4–6 beats | Subtle crane up `y: +16 → 0` | `editorialGlide` | Wrap metric digits/`%`/`$` in `<bdi dir="ltr">` | Inventing unverified stats or jittering non-tabular digits |
| **`PROOF-BEFORE-AFTER`** | Slider wipe proving transformation | 4–6 beats | Locked tripod + highlight sheen sweep | `snappyUI` | Sweep divider Right-to-Left in RTL | Crossing UI safe-zone bottom margin (`y > 1440`) |
| **`PROOF-QUOTE-CARD`** | Real verified customer quote + attribution | 4–6 beats | Slow Ken Burns `1.00 → 1.05` on backdrop | `editorialGlide` | `textAlign: "start"`, author badge above `y: 1420` | Fabricated reviews or > 18 words on `9:16` |
| **`PROOF-TIMELINE-NODE`** | 3-step speed/workflow milestone path | 6–8 beats | Camera pans along SVG connector path | `snappyUI` | Reverse node path direction (`Right → Left`) in RTL | Drawing SVG `strokeDashoffset` without `clamp` |

### D. Object-Carried Transitions (`TRANS-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`TRANS-ACCENT-FLOOD`** | Accent dot/pill expands to flood next bg | 0.5–1 beat | Rapid `scale 1 → 45` centered on focal dot | `punchySlam` | Anchor origin to active focal element | Leaving a 1-frame empty seam between scenes |
| **`TRANS-ZOOM-THROUGH`** | Hero word scales past camera into UI | 1 beat | `scale 1 → 14` + opacity drop last 4f | `punchySlam` | Center-scale clean vector text (`transformOrigin`) | Pixelated raster text during extreme scale |
| **`TRANS-CARD-MATCH`** | Feature pill morphs into full next canvas | 1–1.5 beats | Smooth bounding-box interpolation | `heavyHero` | Interpolate logical `insetInlineStart` / `width` | Jumping z-index mid-morph |
| **`TRANS-WHIP-PAN`** | High-energy lateral cut + motion blur | 0.5 beat | `8-frame` slide + `blur(12px)` mid-frames | `punchySlam` | Flip pan axis direction for RTL continuity | Missing `-2 frame` pre-cut whoosh SFX |

### E. Talking-Head & Hybrid Shots (`TALK-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`TALK-TEXT-BEHIND`** | Viral hook title sandwiched behind speaker | 4–6 beats | Subtle punch-in `1.00 → 1.06` | `punchySlam` | Keep giant hook above `y: 900`, eyes clear | Rough SAM 2 alpha edge without 1px feather |
| **`TALK-BROLL-PANEL`** | Glassmorphic UI/metric cutaway over face | 4–8 beats | Card enters from `inline-end`, face dims | `snappyUI` | Enter from left in RTL (`inline-end`), captions safe | Covering speaker's mouth during key point |
| **`TALK-PUNCH-IN`** | Cadence reset jump-cut (`1.00 ↔ 1.08`) | 2–4 beats | Instant cut on silence-trimmed breath | `none` (hard cut) | Keep eyes anchored around `y: 560..680` | Jumping zoom > 15% (looks jarring on faces) |
| **`TALK-SPLIT-REACT`** | Top speaker + bottom live product demo | 6–8 beats | Independent pan inside bottom demo box | `editorialGlide` | Keep captions in central seam (`y: 920..1120`) | Letting demo overflow into TikTok right icons |

### F. Conversion End-Cards (`CTA-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`CTA-BRAND-LOCKUP`** | Clean logo + tagline + pill CTA + URL | 4–6 beats | Gentle settle `1.04 → 1.00` + idle breath | `editorialGlide` | Wrap URL/domain in `<bdi dir="ltr">` | Holding < 2.0s (unreadable on Reels) |
| **`CTA-OFFER-BADGE`** | Verified offer stamp + urgency hairline | 4–6 beats | Stamp drop + subtle glow sweep | `punchySlam` | Keep badge inside `x: 60..920, y: 300..1360` | Invented discount codes not approved by Owner |
| **`CTA-LOOP-BRIDGE`** | Seamless last-frame visual match to frame 0 | 2–4 beats | Reverse match-cut back to `HOOK-*` state | `editorialGlide` | Mirror start/end background color & motif | Audio click at loop seam (add 40ms tail fade) |
| **`CTA-QR-DUAL`** | Desktop/YouTube 16:9 scan + URL lockup | 6–8 beats | Slow parallax drift (`translateX` + tilt) | `heavyHero` | Put QR on `inline-end`, copy on `inline-start` | Using tiny QR on mobile `9:16` (unscannable!) |

### G. Narrative, Brand & Anniversary Shots (`STORY-*`)
| Recipe ID | Intent | Beat Span | 2.5D Camera Curve | Spring Preset | RTL Mirroring & Safe-Zone Anchor | Key Pitfall |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`STORY-CHAPTER-CARD`** | Dignified milestone/chapter open with unifying motif | 6–10 beats | Calm `1.02 -> 1.00` glide + hairline/beam draw | `editorialGlide` | Anchor chapter tag on `inline-start`; zero bouncy overshoot | Using frantic social-ad bounces on a serious brand story |
| **`STORY-MOTIF-MORPH`** | Carry 1 visual thread from product/era A -> product/era B | 4–8 beats | Continuous lateral pan/follow along shared line or shape | `editorialGlide` | Pan Right-to-Left for RTL timeline progression | Disconnected hard cuts making achievements feel like slides |

---

## 2. Deterministic 2.5D `CameraRig.tsx` Pattern

Never use CSS transitions or `requestAnimationFrame` in Remotion. Drive every camera move strictly from `useCurrentFrame()` and `useVideoConfig()`:

```tsx
import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

type CameraRigProps = {
  children: React.ReactNode;
  /** Pass the enclosing <Sequence>'s durationInFrames so drift completes inside the scene (useVideoConfig().durationInFrames is always the root composition length). */
  sceneDurationInFrames?: number;
  isRtl?: boolean;
  pushFrom?: number;
  pushTo?: number;
  tiltYDeg?: number;
  tiltXDeg?: number;
  /** Disable subtle idle float when displaying crisp UI clicks or calm brand text. */
  idleBreathPx?: number;
};

export const CameraRig: React.FC<CameraRigProps> = ({
  children,
  sceneDurationInFrames,
  isRtl = false,
  pushFrom = 1.06,
  pushTo = 1.0,
  tiltYDeg = -6,
  tiltXDeg = 3,
  idleBreathPx = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames: rootDuration } = useVideoConfig();
  const activeDuration = Math.max(1, sceneDurationInFrames ?? rootDuration);

  const settle = spring({
    frame,
    fps,
    config: { damping: 24, stiffness: 130, mass: 1.0 },
  });

  const drift = interpolate(frame, [0, activeDuration], [pushFrom, pushTo], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const dirSign = isRtl ? -1 : 1;
  const rotY = interpolate(settle, [0, 1], [tiltYDeg * 1.4 * dirSign, tiltYDeg * dirSign], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const rotX = interpolate(settle, [0, 1], [tiltXDeg * 1.3, tiltXDeg], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const breathY = idleBreathPx > 0 ? Math.sin((frame / fps) * 2.1) * idleBreathPx : 0;

  return (
    <AbsoluteFill style={{ perspective: 1200, justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          width: "100%",
          height: "100%",
          transformStyle: "preserve-3d",
          transform: `translate3d(0px, ${breathY}px, 0px) scale(${drift}) rotateY(${rotY}deg) rotateX(${rotX}deg)`,
        }}
      >
        {children}
      </div>
    </AbsoluteFill>
  );
};
```

---

## 3. Reference-Animation Porting Checklist (When Cloning a Motion Reference)

If you capture or study a reference animation from a live website, video clip, or Lottie/GSAP snippet, **never paste wall-clock animation code straight into Remotion**:

1. **Measure Keyframes in Seconds, Convert via `fps`:** Record exact start, peak, overshoot settle, and exit timestamps (`t_sec`) and compute `Math.round(t_sec * fps)`.
2. **Convert Wall-Clock Timers to `frame`:** Replace CSS `transition`, `@keyframes`, `gsap.to()`, and `requestAnimationFrame()` loops with `spring({ frame, fps, ... })` and clamped `interpolate(frame, ...)`.
3. **Strip Hidden Non-Determinism:** Remove `Math.random()` particle positions and `Date.now()` clocks; use Remotion `random(seed)` or deterministic sine phases (`Math.sin(frame / fps * freq)`).
4. **Adapt Aspect & Safe Zones:** Reflow desktop `16:9` reference layouts into the Universal `9:16` Safe Box (`860 × 1190`) and mirror lateral motion for `dir="rtl"` Arabic variants.
5. **Prove Frame Accuracy:** Render contact sheets via `ffmpeg` and compare settle/transition frames against the target timing before running `video_director.py qa-check`.
