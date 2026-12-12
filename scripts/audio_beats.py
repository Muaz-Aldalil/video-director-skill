#!/usr/bin/env python3
"""
Purpose: Zero-Music Speech Cadence, Pause/Phrase Boundary & Transient Peak Analyzer
         (`audio-beats`) for /video-director. Supports native speech/SFX cadence analysis
         (`--mode cadence`: phrase pauses + emphatic peaks) and rhythmic transient tracking
         (`--mode beats`: optional librosa or zero-dep FFmpeg PCM fallback).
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
    bpm: float, duration: float, fps: int, beats_per_scene: int, anchor_t: float = 0.0
) -> List[Dict[str, Any]]:
    beat_sec = 60.0 / max(bpm, 1.0)
    scene_dur = beat_sec * max(1, beats_per_scene)
    slots: List[Dict[str, Any]] = []
    cursor, scene_idx = 0.0, 1
    first_end = anchor_t + scene_dur if (0.0 < anchor_t < beat_sec) else scene_dur
    while cursor < duration - 1e-6:
        end_t = min(duration, round(first_end if scene_idx == 1 else (cursor + scene_dur), 4))
        start_f, end_f = int(round(cursor * fps)), int(round(end_t * fps))
        slots.append({
            "scene_index": scene_idx, "start_sec": round(cursor, 4), "end_sec": end_t,
            "duration_sec": round(end_t - cursor, 4), "start_frame": start_f, "end_frame": end_f,
            "frame_count": max(1, end_f - start_f), "beats": round((end_t - cursor) / beat_sec, 2),
        })
        cursor = end_t
        scene_idx += 1
    return slots


def _decode_pcm_with_ffmpeg(input_path: Path) -> Tuple[List[float], int]:
    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg must be installed and available on PATH for audio analysis.")

    with tempfile.TemporaryDirectory() as tmp:
        wav_path = Path(tmp) / "mono.wav"
        cmd = [
            ffmpeg_bin, "-y", "-hide_banner", "-loglevel", "error", "-i", str(input_path),
            "-vn", "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "wav", "-acodec", "pcm_s16le", str(wav_path),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        if proc.returncode != 0 or not wav_path.is_file():
            raise RuntimeError(f"ffmpeg could not decode audio stream: {proc.stderr.strip() or proc.returncode}")
        with wave.open(str(wav_path), "rb") as wf:
            sr, raw = wf.getframerate(), wf.readframes(wf.getnframes())

    arr = array.array("h")
    arr.frombytes(raw)
    if sys.byteorder != "little":
        arr.byteswap()
    return [s / 32768.0 for s in arr], sr


def _compute_rms_and_flux(samples: List[float], hop: int) -> Tuple[List[float], List[float]]:
    rms_list: List[float] = []
    for start in range(0, len(samples), hop):
        chunk = samples[start : start + hop]
        if not chunk:
            break
        rms_list.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)))
    flux = [0.0] + [max(0.0, rms_list[i] - rms_list[i - 1]) for i in range(1, len(rms_list))]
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
        local = flux[max(0, i - win) : min(len(flux), i + win + 1)]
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
    best_lag, best_score = min_lag, -1.0
    for lag in range(min_lag, min(max_lag, n - 1) + 1):
        overlap = n - lag
        if overlap <= 0:
            break
        corr = sum(centered[i] * centered[i + lag] for i in range(overlap)) / overlap
        if corr > best_score:
            best_score, best_lag = corr, lag

    if best_score <= 0.0:
        return 120.0, True
    return _fold_bpm(60.0 * env_rate / float(best_lag), min_bpm, max_bpm), False


def _detect_rms_drops(rms: List[float], env_rate: float, fps: int) -> List[Dict[str, Any]]:
    peak_rms = max(rms, default=0.0)
    if len(rms) < 4 or peak_rms <= 1e-6:
        return []
    norm = [r / peak_rms for r in rms]
    win, min_gap = max(2, int(round(1.0 * env_rate))), max(1, int(round(2.0 * env_rate)))
    candidates: List[Tuple[float, int]] = []
    for i in range(win, len(norm)):
        jump = norm[i] - (sum(norm[i - win : i]) / win)
        if jump >= 0.25 and norm[i] >= 0.55:
            candidates.append((jump, i))
    candidates.sort(key=lambda item: item[0], reverse=True)
    selected: List[Tuple[int, float]] = []
    for jump, idx in candidates:
        if all(abs(idx - kept) >= min_gap for kept, _ in selected):
            selected.append((idx, jump))
        if len(selected) >= 8:
            break
    selected.sort(key=lambda item: item[0])
    return [
        {"time_sec": round(idx / env_rate, 4), "frame": int(round((idx / env_rate) * fps)), "energy_jump": round(jump, 3)}
        for idx, jump in selected
    ]


def _detect_speech_phrases_and_pauses(
    rms: List[float], env_rate: float, duration: float, fps: int
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Detect natural spoken phrase segments and inter-phrase pauses for Zero-Music visual cutting."""
    peak_rms = max(rms, default=0.0)
    if peak_rms <= 1e-6:
        return [], []
    thresh = peak_rms * 0.12
    min_pause_frames = max(2, int(round(0.18 * env_rate)))
    pauses: List[Dict[str, Any]] = []
    run_start: Optional[int] = None
    for i, val in enumerate(rms):
        if val < thresh:
            if run_start is None:
                run_start = i
        else:
            if run_start is not None and (i - run_start) >= min_pause_frames:
                ps, pe = round(run_start / env_rate, 4), round(i / env_rate, 4)
                mid = round((ps + pe) / 2.0, 4)
                pauses.append({
                    "start_sec": ps, "end_sec": pe, "duration_sec": round(pe - ps, 4),
                    "cut_point_sec": mid, "cut_frame": int(round(mid * fps)),
                })
            run_start = None

    phrases: List[Dict[str, Any]] = []
    cursor = 0.0
    for p in pauses:
        if p["start_sec"] - cursor >= 0.2:
            phrases.append({
                "phrase_index": len(phrases) + 1, "start_sec": round(cursor, 4), "end_sec": p["start_sec"],
                "duration_sec": round(p["start_sec"] - cursor, 4),
                "start_frame": int(round(cursor * fps)), "end_frame": int(round(p["start_sec"] * fps)),
            })
        cursor = p["end_sec"]
    if duration - cursor >= 0.2:
        phrases.append({
            "phrase_index": len(phrases) + 1, "start_sec": round(cursor, 4), "end_sec": round(duration, 4),
            "duration_sec": round(duration - cursor, 4),
            "start_frame": int(round(cursor * fps)), "end_frame": int(round(duration * fps)),
        })
    return phrases, pauses


def _analyze_speech_cadence(input_path: Path, fps: int) -> Dict[str, Any]:
    samples, sr = _decode_pcm_with_ffmpeg(input_path)
    duration = len(samples) / float(sr) if sr > 0 else 0.0
    if duration <= 0.0:
        raise ValueError("Input media contains an empty audio track.")

    rms, flux = _compute_rms_and_flux(samples, HOP_SAMPLES)
    env_rate = float(sr) / float(HOP_SAMPLES)
    phrases, pauses = _detect_speech_phrases_and_pauses(rms, env_rate, duration, fps)
    peaks = _detect_onset_peaks(flux, env_rate)
    drops = _detect_rms_drops(rms, env_rate, fps)

    markers = (
        [{"kind": "phrase_start", "time_sec": ph["start_sec"], "frame": ph["start_frame"], "strength": 1.0} for ph in phrases]
        + [{"kind": "pause_cut", "time_sec": p["cut_point_sec"], "frame": p["cut_frame"], "strength": 0.85} for p in pauses]
    )
    markers.sort(key=lambda m: m["time_sec"])
    transients = [
        {"time_sec": round(idx / env_rate, 4), "frame": int(round((idx / env_rate) * fps)), "strength": round(min(1.0, max(0.0, s)), 3)}
        for idx, s in peaks
    ]
    total_f = int(round(duration * fps))
    scene_slots = [
        {
            "scene_index": ph["phrase_index"], "start_sec": ph["start_sec"], "end_sec": ph["end_sec"],
            "duration_sec": ph["duration_sec"], "start_frame": ph["start_frame"], "end_frame": ph["end_frame"],
            "frame_count": max(1, ph["end_frame"] - ph["start_frame"]),
        }
        for ph in phrases
    ] or [{"scene_index": 1, "start_sec": 0.0, "end_sec": round(duration, 4), "duration_sec": round(duration, 4), "start_frame": 0, "end_frame": total_f, "frame_count": max(1, total_f)}]

    return {
        "input": str(input_path), "mode": "cadence", "engine": "ffmpeg-speech-cadence", "fps": fps,
        "duration_sec": round(duration, 4), "total_frames": total_f,
        "phrase_count": len(phrases), "pause_count": len(pauses),
        "phrases": phrases, "pauses": pauses, "cadence_markers": markers, "beats": markers,
        "transient_hits": transients, "drops": drops, "scene_slots": scene_slots,
        "warnings": [] if phrases else ["Audio appears silent or continuous with no detectable phrase pauses."],
    }


def _analyze_with_librosa(
    input_path: Path, fps: int, beats_per_scene: int, min_bpm: float, max_bpm: float
) -> Dict[str, Any]:
    import librosa  # type: ignore
    import numpy as np  # type: ignore

    y, sr = librosa.load(str(input_path), sr=SAMPLE_RATE, mono=True)
    duration = float(len(y)) / float(sr) if sr > 0 else 0.0
    if duration <= 0.0:
        raise ValueError("Input audio stream is empty (0 samples).")

    onset_env = librosa.onset.onset_strength(y=y, sr=sr, hop_length=HOP_SAMPLES)
    tempo, beat_frames = librosa.beat.beat_track(onset_envelope=onset_env, sr=sr, hop_length=HOP_SAMPLES, trim=False)
    bpm = _fold_bpm(float(np.atleast_1d(tempo)[0]) if len(np.atleast_1d(tempo)) else 120.0, min_bpm, max_bpm)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr, hop_length=HOP_SAMPLES)
    max_onset = float(np.max(onset_env)) if len(onset_env) and float(np.max(onset_env)) > 0 else 1.0

    beats: List[Dict[str, Any]] = []
    for idx, t in enumerate(beat_times):
        t_val = round(float(t), 4)
        if t_val > duration + 1e-4:
            break
        bf = int(beat_frames[idx]) if idx < len(beat_frames) else 0
        strength = float(onset_env[min(max(0, bf), len(onset_env) - 1)]) / max_onset
        beats.append({
            "beat_index": idx, "bar": (idx // 4) + 1, "beat_in_bar": (idx % 4) + 1,
            "time_sec": t_val, "frame": int(round(t_val * fps)), "strength": round(min(1.0, max(0.0, strength)), 3),
        })

    rms = librosa.feature.rms(y=y, hop_length=HOP_SAMPLES)[0]
    anchor_t = beats[0]["time_sec"] if beats else 0.0
    return {
        "input": str(input_path), "mode": "beats", "engine": "librosa", "bpm": bpm, "fps": fps,
        "duration_sec": round(duration, 4), "total_frames": int(round(duration * fps)),
        "beat_interval_sec": round(60.0 / bpm, 4), "beats_per_scene": beats_per_scene,
        "total_beats": len(beats), "beats": beats,
        "drops": _detect_rms_drops(rms.tolist(), sr / HOP_SAMPLES, fps),
        "scene_slots": _build_scene_slots(bpm, duration, fps, beats_per_scene, anchor_t=anchor_t),
        "warnings": [] if beats else ["No clear percussive transients detected by librosa."],
    }


def _analyze_with_ffmpeg_pcm(
    input_path: Path, fps: int, beats_per_scene: int, min_bpm: float, max_bpm: float, fallback_note: Optional[str] = None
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

    first_window = [p for p in peaks if (p[0] / env_rate) <= beat_interval * 1.1]
    anchor_t = (max(first_window, key=lambda p: p[1])[0] / env_rate) if first_window else 0.0
    peak_times = [(idx / env_rate, strength) for idx, strength in peaks]

    beats: List[Dict[str, Any]] = []
    t, idx = anchor_t, 0
    while t <= duration + 1e-4:
        nearest = min(peak_times, key=lambda p: abs(p[0] - t), default=None)
        snapped_t, strength = nearest if (nearest and abs(nearest[0] - t) <= 0.06) else (t, 0.5)
        t_val = round(snapped_t, 4)
        beats.append({
            "beat_index": idx, "bar": (idx // 4) + 1, "beat_in_bar": (idx % 4) + 1,
            "time_sec": t_val, "frame": int(round(t_val * fps)), "strength": round(min(1.0, max(0.0, strength)), 3),
        })
        t += beat_interval
        idx += 1

    warnings = ([fallback_note] if fallback_note else []) + (["Audio appears flat or silent; defaulted to 120.0 BPM."] if silent_fallback else [])
    return {
        "input": str(input_path), "mode": "beats", "engine": "ffmpeg-pcm-fallback", "bpm": bpm, "fps": fps,
        "duration_sec": round(duration, 4), "total_frames": int(round(duration * fps)),
        "beat_interval_sec": round(beat_interval, 4), "beats_per_scene": beats_per_scene,
        "total_beats": len(beats), "beats": beats, "drops": _detect_rms_drops(rms, env_rate, fps),
        "scene_slots": _build_scene_slots(bpm, duration, fps, beats_per_scene, anchor_t=anchor_t),
        "warnings": warnings,
    }


def analyze_audio_beats(
    input_path: Path, fps: int = 30, beats_per_scene: int = 4, engine: str = "auto",
    mode: str = "beats", min_bpm: float = 70.0, max_bpm: float = 180.0,
) -> Dict[str, Any]:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input audio/video file not found: {input_path}")
    if fps <= 0 or beats_per_scene < 1:
        raise ValueError("--fps must be > 0 and --beats-per-scene >= 1.")
    if mode == "cadence":
        return _analyze_speech_cadence(input_path, fps)
    if engine == "librosa":
        try:
            return _analyze_with_librosa(input_path, fps, beats_per_scene, min_bpm, max_bpm)
        except ImportError as exc:
            raise RuntimeError("librosa not installed. Use `uv run --with librosa ...` or `--engine ffmpeg`.") from exc
    if engine == "auto":
        try:
            return _analyze_with_librosa(input_path, fps, beats_per_scene, min_bpm, max_bpm)
        except ImportError:
            return _analyze_with_ffmpeg_pcm(input_path, fps, beats_per_scene, min_bpm, max_bpm, "librosa not installed; used ffmpeg-pcm-fallback.")
    if engine == "ffmpeg":
        return _analyze_with_ffmpeg_pcm(input_path, fps, beats_per_scene, min_bpm, max_bpm)
    raise ValueError(f"Unsupported engine '{engine}'. Expected auto|librosa|ffmpeg.")


def cmd_audio_beats(args: argparse.Namespace) -> int:
    try:
        report = analyze_audio_beats(
            input_path=Path(args.input), fps=args.fps, beats_per_scene=args.beats_per_scene,
            engine=args.engine, mode=getattr(args, "mode", "beats") or "beats",
        )
    except (FileNotFoundError, RuntimeError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out_path = _write_json(Path(args.output), report)
    if report.get("mode") == "cadence":
        print(f"Success! Speech cadence: {report['phrase_count']} phrase(s), {report['pause_count']} pause cut(s), {len(report['transient_hits'])} transient hit(s) -> {out_path}")
    else:
        print(f"Success! Detected {report['bpm']} BPM ({report['total_beats']} beats, {len(report['drops'])} drops via {report['engine']}) -> {out_path}")
    return 0
