# 11 — Human-Grade Voiceover, Zero-Cut Flow & Real Pronunciation

> Load this playbook for EVERY project with spoken narration (Arabic, English, or bilingual). Eliminates robotic AI cadences, harsh scene-to-scene splices, and mangled brand/number pronunciation across **all 3 production workflows**.

---

## 1. Why AI Audio Sounds Fake (And the 4 Fixes)

1. **Scene-by-Scene TTS Calls = Audible Cuts:** Generating 6 separate TTS clips for 6 scenes shifts pitch, cadence, energy, and noise floor at every cut.
   - **Fix:** Always generate or record the **entire script in ONE continuous single take** (`Single-Take Master Track First`), align timestamps (`align-captions`), and cut video scenes to the voice!
2. **Written Copy ≠ Spoken Phonetics:** `API`, `SaaS`, `DigAge`, `$49/mo`, and unvocalized Arabic (`بدون تشكيل`) cause engines to guess wrong vowels or spell/pronounce awkwardly.
   - **Fix:** Run `video_director.py voice-prep` to keep clean `display_script.txt` for visuals while building phonetic `tts_script.txt` with `pronunciation-map.json` + **Full Arabic Tashkeel (`تشكيل كامل`)**.
3. **Sterile `0.00s` Digital Silence:** Hard-muting gaps between sentences sounds unnatural and choppy.
   - **Fix:** Preserve `0.12s–0.22s` natural breaths and continuous low room tone; bridge any retake patch with `30–60ms` equal-power `acrossfade` via `vocal-master`.
4. **Radio-Announcer Writing:** Long nested clauses force fast, flat delivery.
   - **Fix:** Write in **5–11 word spoken bursts** with natural contractions (`you'll`, `don't`), comma pauses, and conversational emphasis cues.

---

## 2. Step-by-Step Pipeline (`voice-prep` → Synthesis/Record → `vocal-master` → Pronunciation QA)

### Step 1 — Run `voice-prep` Before Recording or Synthesizing
```powershell
python scripts/video_director.py voice-prep `
  --beat-sheet out/project/beat_sheet.json `
  --pronunciation-map skills/video-director/templates/pronunciation-map.sample.json `
  --locale bilingual `
  --dialect gulf `
  --duration 20 `
  --output out/voice_pack
```
Inspect `out/voice_pack/voice_pack.json`:
- Fix any **Arabic Tashkeel warning** (`< 25%` diacritics) by fully vocalizing `tts_script.txt` (especially verb endings, `فَتْحَة/ضَمَّة/كَسْرَة`, and `شَدَّة`) and locking the dialect (`msa`, `gulf`, `egyptian`, or `levantine`).
- Fix any **unmapped Latin/acronym warning** by adding exact phonetic spellings to `pronunciation_map.json`.
- Fix any **WPM pace warning** (`> 12%` over target duration) before synthesis so the voice never rushes.

---

## 3. All 3 Supported Voiceover Workflows

### Workflow A — Single-Take AI TTS (`gemini-api tts` / `invideo`)
*(Use when no human mic recording is available)*
1. Pass the **entire `tts_script.txt` in a single call** (never split per scene):
   ```powershell
   gemini-api tts -f out/voice_pack/tts_script.txt -m gemini-3.8-flash-tts --voice Kore --out out/vo_raw.wav
   ```
   *(Pre-pend or pass the `acting_direction` from `voice_pack.json`: close-mic warm studio tone, conversational pacing, natural breath pauses.)*
2. Master with `vocal-master` (`--music` optional) to lock `-16 LUFS` & smooth dynamic warmth.

### Workflow B — Real Human Voice First *(Highest Trust & Conversion)*
1. Record in one continuous take (`~15cm` off-axis, include 3 seconds of quiet room tone at the start; if you flub a line, pause 1 second and repeat the whole sentence—don't stop recording!).
2. Trim dead air (`ffmpeg-skill`) leaving `0.12s–0.22s` breaths, or pass clean retake segments into `vocal-master`:
   ```powershell
   python scripts/video_director.py vocal-master `
     --input out/take1.wav out/take2.wav `
     --music out/bed.mp3 `
     --denoise `
     --crossfade-sec 0.045 `
     --output out/vo_master.wav `
     --report out/vo_master_report.json
   ```
   `vocal-master` stitches takes with `45ms` equal-power `acrossfade`, applies `80Hz` high-pass, FFT denoise, `3kHz` presence boost, `6.5kHz` de-ess, `2.5:1` gentle compression, `sidechaincompress` music ducking (`150ms` attack / `300ms` release), `-16 LUFS` loudness normalization, and `-4 dBFS` true-peak limiting.

### Workflow C — External Studio / ElevenLabs Script Export
When the Owner records with a voice actor or pastes into ElevenLabs / studio tools:
- Hand over `out/voice_pack/tts_script.txt` + `out/voice_pack/voice_pack.json` (`acting_direction`, `recommended_settings`: Stability `0.42–0.55`, Similarity `0.75`, Style `0.25–0.40`, single continuous pass).
- Once the `.wav`/`.mp3` comes back, pass it through `vocal-master` + `align-captions` so video timing locks to the real audio.

---

## 4. Mandatory Back-Transcription Pronunciation QA Gate

Never assume a TTS engine pronounced brand names or Arabic words correctly:
1. Run transcription on the generated `vo_raw.wav` (`align-captions --input out/vo_raw.wav` via WhisperX, or `gemini-api transcribe -i out/vo_raw.wav --format json`).
2. Compare the transcribed words against `display_script.txt`.
3. If any brand name, URL, or Arabic word was misheard/garbled, refine its phonetic spelling in `pronunciation_map.json` / Tashkeel in `tts_script.txt` and regenerate the single take — **never patch a single word with a harsh mid-sentence splice**.
