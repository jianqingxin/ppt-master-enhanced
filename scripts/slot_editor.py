#!/usr/bin/env python3
"""
PPT Master - Text Slot Outline, Dry-Run Patcher & Template Residue Inspector

Provides token-efficient, style-preserving text slot operations for SVG slides
and round-trip PPTX editing workspaces:
  1. `outline`  - List editable text slots in reading order with bounds,
                  logical column grouping, [DUPLICATE] flags, and capacity.
  2. `set-text` - Safely patch text by id/selector with `--dry-run` overflow
                  estimation, first-run style preservation, trailing-run
                  cleanup, null-to-delete, and fail-closed validation.
  3. `residue`  - Detect unchanged template text slots on edited slides
                  (`template-text-residue` advisory warnings).

Usage:
    python3 scripts/slot_editor.py outline <slide.svg> [--json]
    python3 scripts/slot_editor.py set-text <slide.svg> --edits '{"title":"New"}' --dry-run
    python3 scripts/slot_editor.py set-text <slide.svg> --edits '{"title":"New"}'
    python3 scripts/slot_editor.py residue <slide.svg> --baseline <source.svg> [--json]
    python3 scripts/slot_editor.py residue <roundtrip_workspace> [--json]

Dependencies:
    Standard library plus local PPT Master modules (`text_measure`,
    `template_text_slots`, `svg_to_pptx`, `attribution_guard`).
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

from attribution_guard import require_skill_integrity  # noqa: E402
from console_encoding import configure_utf8_stdio  # noqa: E402
from svg_to_pptx.drawingml.text_properties import (  # noqa: E402
    resolve_project_font_sizes,
    resolve_project_letter_spacings,
)
from template_text_slots import analyze_template_text_slots  # noqa: E402
from text_measure import measure_text, wrap_text  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"

ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

_TEXT_OPEN_TAG_RE = re.compile(r"<(?:[A-Za-z0-9_-]+:)?text(?:\s|>|/)")
_PRESERVED_STYLE_ATTRS = (
    "fill",
    "fill-opacity",
    "font-family",
    "font-size",
    "font-style",
    "font-weight",
    "letter-spacing",
    "opacity",
    "stroke",
    "stroke-opacity",
    "stroke-width",
    "text-anchor",
    "text-decoration",
    "xml:space",
)
_CHROME_TEXT_RE = re.compile(
    r"^(?:\d{1,3}|p\.?\s*\d{1,3}|\d{1,3}\s*/\s*\d{1,3}|"
    r"20\d{2}(?:[./-]\d{1,2}(?:[./-]\d{1,2})?)?|"
    r"©.*|confidential|internal use only|all rights reserved)$",
    re.IGNORECASE,
)


class SlotEditorError(RuntimeError):
    """Fail-closed error raised when a slot target or edit payload is invalid."""


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _svg_tag(name: str) -> str:
    return f"{{{SVG_NS}}}{name}"


def _serialize_svg(root: ET.Element) -> bytes:
    ET.register_namespace("", SVG_NS)
    ET.register_namespace("xlink", XLINK_NS)
    return ET.tostring(root, encoding="utf-8", xml_declaration=False)


def _float_or_none(value: str | None) -> float | None:
    if value is None:
        return None
    cleaned = value.strip()
    if cleaned.endswith("px"):
        cleaned = cleaned[:-2].strip()
    try:
        parsed = float(cleaned)
    except ValueError:
        return None
    return parsed if math.isfinite(parsed) else None


def _parse_bounds_attr(raw: str | None) -> tuple[float, float, float, float] | None:
    if not raw:
        return None
    parts = [p for p in re.split(r"[\s,]+", raw.strip()) if p]
    if len(parts) != 4:
        return None
    vals = [_float_or_none(p) for p in parts]
    if any(v is None for v in vals):
        return None
    x, y, w, h = vals  # type: ignore[misc]
    if w <= 0 or h <= 0:
        return None
    return (x, y, w, h)


def _ancestor_chain(
    element: ET.Element,
    parent_by_child: dict[ET.Element, ET.Element],
) -> list[ET.Element]:
    chain = [element]
    while chain[-1] in parent_by_child:
        chain.append(parent_by_child[chain[-1]])
    return chain


def _effective_attr(
    element: ET.Element,
    attr: str,
    parent_by_child: dict[ET.Element, ET.Element],
) -> str | None:
    for node in _ancestor_chain(element, parent_by_child):
        val = node.get(attr)
        if val is not None and val.strip() != "":
            return val.strip()
        style = node.get("style")
        if style:
            for item in style.split(";"):
                if ":" not in item:
                    continue
                k, v = item.split(":", 1)
                if k.strip() == attr and v.strip():
                    return v.strip()
    return None


def _is_editable_text(
    text_el: ET.Element,
    parent_by_child: dict[ET.Element, ET.Element],
) -> tuple[bool, str | None]:
    """Return (editable, readonly_reason) while honoring PPT Master boundaries."""
    for node in _ancestor_chain(text_el, parent_by_child):
        if node.get("data-pptx-editable") == "false":
            return False, "data-pptx-editable=false"
        layer = node.get("data-pptx-layer")
        if layer is not None:
            return False, f"inherited layer ({layer})"
        source_ref = (node.get("data-pptx-source-ref") or "").strip()
        if source_ref.startswith(("master:", "layout:")):
            return False, f"inherited source-ref ({source_ref})"
        if node.get("data-pptx-source-proxy") is not None:
            return False, "atomic source proxy"
    return True, None


def _extract_text_line_numbers(svg_text: str) -> list[int]:
    """Return 1-based line numbers for each `<text` opening tag in document order."""
    line_numbers: list[int] = []
    for match in _TEXT_OPEN_TAG_RE.finditer(svg_text):
        line_numbers.append(svg_text.count("\n", 0, match.start()) + 1)
    return line_numbers


def _element_plain_text(text_el: ET.Element) -> str:
    """Extract normalized readable text preserving paragraph/line breaks."""
    model = (text_el.get("data-pptx-text-model") or "").strip()
    tspans = [c for c in text_el if _local_name(c.tag) == "tspan"]
    if not tspans:
        return (text_el.text or "").strip()

    if model == "paragraphs":
        parts = ["".join(ts.itertext()) for ts in tspans]
        return "\n".join(parts).strip()

    if model == "lines":
        lines: list[str] = []
        current: list[str] = []
        if text_el.text:
            current.append(text_el.text)
        for ts in tspans:
            is_break = ts.get("data-paragraph-line-break") == "true" or (
                ts.get("dy") is not None and bool(current)
            )
            if is_break and current:
                lines.append("".join(current))
                current = []
            current.append("".join(ts.itertext()))
        if current:
            lines.append("".join(current))
        return "\n".join(lines).strip()

    # Standard positioned tspans: treat explicit y/dy jumps as line breaks.
    lines = []
    current = []
    if text_el.text and text_el.text.strip():
        current.append(text_el.text)
    last_y = _float_or_none(text_el.get("y"))
    for idx, ts in enumerate(tspans):
        ts_y = _float_or_none(ts.get("y"))
        ts_dy = _float_or_none(ts.get("dy"))
        starts_new_line = False
        if idx > 0:
            if ts_dy is not None and abs(ts_dy) > 1e-3:
                starts_new_line = True
            elif ts_y is not None and last_y is not None and abs(ts_y - last_y) > 1e-3:
                starts_new_line = True
            elif ts.get("x") is not None and ts.get("dy") is not None:
                starts_new_line = True
        if starts_new_line and current:
            lines.append("".join(current))
            current = []
        current.append("".join(ts.itertext()))
        if ts_y is not None:
            last_y = ts_y
    if current:
        lines.append("".join(current))
    return "\n".join(lines).strip()


def _resolve_slot_typography(
    text_el: ET.Element,
    parent_by_child: dict[ET.Element, ET.Element],
    font_sizes: dict[int, float],
    spacings: dict[int, float],
) -> tuple[str, float, str, float, float]:
    """Return (font_family, font_size, font_weight, letter_spacing, line_height)."""
    runs = [node for node in text_el.iter() if (node.text or "").strip()]
    sample_node = runs[0] if runs else text_el
    size = font_sizes.get(id(sample_node), font_sizes.get(id(text_el), 16.0))
    family = _effective_attr(sample_node, "font-family", parent_by_child) or "Calibri"
    weight = _effective_attr(sample_node, "font-weight", parent_by_child) or "normal"
    spacing = spacings.get(id(sample_node), spacings.get(id(text_el), 0.0))

    raw_lh = (
        text_el.get("data-paragraph-line-height")
        or _effective_attr(sample_node, "line-height", parent_by_child)
    )
    line_height = size * 1.3
    if raw_lh and raw_lh != "normal":
        lh_s = raw_lh.strip()
        if lh_s.endswith("%"):
            val = _float_or_none(lh_s[:-1])
            if val and val > 0:
                line_height = size * (val / 100.0)
        elif lh_s.endswith("em"):
            val = _float_or_none(lh_s[:-2])
            if val and val > 0:
                line_height = size * val
        elif lh_s.endswith("px"):
            val = _float_or_none(lh_s[:-2])
            if val and val > 0:
                line_height = val
        else:
            val = _float_or_none(lh_s)
            if val and val > 0:
                line_height = val if val > 6.0 else size * val
    else:
        # Infer line pitch from explicit tspan y/dy coordinates if present.
        ys: list[float] = []
        for ts in text_el:
            if _local_name(ts.tag) != "tspan":
                continue
            y_val = _float_or_none(ts.get("y"))
            if y_val is not None:
                ys.append(y_val)
            dy_val = _float_or_none(ts.get("dy"))
            if dy_val is not None and dy_val > 1.0:
                line_height = dy_val
                break
        if len(ys) >= 2:
            unique_ys = sorted(set(ys))
            diffs = [b - a for a, b in zip(unique_ys, unique_ys[1:]) if b - a > 1.0]
            if diffs:
                line_height = min(diffs)

    return family, size, weight, spacing, max(line_height, size * 1.05)


def _resolve_slot_bounds(
    text_el: ET.Element,
    parent_by_child: dict[ET.Element, ET.Element],
    family: str,
    size: float,
    weight: str,
    spacing: float,
    line_height: float,
    plain_text: str,
) -> tuple[tuple[float, float, float, float], str]:
    """Return ((x, y, width, height), bounds_source)."""
    for node in _ancestor_chain(text_el, parent_by_child):
        for attr in ("data-pptx-bounds", "data-pptx-frame"):
            parsed = _parse_bounds_attr(node.get(attr))
            if parsed is not None:
                return parsed, attr

    # Fallback: estimate from text position + current line geometry.
    x = _float_or_none(text_el.get("x"))
    y = _float_or_none(text_el.get("y"))
    if x is None or y is None:
        for ts in text_el:
            if _local_name(ts.tag) != "tspan":
                continue
            if x is None:
                x = _float_or_none(ts.get("x"))
            if y is None:
                y = _float_or_none(ts.get("y"))
    x = x if x is not None else 0.0
    y = y if y is not None else 0.0

    lines = plain_text.splitlines() or [""]
    measured_w = max(
        (
            measure_text(
                line,
                size=size,
                family=family,
                weight=weight,
                letter_spacing=spacing,
            )
            for line in lines
        ),
        default=size * 2.0,
    )
    width = max(measured_w, size * 2.0)
    anchor = _effective_attr(text_el, "text-anchor", parent_by_child) or "start"
    if anchor == "middle":
        left = x - width / 2.0
    elif anchor == "end":
        left = x - width
    else:
        left = x
    top = max(0.0, y - size * 0.85)
    height = max(size * 1.25, len(lines) * line_height)
    return (round(left, 1), round(top, 1), round(width, 1), round(height, 1)), "estimated"


def _estimate_fit(
    text: str,
    *,
    width: float,
    height: float,
    family: str,
    size: float,
    weight: str,
    spacing: float,
    line_height: float,
) -> dict[str, Any]:
    """Measure horizontal and vertical fit for proposed text inside a slot."""
    paragraphs = text.split("\n") if text else [""]
    wrapped_lines: list[str] = []
    max_line_w = 0.0
    for para in paragraphs:
        if not para:
            wrapped_lines.append("")
            continue
        if width > 0:
            lines, widths, _ = wrap_text(
                para,
                size=size,
                max_width=width,
                family=family,
                weight=weight,
                letter_spacing=spacing,
            )
            wrapped_lines.extend(lines or [para])
            if widths:
                max_line_w = max(max_line_w, max(widths))
        else:
            w = measure_text(
                para,
                size=size,
                family=family,
                weight=weight,
                letter_spacing=spacing,
            )
            wrapped_lines.append(para)
            max_line_w = max(max_line_w, w)

    est_lines = max(1, len(wrapped_lines))
    est_height = size + max(0, est_lines - 1) * line_height
    max_lines = max(1, 1 + math.floor(max(0.0, height - size) / line_height)) if height >= size * 0.85 else 1
    overflow_x = max(0.0, round(max_line_w - width, 1)) if width > 0 else 0.0
    overflow_y = max(0.0, round(est_height - height, 1)) if height > 0 else 0.0
    height_margin = round(height - est_height, 1) if height > 0 else 0.0
    ratio = round(est_height / height, 2) if height > 0 else 1.0
    status = "overflow" if (overflow_x > 2.0 or overflow_y > 2.0) else "ok"

    return {
        "estimated_lines": est_lines,
        "max_lines": max_lines,
        "estimated_max_width_px": round(max_line_w, 1),
        "estimated_height_px": round(est_height, 1),
        "height_margin_px": height_margin,
        "overflow_x_px": overflow_x,
        "overflow_y_px": overflow_y,
        "capacity_ratio": ratio,
        "status": status,
    }


@dataclass
class TextSlotRecord:
    order: int
    slot_id: str
    element_id: str | None
    selector: str
    role: str
    line_number: int | None
    editable: bool
    readonly_reason: str | None
    bounds: tuple[float, float, float, float]
    bounds_source: str
    font_family: str
    font_size: float
    font_weight: str
    letter_spacing: float
    line_height: float
    column_group: str
    is_duplicate: bool
    text: str
    fit: dict[str, Any]
    element: ET.Element

    def to_dict(self) -> dict[str, Any]:
        x, y, w, h = self.bounds
        return {
            "order": self.order,
            "id": self.slot_id,
            "element_id": self.element_id,
            "selector": self.selector,
            "role": self.role,
            "line": self.line_number,
            "editable": self.editable,
            "readonly_reason": self.readonly_reason,
            "column_group": self.column_group,
            "duplicate_text": self.is_duplicate,
            "bounds": {"x": round(x, 1), "y": round(y, 1), "w": round(w, 1), "h": round(h, 1)},
            "bounds_source": self.bounds_source,
            "font_family": self.font_family,
            "font_size": round(self.font_size, 1),
            "line_height": round(self.line_height, 1),
            "capacity": self.fit,
            "text": self.text,
        }


def _assign_column_groups(records: list[TextSlotRecord], x_tolerance: float = 40.0) -> None:
    """Cluster slots that share similar X left edges into logical columns (C1, C2...)."""
    clusters: list[list[float]] = []
    for rec in sorted(records, key=lambda r: r.bounds[0]):
        x = rec.bounds[0]
        placed = False
        for cluster in clusters:
            mean_x = sum(cluster) / len(cluster)
            if abs(x - mean_x) <= x_tolerance:
                cluster.append(x)
                placed = True
                break
        if not placed:
            clusters.append([x])

    centers = [sum(c) / len(c) for c in clusters]
    for rec in records:
        x = rec.bounds[0]
        best_idx = min(range(len(centers)), key=lambda i: abs(x - centers[i]))
        rec.column_group = f"C{best_idx + 1}"


def extract_outline(
    svg_path: Path,
    *,
    include_readonly: bool = False,
) -> tuple[ET.Element, list[TextSlotRecord]]:
    """Parse an SVG slide and return reading-order text slots."""
    raw_text = svg_path.read_text(encoding="utf-8")
    root = ET.fromstring(raw_text)
    parent_by_child = {child: parent for parent in root.iter() for child in parent}
    line_numbers = _extract_text_line_numbers(raw_text)
    font_sizes = resolve_project_font_sizes(root)
    spacings = resolve_project_letter_spacings(root, font_sizes)

    template_slots = analyze_template_text_slots(root)
    text_elements = [el for el in root.iter() if _local_name(el.tag) == "text"]

    raw_records: list[TextSlotRecord] = []
    for idx, (text_el, tslot) in enumerate(zip(text_elements, template_slots)):
        editable, reason = _is_editable_text(text_el, parent_by_child)
        if not editable and not include_readonly:
            continue
        plain_text = _element_plain_text(text_el)
        family, size, weight, spacing, line_height = _resolve_slot_typography(
            text_el, parent_by_child, font_sizes, spacings,
        )
        bounds, bounds_source = _resolve_slot_bounds(
            text_el, parent_by_child, family, size, weight, spacing, line_height, plain_text,
        )
        fit = _estimate_fit(
            plain_text,
            width=bounds[2],
            height=bounds[3],
            family=family,
            size=size,
            weight=weight,
            spacing=spacing,
            line_height=line_height,
        )
        el_id = (text_el.get("id") or "").strip() or None
        line_no = line_numbers[idx] if idx < len(line_numbers) else None
        raw_records.append(
            TextSlotRecord(
                order=0,
                slot_id=el_id or tslot.selector,
                element_id=el_id,
                selector=tslot.selector,
                role=tslot.role,
                line_number=line_no,
                editable=editable,
                readonly_reason=reason,
                bounds=bounds,
                bounds_source=bounds_source,
                font_family=family,
                font_size=size,
                font_weight=weight,
                letter_spacing=spacing,
                line_height=line_height,
                column_group="C1",
                is_duplicate=False,
                text=plain_text,
                fit=fit,
                element=text_el,
            )
        )

    # Reading order: group into rows (y within 18px), then left-to-right by x.
    raw_records.sort(key=lambda r: (round(r.bounds[1] / 18.0), r.bounds[0], r.line_number or 0))
    for order_idx, rec in enumerate(raw_records, start=1):
        rec.order = order_idx

    # Duplicate text detection (non-empty strings appearing >= 2 times on the slide).
    text_counts = Counter(r.text.strip() for r in raw_records if r.text.strip())
    for rec in raw_records:
        if rec.text.strip() and text_counts[rec.text.strip()] > 1:
            rec.is_duplicate = True

    if raw_records:
        _assign_column_groups(raw_records)

    return root, raw_records


def _find_target_record(
    key: str,
    records: list[TextSlotRecord],
) -> TextSlotRecord:
    """Resolve an edit key (element id, `#id`, or selector) fail-closed."""
    clean = key.strip()
    id_query = clean[1:] if clean.startswith("#") else clean

    by_id = [r for r in records if r.element_id == id_query]
    if len(by_id) > 1:
        raise SlotEditorError(f"Ambiguous duplicate element id: {key!r}")
    if len(by_id) == 1:
        return by_id[0]

    by_selector = [r for r in records if r.selector == clean or r.slot_id == clean]
    if len(by_selector) > 1:
        raise SlotEditorError(f"Ambiguous selector: {key!r}")
    if len(by_selector) == 1:
        return by_selector[0]

    raise SlotEditorError(f"Text slot not found: {key!r}")


def _first_run_style_attrs(text_el: ET.Element) -> dict[str, str]:
    """Capture visual style attributes from the first visible tspan/text run."""
    tspans = [c for c in text_el if _local_name(c.tag) == "tspan"]
    first_visible = next((ts for ts in tspans if "".join(ts.itertext()).strip()), None)
    sample = first_visible if first_visible is not None else (tspans[0] if tspans else text_el)
    attrs: dict[str, str] = {}
    for name in _PRESERVED_STYLE_ATTRS:
        val = sample.get(name)
        if val is not None:
            attrs[name] = val
    if sample.get("style") is not None:
        attrs["style"] = sample.get("style", "")
    return attrs


def _apply_text_value(
    text_el: ET.Element,
    parent: ET.Element | None,
    new_value: str | list[str] | None,
    line_height: float,
) -> str:
    """Mutate one `<text>` element in place while preserving first-run styling."""
    if new_value is None:
        if parent is None:
            raise SlotEditorError("Cannot delete root element")
        parent.remove(text_el)
        return "deleted"

    if isinstance(new_value, list):
        if not all(isinstance(item, str) for item in new_value):
            raise SlotEditorError("Array edit values must contain only strings")
        lines: list[str] = []
        for item in new_value:
            lines.extend(item.split("\n"))
    elif isinstance(new_value, str):
        lines = new_value.split("\n")
    else:
        raise SlotEditorError(
            f"Edit value must be string, list[str], or null; got {type(new_value).__name__}"
        )

    model = (text_el.get("data-pptx-text-model") or "").strip()
    existing_tspans = [c for c in list(text_el) if _local_name(c.tag) == "tspan"]
    first_style = _first_run_style_attrs(text_el)

    first_x = text_el.get("x")
    first_y = text_el.get("y")
    if existing_tspans:
        first_x = existing_tspans[0].get("x") or first_x
        first_y = existing_tspans[0].get("y") or first_y

    # Remove all old tspans and inline text so no trailing split-title run survives.
    text_el.text = None
    for child in list(text_el):
        if _local_name(child.tag) == "tspan":
            text_el.remove(child)

    if model == "paragraphs":
        for line in lines:
            ts = ET.SubElement(text_el, _svg_tag("tspan"))
            for k, v in first_style.items():
                ts.set(k, v)
            ts.text = line
        return "updated"

    if model == "lines":
        for idx, line in enumerate(lines):
            ts = ET.SubElement(text_el, _svg_tag("tspan"))
            for k, v in first_style.items():
                ts.set(k, v)
            if idx > 0:
                ts.set("data-paragraph-line-break", "true")
            ts.text = line
        return "updated"

    # Standard SVG `<text>` authoring format.
    if len(lines) == 1 and not existing_tspans:
        text_el.text = lines[0]
        return "updated"

    for idx, line in enumerate(lines):
        ts = ET.SubElement(text_el, _svg_tag("tspan"))
        for k, v in first_style.items():
            ts.set(k, v)
        if first_x is not None:
            ts.set("x", first_x)
        if idx == 0:
            if first_y is not None and text_el.get("y") is None:
                ts.set("y", first_y)
        else:
            ts.set("dy", f"{round(line_height, 1):g}")
        ts.text = line
    return "updated"


def set_text_slots(
    svg_path: Path,
    edits: dict[str, Any],
    *,
    dry_run: bool = False,
    output_path: Path | None = None,
) -> dict[str, Any]:
    """Validate, dry-run measure, and optionally write text edits to an SVG."""
    if not isinstance(edits, dict) or not edits:
        raise SlotEditorError("--edits must be a non-empty JSON object")

    root, all_records = extract_outline(svg_path, include_readonly=True)
    parent_by_child = {child: parent for parent in root.iter() for child in parent}

    # Phase 1: Validate every key and value fail-closed before mutating anything.
    resolved_ops: list[tuple[str, TextSlotRecord, str | list[str] | None]] = []
    seen_elements: set[int] = set()
    for key, value in edits.items():
        if not isinstance(key, str) or not key.strip():
            raise SlotEditorError(f"Invalid empty slot key: {key!r}")
        rec = _find_target_record(key, all_records)
        if not rec.editable:
            raise SlotEditorError(
                f"Slot {key!r} is read-only ({rec.readonly_reason}); "
                "Master/Layout and source proxy objects cannot be edited"
            )
        if id(rec.element) in seen_elements:
            raise SlotEditorError(f"Duplicate edit targeting the same element: {key!r}")
        seen_elements.add(id(rec.element))
        if value is not None and not isinstance(value, (str, list)):
            raise SlotEditorError(
                f"Slot {key!r} value must be string, array of strings, or null"
            )
        if isinstance(value, list) and not all(isinstance(v, str) for v in value):
            raise SlotEditorError(f"Slot {key!r} array must contain only strings")
        resolved_ops.append((key, rec, value))

    # Phase 2: Measure capacity for every edit and mutate working tree.
    working_root = copy.deepcopy(root) if dry_run else root
    if dry_run:
        # Rebuild element mapping on deep copy if needed (only dry-run metrics required).
        working_parent = {child: parent for parent in working_root.iter() for child in parent}
    else:
        working_parent = parent_by_child

    results: list[dict[str, Any]] = []
    overflow_count = 0
    for key, rec, value in resolved_ops:
        if value is None:
            action = "deleted"
            fit = {
                "estimated_lines": 0,
                "max_lines": rec.fit["max_lines"],
                "estimated_max_width_px": 0.0,
                "estimated_height_px": 0.0,
                "height_margin_px": rec.bounds[3],
                "overflow_x_px": 0.0,
                "overflow_y_px": 0.0,
                "capacity_ratio": 0.0,
                "status": "deleted",
            }
            proposed_text = None
        else:
            proposed_text = "\n".join(value) if isinstance(value, list) else value
            fit = _estimate_fit(
                proposed_text,
                width=rec.bounds[2],
                height=rec.bounds[3],
                family=rec.font_family,
                size=rec.font_size,
                weight=rec.font_weight,
                spacing=rec.letter_spacing,
                line_height=rec.line_height,
            )
            action = "updated"
            if fit["status"] == "overflow":
                overflow_count += 1

        if not dry_run:
            _apply_text_value(
                rec.element,
                working_parent.get(rec.element),
                value,
                rec.line_height,
            )

        results.append({
            "key": key,
            "id": rec.slot_id,
            "selector": rec.selector,
            "action": action,
            "old_text": rec.text,
            "new_text": proposed_text,
            "bounds": {
                "x": rec.bounds[0],
                "y": rec.bounds[1],
                "w": rec.bounds[2],
                "h": rec.bounds[3],
            },
            "fit": fit,
        })

    dest = output_path or svg_path
    if not dry_run:
        dest.write_bytes(_serialize_svg(working_root))

    return {
        "schema": "ppt-master.slot-edit-result.v1",
        "file": str(dest),
        "dry_run": dry_run,
        "edited_count": len(results),
        "overflow_count": overflow_count,
        "status": "overflow" if overflow_count > 0 else "ok",
        "edits": results,
    }


def _classify_residue(text: str) -> str:
    stripped = text.strip()
    if len(stripped) <= 3 or _CHROME_TEXT_RE.match(stripped):
        return "likely_fixed_chrome"
    return "likely_placeholder"


def detect_svg_residue(
    edited_svg: Path,
    baseline_svg: Path,
) -> dict[str, Any]:
    """Compare an edited SVG against its template baseline to find residue text."""
    _, edited_slots = extract_outline(edited_svg, include_readonly=False)
    _, baseline_slots = extract_outline(baseline_svg, include_readonly=False)

    baseline_by_id = {s.element_id: s for s in baseline_slots if s.element_id}
    baseline_by_selector = {s.selector: s for s in baseline_slots}

    changed_count = 0
    unchanged_entries: list[dict[str, Any]] = []
    for slot in edited_slots:
        base = (
            baseline_by_id.get(slot.element_id)
            if slot.element_id
            else None
        ) or baseline_by_selector.get(slot.selector)
        if base is None:
            changed_count += 1
            continue
        if slot.text.strip() != base.text.strip():
            changed_count += 1
            continue
        if not slot.text.strip():
            continue
        unchanged_entries.append({
            "id": slot.slot_id,
            "selector": slot.selector,
            "order": slot.order,
            "line": slot.line_number,
            "classification": _classify_residue(slot.text),
            "text": slot.text,
        })

    # If the page itself was never modified at all (referenced passthrough),
    # unchanged text is intentional rather than residue.
    is_edited_page = changed_count > 0
    residues = unchanged_entries if is_edited_page else []
    return {
        "file": edited_svg.name,
        "path": str(edited_svg),
        "baseline": str(baseline_svg),
        "page_edited": is_edited_page,
        "changed_slots": changed_count,
        "baselined_exempt_count": len(unchanged_entries),
        "residue_count": len(residues),
        "rule": "template-text-residue",
        "severity": "warning",
        "residues": residues,
    }


def detect_workspace_residue(workspace: Path) -> dict[str, Any]:
    """Run residue detection across every edited slide in a round-trip workspace."""
    from authoring_roundtrip import (  # noqa: PLC0415
        _generate_baseline_bundle,
        _load_current_assets,
        _load_documents,
        _load_page_plan,
    )

    project_path = workspace.resolve()
    authoring_dir = project_path / "authoring-svg-flat"
    if not authoring_dir.is_dir():
        raise SlotEditorError(f"Round-trip workspace missing authoring-svg-flat/: {project_path}")

    source_root, source_proxy_dir, documents, _, _ = _load_documents(project_path, authoring_dir)
    pages, _ = _load_page_plan(project_path, authoring_dir, documents)
    _, inventory = _load_current_assets(project_path, authoring_dir, documents)
    baseline_tmp, baseline_dir, _ = _generate_baseline_bundle(
        project_path, source_root, source_proxy_dir, documents, inventory,
    )
    docs_by_slide = {doc.source_slide: doc for doc in documents.values()}
    page_reports: list[dict[str, Any]] = []
    try:
        for page in pages:
            src_doc = docs_by_slide[page.source_slide]
            report = detect_svg_residue(
                authoring_dir / page.svg_name,
                baseline_dir / src_doc.name,
            )
            report["output_page"] = page.output_index
            report["source_slide"] = page.source_slide
            page_reports.append(report)
    finally:
        baseline_tmp.cleanup()

    total_residues = sum(r["residue_count"] for r in page_reports)
    return {
        "schema": "ppt-master.template-text-residue.v1",
        "workspace": str(project_path),
        "pages_checked": len(page_reports),
        "edited_pages": sum(1 for r in page_reports if r["page_edited"]),
        "total_residues": total_residues,
        "pages": page_reports,
    }


def _print_outline_table(svg_path: Path, records: list[TextSlotRecord]) -> None:
    print(f"Slot Outline: {svg_path.name} ({len(records)} slot(s))")
    print(
        f"{'#':>2}  {'ID / Selector':<26} {'Col':<4} {'Line':>4}  "
        f"{'Size':>5}  {'Box (WxH)':<11} {'Margin':>7}  {'Flags':<12} Text"
    )
    print("-" * 108)
    for rec in records:
        flags: list[str] = []
        if rec.is_duplicate:
            flags.append("[DUPLICATE]")
        if rec.fit["status"] == "overflow":
            flags.append("[OVERFLOW]")
        if not rec.editable:
            flags.append("[READONLY]")
        box = f"{int(round(rec.bounds[2]))}x{int(round(rec.bounds[3]))}"
        margin = f"{rec.fit['height_margin_px']:+.0f}px"
        snippet = rec.text.replace("\n", " / ")
        if len(snippet) > 46:
            snippet = snippet[:43] + "..."
        line_str = str(rec.line_number) if rec.line_number is not None else "-"
        print(
            f"{rec.order:>2}  {rec.slot_id[:26]:<26} {rec.column_group:<4} {line_str:>4}  "
            f"{rec.font_size:>4.0f}px {box:<11} {margin:>7}  "
            f"{' '.join(flags):<12} {snippet}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="PPT Master text-slot outline, dry-run patcher, and template residue checker.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_outline = subparsers.add_parser("outline", help="List text slots in reading order")
    p_outline.add_argument("svg_file", help="Path to target SVG slide")
    p_outline.add_argument("--json", action="store_true", help="Emit JSON output")
    p_outline.add_argument(
        "--include-readonly",
        action="store_true",
        help="Include inherited Master/Layout and read-only slots",
    )

    p_set = subparsers.add_parser("set-text", help="Safely patch text slots by id/selector")
    p_set.add_argument("svg_file", help="Path to target SVG slide")
    edit_group = p_set.add_mutually_exclusive_group(required=True)
    edit_group.add_argument("--edits", help="Inline JSON object mapping slot id/selector -> text|list|null")
    edit_group.add_argument("--edits-file", help="Path to JSON file mapping slot id/selector -> text|list|null")
    p_set.add_argument("--dry-run", action="store_true", help="Estimate overflow without modifying SVG")
    p_set.add_argument("--output", help="Write patched SVG to a different path instead of in place")
    p_set.add_argument("--json", action="store_true", help="Emit JSON output")

    p_res = subparsers.add_parser("residue", help="Detect unchanged template placeholder text")
    p_res.add_argument("target", help="Edited SVG file or round-trip workspace directory")
    p_res.add_argument("--baseline", help="Baseline source SVG (required when target is a single SVG file)")
    p_res.add_argument("--json", action="store_true", help="Emit JSON output")

    return parser


def main(argv: list[str] | None = None) -> int:
    configure_utf8_stdio()
    require_skill_integrity()
    args = build_parser().parse_args(argv)

    try:
        if args.command == "outline":
            svg_path = Path(args.svg_file)
            if not svg_path.is_file():
                raise SlotEditorError(f"SVG file not found: {svg_path}")
            _, records = extract_outline(svg_path, include_readonly=args.include_readonly)
            if args.json:
                payload = {
                    "schema": "ppt-master.slot-outline.v1",
                    "file": str(svg_path),
                    "slot_count": len(records),
                    "slots": [r.to_dict() for r in records],
                }
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                _print_outline_table(svg_path, records)
            return 0

        if args.command == "set-text":
            svg_path = Path(args.svg_file)
            if not svg_path.is_file():
                raise SlotEditorError(f"SVG file not found: {svg_path}")
            raw_json = (
                Path(args.edits_file).read_text(encoding="utf-8")
                if args.edits_file
                else args.edits
            )
            try:
                edits = json.loads(raw_json)
            except json.JSONDecodeError as exc:
                raise SlotEditorError(f"Invalid JSON in edits payload: {exc}") from exc

            out_path = Path(args.output) if args.output else None
            report = set_text_slots(
                svg_path,
                edits,
                dry_run=args.dry_run,
                output_path=out_path,
            )
            if args.json or args.dry_run:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                print(
                    f"[OK] Patched {report['edited_count']} slot(s) in {report['file']} "
                    f"(overflow_count={report['overflow_count']})"
                )
            return 0

        if args.command == "residue":
            target = Path(args.target)
            if target.is_dir():
                report = detect_workspace_residue(target)
            else:
                if not target.is_file():
                    raise SlotEditorError(f"Target not found: {target}")
                if not args.baseline:
                    raise SlotEditorError("--baseline <source.svg> is required for single-file residue check")
                baseline = Path(args.baseline)
                if not baseline.is_file():
                    raise SlotEditorError(f"Baseline SVG not found: {baseline}")
                report = detect_svg_residue(target, baseline)

            if args.json:
                print(json.dumps(report, ensure_ascii=False, indent=2))
            else:
                if "pages" in report:
                    print(
                        f"Template Residue Check: {report['edited_pages']}/{report['pages_checked']} "
                        f"edited page(s), {report['total_residues']} warning(s)"
                    )
                    for page in report["pages"]:
                        if not page["residues"]:
                            continue
                        print(f"\n  {page['file']} (output page {page['output_page']}):")
                        for item in page["residues"]:
                            print(
                                f"    [WARN template-text-residue] ({item['classification']}) "
                                f"#{item['order']} {item['id']}: {item['text']!r}"
                            )
                else:
                    print(
                        f"Template Residue Check: {report['file']} "
                        f"(page_edited={report['page_edited']}, residues={report['residue_count']})"
                    )
                    for item in report["residues"]:
                        print(
                            f"  [WARN template-text-residue] ({item['classification']}) "
                            f"#{item['order']} {item['id']}: {item['text']!r}"
                        )
            return 0
    except SlotEditorError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
