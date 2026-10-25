#!/usr/bin/env python3
"""Focused tests for the owned document visual design contract."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts/validate_document_visual_design_contract.py"
SPEC = importlib.util.spec_from_file_location("document_visual_contract", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def qa_evidence(carrier: str, page: dict, evidence_paths: list[str]) -> dict:
    return {
        "applicable": True,
        "artifact_path": f"/tmp/example.{carrier}",
        "artifact_sha256": hashlib.sha256(carrier.encode("utf-8")).hexdigest(),
        "checked_page_ids": [page["page_id"]],
        "evidence_paths": evidence_paths,
        "title_line_checks": {page["page_id"]: page["title_line_break_lock"]},
        "all_pages_checked": True,
    }


def valid_packet() -> dict:
    page = {
        "page_id": "01",
        "archetype": "cover",
        "layout_system": "asymmetric-split",
        "title_text": "页面改对一次后规则要写清四件事",
        "density_budget": {"min": 0.25, "max": 0.65, "actual": 0.45},
        "whitespace_budget": {
            "intent": "title-safe-zone and visual anchor",
            "max_unassigned_ratio": 0.15,
            "actual_unassigned_ratio": 0.08,
        },
        "title_line_break_lock": ["页面改对一次后", "规则要写清四件事"],
        "text_safe_zone": {"left": 0.08, "top": 0.08, "right": 0.48, "bottom": 0.92},
        "visual_metaphor": "four locked rule gates",
        "assets": [{
            "type": "complete_scene",
            "purpose": "no-text visual anchor",
            "placement": "right-side anchor with title avoidance",
            "evidence_method": "rendered-page inspection",
        }],
        "editable_layers": sorted(MODULE.EDITABLE_LAYERS),
        "carrier_mappings": {
            "design_source": "HTML design source with frozen visual tokens",
            "html": "semantic document blocks",
            "pdf": "validated HTML source via Chrome print",
            "docx": "native headings, paragraphs, and tables",
            "pptx": "independent editable deck page",
        },
    }
    return {
        "schema_version": MODULE.SCHEMA,
        "owner": MODULE.OWNER,
        "visual_direction": {
            "frozen": True,
            "theme": "A16 作战手册",
            "scenario_engine": "operations",
            "visual_skin": "low-saturation field manual",
            "colors_background": "field green with brass accents",
            "main_visual_strategy": "page-specific no-text anchors",
            "chart_skin": "operational evidence cards",
            "design_source": {
                "path": "/tmp/example.html",
                "role": "design source and HTML delivery",
                "validation": "basic render check",
            },
            "carriers": ["html", "pdf", "docx", "pptx"],
        },
        "typography_layout_specification": {
            "typographic_hierarchy": "H1/H2/body/list/table/chart/caption/footer",
            "font_policy": "Noto Sans CJK SC / Noto Serif CJK SC with verified CJK coverage",
            "line_height_policy": "body 1.85 for HTML, 1.55-1.75 for PDF, native Word spacing for DOCX",
            "spacing_policy": "paragraph, section, table, chart, and note spacing are separate; no blank-line simulation",
            "grid_policy": "page safe area, content grid, card padding, and full-page background are separate layers",
            "pagination_policy": "keep title with first paragraph, repeat table headers, avoid widows/orphans and accidental blank pages",
            "carrier_typography": {
                "html": "15-16px body, h1 22-26px, mobile first",
                "pdf": "A4, 20-22mm safe area, 10.5-11.5pt body",
                "docx": "native Word styles, 10.5-11.5pt body, keepNext/widowControl/cantSplit",
                "pptx": "16:9 default, 5%-7% safe zone, 20-28pt body, editable text layers",
            },
        },
        "pptx_layout_specification": {
            "slide_size": {
                "aspect_ratio": "16:9",
                "width_in": 13.333,
                "height_in": 7.5,
                "design_pixels": "1920x1080",
            },
            "page_types": {
                "cover": {
                    "purpose": "open the deck with one topic, one subtitle, and one visual anchor",
                    "layout": "full-bleed background or split layout with large safe margins",
                    "title_rule": "main title 44-56pt, usually max two lines",
                    "body_rule": "subtitle and metadata only; no paragraph stacking",
                    "header_footer_rule": "no running header; optional footer metadata only",
                    "visual_rule": "one no-text main visual or structured graphic anchor",
                },
                "table_of_contents": {
                    "purpose": "show the deck path before entering sections",
                    "layout": "numbered section list aligned to the deck grid",
                    "title_rule": "page title 30-36pt",
                    "body_rule": "three to six section entries with short descriptors",
                    "header_footer_rule": "top identity and bottom page/footer allowed",
                    "visual_rule": "lightweight index marks instead of decorative clutter",
                },
                "section_divider": {
                    "purpose": "separate chapters and reset attention",
                    "layout": "large chapter number plus short chapter title",
                    "title_rule": "chapter title 36-48pt",
                    "body_rule": "one optional sentence for chapter scope",
                    "header_footer_rule": "footer keeps deck identity and page number",
                    "visual_rule": "single thematic field or chapter symbol",
                },
                "body": {
                    "purpose": "carry one judgment, comparison, table, process, or evidence unit",
                    "layout": "title area, body live area, optional side note or visual well",
                    "title_rule": "title 26-34pt, usually max two lines",
                    "body_rule": "body 20-28pt with compact evidence, not long document paragraphs",
                    "header_footer_rule": "consistent top/bottom running layer kept outside body live area",
                    "visual_rule": "charts, tables, cards, or diagrams remain editable",
                },
                "closing": {
                    "purpose": "close with one next action, contact boundary, or final conclusion",
                    "layout": "center or split closing statement with controlled whitespace",
                    "title_rule": "closing statement 34-44pt",
                    "body_rule": "one supporting line or next action only",
                    "header_footer_rule": "footer may retain page number or remove it by rule",
                    "visual_rule": "quiet end-state visual; no crowded recap",
                },
            },
            "header_footer_policy": "Header and footer borrow PDF running-layer discipline but stay shallow; they must not collide with slide titles, page numbers, diagrams, or body text.",
            "body_layout_policy": "The body live area uses a 5%-7% safe zone, avoids PDF paragraph density, and keeps one main judgment or content unit per slide.",
            "title_policy": "Titles have locked line breaks and role-specific sizes for cover, TOC, section, body, and closing pages.",
            "font_policy": "Use CJK-complete fonts such as Noto Sans CJK SC / Noto Serif CJK SC and keep all text editable.",
            "font_size_policy": "Cover 44-56pt; TOC 30-36pt; section 36-48pt; body title 26-34pt; body text 20-28pt; footer 8-11pt.",
            "color_theme_policy": "Use one primary text color, one low-saturation accent, and theme-bound background/visual colors with sufficient contrast.",
            "theme_policy": "The A1-A24 document theme, scenario engine, and visual skin must control structure, typography mood, rhythm, and visual language without forcing one style such as guochao.",
        },
        "cross_format_conversion": {
            "single_authoritative_output_rule": True,
            "legacy_rules_absorbed": True,
            "legacy_rules_non_authoritative": True,
            "legacy_rule_files_removed": True,
            "design_source_required": True,
            "output_formats_by_user_need": True,
            "no_parallel_format_standards": True,
            "shared_content_source": True,
            "shared_visual_contract": True,
            "design_source_artifact": {
                "path": "/tmp/example.html",
                "role": "design_source",
                "also_delivery_format": True,
                "basic_render_check": True,
            },
            "native_carrier_generation": True,
            "html_not_universal_layout_master": True,
            "pdf_from_validated_html_print_source": True,
            "docx_native_word_structure": True,
            "pptx_independent_editable_deck": True,
            "theme_skin_not_fixed_to_single_style": True,
            "conversion_principle": "Final output rule selects carriers by user need while retaining an HTML design source; HTML/PDF/DOCX/PPTX share one content source and visual contract when requested, and HTML is not the universal layout master for DOCX or PPTX.",
            "carrier_roles": {
                "html": "semantic mobile/web reading source",
                "pdf": "fixed A4 reading and print artifact",
                "docx": "native editable Word document",
                "pptx": "native editable presentation deck",
            },
        },
        "pptx_visual_enrichment": {
            "enabled_by_default": True,
            "beautification_stage": "Before native PPTX assembly, compress titles, assign page types, define the body live area, header/footer, visual well, grid, whitespace budget, hierarchy, and reading order.",
            "visual_asset_budget": {
                "cover": "one realistic no-text hero scene or visual anchor",
                "table_of_contents": "low-interference structural visual or motif",
                "section_divider": "chapter reset visual with no text",
                "body": "use realistic scene/object visuals only for slides where they clarify the judgment; normally 30%-60% of body slides",
                "closing": "quiet realistic end-state visual",
            },
            "realistic_style_policy": "Realistic visuals are selected by topic, brand, industry, audience, and scenario; no single skin such as guochao or consulting beige is global default.",
            "gpt_image_2_pipeline": {
                "vertical_owner": "gpt-image-2-ppt-expert",
                "engine": "gpt-image-2-visual-engine",
                "execution_path": "system-built-in-gpt-image-2",
                "external_or_code_fallback_allowed": False,
            },
            "image_slot_policy": "Each image slot names slide id, purpose, ratio, crop anchor, subject direction, text avoidance zone, layer order, and fallback.",
            "no_text_image_policy": "Generated images contain no title, body, data, table, chart, platform rule, brand promise, or user quote unless the user explicitly requests a locked poster-style slide.",
            "editable_layer_boundary": "Titles, body copy, data, tables, charts, shapes, masks, gradients, overlays, page numbers, and layout elements remain editable in PPTX.",
            "factual_integrity_policy": "Without real source material, use only conditional scenes or objects; never fabricate real stores, brands, orders, platform screenshots, user conversations, results, or cases.",
            "qa_policy": "After PPTX export, run PPTX -> PDF -> all-page images and inspect crop, text avoidance, contrast, factual boundary, style consistency, header/footer, editable layers, and every slide.",
        },
        "pages": [page],
        "theme_distinction": {
            "comparison_required": True,
            "color_only": False,
            "structure_distinct": True,
            "difference_axes": ["page_archetype", "layout_system", "density", "narrative_rhythm"],
        },
        "continuity": {key: False for key in MODULE.CONTINUITY_FLAGS},
        "carrier_qa": {
            "html": qa_evidence("html", page, ["html-01.png"]),
            "pdf": {
                **qa_evidence("pdf", page, [f"pdf-{index}.png" for index in range(1, 7)]),
                "page_count": 6,
                "raster_page_count": 6,
            },
            "docx": {
                **qa_evidence("docx", page, ["docx-01.png"]),
                "native_structure": True,
                "content_extractable": True,
                "pagination_protection_checked": True,
            },
            "pptx": {
                **qa_evidence("pptx", page, [f"pptx-{index}.png" for index in range(1, 10)]),
                "slide_count": 9,
                "converted_to_pdf": True,
                "pdf_page_count": 9,
                "image_page_count": 9,
                "all_pages_checked": True,
            },
        },
        "quality_target": 85,
        "quality_scores": {"html": 90, "pdf": 88, "docx": 87, "pptx": 86},
        "hard_failures": [],
    }


class ContractTests(unittest.TestCase):
    def test_specification_contains_required_contract_markers(self) -> None:
        result = MODULE.validate_spec(ROOT / "references/document-visual-design-contract.md")
        self.assertTrue(result["ok"])

    def test_valid_packet_passes(self) -> None:
        result = MODULE.validate_release_packet(valid_packet())
        self.assertEqual(result["hard_failure_count"], 0)
        self.assertEqual(result["quality_target"], 85)

    def test_design_gate_does_not_require_post_export_evidence(self) -> None:
        packet = valid_packet()
        packet.pop("carrier_qa")
        packet.pop("quality_scores")
        packet.pop("hard_failures")
        result = MODULE.validate_design_packet(packet)
        self.assertEqual(result["phase"], "design")

    def test_quality_below_85_fails(self) -> None:
        packet = valid_packet()
        packet["quality_scores"]["pptx"] = 84
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)

    def test_color_only_theme_fails(self) -> None:
        packet = valid_packet()
        packet["theme_distinction"]["color_only"] = True
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)

    def test_cross_format_conversion_contract_is_required(self) -> None:
        packet = valid_packet()
        packet.pop("cross_format_conversion")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_typography_layout_specification_is_required(self) -> None:
        packet = valid_packet()
        packet.pop("typography_layout_specification")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_typography_layout_must_cover_requested_carriers(self) -> None:
        packet = valid_packet()
        packet["typography_layout_specification"]["carrier_typography"].pop("pptx")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_layout_specification_is_required_when_pptx_requested(self) -> None:
        packet = valid_packet()
        packet.pop("pptx_layout_specification")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_layout_requires_fixed_16_9(self) -> None:
        packet = valid_packet()
        packet["pptx_layout_specification"]["slide_size"]["aspect_ratio"] = "4:3"
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_layout_requires_five_standard_page_types(self) -> None:
        packet = valid_packet()
        packet["pptx_layout_specification"]["page_types"].pop("table_of_contents")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_page_type_fields_are_required(self) -> None:
        packet = valid_packet()
        packet["pptx_layout_specification"]["page_types"]["body"]["header_footer_rule"] = ""
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_visual_enrichment_is_required_when_pptx_requested(self) -> None:
        packet = valid_packet()
        packet.pop("pptx_visual_enrichment")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_visual_enrichment_requires_gpt_image_2_pipeline(self) -> None:
        packet = valid_packet()
        packet["pptx_visual_enrichment"]["gpt_image_2_pipeline"]["engine"] = "external-image-api"
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_visual_enrichment_rejects_external_or_code_fallback(self) -> None:
        packet = valid_packet()
        packet["pptx_visual_enrichment"]["gpt_image_2_pipeline"]["external_or_code_fallback_allowed"] = True
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_pptx_visual_asset_budget_must_cover_standard_page_types(self) -> None:
        packet = valid_packet()
        packet["pptx_visual_enrichment"]["visual_asset_budget"].pop("closing")
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_html_cannot_be_universal_layout_master(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["html_not_universal_layout_master"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_output_formats_must_follow_user_need(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["output_formats_by_user_need"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_legacy_rules_cannot_remain_parallel_standards(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["legacy_rules_non_authoritative"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_legacy_rule_files_must_be_removed(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["legacy_rule_files_removed"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_design_source_is_required(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["design_source_required"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_design_source_artifact_must_have_render_check(self) -> None:
        packet = valid_packet()
        packet["cross_format_conversion"]["design_source_artifact"]["basic_render_check"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_accidental_blank_space_fails(self) -> None:
        packet = valid_packet()
        packet["pages"][0]["whitespace_budget"]["actual_unassigned_ratio"] = 0.3
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)

    def test_fragmentation_or_continuity_failure_fails(self) -> None:
        for flag in MODULE.CONTINUITY_FLAGS:
            packet = valid_packet()
            packet["continuity"][flag] = True
            with self.subTest(flag=flag), self.assertRaises(MODULE.ContractError):
                MODULE.validate_release_packet(packet)

    def test_pdf_requires_every_page_rasterized(self) -> None:
        packet = valid_packet()
        packet["carrier_qa"]["pdf"]["raster_page_count"] = 1
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)

    def test_pptx_requires_pdf_and_all_page_images(self) -> None:
        packet = valid_packet()
        packet["carrier_qa"]["pptx"]["all_pages_checked"] = False
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)

    def test_title_lock_and_editable_layers_are_required(self) -> None:
        for field in ("title_line_break_lock", "editable_layers"):
            packet = valid_packet()
            packet["pages"][0][field] = []
            with self.subTest(field=field), self.assertRaises(MODULE.ContractError):
                MODULE.validate_release_packet(packet)

    def test_title_lock_must_reconstruct_title(self) -> None:
        packet = valid_packet()
        packet["pages"][0]["title_text"] = "different title"
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_safe_zone_must_use_valid_normalized_bounds(self) -> None:
        packet = valid_packet()
        packet["pages"][0]["text_safe_zone"]["left"] = 0.9
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_design_packet(packet)

    def test_release_evidence_and_observed_title_lines_are_required(self) -> None:
        for field in ("artifact_sha256", "checked_page_ids", "evidence_paths", "title_line_checks"):
            packet = valid_packet()
            packet["carrier_qa"]["html"].pop(field)
            with self.subTest(field=field), self.assertRaises(MODULE.ContractError):
                MODULE.validate_release_packet(packet)

    def test_release_title_line_observation_must_match_lock(self) -> None:
        packet = valid_packet()
        packet["carrier_qa"]["pptx"]["title_line_checks"]["01"] = ["unexpected reflow"]
        with self.assertRaises(MODULE.ContractError):
            MODULE.validate_release_packet(packet)


if __name__ == "__main__":
    unittest.main()
