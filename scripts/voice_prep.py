#!/usr/bin/env python3
"""
Purpose: Single-Take Human Audio & Pronunciation Pre-Flight Engine for /video-director.
         Separates clean display copy from phonetic TTS scripts, strips BiDi tags before
         acronym scanning, expands currencies/percentages, audits Arabic Tashkeel coverage
         and speaking pace, and generates ready-to-run workflows for Gemini TTS, external
         Studio/ElevenLabs, and real human voice recording.
Reused In: scripts/video_director.py (`voice-prep` subcommand)
Key Entrypoints: prepare_voice_pack(), cmd_voice_prep()
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ARABIC_CHAR_RE = re.compile(r"[\u0600-\u06FF]")
ARABIC_BASE_RE = re.compile(r"[\u0621-\u064A]")
ARABIC_TASHKEEL_RE = re.compile(r"[\u064B-\u0652\u0670]")
URL_RE = re.compile(r"(?:https?://)?(?:www\.)?([A-Za-z0-9-]+(?:\.[A-Za-z]{2,})+)(?:/[^\s]*)?")
DOLLAR_RE = re.compile(r"\$(\d+(?:[.,]\d+)?)")
EURO_RE = re.compile(r"€(\d+(?:[.,]\d+)?)")
POUND_RE = re.compile(r"£(\d+(?:[.,]\d+)?)")
GULF_CURR_RE = re.compile(r"\b(SAR|AED|QAR|KWD|BHD|OMR)\s*(\d+(?:[.,]\d+)?)\b", re.IGNORECASE)
PERCENT_RE = re.compile(r"([0-9\u0660-\u0669]+(?:[.,][0-9\u0660-\u0669]+)?)\s*[%٪]")
BDI_TAG_RE = re.compile(r"</?bdi\b[^>]*>", re.IGNORECASE)
MD_SYNTAX_RE = re.compile(r"[`*_~]+")
LATIN_WORD_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9._-]{1,}\b")
PUNCT_ONLY_RE = re.compile(r"^[\W_]+$")

CURRENCY_SPOKEN = {
    "SAR": ("Saudi riyals", "ريال سعودي"),
    "AED": ("dirhams", "درهم إماراتي"),
    "QAR": ("Qatari riyals", "ريال قطري"),
    "KWD": ("Kuwaiti dinars", "دينار كويتي"),
    "BHD": ("Bahraini dinars", "دينار بحريني"),
    "OMR": ("Omani rials", "ريال عماني"),
}


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _resolve_locale(text: str, requested_locale: str) -> str:
    loc = (requested_locale or "auto").strip().lower()
    if loc in ("en", "ar", "bilingual"):
        return loc
    has_ar = bool(ARABIC_CHAR_RE.search(text))
    has_en = bool(re.search(r"[A-Za-z]", text))
    if has_ar and has_en:
        return "bilingual"
    if has_ar:
        return "ar"
    return "en"


def _flatten_pronunciation_map(
    raw_map: Optional[Dict[str, Any]], use_arabic_units: bool
) -> Dict[str, str]:
    if not raw_map:
        return {}
    resolved: Dict[str, str] = {}
    lang_key = "ar" if use_arabic_units else "en"
    for key, val in raw_map.items():
        if str(key).startswith("_"):
            continue
        if isinstance(val, dict):
            chosen = val.get(lang_key) or val.get("en") or val.get("ar")
            if isinstance(chosen, str) and chosen.strip():
                resolved[str(key)] = chosen.strip()
        elif isinstance(val, str) and val.strip():
            resolved[str(key)] = val.strip()
    return resolved


def _apply_pronunciation_map(
    text: str, pmap: Dict[str, str]
) -> Tuple[str, List[Dict[str, str]]]:
    applied: List[Dict[str, str]] = []
    updated = text
    for src in sorted(pmap.keys(), key=len, reverse=True):
        target = pmap[src]
        if re.match(r"^[A-Za-z0-9._-]+$", src):
            pattern = re.compile(rf"(?<![A-Za-z0-9_]){re.escape(src)}(?![A-Za-z0-9_])", re.IGNORECASE)
        else:
            pattern = re.compile(re.escape(src), re.IGNORECASE)
        if pattern.search(updated):
            updated = pattern.sub(target, updated)
            applied.append({"from": src, "to": target})
    return updated, applied


def _expand_spoken_traps(text: str, use_arabic_units: bool, warnings: List[str]) -> str:
    out = BDI_TAG_RE.sub("", text)
    out = MD_SYNTAX_RE.sub("", out)
    out = re.sub(r"\s*[—–]+\s*", ", ", out)

    is_ar = use_arabic_units
    out = DOLLAR_RE.sub(lambda m: f"{m.group(1)} {'دولار' if is_ar else 'dollars'}", out)
    out = EURO_RE.sub(lambda m: f"{m.group(1)} {'يورو' if is_ar else 'euros'}", out)
    out = POUND_RE.sub(lambda m: f"{m.group(1)} {'جنيه إسترليني' if is_ar else 'pounds'}", out)
    out = GULF_CURR_RE.sub(
        lambda m: f"{m.group(2)} {CURRENCY_SPOKEN[m.group(1).upper()][1 if is_ar else 0]}",
        out,
    )
    out = PERCENT_RE.sub(lambda m: f"{m.group(1)} {'بالمئة' if is_ar else 'percent'}", out)
    out = re.sub(r"/mo\b", " شهرياً" if is_ar else " per month", out, flags=re.IGNORECASE)
    out = re.sub(r"/yr\b", " سنوياً" if is_ar else " per year", out, flags=re.IGNORECASE)
    out = re.sub(r"\s*&\s*", " و " if is_ar else " and ", out)
    out = re.sub(r"\b24/7\b", "على مدار الساعة" if is_ar else "twenty-four seven", out)

    def _replace_url(match: re.Match) -> str:
        domain = match.group(1)
        if is_ar:
            warnings.append(
                f"URL/domain '{domain}' left inside Arabic TTS script — add a phonetic Arabic entry in pronunciation_map.json if needed."
            )
            return domain.replace(".", " دوت ")
        return domain.replace(".", " dot ")

    out = URL_RE.sub(_replace_url, out)
    out = re.sub(r"\s{2,}", " ", out).strip()
    return out


def prepare_voice_pack(
    text: str,
    locale: str = "auto",
    dialect: str = "neutral",
    target_duration_sec: Optional[float] = None,
    pronunciation_map: Optional[Dict[str, Any]] = None,
    style: str = "conversational-studio",
) -> Dict[str, Any]:
    display_script = " ".join((text or "").split()).strip()
    if not display_script:
        raise ValueError("Input script text is empty.")

    # Strip <bdi> and markdown before computing locale balance or scanning unmapped acronyms
    clean_for_analysis = MD_SYNTAX_RE.sub("", BDI_TAG_RE.sub("", display_script))
    resolved_locale = _resolve_locale(clean_for_analysis, locale)
    ar_chars = len(ARABIC_CHAR_RE.findall(clean_for_analysis))
    latin_chars = len(re.findall(r"[A-Za-z]", clean_for_analysis))
    use_arabic_units = (resolved_locale == "ar") or (
        resolved_locale == "bilingual" and ar_chars >= latin_chars
    )
    flat_map = _flatten_pronunciation_map(pronunciation_map, use_arabic_units)
    warnings: List[str] = []

    tts_step1, applied = _apply_pronunciation_map(clean_for_analysis, flat_map)
    tts_script = _expand_spoken_traps(tts_step1, use_arabic_units, warnings)

    words = [w for w in tts_script.split() if not PUNCT_ONLY_RE.match(w)]
    word_count = len(words)
    wpm = 135.0 if resolved_locale in ("ar", "bilingual") else 155.0
    est_sec = round((word_count / wpm) * 60.0, 2)

    ar_letters = len(ARABIC_BASE_RE.findall(tts_script))
    ar_marks = len(ARABIC_TASHKEEL_RE.findall(tts_script))
    tashkeel_pct = round((ar_marks / ar_letters) * 100.0, 1) if ar_letters > 0 else None

    if ar_letters > 0 and (ar_marks / ar_letters) < 0.25:
        warnings.append(
            f"Low Arabic Tashkeel coverage ({tashkeel_pct}% < 25%) — vocalize tts_script.txt with full "
            "Tashkeel (تشكيل كامل) before TTS synthesis to prevent mispronounced vowels."
        )

    if resolved_locale in ("ar", "bilingual"):
        known_lower = {k.lower() for k in flat_map} | {c.lower() for c in CURRENCY_SPOKEN} | {
            "dot", "and", "percent", "dollars", "euros", "pounds", "mo", "yr"
        }
        unmapped_latin = [
            w for w in dict.fromkeys(LATIN_WORD_RE.findall(tts_step1))
            if w.lower() not in known_lower
        ]
        if unmapped_latin:
            warnings.append(
                f"Unmapped Latin/acronym token(s) in Arabic/bilingual script: {unmapped_latin[:6]}. "
                "Add phonetic pronunciations to pronunciation-map.json for consistent accent flow."
            )

    if target_duration_sec is not None and target_duration_sec > 0:
        if est_sec > target_duration_sec * 1.12:
            target_words = max(1, int((target_duration_sec / 60.0) * wpm))
            warnings.append(
                f"Script pace risk: ~{est_sec}s at {int(wpm)} WPM exceeds target {target_duration_sec}s "
                f"(> 12%). Trim ~{max(1, word_count - target_words)} word(s) to avoid rushed robotic cuts."
            )

    dialect_label = {
        "neutral": "Natural conversational pace",
        "msa": "Modern Standard Arabic (الفصحى الحديثة المعاصرة)",
        "gulf": "Natural Gulf Arabic (خليجي مهذب)",
        "egyptian": "Natural Egyptian Arabic (مصري طبيعي)",
        "levantine": "Natural Levantine Arabic (شامي طبيعي)",
    }.get(dialect, dialect)

    acting_direction = (
        f"Close-mic warm studio narration ({style}), {dialect_label}, "
        "natural conversational breathing between clauses, zero robotic radio-announcer cadence, "
        "deliver in ONE continuous unbroken take."
    )

    return {
        "locale": resolved_locale,
        "dialect": dialect,
        "style": style,
        "word_count": word_count,
        "assumed_wpm": int(wpm),
        "estimated_duration_sec": est_sec,
        "target_duration_sec": target_duration_sec,
        "arabic_tashkeel_coverage_pct": tashkeel_pct,
        "pronunciation_replacements_applied": applied,
        "display_script": display_script,
        "tts_script": tts_script,
        "warnings": warnings,
        "single_take_rules": [
            "Generate or record the ENTIRE script in ONE continuous take (never split per scene).",
            "Keep 0.12s-0.22s natural breaths between phrases rather than zero-amplitude digital silence.",
            "Bridge any retake patch with 30-60ms equal-power (qsin) acrossfade + continuous room tone.",
            "Run align-captions or transcribe on the generated audio to verify zero mispronounced words before video render.",
        ],
        "workflows": {
            "gemini_tts": {
                "model": "gemini-3.8-flash-tts",
                "acting_direction": acting_direction,
                "command": "gemini-api tts -f tts_script.txt -m gemini-3.8-flash-tts --voice Kore --out vo_raw.wav",
            },
            "studio_elevenlabs": {
                "acting_direction": acting_direction,
                "recommended_settings": "Stability 0.42-0.55 | Similarity 0.75 | Style 0.25-0.40 | Continuous single pass",
                "script_file": "tts_script.txt",
            },
            "real_human_recording": {
                "cue_sheet": f"Target ~{int(wpm)} WPM | Distance 15cm off-axis | Record 3s silent room tone at start",
                "master_command": "python scripts/video_director.py vocal-master --input vo_take1.wav --denoise --output vo_master.wav --report vo_master_report.json",
            },
        },
    }


def _extract_text_from_beat_sheet(path: Path) -> str:
    data = json.loads(path.read_text(encoding="utf-8"))
    scenes = data.get("scenes") or []
    lines: List[str] = []
    for scene in scenes:
        vo = str(scene.get("voiceover_line") or "").strip()
        copy = str(scene.get("on_screen_copy") or "").strip()
        is_todo = bool(re.match(r"^\s*TODO(?:\s*\([^)]*\))?:", copy, flags=re.IGNORECASE))
        chosen = vo if vo else ("" if is_todo else copy)
        if chosen:
            if not re.search(r"[.!?؟،,]$", chosen):
                chosen += "."
            lines.append(chosen)
    if not lines:
        raise ValueError("Beat sheet contains no voiceover_line or non-TODO on_screen_copy entries.")
    return " ".join(lines)


def cmd_voice_prep(args: argparse.Namespace) -> int:
    try:
        if args.text:
            raw_text = args.text
        elif args.script:
            s_path = Path(args.script)
            if not s_path.is_file():
                raise FileNotFoundError(f"Script file not found: {s_path}")
            raw_text = s_path.read_text(encoding="utf-8-sig")
        else:
            b_path = Path(args.beat_sheet)
            if not b_path.is_file():
                raise FileNotFoundError(f"Beat sheet JSON not found: {b_path}")
            raw_text = _extract_text_from_beat_sheet(b_path)

        pmap: Optional[Dict[str, Any]] = None
        if args.pronunciation_map:
            p_path = Path(args.pronunciation_map)
            if not p_path.is_file():
                raise FileNotFoundError(f"Pronunciation map JSON not found: {p_path}")
            pmap = json.loads(p_path.read_text(encoding="utf-8"))
        elif getattr(args, "brand_kit", None):
            bk_path = Path(args.brand_kit)
            if not bk_path.is_file():
                raise FileNotFoundError(f"Brand kit JSON not found: {bk_path}")
            bk_data = json.loads(bk_path.read_text(encoding="utf-8"))
            rel_pmap = bk_data.get("pronunciation_map_path")
            if rel_pmap:
                candidate = Path(rel_pmap)
                if not candidate.is_absolute():
                    candidate = bk_path.parent / rel_pmap
                if candidate.is_file():
                    pmap = json.loads(candidate.read_text(encoding="utf-8"))

        pack = prepare_voice_pack(
            text=raw_text,
            locale=args.locale,
            dialect=args.dialect,
            target_duration_sec=args.duration,
            pronunciation_map=pmap,
            style=args.style,
        )
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "display_script.txt").write_text(pack["display_script"] + "\n", encoding="utf-8")
    (out_dir / "tts_script.txt").write_text(pack["tts_script"] + "\n", encoding="utf-8")
    pack_path = _write_json(out_dir / "voice_pack.json", pack)
    print(
        f"Success! Voice pack [{pack['locale']}, {pack['word_count']} words, "
        f"~{pack['estimated_duration_sec']}s, {len(pack['warnings'])} warning(s)] -> {pack_path}"
    )
    return 0
