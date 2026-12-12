#!/usr/bin/env python3
"""
Purpose: Deterministic Storyboard Linter & Anti-PPT / RTL / Zero-Music Gate for /video-director.
         Validates timing & frame-rate continuity, format-adaptive hook & CTA pacing,
         silent/motion-only reading-time budgets, shot/camera diversity, banned lazy
         transitions, Arabic ligature safety, Zero-Music compliance, and cadence alignment.
Reused In: scripts/video_director.py (`storyboard-lint` subcommand)
Key Entrypoints: lint_storyboard(), cmd_storyboard_lint()
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

SCRIPTS_ROOT = Path(__file__).resolve().parent
if str(SCRIPTS_ROOT) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_ROOT))

from policy_guard import MUSIC_BAN_RE  # noqa: E402


REQUIRED_TOP_KEYS = ("project_title", "platform", "locale", "fps", "duration_sec", "scenes")
SHORT_FORM_PLATFORMS = {"reels", "tiktok", "shorts", "universal-9x16"}
COMMERCIAL_FORMATS = {"commercial", "reel", "launch", "ab-batch", "motion-only"}
LONG_NARRATIVE_FORMATS = {"brand-film", "explainer", "motion-only"}

BANNED_TRANSITION_RE = re.compile(
    r"^\s*(?:cross[\s-]*fade|fade|dissolve|linear[\s-]*fade|none)\s*$", re.IGNORECASE
)
CHAR_SPLIT_RE = re.compile(
    r"(?:letter-by-letter|character-by-character|per-character|split\(\s*['\"]{2}\s*\))",
    re.IGNORECASE,
)
TODO_PLACEHOLDER_RE = re.compile(r"\bTODO(?:\s*\([^)]*\))?:", re.IGNORECASE)
EXTRA_MUSIC_BAN_RE = re.compile(
    r"(?:\b(?:loopcraft|instrumental|piano\s+bed|guitar\s+bed|lo-?fi\s+beat|synth\s+track)\b|"
    r"(?:موسيقى|موسيقي|أغنية|اغنية|لحن|معزوفة))",
    re.IGNORECASE,
)
ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_OR_NUM_TOKEN_RE = re.compile(r"(?:https?://\S+|\b[A-Za-z0-9][A-Za-z0-9._/%$+-]*\b)")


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


def _lint_scene_sequence(
    scenes: List[Dict[str, Any]],
    duration_sec: float,
    fps: float,
    errors: List[str],
    warnings: List[str],
    fixes: List[str],
) -> None:
    first_start = scenes[0].get("start_sec")
    if first_start is not None:
        try:
            if float(first_start) > 0.05:
                errors.append(
                    f"First scene ({scenes[0].get('scene_id', 'S01')}) starts at {first_start}s (> 0.05s); timeline must start at 0.0s."
                )
                fixes.append("Set Scene 1 start_sec=0.0 and start_frame=0.")
        except (TypeError, ValueError):
            pass

    for idx, scene in enumerate(scenes):
        sid = scene.get("scene_id") or f"S{idx + 1:02d}"
        s_sec = scene.get("start_sec")
        e_sec = scene.get("end_sec")
        s_frm = scene.get("start_frame")
        e_frm = scene.get("end_frame")

        if s_sec is None or e_sec is None or s_frm is None or e_frm is None:
            errors.append(f"{sid}: missing start_sec, end_sec, start_frame, or end_frame.")
            continue
        try:
            s_sec_f, e_sec_f = float(s_sec), float(e_sec)
            s_frm_i, e_frm_i = int(s_frm), int(e_frm)
        except (TypeError, ValueError):
            errors.append(f"{sid}: non-numeric start/end timing values.")
            continue

        if s_sec_f >= e_sec_f:
            errors.append(f"{sid}: start_sec ({s_sec}) must be < end_sec ({e_sec}).")
        if s_frm_i >= e_frm_i:
            errors.append(f"{sid}: start_frame ({s_frm}) must be < end_frame ({e_frm}).")

        if fps > 0:
            exp_sf = int(round(s_sec_f * fps))
            exp_ef = int(round(e_sec_f * fps))
            if abs(s_frm_i - exp_sf) > 2 or abs(e_frm_i - exp_ef) > 2:
                errors.append(
                    f"{sid}: frame numbers ({s_frm_i}..{e_frm_i}) mismatch seconds ({s_sec_f}..{e_sec_f}s @ {fps} fps; expected ~{exp_sf}..{exp_ef})."
                )
                fixes.append(f"Recompute {sid} start_frame/end_frame from Math.round(sec * fps).")

        if idx > 0:
            prev = scenes[idx - 1]
            prev_end = prev.get("end_sec")
            if prev_end is not None:
                try:
                    prev_end_f = float(prev_end)
                    if s_sec_f < prev_end_f - 0.04:
                        errors.append(f"{sid}: overlaps previous scene ({s_sec_f}s < {prev_end_f}s).")
                    elif s_sec_f - prev_end_f > 0.08:
                        errors.append(f"{sid}: dead gap after previous scene ({prev_end_f}s -> {s_sec_f}s).")
                except (TypeError, ValueError):
                    pass

    last = scenes[-1]
    last_end = last.get("end_sec")
    if last_end is not None:
        try:
            if abs(float(last_end) - float(duration_sec)) > 0.25:
                errors.append(
                    f"Timeline end ({last_end}s) does not match duration_sec ({duration_sec}s) within +/-0.25s."
                )
                fixes.append("Align final scene end_sec/end_frame to match duration_sec.")
        except (TypeError, ValueError):
            pass


def _lint_hook_and_cta(
    scenes: List[Dict[str, Any]],
    fmt: str,
    duration_sec: float,
    warnings: List[str],
    fixes: List[str],
) -> None:
    first = scenes[0]
    first_role = (first.get("role") or "").strip().lower()
    first_end = float(first.get("end_sec", 0.0) or 0.0)
    is_long_form = fmt in LONG_NARRATIVE_FORMATS or duration_sec >= 45.0
    max_hook_sec = 5.5 if is_long_form else 3.5

    if fmt in COMMERCIAL_FORMATS and first_role != "hook":
        warnings.append(
            f"First scene ({first.get('scene_id', 'S01')}) has role '{first_role or 'unset'}'; "
            "expected 'hook' for opening scroll-stop."
        )
        fixes.append("Make Scene 1 a dedicated 'hook' establishing contrast or proof.")
    if (fmt in COMMERCIAL_FORMATS or fmt in LONG_NARRATIVE_FORMATS) and first_end > max_hook_sec:
        warnings.append(
            f"Hook scene ({first.get('scene_id', 'S01')}) runs {first_end:.2f}s (> {max_hook_sec:.1f}s); "
            "risk of losing attention before the premise lands."
        )
        fixes.append(f"Tighten Scene 1 hook to <= {max_hook_sec:.1f}s.")

    last = scenes[-1]
    last_role = (last.get("role") or "").strip().lower()
    last_dur = float(last.get("end_sec", 0.0) or 0.0) - float(last.get("start_sec", 0.0) or 0.0)
    min_cta_sec = 2.5 if duration_sec >= 45.0 else 1.8
    if last_role == "cta_endcard" and last_dur < min_cta_sec:
        warnings.append(
            f"CTA end-card ({last.get('scene_id', 'end')}) lasts {last_dur:.2f}s (< {min_cta_sec:.1f}s); "
            "viewers need enough hold time to read brand/URL."
        )
        fixes.append(f"Extend CTA end-card hold to >= {min_cta_sec + 0.2:.1f}s.")


def _lint_anti_ppt_and_rtl(
    scenes: List[Dict[str, Any]],
    fmt: str,
    audio_mode: str,
    locale: str,
    duration_sec: float,
    is_vertical: bool,
    errors: List[str],
    warnings: List[str],
    fixes: List[str],
) -> None:
    lazy_trans_scenes: List[str] = []
    consecutive_cam = 1
    prev_cam = None
    prev_recipe = None
    is_long_form = fmt in LONG_NARRATIVE_FORMATS or duration_sec >= 45.0
    max_scene_sec = 6.5 if is_long_form else 3.5
    is_no_vo = audio_mode in ("sfx-only", "silent") or fmt == "motion-only"

    for idx, scene in enumerate(scenes):
        sid = scene.get("scene_id") or f"S{idx + 1:02d}"
        dur = float(scene.get("end_sec", 0.0) or 0.0) - float(scene.get("start_sec", 0.0) or 0.0)
        v_dir = str(scene.get("visual_direction") or "")
        copy = str(scene.get("on_screen_copy") or "")
        vo = str(scene.get("voiceover_line") or "").strip()
        cam = str(scene.get("camera_move") or "").strip().lower()
        recipe = str(scene.get("shot_recipe") or "").strip()
        trans = str(scene.get("transition_out") or "").strip()

        if is_vertical and fmt != "talking-head" and dur > max_scene_sec:
            warnings.append(
                f"{sid}: lasts {dur:.2f}s on 9:16 (> {max_scene_sec:.1f}s) — risks static slide-deck pacing."
            )
            fixes.append(f"Split {sid} or inject an internal visual state change every 1.5s-2.5s.")

        if recipe and prev_recipe and recipe == prev_recipe:
            warnings.append(
                f"{sid}: repeats consecutive shot_recipe '{recipe}' — swap recipe for visual variety."
            )
        prev_recipe = recipe or None

        if cam and cam == prev_cam:
            consecutive_cam += 1
            if consecutive_cam == 3:
                warnings.append(
                    f"{sid}: 3+ consecutive scenes use identical camera_move '{scene.get('camera_move')}'."
                )
        else:
            consecutive_cam = 1
        prev_cam = cam or None

        is_last = idx == len(scenes) - 1
        if not is_last and trans and BANNED_TRANSITION_RE.match(trans):
            lazy_trans_scenes.append(f"{sid} ('{trans}')")

        copy_is_todo = bool(TODO_PLACEHOLDER_RE.search(copy))
        clean_copy = re.sub(r"<[^>]+>", " ", copy).strip()
        word_count = len(clean_copy.split())
        if is_vertical and not copy_is_todo and word_count > 12:
            warnings.append(
                f"{sid}: on_screen_copy has {word_count} words (> 12) — trim to <= 7 punchy words."
            )

        if is_no_vo and not copy_is_todo and word_count >= 3:
            min_read = round(word_count * 0.35 + 0.6, 2)
            if dur < min_read:
                warnings.append(
                    f"{sid}: motion-only/silent reading-time risk — {word_count} words in {dur:.2f}s (needs >= {min_read:.2f}s)."
                )
                fixes.append(f"Trim copy or extend {sid} hold to >= {min_read:.2f}s for silent readability.")
        if is_no_vo and vo:
            warnings.append(f"{sid}: voiceover_line populated despite audio_mode='{audio_mode}' / format='{fmt}'.")

        if TODO_PLACEHOLDER_RE.search(v_dir) or copy_is_todo:
            warnings.append(f"{sid}: contains unfilled 'TODO' placeholder.")

        has_arabic = bool(ARABIC_RE.search(copy)) or locale in ("ar", "bilingual")
        if has_arabic and CHAR_SPLIT_RE.search(v_dir):
            errors.append(
                f"{sid}: visual_direction requests character-level splitting on Arabic/bilingual text, "
                "which breaks connected Arabic ligatures."
            )
            fixes.append(
                f"Change {sid} to word-stagger or RTL clip-path wipe (see references/04-arabic-bilingual-motion.md)."
            )

        bidi_tokens = _detect_unwrapped_bidi_tokens(copy)
        if bidi_tokens:
            warnings.append(
                f"{sid}: Arabic copy mixes unwrapped Latin/numeric token(s) {bidi_tokens[:5]} — "
                "wrap in <bdi dir='ltr'>...</bdi>."
            )

    if len(lazy_trans_scenes) >= 2:
        errors.append(
            f"Anti-PPT Gate: {len(lazy_trans_scenes)} scenes use banned linear/crossfade transitions "
            f"({', '.join(lazy_trans_scenes)})."
        )
        fixes.append(
            "Replace crossfade/fade/dissolve with object-carried transitions (Accent Flood, Zoom-Through, Match Cut, Whip-Pan)."
        )
    elif len(lazy_trans_scenes) == 1:
        warnings.append(
            f"Scene {lazy_trans_scenes[0]} uses a lazy fade/crossfade — prefer an object-carried transition."
        )


def _lint_beat_alignment(
    scenes: List[Dict[str, Any]],
    beats_data: Dict[str, Any],
    warnings: List[str],
    fixes: List[str],
) -> None:
    markers = beats_data.get("beats") or beats_data.get("cadence_markers") or []
    beat_times = [float(b["time_sec"]) for b in markers if isinstance(b, dict) and "time_sec" in b]
    if not beat_times:
        warnings.append("Supplied --beats file contains 0 beat/cadence timestamps; skipped alignment check.")
        return

    drifted: List[str] = []
    for idx, scene in enumerate(scenes):
        if idx == 0:
            continue
        sid = scene.get("scene_id") or f"S{idx + 1:02d}"
        start_t = float(scene.get("start_sec", 0.0) or 0.0)
        nearest_delta = min(abs(start_t - bt) for bt in beat_times)
        if nearest_delta > 0.06:
            drifted.append(f"{sid} ({round(nearest_delta * 1000)}ms off)")

    if drifted:
        warnings.append(f"Beat alignment drift (> 60ms) on scene cut(s): {', '.join(drifted)}.")
        fixes.append("Snap scene start_sec/start_frame boundaries to beat-grid or audio-beats cadence timestamps.")


def _lint_zero_music(
    beat_sheet: Dict[str, Any],
    scenes: List[Dict[str, Any]],
    errors: List[str],
    fixes: List[str],
) -> None:
    for top_key in ("music_track", "background_music", "music_bpm", "bgm", "soundtrack"):
        if beat_sheet.get(top_key):
            errors.append(
                f"Immutable Zero-Music Policy violation: top-level '{top_key}' is strictly forbidden."
            )
            fixes.append("Remove all music keys/tracks; use human voiceover + non-musical SFX only.")

    for idx, scene in enumerate(scenes):
        sid = scene.get("scene_id") or f"S{idx + 1:02d}"
        fields = [
            ("visual_direction", str(scene.get("visual_direction") or "")),
            ("camera_move", str(scene.get("camera_move") or "")),
            ("on_screen_copy", str(scene.get("on_screen_copy") or "")),
            ("voiceover_line", str(scene.get("voiceover_line") or "")),
            ("transition_out", str(scene.get("transition_out") or "")),
        ]
        for cue in scene.get("sfx_cues") or []:
            if isinstance(cue, dict):
                fields.append(("sfx_cues", f"{cue.get('category', '')} {cue.get('desc', '')}"))
        for field_name, val in fields:
            m = MUSIC_BAN_RE.search(val) or EXTRA_MUSIC_BAN_RE.search(val)
            if m:
                errors.append(
                    f"{sid}: Immutable Zero-Music Policy violation in {field_name} ('{m.group(0)}')."
                )
                fixes.append(
                    f"Remove '{m.group(0)}' from {sid}; only human voiceover, non-musical SFX, and silence are permitted."
                )


def lint_storyboard(
    beat_sheet: Dict[str, Any], beats_data: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    fixes: List[str] = []

    missing_top = [k for k in REQUIRED_TOP_KEYS if k not in beat_sheet]
    if missing_top:
        errors.append(f"Missing required top-level key(s): {', '.join(missing_top)}.")

    scenes = beat_sheet.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("Storyboard 'scenes' must be a non-empty list.")
        return {
            "status": "FAIL",
            "summary": {"scene_count": 0, "error_count": len(errors), "warning_count": len(warnings)},
            "errors": errors,
            "warnings": warnings,
            "recommended_fixes": ["Run `brief-init` to scaffold a valid beat_sheet.json."],
        }

    fmt = str(beat_sheet.get("format") or "commercial").strip().lower()
    audio_mode = str(beat_sheet.get("audio_mode") or ("sfx-only" if fmt == "motion-only" else "vo-sfx")).strip().lower()
    platform = str(beat_sheet.get("platform") or "").strip().lower()
    aspect = str(beat_sheet.get("aspect") or "").strip()
    locale = str(beat_sheet.get("locale") or "en").strip().lower()
    duration_sec = float(beat_sheet.get("duration_sec") or 0.0)
    fps = float(beat_sheet.get("fps") or 0.0)
    is_vertical = aspect == "9:16" or platform in SHORT_FORM_PLATFORMS

    _lint_scene_sequence(scenes, duration_sec, fps, errors, warnings, fixes)
    _lint_hook_and_cta(scenes, fmt, duration_sec, warnings, fixes)
    _lint_anti_ppt_and_rtl(scenes, fmt, audio_mode, locale, duration_sec, is_vertical, errors, warnings, fixes)
    _lint_zero_music(beat_sheet, scenes, errors, fixes)

    if beats_data is not None:
        _lint_beat_alignment(scenes, beats_data, warnings, fixes)

    status = "FAIL" if errors else ("WARN" if warnings else "PASS")
    dedup_fixes = list(dict.fromkeys(fixes))
    return {
        "status": status,
        "summary": {
            "project_title": beat_sheet.get("project_title", ""),
            "format": fmt,
            "audio_mode": audio_mode,
            "platform": platform,
            "locale": locale,
            "scene_count": len(scenes),
            "error_count": len(errors),
            "warning_count": len(warnings),
        },
        "errors": errors,
        "warnings": warnings,
        "recommended_fixes": dedup_fixes,
    }


def cmd_storyboard_lint(args: argparse.Namespace) -> int:
    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"Error: Storyboard JSON not found: {in_path}", file=sys.stderr)
        return 1

    try:
        beat_sheet = json.loads(in_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"Error: Invalid storyboard JSON ({in_path}): {exc}", file=sys.stderr)
        return 1

    beats_data: Optional[Dict[str, Any]] = None
    if args.beats:
        beats_path = Path(args.beats)
        if not beats_path.is_file():
            print(f"Error: Beats JSON not found: {beats_path}", file=sys.stderr)
            return 1
        try:
            beats_data = json.loads(beats_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            print(f"Error: Invalid beats JSON ({beats_path}): {exc}", file=sys.stderr)
            return 1

    report = {"input": str(in_path), **lint_storyboard(beat_sheet, beats_data)}
    out_path = _write_json(Path(args.output), report)
    print(
        f"Storyboard Lint: {report['status']} "
        f"({report['summary']['error_count']} error(s), {report['summary']['warning_count']} warning(s)) "
        f"-> {out_path}"
    )
    return 1 if report["status"] == "FAIL" else 0
