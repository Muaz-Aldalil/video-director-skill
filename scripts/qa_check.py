#!/usr/bin/env python3
"""
Purpose: Exported MP4/MOV technical & visual-slop QA gate (`qa-check`) for /video-director.
         Verifies resolution, H.264, yuv420p, BT.709 color space, frame rate, duration bounds,
         AAC 48kHz audio, EBU R128 loudness (-16 LUFS / <= -4 dBFS true peak), mono collapse,
         and FFmpeg blackdetect/freezedetect.
Reused In: scripts/video_director.py (`qa-check` subcommand)
Key Entrypoints: cmd_qa_check()
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ALLOWED_FPS_TOLERANCE = 0.25


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _parse_fps(rate_str: str) -> float:
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        d = float(den)
        return round(float(num) / d, 3) if d else 0.0
    return round(float(rate_str), 3)


def _measure_ebur128(
    ffmpeg_bin: str, video_path: Path, mono: bool = False
) -> Tuple[Optional[float], Optional[float], str]:
    cmd = [ffmpeg_bin, "-nostats", "-i", str(video_path)]
    if mono:
        cmd.extend(["-ac", "1"])
    cmd.extend(["-af", "ebur128=peak=true", "-f", "null", "-"])
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    stderr = proc.stderr or ""
    lufs_matches = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr, flags=re.MULTILINE)
    peak_matches = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", stderr, flags=re.MULTILINE)
    lufs = float(lufs_matches[-1]) if lufs_matches else None
    peak = float(peak_matches[-1]) if peak_matches else None
    return lufs, peak, stderr


def _detect_visual_slop(
    ffmpeg_bin: str, video_path: Path, total_duration: float
) -> Tuple[List[Dict[str, float]], List[Dict[str, float]]]:
    # pix_th=0.02 flags true black gaps without false-triggering on deliberate dark obsidian canvases (#050507/#0A0A0C)
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-nostats",
        "-i",
        str(video_path),
        "-vf",
        "blackdetect=d=0.4:pix_th=0.02,freezedetect=n=-60dB:d=2.6",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    stderr = proc.stderr or ""

    black_segments: List[Dict[str, float]] = []
    for start_s, end_s, dur_s in re.findall(
        r"black_start:([\d.]+)\s+black_end:([\d.]+)\s+black_duration:([\d.]+)", stderr
    ):
        black_segments.append({
            "start_sec": round(float(start_s), 3),
            "end_sec": round(float(end_s), 3),
            "duration_sec": round(float(dur_s), 3),
        })

    freeze_segments: List[Dict[str, float]] = []
    open_freeze_start: Optional[float] = None
    for line in stderr.splitlines():
        m_start = re.search(r"freeze_start:\s*([\d.]+)", line)
        if m_start:
            open_freeze_start = float(m_start.group(1))
            continue
        m_end = re.search(r"freeze_end:\s*([\d.]+)", line)
        if m_end and open_freeze_start is not None:
            end_v = float(m_end.group(1))
            freeze_segments.append({
                "start_sec": round(open_freeze_start, 3),
                "end_sec": round(end_v, 3),
                "duration_sec": round(max(0.0, end_v - open_freeze_start), 3),
            })
            open_freeze_start = None
            continue
        m_dur = re.search(r"freeze_duration:\s*([\d.]+)", line)
        if m_dur and open_freeze_start is not None:
            dur_v = float(m_dur.group(1))
            freeze_segments.append({
                "start_sec": round(open_freeze_start, 3),
                "end_sec": round(open_freeze_start + dur_v, 3),
                "duration_sec": round(dur_v, 3),
            })
            open_freeze_start = None

    if open_freeze_start is not None and (total_duration - open_freeze_start) >= 2.6:
        freeze_segments.append({
            "start_sec": round(open_freeze_start, 3),
            "end_sec": round(total_duration, 3),
            "duration_sec": round(total_duration - open_freeze_start, 3),
        })

    return black_segments, freeze_segments


def _evaluate_color_space(v_stream: Dict[str, Any]) -> Tuple[str, str, Optional[str]]:
    cs = (v_stream.get("color_space") or "").lower().strip()
    cp = (v_stream.get("color_primaries") or "").lower().strip()
    ct = (v_stream.get("color_transfer") or "").lower().strip()
    actual = cs or cp or ct or "unspecified"
    if cs == "bt709" or (not cs and cp == "bt709"):
        return "PASS", actual, None
    if actual in ("unspecified", "unknown"):
        return (
            "WARN",
            actual,
            "Color space metadata is unspecified; tag SDR exports with -colorspace bt709 -color_primaries bt709 -color_trc bt709.",
        )
    return (
        "WARN",
        actual,
        f"Color space '{actual}' differs from Rec.709 SDR; convert/tag with -colorspace bt709 to avoid washed-out mobile uploads.",
    )


def cmd_qa_check(args: argparse.Namespace, spec: Dict[str, Any]) -> int:
    video_path = Path(args.input)
    if not video_path.is_file():
        print(f"Error: Input video not found: {video_path}", file=sys.stderr)
        return 1

    ffprobe_bin = shutil.which("ffprobe")
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffprobe_bin or not ffmpeg_bin:
        print("Error: ffmpeg and ffprobe must be installed and available on PATH.", file=sys.stderr)
        return 1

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
    allow_silent = bool(getattr(args, "allow_silent", False))
    strict = bool(getattr(args, "strict", False))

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
    cs_status, cs_actual, cs_fix = _evaluate_color_space(v_stream)
    add_check("color_space", cs_status, cs_actual, "bt709", cs_fix)

    allowed_fps = sorted(set(list(spec.get("fps_options") or [30, 60]) + [24, 25]))
    fps_ok = any(abs(fps - target) <= ALLOWED_FPS_TOLERANCE for target in allowed_fps)
    add_check(
        "frame_rate",
        "PASS" if fps_ok else "WARN",
        fps,
        f"one of {allowed_fps} fps",
        None if fps_ok else f"Conform frame rate ({fps} fps) to constant 24/30/60 fps (-r 30).",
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
    mono_lufs: Optional[float] = None
    if a_stream:
        a_codec = (a_stream.get("codec_name") or "").lower()
        sample_rate = int(a_stream.get("sample_rate") or 0)
        channels = int(a_stream.get("channels") or 1)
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
        lufs, true_peak, _ = _measure_ebur128(ffmpeg_bin, video_path, mono=False)
        if lufs is not None:
            lufs_ok = -18.0 <= lufs <= -14.0
            add_check(
                "integrated_loudness_lufs",
                "PASS" if lufs_ok else "WARN",
                lufs,
                "-16.0 LUFS (-18.0 to -14.0)",
                None if lufs_ok else f"Normalize audio toward -16 LUFS (measured {lufs} LUFS) via vocal-master / sound-effects pass.",
            )
        if true_peak is not None:
            if true_peak > -1.0:
                tp_status = "FAIL"
                tp_fix = f"True peak {true_peak} dBFS exceeds -1.0 dBFS ceiling; apply aresample=48000,alimiter=limit=0.63:level=false and re-export."
            elif true_peak > -4.0:
                tp_status = "WARN"
                tp_fix = f"True peak {true_peak} dBFS is above -4.0 dBFS safe target; consider alimiter=limit=0.63:level=false."
            else:
                tp_status = "PASS"
                tp_fix = None
            add_check("true_peak_dbfs", tp_status, true_peak, "<= -4.0 dBFS (hard max -1.0)", tp_fix)
        if channels >= 2 and lufs is not None:
            mono_lufs, _, _ = _measure_ebur128(ffmpeg_bin, video_path, mono=True)
            if mono_lufs is not None:
                drop_lu = round(lufs - mono_lufs, 2)
                mono_ok = drop_lu <= 3.0
                add_check(
                    "mono_collapse",
                    "PASS" if mono_ok else "WARN",
                    f"{mono_lufs} LUFS (delta {drop_lu:+.2f} LU)",
                    "<= 3.0 LU drop in mono",
                    None if mono_ok else "Severe stereo phase cancellation detected in mono collapse; center VO and narrow wide SFX.",
                )
    else:
        add_check(
            "audio_stream",
            "PASS" if allow_silent else "WARN",
            "none",
            "silent (explicit --allow-silent)" if allow_silent else "AAC 48kHz stereo (-16 LUFS)",
            None if allow_silent else "Video has no audio track. Run sound-effects / vocal-master pass (or pass --allow-silent for mute-only delivery).",
        )

    black_segments, freeze_segments = _detect_visual_slop(ffmpeg_bin, video_path, duration)
    add_check(
        "black_frames",
        "PASS" if not black_segments else "WARN",
        f"{len(black_segments)} segment(s) >= 0.4s",
        "0 black segments",
        None if not black_segments else "Eliminate dead black screen gap(s) >= 0.4s; ensure motion starts at frame 0.",
    )
    add_check(
        "frozen_slides",
        "PASS" if not freeze_segments else "WARN",
        f"{len(freeze_segments)} segment(s) >= 2.6s",
        "0 frozen segments",
        None if not freeze_segments else "Static/frozen frame(s) >= 2.6s detected (Anti-PPT violation); add subtle motion or visual state changes.",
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
            "color_space": cs_actual,
            "has_audio": a_stream is not None,
            "integrated_lufs": lufs,
            "mono_lufs": mono_lufs,
            "true_peak_dbfs": true_peak,
            "black_segments": black_segments,
            "freeze_segments": freeze_segments,
        },
        "checks": checks,
        "recommended_fixes": fixes,
    }
    out_path = _write_json(Path(args.output), report)
    print(f"QA Result: {overall} | Report written to: {out_path}")
    if overall == "FAIL" or (strict and overall != "PASS"):
        return 1
    return 0
