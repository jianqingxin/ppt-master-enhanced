#!/usr/bin/env python3
"""Regression and unit tests for slot_editor.py, --full-output, and residue checks."""

from __future__ import annotations

import json
import socket
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from slot_editor import (  # noqa: E402
    SlotEditorError,
    detect_svg_residue,
    extract_outline,
    set_text_slots,
)


SAMPLE_SLIDE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">
  <g data-pptx-layer="master" data-pptx-source-ref="master:title_bg">
    <text id="master_brand" x="60" y="40" font-family="Arial" font-size="14" fill="#666666">ACME CORP</text>
  </g>
  <g data-pptx-source-proxy="native-restore">
    <text id="proxy_label" x="900" y="40" font-family="Arial" font-size="14" fill="#666666">SmartArt Proxy</text>
  </g>
  <g data-pptx-bounds="60 70 1160 60">
    <text id="slide_title" x="60" y="110" font-family="Microsoft YaHei" font-size="36" font-weight="bold" fill="#1A1A2E">
      <tspan x="60" y="110" font-family="Microsoft YaHei" font-size="36" font-weight="bold" fill="#1A1A2E">Quarterly </tspan>
      <tspan font-size="36" fill="#C00000">Trailing Split</tspan>
    </text>
  </g>
  <g data-pptx-bounds="600 200 500 120">
    <text id="card_right_title" x="600" y="232" font-family="Microsoft YaHei" font-size="24" fill="#1A1A2E">Placeholder Title</text>
  </g>
  <g data-pptx-bounds="60 200 480 120">
    <text id="card_left_title" x="60" y="232" font-family="Microsoft YaHei" font-size="24" fill="#1A1A2E">Placeholder Title</text>
  </g>
  <g data-pptx-bounds="60 340 480 90">
    <text id="card_left_body" x="60" y="366" data-pptx-text-model="paragraphs" font-family="Microsoft YaHei" font-size="18" fill="#333333">
      <tspan font-family="Microsoft YaHei" font-size="18" fill="#333333">Original paragraph one</tspan>
      <tspan font-family="Microsoft YaHei" font-size="18" fill="#333333">Original paragraph two</tspan>
    </text>
  </g>
  <g data-pptx-bounds="60 660 200 30">
    <text id="footer_year" x="60" y="680" font-family="Arial" font-size="14" fill="#888888">2026</text>
  </g>
</svg>
"""


class SlotEditorAndUpgradesTests(unittest.TestCase):
    def test_outline_reading_order_duplicates_and_readonly_filter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "slide_01.svg"
            svg_path.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")

            _, records = extract_outline(svg_path, include_readonly=False)
            ids = [r.element_id for r in records]
            # Master layer and proxy text must be excluded by default.
            self.assertNotIn("master_brand", ids)
            self.assertNotIn("proxy_label", ids)
            # Reading order: top title -> left card -> right card -> left body -> footer.
            self.assertEqual(
                ids,
                [
                    "slide_title",
                    "card_left_title",
                    "card_right_title",
                    "card_left_body",
                    "footer_year",
                ],
            )
            by_id = {r.element_id: r for r in records}
            self.assertTrue(by_id["card_left_title"].is_duplicate)
            self.assertTrue(by_id["card_right_title"].is_duplicate)
            self.assertFalse(by_id["slide_title"].is_duplicate)
            # Left column slots share a column group distinct from right column.
            self.assertEqual(by_id["card_left_title"].column_group, by_id["card_left_body"].column_group)
            self.assertNotEqual(by_id["card_left_title"].column_group, by_id["card_right_title"].column_group)

    def test_set_text_dry_run_overflow_and_clean_apply(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "slide_01.svg"
            svg_path.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")
            before_bytes = svg_path.read_bytes()

            # Dry run detects overflow without modifying the file.
            long_copy = "这是一段非常非常长的测试文案用于验证文本框容量预估是否能够稳定检测垂直与水平溢出。" * 8
            dry_report = set_text_slots(
                svg_path,
                {"card_left_body": long_copy},
                dry_run=True,
            )
            self.assertTrue(dry_report["dry_run"])
            self.assertEqual(dry_report["status"], "overflow")
            self.assertEqual(dry_report["overflow_count"], 1)
            self.assertEqual(svg_path.read_bytes(), before_bytes)

            # Real write preserves first-run style, drops stale trailing tspan, and deletes null slot.
            apply_report = set_text_slots(
                svg_path,
                {
                    "slide_title": "Q4 Operating Review",
                    "card_left_body": ["First revised line", "Second revised line"],
                    "card_right_title": None,
                },
                dry_run=False,
            )
            self.assertEqual(apply_report["status"], "ok")
            self.assertEqual(apply_report["edited_count"], 3)

            updated_root = ET.fromstring(svg_path.read_text(encoding="utf-8"))
            title_el = next(el for el in updated_root.iter() if el.get("id") == "slide_title")
            title_tspans = [c for c in title_el if c.tag.endswith("tspan")]
            self.assertEqual(len(title_tspans), 1)
            self.assertEqual(title_tspans[0].text, "Q4 Operating Review")
            self.assertEqual(title_tspans[0].get("fill"), "#1A1A2E")
            self.assertEqual(title_tspans[0].get("font-weight"), "bold")
            self.assertNotIn("Trailing Split", "".join(title_el.itertext()))

            body_el = next(el for el in updated_root.iter() if el.get("id") == "card_left_body")
            body_tspans = [c for c in body_el if c.tag.endswith("tspan")]
            self.assertEqual([t.text for t in body_tspans], ["First revised line", "Second revised line"])
            self.assertEqual(body_tspans[0].get("font-size"), "18")

            all_ids = {el.get("id") for el in updated_root.iter() if el.get("id")}
            self.assertNotIn("card_right_title", all_ids)

    def test_set_text_fail_closed_guards(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "slide_01.svg"
            svg_path.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")

            with self.assertRaises(SlotEditorError):
                set_text_slots(svg_path, {"nonexistent_id": "Hello"})

            with self.assertRaises(SlotEditorError):
                set_text_slots(svg_path, {"master_brand": "Hacked"})

            with self.assertRaises(SlotEditorError):
                set_text_slots(svg_path, {"proxy_label": "Hacked"})

    def test_residue_detection_on_passthrough_vs_edited_slide(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base_svg = Path(tmp) / "base.svg"
            edited_svg = Path(tmp) / "edited.svg"
            base_svg.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")
            edited_svg.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")

            # Unedited page -> 0 residue warnings.
            unchanged_report = detect_svg_residue(edited_svg, base_svg)
            self.assertFalse(unchanged_report["page_edited"])
            self.assertEqual(unchanged_report["residue_count"], 0)

            # Edit only the title -> remaining placeholders are flagged as residue.
            set_text_slots(edited_svg, {"slide_title": "Brand New Title"})
            edited_report = detect_svg_residue(edited_svg, base_svg)
            self.assertTrue(edited_report["page_edited"])
            self.assertEqual(edited_report["changed_slots"], 1)
            residue_by_id = {item["id"]: item for item in edited_report["residues"]}
            self.assertIn("card_left_title", residue_by_id)
            self.assertEqual(residue_by_id["card_left_title"]["classification"], "likely_placeholder")
            self.assertIn("footer_year", residue_by_id)
            self.assertEqual(residue_by_id["footer_year"]["classification"], "likely_fixed_chrome")

    def test_svg_quality_checker_full_output_compact_stdout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            svg_path = Path(tmp) / "01_slide.svg"
            svg_path.write_text(SAMPLE_SLIDE_SVG, encoding="utf-8")
            report_path = Path(tmp) / "full_diag.json"

            proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "svg_quality_checker.py"),
                    str(svg_path),
                    "--full-output",
                    str(report_path),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertIn("[COMPACT-DIAGNOSTICS]", proc.stdout)
            self.assertIn("[REPORT] Full diagnostics written to:", proc.stdout)
            self.assertTrue(report_path.is_file())
            payload = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual(payload["schema"], "ppt-master.svg-quality-report.v1")
            self.assertEqual(len(payload["files"]), 1)

    def test_attribution_guard_passes(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS_DIR / "attribution_guard.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_live_watch_start_and_shutdown_headless(self) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(("127.0.0.1", 0))
            free_port = sock.getsockname()[1]

        with tempfile.TemporaryDirectory() as tmp:
            project_dir = Path(tmp) / "demo_project"
            (project_dir / "svg_output").mkdir(parents=True)
            (project_dir / "svg_output" / "01_cover.svg").write_text(
                SAMPLE_SLIDE_SVG, encoding="utf-8",
            )
            start_proc = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPTS_DIR / "live_watch.py"),
                    str(project_dir),
                    "--port",
                    str(free_port),
                    "--no-browser",
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            try:
                self.assertEqual(start_proc.returncode, 0, start_proc.stderr + start_proc.stdout)
                payload = json.loads(start_proc.stdout)
                self.assertEqual(payload["schema"], "ppt-master.live-watch.v1")
                self.assertEqual(payload["url"], f"http://127.0.0.1:{free_port}")
                self.assertFalse(payload["window_opened"])
            finally:
                stop_proc = subprocess.run(
                    [
                        sys.executable,
                        str(SCRIPTS_DIR / "live_watch.py"),
                        str(project_dir),
                        "--shutdown",
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(stop_proc.returncode, 0, stop_proc.stderr + stop_proc.stdout)

    def test_prompt_refinement_gate_reference_exists(self) -> None:
        skill_root = SCRIPTS_DIR.parent
        gate_doc = skill_root / "references" / "prompt-refinement-gate.md"
        self.assertTrue(gate_doc.is_file())
        gate_text = gate_doc.read_text(encoding="utf-8")
        # Must not force Gemini / mislabel Gemini 4 Argon as an image model.
        self.assertNotIn("Gemini 4 Argon", gate_text)
        self.assertIn("host-native", gate_text)
        self.assertIn("scripts/image_source.py", gate_text)
        self.assertIn("scripts/image_gen.py", gate_text)
        self.assertIn("Pro", gate_text)
        self.assertIn("Balanced", gate_text)
        self.assertIn("Fast", gate_text)
        self.assertIn("Visual Preview & User Selection Gate", gate_text)
        self.assertIn("humanizer-zh", gate_text)
        skill_md = (skill_root / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("Gemini 4 Argon", skill_md)
        self.assertIn("references/prompt-refinement-gate.md", skill_md)
        self.assertIn("scripts/live_watch.py", skill_md)
        self.assertIn("scripts/image_source.py", skill_md)

    def test_image_source_detect_vendor_neutral_and_secret_safe(self) -> None:
        from image_source import detect_available_sources

        fake_secret = "sk-super-secret-value-do-not-leak"
        report = detect_available_sources(
            env_override={
                "IMAGE_BACKEND": "openai",
                "OPENAI_API_KEY": fake_secret,
                "QWEN_API_KEY": "qwen-secret",
                "BFL_API_KEY": "bfl-secret",
            }
        )
        self.assertFalse(report["vendor_lock"])
        self.assertNotIn(fake_secret, json.dumps(report))
        api_info = report["modes"]["option_b_external"]["subpaths"]["api"]
        self.assertEqual(api_info["explicit_image_backend"], "openai")
        backends = {item["backend"] for item in api_info["configured_backends"]}
        self.assertEqual(backends, {"openai", "qwen", "bfl"})
        self.assertEqual(
            report["modes"]["option_a_host_native"]["path_value"],
            "host-native",
        )
        self.assertEqual(
            report["modes"]["option_b_external"]["subpaths"]["manual"]["path_value"],
            "manual",
        )

    def test_image_source_sync_external_studio_assets(self) -> None:
        from image_source import sync_external_images

        with tempfile.TemporaryDirectory() as tmp:
            project_dir = Path(tmp) / "flow_demo"
            images_dir = project_dir / "images"
            images_dir.mkdir(parents=True)
            manifest_path = images_dir / "image_prompts.json"
            manifest_data = {
                "project": "flow_demo",
                "items": [
                    {
                        "filename": "01_cover.png",
                        "purpose": "Cover hero",
                        "aspect_ratio": "16:9",
                        "prompt": "Minimalist ceramic vase on dark walnut desk",
                        "status": "Pending",
                    },
                    {
                        "filename": "02_detail.png",
                        "purpose": "Macro glaze",
                        "aspect_ratio": "4:3",
                        "prompt": "Macro glaze crackle texture",
                        "status": "Pending",
                    },
                ],
            }
            manifest_path.write_text(
                json.dumps(manifest_data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            # Simulate user saving a .jpg from Google Flow / Midjourney for a .png slot.
            (images_dir / "01_cover.jpg").write_bytes(b"\xff\xd8\xff\xe0fake-jpeg")

            first_sync = sync_external_images(project_dir)
            self.assertFalse(first_sync["all_ready"])
            self.assertEqual(first_sync["ready_count"], 1)
            self.assertEqual(first_sync["missing_count"], 1)
            self.assertEqual(first_sync["updated_count"], 1)
            self.assertEqual(first_sync["missing"][0]["filename"], "02_detail.png")
            self.assertTrue((images_dir / "image_prompts.md").is_file())

            updated_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(updated_manifest["items"][0]["filename"], "01_cover.jpg")
            self.assertEqual(updated_manifest["items"][0]["status"], "Generated")
            self.assertEqual(updated_manifest["items"][1]["status"], "Pending")

            # Drop second image and re-sync -> all_ready True.
            (images_dir / "02_detail.png").write_bytes(b"\x89PNG\r\n\x1a\nfake-png")
            second_sync = sync_external_images(project_dir)
            self.assertTrue(second_sync["all_ready"])
            self.assertEqual(second_sync["ready_count"], 2)
            self.assertEqual(second_sync["missing_count"], 0)

    def test_signature_mechanisms_subskill_and_one_mechanism_guard(self) -> None:
        skill_root = SCRIPTS_DIR.parent
        subskill_dir = skill_root / "skills" / "ppt-signature-mechanisms"
        subskill_md = subskill_dir / "SKILL.md"
        catalog_md = subskill_dir / "references" / "mechanisms-catalog.md"
        kit_script = subskill_dir / "scripts" / "mechanism_kit.py"

        self.assertTrue(subskill_md.is_file())
        self.assertTrue(catalog_md.is_file())
        self.assertTrue(kit_script.is_file())
        self.assertIn("name: ppt-signature-mechanisms", subskill_md.read_text(encoding="utf-8"))

        # List returns all 8 curated mechanisms.
        list_proc = subprocess.run(
            [sys.executable, str(kit_script), "list", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(list_proc.returncode, 0, list_proc.stderr)
        list_payload = json.loads(list_proc.stdout)
        self.assertEqual(len(list_payload["items"]), 8)

        # Recommend handles Chinese scene aliases cleanly.
        rec_proc = subprocess.run(
            [sys.executable, str(kit_script), "recommend", "--scene", "文化", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(rec_proc.returncode, 0, rec_proc.stderr)
        rec_payload = json.loads(rec_proc.stdout)
        self.assertEqual(rec_payload["canonical_scene"], "culture")
        self.assertEqual(rec_payload["max_allowed_per_deck"], 1)
        rec_ids = {item["id"] for item in rec_payload["recommended"]}
        self.assertIn("cutout-hero", rec_ids)
        self.assertIn("drawer-tabs", rec_payload["avoid"])

        # Scaffold produces a palette-locked Morph naming block.
        scaf_proc = subprocess.run(
            [
                sys.executable,
                str(kit_script),
                "scaffold",
                "orbital-toc",
                "--palette-bg",
                "#F6F4EF",
                "--palette-accent",
                "#4F7B82",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(scaf_proc.returncode, 0, scaf_proc.stderr)
        scaf_payload = json.loads(scaf_proc.stdout)
        self.assertIn("!!orbital_ring", scaf_payload["brief_markdown"])
        self.assertIn("#4F7B82", scaf_payload["brief_markdown"])

        # One-Mechanism Rule: 1 valid passes, 2 valid fails closed (exit 2).
        ok_val = subprocess.run(
            [sys.executable, str(kit_script), "validate-selection", "orbital-toc", "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(ok_val.returncode, 0, ok_val.stderr)
        self.assertTrue(json.loads(ok_val.stdout)["valid"])

        medley_val = subprocess.run(
            [
                sys.executable,
                str(kit_script),
                "validate-selection",
                "orbital-toc",
                "spotlight-focus",
                "--json",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(medley_val.returncode, 2)
        self.assertFalse(json.loads(medley_val.stdout)["valid"])


if __name__ == "__main__":
    unittest.main()
