#!/usr/bin/env python3
"""
Purpose: Deterministic unit tests for scripts/video_director.py and skills/video-director/.
Reused In: python D:/Skills/.agents/scripts/agent_os.py test
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = WORKSPACE_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import video_director  # noqa: E402


class TestVideoDirectorCLI(unittest.TestCase):
    def test_specs_universal_9x16_and_svg_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "specs.json"
            out_svg = Path(tmp) / "safezone.svg"
            rc = video_director.main([
                "specs", "--platform", "universal-9x16",
                "--output", str(out_json),
                "--svg-guide", str(out_svg),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["width"], 1080)
            self.assertEqual(data["height"], 1920)
            self.assertEqual(data["safe_zone"]["x"], 60)
            self.assertEqual(data["safe_zone"]["y"], 250)
            self.assertEqual(data["safe_zone"]["width"], 860)
            self.assertEqual(data["safe_zone"]["height"], 1190)
            svg_text = out_svg.read_text(encoding="utf-8")
            self.assertIn("<svg", svg_text)
            self.assertIn("SAFE ZONE (universal-9x16): 860x1190", svg_text)

    def test_specs_all_rejects_svg_guide(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = video_director.main([
                "specs", "--platform", "all",
                "--output", str(Path(tmp) / "all.json"),
                "--svg-guide", str(Path(tmp) / "bad.svg"),
            ])
            self.assertEqual(rc, 1)

    def test_beat_grid_math_128bpm(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "grid.json"
            rc = video_director.main([
                "beat-grid", "--bpm", "128", "--duration", "15",
                "--fps", "30", "--beats-per-scene", "4",
                "--output", str(out_json),
            ])
            self.assertEqual(rc, 0)
            grid = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(grid["total_frames"], 450)
            self.assertAlmostEqual(grid["beat_interval_sec"], 0.4688, places=3)
            self.assertEqual(grid["beats"][0]["frame"], 0)
            self.assertGreaterEqual(len(grid["scene_slots"]), 8)
            self.assertAlmostEqual(grid["scene_slots"][-1]["end_sec"], 15.0, places=3)

    def test_beat_grid_rejects_non_positive_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = video_director.main([
                "beat-grid", "--bpm", "0", "--duration", "15",
                "--fps", "30", "--beats-per-scene", "4",
                "--output", str(Path(tmp) / "bad.json"),
            ])
            self.assertEqual(rc, 1)

    def test_brief_init_bilingual_includes_rtl_guardrails(self):
        with tempfile.TemporaryDirectory() as tmp:
            rc = video_director.main([
                "brief-init", "--title", "SaaS Launch Reel",
                "--format", "reel", "--platform", "reels",
                "--locale", "bilingual", "--duration", "15",
                "--output", tmp,
            ])
            self.assertEqual(rc, 0)
            brief = json.loads((Path(tmp) / "creative_brief.json").read_text(encoding="utf-8"))
            beat_sheet = json.loads((Path(tmp) / "beat_sheet.json").read_text(encoding="utf-8"))
            self.assertEqual(brief["text_direction"], "mixed-rtl-ltr")
            self.assertGreaterEqual(len(brief["rtl_guardrails"]), 3)
            self.assertEqual(beat_sheet["scenes"][0]["role"], "hook")
            self.assertEqual(beat_sheet["scenes"][-1]["role"], "cta_endcard")

    def test_ab_matrix_sample_csv_detects_arabic_bidi(self):
        sample_csv = WORKSPACE_ROOT / "skills" / "video-director" / "templates" / "ab-variants.sample.csv"
        self.assertTrue(sample_csv.is_file())
        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "manifest.json"
            rc = video_director.main([
                "ab-matrix", "--csv", str(sample_csv),
                "--output", str(out_json),
            ])
            self.assertEqual(rc, 0)
            manifest = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(manifest["total_variants"], 5)
            ar_var = next(v for v in manifest["variants"] if v["variant_id"] == "v04_hook_speed_ar_9x16")
            self.assertEqual(ar_var["dir"], "rtl")
            self.assertTrue(ar_var["arabic_shaping_guard"])
            self.assertIn("example.com", ar_var["bidi_tokens_detected"])
            # Single-variable EN 9:16 hook test should NOT trigger multi-variable confounding warning
            self.assertFalse(any("A/B Hygiene | en 9:16" in w for w in manifest["warnings"]))

    def test_ab_matrix_warns_on_confounded_test_and_rejects_duplicate_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            confounded_csv = Path(tmp) / "confounded.csv"
            confounded_csv.write_text(
                "variant_id,hook,body,cta,locale,aspect\n"
                "v1,Hook A,Body A,CTA A,en,9:16\n"
                "v2,Hook B,Body B,CTA B,en,9:16\n",
                encoding="utf-8",
            )
            out_json = Path(tmp) / "confounded.json"
            rc = video_director.main(["ab-matrix", "--csv", str(confounded_csv), "--output", str(out_json)])
            self.assertEqual(rc, 0)
            manifest = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertTrue(any("Multiple copy variables changed together" in w for w in manifest["warnings"]))

            dup_csv = Path(tmp) / "dup.csv"
            dup_csv.write_text(
                "variant_id,hook,body,cta,locale,aspect\n"
                "v1,Hook A,Body A,CTA A,en,9:16\n"
                "v1,Hook B,Body A,CTA A,en,9:16\n",
                encoding="utf-8",
            )
            rc_dup = video_director.main(["ab-matrix", "--csv", str(dup_csv), "--output", str(Path(tmp) / "dup.json")])
            self.assertEqual(rc_dup, 1)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
    def test_qa_check_pass_and_fail_on_real_mp4(self):
        ffmpeg = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as tmp:
            good_mp4 = Path(tmp) / "good_reels.mp4"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=#111114:s=1080x1920:r=30:d=1",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=1",
                    "-af", "volume=-13dB",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    str(good_mp4),
                ],
                check=True,
                timeout=30,
            )
            good_report = Path(tmp) / "good_report.json"
            rc_good = video_director.main([
                "qa-check", "--input", str(good_mp4),
                "--platform", "reels", "--output", str(good_report),
            ])
            self.assertEqual(rc_good, 0)
            rep = json.loads(good_report.read_text(encoding="utf-8"))
            self.assertIn(rep["status"], ("PASS", "WARN"))
            self.assertEqual(rep["metrics"]["width"], 1080)
            self.assertEqual(rep["metrics"]["height"], 1920)
            self.assertEqual(rep["metrics"]["pix_fmt"], "yuv420p")
            self.assertIsNotNone(rep["metrics"]["integrated_lufs"])

            bad_mp4 = Path(tmp) / "bad_reels.mp4"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=black:s=640x480:r=30:d=1",
                    "-c:v", "libx264", "-pix_fmt", "yuv444p",
                    str(bad_mp4),
                ],
                check=True,
                timeout=30,
            )
            bad_report = Path(tmp) / "bad_report.json"
            rc_bad = video_director.main([
                "qa-check", "--input", str(bad_mp4),
                "--platform", "reels", "--output", str(bad_report),
            ])
            self.assertEqual(rc_bad, 1)
            brep = json.loads(bad_report.read_text(encoding="utf-8"))
            self.assertEqual(brep["status"], "FAIL")
            failed_names = {c["check"] for c in brep["checks"] if c["status"] == "FAIL"}
            self.assertIn("resolution", failed_names)
            self.assertIn("pixel_format", failed_names)

    def test_video_director_skill_structure_complete(self):
        skill_root = WORKSPACE_ROOT / "skills" / "video-director"
        self.assertTrue((skill_root / "SKILL.md").is_file())
        refs = [
            "00-creative-intake-interview.md",
            "01-commercial-ad-strategy.md",
            "02-reels-shorts-safezones.md",
            "03-motion-graphics-craft.md",
            "04-arabic-bilingual-motion.md",
            "05-talking-head-and-sound.md",
            "06-batch-ab-and-qa.md",
            "07-shot-recipe-catalog.md",
            "08-art-styles-and-explainers.md",
            "09-generative-video-and-images.md",
            "10-image-and-thumbnail-craft.md",
            "11-human-voiceover-and-pronunciation.md",
        ]
        for r in refs:
            self.assertTrue((skill_root / "references" / r).is_file(), f"Missing reference {r}")
        self.assertTrue((skill_root / "templates" / "ab-variants.sample.csv").is_file())
        self.assertTrue((skill_root / "templates" / "beat-sheet.schema.json").is_file())
        self.assertTrue((skill_root / "templates" / "pronunciation-map.sample.json").is_file())
        brand_kit_path = skill_root / "templates" / "brand-kit.sample.json"
        self.assertTrue(brand_kit_path.is_file())
        brand_kit = json.loads(brand_kit_path.read_text(encoding="utf-8"))
        self.assertIn("audience_presets", brand_kit)
        self.assertTrue((WORKSPACE_ROOT / "agents" / "video-director.md").is_file())
        self.assertNotIn("D:\\Skills\\.agents", (skill_root / "SKILL.md").read_text(encoding="utf-8"))

    def test_bundled_companion_skills_and_docs_present(self):
        for rel in (
            "README.md",
            "LICENSE",
            "THIRD_PARTY_LICENSES.md",
            "skills/remotion-best-practices/SKILL.md",
            "skills/remotion-captions/SKILL.md",
            "skills/ffmpeg-skill/SKILL.md",
            "skills/ffmpeg-skill/scripts/probe.py",
        ):
            self.assertTrue((WORKSPACE_ROOT / rel).is_file(), f"Missing bundled artifact: {rel}")

    def test_storyboard_lint_pass_warn_and_fail_arabic_ligature(self):
        with tempfile.TemporaryDirectory() as tmp:
            clean_sheet = {
                "project_title": "Launch Reel",
                "format": "reel",
                "platform": "reels",
                "aspect": "9:16",
                "locale": "en",
                "fps": 30,
                "duration_sec": 6.0,
                "scenes": [
                    {
                        "scene_id": "S01",
                        "role": "hook",
                        "shot_recipe": "HOOK-SLAM",
                        "start_sec": 0.0,
                        "end_sec": 2.0,
                        "start_frame": 0,
                        "end_frame": 60,
                        "visual_direction": "5-layer mesh + bold masked slam",
                        "camera_move": "Push-in 1.08 -> 1.00",
                        "on_screen_copy": "Ship videos 10x faster",
                        "transition_out": "Accent flood wipe",
                    },
                    {
                        "scene_id": "S02",
                        "role": "solve",
                        "shot_recipe": "UI-25D-FLOAT",
                        "start_sec": 2.0,
                        "end_sec": 4.0,
                        "start_frame": 60,
                        "end_frame": 120,
                        "visual_direction": "2.5D tilted dashboard with cursor arc",
                        "camera_move": "Tilt glide rotateY -8deg",
                        "on_screen_copy": "One CSV makes 10 ads",
                        "transition_out": "Card-to-canvas match cut",
                    },
                    {
                        "scene_id": "S03",
                        "role": "cta_endcard",
                        "shot_recipe": "CTA-BRAND-LOCKUP",
                        "start_sec": 4.0,
                        "end_sec": 6.0,
                        "start_frame": 120,
                        "end_frame": 180,
                        "visual_direction": "Logo lockup + CTA pill inside safe box",
                        "camera_move": "Editorial settle",
                        "on_screen_copy": "Try it free today",
                        "transition_out": "End hold 2.0s",
                    },
                ],
            }
            clean_path = Path(tmp) / "clean.json"
            clean_path.write_text(json.dumps(clean_sheet), encoding="utf-8")
            clean_out = Path(tmp) / "clean_lint.json"
            rc_clean = video_director.main([
                "storyboard-lint", "--input", str(clean_path), "--output", str(clean_out),
            ])
            self.assertEqual(rc_clean, 0)
            clean_rep = json.loads(clean_out.read_text(encoding="utf-8"))
            self.assertEqual(clean_rep["status"], "PASS")

            # Beat-drift warning check (beats at 0.0, 0.5, 1.0 ... vs cut at 2.15s)
            beats_path = Path(tmp) / "beats.json"
            beats_path.write_text(
                json.dumps({"beats": [{"time_sec": i * 0.5} for i in range(13)]}),
                encoding="utf-8",
            )
            drifted = json.loads(json.dumps(clean_sheet))
            drifted["scenes"][0]["end_sec"] = 2.15
            drifted["scenes"][0]["end_frame"] = 65
            drifted["scenes"][1]["start_sec"] = 2.15
            drifted["scenes"][1]["start_frame"] = 65
            drifted_path = Path(tmp) / "drifted.json"
            drifted_path.write_text(json.dumps(drifted), encoding="utf-8")
            drift_out = Path(tmp) / "drift_lint.json"
            rc_drift = video_director.main([
                "storyboard-lint", "--input", str(drifted_path),
                "--beats", str(beats_path), "--output", str(drift_out),
            ])
            self.assertEqual(rc_drift, 0)
            drift_rep = json.loads(drift_out.read_text(encoding="utf-8"))
            self.assertEqual(drift_rep["status"], "WARN")
            self.assertTrue(any("Beat alignment drift" in w for w in drift_rep["warnings"]))

            # Fail check: Arabic letter-by-letter + 2 banned crossfades
            bad_ar = json.loads(json.dumps(clean_sheet))
            bad_ar["locale"] = "ar"
            bad_ar["scenes"][0]["on_screen_copy"] = "أسرع مونتاج إعلاني"
            bad_ar["scenes"][0]["visual_direction"] = "Animate text letter-by-letter reveal"
            bad_ar["scenes"][0]["transition_out"] = "crossfade"
            bad_ar["scenes"][1]["transition_out"] = "fade"
            bad_path = Path(tmp) / "bad_ar.json"
            bad_path.write_text(json.dumps(bad_ar, ensure_ascii=False), encoding="utf-8")
            bad_out = Path(tmp) / "bad_lint.json"
            rc_bad = video_director.main([
                "storyboard-lint", "--input", str(bad_path), "--output", str(bad_out),
            ])
            self.assertEqual(rc_bad, 1)
            bad_rep = json.loads(bad_out.read_text(encoding="utf-8"))
            self.assertEqual(bad_rep["status"], "FAIL")
            self.assertTrue(any("ligatures" in e for e in bad_rep["errors"]))
            self.assertTrue(any("Anti-PPT Gate" in e for e in bad_rep["errors"]))

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
    def test_audio_beats_ffmpeg_fallback_on_generated_wav(self):
        ffmpeg = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as tmp:
            wav_path = Path(tmp) / "pulse_120bpm.wav"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi",
                    "-i", "aevalsrc='0.75*sin(2*PI*180*t)*exp(-18*mod(t\\,0.5))':s=22050:d=4",
                    str(wav_path),
                ],
                check=True,
                timeout=30,
            )
            out_json = Path(tmp) / "audio_beats.json"
            rc = video_director.main([
                "audio-beats", "--input", str(wav_path),
                "--engine", "ffmpeg", "--fps", "30", "--beats-per-scene", "4",
                "--output", str(out_json),
            ])
            self.assertEqual(rc, 0)
            data = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(data["engine"], "ffmpeg-pcm-fallback")
            self.assertGreaterEqual(data["bpm"], 70.0)
            self.assertLessEqual(data["bpm"], 180.0)
            self.assertAlmostEqual(data["bpm"], 120.0, delta=6.0)
            self.assertGreaterEqual(len(data["beats"]), 6)
            self.assertGreaterEqual(len(data["scene_slots"]), 2)

    def test_align_captions_from_whisperx_json_and_srt_with_arabic_bidi(self):
        with tempfile.TemporaryDirectory() as tmp:
            wx_payload = {
                "language": "ar",
                "segments": [
                    {
                        "start": 0.0,
                        "end": 1.6,
                        "speaker": "SPEAKER_00",
                        "words": [
                            {"word": "مرحبا", "start": 0.05, "end": 0.4, "score": 0.94},
                            {"word": "بكم", "start": 0.42, "end": 0.78, "score": 0.91},
                            {"word": "في", "start": 0.8, "end": 1.0, "score": 0.96},
                            {"word": "API", "start": 1.02, "end": 1.5, "score": 0.89},
                        ],
                    }
                ],
            }
            wx_path = Path(tmp) / "whisperx.json"
            wx_path.write_text(json.dumps(wx_payload, ensure_ascii=False), encoding="utf-8")
            out_json = Path(tmp) / "aligned.json"
            rem_json = Path(tmp) / "remotion_captions.json"
            rc = video_director.main([
                "align-captions",
                "--from-whisperx", str(wx_path),
                "--words-per-page", "2",
                "--output", str(out_json),
                "--remotion-out", str(rem_json),
            ])
            self.assertEqual(rc, 0)
            aligned = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertEqual(aligned["dir"], "rtl")
            self.assertTrue(aligned["has_arabic"])
            self.assertIn("API", aligned["bidi_tokens_detected"])
            self.assertEqual(aligned["total_tokens"], 4)
            self.assertEqual(aligned["total_pages"], 2)
            self.assertEqual(aligned["caption_pages"][0]["speaker"], "SPEAKER_00")

            rem_caps = json.loads(rem_json.read_text(encoding="utf-8"))
            self.assertEqual(len(rem_caps), 4)
            self.assertEqual(rem_caps[0]["text"], "مرحبا")
            self.assertEqual(rem_caps[1]["text"], " بكم")
            self.assertIn("startMs", rem_caps[0])
            self.assertIn("endMs", rem_caps[0])
            self.assertIn("timestampMs", rem_caps[0])

            srt_path = Path(tmp) / "sample.srt"
            srt_path.write_text(
                "1\n00:00:00,000 --> 00:00:01,500\n<i>Ship faster</i> today!\n\n"
                "2\n00:00:01,600 --> 00:00:03,000\nZero manual edits\n",
                encoding="utf-8",
            )
            srt_out = Path(tmp) / "srt_aligned.json"
            rc_srt = video_director.main([
                "align-captions", "--from-srt", str(srt_path), "--output", str(srt_out),
            ])
            self.assertEqual(rc_srt, 0)
            srt_rep = json.loads(srt_out.read_text(encoding="utf-8"))
            self.assertEqual(srt_rep["dir"], "ltr")
            self.assertEqual(srt_rep["total_tokens"], 6)
            self.assertGreaterEqual(srt_rep["total_pages"], 2)

    def test_align_captions_missing_whisperx_graceful_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            dummy_media = Path(tmp) / "clip.mp4"
            dummy_media.write_bytes(b"not-a-real-mp4")
            out_json = Path(tmp) / "out.json"
            rc = video_director.main([
                "align-captions",
                "--input", str(dummy_media),
                "--whisperx-cmd", "nonexistent_whisperx_bin_xyz",
                "--output", str(out_json),
            ])
            self.assertEqual(rc, 1)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
    def test_contact_sheet_generates_annotated_png_and_report(self):
        ffmpeg = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as tmp:
            mp4_path = Path(tmp) / "reel.mp4"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=#181820:s=1080x1920:r=30:d=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    str(mp4_path),
                ],
                check=True,
                timeout=30,
            )
            out_png = Path(tmp) / "qa_sheet.png"
            out_json = Path(tmp) / "qa_sheet.json"
            rc = video_director.main([
                "contact-sheet",
                "--input", str(mp4_path),
                "--platform", "universal-9x16",
                "--output", str(out_png),
                "--report", str(out_json),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out_png.is_file())
            self.assertTrue(out_png.read_bytes().startswith(b"\x89PNG"))
            rep = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertTrue(rep["safe_zone_drawn"])
            self.assertEqual(len(rep["timestamps_sec"]), 6)
            self.assertEqual(rep["scaled_safe_zone"]["width"], 860)

    def test_voice_prep_expands_pronunciation_and_flags_arabic_tashkeel(self):
        pmap_path = WORKSPACE_ROOT / "skills" / "video-director" / "templates" / "pronunciation-map.sample.json"
        bkit_path = WORKSPACE_ROOT / "skills" / "video-director" / "templates" / "brand-kit.sample.json"
        with tempfile.TemporaryDirectory() as tmp:
            # Arabic-majority bilingual script -> uses Arabic spoken units & Arabic pronunciation map entries
            out_ar = Path(tmp) / "voice_pack_ar"
            rc_ar = video_director.main([
                "voice-prep",
                "--text", "جرّب منصة DigAge API الآن بسعر $49 وخصم 25% عبر example.com",
                "--pronunciation-map", str(pmap_path),
                "--locale", "bilingual",
                "--dialect", "gulf",
                "--duration", "8",
                "--output", str(out_ar),
            ])
            self.assertEqual(rc_ar, 0)
            display_ar = (out_ar / "display_script.txt").read_text(encoding="utf-8")
            tts_ar = (out_ar / "tts_script.txt").read_text(encoding="utf-8")
            pack_ar = json.loads((out_ar / "voice_pack.json").read_text(encoding="utf-8"))
            self.assertIn("DigAge API", display_ar)
            self.assertIn("ديج إيج", tts_ar)
            self.assertIn("إيه بي آي", tts_ar)
            self.assertIn("49 دولار", tts_ar)
            self.assertIn("25 بالمئة", tts_ar)
            self.assertTrue(any("Tashkeel" in w for w in pack_ar["warnings"]))
            self.assertIn("gemini_tts", pack_ar["workflows"])
            self.assertIn("studio_elevenlabs", pack_ar["workflows"])
            self.assertIn("real_human_recording", pack_ar["workflows"])

            # English-majority script with --brand-kit auto-loading pronunciation_map_path
            out_en = Path(tmp) / "voice_pack_en"
            rc_en = video_director.main([
                "voice-prep",
                "--text", "Try DigAge API for $49 and save 25% today.",
                "--brand-kit", str(bkit_path),
                "--locale", "en",
                "--output", str(out_en),
            ])
            self.assertEqual(rc_en, 0)
            tts_en = (out_en / "tts_script.txt").read_text(encoding="utf-8")
            self.assertIn("Dig-Age", tts_en)
            self.assertIn("A-P-I", tts_en)
            self.assertIn("49 dollars", tts_en)
            self.assertIn("25 percent", tts_en)

    @unittest.skipUnless(shutil.which("ffmpeg"), "FFmpeg required")
    def test_vocal_master_single_and_multitake_crossfade_with_music_ducking(self):
        ffmpeg = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as tmp:
            take1 = Path(tmp) / "take1.wav"
            take2 = Path(tmp) / "take2.wav"
            music = Path(tmp) / "music.wav"
            for p, freq in ((take1, 220), (take2, 260)):
                subprocess.run(
                    [
                        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                        "-f", "lavfi", "-i", f"sine=frequency={freq}:sample_rate=48000:duration=1",
                        "-af", "volume=-10dB",
                        str(p),
                    ],
                    check=True,
                    timeout=30,
                )
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "sine=frequency=110:sample_rate=48000:duration=2.5",
                    "-af", "volume=-14dB",
                    str(music),
                ],
                check=True,
                timeout=30,
            )
            out_wav = Path(tmp) / "mastered.wav"
            out_rep = Path(tmp) / "master_report.json"
            rc = video_director.main([
                "vocal-master",
                "--input", str(take1), str(take2),
                "--music", str(music),
                "--denoise",
                "--crossfade-sec", "0.045",
                "--output", str(out_wav),
                "--report", str(out_rep),
            ])
            self.assertEqual(rc, 0)
            self.assertTrue(out_wav.is_file())
            self.assertGreater(out_wav.stat().st_size, 1000)
            rep = json.loads(out_rep.read_text(encoding="utf-8"))
            self.assertEqual(rep["take_count"], 2)
            self.assertTrue(rep["denoise_applied"])
            self.assertIsNotNone(rep["metrics"]["integrated_lufs"])
            self.assertIsNotNone(rep["metrics"]["true_peak_dbfs"])
            self.assertLessEqual(rep["metrics"]["true_peak_dbfs"], -3.0)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/FFprobe required")
    def test_qa_check_detects_black_and_frozen_slide_slop(self):
        ffmpeg = shutil.which("ffmpeg")
        with tempfile.TemporaryDirectory() as tmp:
            frozen_mp4 = Path(tmp) / "frozen_slide.mp4"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=#223344:s=1080x1920:r=30:d=3.5",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=3.5",
                    "-af", "volume=-13dB",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    str(frozen_mp4),
                ],
                check=True,
                timeout=30,
            )
            frozen_rep_path = Path(tmp) / "frozen_report.json"
            rc_frozen = video_director.main([
                "qa-check", "--input", str(frozen_mp4), "--platform", "reels", "--output", str(frozen_rep_path),
            ])
            self.assertEqual(rc_frozen, 0)
            frep = json.loads(frozen_rep_path.read_text(encoding="utf-8"))
            frozen_chk = next(c for c in frep["checks"] if c["check"] == "frozen_slides")
            self.assertEqual(frozen_chk["status"], "WARN")
            self.assertGreaterEqual(len(frep["metrics"]["freeze_segments"]), 1)

            black_mp4 = Path(tmp) / "black_gap.mp4"
            subprocess.run(
                [
                    ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
                    "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=30:d=1.0",
                    "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=1.0",
                    "-af", "volume=-13dB",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "48000", "-b:a", "192k",
                    str(black_mp4),
                ],
                check=True,
                timeout=30,
            )
            black_rep_path = Path(tmp) / "black_report.json"
            rc_black = video_director.main([
                "qa-check", "--input", str(black_mp4), "--platform", "reels", "--output", str(black_rep_path),
            ])
            self.assertEqual(rc_black, 0)
            brep = json.loads(black_rep_path.read_text(encoding="utf-8"))
            black_chk = next(c for c in brep["checks"] if c["check"] == "black_frames")
            self.assertEqual(black_chk["status"], "WARN")
            self.assertGreaterEqual(len(brep["metrics"]["black_segments"]), 1)

    def test_doctor_reports_runtime_readiness(self):
        with tempfile.TemporaryDirectory() as tmp:
            out_json = Path(tmp) / "doctor.json"
            rc = video_director.main(["doctor", "--output", str(out_json)])
            rep = json.loads(out_json.read_text(encoding="utf-8"))
            self.assertIn("binaries", rep)
            self.assertIn("optional_python", rep)
            self.assertIn("gemini_api_auth", rep)
            if rep["core_ready"]:
                self.assertEqual(rc, 0)
            else:
                self.assertEqual(rc, 1)

    def test_brief_init_with_brand_kit_has_zero_variety_warnings(self):
        bkit_path = WORKSPACE_ROOT / "skills" / "video-director" / "templates" / "brand-kit.sample.json"
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "proj"
            rc = video_director.main([
                "brief-init",
                "--title", "Brand Launch Reel",
                "--format", "reel",
                "--platform", "reels",
                "--locale", "en",
                "--duration", "15",
                "--brand-kit", str(bkit_path),
                "--audience", "users",
                "--output", str(out_dir),
            ])
            self.assertEqual(rc, 0)
            brief = json.loads((out_dir / "creative_brief.json").read_text(encoding="utf-8"))
            self.assertEqual(brief["brand_kit"]["system_name"], "Example System")
            self.assertEqual(brief["brand_kit"]["audience_preset"], "users")

            beat_path = out_dir / "beat_sheet.json"
            sheet = json.loads(beat_path.read_text(encoding="utf-8"))
            for i, s in enumerate(sheet["scenes"]):
                s["visual_direction"] = f"5-layer scene {i + 1}"
                s["on_screen_copy"] = f"Scene {i + 1} copy"
            beat_path.write_text(json.dumps(sheet), encoding="utf-8")

            lint_out = Path(tmp) / "lint.json"
            rc_lint = video_director.main([
                "storyboard-lint", "--input", str(beat_path), "--output", str(lint_out),
            ])
            self.assertEqual(rc_lint, 0)
            lint_rep = json.loads(lint_out.read_text(encoding="utf-8"))
            self.assertEqual(lint_rep["status"], "PASS")
            self.assertEqual(lint_rep["warnings"], [])

    def test_no_stale_conflicts_and_scripts_under_500_lines(self):
        for py_file in (WORKSPACE_ROOT / "scripts").glob("*.py"):
            line_count = len(py_file.read_text(encoding="utf-8").splitlines())
            self.assertLess(line_count, 500, f"{py_file.name} exceeded 500-line ceiling ({line_count} lines)")

        banned = ("reframe.py", "alimiter=limit=-4dB", "never `<Video>`")
        skill_dir = WORKSPACE_ROOT / "skills" / "video-director"
        for md_file in list(skill_dir.glob("*.md")) + list((skill_dir / "references").glob("*.md")):
            txt = md_file.read_text(encoding="utf-8")
            for b in banned:
                self.assertNotIn(b, txt, f"Stale conflict '{b}' found in {md_file.name}")
        for py_file in (WORKSPACE_ROOT / "scripts").glob("*.py"):
            txt = py_file.read_text(encoding="utf-8")
            self.assertNotIn("alimiter=limit=-4dB", txt, f"Stale alimiter syntax in {py_file.name}")


if __name__ == "__main__":
    unittest.main()
