# 05 — Talking-Head Reels Repurposing & Measured Sound Mastering

> Load this playbook for (A) turning raw talking-head / founder / UGC footage into punchy Reels & Shorts, and (B) executing the mandatory measured `-16 LUFS` sound pass on ANY commercial video.

---

## Part A: Talking-Head Footage → Viral Commercial Reel Pipeline

Chain your local tools in this exact order — zero cloud upload required:

### Step 1 — Strip Dead Air & Mistakes (`ffmpeg-skill`)
- Use `ffmpeg-skill` silence detection & lossless/frame-accurate jump-cutting (`scripts/silence.py`, `scripts/cut.py` or `_smartcut.py`) to tighten pauses > `0.35s` down to `0.12s` natural breaths.
- Goal: spoken cadence hits **150–175 words/minute** with zero "umm / dead-air" drop-offs in the first 3 seconds.

### Step 2 — Active-Speaker `9:16` Reframe (`ffmpeg-skill`)
- Reframe `16:9` raw footage into `1080 × 1920` vertical (`scripts/reframe.py` / crop filters), keeping the speaker's eyes around the **upper-third line (`y ≈ 560–680px`)** so:
  - Top `250px` stays clear for platform UI & hook titles
  - Lower safe zone (`y ≈ 1160–1360px`) stays clean for kinetic captions!
- Add subtle **punch-in jump cuts** (`scale 1.00 ↔ 1.08`) on emphasis sentences to hide jump-cut seams and reset viewer attention every `2–3s`.

### Step 3 — Word-Level Captions (`remotion-captions` or `ffmpeg-skill`)
- Extract exact word-level timestamps (`.srt` / `.json` via Whisper / `remotion-captions` `transcribe-captions.md`).
- Render 2–4 word active-highlight captions strictly inside `x: 60..920, y: 1160..1360`.
- For Arabic speech, verify `dir="rtl"`, unbroken ligatures, and proper `<bdi dir="ltr">` around English terms (`references/04-arabic-bilingual-motion.md`).

### Step 4 — Speech-Synced Motion B-Roll & Text-Behind-Subject
- **One-Shape Motion B-Roll (`motion-broll`):** Whenever the speaker describes a UI step, metric, comparison, or product workflow, layer a **3–8s full-frame cutaway** or **transparent ProRes 4444 panel** timed directly to the spoken word (`0.4–1.2s` per spoken beat). Leave `≥ 2s` of speaker face on emotional/hook lines.
- **Text-Behind-Subject Viral Hook (`object-separation`):** For 0–3s hero hooks, run local SAM 2 (`object-separation`) on the first 3–5 seconds to generate a clean foreground alpha mask:
  - Layer 1 (Back): Original footage
  - Layer 2 (Middle): Oversized kinetic hook headline (`140–220px` bold grotesk / Cairo Black)
  - Layer 3 (Front): SAM 2 isolated speaker/product foreground cutout!

---

## Part B: Measured Commercial Sound Design & Mastering (`sound-effects`)

An AI agent cannot hear — **never judge audio "by feel" or deliver cheap oscillator beeps on commercial work.** Delegate the final audio pass to the installed **`sound-effects`** skill and enforce every measurement below:

### 1. Mixing Priority & Level Targets
```text
Priority Order:  1. Voiceover (Speech)  >  2. SFX Hits & Transitions  >  3. Music Bed
```
- **Voiceover (VO):** Clear, compressed, high-passed below `80 Hz`, sitting front-and-center (`~ -16 LUFS` solo).
- **SFX Layer:** Real recorded CC0 / licensed audio (`sound-effects` default kit or verified Mixkit runtime cache) placed frame-accurately:
  - `whoosh` / transition swipe → **starts 2 frames (`~66ms`) BEFORE the visual cut** so the peak lands right on the cut.
  - `impact` / low boom → exact downbeat of Brand Slam or Hero Reveal (loudest SFX).
  - `riser` → **ends cleanly on the exact frame of the reveal** (never trails past it).
  - `pop` / `click` / `tick` → exact frame of UI interaction, caption highlight, or badge appearance (`-6 to -10 dB` under impacts).
  - `typing` → quiet bed trimmed to exact typing duration.
- **Music Bed:**
  - Without VO (hype reel / kinetic ad): `-10 to -12 dB` under peak SFX hits.
  - With VO (commercial / talking-head Reel): **duck music by `-8 to -12 dB`** smoothly whenever speech is active (`sidechaincompress` or volume keyframes with `150ms` attack / `300ms` release).

### 2. Beat-Grid Verification (Never Trust Auto-BPM Blindly)
- Use `video_director.py beat-grid` to plan scenes at the music's real BPM (`120–132 BPM` hype, `100–115 BPM` SaaS explainer, `90–105 BPM` editorial/talking-head).
- When syncing to an existing music file, verify kick-drum alignment via `sound-effects` low-pass `< 120 Hz` waveform plot — shift offset if `librosa` locked onto an off-beat!

### 3. Broadcast & Mobile Loudness Proof (Measured on Exported MP4)
Always measure the **final exported `.mp4`** (never the pre-AAC WAV, because AAC encoding adds `+0.5 to +1.5 dB` inter-sample peaks!):
- **Integrated Loudness:** **`-16.0 LUFS` (± 1.5 LU)** — optimal for Instagram Reels, TikTok, YouTube Shorts, and Meta Ads.
- **True Peak:** **`≤ -4.0 dBFS` target** (hard fail if `> -1.0 dBFS`, which causes ugly crunching on iPhone speakers after platform transcoding).
- **Mono Collapse Check:** Verify `ffmpeg -ac 1 -af ebur128=peak=true` so phase cancellation doesn't erase music or vocals on single-speaker phones.

### 4. Commercial Licensing Gate (Before Delivery)
- Verify commercial / online-ad rights for every track & SFX used:
  - **CC0 (Freesound CC0, Kenney):** Safe for commercial ads, no credit legally required (still write `CREDITS.txt`).
  - **Mixkit Free License:** Safe for social/online ads; **NEVER commit or bundle Mixkit files into a template or skill repo** — keep only in the project's local render cache.
  - **CC-BY-NC / Unverified License:** **STRICTLY BLOCKED** for commercial/paid-ad deliverables. Swap immediately before export.
- Hand the user **5 riskiest human-listen timestamps** (hook hit, longest riser, VO/music ducking handoff, tightest beat cut, CTA end-card fade-out) for quick headphone sign-off.
