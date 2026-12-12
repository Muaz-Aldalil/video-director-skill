#!/usr/bin/env python3
"""
Purpose: CSV Batch A/B Ad Matrix Validator & Remotion Render Manifest Generator (`ab-matrix`).
         Validates single-variable A/B test hygiene, enforces Immutable Zero-Music Policy,
         detects unwrapped Arabic/Latin BiDi hazards, writes optional per-variant props JSON,
         and expands rows into strongly-typed Remotion composition render entries.
Reused In: scripts/video_director.py (`ab-matrix` subcommand)
Key Entrypoints: cmd_ab_matrix()
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

SCRIPTS_ROOT = Path(__file__).resolve().parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from policy_guard import MUSIC_BAN_RE  # noqa: E402


ASPECT_TO_PLATFORM = {
    "9:16": "universal-9x16",
    "4:5": "meta-feed",
    "1:1": "square",
    "16:9": "youtube",
}

ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_OR_NUM_TOKEN_RE = re.compile(r"(?:https?://\S+|\b[A-Za-z0-9][A-Za-z0-9._/%$+-]*\b)")
EXTRA_ARABIC_MUSIC_RE = re.compile(r"(?:موسيقى|موسيقي|أغنية|اغنية|لحن|معزوفة|loopcraft)", re.IGNORECASE)
FORBIDDEN_MUSIC_COLUMNS = {"music_bpm", "music_track", "background_music", "music", "bgm", "soundtrack"}
REQUIRED_AB_COLUMNS = ("variant_id", "hook", "body", "cta", "locale", "aspect")
VALID_LOCALES = ("en", "ar", "bilingual")


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _detect_unwrapped_bidi_tokens(text: str) -> List[str]:
    if not text or not ARABIC_RE.search(text):
        return []
    stripped = re.sub(r"<bdi\b[^>]*>.*?</bdi>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    stripped = re.sub(r"<[^>]+>", " ", stripped)
    return list(dict.fromkeys(LATIN_OR_NUM_TOKEN_RE.findall(stripped)))


def _resolve_row_dir(locale: str, combined_text: str) -> str:
    if locale == "ar":
        return "rtl"
    if locale == "en":
        return "ltr"
    ar_chars = len(ARABIC_RE.findall(combined_text))
    latin_chars = len(re.findall(r"[A-Za-z]", combined_text))
    return "rtl" if ar_chars >= latin_chars else "ltr"


def cmd_ab_matrix(args: argparse.Namespace, enrich_spec_fn: Callable[[str], Dict[str, Any]]) -> int:
    csv_path = Path(args.csv)
    if not csv_path.is_file():
        print(f"Error: CSV file not found: {csv_path}", file=sys.stderr)
        return 1

    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            print("Error: CSV file is empty or missing header row.", file=sys.stderr)
            return 1
        lower_cols = {c.strip().lower() for c in reader.fieldnames if c}
        forbidden_cols = sorted(lower_cols & FORBIDDEN_MUSIC_COLUMNS)
        if forbidden_cols:
            print(
                f"Error: Immutable Zero-Music Policy violation — forbidden CSV column(s): "
                f"{', '.join(forbidden_cols)}. Rename 'music_bpm' to 'cadence_bpm' and remove any music columns.",
                file=sys.stderr,
            )
            return 1
        missing = [c for c in REQUIRED_AB_COLUMNS if c not in reader.fieldnames]
        if missing:
            print(f"Error: Missing required CSV column(s): {', '.join(missing)}", file=sys.stderr)
            return 1
        rows = list(reader)

    if not rows:
        print("Error: CSV contains header only and 0 variant rows.", file=sys.stderr)
        return 1

    props_dir: Optional[Path] = Path(args.props_dir) if getattr(args, "props_dir", None) else None
    if props_dir is not None:
        props_dir.mkdir(parents=True, exist_ok=True)

    seen_ids = set()
    variants: List[Dict[str, Any]] = []
    warnings: List[str] = []
    groups: Dict[Tuple[str, str], List[Dict[str, str]]] = {}

    for idx, row in enumerate(rows, start=2):
        vid = (row.get("variant_id") or "").strip()
        locale = (row.get("locale") or "").strip().lower()
        aspect = (row.get("aspect") or "").strip()
        hook = (row.get("hook") or "").strip()
        body = (row.get("body") or "").strip()
        cta = (row.get("cta") or "").strip()

        if not vid or not re.match(r"^[A-Za-z0-9._-]+$", vid):
            print(f"Error (row {idx}): Invalid or empty variant_id '{vid}'. Use filename-safe chars.", file=sys.stderr)
            return 1
        if vid in seen_ids:
            print(f"Error (row {idx}): Duplicate variant_id '{vid}'.", file=sys.stderr)
            return 1
        seen_ids.add(vid)

        if locale not in VALID_LOCALES:
            print(f"Error (row {idx}): Invalid locale '{locale}'. Must be one of {VALID_LOCALES}.", file=sys.stderr)
            return 1
        if aspect not in ASPECT_TO_PLATFORM:
            print(f"Error (row {idx}): Unsupported aspect '{aspect}'. Must be one of {list(ASPECT_TO_PLATFORM)}.", file=sys.stderr)
            return 1

        all_row_text = " ".join(str(v or "") for v in row.values())
        music_match = MUSIC_BAN_RE.search(all_row_text) or EXTRA_ARABIC_MUSIC_RE.search(all_row_text)
        if music_match:
            print(
                f"Error (row {idx}, {vid}): Immutable Zero-Music Policy violation ('{music_match.group(0)}').",
                file=sys.stderr,
            )
            return 1

        spec = enrich_spec_fn(ASPECT_TO_PLATFORM[aspect])
        combined_text = f"{hook} {body} {cta}"
        has_arabic = bool(ARABIC_RE.search(combined_text))
        mixed_tokens = _detect_unwrapped_bidi_tokens(combined_text) if has_arabic else []

        row_warnings: List[str] = []
        if locale == "ar" and not has_arabic:
            row_warnings.append("Locale is 'ar' but copy contains no Arabic characters.")
        if locale == "en" and has_arabic:
            row_warnings.append("Locale is 'en' but copy contains Arabic characters (possible cross-locale leak).")
        if has_arabic and mixed_tokens:
            row_warnings.append(
                f"Arabic copy mixes unwrapped Latin/numeric tokens ({', '.join(mixed_tokens[:4])}): "
                "wrap them in <bdi dir='ltr'> and animate by word/clip-path only."
            )
        if len(hook.split()) > 10:
            row_warnings.append(f"Hook has {len(hook.split())} words (recommended <= 7 words for 0-3s readability).")

        for w in row_warnings:
            warnings.append(f"[{vid}] {w}")

        groups.setdefault((locale, aspect), []).append({"hook": hook, "body": body, "cta": cta})

        props = {k: v.strip() for k, v in row.items() if k and v is not None}
        props["dir"] = _resolve_row_dir(locale, combined_text)
        props["safeZone"] = spec["safe_zone"]

        props_file_str: Optional[str] = None
        if props_dir is not None:
            p_file = _write_json(props_dir / f"{vid}.props.json", props)
            props_file_str = str(p_file)
            props_flag = f"--props={p_file}"
        else:
            props_flag = f"--props=props/{vid}.props.json"

        variants.append({
            "variant_id": vid,
            "locale": locale,
            "aspect": aspect,
            "platform_profile": spec["platform"],
            "width": spec["width"],
            "height": spec["height"],
            "dir": props["dir"],
            "arabic_shaping_guard": has_arabic,
            "bidi_tokens_detected": mixed_tokens,
            "props_file": props_file_str,
            "props": props,
            "output_filename": f"{vid}.mp4",
            "remotion_cli_hint": (
                f"npx remotion render src/index.ts CommercialAd out/{vid}.mp4 "
                f"{props_flag} --width={spec['width']} --height={spec['height']}"
            ),
        })

    for (loc, asp), grp in groups.items():
        if len(grp) < 2:
            continue
        changed_axes = [
            axis for axis in ("hook", "body", "cta")
            if len({g[axis] for g in grp}) > 1
        ]
        if len(changed_axes) > 1:
            warnings.append(
                f"[A/B Hygiene | {loc} {asp}] Multiple copy variables changed together ({', '.join(changed_axes)}). "
                "Isolate ONE variable per test sprint for clean paid-ad attribution."
            )

    manifest = {
        "source_csv": str(csv_path),
        "total_variants": len(variants),
        "warning_count": len(warnings),
        "warnings": warnings,
        "variants": variants,
    }
    out_path = _write_json(Path(args.output), manifest)
    print(f"Success! A/B manifest ({len(variants)} variants, {len(warnings)} warning(s)) written to: {out_path}")
    return 0
