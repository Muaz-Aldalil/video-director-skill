#!/usr/bin/env python3
"""
Purpose: Runtime readiness & pre-flight engine inspector (`doctor`) for /video-director.
         Checks required binaries (ffmpeg, ffprobe), Node/Remotion tooling, optional
         librosa/whisperx, and gemini-api authentication state without exposing secrets.
Reused In: scripts/video_director.py (`doctor` subcommand)
Key Entrypoints: run_doctor(), cmd_doctor()
"""

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


BINARIES = ("ffmpeg", "ffprobe", "node", "npx", "uv", "whisperx", "gemini-api")


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _check_gemini_auth(gemini_bin: Optional[str]) -> Dict[str, Any]:
    if not gemini_bin:
        return {"installed": False, "auth_configured": False, "detail": "gemini-api CLI not on PATH"}
    try:
        proc = subprocess.run(
            [gemini_bin, "whoami"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        output = (proc.stdout or "") + "\n" + (proc.stderr or "")
        api_key_unset = bool(__import__("re").search(r"--api-key\s+\[unset", output))
        token_unset = bool(__import__("re").search(r"--access-token\s+\[unset", output))
        if proc.returncode != 0:
            return {
                "installed": True,
                "auth_configured": False,
                "detail": f"gemini-api whoami exited {proc.returncode}",
            }
        configured = not (api_key_unset and token_unset)
        return {
            "installed": True,
            "auth_configured": configured,
            "detail": "Configured" if configured else "Credentials unset (--api-key and --access-token are [unset])",
        }
    except (subprocess.TimeoutExpired, OSError) as exc:
        return {"installed": True, "auth_configured": False, "detail": f"whoami check failed: {exc}"}


def run_doctor() -> Dict[str, Any]:
    binaries: Dict[str, Dict[str, Any]] = {}
    for name in BINARIES:
        resolved = shutil.which(name)
        binaries[name] = {"available": bool(resolved), "path": resolved}

    librosa_available = importlib.util.find_spec("librosa") is not None
    optional_python = {"librosa": librosa_available}
    gemini_auth = _check_gemini_auth(binaries["gemini-api"]["path"])

    core_ready = bool(binaries["ffmpeg"]["available"] and binaries["ffprobe"]["available"])
    recommendations: List[str] = []
    if not core_ready:
        recommendations.append("Install ffmpeg and ffprobe on PATH (required for qa-check, contact-sheet, vocal-master).")
    if not binaries["node"]["available"] or not binaries["npx"]["available"]:
        recommendations.append("Install Node.js/npx to render programmatic Remotion compositions.")
    if not librosa_available:
        recommendations.append("Optional: run `uv run --with librosa python scripts/video_director.py audio-beats ...` for studio-grade beat tracking (FFmpeg PCM fallback works offline).")
    if not binaries["whisperx"]["available"]:
        recommendations.append("Optional: install `whisperx` for local forced word-level caption alignment, or pass existing JSON/SRT to `align-captions`.")
    if binaries["gemini-api"]["available"] and not gemini_auth["auth_configured"]:
        recommendations.append("Run `gemini-api configure --api-key ...` before pitching Gemini Imagen/Veo/TTS generation.")

    status = "READY" if (core_ready and binaries["node"]["available"]) else ("PARTIAL" if core_ready else "MISSING_CORE")
    return {
        "status": status,
        "core_ready": core_ready,
        "binaries": binaries,
        "optional_python": optional_python,
        "gemini_api_auth": gemini_auth,
        "engines": {
            "local_ffmpeg_qa_and_mastering": core_ready,
            "local_remotion": bool(binaries["node"]["available"] and binaries["npx"]["available"]),
            "gemini_api_media_and_tts": bool(gemini_auth["auth_configured"]),
            "whisperx_local_alignment": bool(binaries["whisperx"]["available"]),
            "librosa_beat_tracking": librosa_available,
        },
        "recommendations": recommendations,
    }


def cmd_doctor(args: argparse.Namespace) -> int:
    report = run_doctor()
    if getattr(args, "output", None):
        out_path = _write_json(Path(args.output), report)
        print(
            f"Doctor [{report['status']}]: core_ready={report['core_ready']} | "
            f"remotion={report['engines']['local_remotion']} | "
            f"gemini_auth={report['engines']['gemini_api_media_and_tts']} -> {out_path}"
        )
    else:
        print(
            f"Doctor [{report['status']}]: core_ready={report['core_ready']} | "
            f"remotion={report['engines']['local_remotion']} | "
            f"gemini_auth={report['engines']['gemini_api_media_and_tts']} | "
            f"whisperx={report['engines']['whisperx_local_alignment']} | "
            f"librosa={report['engines']['librosa_beat_tracking']}"
        )
    return 0 if report["core_ready"] else 1
