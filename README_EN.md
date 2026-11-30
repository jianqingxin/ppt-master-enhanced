# PPT Master Enhanced (`ppt-master-enhanced`)

[简体中文](README.md) | **English**

> Enhanced distribution built on top of the MIT-licensed [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) (v6.9.0, Copyright © 2025-2026 Hugo He). All original attribution files (`LICENSE`, `SPONSORS.md`, `SPONSORS_CN.md`), integrity guards (`scripts/attribution_guard.py`), and core leading capabilities are preserved intact.

## Preserved Leading Capabilities (Unmodified)

- **Native SVG → DrawingML/OOXML Engine**: 187 Office preset contours, Boolean shape merge, gradients/shadows/glows, decorative lettering, and chroma-key illustration sheet slicing (`slice`).
- **Fact Provenance (`Fact IDs`)**: Strict separation between verifiable external sources (`F001`, …) and illustrative scenario figures (`Data class: scenario`).
- **Two-Stage Strategy + P05 Early Gate + 5-Page `spec_lock.md` Re-Anchor**: Prevents drift and catches systemic layout bias early in long decks.
- **Byte-Exact `--roundtrip` Native PPTX Editing**: Preserves untouched slides byte-for-byte, keeps source shape IDs for animations/Morph, and protects unsupported objects (SmartArt, complex effects, media) as atomic proxies.
- **Full Multimedia Delivery**: Speaker notes, TTS narration audio, auto-advance timings, object animations, and native MP4 export.

## Key Upgrades Added

1. **Interactive Prompt-Refinement Gate, One-Template Anchor, Floating Live Watch & Pilot Slide Gate** (`references/prompt-refinement-gate.md`, `scripts/live_watch.py`)
   - Clarifies missing style, palette, typography, motion, and template preferences first, presents a readable Refined Prompt Brief, and waits for explicit user approval (even after template selection) before authoring.
   - Enforces **at most one primary template** skeleton (borrowing rhythm only, never stitching mismatched templates or copying content/images) and politely pushes back when a chosen template conflicts with the topic.
   - Lets the user choose the AI image model (defaulting to host-native **Gemini 4 Argon**, never hunting for external APIs unprompted) and quality tier (`Pro` / `Balanced` / `Fast`), previews generated images for user selection before slide placement, and integrates `humanizer-zh` for Chinese copy de-AI polishing when installed.
   - Auto-launches a compact chrome-less floating preview window (`Chrome/Edge --app` with fallback) before Slide 1 so the user watches slides appear live and can stop anytime.
   - Pauses after P01 cover + first representative body slide (2-slide Pilot Gate) for quick visual sign-off before producing the remaining deck.
2. **Text-Slot Outline, Dry-Run Patcher & Template Residue Inspector** (`scripts/slot_editor.py`)
   - `outline`: Lists editable `<text>` slots in reading order (`#`, `id`/`selector`, XML line, box size, logical column group, `[DUPLICATE]` flags, and `text_measure`-backed capacity margin).
   - `set-text --dry-run` / `set-text`: Safely patches text by `id`/`selector` with pre-write overflow estimation, first-run typography preservation, stale trailing `<tspan>` cleanup, `null`-to-delete, and fail-closed protection.
   - `residue`: Detects unchanged template placeholder text (`template-text-residue`) on edited slides.
3. **Round-Trip Baseline Exemption Telemetry & Context-Safe Compact Diagnostics** (`scripts/svg_quality/checker.py`, `scripts/svg_quality/cli.py`)
   - Records `baselined_exempt_count`, emits non-blocking `template-text-residue` warnings, and adds `--full-output <path>` to write complete JSON diagnostics to disk while emitting at most 3 previews to stdout.
4. **Chinese 8-Scenario Routing, De-AI Typography, Anti-Monotony Composition & Cross-Slide Unity** (`references/zh-scene-routing.md`)
   - Adds mutually exclusive Chinese domain routing, bans monotonous full-width header lines / left-accent-bar cards / AI-slop copywriting, enforces one cohesive visual world ("骨异而神一") when borrowing reference formats, and caps per-slide repair retries at 2 rounds.

## Verification

```bash
python3 scripts/attribution_guard.py
PYTHONPATH=scripts python3 -m unittest -v scripts/tests/test_slot_editor_and_upgrades.py
```

## License

MIT License — see [LICENSE](LICENSE) (Copyright © 2025-2026 Hugo He).
