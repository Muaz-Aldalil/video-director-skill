#!/usr/bin/env python3
"""
Purpose: Unified CLI router for /video-director (thin dispatcher delegating to
         modular planning, style-pack, audio, caption, storyboard, QA, and doctor engines).
Reused In: skills/video-director/SKILL.md (standalone or Agent OS)
Key Subcommands: doctor | styles | sfx | specs | beat-grid | audio-beats | brief-init | storyboard-lint |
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
    VALID_AUDIO_MODES,
    VALID_FORMATS,
    _enrich_spec,
    cmd_beat_grid,
    cmd_brief_init,
    cmd_specs,
    compute_beat_grid,
)
from policy_guard import assert_policy_intact  # noqa: E402
from qa_check import cmd_qa_check  # noqa: E402
from sfx_library import cmd_sfx  # noqa: E402
from storyboard_lint import cmd_storyboard_lint  # noqa: E402
from style_packs import cmd_styles, get_style_pack_ids  # noqa: E402
from vocal_master import cmd_vocal_master  # noqa: E402
from voice_prep import cmd_voice_prep  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video_director.py",
        description="Deterministic CLI helper for /video-director commercial video, Reels, explainers, and motion graphics.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_doc = sub.add_parser("doctor", help="Check local binaries, ArtCraft Suite, style packs, optional Python engines, and gemini-api auth.")
    p_doc.add_argument("--output", help="Optional JSON report path.")
    p_doc.set_defaults(func=cmd_doctor)

    p_specs = sub.add_parser("specs", help="Export platform delivery specs & safe-zone bounds.")
    p_specs.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()) + ["all"])
    p_specs.add_argument("--output", required=True, help="Output JSON file path.")
    p_specs.add_argument("--svg-guide", help="Optional transparent SVG safe-zone visual QA overlay path.")
    p_specs.set_defaults(func=cmd_specs)

    p_grid = sub.add_parser("beat-grid", help="Compute cadence beat timestamps and frame-locked scene slots for visual pacing & SFX (zero music).")
    p_grid.add_argument("--bpm", type=float, required=True)
    p_grid.add_argument("--duration", type=float, required=True)
    p_grid.add_argument("--fps", type=int, required=True)
    p_grid.add_argument("--beats-per-scene", type=int, required=True)
    p_grid.add_argument("--output", required=True, help="Output JSON file path.")
    p_grid.set_defaults(func=cmd_beat_grid)

    p_brief = sub.add_parser("brief-init", help="Scaffold creative_brief.json and beat_sheet.json.")
    p_brief.add_argument("--title", required=True)
    p_brief.add_argument("--format", required=True, choices=list(VALID_FORMATS))
    p_brief.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_brief.add_argument("--locale", required=True, choices=list(VALID_LOCALES))
    p_brief.add_argument("--duration", type=float, required=True)
    p_brief.add_argument("--fps", type=int, choices=[24, 25, 30, 60], help="Optional FPS override (default: style pack or platform recommended).")
    p_brief.add_argument("--bpm", type=float, help="Optional cadence BPM override.")
    p_brief.add_argument("--audio-mode", choices=list(VALID_AUDIO_MODES), help="Audio production mode: vo-sfx | sfx-only | silent.")
    p_brief.add_argument("--brand-kit", help="Optional per-system brand_kit.json path.")
    p_brief.add_argument("--audience", choices=["users", "initiatives", "companies"], help="Optional brand-kit audience preset.")
    style_choices = get_style_pack_ids()
    p_brief.add_argument(
        "--style",
        choices=style_choices if style_choices else None,
        help="Optional motion-style-packs preset ID to pre-populate palette, fonts, and shot recipes.",
    )
    p_brief.add_argument("--output", required=True, help="Output directory for brief & beat sheet.")
    p_brief.set_defaults(func=cmd_brief_init)

    p_styles = sub.add_parser("styles", help="List or inspect reusable motion-style-packs presets.")
    p_styles.add_argument("--id", choices=style_choices if style_choices else None, help="Optional style pack ID to inspect in full.")
    p_styles.add_argument("--output", help="Optional output JSON path.")
    p_styles.set_defaults(func=cmd_styles)

    p_sfx = sub.add_parser("sfx", help="Register, inspect, or search external local SFX libraries (Zero-Music enforced; outside git).")
    p_sfx.add_argument("--list-libraries", action="store_true", help="List registered external SFX libraries and health counts.")
    p_sfx.add_argument("--register", help="Register or update an external library ID in the user-local registry.")
    p_sfx.add_argument("--manifest", help="Path to external library manifest.json (used with --register).")
    p_sfx.add_argument("--notes", help="Optional description/license notes (used with --register).")
    p_sfx.add_argument("--unregister", help="Remove a library ID from the user-local registry.")
    p_sfx.add_argument("--search", help="Keyword filter across sound IDs, filenames, categories, and notes.")
    p_sfx.add_argument("--category", help="Substring filter on category folder/name (e.g. whooshes, fire, impacts, foley).")
    p_sfx.add_argument("--library", help="Restrict query to a specific registered library ID.")
    p_sfx.add_argument("--commercial-only", action="store_true", help="Return only CC0 or commercial-licensed entries (excludes unverified & YouTube rips).")
    p_sfx.add_argument("--include-review", action="store_true", help="Include human-listen review entries (blocked musical files are NEVER returned).")
    p_sfx.add_argument("--registry", help="Optional override path for sfx_libraries.json registry.")
    p_sfx.add_argument("--output", help="Optional output JSON path.")
    p_sfx.set_defaults(func=cmd_sfx)

    p_ab = sub.add_parser("ab-matrix", help="Validate CSV A/B ad variants and generate Remotion render manifest.")
    p_ab.add_argument("--csv", required=True, help="Path to variants CSV.")
    p_ab.add_argument("--props-dir", help="Optional directory to emit per-variant Remotion --props JSON files.")
    p_ab.add_argument("--output", required=True, help="Output manifest JSON path.")
    p_ab.set_defaults(func=lambda a: cmd_ab_matrix(a, _enrich_spec))

    p_qa = sub.add_parser("qa-check", help="Inspect exported MP4/MOV codecs, resolution, yuv420p, BT.709, fps, LUFS, true peak, mono collapse & slop.")
    p_qa.add_argument("--input", required=True, help="Path to exported MP4/MOV video.")
    p_qa.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_qa.add_argument("--allow-silent", action="store_true", help="Allow videos with no audio track (explicit silent/kiosk deliverables only).")
    p_qa.add_argument("--strict", action="store_true", help="Exit 1 on any WARN as well as FAIL.")
    p_qa.add_argument("--output", required=True, help="Output QA report JSON path.")
    p_qa.set_defaults(func=lambda a: cmd_qa_check(a, _enrich_spec(a.platform)))

    p_audio = sub.add_parser("audio-beats", help="Analyze speech phrase pauses/cadence (--mode cadence) or transient rhythm (--mode beats); zero music.")
    p_audio.add_argument("--input", required=True, help="Input audio or video file.")
    p_audio.add_argument("--mode", default="beats", choices=["cadence", "beats"], help="cadence (speech phrases/pauses) or beats (rhythmic transients).")
    p_audio.add_argument("--fps", type=int, default=30, help="Target timeline FPS (default: 30).")
    p_audio.add_argument("--beats-per-scene", type=int, default=4, help="Beats per scene slot in beats mode (default: 4).")
    p_audio.add_argument("--engine", default="auto", choices=["auto", "librosa", "ffmpeg"], help="Analysis engine in beats mode (default: auto).")
    p_audio.add_argument("--output", required=True, help="Output JSON path.")
    p_audio.set_defaults(func=cmd_audio_beats)

    p_lint = sub.add_parser("storyboard-lint", help="Run Anti-PPT, frame/time continuity, reading-time, Arabic RTL, Zero-Music & cadence lint on beat_sheet.json.")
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

    p_cs = sub.add_parser("contact-sheet", help="Extract a visual QA PNG contact sheet at exact timestamps with platform safe-zone overlays.")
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

    p_vm = sub.add_parser("vocal-master", help="Master single or multi-take voiceover with equal-power qsin crossfade, 2-pass -16 LUFS, and -4 dBFS peak (Zero-Music enforced).")
    p_vm.add_argument("--input", nargs="+", required=True, help="One or more vocal take audio files.")
    p_vm.add_argument("--music", help="FORBIDDEN by Immutable Zero-Music Policy (triggers hard policy block).")
    p_vm.add_argument("--denoise", action="store_true", help="Enable gentle FFT noise reduction for real mic recordings.")
    p_vm.add_argument("--crossfade-sec", type=float, default=0.045, help="Equal-power crossfade seconds between takes (default: 0.045).")
    p_vm.add_argument("--music-gain-db", type=float, default=None, help="FORBIDDEN by Immutable Zero-Music Policy.")
    p_vm.add_argument("--strict", action="store_true", help="Exit 1 if mastered output status is not PASS.")
    p_vm.add_argument("--output", required=True, help="Output mastered audio path (.wav, .m4a, .mp3, .flac).")
    p_vm.add_argument("--report", help="Optional output EBU R128 mastering JSON report path.")
    p_vm.set_defaults(func=cmd_vocal_master)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    try:
        assert_policy_intact()
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
