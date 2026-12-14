#!/usr/bin/env python3
"""
Purpose: External local SFX library registry & Zero-Music-enforced query helper (`sfx`).
         Links external audio libraries registered outside the skill repo (default:
         ~/.gemini/config/video-director/sfx_libraries.json) without committing audio binaries.
Reused In: scripts/video_director.py (`sfx` subcommand), scripts/doctor.py
Key Entrypoints: default_registry_path(), load_registry(), register_library(),
                 query_sfx(), get_sfx_libraries_summary(), cmd_sfx()
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPTS_ROOT = Path(__file__).resolve().parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from policy_guard import MUSIC_BAN_RE  # noqa: E402


REPO_ROOT = SCRIPTS_ROOT.parent
DEFAULT_REGISTRY_ENV = "VIDEO_DIRECTOR_SFX_REGISTRY"
BLOCKED_FOLDER_MARKERS = ("_quarantine_musical", "quarantine_musical")


def default_registry_path() -> Path:
    override = os.environ.get(DEFAULT_REGISTRY_ENV, "").strip()
    if override:
        return Path(override).expanduser()
    return Path.home() / ".gemini" / "config" / "video-director" / "sfx_libraries.json"


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _is_path_inside(child: Path, parent: Path) -> bool:
    try:
        child.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def load_registry(registry_path: Optional[Path] = None) -> Dict[str, Any]:
    path = registry_path or default_registry_path()
    if not path.is_file():
        return {
            "schema_version": "1.0.0",
            "policy": "IMMUTABLE_ZERO_MUSIC_EXTERNAL_SFX_ONLY",
            "registry_path": str(path),
            "libraries": [],
        }
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("libraries"), list):
        raise ValueError(f"Invalid SFX registry schema in {path}")
    data.setdefault("schema_version", "1.0.0")
    data["registry_path"] = str(path)
    return data


def _is_musical_entry(entry: Dict[str, Any]) -> bool:
    if str(entry.get("zero_music_status", "")).lower() == "blocked_musical":
        return True
    rel_file = str(entry.get("file", "")).replace("\\", "/").lower()
    if any(marker in rel_file for marker in BLOCKED_FOLDER_MARKERS):
        return True
    cat = str(entry.get("category", "")).lower()
    if any(marker in cat for marker in BLOCKED_FOLDER_MARKERS):
        return True
    # Also verify non-music guard on filename/category/id
    check_text = " ".join(
        str(entry.get(k, "")) for k in ("id", "file", "category")
    )
    return bool(MUSIC_BAN_RE.search(check_text))


def load_library_entries(manifest_path: Path, library_id: str) -> Dict[str, Any]:
    if not manifest_path.is_file():
        return {
            "library_id": library_id,
            "manifest_path": str(manifest_path),
            "available": False,
            "error": f"Manifest not found: {manifest_path}",
            "entries": [],
            "counts": {"total": 0, "cleared": 0, "review_required": 0, "blocked_musical": 0},
        }

    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    base_dir = manifest_path.parent
    entries: List[Dict[str, Any]] = []

    # Schema A: personal-sfx-100plus / standardized external manifest (`sounds` list)
    if isinstance(raw.get("sounds"), list):
        for item in raw["sounds"]:
            rel = str(item.get("file", "")).replace("\\", "/")
            abs_path = (base_dir / rel).resolve()
            zm = str(item.get("zero_music_status", "review_required")).lower()
            if _is_musical_entry(item):
                zm = "blocked_musical"
            norm_entry: Dict[str, Any] = {
                "library_id": library_id,
                "id": str(item.get("id") or Path(rel).stem),
                "category": str(item.get("category", "uncategorized")),
                "file": rel,
                "absolute_path": str(abs_path),
                "exists": abs_path.is_file(),
                "duration_sec": float(item.get("duration_sec", 0.0) or 0.0),
                "true_peak_dbfs": item.get("true_peak_dbfs"),
                "zero_music_status": zm,
                "license_tier": str(item.get("license_tier", "unverified_local_only")),
                "commercial_cleared_if_licensed": bool(item.get("commercial_cleared_if_licensed", False)),
                "redistributable": bool(item.get("redistributable", False)),
                "original_filename": item.get("original_filename", ""),
                "notes": item.get("notes", ""),
            }
            for opt_key in ("sync_point_sec", "sync_meets", "under_voiceover_db", "character", "use_for", "avoid_for", "tags"):
                if item.get(opt_key) not in (None, "", []):
                    norm_entry[opt_key] = item[opt_key]
            entries.append(norm_entry)
    # Schema B: companion `sound-effects` CC0 manifest (`bundled` list)
    elif isinstance(raw.get("bundled"), list):
        for item in raw["bundled"]:
            rel = str(item.get("file", "")).replace("\\", "/")
            abs_path = (base_dir / rel).resolve()
            lic = str(item.get("license", "")).strip()
            is_cc0 = "cc0" in lic.lower()
            norm = {
                "library_id": library_id,
                "id": Path(rel).stem,
                "category": str(item.get("category", "uncategorized")),
                "file": rel,
                "absolute_path": str(abs_path),
                "exists": abs_path.is_file(),
                "duration_sec": float(item.get("duration_s", 0.0) or 0.0),
                "true_peak_dbfs": None,
                "zero_music_status": "cleared",
                "license_tier": "cc0_public_domain" if is_cc0 else "unverified_local_only",
                "commercial_cleared_if_licensed": is_cc0,
                "redistributable": is_cc0,
                "original_filename": Path(rel).name,
                "notes": str(item.get("attribution") or item.get("note") or ""),
            }
            if _is_musical_entry(norm):
                norm["zero_music_status"] = "blocked_musical"
            entries.append(norm)
    else:
        return {
            "library_id": library_id,
            "manifest_path": str(manifest_path),
            "available": False,
            "error": "Unsupported manifest schema (expected 'sounds' or 'bundled' array).",
            "entries": [],
            "counts": {"total": 0, "cleared": 0, "review_required": 0, "blocked_musical": 0},
        }

    counts = {
        "total": len(entries),
        "cleared": sum(1 for e in entries if e["zero_music_status"] == "cleared"),
        "review_required": sum(1 for e in entries if e["zero_music_status"] == "review_required"),
        "blocked_musical": sum(1 for e in entries if e["zero_music_status"] == "blocked_musical"),
    }
    return {
        "library_id": library_id,
        "manifest_path": str(manifest_path),
        "library_root": str(base_dir),
        "available": True,
        "redistributable": bool(raw.get("policy", {}).get("redistributable", False))
        if isinstance(raw.get("policy"), dict)
        else all(e["redistributable"] for e in entries),
        "entries": entries,
        "counts": counts,
    }


def register_library(
    library_id: str,
    manifest_path: Path,
    notes: str = "",
    registry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    lid = library_id.strip()
    if not lid:
        raise ValueError("library_id must be non-empty.")
    resolved_manifest = manifest_path.expanduser().resolve()
    if not resolved_manifest.is_file():
        raise FileNotFoundError(f"Manifest file not found: {resolved_manifest}")

    loaded = load_library_entries(resolved_manifest, lid)
    if not loaded["available"]:
        raise ValueError(loaded.get("error", f"Could not load manifest: {resolved_manifest}"))

    # Guardrail: never register a non-redistributable library located inside the skill repo
    if not loaded["redistributable"] and _is_path_inside(resolved_manifest, REPO_ROOT):
        raise ValueError(
            f"Refused to register non-redistributable SFX library inside skill repo ({REPO_ROOT}). "
            "Keep commercial/local SFX outside the git repository."
        )

    reg_path = registry_path or default_registry_path()
    reg = load_registry(reg_path)
    libs = [l for l in reg["libraries"] if l.get("library_id") != lid]
    libs.append({
        "library_id": lid,
        "manifest_path": str(resolved_manifest),
        "enabled": True,
        "redistributable": loaded["redistributable"],
        "notes": notes.strip(),
    })
    libs.sort(key=lambda x: str(x.get("library_id", "")))
    payload = {
        "schema_version": "1.0.0",
        "policy": "IMMUTABLE_ZERO_MUSIC_EXTERNAL_SFX_ONLY",
        "libraries": libs,
    }
    _write_json(reg_path, payload)
    return {
        "registry_path": str(reg_path),
        "library_id": lid,
        "manifest_path": str(resolved_manifest),
        "counts": loaded["counts"],
        "redistributable": loaded["redistributable"],
    }


def unregister_library(library_id: str, registry_path: Optional[Path] = None) -> Dict[str, Any]:
    reg_path = registry_path or default_registry_path()
    reg = load_registry(reg_path)
    before = len(reg["libraries"])
    libs = [l for l in reg["libraries"] if l.get("library_id") != library_id]
    removed = len(libs) < before
    if removed:
        _write_json(
            reg_path,
            {
                "schema_version": "1.0.0",
                "policy": "IMMUTABLE_ZERO_MUSIC_EXTERNAL_SFX_ONLY",
                "libraries": libs,
            },
        )
    return {"registry_path": str(reg_path), "library_id": library_id, "removed": removed}


def get_sfx_libraries_summary(registry_path: Optional[Path] = None) -> Dict[str, Any]:
    reg = load_registry(registry_path)
    libs_summary: List[Dict[str, Any]] = []
    total_cleared = 0
    ready_count = 0

    for item in reg["libraries"]:
        if not item.get("enabled", True):
            continue
        lid = str(item.get("library_id", "unnamed"))
        mpath = Path(str(item.get("manifest_path", "")))
        loaded = load_library_entries(mpath, lid)
        if loaded["available"]:
            ready_count += 1
            total_cleared += loaded["counts"]["cleared"]
        libs_summary.append({
            "library_id": lid,
            "manifest_path": str(mpath),
            "available": loaded["available"],
            "redistributable": loaded.get("redistributable", False),
            "counts": loaded["counts"],
            "notes": item.get("notes", ""),
            **({"error": loaded["error"]} if not loaded["available"] else {}),
        })

    return {
        "registry_path": reg["registry_path"],
        "registered_count": len(libs_summary),
        "ready_count": ready_count,
        "total_cleared_sounds": total_cleared,
        "libraries": libs_summary,
    }


def query_sfx(
    query: str = "",
    category: str = "",
    library_id: str = "",
    commercial_only: bool = False,
    include_review: bool = False,
    registry_path: Optional[Path] = None,
) -> Dict[str, Any]:
    reg = load_registry(registry_path)
    q_terms = [t for t in query.lower().split() if t]
    cat_filter = category.strip().lower()
    lib_filter = library_id.strip().lower()

    results: List[Dict[str, Any]] = []
    excluded_musical = 0
    excluded_review = 0

    for item in reg["libraries"]:
        if not item.get("enabled", True):
            continue
        lid = str(item.get("library_id", ""))
        if lib_filter and lid.lower() != lib_filter:
            continue
        loaded = load_library_entries(Path(str(item.get("manifest_path", ""))), lid)
        if not loaded["available"]:
            continue
        for entry in loaded["entries"]:
            status = entry["zero_music_status"]
            # HARD IMMUTABLE ZERO-MUSIC FILTER: blocked_musical is NEVER returned
            if status == "blocked_musical":
                excluded_musical += 1
                continue
            if status == "review_required" and not include_review:
                excluded_review += 1
                continue
            if commercial_only and not entry["commercial_cleared_if_licensed"]:
                continue
            if cat_filter and cat_filter not in entry["category"].lower():
                continue
            if q_terms:
                haystack = " ".join([
                    entry["id"],
                    entry["category"],
                    entry["file"],
                    entry["original_filename"],
                    entry["notes"],
                    str(entry.get("character", "")),
                    " ".join(entry.get("tags", []) if isinstance(entry.get("tags"), list) else []),
                    " ".join(entry.get("use_for", []) if isinstance(entry.get("use_for"), list) else []),
                ]).lower()
                if not all(term in haystack for term in q_terms):
                    continue
            results.append(entry)

    return {
        "registry_path": reg["registry_path"],
        "zero_music_enforced": True,
        "filters": {
            "query": query,
            "category": category,
            "library_id": library_id,
            "commercial_only": commercial_only,
            "include_review": include_review,
        },
        "excluded_musical_count": excluded_musical,
        "excluded_review_count": excluded_review,
        "match_count": len(results),
        "matches": results,
    }


def cmd_sfx(args: argparse.Namespace) -> int:
    reg_path = Path(args.registry) if getattr(args, "registry", None) else None
    try:
        if getattr(args, "register", None):
            if not getattr(args, "manifest", None):
                print("Error: --register requires --manifest <path/to/manifest.json>.", file=sys.stderr)
                return 1
            payload: Any = register_library(
                library_id=args.register,
                manifest_path=Path(args.manifest),
                notes=getattr(args, "notes", "") or "",
                registry_path=reg_path,
            )
        elif getattr(args, "unregister", None):
            payload = unregister_library(args.unregister, registry_path=reg_path)
        elif getattr(args, "list_libraries", False) or not any(
            getattr(args, k, None) for k in ("search", "category", "library", "commercial_only", "include_review")
        ):
            payload = get_sfx_libraries_summary(registry_path=reg_path)
        else:
            payload = query_sfx(
                query=getattr(args, "search", "") or "",
                category=getattr(args, "category", "") or "",
                library_id=getattr(args, "library", "") or "",
                commercial_only=bool(getattr(args, "commercial_only", False)),
                include_review=bool(getattr(args, "include_review", False)),
                registry_path=reg_path,
            )
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if getattr(args, "output", None):
        out_path = _write_json(Path(args.output), payload)
        print(f"Success! SFX library report written to: {out_path}")
        return 0

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0
