# Style Pack: `obsidian-glow-ui`

> **Archetype:** Dark Volumetric Glow & 3D Macro UI (`pure-code`) · **Default:** `16:9` · `30 fps` · `124 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/obsidian-glow-ui.json`

---

## 1. Visual DNA & Color Grammar

- **Obsidian Horizon:** Deep `#050507` canvas anchored by a lush lower-horizon **Crimson-to-Amber Aurora (`#C91818` → `#FF7A3D`)** built with layered blurred radial gradients (`filter: blur(80px)`).
- **Editorial Tech Typography:** Warm ivory serif (`Newsreader` / `Amiri` for AR) for brand headlines and streaming output, contrasted against crisp geometric UI sans (`Inter` / `IBM Plex Sans Arabic`) inside dark glassmorphic product controls.
- **Glassmorphic Cards:** Translucent `#121216` (`rgba(18,18,22,0.78)`, `backdrop-filter: blur(18px)`) with ultra-subtle neutral hairline (`rgba(255,255,255,0.12)`) — never harsh neon borders around every box.

---

## 2. Signature Motion Mechanics

1. **Dual Neon Arc Reveal (`HOOK-MASK-WIPE`):** Two sweeping curved SVG strokes (`stroke-dasharray` + `stroke-dashoffset` with `drop-shadow(0 0 24px #FF6B35)`) orbit inward from opposite edges while an expanding radial mask reveals the glowing central emblem and serif wordmark.
2. **Ember Particle Trace:** `3–5` thin curved SVG light ribbons converge smoothly into the rounded rectangle perimeter of the glassmorphic prompt box as the red aurora swells from the bottom.
3. **3D Macro Camera Dive (`UI-25D-FLOAT` → `UI-CURSOR-CLICK`):**
   - Scene opens in an angled 3D perspective (`perspective(1200px) rotateY(-10deg) rotateX(6deg)`), then pushes smoothly into a macro close-up (`scale 1.0 → 1.65`) onto the model/feature dropdown selector.
   - Hover highlight row glides smoothly down the list, cursor clicks (`scale 0.92`), dropdown closes, and selected option updates in ember `#D94E28`.
4. **Blur-to-Sharp Streaming Prose:** Multi-line serif response cards sweep up while `filter: blur(10px → 0px)` and `opacity: 0.25 → 1.0` focus on the active reading band, creating a crisp depth-of-field lens feel.
5. **Beat-Locked Verb Climax:** Anchor the brand word on `inline-start` (e.g., `<Brand>`), then cycle luminous ember verbs on `inline-end` (e.g., `Plan` -> `Build` -> `Ship`) tightly on `0.45–0.6s` beats.

---

## 3. Dual-Engine Code Snippets

### Engine A — Remotion (`React`)
```tsx
// Streaming prose line with progressive depth-of-field blur-to-sharp reveal
export const FocusStreamLine: React.FC<{ text: string; startFrame: number }> = ({ text, startFrame }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: Math.max(0, frame - startFrame), fps, config: { damping: 22, stiffness: 190 } });
  const blur = interpolate(p, [0, 1], [10, 0], { extrapolateRight: "clamp" });
  const y = interpolate(p, [0, 1], [18, 0], { extrapolateRight: "clamp" });

  return (
    <p
      style={{
        margin: "0 0 14px",
        fontFamily: "Newsreader",
        fontSize: 28,
        lineHeight: 1.45,
        color: "#F7F1E5",
        textShadow: "0 0 28px rgba(255, 122, 61, 0.35)",
        opacity: p,
        filter: `blur(${blur.toFixed(2)}px)`,
        transform: `translate3d(0, ${y.toFixed(1)}px, 0)`,
      }}
    >
      {text}
    </p>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// 3D macro zoom onto dropdown + verb swap
const zoomP = easeOutCubic(seg(t, 3.2, 4.4));
el("ui-rig").style.transform =
  `perspective(1200px) scale(${lerp(1.0, 1.55, zoomP).toFixed(3)}) ` +
  `rotateY(${lerp(-10, -4, zoomP).toFixed(2)}deg) rotateX(${lerp(6, 2, zoomP).toFixed(2)}deg)`;
```

---

## 4. Guardrails & Audio

- **RTL Mirroring:** Flip 3D perspective (`rotateY(+10deg)`), anchor the fixed brand word on the right, and swap verbs on the left (`inline-end`). Wrap English model/version labels in `<bdi dir="ltr">...</bdi>`.
- **Performance Tip:** Keep `filter: blur(...)` under `12px` on text layers and pre-bake large aurora gradients on a single background `<div>` so headless browser capture stays crisp and fast.
- **Audio (Zero-Music):** Confident studio VO (or pure VFX pacing) + deep **filtered air `riser`** into the arc reveal, crisp mechanical **`click`** on dropdown selection, soft **`typing`** ticks during text stream, and clean sub **`impact`** on each closing verb swap.
