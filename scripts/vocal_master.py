#!/usr/bin/env python3
"""
Purpose: Zero-Cut Studio Vocal Mastering engine for /video-director.
         Bridges multi-take voice recordings with true equal-power (qsin) crossfades,
         applies a broadcast vocal chain (80Hz HPF, optional FFT denoise, clarity EQ,
         de-ess, gentle compression, 2-pass linear -16 LUFS loudnorm, 48kHz resample
         before -4 dBFS true-peak limiter), hard-blocks any background music per
         Immutable Zero-Music Policy, and verifies final EBU R128 loudness.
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
SUPPORTED_EXTS = {".wav", ".m4a", ".aac", ".mp3", ".flac"}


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
    if ext not in SUPPORTED_EXTS:
        raise ValueError(f"Unsupported output extension '{ext}'. Supported: {sorted(SUPPORTED_EXTS)}")
    if ext == ".wav":
        return ["-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    if ext in (".m4a", ".aac"):
        return ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    if ext == ".mp3":
        return ["-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
    return ["-c:a", "flac", "-ar", "48000", "-ac", "2"]


def _build_pre_loudnorm_graph(
    inputs: List[Path], denoise: bool, crossfade_sec: float
) -> Tuple[List[str], str]:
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
            # True equal-power quarter-sine crossfade (prevents -3 dB mid-splice dip)
            filter_parts.append(
                f"[{cur}][{nxt}]acrossfade=d={crossfade_sec:.4f}:c1=qsin:c2=qsin[{out_lbl}]"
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
        ]
    )
    filter_parts.append(f"[{stitched_label}]{','.join(vocal_chain)}[vo_pre]")
    return filter_parts, "vo_pre"


def _measure_loudnorm_pass1(
    ffmpeg_bin: str, inputs: List[Path], pre_parts: List[str], pre_label: str
) -> Optional[Dict[str, str]]:
    cmd: List[str] = [ffmpeg_bin, "-hide_banner", "-nostats"]
    for inp in inputs:
        cmd.extend(["-i", str(inp)])
    parts = list(pre_parts) + [f"[{pre_label}]loudnorm=I=-16:TP=-4:LRA=7:print_format=json[ln_null]"]
    cmd.extend(["-filter_complex", ";".join(parts), "-map", "[ln_null]", "-f", "null", "-"])
    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180
    )
    if proc.returncode != 0:
        return None
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", proc.stderr or "", flags=re.DOTALL)
    if not matches:
        return None
    try:
        parsed = json.loads(matches[-1])
    except json.JSONDecodeError:
        return None
    required = ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")
    for k in required:
        val = str(parsed.get(k, "")).strip()
        if not val or val.lower() in ("-inf", "inf", "nan"):
            return None
    return {k: str(parsed[k]).strip() for k in required}


def master_vocal(
    inputs: List[Path],
    output_audio: Path,
    music_path: Optional[Path] = None,
    denoise: bool = False,
    crossfade_sec: float = 0.045,
    music_gain_db: Optional[float] = None,
    report_path: Optional[Path] = None,
) -> Dict[str, Any]:
    if not inputs:
        raise ValueError("At least one input audio file is required.")
    for inp in inputs:
        if not inp.is_file():
            raise FileNotFoundError(f"Input audio not found: {inp}")
    if music_path is not None or music_gain_db is not None:
        raise ValueError(
            "Blocked by Immutable Zero-Music Policy: background music and --music-gain-db are strictly forbidden. "
            "Use voiceover and clean non-musical SFX only (see POLICY_LOCK.md)."
        )
    if crossfade_sec < 0.005 or crossfade_sec > 0.5:
        raise ValueError("--crossfade-sec must be between 0.005 and 0.5 seconds.")

    codec_args = _codec_args_for_output(output_audio)
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg must be installed and available on PATH.")

    pre_parts, pre_label = _build_pre_loudnorm_graph(inputs, denoise, crossfade_sec)
    measured = _measure_loudnorm_pass1(ffmpeg_bin, inputs, pre_parts, pre_label)

    if measured:
        loudnorm_filter = (
            "loudnorm=I=-16:TP=-4:LRA=7:linear=true:"
            f"measured_I={measured['input_i']}:measured_TP={measured['input_tp']}:"
            f"measured_LRA={measured['input_lra']}:measured_thresh={measured['input_thresh']}:"
            f"offset={measured['target_offset']}"
        )
        loudnorm_mode = "two-pass-linear"
    else:
        loudnorm_filter = "loudnorm=I=-16:TP=-4:LRA=7"
        loudnorm_mode = "single-pass-fallback"

    # Resample to 48 kHz BEFORE alimiter so downsampling from loudnorm's internal 192 kHz
    # cannot recreate inter-sample true peaks above -4 dBFS.
    post_chain = (
        f"[{pre_label}]{loudnorm_filter},aresample=48000,"
        f"alimiter=limit={TRUE_PEAK_LIMIT_LINEAR}:level=false:attack=5:release=50[vo_clean]"
    )
    filter_parts = list(pre_parts) + [post_chain]

    output_audio.parent.mkdir(parents=True, exist_ok=True)
    cmd: List[str] = [ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error"]
    for inp in inputs:
        cmd.extend(["-i", str(inp)])
    cmd.extend(["-filter_complex", ";".join(filter_parts), "-map", "[vo_clean]"])
    cmd.extend(codec_args)
    cmd.append(str(output_audio))

    proc = subprocess.run(
        cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180
    )
    if proc.returncode != 0 or not output_audio.is_file():
        detail = proc.stderr.strip() or f"exit code {proc.returncode}"
        raise RuntimeError(f"ffmpeg vocal-master failed: {detail}")

    lufs, true_peak = _measure_ebur128(ffmpeg_bin, output_audio)
    lufs_ok = lufs is not None and -18.0 <= lufs <= -14.0
    tp_ok = true_peak is None or true_peak <= -3.5
    report = {
        "inputs": [str(p) for p in inputs],
        "take_count": len(inputs),
        "crossfade_curve": "qsin" if len(inputs) > 1 else None,
        "crossfade_sec": crossfade_sec if len(inputs) > 1 else 0.0,
        "denoise_applied": denoise,
        "loudnorm_mode": loudnorm_mode,
        "audio_policy": "ZERO_MUSIC_ENFORCED",
        "output_audio": str(output_audio),
        "metrics": {
            "integrated_lufs": lufs,
            "true_peak_dbfs": true_peak,
            "target_lufs": -16.0,
            "target_true_peak_dbfs": -4.0,
        },
        "status": "PASS" if (lufs_ok and tp_ok) else "WARN",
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
        f"Success! Mastered {report['take_count']} take(s) [{report['status']}, {report['loudnorm_mode']}] "
        f"-> {report['output_audio']} [LUFS={m['integrated_lufs']}, TruePeak={m['true_peak_dbfs']} dBFS]"
    )
    if getattr(args, "strict", False) and report["status"] != "PASS":
        return 1
    return 0
