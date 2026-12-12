# Style Pack: `bold-brand-app-promo`

> **Archetype:** Vibrant Brand-Flood App Commercial (`pure-code`) · **Default:** `16:9` · `30 fps` · `128 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/bold-brand-app-promo.json`

---

## 1. Visual DNA & Color Grammar

- **High-Energy Binary Contrast:** Drive visual momentum by flipping hard between **Pure White (`#FFFFFF`)** and **Brand Flood (`#EB4B5D` or active brand primary)** every `1.2–2.0s`.
- **Oversized Tight-Line Typography:** Giant geometric sans display type (`Plus Jakarta Sans` / `Cairo` `800–900` weight), tight leading on English (`0.98–1.05`; keep `>= 1.22` on Arabic), zero clutter.
- **Dynamic Vector Shapes:** Expanding solid brand circles (`TRANS-ACCENT-FLOOD`) and curved sweeping SVG ribbons guide the eye between scenes without hard static slides.

---

## 2. Signature Motion Mechanics

1. **Invert-Flash Kinetic Hook (`HOOK-KINETIC-TRIPLET`):**
   - Beat 1: Giant black word on white (`scale 1.4 → 1.0`).
   - Beat 2: Immediate swap to white phrase on full-bleed brand coral `#EB4B5D`.
   - Beat 3: Immediate snap back to oversized black question on white.
2. **Hero Phone + Flanked Product Burst:** Central smartphone bezel slides up (`translateY(220px → 0)`) while 2 clean product cutouts burst outward symmetrically (`±280px`) with subtle tilt (`rotate(±8deg)`).
3. **Mode Toggle Spotlight (`HOOK-SPLIT-RACE`):** Two clean white mode cards side-by-side (`Take Away` | `Delivery`); a sweeping curved ribbon enters behind while the camera zooms `1.0 → 1.25` onto each active card in turn, followed by an expanding brand circle flood filling the whole screen.
4. **Fanned 3-Screen Showcase (`UI-STACK-FAN`):** Three crisp mobile UI screens fan out from center (`translateX(-260px, 0, +260px)`, center card `scale(1.06)` in foreground) over full-bleed brand color.
5. **Single-Word Rhythm Finale + Rounded Brand Lockup:** 3 rapid single words (`tap` → `order` → `done`) at `~0.42s` intervals morph into a rounded app icon (`border-radius: 40px`) sliding left to reveal the tagline + clean App Store / Google Play badges.

---

## 3. Dual-Engine Code Snippets

### Engine A — Remotion (`React`)
```tsx
// Expanding brand-flood circle transition
export const CircleFloodWipe: React.FC<{ color: string; startFrame: number; durationFrames?: number }> = ({
  color,
  startFrame,
  durationFrames = 14,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: Math.max(0, frame - startFrame), fps, config: { damping: 18, stiffness: 200 } });
  const scale = interpolate(p, [0, 1], [0, 26], { extrapolateRight: "clamp" });
  if (frame < startFrame || frame > startFrame + durationFrames + 12) return null;

  return (
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", pointerEvents: "none" }}>
      <div
        style={{
          width: 110,
          height: 110,
          borderRadius: "50%",
          backgroundColor: color,
          transform: `scale(${scale})`,
        }}
      />
    </AbsoluteFill>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// Single-word rhythmic beats (tap -> order -> done)
const words = [
  { id: "w-tap", a: 21.0, b: 21.45 },
  { id: "w-order", a: 21.45, b: 21.9 },
  { id: "w-done", a: 21.9, b: 22.4 },
];
words.forEach(({ id, a, b }) => {
  const active = t >= a && t < b;
  const p = easeOutBack(seg(t, a, a + 0.18));
  el(id).style.opacity = active ? "1" : "0";
  el(id).style.transform = `scale(${lerp(0.75, 1.0, p).toFixed(4)})`;
});
```

---

## 4. Guardrails & Audio

- **Keep Cards Crisp:** Use white cards with `rgba(15,23,42,0.08)` hairlines or soft shadows on `#FFFFFF` / `#EB4B5D`; never outline a coral card with a coral border.
- **RTL Adaptation:** Reverse horizontal fan order and final icon-to-tagline split (`icon` on `inline-start` / right, `tagline + store badges` on `inline-end` / left).
- **Audio (Zero-Music):** Energetic VO + punchy **`whoosh`** on circle/ribbon wipes, snappy **`pop`** on single-word hits, and clean **`click`** on toggle cards.
