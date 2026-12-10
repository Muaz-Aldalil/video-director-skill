#!/usr/bin/env python3
"""
Purpose: Deterministic visual QA contact-sheet generator for /video-director.
         Extracts evenly spaced key frames from any rendered MP4/MOV via FFmpeg
         and optionally burns the platform's danger margins & safe-zone box directly
         onto every tile for instant visual inspection.
Reused In: scripts/video_director.py (`contact-sheet` subcommand)
Key Entrypoints: generate_contact_sheet(), cmd_contact_sheet()
"""

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _probe_video(ffprobe_bin: str, video_path: Path) -> Tuple[int, int, float]:
    cmd = [
        ffprobe_bin,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(video_path),
    ]
    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60
    )
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed ({proc.returncode}): {proc.stderr.strip()}")
    info = json.loads(proc.stdout)
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not v_stream:
        raise RuntimeError("No video stream found in file.")
    width = int(v_stream.get("width", 0))
    height = int(v_stream.get("height", 0))
    duration = float((info.get("format") or {}).get("duration") or v_stream.get("duration") or 0.0)
    if width <= 0 or height <= 0:
        raise RuntimeError(f"Invalid video dimensions: {width}x{height}")
    return width, height, max(duration, 0.1)


def _compute_timestamps(duration: float, count: int) -> List[float]:
    if count <= 1:
        return [round(min(0.05, duration * 0.5), 3)]
    start = min(0.05, duration * 0.05)
    end = max(start, duration - 0.1)
    span = max(0.01, end - start)
    return [round(start + (span * i / (count - 1)), 3) for i in range(count)]


def _build_safezone_filters(
    width: int, height: int, platform_spec: Dict[str, Any]
) -> Tuple[List[str], Dict[str, int]]:
    spec_w = max(1, int(platform_spec["width"]))
    spec_h = max(1, int(platform_spec["height"]))
    m = platform_spec["margins"]
    sx = width / float(spec_w)
    sy = height / float(spec_h)

    top = int(round(m["top"] * sy))
    bottom = int(round(m["bottom"] * sy))
    left = int(round(m["left"] * sx))
    right = int(round(m["right"] * sx))

    sz_w = max(4, width - left - right)
    sz_h = max(4, height - top - bottom)
    y_max = top + sz_h
    x_max = left + sz_w

    filters: List[str] = []
    if top > 0:
        filters.append(f"drawbox=x=0:y=0:w={width}:h={top}:color=red@0.28:t=fill")
    if bottom > 0:
        filters.append(f"drawbox=x=0:y={y_max}:w={width}:h={bottom}:color=red@0.28:t=fill")
    if left > 0:
        filters.append(f"drawbox=x=0:y={top}:w={left}:h={sz_h}:color=red@0.22:t=fill")
    if right > 0:
        filters.append(f"drawbox=x={x_max}:y={top}:w={right}:h={sz_h}:color=red@0.28:t=fill")

    stroke = max(3, int(round(4 * min(sx, sy))))
    filters.append(
        f"drawbox=x={left}:y={top}:w={sz_w}:h={sz_h}:color=0x00E676@0.95:t={stroke}"
    )
    scaled_box = {"x": left, "y": top, "width": sz_w, "height": sz_h}
    return filters, scaled_box


def generate_contact_sheet(
    video_path: Path,
    platform_spec: Dict[str, Any],
    output_png: Path,
    report_json: Optional[Path] = None,
    cols: int = 3,
    rows: int = 2,
    tile_width: int = 360,
    draw_safezone: bool = True,
) -> Dict[str, Any]:
    if not video_path.is_file():
        raise FileNotFoundError(f"Input video not found: {video_path}")
    if cols < 1 or rows < 1 or tile_width < 64:
        raise ValueError("--cols, --rows must be >= 1 and --tile-width >= 64.")

    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    if not ffmpeg_bin or not ffprobe_bin:
        raise RuntimeError("ffmpeg and ffprobe must be installed and available on PATH.")

    width, height, duration = _probe_video(ffprobe_bin, video_path)
    count = cols * rows
    timestamps = _compute_timestamps(duration, count)

    sample_fps = count / max(duration * 0.96, 0.25)
    vf_parts: List[str] = [f"fps={sample_fps:.6f}"]
    scaled_box: Optional[Dict[str, int]] = None
    if draw_safezone:
        sz_filters, scaled_box = _build_safezone_filters(width, height, platform_spec)
        vf_parts.extend(sz_filters)
    vf_parts.append(f"scale={tile_width}:-2")
    vf_parts.append(f"tile={cols}x{rows}:padding=6:margin=6:color=0x111114")

    output_png.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_bin,
        "-y",
        "-hide_banner",
        "-loglevel",
        "error",
        "-i",
        str(video_path),
        "-vf",
        ",".join(vf_parts),
        "-frames:v",
        "1",
        str(output_png),
    ]
    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120
    )
    if proc.returncode != 0 or not output_png.is_file():
        detail = proc.stderr.strip() or f"exit code {proc.returncode}"
        raise RuntimeError(f"ffmpeg contact-sheet failed: {detail}")

    report = {
        "input": str(video_path),
        "platform": platform_spec["platform"],
        "output_png": str(output_png),
        "grid": f"{cols}x{rows}",
        "tile_count": count,
        "video_dimensions": {"width": width, "height": height},
        "duration_sec": round(duration, 3),
        "timestamps_sec": timestamps,
        "safe_zone_drawn": draw_safezone,
        "scaled_safe_zone": scaled_box,
    }
    if report_json is not None:
        _write_json(report_json, report)
    return report


def cmd_contact_sheet(args: argparse.Namespace, platform_spec: Dict[str, Any]) -> int:
    try:
        report = generate_contact_sheet(
            video_path=Path(args.input),
            platform_spec=platform_spec,
            output_png=Path(args.output),
            report_json=Path(args.report) if args.report else None,
            cols=args.cols,
            rows=args.rows,
            tile_width=args.tile_width,
            draw_safezone=not args.no_safezone,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(
        f"Success! Contact sheet ({report['grid']}, safe_zone={report['safe_zone_drawn']}) "
        f"written to: {report['output_png']}"
    )
    return 0
