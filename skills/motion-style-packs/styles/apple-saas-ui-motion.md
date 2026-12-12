# Style Pack: `apple-saas-ui-motion`

> **Archetype:** Clean Light-Studio SaaS & App UI Motion (`pure-code`) · **Default:** `16:9` · `30 fps` · `126 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/apple-saas-ui-motion.json`

---

## 1. Visual DNA & Color Grammar

- **Studio Surface:** Cool light-grey canvas (`#ECEEF2`), pure elevated white UI cards (`#FFFFFF`) with soft diffused ambient shadow (`0 24px 60px rgba(15,23,42,0.09)`), and neutral hairline borders (`rgba(15,23,42,0.08)`).
- **Typography:** Clean geometric grotesk (`Inter` for EN, `Alexandria` / `IBM Plex Sans Arabic` for AR) at medium-bold weight (`600–700`), generous whitespace (`45%+` empty studio canvas), and **one accented keyword** per headline in `#06C167` (or the active brand accent).
- **Pattern-Interrupt Beat:** Use a brief (`0.7–1.1s`) **Obsidian Shatter Frame (`#050507`)** at the peak pain moment before snapping back to `#ECEEF2` when introducing the product solution.

---

## 2. Signature Motion Mechanics

1. **Morphing Capsule Pill:** A centered circular badge (`border-radius: 999px`) widens smoothly (`width: 110px → 320px`) while `2–3` crisp vector icons pop in along a `4-frame` stagger.
2. **Animated Vector Map + Pin Bounce:** Crisp monochrome street lines (`SVG`) scale smoothly (`1.0 → 1.18`) while rounded red/accent pins drop with `elasticPop` (`damping: 10, stiffness: 220`).
3. **Quadratic Bézier Cursor & Card Morph (`UI-CURSOR-CLICK`):**
   - Cursor enters along a curved arc (`y(t) = lerp + Math.sin(Math.PI * p) * -45`), dips `0.92` scale for `3 frames` on click, then the card smoothly morphs its height/content into the next UI state (e.g., item card → receipt → live progress bar).
4. **iOS Notification Drop & 5-Star Pop:** Rounded frosted banner slides from `y: -120 → 0`; 5 vector stars scale in left-to-right (right-to-left in RTL) with `3-frame` stagger beside a `tabular-nums` rating pill (`5/5`).
5. **3-Beat Value Triplet:** Three rapid `1.3s` center-aligned lines (`No X.` / `No Y.` / `No Z.`) with the negative verb or noun highlighted in `#06C167`.

---

## 3. Dual-Engine Code Snippets

### Engine A — Remotion (`React`)
```tsx
// Morphing capsule pill container + staggered icon reveal
export const MorphingCapsule: React.FC<{ icons: React.ReactNode[] }> = ({ icons }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const expand = spring({ frame: Math.max(0, frame - 12), fps, config: { damping: 20, stiffness: 260 } });
  const width = interpolate(expand, [0, 1], [116, 116 + (icons.length - 1) * 92], { extrapolateRight: "clamp" });

  return (
    <div
      style={{
        width,
        height: 116,
        borderRadius: 999,
        backgroundColor: "#FFFFFF",
        border: "1px solid rgba(15,23,42,0.08)",
        boxShadow: "0 20px 50px rgba(15,23,42,0.10)",
        display: "flex",
        alignItems: "center",
        justifyContent: "space-evenly",
        padding: "0 16px",
        overflow: "hidden",
      }}
    >
      {icons.map((icon, idx) => {
        const pop = spring({ frame: Math.max(0, frame - idx * 14), fps, config: { damping: 14, stiffness: 280 } });
        return (
          <div key={idx} style={{ transform: `scale(${pop})`, opacity: pop }}>
            {icon}
          </div>
        );
      })}
    </div>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// Quadratic arc cursor + 3-frame click dip
const p = easeOutCubic(seg(t, 9.2, 9.85));
const arcX = lerp(280, 0, p);
const arcY = lerp(180, 12, p) - Math.sin(Math.PI * p) * 48;
const clickDip = 1 - 0.12 * Math.sin(Math.PI * seg(t, 9.85, 10.05));
el("cursor").style.transform = `translate3d(${arcX.toFixed(1)}px, ${arcY.toFixed(1)}px, 0) scale(${clickDip.toFixed(3)})`;
```

---

## 4. Guardrails & Audio

- **No Raster Screenshots:** Rebuild UI cards, receipts, progress bars, and notification banners in crisp vector HTML/SVG/React so macro zooms stay razor-sharp at 1080p/4K.
- **RTL Adaptation:** Mirror cursor entry side (`inline-end`), keep `<bdi dir="ltr">` around prices (`$28.50`), timestamps (`9:30 pm`), and ratings (`5/5`).
- **Audio (Zero-Music):** Crisp studio VO + tactile **`pop`** on capsule/star hits, crisp **`click`** on cursor taps, and subtle **`whoosh`** on card transitions.
