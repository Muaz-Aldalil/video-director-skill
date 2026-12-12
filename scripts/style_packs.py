#!/usr/bin/env python3
"""
Purpose: Deterministic loader & CLI handler (`styles`) for reusable motion style packs
         in `skills/motion-style-packs/presets/*.json`.
Reused In: scripts/video_director.py, scripts/planning.py
Key Entrypoints: get_style_pack_ids(), list_style_packs(), load_style_pack(), cmd_styles()
"""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List


PRESETS_DIR = Path(__file__).resolve().parent.parent / "skills" / "motion-style-packs" / "presets"


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def list_style_packs(presets_dir: Path = PRESETS_DIR) -> List[Dict[str, Any]]:
    if not presets_dir.is_dir():
        raise FileNotFoundError(f"Style packs presets directory not found: {presets_dir}")

    packs: List[Dict[str, Any]] = []
    for json_path in sorted(presets_dir.glob("*.json")):
        data = json.loads(json_path.read_text(encoding="utf-8"))
        packs.append(data)
    return packs


def get_style_pack_ids(presets_dir: Path = PRESETS_DIR) -> List[str]:
    if not presets_dir.is_dir():
        return []
    ids: List[str] = []
    for json_path in sorted(presets_dir.glob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            sid = str(data.get("style_id") or json_path.stem).strip()
            if sid:
                ids.append(sid)
        except json.JSONDecodeError:
            continue
    return ids


def load_style_pack(style_id: str, presets_dir: Path = PRESETS_DIR) -> Dict[str, Any]:
    normalized = (style_id or "").strip()
    available = get_style_pack_ids(presets_dir)
    if not normalized or normalized not in available:
        avail_str = ", ".join(available) if available else "(none)"
        raise ValueError(f"Unknown style pack '{style_id}'. Available styles: {avail_str}")

    preset_path = presets_dir / f"{normalized}.json"
    if not preset_path.is_file():
        for p in sorted(presets_dir.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            if data.get("style_id") == normalized:
                return data
        raise FileNotFoundError(f"Preset JSON for style '{normalized}' not found in {presets_dir}")

    return json.loads(preset_path.read_text(encoding="utf-8"))


def build_styles_summary(presets_dir: Path = PRESETS_DIR) -> Dict[str, Any]:
    packs = list_style_packs(presets_dir)
    summaries = [
        {
            "style_id": p["style_id"],
            "display_name": p["display_name"],
            "archetype": p["archetype"],
            "engine_fit": p["engine_fit"],
            "recommended_engines": p["recommended_engines"],
            "default_aspect": p["default_aspect"],
            "default_platform": p["default_platform"],
            "recommended_fps": p["recommended_fps"],
            "recommended_bpm": p["recommended_bpm"],
            "playbook_path": p["playbook_path"],
            "summary": p["summary"],
        }
        for p in packs
    ]
    return {"count": len(summaries), "styles": summaries}


def cmd_styles(args: argparse.Namespace) -> int:
    try:
        if getattr(args, "id", None):
            payload: Any = load_style_pack(args.id)
        else:
            payload = build_styles_summary()
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if getattr(args, "output", None):
        out_path = _write_json(Path(args.output), payload)
        label = payload.get("style_id") if isinstance(payload, dict) and "style_id" in payload else f"{payload['count']} style packs"
        print(f"Success! Style pack metadata ({label}) written to: {out_path}")
        return 0

    print(json.dumps(payload, indent=2, ensure_ascii=False))
    return 0
