# 10 — Standalone Images, Paid Ad Statics, Posters & Thumbnail Craft

> Load this playbook when creating **standalone images, paid social static ads, YouTube thumbnails, Reels/TikTok cover frames, or consistent character/product asset packs**.

---

## 1. Exact Canvas & Safe-Crop Specs for Static Graphics & Covers

| Asset Type | Dimensions (`W × H`) | Aspect | Critical Safe-Crop & UI Overlay Rule |
| :--- | :---: | :---: | :--- |
| **Meta / IG Feed Ad Static** | `1080 × 1350` | `4:5` | Keep headline + CTA inside `x: 72..1008, y: 90..1240` so feed truncation never clips text |
| **Square Carousel / LinkedIn** | `1080 × 1080` | `1:1` | Keep core focal subject + headline inside `80px` outer margin |
| **Story / Vertical Ad Static** | `1080 × 1920` | `9:16` | Respect Universal `9:16` Safe Box (`x: 60..920, y: 250..1440`) — leave top `250px` & bottom `480px` clear |
| **Instagram Reels / Shorts Cover** | `1080 × 1920` | `9:16` | **CRITICAL:** IG Profile Grid crops the cover to center **`1080 × 1080` (`y: 420..1500`)**! Keep the cover headline inside that center `1:1` square so it never chops off on the profile grid |
| **YouTube Thumbnail** | `1920 × 1080` (or `1280 × 720`) | `16:9` | **Bottom-right (`x > 80%, y > 78%`) is blocked by the video duration badge.** Keep 3–4 huge words max + high-contrast focal face/object |

---

## 2. The #1 Image Quality Rule — Text-Free Plates + Vector Typography Overlay

Diffusion/image models still misspell English brands, break connected Arabic letters, and ignore safe-zone margins. Enforce this two-step studio workflow for every ad creative, Arabic graphic, or thumbnail:

1. **Step 1 — Generate a Clean, Text-Free Background/Hero Plate:**
   - Use `image-generator`, `gemini-api image` (`gemini-nano-banana-2.1`), or `kling-ai_kling-ai:text_to_image` (after Pre-Flight Credit Approval if paid).
   - Explicitly specify **clean negative space** in the target quadrant (e.g., *"generous clean dark negative space in the upper-left / center-top third for headline overlay, zero text, zero letters, zero watermarks"*).
2. **Step 2 — Composite Razor-Sharp Typography & Brand Marks Programmatically:**
   - Render the plate inside a Remotion still (`npx remotion still ...`), HTML/Playwright screenshot, or `canva_canva` template (`canva-edit-design`, `canva-brand-check`, `canva-resize-for-social-media`) with:
     - Embedded brand fonts (`Cairo` / `IBM Plex Sans Arabic` / `Inter` / `Archivo Black`)
     - Proper `dir="rtl"` and `<bdi dir="ltr">` BiDi isolation for mixed Arabic/English prices & URLs
     - Verified high contrast (`>= 4.5:1` WCAG ratio using subtle directional gradient scrims behind text)
     - Crisp SVG logo & vector badges (never blurry AI-hallucinated logos)

---

## 3. Character, Product & Brand Consistency Protocol

When a campaign requires the **same character, presenter, or physical product** across multiple scenes or static variants:

- **Option A (`kling-ai_kling-ai` Elements):** Create a reusable identity anchor with `element_create` from 1–3 clean reference photos, then reference that Element ID across `omni_ref_video` and image variants.
- **Option B (`gemini-api image` Multi-Turn Chaining):** Generate or upload the anchor image first, then pass `-i <anchor_image>` (or `--previous-interaction-id`) for every angle/lighting/background variation while locking exact palette hexes and wardrobe/product details in the prompt.
- **Option C (`canva_canva` Brand Kits):** When the Owner already maintains brand templates in Canva, inspect `list-brand-kits` and `search-brand-templates` (or `canva-brand-check` / `canva-bulk-create`) before generating from scratch.

---

## 4. Visual QA Checklist for Images & Thumbnails

Before handing off any generated image or cover frame:
- [ ] Inspect the actual rendered `.png`/`.jpg` directly via `read_file` (never deliver blind!).
- [ ] Confirm zero garbled AI text, extra fingers/artifacts, or warped product labels.
- [ ] For **Reels Covers**, verify readability both at full `9:16` AND cropped to center `1:1` (`1080 × 1080`).
- [ ] For **YouTube Thumbnails**, zoom out to tiny mobile size (`~200px` wide) and confirm instant 1-second clarity and zero collision with the bottom-right duration pill.
- [ ] Confirm cards/containers do NOT use same-color borders (matching the card's fill/accent) or uniform saturated accent outlines — separate surfaces using tonal contrast, soft shadow, or subtle neutral hairlines.
