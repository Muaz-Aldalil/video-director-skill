# Style Pack: `arab-heritage-story`

> **Archetype:** Warm Arab Heritage Storytelling (`hybrid-plates`) · **Default:** `9:16` · `30 fps` · `96 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/arab-heritage-story.json`

---

## 1. Visual DNA & Color Grammar

- **Warm Tactile Palette:** Deep **Terracotta (`#5C1F12`)** primary canvas over **Mahogany (`#3A1109`)** backdrop, **Warm Cream (`#F5E9D3`)** typography, and **Antique Gold (`#D4A853`)** geometric accents.
- **Architectural Motifs:** 8-point Islamic geometric star (`svg` two-square rotated overlay), delicate botanical olive/date sprigs drifting softly in corners, and `3.5–4%` seeded SVG film grain on Layer 5.
- **Editorial Frame:** Present scenes inside a centered rounded terracotta/parchment viewport (`border-radius: 40px`) or subtle floating card stack (`0 28px 64px rgba(0,0,0,0.45)`), preserving `9:16` platform safe zones (`x: 60..920`, `y: 250..1440`).

---

## 2. Signature Motion Mechanics

1. **Gentle Heritage Glide (`editorialGlide`):** Smooth, dignified easing (`damping: 24–30`) — avoid frantic cartoon bounces. Cuts land every `2.0–3.2s` matching warm storytelling VO phrasing.
2. **Rotating Islamic Star & Botanical Parallax:** Slow continuous rotation (`rotate(${t * 6}deg)`) on the background 8-point geometric star behind the hero subject, while corner botanical sprigs breathe sinusoidally (`Math.sin(t * 1.4) * 5px`).
3. **Warm Steam / Mist Layer:** Subtle rising translucent SVG radial wisps above hero culinary dishes (`translateY(0 → -36px)` + `opacity` sine wave).
4. **Torn-Paper Founder Portrait:** Mask founder/origin portraits inside a textured organic polygon/SVG torn-edge parchment frame with subtle Ken Burns (`1.00 → 1.05`).
5. **Stacked Ingredient Kashida Reveal:** Layer 2–3 overhead ingredient plates vertically while horizontal Arabic labels animate behind/beside them using **real Tatweel (`ـ`)** stretches (e.g., `الزعفرــــان`, `الهيـــــل`, `مــــاء الورد`) — never `letter-spacing`.
6. **Sliding Triptych & Photo Mosaic:** Three vertical pill-shaped tool frames (`border-radius: 999px`) glide inward from left/right, followed by a 4-photo hospitality collage anchored by a clean cream label banner.

---

## 3. Dual-Engine Code Snippets

### Engine A — Remotion (`React`)
```tsx
// 8-point Islamic geometric star ornament with slow dignified drift
export const GeometricStar: React.FC<{ size?: number; opacity?: number }> = ({
  size = 420,
  opacity = 0.16,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const deg = (frame / fps) * 6;

  return (
    <div
      style={{
        width: size,
        height: size,
        position: "relative",
        opacity,
        transform: `rotate(${deg}deg)`,
        pointerEvents: "none",
      }}
    >
      {[0, 45].map((angle) => (
        <div
          key={angle}
          style={{
            position: "absolute",
            inset: 0,
            border: "3px solid #D4A853",
            borderRadius: 14,
            transform: `rotate(${angle}deg)`,
          }}
        />
      ))}
    </div>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// Dignified parallax drift + rising warm steam wisps
const drift = Math.sin(t * 1.2) * 8;
el("botanical-top").style.transform = `translate3d(${drift.toFixed(2)}px, ${(-drift * 0.6).toFixed(2)}px, 0)`;
const steamPhase = (t * 0.45) % 1;
el("dish-steam").style.transform = `translate3d(0, ${lerp(12, -32, steamPhase).toFixed(1)}px, 0)`;
el("dish-steam").style.opacity = Math.sin(Math.PI * steamPhase).toFixed(3);
```

---

## 4. Hybrid Plate & Audio Checklist

- **Text-Free Heritage Plates:** Generate or source warm studio overhead plates (spices, brass pots, traditional sweets, heritage architecture) with clean warm-brown negative space and **zero text**, then overlay `Amiri` / `IBM Plex Sans Arabic` vector typography and gold ornaments.
- **Audio (Zero-Music):** Warm Gulf/MSA storyteller VO + subtle **room/desert wind `ambience`**, gentle **linen/paper `whoosh`** on collage slides, and soft **warm `impact` swell** on the closing calligraphic emblem.
