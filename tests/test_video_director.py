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
            "01-commercial-ad-strategy.md",
            "02-reels-shorts-safezones.md",
            "03-motion-graphics-craft.md",
            "04-arabic-bilingual-motion.md",
            "05-talking-head-and-sound.md",
            "06-batch-ab-and-qa.md",
        ]
        for r in refs:
            self.assertTrue((skill_root / "references" / r).is_file(), f"Missing reference {r}")
        self.assertTrue((skill_root / "templates" / "ab-variants.sample.csv").is_file())
        self.assertTrue((skill_root / "templates" / "beat-sheet.schema.json").is_file())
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


if __name__ == "__main__":
    unittest.main()
