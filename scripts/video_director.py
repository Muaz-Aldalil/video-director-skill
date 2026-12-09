#!/usr/bin/env python3
"""
Purpose: Deterministic CLI engine for /video-director (platform safe zones, BPM beat grids,
         commercial brief scaffolding, CSV A/B ad-variant manifests, and FFmpeg/FFprobe QA).
Reused In: skills/video-director/SKILL.md (standalone or Agent OS)
Key Subcommands: specs | beat-grid | brief-init | ab-matrix | qa-check
"""

import argparse
import csv
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

PLATFORM_SPECS: Dict[str, Dict[str, Any]] = {
    "reels": {
        "name": "Instagram Reels",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 90,
        "margins": {"top": 220, "bottom": 420, "left": 60, "right": 150},
    },
    "tiktok": {
        "name": "TikTok",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 460, "left": 60, "right": 160},
    },
    "shorts": {
        "name": "YouTube Shorts",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 380, "left": 60, "right": 160},
    },
    "universal-9x16": {
        "name": "Universal 9:16 (Reels + TikTok + Shorts)",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 90,
        "margins": {"top": 250, "bottom": 480, "left": 60, "right": 160},
    },
    "meta-feed": {
        "name": "Meta Feed Vertical (4:5)",
        "aspect": "4:5",
        "width": 1080,
        "height": 1350,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 120,
        "margins": {"top": 90, "bottom": 110, "left": 72, "right": 72},
    },
    "square": {
        "name": "Square Carousel / LinkedIn (1:1)",
        "aspect": "1:1",
        "width": 1080,
        "height": 1080,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 120,
        "margins": {"top": 80, "bottom": 100, "left": 80, "right": 80},
    },
    "youtube": {
        "name": "YouTube / Web Hero (16:9)",
        "aspect": "16:9",
        "width": 1920,
        "height": 1080,
        "recommended_fps": 30,
        "fps_options": [24, 30, 60],
        "max_duration_sec": 600,
        "margins": {"top": 72, "bottom": 120, "left": 96, "right": 96},
    },
}

ASPECT_TO_PLATFORM = {
    "9:16": "universal-9x16",
    "4:5": "meta-feed",
    "1:1": "square",
    "16:9": "youtube",
}

ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_OR_NUM_TOKEN_RE = re.compile(r"(?:https?://\S+|\b[A-Za-z0-9][A-Za-z0-9._/%$+-]*\b)")
REQUIRED_AB_COLUMNS = ("variant_id", "hook", "body", "cta", "locale", "aspect")
VALID_LOCALES = ("en", "ar", "bilingual")


def _enrich_spec(key: str) -> Dict[str, Any]:
    raw = PLATFORM_SPECS[key]
    m = raw["margins"]
    w, h = raw["width"], raw["height"]
    safe_w = w - m["left"] - m["right"]
    safe_h = h - m["top"] - m["bottom"]
    return {
        "platform": key,
        "name": raw["name"],
        "aspect": raw["aspect"],
        "width": w,
        "height": h,
        "recommended_fps": raw["recommended_fps"],
        "fps_options": raw["fps_options"],
        "max_duration_sec": raw["max_duration_sec"],
        "margins": m,
        "safe_zone": {
            "x": m["left"],
            "y": m["top"],
            "width": safe_w,
            "height": safe_h,
            "x_max": w - m["right"],
            "y_max": h - m["bottom"],
        },
        "delivery": {
            "container": "mp4",
            "video_codec": "h264",
            "pix_fmt": "yuv420p",
            "color_space": "bt709",
            "audio_codec": "aac",
            "audio_sample_rate_hz": 48000,
            "loudness_target_lufs": -16.0,
            "loudness_tolerance_lu": 2.0,
            "true_peak_target_dbfs": -4.0,
            "true_peak_hard_max_dbfs": -1.0,
        },
    }


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _build_safezone_svg(spec: Dict[str, Any]) -> str:
    w, h = spec["width"], spec["height"]
    sz = spec["safe_zone"]
    m = spec["margins"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'  <!-- Danger Zones (UI Overlays) -->\n'
        f'  <rect x="0" y="0" width="{w}" height="{m["top"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <rect x="0" y="{sz["y_max"]}" width="{w}" height="{m["bottom"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <rect x="0" y="{m["top"]}" width="{m["left"]}" height="{sz["height"]}" fill="rgba(255,45,85,0.22)" />\n'
        f'  <rect x="{sz["x_max"]}" y="{m["top"]}" width="{m["right"]}" height="{sz["height"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <!-- Safe Content Box -->\n'
        f'  <rect x="{sz["x"]}" y="{sz["y"]}" width="{sz["width"]}" height="{sz["height"]}" '
        f'fill="none" stroke="#00E676" stroke-width="4" stroke-dasharray="16 10" />\n'
        f'  <text x="{sz["x"] + 20}" y="{sz["y"] + 44}" fill="#00E676" font-family="monospace" font-size="28" font-weight="bold">'
        f'SAFE ZONE ({spec["platform"]}): {sz["width"]}x{sz["height"]} @ ({sz["x"]},{sz["y"]})</text>\n'
        f'</svg>\n'
    )


def cmd_specs(args: argparse.Namespace) -> int:
    if args.platform == "all":
        payload: Dict[str, Any] = {
            "platforms": {k: _enrich_spec(k) for k in PLATFORM_SPECS}
        }
    else:
        payload = _enrich_spec(args.platform)

    out_path = _write_json(Path(args.output), payload)
    msgs = [f"Success! Specs written to: {out_path}"]

    if args.svg_guide:
        if args.platform == "all":
            print("Error: --svg-guide requires a single --platform (not 'all').", file=sys.stderr)
            return 1
        svg_path = Path(args.svg_guide)
        svg_path.parent.mkdir(parents=True, exist_ok=True)
        svg_path.write_text(_build_safezone_svg(payload), encoding="utf-8")
        msgs.append(f"Safe-zone SVG written to: {svg_path}")

    print(" | ".join(msgs))
    return 0


def compute_beat_grid(bpm: float, duration: float, fps: int, beats_per_scene: int) -> Dict[str, Any]:
    beat_sec = 60.0 / bpm
    total_frames = int(round(duration * fps))
    total_beats = max(1, int(math.floor(duration / beat_sec + 1e-9)))

    beats: List[Dict[str, Any]] = []
    for idx in range(total_beats + 1):
        t = round(idx * beat_sec, 4)
        if t > duration + 1e-6:
            break
        beats.append({
            "beat_index": idx,
            "bar": (idx // 4) + 1,
            "beat_in_bar": (idx % 4) + 1,
            "time_sec": t,
            "frame": int(round(t * fps)),
        })

    scene_slots: List[Dict[str, Any]] = []
    scene_dur = beat_sec * beats_per_scene
    scene_idx = 1
    cursor = 0.0
    while cursor < duration - 1e-6:
        end_t = min(duration, round(cursor + scene_dur, 4))
        start_f = int(round(cursor * fps))
        end_f = int(round(end_t * fps))
        scene_slots.append({
            "scene_index": scene_idx,
            "start_sec": round(cursor, 4),
            "end_sec": end_t,
            "duration_sec": round(end_t - cursor, 4),
            "start_frame": start_f,
            "end_frame": end_f,
            "frame_count": max(1, end_f - start_f),
            "beats": round((end_t - cursor) / beat_sec, 2),
        })
        cursor = end_t
        scene_idx += 1

    return {
        "bpm": bpm,
        "fps": fps,
        "duration_sec": duration,
        "total_frames": total_frames,
        "beat_interval_sec": round(beat_sec, 4),
        "frames_per_beat": round(beat_sec * fps, 2),
        "beats_per_scene": beats_per_scene,
        "total_beats": len(beats),
        "beats": beats,
        "scene_slots": scene_slots,
    }


def cmd_beat_grid(args: argparse.Namespace) -> int:
    if args.bpm <= 0 or args.duration <= 0 or args.fps <= 0 or args.beats_per_scene < 1:
        print("Error: --bpm, --duration, --fps must be > 0 and --beats-per-scene >= 1.", file=sys.stderr)
        return 1
    grid = compute_beat_grid(args.bpm, args.duration, args.fps, args.beats_per_scene)
    out_path = _write_json(Path(args.output), grid)
    print(f"Success! Beat grid ({len(grid['scene_slots'])} scene slots @ {args.bpm} BPM) written to: {out_path}")
    return 0


def cmd_brief_init(args: argparse.Namespace) -> int:
    if args.duration <= 0:
        print("Error: --duration must be > 0.", file=sys.stderr)
        return 1

    spec = _enrich_spec(args.platform)
    bpm = args.bpm if args.bpm else (128.0 if args.format in ("reel", "launch") else 110.0)
    fps = spec["recommended_fps"]
    beats_per_scene = 4 if args.duration <= 20 else 8
    grid = compute_beat_grid(bpm, args.duration, fps, beats_per_scene)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    rtl_guardrails = []
    if args.locale in ("ar", "bilingual"):
        rtl_guardrails = [
            "Embed Arabic font (Cairo / IBM Plex Sans Arabic / Readex Pro) — never rely on system fallback.",
            "NEVER split Arabic strings character-by-character (preserves connected ligatures); use word-stagger or RTL clip-path wipes.",
            "Wrap embedded Latin brands, URLs, numbers, and %/currency tokens in <bdi dir='ltr'>...</bdi>.",
            "Set dir='rtl', letterSpacing: 0, lineHeight >= 1.25, and Right-to-Left motion sweeps.",
        ]

    brief = {
        "project_title": args.title,
        "format": args.format,
        "platform": args.platform,
        "locale": args.locale,
        "text_direction": "rtl" if args.locale == "ar" else ("mixed-rtl-ltr" if args.locale == "bilingual" else "ltr"),
        "primary_kpi": "3-Second Thumbstop Rate | ThruPlay | CTR | CPA (pick ONE before scripting)",
        "awareness_level": "unaware | problem-aware | solution-aware | product-aware | most-aware (pick ONE)",
        "structure": "PAS | AIDA | UGC | Before-After-Bridge | Product-Launch | Comparison",
        "canvas": {
            "aspect": spec["aspect"],
            "width": spec["width"],
            "height": spec["height"],
            "fps": fps,
            "duration_sec": args.duration,
            "safe_zone": spec["safe_zone"],
        },
        "hook_window_sec": {"visual_hook": [0.0, 1.5], "promise_or_interrupt": [1.5, 3.0]},
        "audio_mastering": {
            "authority": "sound-effects",
            "bpm": bpm,
            "target_lufs": -16.0,
            "true_peak_target_dbfs": -4.0,
            "vo_music_ducking_db": "-8 to -12 dB",
        },
        "rtl_guardrails": rtl_guardrails,
        "claim_policy": "Never invent customer counts, ratings, testimonials, revenue, or discounts not supplied by the Owner.",
        "qa_gate": [
            "Extract contact sheet at t=0.05s, 0.8s, scene settles, mid-transitions, and CTA end-card.",
            "Overlay safe-zone SVG guide to confirm zero text enters platform UI danger margins.",
            "Run `python scripts/video_director.py qa-check` on the final exported MP4.",
        ],
    }

    roles = ["hook", "problem", "solve", "demo", "proof", "cta_endcard"]
    scenes = []
    for i, slot in enumerate(grid["scene_slots"]):
        if i == 0:
            role = "hook"
        elif i == len(grid["scene_slots"]) - 1:
            role = "cta_endcard"
        else:
            role = roles[min(i, len(roles) - 2)]
        scenes.append({
            "scene_id": f"S{i + 1:02d}",
            "role": role,
            "start_sec": slot["start_sec"],
            "end_sec": slot["end_sec"],
            "start_frame": slot["start_frame"],
            "end_frame": slot["end_frame"],
            "visual_direction": "TODO: Describe 5-layer scene & focal object",
            "camera_move": "Push-in / Glide / Object-carried transition",
            "on_screen_copy": "TODO: <= 7 words inside safe zone",
            "voiceover_line": "",
            "sfx_cues": [
                {
                    "t_sec": max(0.0, round(slot["start_sec"] - (2 / fps), 4)) if i > 0 else 0.0,
                    "category": "impact" if i == 0 else "whoosh",
                    "desc": "Opening hook hit" if i == 0 else f"Transition into S{i + 1:02d}",
                }
            ],
            "transition_out": "End hold >= 2.0s" if role == "cta_endcard" else "Object-carried wipe / flood",
        })

    beat_sheet = {
        "project_title": args.title,
        "format": args.format,
        "platform": args.platform,
        "locale": args.locale,
        "aspect": spec["aspect"],
        "width": spec["width"],
        "height": spec["height"],
        "fps": fps,
        "bpm": bpm,
        "duration_sec": args.duration,
        "safe_zone": spec["safe_zone"],
        "scenes": scenes,
    }

    brief_path = _write_json(out_dir / "creative_brief.json", brief)
    beat_path = _write_json(out_dir / "beat_sheet.json", beat_sheet)
    print(f"Success! Brief & beat sheet written to: {brief_path} and {beat_path}")
    return 0


def cmd_ab_matrix(args: argparse.Namespace) -> int:
    csv_path = Path(args.csv)
    if not csv_path.is_file():
        print(f"Error: CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("Error: CSV file is empty or missing header row.", file=sys.stderr)
            return 1
        missing = [c for c in REQUIRED_AB_COLUMNS if c not in reader.fieldnames]
        if missing:
            print(f"Error: Missing required CSV column(s): {', '.join(missing)}", file=sys.stderr)
            return 1
        rows = list(reader)

    if not rows:
        print("Error: CSV contains header only and 0 variant rows.", file=sys.stderr)
        return 1

    seen_ids = set()
    variants: List[Dict[str, Any]] = []
    warnings: List[str] = []
    groups: Dict[Tuple[str, str], List[Dict[str, str]]] = {}

    for idx, row in enumerate(rows, start=2):
        vid = (row.get("variant_id") or "").strip()
        locale = (row.get("locale") or "").strip().lower()
        aspect = (row.get("aspect") or "").strip()
        hook = (row.get("hook") or "").strip()
        body = (row.get("body") or "").strip()
        cta = (row.get("cta") or "").strip()

        if not vid or not re.match(r"^[A-Za-z0-9._-]+$", vid):
            print(f"Error (row {idx}): Invalid or empty variant_id '{vid}'. Use filename-safe chars.", file=sys.stderr)
            return 1
        if vid in seen_ids:
            print(f"Error (row {idx}): Duplicate variant_id '{vid}'.", file=sys.stderr)
            return 1
        seen_ids.add(vid)

        if locale not in VALID_LOCALES:
            print(f"Error (row {idx}): Invalid locale '{locale}'. Must be one of {VALID_LOCALES}.", file=sys.stderr)
            return 1
        if aspect not in ASPECT_TO_PLATFORM:
            print(f"Error (row {idx}): Unsupported aspect '{aspect}'. Must be one of {list(ASPECT_TO_PLATFORM)}.", file=sys.stderr)
            return 1

        spec = _enrich_spec(ASPECT_TO_PLATFORM[aspect])
        combined_text = f"{hook} {body} {cta}"
        has_arabic = bool(ARABIC_RE.search(combined_text))
        mixed_tokens = LATIN_OR_NUM_TOKEN_RE.findall(combined_text) if has_arabic else []

        row_warnings: List[str] = []
        if locale == "ar" and not has_arabic:
            row_warnings.append("Locale is 'ar' but copy contains no Arabic characters.")
        if locale == "en" and has_arabic:
            row_warnings.append("Locale is 'en' but copy contains Arabic characters (possible cross-locale leak).")
        if has_arabic and mixed_tokens:
            row_warnings.append(
                f"Arabic copy mixes Latin/numeric tokens ({', '.join(mixed_tokens[:4])}): wrap them in <bdi dir='ltr'> and animate by word/clip-path only."
            )
        if len(hook.split()) > 10:
            row_warnings.append(f"Hook has {len(hook.split())} words (recommended <= 7 words for 0-3s readability).")

        for w in row_warnings:
            warnings.append(f"[{vid}] {w}")

        groups.setdefault((locale, aspect), []).append({"hook": hook, "body": body, "cta": cta})

        props = {k: v.strip() for k, v in row.items() if k and v is not None}
        props["dir"] = "rtl" if locale == "ar" else "ltr"
        props["safeZone"] = spec["safe_zone"]

        variants.append({
            "variant_id": vid,
            "locale": locale,
            "aspect": aspect,
            "platform_profile": spec["platform"],
            "width": spec["width"],
            "height": spec["height"],
            "dir": props["dir"],
            "arabic_shaping_guard": has_arabic,
            "bidi_tokens_detected": mixed_tokens,
            "props": props,
            "output_filename": f"{vid}.mp4",
            "remotion_cli_hint": f"npx remotion render src/index.ts CommercialAd out/{vid}.mp4 --width={spec['width']} --height={spec['height']}",
        })

    # Single-variable A/B hygiene check per (locale, aspect) group
    for (loc, asp), grp in groups.items():
        if len(grp) < 2:
            continue
        changed_axes = [
            axis for axis in ("hook", "body", "cta")
            if len({g[axis] for g in grp}) > 1
        ]
        if len(changed_axes) > 1:
            warnings.append(
                f"[A/B Hygiene | {loc} {asp}] Multiple copy variables changed together ({', '.join(changed_axes)}). "
                "Isolate ONE variable per test sprint for clean paid-ad attribution."
            )

    manifest = {
        "source_csv": str(csv_path),
        "total_variants": len(variants),
        "warning_count": len(warnings),
        "warnings": warnings,
        "variants": variants,
    }
    out_path = _write_json(Path(args.output), manifest)
    print(f"Success! A/B manifest ({len(variants)} variants, {len(warnings)} warning(s)) written to: {out_path}")
    return 0


def _parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        d = float(den)
        return round(float(num) / d, 3) if d else 0.0
    return round(float(rate_str), 3)


def _measure_ebur128(ffmpeg_bin: str, video_path: Path) -> Tuple[Optional[float], Optional[float], str]:
    cmd = [ffmpeg_bin, "-nostats", "-i", str(video_path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    stderr = proc.stderr or ""
    lufs_matches = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr, flags=re.MULTILINE)
    peak_matches = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", stderr, flags=re.MULTILINE)
    lufs = float(lufs_matches[-1]) if lufs_matches else None
    peak = float(peak_matches[-1]) if peak_matches else None
    return lufs, peak, stderr


def cmd_qa_check(args: argparse.Namespace) -> int:
    video_path = Path(args.input)
    if not video_path.is_file():
        print(f"Error: Input video not found: {video_path}", file=sys.stderr)
        return 1

    ffprobe_bin = shutil.which("ffprobe")
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffprobe_bin or not ffmpeg_bin:
        print("Error: ffmpeg and ffprobe must be installed and available on PATH.", file=sys.stderr)
        return 1

    spec = _enrich_spec(args.platform)
    probe_cmd = [ffprobe_bin, "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(video_path)]
    probe = subprocess.run(probe_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    if probe.returncode != 0:
        print(f"Error: ffprobe failed ({probe.returncode}): {probe.stderr.strip()}", file=sys.stderr)
        return 1

    info = json.loads(probe.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if not v_stream:
        print("Error: No video stream found in file.", file=sys.stderr)
        return 1

    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    v_codec = (v_stream.get("codec_name") or "").lower()
    pix_fmt = (v_stream.get("pix_fmt") or "").lower()
    fps = _parse_fps(v_stream.get("avg_frame_rate") or v_stream.get("r_frame_rate") or "0/1")
    duration = float((info.get("format") or {}).get("duration") or v_stream.get("duration") or 0.0)

    checks: List[Dict[str, Any]] = []
    fixes: List[str] = []

    def add_check(name: str, status: str, actual: Any, expected: Any, fix: Optional[str] = None):
        checks.append({"check": name, "status": status, "actual": actual, "expected": expected})
        if fix:
            fixes.append(fix)

    add_check(
        "resolution",
        "PASS" if (width == spec["width"] and height == spec["height"]) else "FAIL",
        f"{width}x{height}",
        f"{spec['width']}x{spec['height']}",
        None if (width == spec["width"] and height == spec["height"])
        else f"Re-render or scale/crop to {spec['width']}x{spec['height']} for {spec['platform']}.",
    )
    add_check(
        "video_codec",
        "PASS" if v_codec == "h264" else "FAIL",
        v_codec,
        "h264",
        None if v_codec == "h264" else "Re-encode video with -c:v libx264 -profile:v high -movflags +faststart.",
    )
    add_check(
        "pixel_format",
        "PASS" if pix_fmt == "yuv420p" else "FAIL",
        pix_fmt,
        "yuv420p",
        None if pix_fmt == "yuv420p" else "Re-encode with -pix_fmt yuv420p (required for iOS/Safari/Instagram).",
    )
    add_check(
        "duration_bounds",
        "PASS" if (0.5 <= duration <= spec["max_duration_sec"]) else "FAIL",
        round(duration, 2),
        f"<= {spec['max_duration_sec']}s",
        None if (0.5 <= duration <= spec["max_duration_sec"]) else f"Trim video to <= {spec['max_duration_sec']}s.",
    )

    lufs: Optional[float] = None
    true_peak: Optional[float] = None
    if a_stream:
        a_codec = (a_stream.get("codec_name") or "").lower()
        sample_rate = int(a_stream.get("sample_rate") or 0)
        add_check(
            "audio_codec",
            "PASS" if a_codec == "aac" else "WARN",
            a_codec,
            "aac",
            None if a_codec == "aac" else "Transcode audio to AAC (-c:a aac -b:a 192k).",
        )
        add_check(
            "audio_sample_rate",
            "PASS" if sample_rate == 48000 else "WARN",
            sample_rate,
            48000,
            None if sample_rate == 48000 else "Resample audio to 48000 Hz (-ar 48000).",
        )
        lufs, true_peak, _ = _measure_ebur128(ffmpeg_bin, video_path)
        if lufs is not None:
            lufs_ok = -18.0 <= lufs <= -14.0
            add_check(
                "integrated_loudness_lufs",
                "PASS" if lufs_ok else "WARN",
                lufs,
                "-16.0 LUFS (-18.0 to -14.0)",
                None if lufs_ok else f"Normalize audio toward -16 LUFS (measured {lufs} LUFS) via sound-effects pass.",
            )
        if true_peak is not None:
            if true_peak > -1.0:
                tp_status = "FAIL"
                tp_fix = f"True peak {true_peak} dBFS exceeds -1.0 dBFS ceiling; apply limiter (alimiter=limit=-4dB) and re-export."
            elif true_peak > -4.0:
                tp_status = "WARN"
                tp_fix = f"True peak {true_peak} dBFS is above -4.0 dBFS safe target; consider -4 dBFS limiter."
            else:
                tp_status = "PASS"
                tp_fix = None
            add_check("true_peak_dbfs", tp_status, true_peak, "<= -4.0 dBFS (hard max -1.0)", tp_fix)
    else:
        add_check(
            "audio_stream",
            "WARN",
            "none",
            "AAC 48kHz stereo (-16 LUFS)",
            "Video has no audio track. Run /sound-effects pass before commercial delivery.",
        )

    statuses = {c["status"] for c in checks}
    overall = "FAIL" if "FAIL" in statuses else ("WARN" if "WARN" in statuses else "PASS")

    report = {
        "input": str(video_path),
        "platform": args.platform,
        "status": overall,
        "metrics": {
            "width": width,
            "height": height,
            "fps": fps,
            "duration_sec": round(duration, 3),
            "video_codec": v_codec,
            "pix_fmt": pix_fmt,
            "has_audio": a_stream is not None,
            "integrated_lufs": lufs,
            "true_peak_dbfs": true_peak,
        },
        "checks": checks,
        "recommended_fixes": fixes,
    }
    out_path = _write_json(Path(args.output), report)
    print(f"QA Result: {overall} | Report written to: {out_path}")
    return 1 if overall == "FAIL" else 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="video_director.py",
        description="Deterministic CLI helper for /video-director commercial video, Reels, and motion graphics.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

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
    p_brief.add_argument("--bpm", type=float, help="Optional BPM override (default: 128 reel/launch, 110 other).")
    p_brief.add_argument("--output", required=True, help="Output directory for brief & beat sheet.")
    p_brief.set_defaults(func=cmd_brief_init)

    p_ab = sub.add_parser("ab-matrix", help="Validate CSV A/B ad variants and generate Remotion render manifest.")
    p_ab.add_argument("--csv", required=True, help="Path to variants CSV.")
    p_ab.add_argument("--output", required=True, help="Output manifest JSON path.")
    p_ab.set_defaults(func=cmd_ab_matrix)

    p_qa = sub.add_parser("qa-check", help="Inspect exported MP4/MOV codecs, resolution, pixel format, LUFS & true peak.")
    p_qa.add_argument("--input", required=True, help="Path to exported MP4/MOV video.")
    p_qa.add_argument("--platform", required=True, choices=list(PLATFORM_SPECS.keys()))
    p_qa.add_argument("--output", required=True, help="Output QA report JSON path.")
    p_qa.set_defaults(func=cmd_qa_check)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
