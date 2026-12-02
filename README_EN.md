# PPT Master Enhanced · Optimized for Google Antigravity

**Make AI-generated PowerPoint decks stop looking AI-generated.**  
An enhanced native-editable `.pptx` generation skill tuned specifically for **Google Antigravity** — clarify before drawing, pick images before placing, watch slides build in a floating live preview window, and sign off on a 2-slide pilot before generating the rest.

[![Google Antigravity](https://img.shields.io/badge/Optimized%20for-Google%20Antigravity-4285F4?style=flat-square&logo=google)](https://github.com/jianqingxin/ppt-master-enhanced)
[![Output](https://img.shields.io/badge/Output-Editable%20PPTX%20%2B%20SVG-D24726?style=flat-square)](#)
[![Upstream](https://img.shields.io/badge/Based%20on-ppt--master%20v6.9.0-4F7B82?style=flat-square)](https://github.com/hugohe3/ppt-master)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

[简体中文](README.md) | **English**

---

![Before vs After Comparison](docs/images/before-after-comparison.jpg)

> Same topic ("Three actions youth can take for intangible cultural heritage"): left shows the typical AI 3-card template with dead bottom whitespace; right shows **PPT Master Enhanced** — unboxed editorial spacing, staggered rhythm, cohesive Song celadon crackle accents, exported as 100% natively editable PowerPoint shapes and text.

---

## Full-Deck Showcase · Cohesive Visual World

Distinct composition skeletons per slide, locked to one cohesive palette, typography, and visual motif across the entire deck:

![Full Deck Showcase](docs/images/showcase-gallery.jpg)

---

## Why This Enhancement for Google Antigravity?

| Common Pain Point | Default / Generic AI Flow | PPT Master Enhanced (Antigravity Tuned) |
|---|---|---|
| **Draws blindly from vague prompts** | Burns tokens on 15 off-target slides | **Prompt-Refinement Gate**: clarifies preferences, outputs a structured brief, waits for explicit sign-off |
| **Obvious "AI template" look** | Equal-height 3-card grids & cliché copy | **De-AI Typography & 8-Scenario Routing**: bans boxy cards & filler labels, hooks into local `humanizer-zh` |
| **Vendor lock-in / blind art dumps** | Forces one provider or drops unreviewed art | **Dual-Mode Imagery (No Gemini Lock-In)**: **Option A (`host-native`)** zero-config built-in image generator (`Pro`/`Balanced`/`Fast`), or **Option B (External)** via 15 API backends (`image_gen.py`) or prompt-pack export for Google Flow (Nano Banana 2.1) / Midjourney / ComfyUI + `image_source.py sync`; pre-placement selection gate for both |
| **Black-box generation** | Only discover visual drift at the end | **Floating Live Watch + 2-Slide Pilot Gate**: compact `--app` window (Windows `--foreground` safe) + sign off after Cover + Slide 1 |
| **Risky template text edits** | Broken XML, text overflow, leftover placeholders | **`slot_editor.py`**: reading-order `outline`, overflow-checked `--dry-run`, and `residue` placeholder detector |
| **Context-window blowups** | Massive error JSON floods agent memory | **Compact Diagnostics (`--full-output`)**: full JSON written to disk, concise summary to stdout, 2-round repair budget |

---

## Quick Install for Google Antigravity

### Option 1: Install via `skills` CLI (Recommended)

```bash
# Default: install lean main skill only (ppt-master)
npx skills add jianqingxin/ppt-master-enhanced

# Optional add-on sub-skill: 8 native SVG + PowerPoint Morph signature mechanisms
npx skills add jianqingxin/ppt-master-enhanced --full-depth --skill ppt-signature-mechanisms

# Install both main skill and optional sub-skill together
npx skills add jianqingxin/ppt-master-enhanced --full-depth
```

### Option 2: Clone into Antigravity Skills Directory

```bash
# Workspace skill (auto-discovered by Google Antigravity)
git clone https://github.com/jianqingxin/ppt-master-enhanced.git .agents/skills/ppt-master

# Or global skill (Windows PowerShell)
git clone https://github.com/jianqingxin/ppt-master-enhanced.git "$HOME\.gemini\config\skills\ppt-master"
```

Install Python dependencies (Python 3.10+):

```bash
pip install -r .agents/skills/ppt-master/requirements.txt
```

> Also compatible with Agent Skills hosts such as Claude Code and Codex; full built-in image selection, live floating watch, and `humanizer-zh` integration shine best in Google Antigravity.

---

## Optional Add-On Sub-Skill: `ppt-signature-mechanisms`

Advanced presentation mechanics are packaged separately under `skills/ppt-signature-mechanisms/` so the core `ppt-master` skill stays lightweight until you opt in. It includes **8 copyright-clean SVG + PowerPoint Morph (`!!`) recipes** (`cutout-hero`, `orbital-toc`, `spotlight-focus`, `drawer-tabs`, `morph-timeline`, `zoom-carousel`, `iris-transition`, `shutter-finale`) guarded by a programmatic **One-Mechanism-Per-Deck** validator (`mechanism_kit.py`) so decks stay cohesive instead of turning into template medleys.

---

## Key Upgrades & Preserved Capabilities

<details>
<summary><b>6 Enhanced Modules</b></summary>

1. **Prompt-Refinement Gate & One-Template Anchor** (`references/prompt-refinement-gate.md`): Clarifies audience/length/style/palette/motion/template first, presents a Refined Prompt Brief, locks at most one primary template skeleton, and pushes back on mismatched templates.
2. **Dual-Mode Vendor-Neutral Image Sourcing + Selection Gate + `humanizer-zh` Hook** (`scripts/image_source.py`, `references/prompt-refinement-gate.md`): Choose between **Option A (`host-native`)** zero-config built-in image generation (`Pro`/`Balanced`/`Fast`) or **Option B (External, no Gemini lock-in)** — either 15 API providers via `scripts/image_gen.py` (OpenAI, Google API, Qwen, Zhipu, Seedream, BFL FLUX, OpenRouter, etc.) or `manual` prompt-pack export for Google Flow (Nano Banana 2.1), Midjourney, or ComfyUI with one-command `image_source.py sync` readiness checks. Previews candidate art for user selection before placement, and runs `humanizer-zh` when installed.
3. **Floating Live Watch & 2-Slide Pilot Gate** (`scripts/live_watch.py`): Auto-launches a chrome-less local preview window (`Chrome/Edge --app`, with `--foreground` mode for Windows agent daemons) and pauses after Cover + first body slide for visual sign-off.
4. **Chinese 8-Scenario Routing & De-AI Composition** (`references/zh-scene-routing.md`): Mutually exclusive domain routing, bans repetitive top hairlines / left-accent cards / 3-card boxes, enforces cross-slide visual unity ("骨异而神一").
5. **Text-Slot Outline, Dry-Run Patcher & Residue Inspector** (`scripts/slot_editor.py`): `outline`, `set-text --dry-run`, `residue` placeholder detection with fail-closed protection.
6. **Context-Safe Compact Diagnostics** (`scripts/svg_quality/`): `--full-output <path>`, `baselined_exempt_count` telemetry, and 2-round per-slide repair cap.

</details>

<details>
<summary><b>Preserved Upstream Capabilities (Unmodified)</b></summary>

- **Native SVG → DrawingML/OOXML Engine**: 187 Office preset contours, Boolean shape merge, gradients/shadows/glows, decorative lettering, and chroma-key illustration slicing (`slice`).
- **Fact Provenance (`Fact IDs`)**: Strict separation between verifiable external sources (`F001`, …) and illustrative scenario figures (`Data class: scenario`).
- **Two-Stage Strategy + P05 Early Gate + 5-Page `spec_lock.md` Re-Anchor**.
- **Byte-Exact `--roundtrip` Native PPTX Editing**: Preserves untouched slides byte-for-byte, keeps source shape IDs for animations/Morph, and protects unsupported objects as atomic proxies.
- **Full Multimedia Delivery**: Speaker notes, TTS narration audio, auto-advance timings, object animations, and native MP4 export.

</details>

---

## Verification Commands

```bash
python3 scripts/attribution_guard.py
PYTHONPATH=scripts python3 -m unittest -v scripts/tests/test_slot_editor_and_upgrades.py
```

---

## Attribution & License

Enhanced distribution built on top of the MIT-licensed **[hugohe3/ppt-master](https://github.com/hugohe3/ppt-master)** (v6.9.0, Copyright © 2025-2026 Hugo He). All original attribution files (`LICENSE`, `SPONSORS.md`, `SPONSORS_CN.md`), integrity guards (`scripts/attribution_guard.py`), and core leading capabilities are preserved intact.

MIT License — see [LICENSE](LICENSE) (Copyright © 2025-2026 Hugo He).
