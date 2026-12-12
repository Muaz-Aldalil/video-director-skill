# Style Pack: `editorial-crimson-collage`

> **Archetype:** Dark Editorial Mixed-Media Collage (`hybrid-plates`) · **Default:** `9:16` · `24 fps` · `118 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/editorial-crimson-collage.json`

---

## 1. Visual DNA & Color Grammar

- **3-Surface Contrast Flip:** Alternate hard between **Obsidian (`#0A0A0C`)**, **Warm Newsprint Paper (`#E8E6E1`)**, and **Crimson Flood (`#B50D19`)** every `1.5–2.2s` to lock attention without needing cluttered UI chrome.
- **Finale Pop Accent:** Reserve **Editorial Highlighter Yellow (`#F5D51B`)** strictly for the closing payoff ribbon (`scaleX` wipe behind black display text).
- **Cutout Layering:** High-contrast grayscale/halftone subjects (`filter: grayscale(1) contrast(1.25)`) layered over crisp geometric vectors (wireframe cubes, red circles, crosshair arrows, subtle corner borders).
- **Card Borders:** Never add crimson outlines to crimson surfaces; use soft drop shadows (`0 24px 48px rgba(0,0,0,0.45)`) or tonal contrast.

---

## 2. Signature Motion Mechanics

1. **Echoing Word Slam (`HOOK-SLAM`):** Primary headline slams with `punchySlam` (`damping: 13, stiffness: 300`), while `2–3` muted ghost copies trail `±40px` vertically at `0.15` opacity.
2. **Safe Arabic Kashida Stretch:** Extend emphasis words horizontally (`بيشوفــــك`, `الصمت`) using **real Arabic Tatweel (`ـ`)** or an inline SVG connecting bar — **NEVER** `letter-spacing` or `split('')`.
3. **Magnifying-Glass Focal Reveal:** Layer a dark vignette behind a circular CSS `clip-path: circle(...)` lens that scales from `1.0 → 1.15` over an eye/subject plate while geometric red diagonals slice across Layer 1.
4. **Fanned Card Stack (`UI-STACK-FAN`):** 3–4 playing/feature cards rotate out from a single pivot (`rotate(-18deg)` to `+18deg`) over a glowing red circular halo (`box-shadow: 0 0 60px rgba(181,13,25,0.55)`).
5. **Yellow Highlighter Ribbon Finale:** A skewed/horizontal `#F5D51B` bar animates `scaleX(0 → 1)` (`transformOrigin: "right center"` in RTL) directly across a grayscale classical bust with a crimson liquid/shadow accent.

---

## 3. Dual-Engine Code Snippets

### Engine A — Remotion (`React`)
```tsx
// Arabic-safe word slam + echo ghost layer
export const EditorialEchoSlam: React.FC<{ text: string; accent?: boolean }> = ({ text, accent }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 300, mass: 0.9 } });
  // Keep right side unclamped on transform/scale so damping=13 overshoot actually renders; clamp only opacity
  const y = interpolate(pop, [0, 1], [48, 0], { extrapolateLeft: "clamp" });
  const scale = interpolate(pop, [0, 1], [1.14, 1], { extrapolateLeft: "clamp" });
  const ghostOpacity = interpolate(pop, [0, 1], [0, 0.14], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div dir="rtl" style={{ position: "relative", textAlign: "center" }}>
      {[-1, 1].map((dir) => (
        <div
          key={dir}
          aria-hidden
          style={{
            position: "absolute",
            inset: 0,
            opacity: ghostOpacity,
            transform: `translateY(${dir * 68 * pop}px)`,
            color: "#B50D19",
            fontFamily: "Cairo",
            fontWeight: 900,
            fontSize: 82,
          }}
        >
          {text}
        </div>
      ))}
      <h1
        style={{
          margin: 0,
          fontFamily: "Cairo",
          fontWeight: 900,
          fontSize: 86,
          lineHeight: 1.25,
          color: accent ? "#B50D19" : "#F5F3EE",
          transform: `translate3d(0, ${y}px, 0) scale(${scale})`,
        }}
      >
        {text}
      </h1>
    </div>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// Yellow ribbon scaleX wipe (RTL origin: right center)
const ribbonP = easeOutCubic(seg(t, 24.0, 24.45));
el("cta-ribbon").style.transformOrigin = "right center";
el("cta-ribbon").style.transform = `scaleX(${ribbonP.toFixed(4)})`;
```

---

## 4. Hybrid Plate & Audio Checklist

- **Text-Free Cutout Plates:** Generate/source subjects on clean solid white or transparent background with zero text (`black-and-white halftone studio photo of ..., isolated clean negative space, no text, high editorial contrast`), then apply `mix-blend-mode` or PNG cutout over the procedural paper/crimson canvas.
- **Audio (Zero-Music):** Tight Egyptian/Gulf/English VO paired with crisp **camera shutter `click`**, **low `impact` sub-thud** on surface flips, and **short paper `whoosh`** 2 frames before whip-pans.
