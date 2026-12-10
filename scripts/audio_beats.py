#!/usr/bin/env python3
"""
Purpose: Real audio beat, onset, and energy-drop analyzer for /video-director (supports
         optional librosa precision with automatic Python 3.14 stdlib + FFmpeg PCM fallback).
Reused In: scripts/video_director.py (`audio-beats` subcommand)
Key Entrypoints: analyze_audio_beats(), cmd_audio_beats()
"""

import argparse
import array
import json
import math
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SAMPLE_RATE = 22050
HOP_SAMPLES = 512


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _fold_bpm(bpm: float, min_bpm: float, max_bpm: float) -> float:
    if bpm <= 0.0:
        return 120.0
    while bpm > max_bpm and bpm / 2.0 >= min_bpm:
        bpm /= 2.0
    while bpm < min_bpm and bpm * 2.0 <= max_bpm:
        bpm *= 2.0
    return round(float(bpm), 2)


def _build_scene_slots(
    bpm: float, duration: float, fps: int, beats_per_scene: int
) -> List[Dict[str, Any]]:
    beat_sec = 60.0 / max(bpm, 1.0)
    scene_dur = beat_sec * max(1, beats_per_scene)
    slots: List[Dict[str, Any]] = []
    cursor = 0.0
    scene_idx = 1
    while cursor < duration - 1e-6:
        end_t = min(duration, round(cursor + scene_dur, 4))
        start_f = int(round(cursor * fps))
        end_f = int(round(end_t * fps))
        slots.append(
            {
                "scene_index": scene_idx,
                "start_sec": round(cursor, 4),
                "end_sec": end_t,
                "duration_sec": round(end_t - cursor, 4),
                "start_frame": start_f,
                "end_frame": end_f,
                "frame_count": max(1, end_f - start_f),
                "beats": round((end_t - cursor) / beat_sec, 2),
            }
        )
        cursor = end_t
        scene_idx += 1
    return slots


def _analyze_with_librosa(
    input_path: Path,
    fps: int,
    beats_per_scene: int,
    min_bpm: float,
    max_bpm: float,
) -> Dict[str, Any]:
    import librosa  # type: ignore
    import numpy as np  # type: ignore

    y, sr = librosa.load(str(input_path), sr=SAMPLE_RATE, mono=True)
    duration = float(len(y)) / float(sr) if sr > 0 else 0.0
    if duration <= 0.0:
        raise ValueError("Input audio stream is empty (0 samples).")

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP_SAMPLES)
    tempo, beat_frames = librosa.beat.beat_track(
        onset_envelope=onset_env, sr=sr, hop_length=HOP_SAMPLES, trim=False
    )
    raw_bpm = float(np.atleast_1d(tempo)[0]) if len(np.atleast_1d(tempo)) else 120.0
    bpm = _fold_bpm(raw_bpm, min_bpm, max_bpm)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=HOP_SAMPLES)

    max_onset = float(np.max(onset_env)) if len(onset_env) else 1.0
    if max_onset <= 0.0:
        max_onset = 1.0

    beats: List[Dict[str, Any]] = []
    for idx, t in enumerate(beat_times):
        t_val = round(float(t), 4)
        if t_val > duration + 1e-4:
            break
        bf = int(beat_frames[idx]) if idx < len(beat_frames) else 0
        strength = float(onset_env[min(max(0, bf), len(onset_env) - 1)]) / max_onset
        beats.append(
            {
                "beat_index": idx,
                "bar": (idx // 4) + 1,
                "beat_in_bar": (idx % 4) + 1,
                "time_sec": t_val,
                "frame": int(round(t_val * fps)),
                "strength": round(min(1.0, max(0.0, strength)), 3),
            }
        )

    rms = librosa.feature.rms(y=y, hop_length=HOP_SAMPLES)[0]
    drops = _detect_rms_drops(rms.tolist(), sr / HOP_SAMPLES, fps)
    warnings: List[str] = []
    if not beats:
        warnings.append("No clear beats detected by librosa; verify track has percussive transients.")

    return {
        "input": str(input_path),
        "engine": "librosa",
        "bpm": bpm,
        "fps": fps,
        "duration_sec": round(duration, 4),
        "total_frames": int(round(duration * fps)),
        "beat_interval_sec": round(60.0 / bpm, 4),
        "beats_per_scene": beats_per_scene,
        "total_beats": len(beats),
        "beats": beats,
        "drops": drops,
        "scene_slots": _build_scene_slots(bpm, duration, fps, beats_per_scene),
        "warnings": warnings,
    }


def _decode_pcm_with_ffmpeg(input_path: Path) -> Tuple[List[float], int]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg must be installed and available on PATH for audio analysis.")

    with tempfile.TemporaryDirectory() as tmp:
        wav_path = Path(tmp) / "mono.wav"
        cmd = [
            ffmpeg_bin,
            "-y",
            "-hide_banner",
            "-loglevel",
            "error",
            "-i",
            str(input_path),
            "-vn",
            "-ac",
            "1",
            "-ar",
            str(SAMPLE_RATE),
            "-f",
            "wav",
            "-acodec",
            "pcm_s16le",
            str(wav_path),
        ]
        proc = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120
        )
        if proc.returncode != 0 or not wav_path.is_file():
            detail = proc.stderr.strip() or f"exit code {proc.returncode}"
            raise RuntimeError(f"ffmpeg could not decode audio stream: {detail}")

        with wave.open(str(wav_path), "rb") as wf:
            sr = wf.getframerate()
            raw = wf.readframes(wf.getnframes())

    samples_arr = array.array("h")
    samples_arr.frombytes(raw)
    if sys.byteorder != "little":
        samples_arr.byteswap()
    samples = [s / 32768.0 for s in samples_arr]
    return samples, sr


def _compute_rms_and_flux(samples: List[float], hop: int) -> Tuple[List[float], List[float]]:
    rms_list: List[float] = []
    for start in range(0, len(samples), hop):
        chunk = samples[start : start + hop]
        if not chunk:
            break
        mean_sq = sum(x * x for x in chunk) / len(chunk)
        rms_list.append(math.sqrt(mean_sq))

    flux: List[float] = [0.0]
    for i in range(1, len(rms_list)):
        flux.append(max(0.0, rms_list[i] - rms_list[i - 1]))
    return rms_list, flux


def _detect_onset_peaks(flux: List[float], env_rate: float) -> List[Tuple[int, float]]:
    if len(flux) < 3:
        return []
    win = max(3, int(round(0.35 * env_rate)))
    min_gap = max(1, int(round(0.22 * env_rate)))
    global_max = max(flux) or 1.0

    peaks: List[Tuple[int, float]] = []
    last_idx = -min_gap
    for i in range(1, len(flux) - 1):
        val = flux[i]
        if val <= flux[i - 1] or val < flux[i + 1]:
            continue
        lo = max(0, i - win)
        hi = min(len(flux), i + win + 1)
        local = flux[lo:hi]
        mean = sum(local) / len(local)
        var = sum((x - mean) ** 2 for x in local) / len(local)
        thresh = max(mean + 1.35 * math.sqrt(var), global_max * 0.08)
        if val >= thresh and (i - last_idx) >= min_gap:
            peaks.append((i, val / global_max))
            last_idx = i
    return peaks


def _estimate_bpm_autocorr(
    flux: List[float], env_rate: float, min_bpm: float, max_bpm: float
) -> Tuple[float, bool]:
    min_lag = max(1, int(round((60.0 / max_bpm) * env_rate)))
    max_lag = max(min_lag + 1, int(round((60.0 / min_bpm) * env_rate)))
    n = len(flux)
    if n <= min_lag + 2 or max(flux, default=0.0) <= 1e-6:
        return 120.0, True

    mean = sum(flux) / n
    centered = [x - mean for x in flux]

    best_lag = min_lag
    best_score = -1.0
    upper_lag = min(max_lag, n - 1)
    for lag in range(min_lag, upper_lag + 1):
        overlap = n - lag
        if overlap <= 0:
            break
        corr = sum(centered[i] * centered[i + lag] for i in range(overlap)) / overlap
        if corr > best_score:
            best_score = corr
            best_lag = lag

    if best_score <= 0.0:
        return 120.0, True
    bpm = 60.0 * env_rate / float(best_lag)
    return _fold_bpm(bpm, min_bpm, max_bpm), False


def _detect_rms_drops(rms: List[float], env_rate: float, fps: int) -> List[Dict[str, Any]]:
    if len(rms) < 4:
        return []
    peak_rms = max(rms)
    if peak_rms <= 1e-6:
        return []
    norm = [r / peak_rms for r in rms]
    win = max(2, int(round(1.0 * env_rate)))
    min_gap = max(1, int(round(2.0 * env_rate)))

    candidates: List[Tuple[float, int]] = []
    for i in range(win, len(norm)):
        prev_avg = sum(norm[i - win : i]) / win
        jump = norm[i] - prev_avg
        if jump >= 0.25 and norm[i] >= 0.55:
            candidates.append((jump, i))

    candidates.sort(key=lambda item: item[0], reverse=True)
    selected: List[Tuple[int, float]] = []
    for jump, idx in candidates:
        if all(abs(idx - kept_idx) >= min_gap for kept_idx, _ in selected):
            selected.append((idx, jump))
        if len(selected) >= 8:
            break

    selected.sort(key=lambda item: item[0])
    return [
        {
            "time_sec": round(idx / env_rate, 4),
            "frame": int(round((idx / env_rate) * fps)),
            "energy_jump": round(jump, 3),
        }
        for idx, jump in selected
    ]


def _analyze_with_ffmpeg_pcm(
    input_path: Path,
    fps: int,
    beats_per_scene: int,
    min_bpm: float,
    max_bpm: float,
    fallback_note: Optional[str] = None,
) -> Dict[str, Any]:
    samples, sr = _decode_pcm_with_ffmpeg(input_path)
    duration = len(samples) / float(sr) if sr > 0 else 0.0
    if duration <= 0.0:
        raise ValueError("Input media contains an empty audio track.")

    rms, flux = _compute_rms_and_flux(samples, HOP_SAMPLES)
    env_rate = float(sr) / float(HOP_SAMPLES)
    peaks = _detect_onset_peaks(flux, env_rate)
    bpm, silent_fallback = _estimate_bpm_autocorr(flux, env_rate, min_bpm, max_bpm)
    beat_interval = 60.0 / bpm

    anchor_t = 0.0
    first_window = [p for p in peaks if (p[0] / env_rate) <= beat_interval * 1.1]
    if first_window:
        strongest = max(first_window, key=lambda p: p[1])
        anchor_t = strongest[0] / env_rate

    peak_times = [(idx / env_rate, strength) for idx, strength in peaks]
    beats: List[Dict[str, Any]] = []
    t = anchor_t
    idx = 0
    while t <= duration + 1e-4:
        snapped_t = t
        strength = 0.5
        nearest = min(peak_times, key=lambda p: abs(p[0] - t), default=None)
        if nearest and abs(nearest[0] - t) <= 0.06:
            snapped_t = nearest[0]
            strength = nearest[1]
        t_val = round(snapped_t, 4)
        beats.append(
            {
                "beat_index": idx,
                "bar": (idx // 4) + 1,
                "beat_in_bar": (idx % 4) + 1,
                "time_sec": t_val,
                "frame": int(round(t_val * fps)),
                "strength": round(min(1.0, max(0.0, strength)), 3),
            }
        )
        t += beat_interval
        idx += 1

    warnings: List[str] = []
    if fallback_note:
        warnings.append(fallback_note)
    if silent_fallback:
        warnings.append("Audio appears flat or silent; defaulted to 120.0 BPM.")

    return {
        "input": str(input_path),
        "engine": "ffmpeg-pcm-fallback",
        "bpm": bpm,
        "fps": fps,
        "duration_sec": round(duration, 4),
        "total_frames": int(round(duration * fps)),
        "beat_interval_sec": round(beat_interval, 4),
        "beats_per_scene": beats_per_scene,
        "total_beats": len(beats),
        "beats": beats,
        "drops": _detect_rms_drops(rms, env_rate, fps),
        "scene_slots": _build_scene_slots(bpm, duration, fps, beats_per_scene),
        "warnings": warnings,
    }


def analyze_audio_beats(
    input_path: Path,
    fps: int = 30,
    beats_per_scene: int = 4,
    engine: str = "auto",
    min_bpm: float = 70.0,
    max_bpm: float = 180.0,
) -> Dict[str, Any]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input audio/video file not found: {input_path}")
    if fps <= 0 or beats_per_scene < 1:
        raise ValueError("--fps must be > 0 and --beats-per-scene >= 1.")

    if engine == "librosa":
        try:
            return _analyze_with_librosa(input_path, fps, beats_per_scene, min_bpm, max_bpm)
        except ImportError as exc:
            raise RuntimeError(
                "librosa is not installed in the active Python environment. "
                "Run with `uv run --with librosa python scripts/video_director.py audio-beats ...` "
                "or pass `--engine ffmpeg` for the zero-dependency PCM fallback."
            ) from exc

    if engine == "auto":
        try:
            return _analyze_with_librosa(input_path, fps, beats_per_scene, min_bpm, max_bpm)
        except ImportError:
            note = (
                "librosa not installed; used zero-dependency ffmpeg-pcm-fallback. "
                "For studio-grade beat tracking run: uv run --with librosa python scripts/video_director.py audio-beats ..."
            )
            return _analyze_with_ffmpeg_pcm(
                input_path, fps, beats_per_scene, min_bpm, max_bpm, fallback_note=note
            )

    if engine == "ffmpeg":
        return _analyze_with_ffmpeg_pcm(input_path, fps, beats_per_scene, min_bpm, max_bpm)

    raise ValueError(f"Unsupported engine '{engine}'. Expected auto|librosa|ffmpeg.")


def cmd_audio_beats(args: argparse.Namespace) -> int:
    try:
        report = analyze_audio_beats(
            input_path=Path(args.input),
            fps=args.fps,
            beats_per_scene=args.beats_per_scene,
            engine=args.engine,
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out_path = _write_json(Path(args.output), report)
    print(
        f"Success! Detected {report['bpm']} BPM ({report['total_beats']} beats, "
        f"{len(report['drops'])} drops via {report['engine']}) -> {out_path}"
    )
    return 0
