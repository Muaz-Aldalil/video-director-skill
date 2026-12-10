# 05 — Talking-Head Reels Repurposing & Measured Sound Mastering

> Load this playbook for (A) turning raw talking-head / founder / UGC footage into punchy Reels & Shorts, and (B) executing the mandatory measured `-16 LUFS` sound pass on ANY commercial video.

---

## Part A: Talking-Head Footage → Viral Commercial Reel Pipeline

Chain your local tools in this exact order — zero cloud upload required:

### Step 1 — Strip Dead Air & Mistakes (`ffmpeg-skill`)
- Use `ffmpeg-skill` silence detection & lossless/frame-accurate jump-cutting (`scripts/silence.py`, `scripts/cut.py` or `_smartcut.py`) to tighten pauses > `0.35s` down to `0.12s` natural breaths.
- Goal: spoken cadence hits **150–175 words/minute** with zero "umm / dead-air" drop-offs in the first 3 seconds.

### Step 2 — Active-Speaker `9:16` Reframe (`ffmpeg-skill`)
- Reframe `16:9` raw footage into `1080 × 1920` vertical (`scripts/crop.py`, `scripts/fit.py`, `scripts/cropdetect.py`, `scripts/pad.py` in `ffmpeg-skill`), keeping the speaker's eyes around the **upper-third line (`y ≈ 560–680px`)** so:
  - Top `250px` stays clear for platform UI & hook titles
  - Lower safe zone (`y ≈ 1160–1360px`) stays clean for kinetic captions!
- Add subtle **punch-in jump cuts** (`scale 1.00 ↔ 1.08`) on emphasis sentences to hide jump-cut seams and reset viewer attention every `2–3s`.

### Step 3 — Word-Level Captions (`remotion-captions`, `align-captions` / `whisperX`, or `ffmpeg-skill`)
- Extract exact word-level timestamps using either:
  - **`@remotion/whisper-webgpu`** (`skills/remotion-captions/transcribe-captions.md`) when a compatible WebGPU device is available, **or**
  - **`video_director.py align-captions`** with optional local **`whisperX`** (ideal for CPU `int8`, Arabic phoneme alignment, or speaker diarization) or an existing `.srt` / WhisperX JSON:
    ```powershell
    python scripts/video_director.py align-captions --from-whisperx out/raw_whisperx.json --output out/aligned.json --remotion-out public/captions.json
    ```
- Render 2–4 word active-highlight captions strictly inside `x: 60..920, y: 1160..1360`.
- For Arabic speech, verify `dir="rtl"`, unbroken ligatures, and proper `<bdi dir="ltr">` around English terms (`references/04-arabic-bilingual-motion.md`).

### Step 4 — Speech-Synced Motion B-Roll & Text-Behind-Subject
- **One-Shape Motion B-Roll (`motion-broll`):** Whenever the speaker describes a UI step, metric, comparison, or product workflow, layer a **3–8s full-frame cutaway** or **transparent ProRes 4444 panel** timed directly to the spoken word (`0.4–1.2s` per spoken beat). Leave `≥ 2s` of speaker face on emotional/hook lines.
- **Text-Behind-Subject Viral Hook (`object-separation`):** For 0–3s hero hooks, run local SAM 2 (`object-separation`) on the first 3–5 seconds to generate a clean foreground alpha mask:
  - Layer 1 (Back): Original footage
  - Layer 2 (Middle): Oversized kinetic hook headline (`140–220px` bold grotesk / Cairo Black)
  - Layer 3 (Front): SAM 2 isolated speaker/product foreground cutout!

---

## Part B: Human Voiceover, Sound Design & Mastering (`voice-prep`, `vocal-master`, `sound-effects`)

An AI agent cannot hear — **never judge audio "by feel" or deliver cheap oscillator beeps or stitched scene-by-scene TTS cuts on commercial work.** Follow `references/11-human-voiceover-and-pronunciation.md` for single-take voiceover prep (`voice-prep`) and zero-cut mastering (`vocal-master`), delegate final SFX layering to **`sound-effects`**, and enforce every measurement below:

### 1. Mixing Priority & Level Targets
```text
Priority Order:  1. Voiceover (Speech)  >  2. SFX Hits & Transitions  >  3. Music Bed
```
- **Voiceover (VO):** Generated or recorded in **ONE continuous take** (never stitched per scene!), then mastered via `video_director.py vocal-master` (`80 Hz` high-pass, optional `--denoise`, presence/de-ess EQ, `2.5:1` gentle compression, `-16 LUFS`, `≤ -4 dBFS` true peak; bridge any retake with `45ms` equal-power `acrossfade`).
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
- Use `video_director.py beat-grid` for synthetic tempo planning (`120–132 BPM` hype, `100–115 BPM` SaaS explainer, `90–105 BPM` editorial/talking-head), or `video_director.py audio-beats` when syncing to a real music file (uses `librosa` via `uv run --with librosa` when available, with an automatic zero-dep `ffmpeg` PCM onset/drop fallback).
- Verify kick-drum alignment via `sound-effects` low-pass `< 120 Hz` waveform plot — shift offset if beat tracking locked onto an off-beat!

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
