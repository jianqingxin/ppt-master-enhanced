#!/usr/bin/env python3
"""
PPT Signature Mechanisms — Optional Add-On Kit CLI

Manages the 8 curated native SVG + PowerPoint Morph signature mechanisms under
the strict One-Mechanism-Per-Deck invariant ("骨异而神一").

Usage:
    python3 mechanism_kit.py list [--json]
    python3 mechanism_kit.py recommend --scene culture [--json]
    python3 mechanism_kit.py scaffold orbital-toc --palette-bg "#F6F4EF" --palette-accent "#4F7B82" [--json]
    python3 mechanism_kit.py validate-selection orbital-toc
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

MECHANISMS: dict[str, dict[str, Any]] = {
    "cutout-hero": {
        "id": "cutout-hero",
        "name_zh": "镂空遮罩开场封面",
        "name_en": "Cutout Hero Cover",
        "target_pages": "P01 Cover (optional paired closing bookend)",
        "morph_required": False,
        "morph_keys": ["!!cutout_mask", "!!cutout_photo", "!!cutout_title"],
        "best_scenes": ["culture", "pitch", "general"],
        "avoid_scenes": ["invest", "academic"],
        "summary": "Full-bleed hero image revealed through a single bold matte geometric/typographic cutout window.",
        "anti_pattern": "No neon outer glows, no cheap bevels, no multiple competing cutout windows on one cover.",
    },
    "orbital-toc": {
        "id": "orbital-toc",
        "name_zh": "旋转轨道 / 弧形转盘目录",
        "name_en": "Orbital Wheel TOC",
        "target_pages": "P02 TOC + chapter divider slides",
        "morph_required": True,
        "morph_keys": ["!!orbital_ring", "!!orbital_pointer", "!!orbital_node_1..5"],
        "best_scenes": ["general", "culture", "pitch", "report"],
        "avoid_scenes": [],
        "summary": "Edge-cropped concentric arc with 3-5 nodes; active section rotates and highlights smoothly via Morph.",
        "anti_pattern": "Never cram 8+ spokes into a central pie; never add sci-fi HUD rings onto warm editorial decks.",
    },
    "spotlight-focus": {
        "id": "spotlight-focus",
        "name_zh": "聚光灯焦点切换",
        "name_en": "Spotlight Focus Gallery",
        "target_pages": "1 overview slide + 3-4 sequential highlight slides",
        "morph_required": True,
        "morph_keys": ["!!spotlight_beam", "!!spotlight_item_1..4", "!!spotlight_caption"],
        "best_scenes": ["pitch", "k12", "general"],
        "avoid_scenes": ["government", "academic"],
        "summary": "Translucent scrim dims peers while a soft Morph beam glides to highlight each pillar in turn.",
        "anti_pattern": "Keep overview text legible; never jump spotlight erratically across unrelated grid corners.",
    },
    "drawer-tabs": {
        "id": "drawer-tabs",
        "name_zh": "侧边抽拉分栏卡",
        "name_en": "Pull-Out Side Drawer Tabs",
        "target_pages": "3-4 sequential pillar expansion slides",
        "morph_required": True,
        "morph_keys": ["!!drawer_panel_1..4", "!!drawer_num_1..4", "!!drawer_title_1..4"],
        "best_scenes": ["report", "invest", "k12", "general"],
        "avoid_scenes": ["culture"],
        "summary": "72% open main stage paired with sleek vertical index strips that slide open smoothly via Morph.",
        "anti_pattern": "No heavy drop shadows, no rounded left-accent-bar cards, no cluttered badges on collapsed strips.",
    },
    "morph-timeline": {
        "id": "morph-timeline",
        "name_zh": "镜头平移时间轴",
        "name_en": "Panning Morph Timeline",
        "target_pages": "2-4 sequential chronological slides",
        "morph_required": True,
        "morph_keys": ["!!timeline_axis", "!!timeline_node_1..6", "!!timeline_marker"],
        "best_scenes": ["culture", "report", "academic", "invest", "government", "general"],
        "avoid_scenes": [],
        "summary": "Continuous horizontal axis with off-canvas staged nodes that dolly-pan smoothly across slides via Morph.",
        "anti_pattern": "Never squeeze 10 milestones into a cramped zigzag snake on a single slide.",
    },
    "zoom-carousel": {
        "id": "zoom-carousel",
        "name_zh": "焦点放大多图画廊",
        "name_en": "Focal Zoom Photo Carousel",
        "target_pages": "3-5 visual showcase slides",
        "morph_required": True,
        "morph_keys": ["!!carousel_photo_1..6", "!!carousel_caption", "!!carousel_counter"],
        "best_scenes": ["culture", "pitch"],
        "avoid_scenes": ["report", "academic", "invest", "government"],
        "summary": "Hero image centered at full clarity while adjacent frames peek at reduced scale/opacity and zoom in via Morph.",
        "anti_pattern": "Never overlay un-scrimmed text on photos; keep sequence <= 6 images.",
    },
    "iris-transition": {
        "id": "iris-transition",
        "name_zh": "圆圈 / 几何虹膜过渡",
        "name_en": "Circle Iris Divider",
        "target_pages": "Section divider slides between chapters",
        "morph_required": True,
        "morph_keys": ["!!iris_disc", "!!iris_chapter_num", "!!iris_chapter_title"],
        "best_scenes": ["general", "report", "academic", "k12"],
        "avoid_scenes": [],
        "summary": "Restrained accent-tinted circle blooms from a subtle numeral anchor into a clean chapter divider via Morph.",
        "anti_pattern": "Never flip canvas polarity or introduce off-palette saturated colors.",
    },
    "shutter-finale": {
        "id": "shutter-finale",
        "name_zh": "上下闭合 / 阶梯收尾",
        "name_en": "Shutter & Kinetic Finale",
        "target_pages": "Final 1-2 closing slides",
        "morph_required": False,
        "morph_keys": ["!!shutter_top", "!!shutter_bottom", "!!finale_thesis", "!!finale_meta"],
        "best_scenes": ["pitch", "culture", "government", "general"],
        "avoid_scenes": ["invest"],
        "summary": "Clean horizontal framing bands glide inward (or 3 minimalist ascending phrases step upward) to close with conviction.",
        "anti_pattern": "No generic clip-art THANK YOU wordart or noisy celebratory clutter.",
    },
}

SCENE_ALIASES: dict[str, str] = {
    "general": "general",
    "通用": "general",
    "report": "report",
    "work": "report",
    "工作汇报": "report",
    "academic": "academic",
    "学术": "academic",
    "答辩": "academic",
    "k12": "k12",
    "courseware": "k12",
    "课件": "k12",
    "invest": "invest",
    "investment": "invest",
    "投资": "invest",
    "government": "government",
    "gov": "government",
    "政务": "government",
    "culture": "culture",
    "brand": "culture",
    "heritage": "culture",
    "文化": "culture",
    "非遗": "culture",
    "品牌": "culture",
    "pitch": "pitch",
    "commercial": "pitch",
    "launch": "pitch",
    "商业": "pitch",
    "发布会": "pitch",
}


def normalize_scene(scene: str) -> str:
    key = scene.strip().lower()
    if key in SCENE_ALIASES:
        return SCENE_ALIASES[key]
    for alias, canonical in SCENE_ALIASES.items():
        if alias in key:
            return canonical
    return "general"


def list_mechanisms() -> list[dict[str, Any]]:
    return list(MECHANISMS.values())


def recommend_for_scene(scene: str) -> dict[str, Any]:
    canonical = normalize_scene(scene)
    recommended = [
        m for m in MECHANISMS.values() if canonical in m["best_scenes"]
    ]
    avoid = [
        m["id"] for m in MECHANISMS.values() if canonical in m["avoid_scenes"]
    ]
    return {
        "schema": "ppt-signature-mechanisms.recommend.v1",
        "input_scene": scene,
        "canonical_scene": canonical,
        "max_allowed_per_deck": 1,
        "recommended": recommended,
        "avoid": avoid,
    }


def validate_selection(selected_ids: list[str]) -> dict[str, Any]:
    cleaned = [item.strip() for item in selected_ids if item.strip()]
    unknown = [item for item in cleaned if item not in MECHANISMS]
    unique_valid = list(dict.fromkeys(item for item in cleaned if item in MECHANISMS))

    if unknown:
        return {
            "schema": "ppt-signature-mechanisms.validate.v1",
            "valid": False,
            "reason": f"Unknown mechanism ID(s): {', '.join(unknown)}",
            "selected": cleaned,
            "max_allowed_per_deck": 1,
        }
    if len(unique_valid) > 1:
        return {
            "schema": "ppt-signature-mechanisms.validate.v1",
            "valid": False,
            "reason": (
                "One-Mechanism Rule violated: strictly <= 1 signature mechanism is allowed per deck "
                f"(received {len(unique_valid)}: {', '.join(unique_valid)}). "
                "Mixing multiple template tricks breaks visual unity."
            ),
            "selected": unique_valid,
            "max_allowed_per_deck": 1,
        }
    return {
        "schema": "ppt-signature-mechanisms.validate.v1",
        "valid": True,
        "reason": "ok",
        "selected": unique_valid,
        "max_allowed_per_deck": 1,
    }


def build_scaffold(
    mechanism_id: str,
    *,
    palette_bg: str = "#F6F4EF",
    palette_accent: str = "#4F7B82",
) -> dict[str, Any]:
    if mechanism_id not in MECHANISMS:
        raise ValueError(
            f"Unknown mechanism '{mechanism_id}'. Valid IDs: {', '.join(MECHANISMS)}"
        )
    mech = MECHANISMS[mechanism_id]
    markdown_block = "\n".join([
        f"### Locked Signature Mechanism: `{mech['id']}` ({mech['name_zh']})",
        f"- **Max Mechanisms Per Deck**: 1 (strictly no medley mixing)",
        f"- **Target Pages**: {mech['target_pages']}",
        f"- **PowerPoint Transition**: `{'morph' if mech['morph_required'] else 'fade or morph'}`",
        f"- **Morph Naming Keys**: {', '.join(f'`{k}`' for k in mech['morph_keys'])}",
        f"- **Locked Palette Translation**: canvas `{palette_bg}`, primary accent `{palette_accent}` (never flip polarity across body slides)",
        f"- **Geometry Summary**: {mech['summary']}",
        f"- **Anti-pattern**: {mech['anti_pattern']}",
    ])
    return {
        "schema": "ppt-signature-mechanisms.scaffold.v1",
        "mechanism": mech,
        "palette_bg": palette_bg,
        "palette_accent": palette_accent,
        "brief_markdown": markdown_block,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Optional PPT Signature Mechanisms kit (strictly <= 1 mechanism per deck)."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_list = subparsers.add_parser("list", help="List all 8 curated signature mechanisms.")
    p_list.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_rec = subparsers.add_parser("recommend", help="Recommend matching mechanisms for a scene.")
    p_rec.add_argument("--scene", required=True, help="Scene name (e.g. culture, pitch, report, academic, k12, invest, government, general).")
    p_rec.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_scaf = subparsers.add_parser("scaffold", help="Generate a Mechanism Lock Block for design_spec.md / Refined Prompt Brief.")
    p_scaf.add_argument("mechanism_id", choices=list(MECHANISMS.keys()), help="Mechanism ID.")
    p_scaf.add_argument("--palette-bg", default="#F6F4EF", help="Locked deck body background hex.")
    p_scaf.add_argument("--palette-accent", default="#4F7B82", help="Locked deck primary accent hex.")
    p_scaf.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_val = subparsers.add_parser("validate-selection", help="Validate that <= 1 valid mechanism is selected.")
    p_val.add_argument("ids", nargs="*", help="Selected mechanism IDs.")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    args = build_parser().parse_args(argv)

    if args.command == "list":
        items = list_mechanisms()
        if args.json:
            print(json.dumps({"schema": "ppt-signature-mechanisms.list.v1", "items": items}, ensure_ascii=False, indent=2))
            return 0
        print("=== PPT Signature Mechanisms (Strictly <= 1 Per Deck) ===")
        for m in items:
            morph_tag = "Morph" if m["morph_required"] else "Static/Morph"
            print(f"- {m['id']:<16} | {m['name_zh']} ({morph_tag}) | {m['target_pages']}")
        return 0

    if args.command == "recommend":
        report = recommend_for_scene(args.scene)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        print(f"Scene: {report['canonical_scene']} (pick at most 1 mechanism)")
        for m in report["recommended"]:
            print(f"  + {m['id']:<16} — {m['name_zh']}: {m['summary']}")
        if report["avoid"]:
            print(f"  - Avoid for this scene: {', '.join(report['avoid'])}")
        return 0

    if args.command == "scaffold":
        report = build_scaffold(
            args.mechanism_id,
            palette_bg=args.palette_bg,
            palette_accent=args.palette_accent,
        )
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        print(report["brief_markdown"])
        return 0

    if args.command == "validate-selection":
        report = validate_selection(args.ids)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            status = "OK" if report["valid"] else "REJECTED"
            print(f"[{status}] {report['reason']}")
        return 0 if report["valid"] else 2

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
