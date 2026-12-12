# Style Pack: `arabic-code-motion`

> **Archetype:** Clean Alabaster Code-Driven Arabic Motion (`pure-code`) · **Default:** `9:16` · `30 fps` · `116 BPM`  
> **Preset Tokens:** `skills/motion-style-packs/presets/arabic-code-motion.json`

---

## 1. Visual DNA & Color Grammar

- **Warm Editorial Minimalism:** Soft **Alabaster (`#FAF6F0`)** canvas with faint concentric circular hairlines (`rgba(30,31,36,0.05)`) in corners, crisp **White (`#FFFFFF`)** elevated cards (`0 24px 60px rgba(15,23,42,0.07)`), and neutral hairlines (`rgba(15,23,42,0.08)`).
- **Color Discipline:** Deep charcoal (`#1E1F24`) for Arabic body/headlines, **Warm Orange (`#EB6B26`)** strictly for key emphasis words, underline sweeps, progress dots, and primary action buttons, plus a **Dark IDE Slate (`#181A20`)** card solely when displaying live code snippets.
- **Typography:** Bold clean Arabic sans (`Cairo` / `IBM Plex Sans Arabic`, `letter-spacing: 0`, `line-height >= 1.28`) paired with `JetBrains Mono` inside `<bdi dir="ltr">` code blocks.

---

## 2. Signature Motion Mechanics

1. **Floating Emblem Card (`HOOK-MASK-WIPE`):** Rounded square white card (`border-radius: 40px`) with crisp focal icon, orbiting orange indicator dot, and clean vertical cadence bars driven by voiceover/SFX energy (non-musical).
2. **Animated UI Metaphor Cards (`HOOK-KINETIC-TRIPLET`):**
   - Legacy workflow card with a smooth orange strike-through line animating `scaleX(0 -> 1)` across the old tool/step.
   - Simplified timeline/workflow card with rounded pill clips sliding gently while a vertical orange indicator scrubs across.
   - Role/step chip card sliding out cleanly into the solution beat.
3. **Interactive Prompt / Input Box (`UI-CURSOR-CLICK`):** White input card pops in, Arabic copy reveals **word-by-word** (never char-split!) with a blinking orange caret, then the circular orange action button dips (`scale: 0.88 -> 1.0`).
4. **Split Logic-to-Preview Sync (`UI-25D-FLOAT`):** Dark IDE/config window sits in the upper half with an active highlighted line, while a white live preview card below scrubs its playhead and updates titles in exact lockstep.
5. **Verified Counter & Staggered Icon Track (`PROOF-COUNTER-BAR` / `PROOF-TIMELINE-NODE`):**
   - Smooth count-up formatted cleanly in the campaign's locked numeral system (`tabular-nums`, Western `0–9` default or `toArabic(n)` when Arabic-Indic is explicitly chosen).
   - 4 square icon tiles cascading with `4-frame` (`130ms`) stagger along an orange horizontal milestone track.
6. **Interactive CTA Card (`CTA-BRAND-LOCKUP`):** Clean brand/action card where the primary CTA button executes a realistic click (`scale 0.94 -> 1.0`, badge confirmation) before settling into the final emblem.

---

## 3. Code Snippets (Engine A Remotion & Engine B HTML `seek(t)`; See `SKILL.md` for Engine C)

### Engine A — Remotion (`React`)
```tsx
// Ligature-safe Arabic word stagger (clamped opacity, natural spring motion)
export const ArabicWordStagger: React.FC<{ words: string[]; accentIndex?: number }> = ({
  words,
  accentIndex = -1,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div dir="rtl" style={{ display: "flex", flexWrap: "wrap", gap: 14, justifyContent: "center" }}>
      {words.map((word, idx) => {
        const p = spring({ frame: Math.max(0, frame - idx * 4), fps, config: { damping: 20, stiffness: 240 } });
        const y = interpolate(p, [0, 1], [28, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const opacity = interpolate(p, [0, 1], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <span
            key={idx}
            style={{
              fontFamily: "Cairo",
              fontWeight: 800,
              fontSize: 72,
              lineHeight: 1.3,
              color: idx === accentIndex ? "#EB6B26" : "#1E1F24",
              opacity,
              transform: `translate3d(0, ${y}px, 0)`,
            }}
          >
            {word}
          </span>
        );
      })}
    </div>
  );
};
```

### Engine B — HTML/JS `seek(t)`
```js
// Deterministic counter + RTL word-safe underline draw inside window.seek(t)
const countP = easeOutCubic(seg(t, 4.0, 4.85));
el("metric-num").textContent = String(Math.round(30 * countP));

const lineP = easeOutCubic(seg(t, 1.8, 2.3));
el("accent-underline").style.transformOrigin = "right center";
el("accent-underline").style.transform = `scaleX(${lineP.toFixed(4)})`;
```

---

## 4. Guardrails & Audio

- **Arabic BiDi Integrity:** Wrap every code snippet, English brand name, version, and handle inside `<bdi dir="ltr">...</bdi>`.
- **Audio (Zero-Music):** Clear conversational Arabic VO + soft UI **`pop`** on cards, crisp **`click`** on action buttons, gentle **`typing`** taps during input entry, and clean **`whoosh`** on card transitions.
