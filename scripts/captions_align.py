#!/usr/bin/env python3
"""
Purpose: WhisperX / SRT word-level caption aligner & Remotion `@remotion/captions`
         JSON converter for /video-director (supports EN/AR RTL, BiDi detection,
         speaker-aware mobile Reels paging, and optional local `whisperx` CLI).
Reused In: scripts/video_director.py (`align-captions` subcommand)
Key Entrypoints: convert_whisperx_json(), convert_srt_text(), cmd_align_captions()
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_OR_NUM_TOKEN_RE = re.compile(r"(?:https?://\S+|\b[A-Za-z0-9][A-Za-z0-9._/%$+-]*\b)")
SRT_TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)
TAG_RE = re.compile(r"<[^>]+>")
SENTENCE_END_RE = re.compile(r"[.!?؟]$")


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _detect_bidi_tokens(text: str) -> List[str]:
    if not text or not ARABIC_RE.search(text):
        return []
    return list(dict.fromkeys(LATIN_OR_NUM_TOKEN_RE.findall(text)))


def _distribute_words(
    words: List[str],
    start_ms: int,
    end_ms: int,
    speaker: Optional[str] = None,
    confidence: Optional[float] = None,
) -> List[Dict[str, Any]]:
    if not words:
        return []
    safe_end = max(start_ms + len(words), end_ms)
    total = safe_end - start_ms
    step = total / len(words)
    out: List[Dict[str, Any]] = []
    for idx, word in enumerate(words):
        w_start = int(round(start_ms + idx * step))
        w_end = int(round(start_ms + (idx + 1) * step))
        if w_end < w_start:
            w_end = w_start
        out.append(
            {
                "raw": word,
                "startMs": w_start,
                "endMs": w_end,
                "confidence": confidence,
                "speaker": speaker,
            }
        )
    return out


def _normalize_tokens_and_pages(
    raw_tokens: List[Dict[str, Any]],
    words_per_page: int,
    max_page_ms: int,
    locale: str,
    source_kind: str,
) -> Dict[str, Any]:
    words_per_page = max(1, min(6, words_per_page))
    remotion_captions: List[Dict[str, Any]] = []
    pages: List[Dict[str, Any]] = []

    current_page_tokens: List[Dict[str, Any]] = []
    last_end_ms = 0

    def flush_page() -> None:
        nonlocal current_page_tokens
        if not current_page_tokens:
            return
        page_text = "".join(t["caption"]["text"] for t in current_page_tokens).strip()
        speakers = [t["speaker"] for t in current_page_tokens if t.get("speaker")]
        page_tokens = []
        for idx_p, item in enumerate(current_page_tokens):
            tok_copy = dict(item["caption"])
            if idx_p == 0:
                tok_copy["text"] = tok_copy["text"].lstrip()
            page_tokens.append(tok_copy)
        pages.append(
            {
                "page_index": len(pages) + 1,
                "text": page_text,
                "startMs": page_tokens[0]["startMs"],
                "endMs": page_tokens[-1]["endMs"],
                "speaker": speakers[0] if speakers else None,
                "tokens": page_tokens,
            }
        )
        current_page_tokens = []

    for idx, tok in enumerate(raw_tokens):
        word_text = str(tok["raw"]).strip()
        if not word_text:
            continue
        start_ms = max(0, int(tok["startMs"]))
        end_ms = max(start_ms, int(tok["endMs"]))
        if remotion_captions and start_ms < last_end_ms:
            start_ms = last_end_ms
            if end_ms < start_ms:
                end_ms = start_ms
        last_end_ms = end_ms

        formatted_text = word_text if not remotion_captions else f" {word_text}"
        cap = {
            "text": formatted_text,
            "startMs": start_ms,
            "endMs": end_ms,
            "timestampMs": int(round((start_ms + end_ms) / 2.0)),
            "confidence": tok.get("confidence"),
        }
        remotion_captions.append(cap)

        if current_page_tokens:
            prev_end = current_page_tokens[-1]["caption"]["endMs"]
            prev_speaker = current_page_tokens[-1].get("speaker")
            page_start = current_page_tokens[0]["caption"]["startMs"]
            speaker_changed = tok.get("speaker") and prev_speaker and tok.get("speaker") != prev_speaker
            if (
                len(current_page_tokens) >= words_per_page
                or (start_ms - prev_end) > 500
                or (end_ms - page_start) > max_page_ms
                or speaker_changed
            ):
                flush_page()

        current_page_tokens.append({"caption": cap, "speaker": tok.get("speaker")})
        if SENTENCE_END_RE.search(word_text):
            flush_page()

    flush_page()

    full_text = "".join(c["text"] for c in remotion_captions).strip()
    has_arabic = bool(ARABIC_RE.search(full_text)) or locale.lower() in ("ar", "bilingual")
    text_dir = "rtl" if has_arabic else "ltr"
    bidi_tokens = _detect_bidi_tokens(full_text) if has_arabic else []

    warnings: List[str] = []
    if bidi_tokens:
        warnings.append(
            f"Arabic captions contain embedded Latin/numeric tokens {bidi_tokens[:8]} — "
            "render inside <bdi dir='ltr'>...</bdi> to preserve BiDi order."
        )
    if not remotion_captions:
        warnings.append("No caption tokens extracted from source.")

    return {
        "source": source_kind,
        "dir": text_dir,
        "has_arabic": has_arabic,
        "words_per_page": words_per_page,
        "total_tokens": len(remotion_captions),
        "total_pages": len(pages),
        "bidi_tokens_detected": bidi_tokens,
        "warnings": warnings,
        "remotion_captions": remotion_captions,
        "caption_pages": pages,
    }


def convert_whisperx_json(
    payload: Dict[str, Any],
    words_per_page: int = 3,
    max_page_ms: int = 1600,
    locale: str = "auto",
) -> Dict[str, Any]:
    segments = payload.get("segments")
    if not isinstance(segments, list):
        raise ValueError("WhisperX JSON must contain a 'segments' list.")

    raw_tokens: List[Dict[str, Any]] = []
    for seg in segments:
        if not isinstance(seg, dict):
            continue
        seg_start_ms = int(round(float(seg.get("start") or 0.0) * 1000))
        seg_end_ms = int(round(float(seg.get("end") or (seg_start_ms / 1000.0)) * 1000))
        seg_speaker = seg.get("speaker")
        seg_words = seg.get("words")

        if isinstance(seg_words, list) and seg_words:
            # Interpolate any missing word-level timestamps cleanly across segment span
            parsed_items: List[Dict[str, Any]] = []
            for w in seg_words:
                if not isinstance(w, dict):
                    continue
                txt = str(w.get("word") or w.get("text") or "").strip()
                if not txt:
                    continue
                w_start = w.get("start")
                w_end = w.get("end")
                score = w.get("score") if "score" in w else w.get("confidence")
                conf = round(float(score), 4) if score is not None else None
                parsed_items.append(
                    {
                        "raw": txt,
                        "start": float(w_start) if w_start is not None else None,
                        "end": float(w_end) if w_end is not None else None,
                        "confidence": conf,
                        "speaker": w.get("speaker") or seg_speaker,
                    }
                )

            if not parsed_items:
                continue

            if all(item["start"] is not None and item["end"] is not None for item in parsed_items):
                for item in parsed_items:
                    raw_tokens.append(
                        {
                            "raw": item["raw"],
                            "startMs": int(round(item["start"] * 1000)),
                            "endMs": int(round(item["end"] * 1000)),
                            "confidence": item["confidence"],
                            "speaker": item["speaker"],
                        }
                    )
            else:
                # Neighbor-anchored interpolation so missing word timestamps never overlap known neighbors
                n = len(parsed_items)
                known_indices = [
                    idx_k for idx_k, item in enumerate(parsed_items)
                    if item["start"] is not None and item["end"] is not None
                ]
                resolved_ms: List[Tuple[int, int]] = [(0, 0)] * n
                for idx_k in known_indices:
                    s_v = int(round(parsed_items[idx_k]["start"] * 1000))
                    e_v = max(s_v, int(round(parsed_items[idx_k]["end"] * 1000)))
                    resolved_ms[idx_k] = (s_v, e_v)

                # Fill contiguous unknown spans strictly between nearest left and right known anchors
                i = 0
                while i < n:
                    if parsed_items[i]["start"] is not None and parsed_items[i]["end"] is not None:
                        i += 1
                        continue
                    j = i
                    while j < n and not (parsed_items[j]["start"] is not None and parsed_items[j]["end"] is not None):
                        j += 1
                    left_ms = resolved_ms[i - 1][1] if i > 0 else seg_start_ms
                    right_ms = resolved_ms[j][0] if j < n else max(left_ms + (j - i), seg_end_ms)
                    span_len = max(1, j - i)
                    safe_right = max(left_ms + span_len, right_ms)
                    step = (safe_right - left_ms) / span_len
                    for k in range(i, j):
                        off = k - i
                        s_ms = int(round(left_ms + off * step))
                        e_ms = max(s_ms, int(round(left_ms + (off + 1) * step)))
                        resolved_ms[k] = (s_ms, e_ms)
                    i = j

                for item, (s_ms, e_ms) in zip(parsed_items, resolved_ms):
                    raw_tokens.append(
                        {
                            "raw": item["raw"],
                            "startMs": s_ms,
                            "endMs": max(s_ms, e_ms),
                            "confidence": item["confidence"],
                            "speaker": item["speaker"],
                        }
                    )
        else:
            seg_text = str(seg.get("text") or "").strip()
            if seg_text:
                raw_tokens.extend(
                    _distribute_words(seg_text.split(), seg_start_ms, seg_end_ms, speaker=seg_speaker)
                )

    detected_lang = str(payload.get("language") or locale)
    return _normalize_tokens_and_pages(
        raw_tokens, words_per_page, max_page_ms, detected_lang, "whisperx-json"
    )


def _srt_hms_to_ms(h: str, m: str, s: str, ms: str) -> int:
    return ((int(h) * 3600) + (int(m) * 60) + int(s)) * 1000 + int(ms)


def convert_srt_text(
    srt_text: str,
    words_per_page: int = 3,
    max_page_ms: int = 1600,
    locale: str = "auto",
) -> Dict[str, Any]:
    blocks = re.split(r"\r?\n\s*\r?\n", srt_text.strip())
    raw_tokens: List[Dict[str, Any]] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if not lines:
            continue
        match = None
        text_start_idx = 0
        for idx, line in enumerate(lines):
            m = SRT_TIME_RE.search(line)
            if m:
                match = m
                text_start_idx = idx + 1
                break
        if not match:
            continue
        start_ms = _srt_hms_to_ms(match.group(1), match.group(2), match.group(3), match.group(4))
        end_ms = _srt_hms_to_ms(match.group(5), match.group(6), match.group(7), match.group(8))
        cue_text = " ".join(lines[text_start_idx:])
        cue_text = TAG_RE.sub("", cue_text).strip()
        words = cue_text.split()
        raw_tokens.extend(_distribute_words(words, start_ms, end_ms))

    return _normalize_tokens_and_pages(raw_tokens, words_per_page, max_page_ms, locale, "srt")


def _run_whisperx_cli(args: argparse.Namespace) -> Dict[str, Any]:
    media_path = Path(args.input)
    if not media_path.is_file():
        raise FileNotFoundError(f"Input media file not found: {media_path}")

    cmd_name = getattr(args, "whisperx_cmd", "whisperx") or "whisperx"
    whisperx_bin = shutil.which(cmd_name)
    if not whisperx_bin:
        raise RuntimeError(
            f"'{cmd_name}' CLI not found on PATH. Install with `pip install whisperx` "
            "(or `uvx whisperx ...`) or pass an existing JSON/SRT via `--from-whisperx` / `--from-srt`."
        )

    with tempfile.TemporaryDirectory() as tmp:
        cmd = [
            whisperx_bin,
            str(media_path),
            "--model",
            args.model,
            "--compute_type",
            args.compute_type,
            "--output_format",
            "json",
            "--output_dir",
            tmp,
        ]
        if args.language and args.language.lower() != "auto":
            cmd.extend(["--language", args.language])
        if args.diarize:
            cmd.append("--diarize")

        proc = subprocess.run(
            cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600
        )
        if proc.returncode != 0:
            raise RuntimeError(f"whisperx failed ({proc.returncode}): {proc.stderr.strip()}")

        json_files = sorted(Path(tmp).glob("*.json"))
        if not json_files:
            raise RuntimeError("whisperx completed but produced no JSON output file.")
        return json.loads(json_files[0].read_text(encoding="utf-8"))


def cmd_align_captions(args: argparse.Namespace) -> int:
    try:
        if args.from_whisperx:
            src_path = Path(args.from_whisperx)
            if not src_path.is_file():
                raise FileNotFoundError(f"WhisperX JSON not found: {src_path}")
            payload = json.loads(src_path.read_text(encoding="utf-8"))
            result = convert_whisperx_json(
                payload, words_per_page=args.words_per_page, locale=args.language
            )
        elif args.from_srt:
            src_path = Path(args.from_srt)
            if not src_path.is_file():
                raise FileNotFoundError(f"SRT file not found: {src_path}")
            srt_text = src_path.read_text(encoding="utf-8-sig")
            result = convert_srt_text(
                srt_text, words_per_page=args.words_per_page, locale=args.language
            )
        else:
            payload = _run_whisperx_cli(args)
            result = convert_whisperx_json(
                payload, words_per_page=args.words_per_page, locale=args.language
            )
    except (FileNotFoundError, RuntimeError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    out_path = _write_json(Path(args.output), result)
    msg = (
        f"Success! Aligned {result['total_tokens']} token(s) into {result['total_pages']} page(s) "
        f"[dir={result['dir']}] -> {out_path}"
    )
    if args.remotion_out:
        rem_path = _write_json(Path(args.remotion_out), result["remotion_captions"])
        msg += f" | Remotion array -> {rem_path}"
    print(msg)
    return 0
