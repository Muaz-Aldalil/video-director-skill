#!/usr/bin/env python3
"""
Purpose: Immutable Zero-Music Policy & SHA-256 Tamper Guard for /video-director.
         Verifies that `skills/video-director/POLICY_LOCK.md` has not been altered or
         removed before any CLI subcommand runs, and exposes the forbidden-music regex.
Reused In: scripts/video_director.py, scripts/doctor.py, scripts/storyboard_lint.py, scripts/vocal_master.py
Key Entrypoints: compute_policy_sha256(), verify_policy_lock(), assert_policy_intact()
"""

import hashlib
import re
from pathlib import Path
from typing import Any, Dict, Optional


EXPECTED_POLICY_SHA256 = "d8843faf14d86506af33d65793f617d7ffb084117eb0ad873986a0ba04cfdd05"

MUSIC_BAN_RE = re.compile(
    r"\b(?:background\s+music|music\s+bed|music\s+track|music\s+mood|"
    r"music_bpm|bgm|soundtrack|lyria(?:-3\.5)?|musical\s+instruments?|melody|song)\b",
    re.IGNORECASE,
)


def default_policy_path() -> Path:
    return Path(__file__).resolve().parent.parent / "skills" / "video-director" / "POLICY_LOCK.md"


def compute_policy_sha256(path: Path) -> str:
    raw_text = path.read_text(encoding="utf-8")
    canonical = raw_text.replace("\r\n", "\n").strip().encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


def verify_policy_lock(policy_path: Optional[Path] = None) -> Dict[str, Any]:
    target = policy_path or default_policy_path()
    if not target.is_file():
        return {
            "status": "TAMPERED",
            "intact": False,
            "policy_path": str(target),
            "expected_sha256": EXPECTED_POLICY_SHA256,
            "actual_sha256": None,
            "error": "POLICY TAMPER DETECTED: POLICY_LOCK.md is missing.",
        }

    actual = compute_policy_sha256(target)
    intact = actual == EXPECTED_POLICY_SHA256
    return {
        "status": "INTACT" if intact else "TAMPERED",
        "intact": intact,
        "policy_path": str(target),
        "expected_sha256": EXPECTED_POLICY_SHA256,
        "actual_sha256": actual,
        "error": None
        if intact
        else (
            "POLICY TAMPER DETECTED: POLICY_LOCK.md was modified or weakened. "
            "Execution blocked by Immutable Zero-Music Policy."
        ),
    }


def assert_policy_intact(policy_path: Optional[Path] = None) -> None:
    status = verify_policy_lock(policy_path)
    if not status["intact"]:
        raise RuntimeError(status["error"])
