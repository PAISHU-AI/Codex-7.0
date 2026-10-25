#!/usr/bin/env python3
"""Offline release-gate tests for the PAISHU document visual contract."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import struct
import tempfile
import unittest
import zipfile
import zlib
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "scripts/validate_document_visual_design_contract.py"
SPEC = importlib.util.spec_from_file_location("document_visual_contract", MODULE_PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)


def write_png(path: Path, width: int = 640, height: int = 360) -> None:
    row = b"\x00" + (b"\x10\x20\x30\xff" * width)
    payload = b"".join(row for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(payload, 9))
        + png_chunk(b"IEND", b"")
    )


def write_pdf(path: Path, page_count: int) -> None:
    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    page_refs = " ".join(f"{index + 3} 0 R" for index in range(page_count)).encode("ascii")
    objects.append(b"<< /Type /Pages /Count " + str(page_count).encode("ascii") + b" /Kids [" + page_refs + b"] >>")
    contents_object = page_count + 3
    for _ in range(page_count):
        objects.append(
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 960 540] "
            + f"/Contents {contents_object} 0 R".encode("ascii")
            + b" >>"
        )
    objects.append(b"<< /Length 0 >>\nstream\n\nendstream")
    data = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for number, body in enumerate(objects, start=1):
        offsets.append(len(data))
        data.extend(f"{number} 0 obj\n".encode("ascii"))
        data.extend(body)
        data.extend(b"\nendobj\n")
    xref_offset = len(data)
    data.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    data.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    data.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode("ascii")
    )
    path.write_bytes(bytes(data))


def write_docx(path: Path) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="xml" ContentType="application/xml"/>
</Types>""",
        )
        archive.writestr(
            "word/document.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:body><w:p><w:r><w:t>PAISHU native DOCX evidence</w:t></w:r></w:p></w:body>
</w:document>""",
        )


def write_pptx(path: Path, slide_count: int) -> None:
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            "[Content_Types].xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="xml" ContentType="application/xml"/>
</Types>""",
        )
        slide_ids = "".join(f'<p:sldId id="{255 + index}"/>' for index in range(1, slide_count + 1))
        archive.writestr(
            "ppt/presentation.xml",
            f'<p:presentation xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:sldIdLst>{slide_ids}</p:sldIdLst></p:presentation>',
        )
        for index in range(1, slide_count + 1):
            archive.writestr(
                f"ppt/slides/slide{index}.xml",
                '<p:sld xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"><p:cSld/></p:sld>',
            )


def base_packet(
    carriers: list[str],
    page_count: int = 1,
    families: list[str] | None = None,
    archetypes: list[str] | None = None,
) -> dict:
    families = families or ["asymmetric-split"] * page_count
    archetypes = archetypes or (["cover"] if page_count == 1 else ["cover"] + ["body"] * (page_count - 2) + ["closing"])
    assert len(families) == page_count
    assert len(archetypes) == page_count
    page_types = {
        page_type: {
            "purpose": f"{page_type} purpose",
            "layout": f"{page_type} layout",
            "title_rule": f"{page_type} title rule",
            "body_rule": f"{page_type} body rule",
            "header_footer_rule": f"{page_type} header footer rule",
            "visual_rule": f"{page_type} visual rule",
        }
        for page_type in MODULE.PPTX_PAGE_TYPES
    }
    pages = []
    for index in range(page_count):
        page_id = f"{index + 1:02d}"
        title = f"Page {page_id}"
        pages.append(
            {
                "page_id": page_id,
                "archetype": archetypes[index],
                "layout_system": families[index],
                "title_text": title,
                "density_budget": {"min": 0.2, "max": 0.8, "actual": 0.5},
                "whitespace_budget": {
                    "intent": "approved breathing room",
                    "max_unassigned_ratio": 0.2,
                    "actual_unassigned_ratio": 0.1,
                },
                "title_line_break_lock": [title],
                "text_safe_zone": {"left": 0.05, "top": 0.05, "right": 0.95, "bottom": 0.95},
                "visual_metaphor": f"visual anchor {page_id}",
                "assets": [
                    {
                        "type": "structured_graphic",
                        "purpose": "support the page judgment",
                        "placement": "inside the visual well",
                        "evidence_method": "carrier-native all-page render",
                    }
                ],
                "editable_layers": sorted(MODULE.EDITABLE_LAYERS),
                "carrier_mappings": {
                    "design_source": "shared semantic design source",
                    "html": "semantic browser document",
                    "web_deck": "browser-native horizontal slide",
                    "pdf": "validated print artifact",
                    "docx": "native editable Word document",
                    "pptx": "native editable PowerPoint slide",
                },
            }
        )
    return {
        "schema_version": MODULE.SCHEMA,
        "owner": MODULE.OWNER,
        "visual_direction": {
            "frozen": True,
            "theme": "A16 作战手册",
            "scenario_engine": "operations",
            "visual_skin": "evidence-led editorial system",
            "colors_background": "documented neutral palette",
            "main_visual_strategy": "page-specific no-text anchors",
            "chart_skin": "editable evidence graphics",
            "design_source": {
                "path": "/tmp/paishu-design-source.html",
                "role": "design source",
                "validation": "basic render check",
            },
            "carriers": carriers,
        },
        "typography_layout_specification": {
            "typographic_hierarchy": "H1/H2/body/list/table/chart/caption/footer",
            "font_policy": "Noto Sans CJK SC with verified CJK coverage",
            "line_height_policy": "carrier-native readable line height",
            "spacing_policy": "separate paragraph, section, table, and note spacing",
            "grid_policy": "safe area, content grid, and background are separate",
            "pagination_policy": "protect headings, tables, and paragraph continuity",
            "carrier_typography": {carrier: f"native {carrier} typography" for carrier in MODULE.CARRIERS},
        },
        "pptx_layout_specification": {
            "slide_size": {
                "aspect_ratio": "16:9",
                "width_in": 13.333,
                "height_in": 7.5,
                "design_pixels": "1920x1080",
            },
            "page_types": page_types,
            "header_footer_policy": "keep running layers outside the body live area",
            "body_layout_policy": "one judgment per slide inside a 5%-7% safe zone",
            "title_policy": "freeze title lines by page type",
            "font_policy": "use CJK-complete editable fonts",
            "font_size_policy": "cover 44-56pt and body 20-28pt",
            "color_theme_policy": "one restrained accent with sufficient contrast",
            "theme_policy": "theme controls structure, density, rhythm, and visual language",
        },
        "pptx_visual_enrichment": {
            "enabled_by_default": True,
            "beautification_stage": "freeze page types, visual wells, grid, hierarchy, and reading order",
            "visual_asset_budget": {page_type: f"{page_type} visual budget" for page_type in MODULE.PPTX_PAGE_TYPES},
            "realistic_style_policy": "select realistic visuals by topic and evidence boundary",
            "gpt_image_2_pipeline": {
                "vertical_owner": "gpt-image-2-ppt-expert",
                "engine": "gpt-image-2-visual-engine",
                "execution_path": "system-built-in-gpt-image-2",
                "external_or_code_fallback_allowed": False,
            },
            "image_slot_policy": "bind slide, purpose, ratio, crop, safe zone, and fallback",
            "no_text_image_policy": "keep normal title, body, and data out of generated images",
            "editable_layer_boundary": "keep title, body, data, charts, shapes, masks, overlays, and page numbers editable",
            "factual_integrity_policy": "do not fabricate real cases, screenshots, orders, or results",
            "qa_policy": "run PPTX -> PDF -> all-page images and inspect every slide",
        },
        "web_deck_layout_specification": {
            "design_aspect_ratio": "16:9",
            "viewport_policy": "responsive viewport with frozen slide safe zones",
            "page_track_policy": "one slide per horizontal state",
            "navigation_policy": "keyboard, wheel, touch, and pagination",
            "overview_policy": "Escape toggles the slide overview",
            "motion_fallback_policy": "prefers-reduced-motion disables nonessential motion",
            "asset_delivery_policy": "entry HTML declares local assets",
            "qa_policy": "inspect every slide and interaction state",
        },
        "html_edit_mode_specification": {
            "enabled": True,
            "module_marker": "PAISHU_HTML_EDIT_MODE_V1",
            "runtime_revision": 2,
            "toolbar_buttons": sorted(MODULE.HTML_TOOLBAR_BUTTONS),
            "toggle_position": "top_right",
            "editable_text_scope": "all_generated_visible_text",
            "asset_replacement_policy": "替换素材 selects a 本地图片 and 写入新版 HTML",
            "save_policy": "browser_local_storage",
            "export_policy": "download_new_html_with_assets",
            "multi_export_policy": "Export MD, Word DOCX, 海报 PNG, and PDF",
            "export_exclusion_policy": "Exclude 工具栏, 编辑模式开关, 状态提示, and 文件选择器",
            "poster_pdf_visual_policy": "Preserve 背景, 内容, 素材, 颜色, 排版, and HTML 视觉快照",
            "canvas_fallback_policy": "Use Canvas fallback for PNG and PDF",
            "canvas_text_fit_policy": "Use 自动换行, 自动缩小字号, 容器 bounds, 省略, and prevent 重叠",
            "document_identity_policy": "stable data-paishu-document-id",
            "editor_chrome_exclusion_policy": "exclude editor chrome from print and exports",
            "offline_dependency_policy": "固定版本 vendor bytes with SHA-256 verification are 内联 for 离线 use",
            "media_budget_policy": "图片 and 视频 budgets include 累计 limits and 拒绝 over-budget replacements",
            "format_validation_policy": "validate PNG, PDF, and DOCX file 签名 before download",
            "retry_policy": "失败 actions expose 重试 and 禁止降级 to another file type",
            "editable_html_exception_policy": "保存新版 HTML must 保留 the 编辑器 runtime",
            "qa_policy": "verify toolbar, editing, assets, saves, exports, fallback, and text fit",
        },
        "cross_format_conversion": {
            **{flag: True for flag in MODULE.CONVERSION_CONTRACT_FLAGS},
            "design_source_artifact": {
                "path": "/tmp/paishu-design-source.html",
                "role": "design_source",
                "also_delivery_format": "html" in carriers or "web_deck" in carriers,
                "basic_render_check": True,
            },
            "conversion_principle": "HTML/PDF/DOCX/PPTX share content and contract; HTML is not the universal layout master for DOCX or PPTX.",
            "carrier_roles": {carrier: f"native {carrier} role" for carrier in MODULE.CARRIERS},
        },
        "pages": pages,
        "theme_distinction": {
            "comparison_required": True,
            "color_only": False,
            "structure_distinct": True,
            "difference_axes": ["page_archetype", "layout_system", "density", "narrative_rhythm"],
        },
        "continuity": {flag: False for flag in MODULE.CONTINUITY_FLAGS},
        "quality_target": MODULE.MIN_RELEASE_SCORE,
        "hard_failures": [],
    }


def common_carrier_qa(artifact: Path, artifact_sha: str, pages: list[dict], evidence_paths: list[str]) -> dict:
    return {
        "applicable": True,
        "artifact_path": str(artifact),
        "artifact_sha256": artifact_sha,
        "checked_page_ids": [page["page_id"] for page in pages],
        "evidence_paths": evidence_paths,
        "title_line_checks": {page["page_id"]: page["title_line_break_lock"] for page in pages},
        "all_pages_checked": True,
    }


def html_qa_flags() -> dict:
    return {
        "edit_mode_toggle_checked": True,
        "all_visible_text_click_edit_checked": True,
        "asset_replace_checked": True,
        "browser_local_save_checked": True,
        "export_new_html_checked": True,
        "export_html_assets_checked": True,
        "export_md_checked": True,
        "export_word_docx_checked": True,
        "export_poster_png_checked": True,
        "download_pdf_checked": True,
        "export_chrome_excluded_checked": True,
        "poster_pdf_visual_consistency_checked": True,
        "canvas_fallback_checked": True,
        "canvas_text_fit_checked": True,
    }


def materialize_release(root: Path, packet: dict) -> dict:
    run_id = "run-release-positive"
    producer_run_id = "producer-run-001"
    reviewer_run_id = "reviewer-run-002"
    pages = packet["pages"]
    carrier_evidence: dict[str, dict] = {}
    receipt_sets: dict[str, dict] = {}
    carrier_qa: dict[str, dict] = {}
    quality_scores: dict[str, float] = {}
    root.mkdir(parents=True, exist_ok=True)

    for carrier in packet["visual_direction"]["carriers"]:
        suffix = "html" if carrier in {"html", "web_deck"} else carrier
        artifact = root / f"artifact-{carrier}.{suffix}"
        if carrier == "html":
            sections = "".join(f'<section data-page-id="{page["page_id"]}">{page["title_text"]}</section>' for page in pages)
            artifact.write_text(f"<html><body>{sections}</body></html>", encoding="utf-8")
        elif carrier == "web_deck":
            slides = "".join(f'<section data-slide-id="{page["page_id"]}">{page["title_text"]}</section>' for page in pages)
            artifact.write_text(f"<html><body>{slides}</body></html>", encoding="utf-8")
        elif carrier == "pdf":
            write_pdf(artifact, len(pages))
        elif carrier == "docx":
            write_docx(artifact)
        elif carrier == "pptx":
            write_pptx(artifact, len(pages))
        else:
            raise AssertionError(carrier)

        artifact_sha = sha256(artifact)
        records = []
        evidence_paths = []
        for page in pages:
            image = root / f"{carrier}-{page['page_id']}.png"
            write_png(image)
            evidence_paths.append(str(image))
            records.append(
                {
                    "page_id": page["page_id"],
                    "artifact_sha256": artifact_sha,
                    "evidence_path": str(image),
                    "evidence_sha256": sha256(image),
                    "width_px": 640,
                    "height_px": 360,
                    "archetype": page["archetype"],
                    "layout_family": page["layout_system"],
                    "observed_title_lines": page["title_line_break_lock"],
                    "checks": {check: True for check in MODULE.VISUAL_REVIEW_CHECKS},
                    "findings": [],
                    "quality_scores": {
                        "color": 18,
                        "typography": 18,
                        "spacing_alignment": 18,
                        "hierarchy_flow": 14,
                        "image_quality": 13,
                        "consistency": 9,
                    },
                }
            )
        evidence = {
            "artifact_path": str(artifact),
            "artifact_sha256": artifact_sha,
            "actual_page_count": len(pages),
            "render_method": MODULE.CARRIER_RENDER_METHODS[carrier],
            "pages": records,
        }
        if carrier in {"docx", "pptx"}:
            rendered_pdf = root / f"rendered-{carrier}.pdf"
            write_pdf(rendered_pdf, len(pages))
            evidence["rendered_pdf_path"] = str(rendered_pdf)
            evidence["rendered_pdf_sha256"] = sha256(rendered_pdf)
        carrier_evidence[carrier] = evidence

        artifact_id = f"artifact-{carrier}-001"
        manifest_path = root / f"artifact-manifest-{carrier}.json"
        qa_path = root / f"qa-evidence-{carrier}.json"
        delivery_path = root / f"delivery-package-{carrier}.json"
        write_json(
            manifest_path,
            {
                "schema_version": MODULE.BPLUS_SCHEMAS["artifact_manifest"],
                "run_id": run_id,
                "artifact_id": artifact_id,
                "artifact_type": carrier,
                "path": str(artifact),
                "owner": MODULE.OWNER,
                "final_owner": "paishu-content-design-agent",
                "version": "v1.0",
                "sha256": artifact_sha,
                "status": "final",
                "validation": ["carrier-native all-page visual evidence"],
            },
        )
        write_json(
            qa_path,
            {
                "schema_version": MODULE.BPLUS_SCHEMAS["qa_evidence"],
                "run_id": run_id,
                "overall_status": "pass",
                "checks": [
                    {
                        "name": f"artifact:{artifact_id}",
                        "status": "pass",
                        "evidence": artifact_sha,
                        "owner": reviewer_run_id,
                    }
                ],
            },
        )
        write_json(
            delivery_path,
            {
                "schema_version": MODULE.BPLUS_SCHEMAS["delivery_package"],
                "run_id": run_id,
                "status": "complete",
                "final_artifacts": [str(artifact)],
                "intermediate_artifacts": evidence_paths,
                "editable_sources": [str(artifact)] if carrier in {"html", "web_deck", "docx", "pptx"} else [],
                "blocked_items": [],
                "closeout": {"mutation_authority": False, "memory_proposal": "none"},
            },
        )
        receipt_sets[carrier] = {
            "artifact_id": artifact_id,
            "artifact_manifest": {"path": str(manifest_path), "sha256": sha256(manifest_path)},
            "qa_evidence": {"path": str(qa_path), "sha256": sha256(qa_path)},
            "delivery_package": {"path": str(delivery_path), "sha256": sha256(delivery_path)},
        }

        qa = common_carrier_qa(artifact, artifact_sha, pages, evidence_paths)
        if carrier == "html":
            qa.update(html_qa_flags())
        elif carrier == "web_deck":
            qa.update(html_qa_flags())
            qa.update(
                {
                    "entry_html_opened": True,
                    "design_16_9_checked": True,
                    "horizontal_pagination_checked": True,
                    "keyboard_navigation_checked": True,
                    "wheel_navigation_checked": True,
                    "touch_navigation_checked": True,
                    "pagination_navigation_checked": True,
                    "esc_overview_checked": True,
                    "focus_visibility_checked": True,
                    "reduced_motion_checked": True,
                }
            )
        elif carrier == "pdf":
            qa.update({"page_count": len(pages), "raster_page_count": len(pages)})
        elif carrier == "docx":
            qa.update(
                {
                    "native_structure": True,
                    "content_extractable": True,
                    "pagination_protection_checked": True,
                }
            )
        elif carrier == "pptx":
            qa.update(
                {
                    "slide_count": len(pages),
                    "converted_to_pdf": True,
                    "pdf_page_count": len(pages),
                    "image_page_count": len(pages),
                }
            )
        carrier_qa[carrier] = qa
        quality_scores[carrier] = 90.0

    packet["carrier_qa"] = carrier_qa
    packet["quality_scores"] = quality_scores
    packet["visual_evidence"] = {
        "schema_version": MODULE.EVIDENCE_SCHEMA,
        "run_id": run_id,
        "producer_run_id": producer_run_id,
        "reviewer_run_id": reviewer_run_id,
        "carriers": carrier_evidence,
        "bplus_receipts": receipt_sets,
    }
    return packet


class ContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="paishu-visual-contract-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def release(self, carriers: list[str], **kwargs: object) -> dict:
        return materialize_release(self.root, base_packet(carriers, **kwargs))

    def assert_rejected(self, packet: dict, contains: str | None = None) -> None:
        with self.assertRaises(MODULE.ContractError) as raised:
            MODULE.validate_release_packet(packet)
        if contains:
            self.assertIn(contains, str(raised.exception))

    def rewrite_receipt(self, packet: dict, carrier: str, receipt_name: str, mutate: object) -> None:
        receipt = packet["visual_evidence"]["bplus_receipts"][carrier][receipt_name]
        path = Path(receipt["path"])
        value = json.loads(path.read_text(encoding="utf-8"))
        mutate(value)
        write_json(path, value)
        receipt["sha256"] = sha256(path)

    def test_specification_and_evidence_schema_pass(self) -> None:
        result = MODULE.validate_spec(ROOT / "references/document-visual-design-contract.md")
        self.assertTrue(result["ok"])
        self.assertEqual(result["evidence_schema_version"], MODULE.EVIDENCE_SCHEMA)

    def test_duplicate_json_keys_are_rejected(self) -> None:
        path = self.root / "duplicate.json"
        path.write_text('{"additionalProperties": false, "additionalProperties": {"const": true}}', encoding="utf-8")
        with self.assertRaisesRegex(MODULE.ContractError, "duplicate JSON object key"):
            MODULE.load_json(path)

    def test_design_gate_passes_without_post_export_evidence(self) -> None:
        result = MODULE.validate_design_packet(base_packet(["html"]))
        self.assertEqual(result["phase"], "design")
        self.assertEqual(result["quality_target"], 90)

    def test_positive_native_carrier_fixtures(self) -> None:
        cases = [["html"], ["web_deck"], ["pdf"], ["docx"], ["pptx", "web_deck"]]
        for index, carriers in enumerate(cases):
            with self.subTest(carriers=carriers):
                case_root = self.root / f"case-{index}"
                packet = materialize_release(case_root, base_packet(carriers))
                result = MODULE.validate_release_packet(packet)
                self.assertEqual(result["hard_failure_count"], 0)
                self.assertEqual(result["open_finding_counts"], {"P0": 0, "P1": 0})
                self.assertTrue(all(score >= 90 for score in result["quality_scores"].values()))

    def test_positive_long_pptx_layout_fixture(self) -> None:
        families = ["cover", "body-a", "body-b", "body-c", "body-d", "body-a", "body-b", "body-c", "body-d", "body-a", "closing"]
        archetypes = ["cover"] + ["body"] * 9 + ["closing"]
        packet = self.release(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes)
        result = MODULE.validate_release_packet(packet)
        self.assertEqual(result["page_count"], 11)

    def test_positive_independent_dominant_layout_exception(self) -> None:
        families = ["cover", "main", "main", "alt-a", "main", "main", "alt-b", "main", "main", "alt-a", "closing"]
        archetypes = ["cover"] + ["body"] * 9 + ["closing"]
        packet = self.release(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes)
        pptx = packet["visual_evidence"]["carriers"]["pptx"]
        pptx["layout_diversity_exception"] = {
            "approved": True,
            "reviewer_run_id": packet["visual_evidence"]["reviewer_run_id"],
            "artifact_sha256": pptx["artifact_sha256"],
            "layout_family": "main",
            "observed_ratio": 6 / 9,
            "reason": "The independent reviewer confirmed the recurring method frame is necessary and every occurrence differs in content and evidence.",
        }
        MODULE.validate_release_packet(packet)

    def test_artifact_missing_empty_symlink_unreadable_and_sha_mismatch_fail(self) -> None:
        for condition in ("missing", "empty", "symlink", "sha"):
            with self.subTest(condition=condition):
                packet = materialize_release(self.root / condition, base_packet(["html"]))
                artifact = Path(packet["visual_evidence"]["carriers"]["html"]["artifact_path"])
                if condition == "missing":
                    artifact.unlink()
                elif condition == "empty":
                    artifact.write_bytes(b"")
                elif condition == "symlink":
                    target = artifact.with_name("target.html")
                    target.write_text("<html>target</html>", encoding="utf-8")
                    artifact.unlink()
                    artifact.symlink_to(target)
                else:
                    packet["visual_evidence"]["carriers"]["html"]["artifact_sha256"] = "0" * 64
                self.assert_rejected(packet)

        packet = materialize_release(self.root / "unreadable", base_packet(["html"]))
        artifact_value = packet["visual_evidence"]["carriers"]["html"]
        artifact = Path(artifact_value["artifact_path"])
        original_open = Path.open

        def deny_selected(path: Path, *args: object, **kwargs: object):
            if path == artifact:
                raise PermissionError("read denied")
            return original_open(path, *args, **kwargs)

        with mock.patch.object(Path, "open", deny_selected):
            self.assert_rejected(packet, "cannot hash")

    def test_page_evidence_missing_duplicate_undecodable_tampered_and_small_fail(self) -> None:
        packet = self.release(["html"])
        record = packet["visual_evidence"]["carriers"]["html"]["pages"][0]
        Path(record["evidence_path"]).unlink()
        self.assert_rejected(packet)

        packet = materialize_release(self.root / "duplicate", base_packet(["html"], page_count=2, families=["a", "b"], archetypes=["cover", "closing"]))
        records = packet["visual_evidence"]["carriers"]["html"]["pages"]
        records[1]["evidence_path"] = records[0]["evidence_path"]
        records[1]["evidence_sha256"] = records[0]["evidence_sha256"]
        self.assert_rejected(packet, "duplicate page evidence path")

        for condition in ("undecodable", "tampered", "small"):
            with self.subTest(condition=condition):
                packet = materialize_release(self.root / condition, base_packet(["html"]))
                record = packet["visual_evidence"]["carriers"]["html"]["pages"][0]
                image = Path(record["evidence_path"])
                if condition == "undecodable":
                    image.write_bytes(b"not-an-image")
                    record["evidence_sha256"] = sha256(image)
                elif condition == "tampered":
                    data = bytearray(image.read_bytes())
                    data[len(data) // 2] ^= 0x01
                    image.write_bytes(bytes(data))
                    record["evidence_sha256"] = sha256(image)
                else:
                    write_png(image, 320, 200)
                    record.update({"evidence_sha256": sha256(image), "width_px": 320, "height_px": 200})
                self.assert_rejected(packet)

    def test_page_artifact_binding_count_coverage_and_order_fail(self) -> None:
        packet = self.release(["html"])
        packet["visual_evidence"]["carriers"]["html"]["pages"][0]["artifact_sha256"] = "0" * 64
        self.assert_rejected(packet, "not bound")

        packet = materialize_release(self.root / "count", base_packet(["html"]))
        packet["visual_evidence"]["carriers"]["html"]["actual_page_count"] = 2
        self.assert_rejected(packet, "actual_page_count")

        packet = materialize_release(self.root / "coverage", base_packet(["html"], page_count=2, families=["a", "b"], archetypes=["cover", "closing"]))
        packet["visual_evidence"]["carriers"]["html"]["pages"].pop()
        self.assert_rejected(packet, "cover every actual page")

        packet = materialize_release(self.root / "order", base_packet(["html"], page_count=2, families=["a", "b"], archetypes=["cover", "closing"]))
        packet["visual_evidence"]["carriers"]["html"]["pages"].reverse()
        self.assert_rejected(packet, "frozen page order")

    def test_producer_and_reviewer_must_differ(self) -> None:
        packet = self.release(["html"])
        packet["visual_evidence"]["reviewer_run_id"] = packet["visual_evidence"]["producer_run_id"]
        self.assert_rejected(packet, "must differ")

    def test_open_p0_and_p1_fail(self) -> None:
        for severity in ("P0", "P1"):
            with self.subTest(severity=severity):
                packet = materialize_release(self.root / severity, base_packet(["html"]))
                packet["visual_evidence"]["carriers"]["html"]["pages"][0]["findings"] = [
                    {"severity": severity, "status": "open", "location": "page 01", "check_id": "layout-overlap"}
                ]
                self.assert_rejected(packet, f"open {severity}")

    def test_six_dimension_score_declared_score_and_hard_failure_fail(self) -> None:
        packet = self.release(["html"])
        packet["visual_evidence"]["carriers"]["html"]["pages"][0]["quality_scores"]["consistency"] = 8
        self.assert_rejected(packet, "below 90")

        packet = materialize_release(self.root / "declared", base_packet(["html"]))
        packet["quality_scores"]["html"] = 91
        self.assert_rejected(packet, "must equal")

        packet = materialize_release(self.root / "hard", base_packet(["html"]))
        packet["hard_failures"] = ["declared failure"]
        self.assert_rejected(packet, "hard_failures")

        packet = materialize_release(self.root / "check", base_packet(["html"]))
        packet["visual_evidence"]["carriers"]["html"]["pages"][0]["checks"]["no_overlap"] = False
        self.assert_rejected(packet, "failed visual check")

    def test_quality_target_below_90_fails_at_design_gate(self) -> None:
        packet = base_packet(["html"])
        packet["quality_target"] = 89
        with self.assertRaisesRegex(MODULE.ContractError, "at least 90"):
            MODULE.validate_design_packet(packet)

    def test_pptx_fewer_than_four_layout_families_fails(self) -> None:
        families = ["a", "b", "c", "a", "b", "c", "a", "b", "c", "a", "b"]
        archetypes = ["cover"] + ["body"] * 9 + ["closing"]
        packet = self.release(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes)
        self.assert_rejected(packet, "at least four layout families")

    def test_pptx_more_than_three_consecutive_equal_layouts_fails(self) -> None:
        families = ["a", "a", "a", "a", "b", "b", "c", "c", "d", "d", "e"]
        archetypes = ["cover"] + ["body"] * 9 + ["closing"]
        packet = self.release(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes)
        self.assert_rejected(packet, "more than three consecutive")

    def test_pptx_dominant_body_layout_requires_exact_independent_exception(self) -> None:
        families = ["cover", "main", "main", "alt-a", "main", "main", "alt-b", "main", "main", "alt-a", "closing"]
        archetypes = ["cover"] + ["body"] * 9 + ["closing"]
        packet = self.release(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes)
        self.assert_rejected(packet, "requires an independent exception")

        packet = materialize_release(
            self.root / "bad-exception",
            base_packet(["pptx", "web_deck"], page_count=11, families=families, archetypes=archetypes),
        )
        pptx = packet["visual_evidence"]["carriers"]["pptx"]
        pptx["layout_diversity_exception"] = {
            "approved": True,
            "reviewer_run_id": "different-reviewer",
            "artifact_sha256": pptx["artifact_sha256"],
            "layout_family": "main",
            "observed_ratio": 6 / 9,
            "reason": "not bound to the independent reviewer run",
        }
        self.assert_rejected(packet, "reviewer mismatch")

    def test_bplus_receipt_hash_run_artifact_and_delivery_cross_bind_fail(self) -> None:
        packet = self.release(["html"])
        packet["visual_evidence"]["bplus_receipts"]["html"]["artifact_manifest"]["sha256"] = "0" * 64
        self.assert_rejected(packet, "SHA-256 mismatch")

        packet = materialize_release(self.root / "run", base_packet(["html"]))
        self.rewrite_receipt(packet, "html", "artifact_manifest", lambda value: value.update({"run_id": "other-run"}))
        self.assert_rejected(packet, "run_id mismatch")

        packet = materialize_release(self.root / "artifact", base_packet(["html"]))
        self.rewrite_receipt(packet, "html", "artifact_manifest", lambda value: value.update({"artifact_id": "other-artifact"}))
        self.assert_rejected(packet, "artifact_id mismatch")

        packet = materialize_release(self.root / "qa", base_packet(["html"]))
        self.rewrite_receipt(
            packet,
            "html",
            "qa_evidence",
            lambda value: value["checks"][0].update({"evidence": "0" * 64}),
        )
        self.assert_rejected(packet, "artifact SHA-256 mismatch")

        packet = materialize_release(self.root / "delivery", base_packet(["html"]))
        self.rewrite_receipt(packet, "html", "delivery_package", lambda value: value.update({"final_artifacts": []}))
        self.assert_rejected(packet, "does not include the artifact")

    def test_each_carrier_requires_its_native_render_method(self) -> None:
        cases = [
            (["html"], "html"),
            (["web_deck"], "web_deck"),
            (["pdf"], "pdf"),
            (["docx"], "docx"),
            (["pptx", "web_deck"], "pptx"),
        ]
        for index, (carriers, target) in enumerate(cases):
            with self.subTest(target=target):
                packet = materialize_release(self.root / f"render-{index}", base_packet(carriers))
                packet["visual_evidence"]["carriers"][target]["render_method"] = "declared_only"
                self.assert_rejected(packet, "render_method")

    def test_docx_and_pptx_require_real_rendered_pdf(self) -> None:
        for index, (carriers, target) in enumerate([(["docx"], "docx"), (["pptx", "web_deck"], "pptx")]):
            with self.subTest(target=target):
                packet = materialize_release(self.root / f"rendered-pdf-{index}", base_packet(carriers))
                packet["visual_evidence"]["carriers"][target].pop("rendered_pdf_path")
                self.assert_rejected(packet, "rendered_pdf_path")

    def test_flattened_or_invalid_native_artifacts_fail(self) -> None:
        packet = self.release(["pdf"])
        artifact = Path(packet["visual_evidence"]["carriers"]["pdf"]["artifact_path"])
        artifact.write_bytes(b"not a PDF")
        digest = sha256(artifact)
        packet["visual_evidence"]["carriers"]["pdf"]["artifact_sha256"] = digest
        packet["carrier_qa"]["pdf"]["artifact_sha256"] = digest
        self.assert_rejected(packet, "not a PDF")

        for index, (carriers, target) in enumerate([(["docx"], "docx"), (["pptx", "web_deck"], "pptx")]):
            with self.subTest(target=target):
                packet = materialize_release(self.root / f"invalid-office-{index}", base_packet(carriers))
                artifact = Path(packet["visual_evidence"]["carriers"][target]["artifact_path"])
                artifact.write_bytes(b"flattened screenshot")
                digest = sha256(artifact)
                packet["visual_evidence"]["carriers"][target]["artifact_sha256"] = digest
                packet["carrier_qa"][target]["artifact_sha256"] = digest
                self.assert_rejected(packet, "cannot inspect")

    def test_web_deck_without_real_slide_markers_fails(self) -> None:
        packet = self.release(["web_deck"])
        artifact = Path(packet["visual_evidence"]["carriers"]["web_deck"]["artifact_path"])
        artifact.write_text("<html><body>declared deck only</body></html>", encoding="utf-8")
        digest = sha256(artifact)
        packet["visual_evidence"]["carriers"]["web_deck"]["artifact_sha256"] = digest
        packet["carrier_qa"]["web_deck"]["artifact_sha256"] = digest
        self.assert_rejected(packet, "data-slide-id")


if __name__ == "__main__":
    unittest.main()
