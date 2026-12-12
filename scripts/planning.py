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
from typing import Any, Dict, List, Optional, Tuple

from style_packs import load_style_pack


PLATFORM_SPECS: Dict[str, Dict[str, Any]] = {
    "reels": {
        "name": "Instagram Reels", "aspect": "9:16", "width": 1080, "height": 1920,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 90,
        "margins": {"top": 220, "bottom": 420, "left": 60, "right": 150},
    },
    "tiktok": {
        "name": "TikTok", "aspect": "9:16", "width": 1080, "height": 1920,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 460, "left": 60, "right": 160},
    },
    "shorts": {
        "name": "YouTube Shorts", "aspect": "9:16", "width": 1080, "height": 1920,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 180,
        "margins": {"top": 200, "bottom": 380, "left": 60, "right": 160},
    },
    "universal-9x16": {
        "name": "Universal 9:16 (Reels + TikTok + Shorts)", "aspect": "9:16", "width": 1080, "height": 1920,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 90,
        "margins": {"top": 250, "bottom": 480, "left": 60, "right": 160},
    },
    "meta-feed": {
        "name": "Meta Feed Vertical (4:5)", "aspect": "4:5", "width": 1080, "height": 1350,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 120,
        "margins": {"top": 90, "bottom": 110, "left": 72, "right": 72},
    },
    "square": {
        "name": "Square Carousel / LinkedIn (1:1)", "aspect": "1:1", "width": 1080, "height": 1080,
        "recommended_fps": 30, "fps_options": [30, 60], "max_duration_sec": 120,
        "margins": {"top": 80, "bottom": 100, "left": 80, "right": 80},
    },
    "youtube": {
        "name": "YouTube / Web Hero (16:9)", "aspect": "16:9", "width": 1920, "height": 1080,
        "recommended_fps": 30, "fps_options": [24, 30, 60], "max_duration_sec": 600,
        "margins": {"top": 72, "bottom": 120, "left": 96, "right": 96},
    },
}

VALID_FORMATS = ("commercial", "reel", "launch", "talking-head", "ab-batch", "explainer", "brand-film", "motion-only")
VALID_AUDIO_MODES = ("vo-sfx", "sfx-only", "silent")

ROLE_RECIPES: Dict[str, Tuple[str, str]] = {
    "hook": ("HOOK-SLAM", "Fast push-in 1.06 -> 1.00 + focal reveal"),
    "problem": ("HOOK-KINETIC-TRIPLET", "Contrast background switch + horizontal glide"),
    "solve": ("UI-25D-FLOAT", "2.5D tilted perspective glide (rotateY -8deg)"),
    "demo": ("UI-CURSOR-CLICK", "Arc cursor glide + click dip + crisp state confirmation"),
    "proof": ("PROOF-COUNTER-BAR", "Staggered vertical bar rise + subtle crane up"),
    "comparison": ("HOOK-SPLIT-RACE", "Divider sweep + parallel live race pan"),
    "agitate": ("PROOF-BEFORE-AFTER", "Locked tripod + highlight tension sweep"),
    "chapter": ("STORY-CHAPTER-CARD", "Calm editorial glide 1.02 -> 1.00 along unifying motif"),
    "impact": ("STORY-MOTIF-MORPH", "Continuous lateral carry along shared visual thread"),
    "cta_endcard": ("CTA-BRAND-LOCKUP", "Editorial settle + clean breathing lockup"),
}

FORMAT_MID_ROLES: Dict[str, Tuple[str, ...]] = {
    "brand-film": ("chapter", "solve", "impact", "proof"),
    "explainer": ("problem", "solve", "demo", "proof"),
    "motion-only": ("problem", "demo", "solve", "proof", "comparison"),
}
DEFAULT_MID_ROLES = ("problem", "solve", "demo", "proof", "comparison", "agitate")
SHORT_FORM_PLATFORMS = {"reels", "tiktok", "shorts", "universal-9x16"}


def _write_json(path: Path, data: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def _enrich_spec(key: str) -> Dict[str, Any]:
    raw = PLATFORM_SPECS[key]
    m, w, h = raw["margins"], raw["width"], raw["height"]
    safe_w, safe_h = w - m["left"] - m["right"], h - m["top"] - m["bottom"]
    return {
        "platform": key, "name": raw["name"], "aspect": raw["aspect"], "width": w, "height": h,
        "recommended_fps": raw["recommended_fps"], "fps_options": raw["fps_options"],
        "max_duration_sec": raw["max_duration_sec"], "margins": m,
        "safe_zone": {"x": m["left"], "y": m["top"], "width": safe_w, "height": safe_h, "x_max": w - m["right"], "y_max": h - m["bottom"]},
        "delivery": {
            "container": "mp4", "video_codec": "h264", "pix_fmt": "yuv420p", "color_space": "bt709",
            "audio_codec": "aac", "audio_sample_rate_hz": 48000,
            "loudness_target_lufs": -16.0, "loudness_tolerance_lu": 2.0,
            "true_peak_target_dbfs": -4.0, "true_peak_hard_max_dbfs": -1.0,
        },
    }


def _build_safezone_svg(spec: Dict[str, Any]) -> str:
    w, h, sz, m = spec["width"], spec["height"], spec["safe_zone"], spec["margins"]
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
    payload: Dict[str, Any] = {"platforms": {k: _enrich_spec(k) for k in PLATFORM_SPECS}} if args.platform == "all" else _enrich_spec(args.platform)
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
    beats = [
        {"beat_index": idx, "bar": (idx // 4) + 1, "beat_in_bar": (idx % 4) + 1, "time_sec": round(idx * beat_sec, 4), "frame": int(round(idx * beat_sec * fps))}
        for idx in range(total_beats + 1)
        if round(idx * beat_sec, 4) <= duration + 1e-6
    ]
    scene_slots: List[Dict[str, Any]] = []
    scene_dur, scene_idx, cursor = beat_sec * beats_per_scene, 1, 0.0
    while cursor < duration - 1e-6:
        end_t = min(duration, round(cursor + scene_dur, 4))
        start_f, end_f = int(round(cursor * fps)), int(round(end_t * fps))
        scene_slots.append({
            "scene_index": scene_idx, "start_sec": round(cursor, 4), "end_sec": end_t,
            "duration_sec": round(end_t - cursor, 4), "start_frame": start_f, "end_frame": end_f,
            "frame_count": max(1, end_f - start_f), "beats": round((end_t - cursor) / beat_sec, 2),
        })
        cursor = end_t
        scene_idx += 1
    return {
        "bpm": bpm, "fps": fps, "duration_sec": duration, "total_frames": total_frames,
        "beat_interval_sec": round(beat_sec, 4), "frames_per_beat": round(beat_sec * fps, 2),
        "beats_per_scene": beats_per_scene, "total_beats": len(beats), "beats": beats, "scene_slots": scene_slots,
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


def _choose_beats_per_scene(fmt: str, platform: str, duration: float, bpm: float) -> int:
    beat_sec = 60.0 / max(bpm, 1.0)
    if platform in SHORT_FORM_PLATFORMS and fmt in ("reel", "launch", "ab-batch", "commercial") and duration <= 35:
        return min(4, max(2, int(math.floor(3.4 / beat_sec))))
    if fmt in ("brand-film", "explainer", "motion-only") or duration >= 45:
        target_sec = 5.0 if fmt in ("brand-film", "explainer") else 4.5
        return max(4, min(10, int(round(target_sec / beat_sec))))
    return 4 if duration <= 20 else 6


def _ensure_cta_hold(
    scene_slots: List[Dict[str, Any]], fps: int, min_cta_sec: float = 1.8, target_cta_sec: float = 2.0, max_slot_sec: float = 3.5
) -> List[Dict[str, Any]]:
    if len(scene_slots) < 2 or scene_slots[-1]["duration_sec"] >= min_cta_sec:
        return scene_slots
    slots = [dict(s) for s in scene_slots]
    prev, tail = slots[-2], slots[-1]
    combined = round(tail["end_sec"] - prev["start_sec"], 4)
    if combined <= max_slot_sec:
        prev["end_sec"], prev["end_frame"] = tail["end_sec"], tail["end_frame"]
        prev["duration_sec"], prev["frame_count"] = combined, max(1, prev["end_frame"] - prev["start_frame"])
        slots.pop()
    else:
        split_t = round(tail["end_sec"] - target_cta_sec, 4)
        split_f = int(round(split_t * fps))
        if prev["start_frame"] < split_f < tail["end_frame"]:
            prev["end_sec"], prev["end_frame"] = split_t, split_f
            prev["duration_sec"], prev["frame_count"] = round(split_t - prev["start_sec"], 4), split_f - prev["start_frame"]
            tail["start_sec"], tail["start_frame"] = split_t, split_f
            tail["duration_sec"], tail["frame_count"] = round(tail["end_sec"] - split_t, 4), tail["end_frame"] - split_f
    return slots


def cmd_brief_init(args: argparse.Namespace) -> int:
    if args.duration <= 0:
        print("Error: --duration must be > 0.", file=sys.stderr)
        return 1
    try:
        brand_kit = _load_brand_kit(getattr(args, "brand_kit", None))
        style_id = getattr(args, "style", None)
        style_pack = load_style_pack(style_id) if style_id else None
    except (FileNotFoundError, ValueError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    spec = _enrich_spec(args.platform)
    audience_key = getattr(args, "audience", None)
    audience_preset = ((brand_kit.get("audience_presets") or {}).get(audience_key) or {}) if (brand_kit and audience_key) else {}

    default_bpm = 128.0 if args.format in ("reel", "launch") else (104.0 if args.format == "brand-film" else 112.0)
    bpm = float(args.bpm or audience_preset.get("bpm") or (style_pack.get("recommended_bpm") if style_pack else None) or default_bpm)
    fps = int(getattr(args, "fps", None) or (style_pack.get("recommended_fps") if style_pack else None) or spec["recommended_fps"])
    audio_mode = getattr(args, "audio_mode", None) or ("sfx-only" if args.format == "motion-only" else "vo-sfx")

    beats_per_scene = _choose_beats_per_scene(args.format, args.platform, args.duration, bpm)
    grid = compute_beat_grid(bpm, args.duration, fps, beats_per_scene)
    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    rtl_guardrails = [
        "Embed Arabic font (Cairo / IBM Plex Sans Arabic / Readex Pro) — never rely on system fallback.",
        "NEVER split Arabic strings character-by-character; use word-stagger or RTL clip-path wipes.",
        "Wrap embedded Latin brands, URLs, numbers, and %/currency tokens in <bdi dir='ltr'>...</bdi>.",
        "Set dir='rtl', letterSpacing: 0, lineHeight >= 1.25, and Right-to-Left motion sweeps.",
    ] if args.locale in ("ar", "bilingual") else []

    default_structure = {
        "brand-film": "5-Chapter Narrative Arc (Origin -> Foundation -> Ecosystem -> Customer Impact -> Horizon)",
        "explainer": "Context -> Spatial Map -> 3-Step Live UI Walkthrough -> Payoff -> CTA",
        "motion-only": "Visual Hook -> Friction Graphic -> 3 Cause-and-Effect Visual Modules -> System Pull-Out -> CTA",
    }.get(args.format, "60s Commercial Arc | PAS | AIDA | Before-After-Bridge | Us-vs-Them (pick ONE)")

    brief: Dict[str, Any] = {
        "project_title": args.title, "format": args.format, "audio_mode": audio_mode,
        "platform": args.platform, "locale": args.locale,
        "text_direction": "rtl" if args.locale == "ar" else ("mixed-rtl-ltr" if args.locale == "bilingual" else "ltr"),
        "primary_kpi": "3-Second Thumbstop Rate | ThruPlay | CTR | CPA | Understanding | Brand Trust (pick ONE)",
        "awareness_level": "unaware | problem-aware | solution-aware | product-aware | most-aware (pick ONE)",
        "structure": audience_preset.get("framework") or default_structure,
        "tone": audience_preset.get("tone") or "Deliberate, clear, restrained motion aligned to brand authority",
        "creative_concept": "TODO: 1-sentence core idea & contrast tension",
        "visual_motif": "TODO: 1 recurring graphic anchor connecting every scene",
        "canvas": {"aspect": spec["aspect"], "width": spec["width"], "height": spec["height"], "fps": fps, "duration_sec": args.duration, "safe_zone": spec["safe_zone"]},
        "hook_window_sec": {"visual_hook": [0.0, 1.5], "promise_or_interrupt": [1.5, 3.0 if args.duration <= 30 else 5.0]},
        "audio_mastering": {
            "authority": "sound-effects (non-musical kit) + vocal-master", "audio_mode": audio_mode,
            "music_policy": "STRICTLY_FORBIDDEN (Zero music, zero instruments, zero melodies; VO + non-musical SFX + silence only)",
            "cadence_bpm": bpm, "target_lufs": -16.0, "true_peak_target_dbfs": -4.0,
        },
        "rtl_guardrails": rtl_guardrails,
        "claim_policy": "Never invent customer counts, ratings, testimonials, revenue, or discounts not supplied by the Owner.",
        "qa_gate": [
            "Run `python scripts/video_director.py storyboard-lint` before coding scenes.",
            "Run `python scripts/video_director.py contact-sheet` and visually inspect safe-zone margins.",
            "Run `python scripts/video_director.py qa-check` on the final exported MP4.",
        ],
    }

    if brand_kit:
        brief["brand_kit"] = {
            k: brand_kit.get(k)
            for k in ("system_name", "brand_name_en", "brand_name_ar", "website_url", "palette", "fonts", "logos", "pronunciation_map_path", "verified_facts_only")
        }
        brief["brand_kit"]["audience_preset"] = audience_key

    if style_pack:
        brief["style_pack"] = {
            k: style_pack[k]
            for k in ("style_id", "display_name", "archetype", "engine_fit", "recommended_engines", "playbook_path", "palette", "fonts", "motion", "sfx_palette")
        }

    min_cta, target_cta = (3.0, 3.5) if args.duration >= 45 else (1.8, 2.0)
    max_slot = 6.5 if (args.format in ("brand-film", "explainer", "motion-only") or args.duration >= 45) else 3.5
    scene_slots = _ensure_cta_hold(grid["scene_slots"], fps, min_cta_sec=min_cta, target_cta_sec=target_cta, max_slot_sec=max_slot)
    mid_roles = FORMAT_MID_ROLES.get(args.format, DEFAULT_MID_ROLES)
    role_recipes_map = (style_pack.get("role_recipes") or {}) if style_pack else {}

    scenes, prev_recipe = [], None
    for i, slot in enumerate(scene_slots):
        role = "hook" if i == 0 else ("cta_endcard" if i == len(scene_slots) - 1 else mid_roles[(i - 1) % len(mid_roles)])
        default_recipe, default_cam = ROLE_RECIPES[role]
        cfg = role_recipes_map.get(role) or {}
        shot_recipe = cfg.get("shot_recipe", default_recipe)
        if shot_recipe == prev_recipe:
            shot_recipe = default_recipe if default_recipe != prev_recipe else "UI-STATE-FEEDBACK"
        prev_recipe = shot_recipe
        visual_dir = f"TODO ({style_pack['style_id']}): {cfg['visual_hint']}" if (style_pack and cfg.get("visual_hint")) else "TODO: Describe composition, focal anchor, negative space & motion hierarchy"
        trans_out = f"End hold >= {target_cta:.1f}s" if role == "cta_endcard" else cfg.get("transition_out", "Object-carried wipe / motif carry")
        scenes.append({
            "scene_id": f"S{i + 1:02d}", "role": role,
            "purpose": f"TODO: Why S{i + 1:02d} ({role}) exists in the story arc",
            "viewer_takeaway": "TODO: Single idea the viewer grasps from this beat",
            "focal_anchor": "center-safe", "shot_recipe": shot_recipe,
            "start_sec": slot["start_sec"], "end_sec": slot["end_sec"],
            "start_frame": slot["start_frame"], "end_frame": slot["end_frame"],
            "visual_direction": visual_dir, "camera_move": cfg.get("camera_move", default_cam),
            "on_screen_copy": "TODO: <= 7 words inside safe zone", "voiceover_line": "",
            "sfx_cues": [{
                "t_sec": max(0.0, round(slot["start_sec"] - (2 / fps), 4)) if i > 0 else 0.0,
                "category": "impact" if i == 0 else "whoosh",
                "desc": "Opening hook hit" if i == 0 else f"Transition into S{i + 1:02d}",
            }],
            "transition_out": trans_out,
        })

    beat_sheet: Dict[str, Any] = {
        "project_title": args.title, "format": args.format, "audio_mode": audio_mode,
        "platform": args.platform, "locale": args.locale, "aspect": spec["aspect"],
        "width": spec["width"], "height": spec["height"], "fps": fps, "bpm": bpm,
        "duration_sec": args.duration, "creative_concept": brief["creative_concept"],
        "visual_motif": brief["visual_motif"], "safe_zone": spec["safe_zone"], "scenes": scenes,
    }
    if style_pack:
        beat_sheet["style_grammar"] = style_pack["style_id"]

    brief_path = _write_json(out_dir / "creative_brief.json", brief)
    beat_path = _write_json(out_dir / "beat_sheet.json", beat_sheet)
    print(f"Success! Brief & beat sheet written to: {brief_path} and {beat_path}")
    return 0
