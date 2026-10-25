#!/usr/bin/env python3
"""Schema constants and carrier readers for document visual validation."""

from __future__ import annotations

import hashlib
import json
import math
import re
import struct
import zipfile
import zlib
from pathlib import Path
from typing import Any

SCHEMA = "paishu-content-file-design/document-visual-design-contract-v1"
EVIDENCE_SCHEMA = "paishu-content-file-design/carrier-visual-evidence-v2"
OWNER = "paishu-content-file-design"
CARRIERS = {"html", "web_deck", "pdf", "docx", "pptx"}
HTML_TOOLBAR_BUTTONS = {
    "文字编辑",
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
    "gpt_image_pipeline",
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
    "data-paishu-edit-toggle",
    "data-paishu-asset-replace",
    "data-paishu-export-poster",
    "data-paishu-export-word",
    "data-paishu-export-md",
    "data-paishu-download-pdf",
    "data-paishu-edit-save",
    "data-paishu-edit-export",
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


