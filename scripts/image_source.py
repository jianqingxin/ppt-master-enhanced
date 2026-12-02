#!/usr/bin/env python3
"""
PPT Master Enhanced — Provider-Agnostic Dual-Mode Image Source Manager

Decouples slide imagery from any single vendor (no forced Gemini lock-in) by
supporting two first-class sourcing paths (plus ``none`` for pure-vector or
user-supplied photography):

  Option A (``host-native``):
      Use the active agent host's built-in image generation tool (e.g. Google
      Antigravity's native ``image-generator``) with zero external API keys.

  Option B (``external`` — ``api`` or ``manual``):
      - ``api``: dispatch via ``scripts/image_gen.py`` across any of the 15
        configured API backends (OpenAI, Google Gemini API, Qwen, Zhipu,
        Volcengine Seedream, BFL FLUX, MiniMax, Stability, Ideogram,
        OpenRouter, SiliconFlow, fal, Replicate, etc.).
      - ``manual`` (External Studio Prompt-Pack): render ``image_prompts.md``
        for external studios such as Google Flow (Nano Banana 2.1, 2K/4K +
        reference-image consistency), Midjourney, Jimeng, or local ComfyUI,
        then run ``sync`` after dropping images into ``<project>/images/``.

Usage:
    python3 scripts/image_source.py detect [--json]
    python3 scripts/image_source.py sync <project_or_manifest_path> [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

from console_encoding import configure_utf8_stdio

configure_utf8_stdio()

SUPPORTED_IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp")

# Environment variable hints per backend in scripts/image_gen.py (never exposes values).
BACKEND_KEY_MAP: dict[str, tuple[str, ...]] = {
    "openai": ("OPENAI_API_KEY",),
    "gemini": ("GEMINI_API_KEY",),
    "qwen": ("QWEN_API_KEY", "DASHSCOPE_API_KEY"),
    "zhipu": ("ZHIPU_API_KEY", "BIGMODEL_API_KEY"),
    "volcengine": ("LAS_API_KEY", "VOLCENGINE_API_KEY", "ARK_API_KEY"),
    "tencent": ("TENCENT_API_KEY", "TOKENHUB_API_KEY"),
    "minimax": ("MINIMAX_API_KEY",),
    "stability": ("STABILITY_API_KEY",),
    "bfl": ("BFL_API_KEY",),
    "ideogram": ("IDEOGRAM_API_KEY",),
    "modelscope": ("MODELSCOPE_API_KEY",),
    "siliconflow": ("SILICONFLOW_API_KEY",),
    "fal": ("FAL_KEY", "FAL_API_KEY"),
    "replicate": ("REPLICATE_API_TOKEN",),
    "openrouter": ("OPENROUTER_API_KEY",),
}


def _read_env_keys(env_path: Path | None) -> dict[str, str]:
    """Read key presence from a ``.env`` file without mutating ``os.environ``."""
    found: dict[str, str] = {}
    if env_path is None or not env_path.is_file():
        return found
    try:
        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and val:
                found[key] = val
    except OSError:
        return {}
    return found


def detect_available_sources(env_override: dict[str, str] | None = None) -> dict[str, Any]:
    """Detect configured API backends without ever printing or returning secret values."""
    env_source: dict[str, str] = {}
    if env_override is not None:
        env_source = dict(env_override)
        env_file_path: str | None = None
    else:
        try:
            from config import resolve_env_path

            resolved = resolve_env_path()
        except Exception:
            resolved = None
        env_file_path = str(resolved) if resolved else None
        env_source.update(_read_env_keys(resolved))
        env_source.update({k: v for k, v in os.environ.items() if v})

    configured_backends: list[dict[str, Any]] = []
    for backend, key_names in BACKEND_KEY_MAP.items():
        matched = [k for k in key_names if env_source.get(k, "").strip()]
        if matched:
            configured_backends.append({
                "backend": backend,
                "matched_env_keys": matched,
            })

    explicit_backend = env_source.get("IMAGE_BACKEND", "").strip().lower() or None

    return {
        "schema": "ppt-master.image-source-detect.v1",
        "vendor_lock": False,
        "modes": {
            "option_a_host_native": {
                "path_value": "host-native",
                "summary": "Zero-config host built-in image generator (e.g. Google Antigravity native image-generator).",
                "tiers": ["Pro", "Balanced", "Fast"],
            },
            "option_b_external": {
                "subpaths": {
                    "api": {
                        "path_value": "api",
                        "summary": "Multi-vendor API dispatch via scripts/image_gen.py (15 backends; no Gemini lock-in).",
                        "explicit_image_backend": explicit_backend,
                        "configured_backends": configured_backends,
                    },
                    "manual": {
                        "path_value": "manual",
                        "summary": (
                            "External studio prompt-pack export (Google Flow Nano Banana 2.1, "
                            "Midjourney, Jimeng, ComfyUI, etc.) + `image_source.py sync`."
                        ),
                    },
                },
            },
            "no_ai_images": {
                "path_value": "none",
                "summary": "Pure vector diagrams + user-supplied photography only.",
            },
        },
        "env_file": env_file_path,
    }


def _resolve_manifest_path(target: str | Path) -> Path:
    """Accept either a manifest JSON file or a project directory."""
    path = Path(target).resolve()
    if path.is_dir():
        candidate = path / "images" / "image_prompts.json"
        if candidate.is_file():
            return candidate
        direct = path / "image_prompts.json"
        if direct.is_file():
            return direct
        raise FileNotFoundError(
            f"Could not locate image_prompts.json under directory: {path}"
        )
    if not path.is_file():
        raise FileNotFoundError(f"Manifest file not found: {path}")
    return path


def _find_matching_asset(images_dir: Path, expected_filename: str) -> Path | None:
    """Locate an imported image matching the expected filename or stem with common extensions."""
    direct = images_dir / expected_filename
    if direct.is_file() and direct.stat().st_size > 0:
        return direct
    stem = Path(expected_filename).stem
    for ext in SUPPORTED_IMAGE_EXTENSIONS:
        candidate = images_dir / f"{stem}{ext}"
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate
    return None


def sync_external_images(
    target: str | Path,
    *,
    render_markdown: bool = True,
) -> dict[str, Any]:
    """Scan ``<project>/images/`` for externally generated assets and sync manifest statuses.

    Items whose files are present and non-empty are marked ``Generated`` (updating
    ``filename`` if the user saved with a different supported extension such as
    ``.jpg`` or ``.webp`` instead of ``.png``). Missing items remain ``Pending``
    and are listed clearly so the user knows exactly what is left to drop in.
    """
    manifest_path = _resolve_manifest_path(target)
    images_dir = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    items = manifest.get("items")
    if not isinstance(items, list):
        raise ValueError(f"Invalid manifest (missing 'items' list): {manifest_path}")

    ready: list[dict[str, Any]] = []
    missing: list[dict[str, Any]] = []
    updated_count = 0

    for item in items:
        expected_name = str(item.get("filename", "")).strip()
        if not expected_name:
            continue
        matched_file = _find_matching_asset(images_dir, expected_name)
        if matched_file is not None:
            changed = False
            if matched_file.name != expected_name:
                item["filename"] = matched_file.name
                changed = True
            if item.get("status") != "Generated":
                item["status"] = "Generated"
                changed = True
            if item.get("last_error"):
                item.pop("last_error", None)
                changed = True
            if changed:
                updated_count += 1
            ready.append({
                "filename": matched_file.name,
                "path": str(matched_file),
                "bytes": matched_file.stat().st_size,
                "aspect_ratio": item.get("aspect_ratio"),
            })
        else:
            missing.append({
                "filename": expected_name,
                "aspect_ratio": item.get("aspect_ratio"),
                "purpose": item.get("purpose"),
                "status": item.get("status", "Pending"),
            })

    if updated_count > 0:
        manifest_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    md_path: str | None = None
    if render_markdown:
        try:
            from image_gen import render_manifest_md

            sidecar = manifest_path.with_suffix(".md")
            sidecar.write_text(render_manifest_md(manifest), encoding="utf-8")
            md_path = str(sidecar)
        except Exception:
            md_path = None

    return {
        "schema": "ppt-master.image-source-sync.v1",
        "manifest": str(manifest_path),
        "sidecar_md": md_path,
        "images_dir": str(images_dir),
        "total": len(ready) + len(missing),
        "ready_count": len(ready),
        "missing_count": len(missing),
        "updated_count": updated_count,
        "all_ready": len(missing) == 0,
        "ready": ready,
        "missing": missing,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Detect available AI image sources (host-native vs multi-backend API / "
            "external studio import) and sync externally generated images."
        )
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_detect = subparsers.add_parser(
        "detect",
        help="Inspect configured image API backends and show both vendor-neutral modes.",
    )
    p_detect.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_sync = subparsers.add_parser(
        "sync",
        help="Scan <project>/images/ for externally generated images and update image_prompts.json.",
    )
    p_sync.add_argument(
        "target",
        help="Path to image_prompts.json or a project directory containing images/image_prompts.json.",
    )
    p_sync.add_argument(
        "--no-md",
        action="store_true",
        help="Do not regenerate the sibling image_prompts.md sidecar.",
    )
    p_sync.add_argument("--json", action="store_true", help="Emit JSON output.")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "detect":
        report = detect_available_sources()
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0
        print("=== PPT Master Enhanced · Image Source Options (No Vendor Lock-In) ===")
        print("Option A [host-native] : Host built-in image generator (zero config; tiers: Pro / Balanced / Fast)")
        api_info = report["modes"]["option_b_external"]["subpaths"]["api"]
        configured = [item["backend"] for item in api_info["configured_backends"]]
        configured_str = ", ".join(configured) if configured else "(none detected in env/.env)"
        print(f"Option B1 [api]        : scripts/image_gen.py multi-backend API (15 providers) | Configured: {configured_str}")
        if api_info["explicit_image_backend"]:
            print(f"                         Active IMAGE_BACKEND={api_info['explicit_image_backend']}")
        print("Option B2 [manual]     : External studio prompt-pack (Google Flow Nano Banana 2.1, Midjourney, Jimeng, ComfyUI)")
        print("                         Export image_prompts.md -> drop files in images/ -> run `image_source.py sync <project>`")
        print("Option C  [none]       : Pure vector / user-supplied photos only")
        return 0

    if args.command == "sync":
        report = sync_external_images(args.target, render_markdown=not args.no_md)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
            return 0 if report["all_ready"] else 2
        print(
            f"[IMAGE-SYNC] {report['ready_count']}/{report['total']} ready "
            f"(updated {report['updated_count']}, missing {report['missing_count']})"
        )
        if report["sidecar_md"]:
            print(f"[IMAGE-SYNC] Sidecar refreshed: {report['sidecar_md']}")
        if report["missing"]:
            print("Missing images (save into images/ with matching filename stem):")
            for item in report["missing"]:
                ratio = item.get("aspect_ratio") or "any"
                purpose = item.get("purpose") or ""
                print(f"  - {item['filename']}  [{ratio}]  {purpose}")
            return 2
        print("[IMAGE-SYNC] All planned images are present and marked Generated.")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
