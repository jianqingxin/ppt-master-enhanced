---
name: ppt-signature-mechanisms
description: >
  Optional add-on sub-skill for ppt-master-enhanced that adds 8 original SVG +
  PowerPoint Morph signature visual mechanisms (cutout hero, orbital TOC,
  spotlight focus, pull-out drawer tabs, morph timeline, zoom carousel, iris
  transition, and shutter finale) under a strict One-Mechanism-Per-Deck rule.
  Use when the user asks for advanced PPT Morph animations, creative template
  mechanisms, orbital directories, spotlight slides, drawer tabs, smooth
  timelines, or wants to upgrade a ppt-master deck with one signature visual
  device without medley-mixing.
metadata:
  version: "1.2.0"
  parent_skill: "ppt-master"
  license: "MIT"
  repository: "https://github.com/jianqingxin/ppt-master-enhanced"
---

# PPT Signature Mechanisms (Optional Add-On Sub-Skill)

Optional visual-mechanism extension pack for **PPT Master Enhanced (`ppt-master`)**. It provides 8 vendor-neutral, copyright-clean SVG + PowerPoint Morph (`!!`) visual mechanisms abstracted from high-craft presentation patterns — engineered so agents can elevate a deck with **one memorable visual device** without ever descending into a stitched template medley.

## Hard Invariants (Non-Negotiable)

1. **Strictly ≤ 1 Signature Mechanism Per Deck (One-Mechanism Rule)**
   - Never combine 2 or more signature mechanisms inside the same presentation (for example, do **not** mix `orbital-toc` + `spotlight-focus` + `drawer-tabs` + `shutter-finale`).
   - Run `python3 "${SKILL_DIR}/scripts/mechanism_kit.py" validate-selection <id>` to enforce single-mechanism selection programmatically.
   - All slides outside the chosen mechanism's target pages must stay in clean, airy, open editorial layouts sharing the exact same visual grammar.
2. **One Locked Visual World ("骨异而神一")**
   - Always translate the chosen mechanism into the parent deck's locked background polarity, palette roles, and typography.
   - Never import foreign dark/light background flips, mismatched neon accents, or alien UI chrome.
3. **100% Original Native SVG & PowerPoint Morph (`!!`)**
   - Build every geometry layer natively in SVG so `svg_to_pptx.py` exports 100% editable DrawingML shapes.
   - For multi-slide Morph sequences (`orbital-toc`, `spotlight-focus`, `drawer-tabs`, `morph-timeline`, `zoom-carousel`, `iris-transition`, `shutter-finale`), assign identical `!!<mechanism>_<role>` names across consecutive slides so PowerPoint / WPS Morph interpolates motion cleanly.
4. **Optional & Zero Bloat**
   - Only activate when the user opts in during `ppt-master` Phase 0 clarification or explicitly requests a creative template/Morph mechanism.

## Workflow (4 Steps)

1. **Inspect or Recommend**:
   ```bash
   python3 "${SKILL_DIR}/scripts/mechanism_kit.py" list
   python3 "${SKILL_DIR}/scripts/mechanism_kit.py" recommend --scene <culture|pitch|report|academic|k12|government|invest|general>
   ```
2. **Confirm Strictly One Mechanism** with the user (or push back if the requested gimmick clashes with a formal/dense topic, e.g. avoid `zoom-carousel` on an academic defense or IC memo).
3. **Generate the Mechanism Lock Block** and paste it into `ppt-master`'s Refined Prompt Brief / `design_spec.md`:
   ```bash
   python3 "${SKILL_DIR}/scripts/mechanism_kit.py" scaffold <mechanism_id> --palette-bg "#F6F4EF" --palette-accent "#4F7B82"
   ```
4. **Read Exact Geometry & Morph Specs** in [`references/mechanisms-catalog.md`](references/mechanisms-catalog.md) for the single selected mechanism only, then hand off to `ppt-master` authoring and export (`--transition morph` where applicable).
