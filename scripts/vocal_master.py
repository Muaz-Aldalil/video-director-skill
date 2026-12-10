#!/usr/bin/env python3
"""
Purpose: Zero-Cut Studio Vocal Mastering & Auto-Ducking engine for /video-director.
         Seamlessly bridges multi-take voice recordings with equal-power crossfades,
         applies a broadcast vocal chain (high-pass, optional FFT denoise, clarity EQ,
         de-ess, gentle compression, -16 LUFS loudnorm, -4 dBFS true-peak limiter),
         optionally sidechain-ducks background music, and verifies final EBU R128 loudness.
Reused In: scripts/video_director.py (`vocal-master` subcommand)
Key Entrypoints: master_vocal(), cmd_vocal_master()
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# -4.0 dBFS linear amplitude = 10 ** (-4 / 20) ~= 0.631
TRUE_PEAK_LIMIT_LINEAR = "0.63"


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _measure_ebur128(ffmpeg_bin: str, audio_path: Path) -> Tuple[Optional[float], Optional[float]]:
    cmd = [
        ffmpeg_bin,
        "-hide_banner",
        "-nostats",
        "-i",
        str(audio_path),
        "-af",
        "ebur128=peak=true",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120
    )
    stderr = proc.stderr or ""
    lufs_matches = re.findall(r"^\s*I:\s*(-?\d+(?:\.\d+)?)\s*LUFS", stderr, flags=re.MULTILINE)
    peak_matches = re.findall(r"^\s*Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS", stderr, flags=re.MULTILINE)
    lufs = float(lufs_matches[-1]) if lufs_matches else None
    peak = float(peak_matches[-1]) if peak_matches else None
    return lufs, peak


def _codec_args_for_output(output_path: Path) -> List[str]:
    ext = output_path.suffix.lower()
    if ext == ".wav":
        return ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    if ext in (".m4a", ".aac"):
        return ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    if ext == ".mp3":
        return ["-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    if ext == ".flac":
        return ["-c:a", "flac", "-ar", "48000", "-ac", "2"]
    return ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]


def master_vocal(
    inputs: List[Path],
    output_audio: Path,
    music_path: Optional[Path] = None,
    denoise: bool = False,
    crossfade_sec: float = 0.045,
    music_gain_db: float = -12.0,
    report_path: Optional[Path] = None,
) -> Dict[str, Any]:
    if not inputs:
        raise ValueError("At least one input audio file is required.")
    for inp in inputs:
        if not inp.is_file():
            raise FileNotFoundError(f"Input audio not found: {inp}")
    if music_path is not None and not music_path.is_file():
        raise FileNotFoundError(f"Music bed file not found: {music_path}")
    if crossfade_sec < 0.005 or crossfade_sec > 0.5:
        raise ValueError("--crossfade-sec must be between 0.005 and 0.5 seconds.")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg must be installed and available on PATH.")

    cmd: List[str] = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error"]
    for inp in inputs:
        cmd.extend(["-i", str(inp)])
    if music_path is not None:
        cmd.extend(["-i", str(music_path)])

    filter_parts: List[str] = []
    norm_labels: List[str] = []
    for idx in range(len(inputs)):
        lbl = f"vin{idx}"
        filter_parts.append(
            f"[{idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[{lbl}]"
        )
        norm_labels.append(lbl)

    if len(norm_labels) == 1:
        stitched_label = norm_labels[0]
    else:
        cur = norm_labels[0]
        for idx, nxt in enumerate(norm_labels[1:], start=1):
            out_lbl = f"vstitch{idx}"
            filter_parts.append(
                f"[{cur}][{nxt}]acrossfade=d={crossfade_sec:.4f}:c1=tri:c2=tri[{out_lbl}]"
            )
            cur = out_lbl
        stitched_label = cur

    vocal_chain = ["highpass=f=80"]
    if denoise:
        vocal_chain.append("afftdn=nf=-25")
    vocal_chain.extend(
        [
            "equalizer=f=3000:t=q:w=1.2:g=1.5",
            "equalizer=f=6500:t=q:w=2.0:g=-2.5",
            "acompressor=threshold=0.125:ratio=2.5:attack=15:release=150:makeup=1.25",
            "loudnorm=I=-16:TP=-4:LRA=7",
            f"alimiter=limit={TRUE_PEAK_LIMIT_LINEAR}:level=false:attack=5:release=50",
        ]
    )
    filter_parts.append(f"[{stitched_label}]{','.join(vocal_chain)}[vo_clean]")

    if music_path is None:
        final_label = "vo_clean"
    else:
        music_idx = len(inputs)
        filter_parts.append(
            f"[{music_idx}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,"
            f"volume={music_gain_db:.2f}dB[music_adj]"
        )
        filter_parts.append("[vo_clean]asplit=2[v_mix][v_sc]")
        filter_parts.append(
            "[music_adj][v_sc]sidechaincompress=threshold=0.03:ratio=4:attack=150:release=300[music_ducked]"
        )
        filter_parts.append(
            "[v_mix][music_ducked]amix=inputs=2:duration=first:dropout_transition=0.25:normalize=0,"
            f"loudnorm=I=-16:TP=-4:LRA=7,alimiter=limit={TRUE_PEAK_LIMIT_LINEAR}:level=false:attack=5:release=50[final_mix]"
        )
        final_label = "final_mix"

    output_audio.parent.mkdir(parents=True, exist_ok=True)
    cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", f"[{final_label}]"])
    cmd.extend(_codec_args_for_output(output_audio))
    cmd.append(str(output_audio))

    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180
    )
    if proc.returncode != 0 or not output_audio.is_file():
        detail = proc.stderr.strip() or f"exit code {proc.returncode}"
        raise RuntimeError(f"ffmpeg vocal-master failed: {detail}")

    lufs, true_peak = _measure_ebur128(ffmpeg_bin, output_audio)
    report = {
        "inputs": [str(p) for p in inputs],
        "take_count": len(inputs),
        "crossfade_sec": crossfade_sec if len(inputs) > 1 else 0.0,
        "denoise_applied": denoise,
        "music_bed": str(music_path) if music_path else None,
        "music_gain_db": music_gain_db if music_path else None,
        "output_audio": str(output_audio),
        "metrics": {
            "integrated_lufs": lufs,
            "true_peak_dbfs": true_peak,
            "target_lufs": -16.0,
            "target_true_peak_dbfs": -4.0,
        },
        "status": "PASS"
        if (lufs is not None and -18.5 <= lufs <= -13.5 and (true_peak is None or true_peak <= -3.0))
        else "WARN",
    }
    if report_path is not None:
        _write_json(report_path, report)
    return report


def cmd_vocal_master(args: argparse.Namespace) -> int:
    try:
        report = master_vocal(
            inputs=[Path(p) for p in args.input],
            output_audio=Path(args.output),
            music_path=Path(args.music) if args.music else None,
            denoise=args.denoise,
            crossfade_sec=args.crossfade_sec,
            music_gain_db=args.music_gain_db,
            report_path=Path(args.report) if args.report else None,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    m = report["metrics"]
    print(
        f"Success! Mastered {report['take_count']} take(s) -> {report['output_audio']} "
        f"[LUFS={m['integrated_lufs']}, TruePeak={m['true_peak_dbfs']} dBFS]"
    )
    return 0
