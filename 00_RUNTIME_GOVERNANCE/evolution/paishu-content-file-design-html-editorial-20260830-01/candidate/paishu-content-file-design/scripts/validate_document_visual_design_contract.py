#!/usr/bin/env python3
"""Validate the PAISHU document visual design contract and frozen packets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
import zipfile
import zlib
from pathlib import Path
from typing import Any


SCHEMA = "paishu-content-file-design/document-visual-design-contract-v1"
EVIDENCE_SCHEMA = "paishu-content-file-design/carrier-visual-evidence-v2"
OWNER = "paishu-content-file-design"
CARRIERS = {"html", "web_deck", "pdf", "docx", "pptx"}
HTML_TOOLBAR_BUTTONS = {
    "替换素材",
    "导出海报",
    "导出 Word",
    "导出 MD",
    "下载 PDF",
    "保存新版 HTML",
}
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
    "Web Deck Layout Specification",
    "web_deck_layout_specification",
    "horizontal swipe",
    "ESC",
    "HTML Edit Mode Specification",
    "html_edit_mode_specification",
    "PAISHU_HTML_EDIT_MODE_V1",
    "toolbar_buttons",
    "pptx_requires_web_deck",
    "all_generated_visible_text",
    "browser_local_storage",
    "download_new_html_with_assets",
    "asset_replacement_policy",
    "multi_export_policy",
    "export_exclusion_policy",
    "poster_pdf_visual_policy",
    "canvas_fallback_policy",
    "canvas_text_fit_policy",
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
    "pptx_requires_web_deck",
    "theme_skin_not_fixed_to_single_style",
}
HTML_EDIT_MODE_FIELDS = {
    "enabled",
    "module_marker",
    "runtime_revision",
    "toggle_position",
    "toolbar_buttons",
    "editable_text_scope",
    "asset_replacement_policy",
    "save_policy",
    "export_policy",
    "multi_export_policy",
    "export_exclusion_policy",
    "poster_pdf_visual_policy",
    "canvas_fallback_policy",
    "canvas_text_fit_policy",
    "document_identity_policy",
    "editor_chrome_exclusion_policy",
    "offline_dependency_policy",
    "media_budget_policy",
    "format_validation_policy",
    "retry_policy",
    "editable_html_exception_policy",
    "qa_policy",
}
WECHAT_PUBLISH_HTML_FIELDS = {
    "html_delivery_mode",
    "platform_target",
    "script_policy",
    "qa_policy",
}
HTML_EDIT_MODE_MARKERS = {
    "PAISHU_HTML_EDIT_MODE_V1",
    "data-paishu-edit-mode",
    "data-paishu-document-id",
    "data-paishu-editable",
    "data-paishu-editor-chrome",
    "data-paishu-runtime-revision",
    "data-paishu-edit-switch",
    "data-paishu-asset-replace",
    "data-paishu-export-poster",
    "data-paishu-export-word",
    "data-paishu-export-md",
    "data-paishu-download-pdf",
    "data-paishu-edit-save",
    "data-paishu-asset-restore",
    "localStorage",
    "download",
    "Canvas",
    "toBlob",
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}
VISUAL_REVIEW_CHECKS = {
    "visual_inspection_completed",
    "no_clipping",
    "no_overlap",
    "no_text_overflow",
    "title_lock_match",
    "safe_zone_pass",
    "contrast_pass",
    "glyphs_pass",
    "layout_quality_pass",
    "asset_fit_pass",
}
QUALITY_DIMENSIONS = {
    "color": 20,
    "typography": 20,
    "spacing_alignment": 20,
    "hierarchy_flow": 15,
    "image_quality": 15,
    "consistency": 10,
}
BPLUS_SCHEMAS = {
    "artifact_manifest": "paishu-content-design-agent/artifact-manifest-v1",
    "qa_evidence": "paishu-content-design-agent/qa-evidence-v1",
    "delivery_package": "paishu-content-design-agent/delivery-package-v1",
}
MIN_RELEASE_SCORE = 90
MIN_EVIDENCE_WIDTH = 640
MIN_EVIDENCE_HEIGHT = 360
CARRIER_RENDER_METHODS = {
    "html": "browser_screenshot",
    "web_deck": "browser_screenshot",
    "pdf": "pdf_raster",
    "docx": "docx_to_pdf_to_image",
    "pptx": "pptx_to_pdf_to_image",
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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def regular_file(value: Any, label: str) -> Path:
    require(nonempty_string(value), f"{label} is required")
    path = Path(value)
    require(path.is_absolute(), f"{label} must be an absolute path")
    require(not path.is_symlink(), f"{label} must not be a symlink")
    require(path.is_file(), f"{label} does not exist or is not a regular file")
    try:
        require(path.stat().st_size > 0, f"{label} must not be empty")
    except OSError as exc:
        raise ContractError(f"cannot stat {label}: {exc}") from exc
    return path


def verified_file(value: Any, expected_sha256: Any, label: str) -> tuple[Path, str]:
    path = regular_file(value, label)
    require(sha256_string(expected_sha256), f"{label} SHA-256 must be lowercase hexadecimal")
    try:
        actual = sha256_file(path)
    except OSError as exc:
        raise ContractError(f"cannot hash {label}: {exc}") from exc
    require(actual == expected_sha256, f"{label} SHA-256 mismatch")
    return path, actual


def png_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ContractError(f"cannot read evidence image {path}: {exc}") from exc
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    offset = 8
    width = height = 0
    bit_depth = color_type = compression = filter_method = interlace = -1
    idat_parts: list[bytes] = []
    saw_idat = saw_iend = False
    while offset + 12 <= len(data):
        length = struct.unpack(">I", data[offset : offset + 4])[0]
        kind = data[offset + 4 : offset + 8]
        end = offset + 12 + length
        require(end <= len(data), f"evidence PNG is truncated: {path}")
        payload = data[offset + 8 : offset + 8 + length]
        crc = struct.unpack(">I", data[offset + 8 + length : end])[0]
        require((zlib.crc32(kind + payload) & 0xFFFFFFFF) == crc, f"evidence PNG CRC mismatch: {path}")
        if kind == b"IHDR":
            require(length == 13, f"evidence PNG has invalid IHDR: {path}")
            width, height = struct.unpack(">II", payload[:8])
            bit_depth, color_type, compression, filter_method, interlace = payload[8:13]
        elif kind == b"IDAT":
            saw_idat = True
            idat_parts.append(payload)
        elif kind == b"IEND":
            saw_iend = True
            offset = end
            break
        offset = end
    require(width > 0 and height > 0 and saw_idat and saw_iend, f"evidence PNG is undecodable: {path}")
    require(offset == len(data), f"evidence PNG has trailing or truncated bytes: {path}")
    require(compression == 0 and filter_method == 0, f"evidence PNG uses an unsupported codec: {path}")
    require(interlace == 0, f"evidence PNG must be non-interlaced for deterministic QA: {path}")
    valid_depths = {
        0: {1, 2, 4, 8, 16},
        2: {8, 16},
        3: {1, 2, 4, 8},
        4: {8, 16},
        6: {8, 16},
    }
    require(bit_depth in valid_depths.get(color_type, set()), f"evidence PNG has invalid color depth: {path}")
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    row_bytes = (width * channels * bit_depth + 7) // 8
    try:
        pixels = zlib.decompress(b"".join(idat_parts))
    except Exception as exc:
        raise ContractError(f"evidence PNG pixel stream is undecodable: {path}: {exc}") from exc
    require(len(pixels) == height * (row_bytes + 1), f"evidence PNG pixel stream length is invalid: {path}")
    require(
        all(pixels[row * (row_bytes + 1)] <= 4 for row in range(height)),
        f"evidence PNG contains an invalid row filter: {path}",
    )
    return width, height


def jpeg_dimensions(path: Path) -> tuple[int, int] | None:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ContractError(f"cannot read evidence image {path}: {exc}") from exc
    if not data.startswith(b"\xff\xd8"):
        return None
    require(data.endswith(b"\xff\xd9"), f"evidence JPEG has no end marker: {path}")
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            offset += 1
            continue
        marker = data[offset + 1]
        offset += 2
        if marker in {0xD8, 0xD9}:
            continue
        require(offset + 2 <= len(data), f"evidence JPEG is truncated: {path}")
        length = struct.unpack(">H", data[offset : offset + 2])[0]
        require(length >= 2 and offset + length <= len(data), f"evidence JPEG is truncated: {path}")
        if marker in {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}:
            require(length >= 7, f"evidence JPEG has invalid SOF: {path}")
            height, width = struct.unpack(">HH", data[offset + 3 : offset + 7])
            require(width > 0 and height > 0, f"evidence JPEG has invalid dimensions: {path}")
            return width, height
        offset += length
    raise ContractError(f"evidence JPEG has no decodable frame: {path}")


def image_dimensions(path: Path) -> tuple[int, int]:
    dimensions = png_dimensions(path)
    if dimensions is None:
        dimensions = jpeg_dimensions(path)
    require(dimensions is not None, f"evidence image must be a decodable PNG or JPEG: {path}")
    return dimensions


def pdf_page_count(path: Path, label: str) -> int:
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise ContractError(f"cannot read {label}: {exc}") from exc
    require(data.startswith(b"%PDF-"), f"{label} is not a PDF")
    count = len(re.findall(rb"/Type\s*/Page\b", data))
    require(count > 0, f"{label} has no readable page objects")
    return count


def html_page_count(path: Path, carrier: str) -> int:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"cannot read {carrier} artifact: {exc}") from exc
    require(re.search(r"<html\b", text, re.I) is not None, f"{carrier} artifact is not HTML")
    pattern = r"data-slide-id\s*=" if carrier == "web_deck" else r"data-(?:page|slide)-id\s*="
    count = len(re.findall(pattern, text, re.I))
    if carrier == "web_deck":
        require(count > 0, "web_deck must expose data-slide-id for every slide")
    return count or 1


def office_zip_count(path: Path, carrier: str) -> int:
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            require("[Content_Types].xml" in names, f"{carrier} package lacks [Content_Types].xml")
            if carrier == "docx":
                require("word/document.xml" in names, "DOCX lacks word/document.xml")
                body = archive.read("word/document.xml")
                require(b"<w:t" in body, "DOCX has no extractable Word text")
                return 0
            slides = [name for name in names if re.fullmatch(r"ppt/slides/slide[1-9][0-9]*\.xml", name)]
            require("ppt/presentation.xml" in names and slides, "PPTX lacks native presentation/slide XML")
            return len(slides)
    except (OSError, zipfile.BadZipFile, KeyError) as exc:
        raise ContractError(f"cannot inspect {carrier} package: {exc}") from exc


def rendered_pdf_count(value: dict[str, Any], label: str) -> int:
    path, _ = verified_file(value.get("rendered_pdf_path"), value.get("rendered_pdf_sha256"), f"{label}.rendered_pdf_path")
    return pdf_page_count(path, f"{label}.rendered_pdf_path")


def load_json(path: Path) -> Any:
    def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, item in pairs:
            require(key not in result, f"duplicate JSON object key: {key}")
            result[key] = item
        return result

    try:
        return json.loads(
            path.read_text(encoding="utf-8"),
            object_pairs_hook=reject_duplicate_keys,
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read JSON packet: {exc}") from exc


def validate_spec(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"cannot read contract specification: {exc}") from exc
    missing = sorted(marker for marker in SPEC_MARKERS if marker not in text)
    require(not missing, f"contract specification markers are missing: {missing}")
    evidence_schema_path = path.parent / "carrier-visual-evidence-v2.schema.json"
    schema = load_json(evidence_schema_path)
    require(isinstance(schema, dict), "carrier visual evidence schema must be an object")
    require(schema.get("$id") == EVIDENCE_SCHEMA, "carrier visual evidence schema id mismatch")
    required = set(schema.get("required", []))
    require(
        {"schema_version", "run_id", "producer_run_id", "reviewer_run_id", "carriers", "bplus_receipts"} <= required,
        "carrier visual evidence schema is missing release-gate fields",
    )
    checks_schema = (
        schema.get("$defs", {})
        .get("pageEvidence", {})
        .get("properties", {})
        .get("checks", {})
    )
    require(checks_schema.get("additionalProperties") is False, "page checks schema must reject unknown checks")
    require(set(checks_schema.get("required", [])) == VISUAL_REVIEW_CHECKS, "page checks schema required set mismatch")
    require(set(checks_schema.get("properties", {})) == VISUAL_REVIEW_CHECKS, "page checks schema properties mismatch")
    carrier_schema = schema.get("$defs", {}).get("carrierEvidence", {})
    render_method_schema = carrier_schema.get("properties", {}).get("render_method", {})
    require(
        set(render_method_schema.get("enum", [])) == set(CARRIER_RENDER_METHODS.values()),
        "carrier render-method schema mismatch",
    )
    exception_schema = carrier_schema.get("properties", {}).get("layout_diversity_exception", {})
    require(
        {
            "approved",
            "reviewer_run_id",
            "artifact_sha256",
            "layout_family",
            "observed_ratio",
            "reason",
        }
        == set(exception_schema.get("required", [])),
        "layout diversity exception schema mismatch",
    )
    receipt_schema = schema.get("$defs", {}).get("receiptSet", {})
    require(
        {"artifact_id", "artifact_manifest", "qa_evidence", "delivery_package"}
        == set(receipt_schema.get("required", [])),
        "B+ receipt-set schema mismatch",
    )
    return {
        "ok": True,
        "schema_version": SCHEMA,
        "evidence_schema_version": EVIDENCE_SCHEMA,
        "marker_count": len(SPEC_MARKERS),
    }


def validate_html_edit_mode_file(path: Path) -> dict[str, Any]:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        raise ContractError(f"cannot read HTML artifact: {exc}") from exc
    missing = sorted(marker for marker in HTML_EDIT_MODE_MARKERS if marker not in text)
    require(not missing, f"HTML edit-mode markers are missing: {missing}")
    require(
        re.search(r"<html\b[^>]*\bdata-paishu-edit-mode=[\"']PAISHU_HTML_EDIT_MODE_V1[\"']", text) is not None,
        "HTML root must declare data-paishu-edit-mode=PAISHU_HTML_EDIT_MODE_V1",
    )
    require(
        re.search(r"<(?:h[1-6]|p|li|blockquote|td|th|figcaption|dt|dd|a)\b[^>]*\bdata-paishu-editable(?:=|\s|>)", text) is not None,
        "HTML must mark at least one visible text container with data-paishu-editable",
    )
    return {"ok": True, "mode": "html-edit", "path": str(path), "marker_count": len(HTML_EDIT_MODE_MARKERS)}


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
    if "pptx" in carriers:
        require("web_deck" in carriers, "PPTX delivery must include the web_deck carrier")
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


def validate_web_deck_layout_specification(value: Any, carriers: list[str]) -> None:
    if "web_deck" not in carriers:
        return
    require(isinstance(value, dict), "web_deck_layout_specification must be an object when web_deck is requested")
    required = {
        "design_aspect_ratio",
        "viewport_policy",
        "page_track_policy",
        "navigation_policy",
        "overview_policy",
        "motion_fallback_policy",
        "asset_delivery_policy",
        "qa_policy",
    }
    missing = sorted(required - set(value))
    require(not missing, f"web_deck_layout_specification is missing fields: {missing}")
    require(value.get("design_aspect_ratio") == "16:9", "web_deck_layout_specification.design_aspect_ratio must be 16:9")
    for field in sorted(required - {"design_aspect_ratio"}):
        require(nonempty_string(value.get(field)), f"web_deck_layout_specification.{field} is required")


def validate_html_edit_mode_specification(value: Any, carriers: list[str]) -> None:
    if not {"html", "web_deck"}.intersection(carriers):
        return
    require(isinstance(value, dict), "html_edit_mode_specification must be an object when HTML is generated")
    delivery_mode = value.get("html_delivery_mode", "local_editable")
    require(delivery_mode in {"local_editable", "wechat_publish_no_script"}, "html_edit_mode_specification.html_delivery_mode is invalid")
    if delivery_mode == "wechat_publish_no_script":
        require("web_deck" not in carriers, "web_deck requires local_editable HTML")
        missing = sorted(WECHAT_PUBLISH_HTML_FIELDS - set(value))
        require(not missing, f"html_edit_mode_specification is missing fields: {missing}")
        require(value.get("platform_target") == "wechat_official_account", "wechat publish HTML must target wechat_official_account")
        require(value.get("script_policy") == "no_script", "wechat publish HTML must declare script_policy=no_script")
        require(value.get("enabled") in {False, None}, "wechat publish HTML cannot enable local edit mode")
        require(nonempty_string(value.get("qa_policy")), "html_edit_mode_specification.qa_policy is required")
        return
    missing = sorted(HTML_EDIT_MODE_FIELDS - set(value))
    require(not missing, f"html_edit_mode_specification is missing fields: {missing}")
    require(value.get("enabled") is True, "html_edit_mode_specification.enabled must be true")
    require(value.get("module_marker") == "PAISHU_HTML_EDIT_MODE_V1", "html_edit_mode_specification.module_marker must be PAISHU_HTML_EDIT_MODE_V1")
    require(value.get("runtime_revision") == 2, "html_edit_mode_specification.runtime_revision must be 2")
    require(value.get("toggle_position") == "top_right", "html_edit_mode_specification.toggle_position must be top_right")
    require(
        set(value.get("toolbar_buttons", [])) == HTML_TOOLBAR_BUTTONS,
        f"html_edit_mode_specification.toolbar_buttons must equal {sorted(HTML_TOOLBAR_BUTTONS)}",
    )
    require(value.get("editable_text_scope") == "all_generated_visible_text", "html_edit_mode_specification.editable_text_scope must be all_generated_visible_text")
    require(value.get("save_policy") == "browser_local_storage", "html_edit_mode_specification.save_policy must be browser_local_storage")
    require(value.get("export_policy") == "download_new_html_with_assets", "html_edit_mode_specification.export_policy must be download_new_html_with_assets")
    for phrase in ("替换素材", "本地图片", "写入新版 HTML"):
        require(phrase in value.get("asset_replacement_policy", ""), f"html_edit_mode_specification.asset_replacement_policy must mention {phrase}")
    for phrase in ("MD", "Word", "DOCX", "海报", "PNG", "PDF"):
        require(phrase in value.get("multi_export_policy", ""), f"html_edit_mode_specification.multi_export_policy must mention {phrase}")
    for phrase in ("工具栏", "编辑模式开关", "状态提示", "文件选择器"):
        require(phrase in value.get("export_exclusion_policy", ""), f"html_edit_mode_specification.export_exclusion_policy must mention {phrase}")
    for phrase in ("背景", "内容", "素材", "颜色", "排版", "HTML 视觉快照"):
        require(phrase in value.get("poster_pdf_visual_policy", ""), f"html_edit_mode_specification.poster_pdf_visual_policy must mention {phrase}")
    for phrase in ("Canvas", "PNG", "PDF"):
        require(phrase in value.get("canvas_fallback_policy", ""), f"html_edit_mode_specification.canvas_fallback_policy must mention {phrase}")
    for phrase in ("自动换行", "自动缩小字号", "容器", "省略", "重叠"):
        require(phrase in value.get("canvas_text_fit_policy", ""), f"html_edit_mode_specification.canvas_text_fit_policy must mention {phrase}")
    for phrase in ("固定版本", "SHA-256", "内联", "离线"):
        require(phrase in value.get("offline_dependency_policy", ""), f"html_edit_mode_specification.offline_dependency_policy must mention {phrase}")
    for phrase in ("图片", "视频", "累计", "拒绝"):
        require(phrase in value.get("media_budget_policy", ""), f"html_edit_mode_specification.media_budget_policy must mention {phrase}")
    for phrase in ("PNG", "PDF", "DOCX", "签名"):
        require(phrase in value.get("format_validation_policy", ""), f"html_edit_mode_specification.format_validation_policy must mention {phrase}")
    for phrase in ("失败", "重试", "禁止降级"):
        require(phrase in value.get("retry_policy", ""), f"html_edit_mode_specification.retry_policy must mention {phrase}")
    for phrase in ("保存新版 HTML", "保留", "编辑器"):
        require(phrase in value.get("editable_html_exception_policy", ""), f"html_edit_mode_specification.editable_html_exception_policy must mention {phrase}")
    for field in sorted(HTML_EDIT_MODE_FIELDS - {"enabled", "module_marker", "runtime_revision", "toggle_position", "toolbar_buttons", "editable_text_scope", "save_policy", "export_policy"}):
        require(nonempty_string(value.get(field)), f"html_edit_mode_specification.{field} is required")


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


def validate_carrier_qa(carrier: str, qa: Any, pages: list[dict[str, Any]], html_delivery_mode: str = "local_editable") -> None:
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
    elif carrier == "web_deck":
        for field in (
            "entry_html_opened",
            "design_16_9_checked",
            "horizontal_pagination_checked",
            "keyboard_navigation_checked",
            "wheel_navigation_checked",
            "touch_navigation_checked",
            "pagination_navigation_checked",
            "esc_overview_checked",
            "focus_visibility_checked",
            "reduced_motion_checked",
        ):
            require(qa.get(field) is True, f"Web Deck {field} is required")
    if carrier in {"html", "web_deck"} and html_delivery_mode == "local_editable":
        for field in (
            "edit_mode_toggle_checked",
            "all_visible_text_click_edit_checked",
            "asset_replace_checked",
            "browser_local_save_checked",
            "export_new_html_checked",
            "export_html_assets_checked",
            "export_md_checked",
            "export_word_docx_checked",
            "export_poster_png_checked",
            "download_pdf_checked",
            "export_chrome_excluded_checked",
            "poster_pdf_visual_consistency_checked",
            "canvas_fallback_checked",
            "canvas_text_fit_checked",
        ):
            require(qa.get(field) is True, f"HTML edit mode {field} is required")


def validate_bplus_receipts(
    value: Any,
    carrier: str,
    run_id: str,
    artifact_path: Path,
    artifact_sha256: str,
) -> None:
    label = f"visual_evidence.bplus_receipts.{carrier}"
    require(isinstance(value, dict), f"{label} must be an object")
    artifact_id = value.get("artifact_id")
    require(nonempty_string(artifact_id), f"{label}.artifact_id is required")
    documents: dict[str, dict[str, Any]] = {}
    receipt_paths: set[Path] = set()
    for receipt_name, schema_version in BPLUS_SCHEMAS.items():
        receipt = value.get(receipt_name)
        require(isinstance(receipt, dict), f"{label}.{receipt_name} must be an object")
        receipt_path, _ = verified_file(
            receipt.get("path"),
            receipt.get("sha256"),
            f"{label}.{receipt_name}.path",
        )
        require(receipt_path not in receipt_paths, f"{label} receipt paths must be distinct")
        receipt_paths.add(receipt_path)
        document = load_json(receipt_path)
        require(isinstance(document, dict), f"{label}.{receipt_name} JSON must be an object")
        require(document.get("schema_version") == schema_version, f"{label}.{receipt_name} schema mismatch")
        require(document.get("run_id") == run_id, f"{label}.{receipt_name} run_id mismatch")
        documents[receipt_name] = document

    manifest = documents["artifact_manifest"]
    require(manifest.get("artifact_id") == artifact_id, f"{label}.artifact_manifest artifact_id mismatch")
    require(manifest.get("artifact_type") == carrier, f"{label}.artifact_manifest artifact_type mismatch")
    require(Path(manifest.get("path", "")) == artifact_path, f"{label}.artifact_manifest path mismatch")
    require(manifest.get("sha256") == artifact_sha256, f"{label}.artifact_manifest SHA-256 mismatch")
    require(manifest.get("status") == "final", f"{label}.artifact_manifest must be final")
    require(nonempty_string(manifest.get("owner")), f"{label}.artifact_manifest owner is required")
    require(nonempty_string(manifest.get("final_owner")), f"{label}.artifact_manifest final_owner is required")
    require(nonempty_string(manifest.get("version")), f"{label}.artifact_manifest version is required")

    qa_evidence = documents["qa_evidence"]
    require(qa_evidence.get("overall_status") == "pass", f"{label}.qa_evidence must pass")
    checks = qa_evidence.get("checks")
    require(isinstance(checks, list) and checks, f"{label}.qa_evidence checks are required")
    require(all(isinstance(check, dict) and check.get("status") == "pass" for check in checks), f"{label}.qa_evidence contains a non-pass check")
    artifact_checks = [check for check in checks if check.get("name") == f"artifact:{artifact_id}"]
    require(len(artifact_checks) == 1, f"{label}.qa_evidence must contain one artifact binding check")
    require(artifact_checks[0].get("evidence") == artifact_sha256, f"{label}.qa_evidence artifact SHA-256 mismatch")

    delivery = documents["delivery_package"]
    require(delivery.get("status") == "complete", f"{label}.delivery_package must be complete")
    finals = delivery.get("final_artifacts")
    require(isinstance(finals, list) and str(artifact_path) in finals, f"{label}.delivery_package does not include the artifact")
    require(delivery.get("blocked_items") == [], f"{label}.delivery_package has blocked items")
    closeout = delivery.get("closeout")
    require(isinstance(closeout, dict) and closeout.get("mutation_authority") is False, f"{label}.delivery_package closeout must keep mutation_authority=false")


def carrier_actual_page_count(carrier: str, artifact_path: Path, evidence: dict[str, Any]) -> int:
    if carrier in {"html", "web_deck"}:
        return html_page_count(artifact_path, carrier)
    if carrier == "pdf":
        return pdf_page_count(artifact_path, "PDF artifact")
    if carrier == "docx":
        office_zip_count(artifact_path, carrier)
        return rendered_pdf_count(evidence, "visual_evidence.carriers.docx")
    if carrier == "pptx":
        slide_count = office_zip_count(artifact_path, carrier)
        pdf_count = rendered_pdf_count(evidence, "visual_evidence.carriers.pptx")
        require(pdf_count == slide_count, "PPTX rendered PDF page count must match native slide count")
        return slide_count
    raise ContractError(f"unsupported carrier: {carrier}")


def page_quality_score(value: Any, label: str) -> float:
    require(isinstance(value, dict), f"{label} must be an object")
    require(set(value) == set(QUALITY_DIMENSIONS), f"{label} must contain the six rubric dimensions")
    total = 0.0
    for dimension, maximum in QUALITY_DIMENSIONS.items():
        score = value[dimension]
        require(finite_number(score) and 0 <= score <= maximum, f"{label}.{dimension} is outside 0..{maximum}")
        total += float(score)
    require(total >= MIN_RELEASE_SCORE, f"{label} total quality score is below {MIN_RELEASE_SCORE}")
    return total


def validate_layout_diversity(
    carrier: str,
    page_records: list[dict[str, Any]],
    reviewer_run_id: str,
    artifact_sha256: str,
    evidence: dict[str, Any],
) -> None:
    if carrier != "pptx" or len(page_records) <= 10:
        return
    families = [record["layout_family"] for record in page_records]
    require(len(set(families)) >= 4, "PPTX over 10 pages requires at least four layout families")
    consecutive = 1
    maximum_consecutive = 1
    for previous, current in zip(families, families[1:]):
        consecutive = consecutive + 1 if current == previous else 1
        maximum_consecutive = max(maximum_consecutive, consecutive)
    require(maximum_consecutive <= 3, "PPTX cannot use the same layout family on more than three consecutive pages")
    body_families = [record["layout_family"] for record in page_records if record["archetype"] == "body"]
    if not body_families:
        return
    dominant_family = max(set(body_families), key=lambda family: (body_families.count(family), family))
    dominant_ratio = body_families.count(dominant_family) / len(body_families)
    if dominant_ratio <= 0.40:
        return
    exception = evidence.get("layout_diversity_exception")
    require(isinstance(exception, dict), "dominant PPTX body layout above 40% requires an independent exception")
    require(exception.get("approved") is True, "layout diversity exception must be approved")
    require(exception.get("reviewer_run_id") == reviewer_run_id, "layout diversity exception reviewer mismatch")
    require(exception.get("artifact_sha256") == artifact_sha256, "layout diversity exception artifact SHA-256 mismatch")
    require(exception.get("layout_family") == dominant_family, "layout diversity exception layout family mismatch")
    observed_ratio = exception.get("observed_ratio")
    require(finite_number(observed_ratio), "layout diversity exception observed_ratio must be finite")
    require(abs(float(observed_ratio) - dominant_ratio) <= 1e-9, "layout diversity exception observed_ratio mismatch")
    require(nonempty_string(exception.get("reason")), "layout diversity exception reason is required")


def validate_visual_evidence(value: Any, carriers: list[str], pages: list[dict[str, Any]]) -> dict[str, Any]:
    require(isinstance(value, dict), "visual_evidence must be an object")
    require(value.get("schema_version") == EVIDENCE_SCHEMA, "visual_evidence schema mismatch")
    for field in ("run_id", "producer_run_id", "reviewer_run_id"):
        require(nonempty_string(value.get(field)), f"visual_evidence.{field} is required")
    require(value["producer_run_id"] != value["reviewer_run_id"], "producer and reviewer run IDs must differ")
    evidence_carriers = value.get("carriers")
    require(isinstance(evidence_carriers, dict) and set(evidence_carriers) == set(carriers), "visual_evidence.carriers must exactly match requested carriers")
    receipts = value.get("bplus_receipts")
    require(isinstance(receipts, dict) and set(receipts) == set(carriers), "visual_evidence.bplus_receipts must exactly match requested carriers")

    page_ids = [page["page_id"] for page in pages]
    page_by_id = {page["page_id"]: page for page in pages}
    used_evidence_paths: set[Path] = set()
    derived_scores: dict[str, float] = {}
    open_finding_counts = {"P0": 0, "P1": 0}
    artifacts: dict[str, dict[str, Any]] = {}

    for carrier in carriers:
        label = f"visual_evidence.carriers.{carrier}"
        evidence = evidence_carriers[carrier]
        require(isinstance(evidence, dict), f"{label} must be an object")
        artifact_path, artifact_sha = verified_file(evidence.get("artifact_path"), evidence.get("artifact_sha256"), f"{label}.artifact_path")
        actual_count = carrier_actual_page_count(carrier, artifact_path, evidence)
        require(evidence.get("actual_page_count") == actual_count, f"{label}.actual_page_count does not match the artifact")
        require(actual_count == len(pages), f"{label} actual page count differs from the frozen contract")
        require(
            evidence.get("render_method") == CARRIER_RENDER_METHODS[carrier],
            f"{label}.render_method must be {CARRIER_RENDER_METHODS[carrier]}",
        )
        records = evidence.get("pages")
        require(isinstance(records, list) and len(records) == actual_count, f"{label}.pages must cover every actual page")
        require([record.get("page_id") for record in records if isinstance(record, dict)] == page_ids, f"{label}.pages must follow frozen page order")

        scores: list[float] = []
        for index, record in enumerate(records):
            page_label = f"{label}.pages[{index}]"
            require(isinstance(record, dict), f"{page_label} must be an object")
            page = page_by_id[record["page_id"]]
            require(record.get("artifact_sha256") == artifact_sha, f"{page_label} is not bound to the current artifact")
            require(record.get("archetype") == page["archetype"], f"{page_label}.archetype mismatch")
            require(record.get("layout_family") == page["layout_system"], f"{page_label}.layout_family mismatch")
            require(record.get("observed_title_lines") == page["title_line_break_lock"], f"{page_label} title line observation mismatch")
            evidence_path, evidence_sha = verified_file(record.get("evidence_path"), record.get("evidence_sha256"), f"{page_label}.evidence_path")
            require(evidence_path not in used_evidence_paths, f"duplicate page evidence path: {evidence_path}")
            used_evidence_paths.add(evidence_path)
            width, height = image_dimensions(evidence_path)
            require(
                width >= MIN_EVIDENCE_WIDTH and height >= MIN_EVIDENCE_HEIGHT,
                f"{page_label} evidence dimensions are below {MIN_EVIDENCE_WIDTH}x{MIN_EVIDENCE_HEIGHT}",
            )
            require(record.get("width_px") == width and record.get("height_px") == height, f"{page_label} evidence dimensions mismatch")
            checks = record.get("checks")
            require(isinstance(checks, dict) and set(checks) == VISUAL_REVIEW_CHECKS, f"{page_label}.checks is incomplete")
            require(all(checks[item] is True for item in VISUAL_REVIEW_CHECKS), f"{page_label} has a failed visual check")
            findings = record.get("findings")
            require(isinstance(findings, list), f"{page_label}.findings must be a list")
            for finding in findings:
                require(isinstance(finding, dict), f"{page_label} finding must be an object")
                require(finding.get("severity") in {"P0", "P1", "P2"}, f"{page_label} finding severity is invalid")
                require(finding.get("status") in {"open", "closed"}, f"{page_label} finding status is invalid")
                require(nonempty_string(finding.get("location")), f"{page_label} finding location is required")
                require(nonempty_string(finding.get("check_id")), f"{page_label} finding check_id is required")
                if finding["severity"] in {"P0", "P1"}:
                    if finding["status"] == "open":
                        open_finding_counts[finding["severity"]] += 1
                    require(finding["status"] == "closed", f"{page_label} has an open {finding['severity']} finding")
            scores.append(page_quality_score(record.get("quality_scores"), f"{page_label}.quality_scores"))

        validate_layout_diversity(carrier, records, value["reviewer_run_id"], artifact_sha, evidence)
        derived_scores[carrier] = min(scores)
        validate_bplus_receipts(
            receipts[carrier],
            carrier,
            value["run_id"],
            artifact_path,
            artifact_sha,
        )
        artifacts[carrier] = {
            "path": str(artifact_path),
            "sha256": artifact_sha,
            "page_count": actual_count,
            "evidence_paths": [record["evidence_path"] for record in records],
        }

    return {
        "quality_scores": derived_scores,
        "artifacts": artifacts,
        "producer_run_id": value["producer_run_id"],
        "reviewer_run_id": value["reviewer_run_id"],
        "open_finding_counts": open_finding_counts,
    }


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
    validate_web_deck_layout_specification(value.get("web_deck_layout_specification"), carriers)
    validate_html_edit_mode_specification(value.get("html_edit_mode_specification"), carriers)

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
    require(
        finite_number(quality_target) and quality_target >= MIN_RELEASE_SCORE,
        f"quality_target must be at least {MIN_RELEASE_SCORE}",
    )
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
    carrier_qa = value.get("carrier_qa")
    require(isinstance(carrier_qa, dict), "carrier_qa must be an object")
    require(set(carriers) <= set(carrier_qa), "carrier_qa must cover every requested carrier")
    html_delivery_mode = value.get("html_edit_mode_specification", {}).get("html_delivery_mode", "local_editable")
    for carrier in carriers:
        validate_carrier_qa(carrier, carrier_qa[carrier], pages, html_delivery_mode)

    evidence_result = validate_visual_evidence(value.get("visual_evidence"), carriers, pages)
    quality_target = max(MIN_RELEASE_SCORE, design_result["quality_target"])
    derived_scores = evidence_result["quality_scores"]
    require(all(score >= quality_target for score in derived_scores.values()), "derived quality score is below the release target")
    declared_scores = value.get("quality_scores")
    require(isinstance(declared_scores, dict), "quality_scores must be an object")
    require(set(declared_scores) >= set(carriers), "quality_scores must cover every requested carrier")
    for carrier in carriers:
        require(declared_scores[carrier] == derived_scores[carrier], f"{carrier} quality score must equal the evidence-derived score")
        evidence = evidence_result["artifacts"][carrier]
        require(carrier_qa[carrier].get("artifact_path") == evidence["path"], f"carrier_qa.{carrier}.artifact_path is not bound to visual evidence")
        require(carrier_qa[carrier].get("artifact_sha256") == evidence["sha256"], f"carrier_qa.{carrier}.artifact_sha256 is not bound to visual evidence")
        require(carrier_qa[carrier].get("evidence_paths") == evidence["evidence_paths"], f"carrier_qa.{carrier}.evidence_paths are not bound to visual evidence")
    require(value.get("hard_failures") == [], "hard_failures must reflect the evidence-derived empty result")
    require(
        evidence_result["open_finding_counts"] == {"P0": 0, "P1": 0},
        "release requires open P0=0 and open P1=0",
    )

    return {
        "ok": True,
        "phase": "release",
        "schema_version": SCHEMA,
        "owner": OWNER,
        "page_count": len(pages),
        "carriers": carriers,
        "quality_target": quality_target,
        "quality_scores": derived_scores,
        "evidence_schema_version": EVIDENCE_SCHEMA,
        "producer_run_id": evidence_result["producer_run_id"],
        "reviewer_run_id": evidence_result["reviewer_run_id"],
        "open_finding_counts": evidence_result["open_finding_counts"],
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
    html = commands.add_parser("validate-html")
    html.add_argument("path", type=Path)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "validate-spec":
            result = validate_spec(args.path)
        elif args.command == "validate-design":
            result = validate_design_packet(load_json(args.path))
        elif args.command == "validate-release":
            result = validate_release_packet(load_json(args.path))
        else:
            result = validate_html_edit_mode_file(args.path)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except ContractError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
