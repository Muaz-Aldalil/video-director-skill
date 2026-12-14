#!/usr/bin/env python3
"""
Purpose: Runtime readiness & pre-flight engine inspector (`doctor`) for /video-director.
         Checks required binaries (ffmpeg, ffprobe), Node/Remotion tooling, ArtCraft Suite,
         Playwright capture readiness, style packs, optional librosa/whisperx, and
         gemini-api authentication state without exposing secrets.
Reused In: scripts/video_director.py (`doctor` subcommand)
Key Entrypoints: run_doctor(), cmd_doctor()
"""

import argparse
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPTS_ROOT = Path(__file__).resolve().parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from policy_guard import verify_policy_lock  # noqa: E402
from sfx_library import get_sfx_libraries_summary  # noqa: E402
from style_packs import get_style_pack_ids  # noqa: E402


BINARIES = ("ffmpeg", "ffprobe", "node", "npx", "uv", "whisperx", "gemini-api", "playwright")
ARTCRAFT_APPS = (
    ("effectcraft", "EffectCraft", "effectcraft-cli", "Motion graphics & compositing (Engine C)"),
    ("filmcraft", "FilmCraft", "filmcraft-cli", "Multi-clip NLE assembly, color & VO/SFX audio"),
    ("vectorcraft", "VectorCraft", "vectorcraft-cli", "SVG emblems, ornaments & logo tracing"),
    ("photocraft", "PhotoCraft", "photocraft-cli", "Cutouts, masking & hybrid photo plates"),
    ("soundcraft", "SoundCraft", "soundcraft-cli", "Optional manual VO recording & cleanup"),
)


def _find_artcraft_cli(folder_name: str, cli_stem: str) -> Optional[str]:
    on_path = shutil.which(cli_stem)
    if on_path:
        return on_path
    candidates: List[Path] = []
    if os.name == "nt":
        prog_files = Path(os.environ.get("ProgramFiles", r"C:\Program Files"))
        local_app = Path(os.environ.get("LOCALAPPDATA", ""))
        candidates.append(prog_files / "ArtCraft" / folder_name / f"{cli_stem}.exe")
        if str(local_app):
            candidates.append(local_app / "ArtCraft" / folder_name / f"{cli_stem}.exe")
    else:
        candidates.append(Path("/Applications") / f"{folder_name}.app" / "Contents" / "MacOS" / cli_stem)
        candidates.append(Path.home() / ".local" / "bin" / cli_stem)
    for cand in candidates:
        if cand.is_file():
            return str(cand)
    return None


def _detect_artcraft_suite() -> Dict[str, Dict[str, Any]]:
    detected: Dict[str, Dict[str, Any]] = {}
    for app_id, folder_name, cli_stem, role in ARTCRAFT_APPS:
        path = _find_artcraft_cli(folder_name, cli_stem)
        detected[app_id] = {
            "available": bool(path),
            "cli": cli_stem,
            "path": path,
            "role": role,
        }
    return detected


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _check_gemini_auth(gemini_bin: Optional[str]) -> Dict[str, Any]:
    if not gemini_bin:
        return {"installed": False, "auth_configured": False, "detail": "gemini-api CLI not on PATH"}
    try:
        proc = subprocess.run(
            [gemini_bin, "whoami", "-o", "json"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        if proc.returncode == 0 and proc.stdout.strip().startswith("{"):
            try:
                data = json.loads(proc.stdout)
                text_dump = json.dumps(data)
                configured = bool(
                    data.get("authenticated")
                    or data.get("api_key")
                    or data.get("access_token")
                    or (data.get("source") and str(data.get("source")).lower() not in ("none", "unset"))
                ) and "unset" not in text_dump.lower()
                return {
                    "installed": True,
                    "auth_configured": configured,
                    "detail": "Configured" if configured else "Credentials unset (gemini-api whoami)",
                }
            except json.JSONDecodeError:
                pass

        # Fallback to plain-text whoami output
        proc_txt = subprocess.run(
            [gemini_bin, "whoami"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
        )
        output = (proc_txt.stdout or "") + "\n" + (proc_txt.stderr or "")
        if proc_txt.returncode != 0:
            return {
                "installed": True,
                "auth_configured": False,
                "detail": f"gemini-api whoami exited {proc_txt.returncode}",
            }
        api_key_unset = bool(re.search(r"--api-key\s+\[unset", output))
        token_unset = bool(re.search(r"--access-token\s+\[unset", output))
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
    playwright_py = importlib.util.find_spec("playwright") is not None
    optional_python = {"librosa": librosa_available, "playwright": playwright_py}
    gemini_auth = _check_gemini_auth(binaries["gemini-api"]["path"])
    artcraft = _detect_artcraft_suite()
    artcraft_ready_count = sum(1 for info in artcraft.values() if info["available"])
    style_ids = get_style_pack_ids()
    sfx_libraries = get_sfx_libraries_summary()
    policy_lock = verify_policy_lock()

    core_ready = bool(binaries["ffmpeg"]["available"] and binaries["ffprobe"]["available"])
    html_capture_ready = bool(binaries["playwright"]["available"] or playwright_py or binaries["npx"]["available"])
    recommendations: List[str] = []
    if not policy_lock["intact"]:
        recommendations.append(policy_lock["error"])
    if not core_ready:
        recommendations.append("Install ffmpeg and ffprobe on PATH (required for qa-check, contact-sheet, vocal-master).")
    if not binaries["node"]["available"] or not binaries["npx"]["available"]:
        recommendations.append("Install Node.js/npx to render programmatic Remotion compositions.")
    if not artcraft["effectcraft"]["available"]:
        recommendations.append("Optional: install ArtCraft EffectCraft for native Engine C motion graphics compositing.")
    if not style_ids:
        recommendations.append("Style packs directory missing (`skills/motion-style-packs/presets/`).")
    if sfx_libraries["registered_count"] > sfx_libraries["ready_count"]:
        recommendations.append(
            f"One or more external SFX manifests in {sfx_libraries['registry_path']} are missing; run `video_director.py sfx --list-libraries`."
        )
    if not librosa_available:
        recommendations.append("Optional: `audio-beats --mode cadence` works offline via FFmpeg; install librosa only for rhythmic percussive tracking.")
    if not binaries["whisperx"]["available"]:
        recommendations.append("Optional: install `whisperx` for local forced word-level caption alignment, or pass existing JSON/SRT to `align-captions`.")
    if binaries["gemini-api"]["available"] and not gemini_auth["auth_configured"]:
        recommendations.append("Run `gemini-api configure --api-key ...` before pitching Gemini Imagen/Veo/TTS generation.")

    if not policy_lock["intact"]:
        status = "POLICY_TAMPERED"
    elif core_ready and binaries["node"]["available"]:
        status = "READY"
    elif core_ready:
        status = "PARTIAL"
    else:
        status = "MISSING_CORE"

    return {
        "status": status,
        "core_ready": core_ready,
        "policy_lock": policy_lock,
        "binaries": binaries,
        "artcraft": artcraft,
        "style_packs_count": len(style_ids),
        "sfx_libraries": sfx_libraries,
        "optional_python": optional_python,
        "gemini_api_auth": gemini_auth,
        "engines": {
            "local_ffmpeg_qa_and_mastering": core_ready,
            "local_remotion": bool(binaries["node"]["available"] and binaries["npx"]["available"]),
            "local_html_seek_capture": html_capture_ready,
            "local_artcraft_effectcraft": bool(artcraft["effectcraft"]["available"]),
            "local_artcraft_suite_count": artcraft_ready_count,
            "external_sfx_libraries_ready": sfx_libraries["ready_count"],
            "gemini_api_media_and_tts": bool(gemini_auth["auth_configured"]),
            "whisperx_local_alignment": bool(binaries["whisperx"]["available"]),
            "librosa_beat_tracking": librosa_available,
        },
        "recommendations": recommendations,
    }


def cmd_doctor(args: argparse.Namespace) -> int:
    report = run_doctor()
    artcraft_count = report["engines"]["local_artcraft_suite_count"]
    artcraft_total = len(ARTCRAFT_APPS)
    sfx_ready = report["sfx_libraries"]["ready_count"]
    sfx_cleared = report["sfx_libraries"]["total_cleared_sounds"]
    if getattr(args, "output", None):
        out_path = _write_json(Path(args.output), report)
        print(
            f"Doctor [{report['status']}]: core_ready={report['core_ready']} | "
            f"policy_lock={report['policy_lock']['status']} | "
            f"remotion={report['engines']['local_remotion']} | "
            f"artcraft={artcraft_count}/{artcraft_total} | "
            f"styles={report['style_packs_count']} | "
            f"sfx_libs={sfx_ready}({sfx_cleared} cleared) | "
            f"gemini_auth={report['engines']['gemini_api_media_and_tts']} -> {out_path}"
        )
    else:
        print(
            f"Doctor [{report['status']}]: core_ready={report['core_ready']} | "
            f"policy_lock={report['policy_lock']['status']} | "
            f"remotion={report['engines']['local_remotion']} | "
            f"artcraft={artcraft_count}/{artcraft_total} | "
            f"styles={report['style_packs_count']} | "
            f"sfx_libs={sfx_ready}({sfx_cleared} cleared) | "
            f"gemini_auth={report['engines']['gemini_api_media_and_tts']} | "
            f"whisperx={report['engines']['whisperx_local_alignment']} | "
            f"librosa={report['engines']['librosa_beat_tracking']}"
        )
    return 0 if (report["core_ready"] and report["policy_lock"]["intact"]) else 1
