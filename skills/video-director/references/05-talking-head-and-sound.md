# 05 — Talking-Head Repurposing & Zero-Music Sound Design / Mastering

> Load this playbook for (A) turning raw talking-head / founder / UGC footage into punchy Reels & Shorts, and (B) executing professional **Zero-Music sound design** (both **VO + SFX** and **Motion-Only / SFX-Only**) and measured `-16 LUFS` mastering on ANY commercial video.

---

## Part A: Talking-Head Footage -> Commercial Reel Pipeline

Chain local tools in this exact order—zero cloud upload required:

1. **Strip Dead Air & Stumbles (`ffmpeg-skill`):** Use `scripts/silence.py`, `scripts/cut.py`, or `_smartcut.py` to tighten dead pauses `> 0.35s` down to `0.12–0.22s` natural breaths (target **150–175 WPM** in English / **130–150 WPM** in Arabic).
2. **Active-Speaker `9:16` Reframe (`ffmpeg-skill`):** Use `scripts/crop.py`, `scripts/fit.py`, `scripts/cropdetect.py`, and `scripts/pad.py` to frame `1080 × 1920` with the speaker's eyes on the upper-third line (`y ≈ 560–680px`), keeping top `250px` clear for hook/UI and `y ≈ 1160–1360px` clear for captions. Use subtle `1.00 <-> 1.08` punch-in cuts on emphasis lines to hide jump-cut seams.
3. **Word-Level Captions (`align-captions` or `remotion-captions`):** Extract millisecond word sync via `video_director.py align-captions` (`--from-whisperx`, `--from-srt`, or local `whisperx` CLI) or `@remotion/whisper-webgpu`. Render 2–4 word active-highlight chunks inside `x: 60..920, y: 1160..1360` with full Arabic RTL & `<bdi dir="ltr">` compliance (`04`).
4. **Speech-Synced B-Roll & Text-Behind-Subject:** Layer `motion-broll` cutaways (`3–8s`) timed to spoken UI/metric mentions (leave `>= 2s` of speaker face on emotional hooks), or use local SAM 2 (`object-separation`) to sandwich giant `140–220px` hook headlines behind the speaker.

---

## Part B: 4-Category Zero-Music Sound Architecture (`POLICY_LOCK.md`)

An AI agent cannot hear—**never judge audio "by feel", never ship cheap WebAudio oscillator beeps on final renders, and NEVER add music**. Separate audio strictly into **4 legal non-musical categories**:

| Category | Role in Mix | Examples | Relative Level |
| :--- | :--- | :--- | :---: |
| **1. Spoken Voiceover** *(if `vo-sfx`)* | Primary narrative authority | Single-take human recording or `gemini-3.8-flash-tts` (`voice-prep` + `vocal-master`) | **Lead (`-16 LUFS`)** |
| **2. Kinetic & Diegetic SFX** | Tactile motion sync, UI feedback, real-world physical texture | `whoosh`, low `impact` thud, `click`, `pop`, `typing`, barcode beep, card tap, thermal receipt zip, paper slide *(strictly non-melodic!)* | **`-6 to -14 dB` under VO** (or lead in `sfx-only`) |
| **3. Subtle Ambience** *(optional)* | Grounded physical space without music | Low room tone, faint retail/cafe hush, warm breeze | **`-28 to -34 dBFS`** (felt, never distracting) |
| **4. Deliberate Silence** | Contrast, emphasis & breath | `0.25–0.50s` clean drop right before a hero reveal or brand lockup | **Intentional negative audio space** |

> **STRICT ZERO-MUSIC & COMPANION OVERRIDE (`POLICY_LOCK.md`):** Music beds, melodies, instruments, singing, jingles, `lyria-3.5`, `LoopCraft`, and `--music` ducking are **permanently forbidden**. When invoking `sound-effects`, `explainer-*`, `ffmpeg-skill`, or `invideo`, pull **clean non-musical CC0 SFX only** (`sound-effects/sfx/kit/`) and strip/disable all music tracks or synthesized soundtracks.

---

## Part C: Designing by Audio Mode

### Mode 1 — `vo-sfx` (Voiceover + Non-Musical SFX)
1. **Voice First (`11-human-voiceover-and-pronunciation.md`):** Prepare phonetic/Tashkeel script (`voice-prep`), record/generate **ONE unbroken take**, master with `vocal-master` (`qsin` equal-power crossfade, `80 Hz` HPF, optional `--denoise`, EQ/de-ess, gentle compression, 2-pass `-16 LUFS`, `aresample=48000` -> `-4 dBFS` limiter), and verify pronunciation via back-transcription.
2. **Cut Visuals to Speech Cadence:** Run `python scripts/video_director.py audio-beats --input out/vo_master.wav --mode cadence --fps 30 --output out/cadence.json` to map real phrase pauses and emphatic peaks instead of forcing artificial musical grids onto human speech.
3. **Accent, Never Compete:** Place SFX cleanly on visual cuts and UI interactions—never bury spoken consonants under loud whooshes.

### Mode 2 — `sfx-only` (Motion-Only Commercial — Zero VO, Zero Music)
*When both narration and music are banned, **sound design + visual rhythm + silence** create the entire emotional momentum:*
- **Establish Tactile Signature:** Match diegetic sounds to the product world (e.g., for a POS spot: crisp barcode scan blip, subtle drawer latch, thermal receipt zip, solid button tap, clean confirm pop—all single percussive/mechanical tones, **zero melodies or musical chords**).
- **Frame-Accurate Sync Rules:**
  - `whoosh` / transition swipe -> starts **2 frames (`~66ms`) BEFORE** the visual cut so its peak hits the exact cut frame.
  - `impact` / sub-thud -> exact downbeat of hero headline slam or clean-slate pivot (`-4 to -6 dBFS` peak).
  - `riser` -> non-musical filtered air swell that **cuts cleanly on the exact reveal frame** (never trails past).
  - `click` / `pop` / `tick` -> exact frame of cursor press, toggle flip, or badge reveal (`-8 to -12 dB` under impacts).
- **Avoid SFX Spam:** Cap active cues to **1–2 focal sounds per second**. Never attach a whoosh to every sub-bullet—let supporting elements arrive silently so focal hits carry weight.
- **Use Silence as Punch:** Insert a `0.30–0.45s` quiet breath right before the hero product reveal or final brand lockup.

### Mode 3 — `silent` (Mute-First / Kiosk / Feed Autoplay)
- Visual hierarchy and kinetic copy must pass the **Silent Reading-Time Formula** (`>= 0.35s/word + 0.8s`) and tell the full story at 0% volume. Pass `--allow-silent` to `qa-check` ONLY when a silent video was explicitly requested.

---

## Part D: Broadcast Loudness Proof & Licensing Gate

Measure the **final exported `.mp4`** via `video_director.py qa-check` (AAC encoding adds `+0.5 to +1.5 dB` inter-sample peaks over pre-mux WAVs):
- **Integrated Loudness:** **`-16.0 LUFS` (`-18.0` to `-14.0 LUFS`)**
- **True Peak:** **`<= -4.0 dBFS` target** (hard fail `> -1.0 dBFS`)
- **Mono Collapse Check:** Verified automatically by `qa-check` (`-ac 1 -af ebur128=peak=true`) so phone single-speakers never lose vocal/SFX energy from phase cancellation.
- **Commercial Rights Gate & External Local SFX Registry:**
  - **CC0 (Freesound CC0, Kenney, `sound-effects` default kit):** Cleared for commercial ads and safe to bundle; log in `CREDITS.txt`.
  - **Mixkit Free License / Commercial Personal SFX Packs (Artlist, Motion Array, Pixabay):** Keep **strictly outside the git repo** in a local folder with its own `manifest.json` and register it in the user-local registry (`~/.gemini/config/video-director/sfx_libraries.json`, override via `VIDEO_DIRECTOR_SFX_REGISTRY`) using `python scripts/video_director.py sfx --register <id> --manifest <path>`. Never commit or bundle non-CC0 audio into skill repos or templates.
  - **Zero-Music & Commercial Query Filter:** Query registered libraries with `python scripts/video_director.py sfx --category <cat> --commercial-only`. Musical/drum/synth files (`blocked_musical`) are permanently excluded by `sfx_library.py`; unverified/YouTube-rip and `review_required` assets are excluded unless explicitly audited.
  - **CC-BY-NC / Unverified / YouTube Rips:** Strictly blocked for paid/commercial deliverables.
- **5 Human-Listen Timestamps:** Hand the Owner the 5 riskiest audio moments (hook impact, loudest SFX peak, tightest speech-to-SFX seam, silence-to-reveal drop, CTA end-card settle) for quick headphone verification.
