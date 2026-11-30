# PPT Master Enhanced (`ppt-master` v6.9.0+)

> Based on the official MIT-licensed [hugohe3/ppt-master](https://github.com/hugohe3/ppt-master) (Copyright © 2025-2026 Hugo He). All original attribution files (`LICENSE`, `SPONSORS.md`, `SPONSORS_CN.md`), integrity guards (`scripts/attribution_guard.py`), and core leading capabilities are preserved intact.

## Preserved Leading Capabilities (Unmodified)

- **Native SVG → DrawingML/OOXML Engine**: 187 Office preset contours, Boolean shape merge, gradients/shadows/glows, decorative lettering, and chroma-key illustration sheet slicing (`slice`).
- **Fact Provenance (`Fact IDs`)**: Strict separation between verifiable external sources (`F001`, …) and illustrative scenario figures (`Data class: scenario`).
- **Two-Stage Strategy + P05 Early Gate + 5-Page `spec_lock.md` Re-Anchor**: Prevents drift and catches systemic layout bias early in long decks.
- **Byte-Exact `--roundtrip` Native PPTX Editing**: Preserves untouched slides byte-for-byte, keeps source shape IDs for animations/Morph, and protects unsupported objects (SmartArt, complex effects, media) as atomic proxies.
- **Full Multimedia Delivery**: Speaker notes, TTS narration audio, auto-advance timings, object animations, and native MP4 export.

## Precision Upgrades Added

1. **Text-Slot Outline, Dry-Run Patcher & Template Residue Inspector** (`scripts/slot_editor.py`)
   - `outline`: Lists editable `<text>` slots in reading order (`#`, `id`/`selector`, XML line, box size, logical column group, `[DUPLICATE]` flags, and `text_measure`-backed capacity margin) without reading full SVG XML.
   - `set-text --dry-run` / `set-text`: Safely patches text by `id`/`selector` with pre-write overflow estimation, first-run typography preservation, stale trailing `<tspan>` cleanup, `null`-to-delete, and fail-closed protection against missing/duplicate/Master-Layout/proxy targets.
   - `residue`: Detects unchanged template placeholder text (`template-text-residue`) on edited slides and separates likely fixed chrome from likely missed placeholders.
2. **Round-Trip Baseline Exemption Telemetry & Residue Warnings** (`scripts/svg_quality/checker.py`)
   - Records `baselined_exempt_count` per round-trip page and emits non-blocking `template-text-residue` warnings on edited slides with unchanged editable template text.
3. **Context-Safe Compact Diagnostics** (`scripts/svg_quality/cli.py`)
   - Adds `--full-output <path>` to write complete JSON diagnostics to disk while printing a compact summary and at most 3 previews to stdout.
4. **Chinese 8-Scenario Routing, De-AI Typography & Anti-Monotony Composition** (`references/zh-scene-routing.md`)
   - Adds mutually exclusive domain routing for General, Work Report, Academic, K-12 Courseware, Investment Research, Red-Gold Government, Brand & Culture Story, and Commercial Pitch (Persuasion vs Launch).
   - Replaces monotonous full-width header lines and left-accent-bar rounded cards with Page Field splits, break-the-grid overlaps, stepped asymmetric rhythms, organic ink/brush strokes, and de-AI human copywriting rules (banning colon-formula headlines, forced 4-character parallel triads, and robotic meta-labels), plus a 2-round per-slide stop-loss cap and terminology firewall.
5. **Blind Story First & Batch Template Editing** (`workflows/edit-native-pptx.md`, `references/plan-core.md`, `references/executor-base.md`, `workflows/generate-pptx.md`)
   - Integrates narrative-before-template planning, 3–5 page batching, and the `slot_editor.py` fast path into native PPTX editing without altering round-trip guarantees.

## Quick Verification

```bash
python3 scripts/attribution_guard.py
python3 -m unittest -v scripts/tests/test_slot_editor_and_upgrades.py
```

## License

MIT License — see [LICENSE](LICENSE) (Copyright © 2025-2026 Hugo He).
