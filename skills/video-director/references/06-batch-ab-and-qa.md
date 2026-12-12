# 06 — CSV A/B Ad Factory, Delivery Specs & Creative + Technical QA

> Load this playbook when scaling 1 parameterized template into A/B variants, preparing final delivery/alpha packages, and BEFORE handing ANY rendered video to the Owner. *(For concept-only or storyboard-only requests, omit irrelevant codec/muxing details.)*

---

## 1. Data-Driven A/B Creative Factory (`1 Template × CSV = N Ads`)

Build **ONE strongly-typed parameterized Remotion composition** and render controlled batches from a CSV table—never hand-edit 10 disconnected copies.

### A. Single-Variable Test Hygiene
Hold all non-tested columns constant and vary **ONE axis** per experiment group:
- **Hook Test Sprint (Highest ROI):** `3–5 Hooks` × `1 Body` × `1 CTA` (isolates 3s Thumbstop Rate).
- **Offer / CTA Test Sprint:** `1 Winning Hook` × `1 Body` × `3 CTAs` (isolates CTR/CPA).
- **Locale / Aspect Expansion Sprint:** `1 Winning Script` × `{en, ar}` × `{9:16, 4:5, 1:1, 16:9}`.

### B. Canonical CSV Columns (`templates/ab-variants.sample.csv`)
Required columns validated by `video_director.py ab-matrix`:
- `variant_id` — Unique filename-safe slug (e.g., `v01_hook_speed_en_9x16`)
- `hook` — Opening scroll-stop headline (`<= 7` words recommended)
- `body` — Core value demonstration / proof line
- `cta` — Single explicit call to action (verified real offer/URL only)
- `locale` — `en`, `ar`, or `bilingual`
- `aspect` — `9:16`, `4:5`, `1:1`, or `16:9`
- Optional columns: `accent_color`, `product_image`, `cadence_bpm`, `duration_sec`, `hypothesis` *(forbidden music columns like `music_bpm` or `music_track` are hard-blocked by `ab-matrix` per `POLICY_LOCK.md`)*

### C. Generating & Rendering the Batch Manifest
```powershell
python scripts/video_director.py ab-matrix `
  --csv skills/video-director/templates/ab-variants.sample.csv `
  --props-dir out/props `
  --output out/render_manifest.json
```
Each manifest entry includes an exact `props_file` path and copy-pasteable `remotion_cli_hint` (`--props=...`).

---

## 2. Project Asset Organization & Alpha / Transparency Delivery

Keep production files clean and traceable inside the project directory:
```text
<project-slug>/
  01_brief/     creative_brief.json, beat_sheet.json, lint_report.json
  02_assets/    logos/ (SVG), plates/ (text-free images/clips), ui/ (vector assets), fonts/
  03_audio/     voice_pack/, vo_raw.wav, vo_master.wav, sfx/ (non-musical CC0 only)
  04_project/   Remotion / HTML seek(t) / EffectCraft (.ecproj) source files
  05_renders/   final_<platform>.mp4 (and alpha masters if requested)
  06_qa/        qa_contact_sheet.png, contact_report.json, qa_report.json, CREDITS.txt
```

### When Transparency / Alpha Channels Are Needed
Use transparent exports ONLY when delivering overlays, lower-thirds, motion B-roll panels, or logos meant for compositing inside another editor:
- **Post-Production Master (Premiere / Resolve / After Effects / FilmCraft):** Apple ProRes 4444 `.mov` (`-c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le`)
- **Web / Browser Overlay:** WebM VP9 Alpha (`-c:v libvpx-vp9 -pix_fmt yuva420p`)
- **Standard Social / Commercial Delivery:** Always opaque `.mp4` (`H.264`, `yuv420p`, `BT.709`, `+faststart`).

---

## 3. Mandatory Creative & Editorial QA Gate (Visual Craft Check)

Technical compliance alone never guarantees a great film. Before approving any rendered video, extract a safe-zone annotated contact sheet using `video_director.py contact-sheet` and inspect the PNG directly via `read_file`:

```powershell
python scripts/video_director.py contact-sheet `
  --input out/final.mp4 `
  --platform universal-9x16 `
  --cols 3 --rows 2 `
  --output out/qa_contact_sheet.png `
  --report out/contact_report.json
```

Inspect every tile (`t=0.05s` Frame 0, hook peak, scene settles, and final end card) against these **6 Creative Director Checks**:
1. **Narrative Clarity & Mute Test:** Does each frame clearly communicate one idea without sounding confused or cluttered?
2. **Safe Zones & Readability:** Is 100% of text, UI, and logo inside the green safe box with crisp contrast (`>= 4.5:1`)?
3. **Arabic Ligatures & BiDi (`if ar/bilingual`):** Are Arabic glyphs fully connected (zero broken letters, zero clipped diacritics, proper LTR order inside `<bdi>` numbers/URLs)?
4. **Visual Restraint & Hierarchy:** Does every frame preserve `35–45%` breathing room with no same-color card borders, blurry screenshots, or competing headlines?
5. **Eye-Trace & Motion Continuity:** Do scenes flow visually from one focal anchor to the next without jarring black flashes?
6. **Zero-Music Compliance:** Zero background music, instruments, or melodies anywhere in the audio stem (`POLICY_LOCK.md`).

---

## 4. Mandatory Exported MP4 Technical QA Gate

Run `video_director.py qa-check` on the **final exported `.mp4`** (add `--strict` to fail CI/automation on any `WARN`; add `--allow-silent` ONLY when a silent video was explicitly requested):

```powershell
python scripts/video_director.py qa-check `
  --input out/final.mp4 `
  --platform reels `
  --output out/qa_report.json
```

| Check | Pass Target | Fix on Failure |
| :--- | :--- | :--- |
| **Resolution & Aspect** | Matches target (`1080×1920`, `1080×1350`, `1080×1080`, `1920×1080`) | Re-render with exact `--width` / `--height` |
| **Codec & Pixel Format** | `h264` + **`yuv420p`** | `-c:v libx264 -profile:v high -pix_fmt yuv420p -movflags +faststart` |
| **Color Space** | **`bt709`** (Rec.709 SDR) | `-colorspace bt709 -color_primaries bt709 -color_trc bt709` |
| **Frame Rate (`fps`)** | Within platform options (`24` / `30` / `60` CFR) | Conform to constant `30` or `60` fps (`-r 30`) |
| **Audio Codec & Rate** | `aac` @ `48000 Hz` | `-c:a aac -ar 48000 -b:a 192k` |
| **Integrated Loudness** | **`-18.0` to `-14.0 LUFS`** (target `-16.0 LUFS`) | Re-run 2-pass `vocal-master` / SFX mix balance |
| **True Peak** | **`<= -4.0 dBFS` target** (hard fail `> -1.0 dBFS`) | Apply `aresample=48000,alimiter=limit=0.63:level=false` & re-export |
| **Mono Collapse** | Mono LUFS within `<= 3.0 LU` of stereo mix | Check stereo phase on SFX / voiceover pan |
| **Visual Slop (`blackdetect` / `freezedetect`)** | `0` unintended black gaps (`>= 0.4s`) & `0` static frozen slides (`>= 2.6s` on short-form) | Start motion at `t=0.0s`; add subtle motion/visual state changes |

---

## 5. Final Delivery Hand-Off Checklist (Rendered Videos)

- [ ] Final rendered `.mp4` (and alpha `.mov`/`.webm` if requested)
- [ ] `qa_report.json` (`status: "PASS"` measured on final `.mp4`)
- [ ] `qa_contact_sheet.png` visually inspected via `read_file`
- [ ] `CREDITS.txt` documenting every non-musical SFX source & commercial license confirmation
- [ ] **5 Human-Listen Timestamps** (hook impact, loudest SFX hit, tightest speech-to-SFX seam, silence-to-reveal drop, CTA end-card settle)
