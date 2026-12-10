#!/usr/bin/env python3
"""
Purpose: Unified CLI router for /video-director (thin dispatcher delegating to
         modular planning, audio, caption, storyboard, QA, and doctor engines).
Reused In: skills/video-director/SKILL.md (standalone or Agent OS)
Key Subcommands: doctor | specs | beat-grid | audio-beats | brief-init | storyboard-lint |
                 voice-prep | vocal-master | align-captions | ab-matrix | contact-sheet | qa-check
"""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

SCRIPTS_ROOT = Path(__file__).resolve().parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from ab_matrix import VALID_LOCALES, cmd_ab_matrix  # noqa: E402
from audio_beats import cmd_audio_beats  # noqa: E402
from captions_align import cmd_align_captions  # noqa: E402
from contact_sheet import cmd_contact_sheet as _run_contact_sheet  # noqa: E402
from doctor import cmd_doctor  # noqa: E402
from planning import (  # noqa: E402
    PLATFORM_SPECS,
    _enrich_spec,
    cmd_beat_grid,
    cmd_brief_init,
    cmd_specs,
    compute_beat_grid,
)
from qa_check import cmd_qa_check  # noqa: E402
from storyboard_lint import cmd_storyboard_lint  # noqa: E402
from vocal_master import cmd_vocal_master  # noqa: E402
from voice_prep import cmd_voice_prep  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video_director.py",
        description="Deterministic CLI helper for /video-director commercial video, Reels, and motion graphics.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check local binaries, optional Python engines, and gemini-api auth status.")
    p_doc.add_argument("--output", help="Optional JSON report path.")
    p_doc.set_defaults(func=cmd_doctor)

    p_specs = sub.add_parser("specs", help="Export platform delivery specs & safe-zone bounds.")
    p_specs.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()) + ["all"])
    p_specs.add_argument("--output", required=True, help="Output JSON file path.")
    p_specs.add_argument("--svg-guide", help="Optional transparent SVG safe-zone visual QA overlay path.")
    p_specs.set_defaults(func=cmd_specs)

    p_grid = sub.add_parser("beat-grid", help="Compute BPM beat timestamps and frame-locked scene slots.")
    p_grid.add_argument("--bpm", type=float, required=True)
    p_grid.add_argument("--duration", type=float, required=True)
    p_grid.add_argument("--fps", type=int, required=True)
    p_grid.add_argument("--beats-per-scene", type=int, required=True)
    p_grid.add_argument("--output", required=True, help="Output JSON file path.")
    p_grid.set_defaults(func=cmd_beat_grid)

    p_brief = sub.add_parser("brief-init", help="Scaffold creative_brief.json and beat_sheet.json.")
    p_brief.add_argument("--title", required=True)
    p_brief.add_argument("--format", required=True, choices=["commercial", "reel", "launch", "talking-head", "ab-batch"])
    p_brief.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_brief.add_argument("--locale", required=True, choices=list(VALID_LOCALES))
    p_brief.add_argument("--duration", type=float, required=True)
    p_brief.add_argument("--bpm", type=float, help="Optional BPM override (default: brand-kit preset or 128/110).")
    p_brief.add_argument("--brand-kit", help="Optional per-system brand_kit.json path.")
    p_brief.add_argument("--audience", choices=["users", "initiatives", "companies"], help="Optional brand-kit audience preset.")
    p_brief.add_argument("--output", required=True, help="Output directory for brief & beat sheet.")
    p_brief.set_defaults(func=cmd_brief_init)

    p_ab = sub.add_parser("ab-matrix", help="Validate CSV A/B ad variants and generate Remotion render manifest.")
    p_ab.add_argument("--csv", required=True, help="Path to variants CSV.")
    p_ab.add_argument("--output", required=True, help="Output manifest JSON path.")
    p_ab.set_defaults(func=lambda a: cmd_ab_matrix(a, _enrich_spec))

    p_qa = sub.add_parser("qa-check", help="Inspect exported MP4/MOV codecs, resolution, pixel format, LUFS, true peak & black/freeze slop.")
    p_qa.add_argument("--input", required=True, help="Path to exported MP4/MOV video.")
    p_qa.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_qa.add_argument("--output", required=True, help="Output QA report JSON path.")
    p_qa.set_defaults(func=lambda a: cmd_qa_check(a, _enrich_spec(a.platform)))

    p_audio = sub.add_parser("audio-beats", help="Analyze real audio/video beats, BPM, and energy drops (librosa or zero-dep FFmpeg PCM fallback).")
    p_audio.add_argument("--input", required=True, help="Input audio or video file.")
    p_audio.add_argument("--fps", type=int, default=30, help="Target timeline FPS (default: 30).")
    p_audio.add_argument("--beats-per-scene", type=int, default=4, help="Beats per scene slot (default: 4).")
    p_audio.add_argument("--engine", default="auto", choices=["auto", "librosa", "ffmpeg"], help="Analysis engine (default: auto).")
    p_audio.add_argument("--output", required=True, help="Output beats JSON path.")
    p_audio.set_defaults(func=cmd_audio_beats)

    p_lint = sub.add_parser("storyboard-lint", help="Run Anti-PPT, timing continuity, Arabic RTL, and beat-alignment lint on beat_sheet.json.")
    p_lint.add_argument("--input", required=True, help="Path to beat_sheet.json.")
    p_lint.add_argument("--beats", help="Optional beat_grid.json or audio_beats.json for cut alignment check.")
    p_lint.add_argument("--output", required=True, help="Output lint report JSON path.")
    p_lint.set_defaults(func=cmd_storyboard_lint)

    p_align = sub.add_parser("align-captions", help="Align captions via WhisperX/SRT into Remotion @remotion/captions JSON with Arabic BiDi checks.")
    align_src = p_align.add_mutually_exclusive_group(required=True)
    align_src.add_argument("--from-whisperx", help="Existing WhisperX JSON transcript file.")
    align_src.add_argument("--from-srt", help="Existing SRT subtitle file.")
    align_src.add_argument("--input", help="Media file to transcribe & align via local `whisperx` CLI.")
    p_align.add_argument("--language", default="auto", help="Language code (e.g. en, ar, auto).")
    p_align.add_argument("--model", default="small", help="WhisperX model size (default: small).")
    p_align.add_argument("--compute-type", default="int8", help="WhisperX compute type (default: int8).")
    p_align.add_argument("--diarize", action="store_true", help="Enable speaker diarization in WhisperX.")
    p_align.add_argument("--words-per-page", type=int, default=3, help="Target words per mobile caption page (default: 3).")
    p_align.add_argument("--whisperx-cmd", default="whisperx", help="WhisperX CLI executable name/path.")
    p_align.add_argument("--output", required=True, help="Output full caption alignment JSON path.")
    p_align.add_argument("--remotion-out", help="Optional output path for raw Remotion Caption[] JSON array.")
    p_align.set_defaults(func=cmd_align_captions)

    p_cs = sub.add_parser("contact-sheet", help="Extract a visual QA PNG contact sheet with platform safe-zone danger margins burned on top.")
    p_cs.add_argument("--input", required=True, help="Path to rendered MP4/MOV video.")
    p_cs.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_cs.add_argument("--output", required=True, help="Output PNG contact-sheet path.")
    p_cs.add_argument("--report", help="Optional output JSON metadata path.")
    p_cs.add_argument("--cols", type=int, default=3, help="Grid columns (default: 3).")
    p_cs.add_argument("--rows", type=int, default=2, help="Grid rows (default: 2).")
    p_cs.add_argument("--tile-width", type=int, default=360, help="Tile width in pixels (default: 360).")
    p_cs.add_argument("--no-safezone", action="store_true", help="Disable safe-zone overlay boxes.")
    p_cs.set_defaults(func=lambda a: _run_contact_sheet(a, _enrich_spec(a.platform)))

    p_vp = sub.add_parser("voice-prep", help="Prepare a single-take phonetic TTS script, Arabic Tashkeel audit, and multi-workflow voice pack.")
    vp_src = p_vp.add_mutually_exclusive_group(required=True)
    vp_src.add_argument("--text", help="Inline script text.")
    vp_src.add_argument("--script", help="Path to plain-text script file.")
    vp_src.add_argument("--beat-sheet", help="Path to beat_sheet.json (extracts continuous VO lines).")
    p_vp.add_argument("--pronunciation-map", help="Optional JSON pronunciation dictionary path.")
    p_vp.add_argument("--brand-kit", help="Optional brand_kit.json path (auto-loads pronunciation_map_path if unset).")
    p_vp.add_argument("--locale", default="auto", choices=["auto", "en", "ar", "bilingual"])
    p_vp.add_argument("--dialect", default="neutral", choices=["neutral", "msa", "gulf", "egyptian", "levantine"])
    p_vp.add_argument("--duration", type=float, help="Optional target duration in seconds for WPM pace check.")
    p_vp.add_argument("--style", default="conversational-studio", help="Vocal delivery style tag.")
    p_vp.add_argument("--output", required=True, help="Output directory for display_script.txt, tts_script.txt, voice_pack.json.")
    p_vp.set_defaults(func=cmd_voice_prep)

    p_vm = sub.add_parser("vocal-master", help="Master single or multi-take voiceover with equal-power crossfade, broadcast EQ/compression, music ducking, and -16 LUFS.")
    p_vm.add_argument("--input", nargs="+", required=True, help="One or more vocal take audio files.")
    p_vm.add_argument("--music", help="Optional background music file (auto-ducked via sidechaincompress).")
    p_vm.add_argument("--denoise", action="store_true", help="Enable gentle FFT noise reduction for real mic recordings.")
    p_vm.add_argument("--crossfade-sec", type=float, default=0.045, help="Equal-power crossfade seconds between takes (default: 0.045).")
    p_vm.add_argument("--music-gain-db", type=float, default=-12.0, help="Pre-duck music level in dB (default: -12.0).")
    p_vm.add_argument("--output", required=True, help="Output mastered audio path (.wav, .m4a, .mp3, .flac).")
    p_vm.add_argument("--report", help="Optional output EBU R128 mastering JSON report path.")
    p_vm.set_defaults(func=cmd_vocal_master)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
