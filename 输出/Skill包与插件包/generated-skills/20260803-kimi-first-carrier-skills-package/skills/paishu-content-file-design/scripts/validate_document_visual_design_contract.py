#!/usr/bin/env python3
"""Validate the PAISHU document visual design contract and frozen packets."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


SCHEMA = "paishu-content-file-design/document-visual-design-contract-v1"
OWNER = "paishu-content-file-design"
CARRIERS = {"html", "pdf", "docx", "pptx"}
CONTINUITY_FLAGS = {
    "sentence_fragmentation",
    "paragraph_fragmentation",
    "page_continuity_failure",
    "accidental_blank_space",
}
EDITABLE_LAYERS = {
    "title",
    "body",
    "data",
    "tables",
    "charts",
    "shapes",
    "masks",
    "gradients",
    "overlays",
    "page_number",
}
PAGE_FIELDS = {
    "page_id",
    "archetype",
    "layout_system",
    "title_text",
    "density_budget",
    "whitespace_budget",
    "title_line_break_lock",
    "text_safe_zone",
    "visual_metaphor",
    "assets",
    "editable_layers",
    "carrier_mappings",
}
PPTX_PAGE_TYPES = {
    "cover",
    "table_of_contents",
    "section_divider",
    "body",
    "closing",
}
PPTX_PAGE_TYPE_FIELDS = {
    "purpose",
    "layout",
    "title_rule",
    "body_rule",
    "header_footer_rule",
    "visual_rule",
}
SPEC_MARKERS = {
    SCHEMA,
    "Final Output Rule Authority",
    "final-output-rule.md",
    "Visual Direction Freeze",
    "Cross-Format Conversion Contract",
    "Typography And Layout Specification",
    "typography_layout_specification",
    "typographic_hierarchy",
    "font_policy",
    "line_height_policy",
    "spacing_policy",
    "grid_policy",
    "pagination_policy",
    "carrier_typography",
    "PPTX Standard Layout Specification",
    "pptx_layout_specification",
    "PPTX Visual Enrichment Specification",
    "pptx_visual_enrichment",
    "beautification_stage",
    "visual_asset_budget",
    "realistic_style_policy",
    "gpt_image_2_pipeline",
    "image_slot_policy",
    "no_text_image_policy",
    "editable_layer_boundary",
    "factual_integrity_policy",
    "slide_size",
    "13.333 × 7.5",
    "1920 × 1080",
    "page_types",
    "cover",
    "table_of_contents",
    "section_divider",
    "closing",
    "header_footer_policy",
    "body_layout_policy",
    "title_policy",
    "font_size_policy",
    "color_theme_policy",
    "theme_policy",
    "Page Archetype And Layout System",
    "Density And Whitespace Budget",
    "Title Line-Break Lock",
    "Text Safe Zones And Editable Layers",
    "Visual Metaphor And Asset Contract",
    "Carrier Mapping",
    "cross_format_conversion",
    "single_authoritative_output_rule",
    "legacy_rules_absorbed",
    "legacy_rules_non_authoritative",
    "legacy_rule_files_removed",
    "design_source_required",
    "design_source_artifact",
    "output_formats_by_user_need",
    "no_parallel_format_standards",
    "html_not_universal_layout_master",
    "native_carrier_generation",
    "color_only_theme",
    "accidental_blank_space",
    "sentence_fragmentation",
    "paragraph_fragmentation",
    "page_continuity_failure",
    "PPTX -> PDF -> all-page images",
    "quality_target",
    "hard_failures",
    "validate-design",
    "validate-release",
    "artifact_sha256",
    "checked_page_ids",
    "title_line_checks",
}
CONVERSION_CONTRACT_FLAGS = {
    "single_authoritative_output_rule",
    "legacy_rules_absorbed",
    "legacy_rules_non_authoritative",
    "legacy_rule_files_removed",
    "design_source_required",
    "output_formats_by_user_need",
    "no_parallel_format_standards",
    "shared_content_source",
    "shared_visual_contract",
    "native_carrier_generation",
    "html_not_universal_layout_master",
    "pdf_from_validated_html_print_source",
    "docx_native_word_structure",
    "pptx_independent_editable_deck",
    "theme_skin_not_fixed_to_single_style",
}


class ContractError(RuntimeError):
    """The specification or packet violates the owned contract."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ContractError(message)


def nonempty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def finite_number(value: Any) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def normalized_text(value: str) -> str:
    return "".join(value.split())


def sha256_string(value: Any) -> bool:
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read JSON packet: {exc}") from exc


def validate_spec(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"cannot read contract specification: {exc}") from exc
    missing = sorted(marker for marker in SPEC_MARKERS if marker not in text)
    require(not missing, f"contract specification markers are missing: {missing}")
    return {"ok": True, "schema_version": SCHEMA, "marker_count": len(SPEC_MARKERS)}


def validate_ratio_budget(value: Any, label: str) -> None:
    require(isinstance(value, dict), f"{label} must be an object")
    for field in ("min", "max", "actual"):
        require(finite_number(value.get(field)), f"{label}.{field} must be finite")
        require(0 <= value[field] <= 1, f"{label}.{field} must be between 0 and 1")
    require(value["min"] <= value["actual"] <= value["max"], f"{label}.actual is outside the frozen budget")


def validate_whitespace_budget(value: Any, label: str) -> None:
    require(isinstance(value, dict), f"{label} must be an object")
    require(nonempty_string(value.get("intent")), f"{label}.intent is required")
    for field in ("max_unassigned_ratio", "actual_unassigned_ratio"):
        require(finite_number(value.get(field)), f"{label}.{field} must be finite")
        require(0 <= value[field] <= 1, f"{label}.{field} must be between 0 and 1")
    require(
        value["actual_unassigned_ratio"] <= value["max_unassigned_ratio"],
        f"{label} exceeds the frozen unassigned-space budget",
    )


def validate_safe_zone(value: Any, label: str) -> None:
    require(isinstance(value, dict), f"{label} must be an object")
    require(set(value) == {"left", "top", "right", "bottom"}, f"{label} must contain normalized bounds")
    for field in ("left", "top", "right", "bottom"):
        require(finite_number(value[field]) and 0 <= value[field] <= 1, f"{label}.{field} must be between 0 and 1")
    require(value["left"] < value["right"], f"{label} left/right bounds are invalid")
    require(value["top"] < value["bottom"], f"{label} top/bottom bounds are invalid")


def validate_assets(value: Any, label: str) -> None:
    require(isinstance(value, list) and value, f"{label} must be non-empty")
    required = {"type", "purpose", "placement", "evidence_method"}
    for index, asset in enumerate(value):
        asset_label = f"{label}[{index}]"
        require(isinstance(asset, dict), f"{asset_label} must be an object")
        require(required <= set(asset), f"{asset_label} is missing fields: {sorted(required - set(asset))}")
        require(all(nonempty_string(asset[field]) for field in required), f"{asset_label} contains an empty field")


def validate_cross_format_conversion(value: Any, carriers: list[str]) -> None:
    require(isinstance(value, dict), "cross_format_conversion must be an object")
    missing_flags = sorted(CONVERSION_CONTRACT_FLAGS - set(value))
    require(not missing_flags, f"cross_format_conversion is missing fields: {missing_flags}")
    for field in sorted(CONVERSION_CONTRACT_FLAGS):
        require(value[field] is True, f"cross_format_conversion.{field} must be true")
    design_source = value.get("design_source_artifact")
    require(isinstance(design_source, dict), "cross_format_conversion.design_source_artifact must be an object")
    for field in ("path", "role"):
        require(nonempty_string(design_source.get(field)), f"cross_format_conversion.design_source_artifact.{field} is required")
    require(
        isinstance(design_source.get("also_delivery_format"), bool),
        "cross_format_conversion.design_source_artifact.also_delivery_format must be boolean",
    )
    require(
        design_source.get("basic_render_check") is True,
        "cross_format_conversion.design_source_artifact.basic_render_check must be true",
    )
    require(nonempty_string(value.get("conversion_principle")), "cross_format_conversion.conversion_principle is required")
    require(
        "HTML" in value["conversion_principle"]
        and "DOCX" in value["conversion_principle"]
        and "PPTX" in value["conversion_principle"],
        "cross_format_conversion.conversion_principle must name HTML, DOCX, and PPTX boundaries",
    )
    carrier_roles = value.get("carrier_roles")
    require(isinstance(carrier_roles, dict), "cross_format_conversion.carrier_roles must be an object")
    require(set(carriers) <= set(carrier_roles), "cross_format_conversion.carrier_roles must cover every requested carrier")
    for carrier in carriers:
        require(nonempty_string(carrier_roles.get(carrier)), f"cross_format_conversion.carrier_roles.{carrier} is required")


def validate_typography_layout_specification(value: Any, carriers: list[str]) -> None:
    require(isinstance(value, dict), "typography_layout_specification must be an object")
    required = {
        "typographic_hierarchy",
        "font_policy",
        "line_height_policy",
        "spacing_policy",
        "grid_policy",
        "pagination_policy",
        "carrier_typography",
    }
    missing = sorted(required - set(value))
    require(not missing, f"typography_layout_specification is missing fields: {missing}")
    for field in sorted(required - {"carrier_typography"}):
        require(nonempty_string(value.get(field)), f"typography_layout_specification.{field} is required")
    carrier_typography = value.get("carrier_typography")
    require(isinstance(carrier_typography, dict), "typography_layout_specification.carrier_typography must be an object")
    require(set(carriers) <= set(carrier_typography), "typography_layout_specification.carrier_typography must cover every requested carrier")
    for carrier in carriers:
        require(
            nonempty_string(carrier_typography.get(carrier)),
            f"typography_layout_specification.carrier_typography.{carrier} is required",
        )


def validate_pptx_layout_specification(value: Any, carriers: list[str]) -> None:
    if "pptx" not in carriers:
        return
    require(isinstance(value, dict), "pptx_layout_specification must be an object when pptx is requested")
    required = {
        "slide_size",
        "page_types",
        "header_footer_policy",
        "body_layout_policy",
        "title_policy",
        "font_policy",
        "font_size_policy",
        "color_theme_policy",
        "theme_policy",
    }
    missing = sorted(required - set(value))
    require(not missing, f"pptx_layout_specification is missing fields: {missing}")

    slide_size = value.get("slide_size")
    require(isinstance(slide_size, dict), "pptx_layout_specification.slide_size must be an object")
    require(slide_size.get("aspect_ratio") == "16:9", "pptx_layout_specification.slide_size.aspect_ratio must be 16:9")
    require(finite_number(slide_size.get("width_in")), "pptx_layout_specification.slide_size.width_in must be finite")
    require(finite_number(slide_size.get("height_in")), "pptx_layout_specification.slide_size.height_in must be finite")
    require(slide_size["width_in"] > 0 and slide_size["height_in"] > 0, "pptx_layout_specification.slide_size dimensions must be positive")
    require(
        abs((slide_size["width_in"] / slide_size["height_in"]) - (16 / 9)) <= 0.02,
        "pptx_layout_specification.slide_size dimensions must match 16:9",
    )
    require(
        nonempty_string(slide_size.get("design_pixels")) and "1920" in slide_size["design_pixels"] and "1080" in slide_size["design_pixels"],
        "pptx_layout_specification.slide_size.design_pixels must name 1920x1080 or equivalent",
    )

    page_types = value.get("page_types")
    require(isinstance(page_types, dict), "pptx_layout_specification.page_types must be an object")
    missing_types = sorted(PPTX_PAGE_TYPES - set(page_types))
    require(not missing_types, f"pptx_layout_specification.page_types is missing standard pages: {missing_types}")
    for page_type in sorted(PPTX_PAGE_TYPES):
        page_type_value = page_types[page_type]
        require(isinstance(page_type_value, dict), f"pptx_layout_specification.page_types.{page_type} must be an object")
        missing_fields = sorted(PPTX_PAGE_TYPE_FIELDS - set(page_type_value))
        require(
            not missing_fields,
            f"pptx_layout_specification.page_types.{page_type} is missing fields: {missing_fields}",
        )
        for field in sorted(PPTX_PAGE_TYPE_FIELDS):
            require(
                nonempty_string(page_type_value.get(field)),
                f"pptx_layout_specification.page_types.{page_type}.{field} is required",
            )

    for field in sorted(required - {"slide_size", "page_types"}):
        require(nonempty_string(value.get(field)), f"pptx_layout_specification.{field} is required")


def validate_pptx_visual_enrichment(value: Any, carriers: list[str]) -> None:
    if "pptx" not in carriers:
        return
    require(isinstance(value, dict), "pptx_visual_enrichment must be an object when pptx is requested")
    required = {
        "enabled_by_default",
        "beautification_stage",
        "visual_asset_budget",
        "realistic_style_policy",
        "gpt_image_2_pipeline",
        "image_slot_policy",
        "no_text_image_policy",
        "editable_layer_boundary",
        "factual_integrity_policy",
        "qa_policy",
    }
    missing = sorted(required - set(value))
    require(not missing, f"pptx_visual_enrichment is missing fields: {missing}")
    require(value.get("enabled_by_default") is True, "pptx_visual_enrichment.enabled_by_default must be true")
    for field in sorted(required - {"enabled_by_default", "visual_asset_budget", "gpt_image_2_pipeline"}):
        require(nonempty_string(value.get(field)), f"pptx_visual_enrichment.{field} is required")

    budget = value.get("visual_asset_budget")
    require(isinstance(budget, dict), "pptx_visual_enrichment.visual_asset_budget must be an object")
    missing_types = sorted(PPTX_PAGE_TYPES - set(budget))
    require(not missing_types, f"pptx_visual_enrichment.visual_asset_budget is missing standard pages: {missing_types}")
    for page_type in sorted(PPTX_PAGE_TYPES):
        require(nonempty_string(budget.get(page_type)), f"pptx_visual_enrichment.visual_asset_budget.{page_type} is required")

    pipeline = value.get("gpt_image_2_pipeline")
    require(isinstance(pipeline, dict), "pptx_visual_enrichment.gpt_image_2_pipeline must be an object")
    require(
        pipeline.get("vertical_owner") == "gpt-image-2-ppt-expert",
        "pptx_visual_enrichment.gpt_image_2_pipeline.vertical_owner must be gpt-image-2-ppt-expert",
    )
    require(
        pipeline.get("engine") == "gpt-image-2-visual-engine",
        "pptx_visual_enrichment.gpt_image_2_pipeline.engine must be gpt-image-2-visual-engine",
    )
    require(
        pipeline.get("execution_path") == "system-built-in-gpt-image-2",
        "pptx_visual_enrichment.gpt_image_2_pipeline.execution_path must be system-built-in-gpt-image-2",
    )
    require(
        pipeline.get("external_or_code_fallback_allowed") is False,
        "pptx_visual_enrichment.gpt_image_2_pipeline.external_or_code_fallback_allowed must be false",
    )


def validate_page(page: Any, index: int, carriers: list[str]) -> None:
    label = f"pages[{index}]"
    require(isinstance(page, dict), f"{label} must be an object")
    require(PAGE_FIELDS <= set(page), f"{label} is missing fields: {sorted(PAGE_FIELDS - set(page))}")
    for field in ("page_id", "archetype", "layout_system", "title_text", "visual_metaphor"):
        require(nonempty_string(page.get(field)), f"{label}.{field} is required")
    validate_ratio_budget(page["density_budget"], f"{label}.density_budget")
    validate_whitespace_budget(page["whitespace_budget"], f"{label}.whitespace_budget")
    title_lock = page["title_line_break_lock"]
    require(isinstance(title_lock, list) and title_lock, f"{label}.title_line_break_lock must be non-empty")
    require(all(nonempty_string(line) for line in title_lock), f"{label}.title_line_break_lock contains an empty line")
    require(normalized_text("".join(title_lock)) == normalized_text(page["title_text"]), f"{label}.title_line_break_lock does not reconstruct title_text")
    validate_safe_zone(page["text_safe_zone"], f"{label}.text_safe_zone")
    validate_assets(page["assets"], f"{label}.assets")
    layers = page["editable_layers"]
    require(isinstance(layers, list), f"{label}.editable_layers must be a list")
    require(EDITABLE_LAYERS <= set(layers), f"{label}.editable_layers is incomplete")
    mappings = page["carrier_mappings"]
    require(isinstance(mappings, dict), f"{label}.carrier_mappings must be an object")
    required_mappings = set(carriers) | {"design_source"}
    require(required_mappings <= set(mappings), f"{label}.carrier_mappings must cover design_source and every requested carrier")
    require(all(nonempty_string(mappings[item]) for item in required_mappings), f"{label}.carrier_mappings contains an empty mapping")


def validate_carrier_qa(carrier: str, qa: Any, pages: list[dict[str, Any]]) -> None:
    require(isinstance(qa, dict), f"carrier_qa.{carrier} must be an object")
    require(qa.get("applicable") is True, f"carrier_qa.{carrier}.applicable must be true")
    require(nonempty_string(qa.get("artifact_path")), f"carrier_qa.{carrier}.artifact_path is required")
    require(sha256_string(qa.get("artifact_sha256")), f"carrier_qa.{carrier}.artifact_sha256 must be a lowercase SHA-256")
    page_ids = [page["page_id"] for page in pages]
    require(len(page_ids) == len(set(page_ids)), "page_id values must be unique")
    checked_page_ids = qa.get("checked_page_ids")
    require(isinstance(checked_page_ids, list) and checked_page_ids == page_ids, f"carrier_qa.{carrier}.checked_page_ids must cover every page in order")
    evidence_paths = qa.get("evidence_paths")
    require(isinstance(evidence_paths, list) and len(evidence_paths) >= len(page_ids), f"carrier_qa.{carrier}.evidence_paths must cover every page")
    require(all(nonempty_string(path) for path in evidence_paths), f"carrier_qa.{carrier}.evidence_paths contains an empty path")
    line_checks = qa.get("title_line_checks")
    require(isinstance(line_checks, dict) and set(line_checks) == set(page_ids), f"carrier_qa.{carrier}.title_line_checks must cover every page")
    for page in pages:
        require(line_checks[page["page_id"]] == page["title_line_break_lock"], f"carrier_qa.{carrier} title line lock mismatch for {page['page_id']}")
    if carrier == "html":
        require(qa.get("all_pages_checked") is True, "HTML all-page QA is required")
    elif carrier == "pdf":
        page_count = qa.get("page_count")
        raster_count = qa.get("raster_page_count")
        require(isinstance(page_count, int) and page_count > 0, "PDF page_count must be positive")
        require(qa.get("all_pages_checked") is True, "PDF per-page QA is required")
        require(raster_count == page_count == len(evidence_paths), "PDF raster QA must cover every page")
    elif carrier == "docx":
        require(qa.get("native_structure") is True, "DOCX native structure is required")
        require(qa.get("content_extractable") is True, "DOCX content must be extractable")
        require(qa.get("pagination_protection_checked") is True, "DOCX pagination protection QA is required")
    elif carrier == "pptx":
        slide_count = qa.get("slide_count")
        require(isinstance(slide_count, int) and slide_count > 0, "PPTX slide_count must be positive")
        require(qa.get("converted_to_pdf") is True, "PPTX-to-PDF QA is required")
        require(qa.get("all_pages_checked") is True, "PPTX all-page-image QA is required")
        require(qa.get("pdf_page_count") == slide_count, "PPTX PDF page count must match slide count")
        require(qa.get("image_page_count") == slide_count == len(evidence_paths), "PPTX image evidence must match slide count")


def validate_design_packet(value: Any) -> dict[str, Any]:
    require(isinstance(value, dict), "packet root must be an object")
    require(value.get("schema_version") == SCHEMA, "packet schema mismatch")
    require(value.get("owner") == OWNER, "sole owner must remain paishu-content-file-design")

    direction = value.get("visual_direction")
    require(isinstance(direction, dict), "visual_direction must be an object")
    require(direction.get("frozen") is True, "visual direction must be frozen")
    for field in ("theme", "scenario_engine", "visual_skin", "colors_background", "main_visual_strategy", "chart_skin"):
        require(nonempty_string(direction.get(field)), f"visual_direction.{field} is required")
    design_source = direction.get("design_source")
    require(isinstance(design_source, dict), "visual_direction.design_source must be an object")
    for field in ("path", "role", "validation"):
        require(nonempty_string(design_source.get(field)), f"visual_direction.design_source.{field} is required")
    carriers = direction.get("carriers")
    require(isinstance(carriers, list) and carriers, "visual_direction.carriers must be non-empty")
    require(set(carriers) <= CARRIERS and len(carriers) == len(set(carriers)), "visual_direction.carriers is invalid")
    validate_cross_format_conversion(value.get("cross_format_conversion"), carriers)
    validate_typography_layout_specification(value.get("typography_layout_specification"), carriers)
    validate_pptx_layout_specification(value.get("pptx_layout_specification"), carriers)
    validate_pptx_visual_enrichment(value.get("pptx_visual_enrichment"), carriers)

    pages = value.get("pages")
    require(isinstance(pages, list) and pages, "pages must be non-empty")
    for index, page in enumerate(pages):
        validate_page(page, index, carriers)
    require(len({page["page_id"] for page in pages}) == len(pages), "page_id values must be unique")

    distinction = value.get("theme_distinction")
    require(isinstance(distinction, dict), "theme_distinction must be an object")
    require(isinstance(distinction.get("comparison_required"), bool), "theme_distinction.comparison_required must be boolean")
    if distinction["comparison_required"]:
        require(distinction.get("color_only") is False, "color-only theme variants are forbidden")
        require(distinction.get("structure_distinct") is True, "theme variants must be structurally distinct")
        axes = distinction.get("difference_axes")
        require(isinstance(axes, list) and len(set(axes)) >= 3, "theme variants need at least three structural difference axes")
        require("layout_system" in axes, "theme distinction must include layout_system")

    continuity = value.get("continuity")
    require(isinstance(continuity, dict), "continuity must be an object")
    require(set(continuity) == CONTINUITY_FLAGS, "continuity flags are incomplete")
    require(all(continuity[item] is False for item in CONTINUITY_FLAGS), "continuity hard failure detected")

    quality_target = value.get("quality_target")
    require(finite_number(quality_target) and quality_target >= 85, "quality_target must be at least 85")
    return {
        "ok": True,
        "phase": "design",
        "schema_version": SCHEMA,
        "owner": OWNER,
        "page_count": len(pages),
        "carriers": carriers,
        "quality_target": quality_target,
    }


def validate_release_packet(value: Any) -> dict[str, Any]:
    design_result = validate_design_packet(value)
    carriers = design_result["carriers"]
    pages = value["pages"]
    hard_failures = value.get("hard_failures")
    require(hard_failures == [], "hard_failures must be empty")
    quality_target = design_result["quality_target"]
    scores = value.get("quality_scores")
    require(isinstance(scores, dict), "quality_scores must be an object")
    require(set(carriers) <= set(scores), "quality_scores must cover every requested carrier")
    for carrier in carriers:
        require(finite_number(scores[carrier]) and scores[carrier] >= quality_target, f"{carrier} quality score is below target")

    carrier_qa = value.get("carrier_qa")
    require(isinstance(carrier_qa, dict), "carrier_qa must be an object")
    require(set(carriers) <= set(carrier_qa), "carrier_qa must cover every requested carrier")
    for carrier in carriers:
        validate_carrier_qa(carrier, carrier_qa[carrier], pages)

    return {
        "ok": True,
        "phase": "release",
        "schema_version": SCHEMA,
        "owner": OWNER,
        "page_count": len(pages),
        "carriers": carriers,
        "quality_target": quality_target,
        "hard_failure_count": 0,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    spec = commands.add_parser("validate-spec")
    spec.add_argument(
        "path",
        nargs="?",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "references/document-visual-design-contract.md",
    )
    design = commands.add_parser("validate-design")
    design.add_argument("path", type=Path)
    release = commands.add_parser("validate-release")
    release.add_argument("path", type=Path)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-spec":
            result = validate_spec(args.path)
        elif args.command == "validate-design":
            result = validate_design_packet(load_json(args.path))
        else:
            result = validate_release_packet(load_json(args.path))
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except ContractError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
