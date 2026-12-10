#!/usr/bin/env python3
"""
Purpose: Platform Specs, Safe-Zone SVG Guides, BPM Beat-Grid Math & Brand-Kit Brief
         Scaffolding (`specs`, `beat-grid`, `brief-init`) for /video-director.
Reused In: scripts/video_director.py
Key Entrypoints: PLATFORM_SPECS, _enrich_spec(), compute_beat_grid(),
                 cmd_specs(), cmd_beat_grid(), cmd_brief_init()
"""

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


PLATFORM_SPECS: Dict[str, Dict[str, Any]] = {
    "reels": {
        "name": "Instagram Reels",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 90,
        "margins": {"top": 220, "bottom": 420, "left": 60, "right": 150},
    },
    "tiktok": {
        "name": "TikTok",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 460, "left": 60, "right": 160},
    },
    "shorts": {
        "name": "YouTube Shorts",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 380, "left": 60, "right": 160},
    },
    "universal-9x16": {
        "name": "Universal 9:16 (Reels + TikTok + Shorts)",
        "aspect": "9:16",
        "width": 1080,
        "height": 1920,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 90,
        "margins": {"top": 250, "bottom": 480, "left": 60, "right": 160},
    },
    "meta-feed": {
        "name": "Meta Feed Vertical (4:5)",
        "aspect": "4:5",
        "width": 1080,
        "height": 1350,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 120,
        "margins": {"top": 90, "bottom": 110, "left": 72, "right": 72},
    },
    "square": {
        "name": "Square Carousel / LinkedIn (1:1)",
        "aspect": "1:1",
        "width": 1080,
        "height": 1080,
        "recommended_fps": 30,
        "fps_options": [30, 60],
        "max_duration_sec": 120,
        "margins": {"top": 80, "bottom": 100, "left": 80, "right": 80},
    },
    "youtube": {
        "name": "YouTube / Web Hero (16:9)",
        "aspect": "16:9",
        "width": 1920,
        "height": 1080,
        "recommended_fps": 30,
        "fps_options": [24, 30, 60],
        "max_duration_sec": 600,
        "margins": {"top": 72, "bottom": 120, "left": 96, "right": 96},
    },
}

ROLE_RECIPES = {
    "hook": ("HOOK-SLAM", "Fast push-in 1.08 -> 1.00 + beat slam"),
    "problem": ("HOOK-KINETIC-TRIPLET", "Contrast background switch + horizontal glide"),
    "solve": ("UI-25D-FLOAT", "2.5D tilted perspective glide (rotateY -8deg)"),
    "demo": ("UI-CURSOR-CLICK", "Arc cursor glide + click dip + ripple"),
    "proof": ("PROOF-COUNTER-BAR", "Staggered vertical bar rise + subtle crane up"),
    "comparison": ("HOOK-SPLIT-RACE", "Divider sweep + parallel live race pan"),
    "agitate": ("PROOF-BEFORE-AFTER", "Locked tripod + highlight tension sweep"),
    "cta_endcard": ("CTA-BRAND-LOCKUP", "Editorial settle + gentle breathing lockup"),
}
MID_ROLES = ("problem", "solve", "demo", "proof", "comparison", "agitate")


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _enrich_spec(key: str) -> Dict[str, Any]:
    raw = PLATFORM_SPECS[key]
    m = raw["margins"]
    w, h = raw["width"], raw["height"]
    safe_w = w - m["left"] - m["right"]
    safe_h = h - m["top"] - m["bottom"]
    return {
        "platform": key,
        "name": raw["name"],
        "aspect": raw["aspect"],
        "width": w,
        "height": h,
        "recommended_fps": raw["recommended_fps"],
        "fps_options": raw["fps_options"],
        "max_duration_sec": raw["max_duration_sec"],
        "margins": m,
        "safe_zone": {
            "x": m["left"],
            "y": m["top"],
            "width": safe_w,
            "height": safe_h,
            "x_max": w - m["right"],
            "y_max": h - m["bottom"],
        },
        "delivery": {
            "container": "mp4",
            "video_codec": "h264",
            "pix_fmt": "yuv420p",
            "color_space": "bt709",
            "audio_codec": "aac",
            "audio_sample_rate_hz": 48000,
            "loudness_target_lufs": -16.0,
            "loudness_tolerance_lu": 2.0,
            "true_peak_target_dbfs": -4.0,
            "true_peak_hard_max_dbfs": -1.0,
        },
    }


def _build_safezone_svg(spec: Dict[str, Any]) -> str:
    w, h = spec["width"], spec["height"]
    sz = spec["safe_zone"]
    m = spec["margins"]
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f'  <!-- Danger Zones (UI Overlays) -->\n'
        f'  <rect x="0" y="0" width="{w}" height="{m["top"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <rect x="0" y="{sz["y_max"]}" width="{w}" height="{m["bottom"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <rect x="0" y="{m["top"]}" width="{m["left"]}" height="{sz["height"]}" fill="rgba(255,45,85,0.22)" />\n'
        f'  <rect x="{sz["x_max"]}" y="{m["top"]}" width="{m["right"]}" height="{sz["height"]}" fill="rgba(255,45,85,0.28)" />\n'
        f'  <!-- Safe Content Box -->\n'
        f'  <rect x="{sz["x"]}" y="{sz["y"]}" width="{sz["width"]}" height="{sz["height"]}" '
        f'fill="none" stroke="#00E676" stroke-width="4" stroke-dasharray="16 10" />\n'
        f'  <text x="{sz["x"] + 20}" y="{sz["y"] + 44}" fill="#00E676" font-family="monospace" font-size="28" font-weight="bold">'
        f'SAFE ZONE ({spec["platform"]}): {sz["width"]}x{sz["height"]} @ ({sz["x"]},{sz["y"]})</text>\n'
        f'</svg>\n'
    )


def cmd_specs(args: argparse.Namespace) -> int:
    if args.platform == "all":
        payload: Dict[str, Any] = {"platforms": {k: _enrich_spec(k) for k in PLATFORM_SPECS}}
    else:
        payload = _enrich_spec(args.platform)

    out_path = _write_json(Path(args.output), payload)
    msgs = [f"Success! Specs written to: {out_path}"]
    if args.svg_guide:
        if args.platform == "all":
            print("Error: --svg-guide requires a single --platform (not 'all').", file=sys.stderr)
            return 1
        svg_path = Path(args.svg_guide)
        svg_path.parent.mkdir(parents=True, exist_ok=True)
        svg_path.write_text(_build_safezone_svg(payload), encoding="utf-8")
        msgs.append(f"Safe-zone SVG written to: {svg_path}")

    print(" | ".join(msgs))
    return 0


def compute_beat_grid(bpm: float, duration: float, fps: int, beats_per_scene: int) -> Dict[str, Any]:
    beat_sec = 60.0 / bpm
    total_frames = int(round(duration * fps))
    total_beats = max(1, int(math.floor(duration / beat_sec + 1e-9)))

    beats: List[Dict[str, Any]] = []
    for idx in range(total_beats + 1):
        t = round(idx * beat_sec, 4)
        if t > duration + 1e-6:
            break
        beats.append({
            "beat_index": idx,
            "bar": (idx // 4) + 1,
            "beat_in_bar": (idx % 4) + 1,
            "time_sec": t,
            "frame": int(round(t * fps)),
        })

    scene_slots: List[Dict[str, Any]] = []
    scene_dur = beat_sec * beats_per_scene
    scene_idx = 1
    cursor = 0.0
    while cursor < duration - 1e-6:
        end_t = min(duration, round(cursor + scene_dur, 4))
        start_f = int(round(cursor * fps))
        end_f = int(round(end_t * fps))
        scene_slots.append({
            "scene_index": scene_idx,
            "start_sec": round(cursor, 4),
            "end_sec": end_t,
            "duration_sec": round(end_t - cursor, 4),
            "start_frame": start_f,
            "end_frame": end_f,
            "frame_count": max(1, end_f - start_f),
            "beats": round((end_t - cursor) / beat_sec, 2),
        })
        cursor = end_t
        scene_idx += 1

    return {
        "bpm": bpm,
        "fps": fps,
        "duration_sec": duration,
        "total_frames": total_frames,
        "beat_interval_sec": round(beat_sec, 4),
        "frames_per_beat": round(beat_sec * fps, 2),
        "beats_per_scene": beats_per_scene,
        "total_beats": len(beats),
        "beats": beats,
        "scene_slots": scene_slots,
    }


def cmd_beat_grid(args: argparse.Namespace) -> int:
    if args.bpm <= 0 or args.duration <= 0 or args.fps <= 0 or args.beats_per_scene < 1:
        print("Error: --bpm, --duration, --fps must be > 0 and --beats-per-scene >= 1.", file=sys.stderr)
        return 1
    grid = compute_beat_grid(args.bpm, args.duration, args.fps, args.beats_per_scene)
    out_path = _write_json(Path(args.output), grid)
    print(f"Success! Beat grid ({len(grid['scene_slots'])} scene slots @ {args.bpm} BPM) written to: {out_path}")
    return 0


def _load_brand_kit(path_str: Optional[str]) -> Optional[Dict[str, Any]]:
    if not path_str:
        return None
    p = Path(path_str)
    if not p.is_file():
        raise FileNotFoundError(f"Brand kit JSON not found: {p}")
    return json.loads(p.read_text(encoding="utf-8"))


def cmd_brief_init(args: argparse.Namespace) -> int:
    if args.duration <= 0:
        print("Error: --duration must be > 0.", file=sys.stderr)
        return 1

    try:
        brand_kit = _load_brand_kit(getattr(args, "brand_kit", None))
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    spec = _enrich_spec(args.platform)
    audience_key = getattr(args, "audience", None)
    preset_bpm = None
    if brand_kit and audience_key:
        preset = (brand_kit.get("audience_presets") or {}).get(audience_key) or {}
        preset_bpm = preset.get("bpm")

    bpm = args.bpm if args.bpm else (float(preset_bpm) if preset_bpm else (128.0 if args.format in ("reel", "launch") else 110.0))
    fps = spec["recommended_fps"]
    beats_per_scene = 4 if args.duration <= 20 else 8
    grid = compute_beat_grid(bpm, args.duration, fps, beats_per_scene)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    rtl_guardrails = []
    if args.locale in ("ar", "bilingual"):
        rtl_guardrails = [
            "Embed Arabic font (Cairo / IBM Plex Sans Arabic / Readex Pro) — never rely on system fallback.",
            "NEVER split Arabic strings character-by-character (preserves connected ligatures); use word-stagger or RTL clip-path wipes.",
            "Wrap embedded Latin brands, URLs, numbers, and %/currency tokens in <bdi dir='ltr'>...</bdi>.",
            "Set dir='rtl', letterSpacing: 0, lineHeight >= 1.25, and Right-to-Left motion sweeps.",
        ]

    brief: Dict[str, Any] = {
        "project_title": args.title,
        "format": args.format,
        "platform": args.platform,
        "locale": args.locale,
        "text_direction": "rtl" if args.locale == "ar" else ("mixed-rtl-ltr" if args.locale == "bilingual" else "ltr"),
        "primary_kpi": "3-Second Thumbstop Rate | ThruPlay | CTR | CPA (pick ONE before scripting)",
        "awareness_level": "unaware | problem-aware | solution-aware | product-aware | most-aware (pick ONE)",
        "structure": "PAS | AIDA | UGC | Before-After-Bridge | Product-Launch | Comparison",
        "canvas": {
            "aspect": spec["aspect"],
            "width": spec["width"],
            "height": spec["height"],
            "fps": fps,
            "duration_sec": args.duration,
            "safe_zone": spec["safe_zone"],
        },
        "hook_window_sec": {"visual_hook": [0.0, 1.5], "promise_or_interrupt": [1.5, 3.0]},
        "audio_mastering": {
            "authority": "sound-effects",
            "bpm": bpm,
            "target_lufs": -16.0,
            "true_peak_target_dbfs": -4.0,
            "vo_music_ducking_db": "-8 to -12 dB",
        },
        "rtl_guardrails": rtl_guardrails,
        "claim_policy": "Never invent customer counts, ratings, testimonials, revenue, or discounts not supplied by the Owner.",
        "qa_gate": [
            "Run `python scripts/video_director.py contact-sheet` and inspect safe-zone margins.",
            "Run `python scripts/video_director.py qa-check` on the final exported MP4.",
        ],
    }

    if brand_kit:
        brief["brand_kit"] = {
            "system_name": brand_kit.get("system_name"),
            "brand_name_en": brand_kit.get("brand_name_en"),
            "brand_name_ar": brand_kit.get("brand_name_ar"),
            "website_url": brand_kit.get("website_url"),
            "palette": brand_kit.get("palette"),
            "fonts": brand_kit.get("fonts"),
            "logos": brand_kit.get("logos"),
            "pronunciation_map_path": brand_kit.get("pronunciation_map_path"),
            "audience_preset": audience_key,
        }

    scenes = []
    slot_count = len(grid["scene_slots"])
    for i, slot in enumerate(grid["scene_slots"]):
        if i == 0:
            role = "hook"
        elif i == slot_count - 1:
            role = "cta_endcard"
        else:
            role = MID_ROLES[(i - 1) % len(MID_ROLES)]
        shot_recipe, camera_move = ROLE_RECIPES[role]
        scenes.append({
            "scene_id": f"S{i + 1:02d}",
            "role": role,
            "shot_recipe": shot_recipe,
            "start_sec": slot["start_sec"],
            "end_sec": slot["end_sec"],
            "start_frame": slot["start_frame"],
            "end_frame": slot["end_frame"],
            "visual_direction": "TODO: Describe 5-layer scene & focal object",
            "camera_move": camera_move,
            "on_screen_copy": "TODO: <= 7 words inside safe zone",
            "voiceover_line": "",
            "sfx_cues": [
                {
                    "t_sec": max(0.0, round(slot["start_sec"] - (2 / fps), 4)) if i > 0 else 0.0,
                    "category": "impact" if i == 0 else "whoosh",
                    "desc": "Opening hook hit" if i == 0 else f"Transition into S{i + 1:02d}",
                }
            ],
            "transition_out": "End hold >= 2.0s" if role == "cta_endcard" else "Object-carried wipe / flood",
        })

    beat_sheet = {
        "project_title": args.title,
        "format": args.format,
        "platform": args.platform,
        "locale": args.locale,
        "aspect": spec["aspect"],
        "width": spec["width"],
        "height": spec["height"],
        "fps": fps,
        "bpm": bpm,
        "duration_sec": args.duration,
        "safe_zone": spec["safe_zone"],
        "scenes": scenes,
    }

    brief_path = _write_json(out_dir / "creative_brief.json", brief)
    beat_path = _write_json(out_dir / "beat_sheet.json", beat_sheet)
    print(f"Success! Brief & beat sheet written to: {brief_path} and {beat_path}")
    return 0
