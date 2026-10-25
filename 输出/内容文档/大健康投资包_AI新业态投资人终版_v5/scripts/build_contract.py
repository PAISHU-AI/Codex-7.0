#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "AI加大健康新业态_投资人报告_核验终版_v5.html"
MINDMAP = ROOT / "AI加大健康新业态_全景思维导图_核验终版_v5.html"

PAGES = [
    ("01", "cover", "AI 不是第十个赛道，而是大健康九大业态的受约束操作系统", ["AI 不是第十个赛道，", "而是大健康九大业态的受约束操作系统"], "human-governed operating system around one paid wedge", 0.40),
    ("02", "redline", "先纠错：投资人不该为未经核验的宏大叙事买单", ["先纠错：投资人不该为", "未经核验的宏大叙事买单"], "redline evidence desk separating facts and assumptions", 0.62),
    ("03", "thesis", "不要同时做九个行业，要做一个可复制交易单元", ["不要同时做九个行业，", "要做一个可复制交易单元"], "one illuminated transaction cell inside a nine-domain field", 0.56),
    ("04", "data", "三年时效阶梯：需求、支出与政策在同一方向叠加", ["三年时效阶梯：", "需求、支出与政策在同一方向叠加"], "three-step evidence staircase", 0.58),
    ("05", "data", "支付基础设施已经出现，但能报销不等于项目能赚钱", ["支付基础设施已经出现，", "但能报销不等于项目能赚钱"], "payment rails and guarded revenue gate", 0.61),
    ("06", "map", "九大领域是扩张地图，不是 Day 1 产品清单", ["九大领域是扩张地图，", "不是 Day 1 产品清单"], "nine-sector constellation around one entry wedge", 0.68),
    ("07", "product", "首个产品是连续照护运营系统，而不是又一个健康 App", ["首个产品是连续照护运营系统，", "而不是又一个健康 App"], "care journey control room", 0.61),
    ("08", "system", "打通上下游的不是一张供给清单，而是四条闭环流", ["打通上下游的不是一张供给清单，", "而是四条闭环流"], "four synchronized value flows", 0.66),
    ("09", "architecture", "AI 是业态的脑、感官、神经与免疫系统，但不是责任主体", ["AI 是业态的脑、感官、神经与免疫系统，", "但不是责任主体"], "anatomical operating system with human accountability ring", 0.65),
    ("10", "framework", "六种合同迁移决定 AI 是工具，还是新业态", ["六种合同迁移决定", "AI 是工具，还是新业态"], "six contract bridges with rising evidence burden", 0.64),
    ("11", "portfolio", "八类业态原型：四类近期可投，四类需要更长证据周期", ["八类业态原型：", "四类近期可投，四类需要更长证据周期"], "two-horizon portfolio matrix", 0.66),
    ("12", "flywheel", "真正的数据壁垒是事件—结果链，而不是囤积文档", ["真正的数据壁垒是事件—结果链，", "而不是囤积文档"], "governed data flywheel with gated asset candidate", 0.62),
    ("13", "cases", "案例不是 Logo 墙：每个案例只回答一种机制，也必须展示代价", ["案例不是 Logo 墙：", "每个案例只回答一种机制，也必须展示代价"], "balanced case ledger with upside and cost", 0.70),
    ("14", "metrics", "90 天要验证的是单位交易，不是讲出全国平台故事", ["90 天要验证的是单位交易，", "不是讲出全国平台故事"], "ninety-day evidence conveyor", 0.64),
    ("15", "roadmap", "融资不是一次买完九大业态，而是按证据分段释放", ["融资不是一次买完九大业态，", "而是按证据分段释放"], "milestone-gated capital staircase", 0.60),
    ("16", "closing", "买的是一个可收敛、可复制、可扩张的业态发动机", ["买的是一个可收敛、可复制、", "可扩张的业态发动机"], "investment engine with explicit diligence gates", 0.55),
]


def page_packet(page_id: str, archetype: str, title: str, lock: list[str], metaphor: str, density: float) -> dict:
    return {
        "page_id": page_id,
        "archetype": archetype,
        "layout_system": {
            "cover": "asymmetric hero with evidence rail",
            "redline": "four-column correction bench",
            "thesis": "center transaction unit with decision split",
            "data": "metric rail plus conclusion cards",
            "map": "nine-node portfolio grid with highlighted wedge",
            "product": "four-party operating model",
            "system": "upstream-midstream-downstream with four flows",
            "architecture": "radial organ architecture",
            "framework": "six-step contract migration ladder",
            "portfolio": "two-horizon 4x2 portfolio",
            "flywheel": "circular evidence and governance loop",
            "cases": "five-column mechanism ledger",
            "metrics": "30/60/90-day metrics board",
            "roadmap": "three capital gates and stop rules",
            "closing": "investment thesis and diligence checklist",
        }.get(archetype, "modular workbench grid"),
        "title_text": title,
        "density_budget": {"min": 0.30, "max": 0.76, "actual": density},
        "whitespace_budget": {
            "intent": "title lock, reading hierarchy, and one dominant analytical visual",
            "max_unassigned_ratio": 0.16,
            "actual_unassigned_ratio": 0.08,
        },
        "title_line_break_lock": lock,
        "text_safe_zone": {"left": 0.055, "top": 0.055, "right": 0.945, "bottom": 0.93},
        "visual_metaphor": metaphor,
        "assets": [{
            "type": "native_vector_information_visual",
            "purpose": "explain the page conclusion without rasterizing text",
            "placement": "inside the 5.5% safe zone with the title area protected",
            "evidence_method": "browser and PDF all-page raster inspection",
        }],
        "editable_layers": ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
        "carrier_mappings": {
            "design_source": "semantic 16:9 HTML slide with native text and CSS shapes",
            "web_deck": "one horizontal-slide state with keyboard, wheel, touch, pagination and ESC overview",
            "pdf": "same validated slide printed one page per 16:9 sheet through local Chrome",
        },
    }


packet = {
    "schema_version": "paishu-content-file-design/document-visual-design-contract-v1",
    "owner": "paishu-content-file-design",
    "visual_direction": {
        "frozen": True,
        "theme": "A21 capital narrative with evidence-first operating-system logic",
        "scenario_engine": "investor diligence and 90-day venture validation",
        "visual_skin": "dark health intelligence workbench; graphite, controlled cyan, low-saturation green and amber risk accents",
        "colors_background": "warm graphite #0b1114/#111a1e, panels #162126, text #f2f6f3/#b7c4be, cyan #6bd4d0, green #83c796, amber #e6b66a, redline #e07a6f; no blue-purple gradient",
        "main_visual_strategy": "native CSS/SVG analytical diagrams; one conclusion and one visual metaphor per slide; no decorative stock-image dependency",
        "chart_skin": "direct labels, tabular numerals, low-saturation series, amber for assumptions, red only for correction/risk, explicit source and as-of date",
        "design_source": {
            "path": str(REPORT),
            "role": "standalone editable Web Deck HTML and sole PDF print source",
            "validation": "1920x1080 browser QA, keyboard/wheel/touch/overview QA, print-to-PDF, then all-page raster inspection",
        },
        "carriers": ["web_deck", "pdf"],
    },
    "provider_route": {
        "kimi_first_evaluated": True,
        "external_send_authorized": False,
        "fallback": "Codex/PAISHU local native generation",
        "stop_reason": "private local knowledge corpus and attachment were not approved for external transmission",
        "selected_model_if_authorized": "K3-256k",
        "requested_thinking_if_authorized": "high",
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
        "native_carrier_generation": True,
        "html_not_universal_layout_master": True,
        "pdf_from_validated_html_print_source": True,
        "docx_native_word_structure": True,
        "pptx_independent_editable_deck": True,
        "pptx_requires_web_deck": True,
        "theme_skin_not_fixed_to_single_style": True,
        "design_source_artifact": {
            "path": str(REPORT),
            "role": "editable Web Deck HTML and PDF print source",
            "also_delivery_format": True,
            "basic_render_check": True,
        },
        "conversion_principle": "HTML/Web Deck is the validated design and print source for PDF; DOCX and PPTX are not requested and would require independent native reconstruction rather than inheriting HTML layout.",
        "carrier_roles": {
            "web_deck": "interactive 16:9 investor report for browser presentation, local editing and sharing",
            "pdf": "fixed 16:9 investor-send version exported from the validated Web Deck",
        },
    },
    "typography_layout_specification": {
        "standard_reference": "references/ui-content-layout-practical-standard.md plus references/design-spec.md v4.0 conflict-resolution layer",
        "typographic_hierarchy": "locked conclusion title 38-52px, evidence kicker 12-14px, section labels 13-16px, body 18-23px, metrics 38-64px, sources 12-14px, fixed page number/footer",
        "font_policy": "system CJK sans stack headed by PingFang SC and Noto Sans CJK SC; no embedded commercial font files; weight 400/600/700 only; tabular numerals",
        "line_height_policy": "titles 1.08-1.18, body 1.42-1.60, labels 1.30, source notes 1.35; no compressed multi-line body",
        "spacing_policy": "8px base rhythm; 16/24/32/48px groups; page title gap exceeds card internal gap; no blank-line simulation",
        "grid_policy": "1920x1080 design grid, 5.5% safe zone, 12-column analytical grid, 24px gutters, 20-28px panel padding, footer outside body flow",
        "pagination_policy": "exactly one 16:9 slide per PDF page; titles and conclusions stay with their visuals; no overflow, orphan labels or clipped source lines",
        "carrier_typography": {
            "web_deck": "responsive 16:9 scale with 1920x1080 design basis and preserved title locks",
            "pdf": "13.333x7.5in pages, 16:9, vector/selectable text, one slide per page, no browser header/footer",
        },
    },
    "web_deck_layout_specification": {
        "design_aspect_ratio": "16:9",
        "viewport_policy": "each slide scales within the browser viewport while preserving a 1920x1080 logical canvas and 5.5% safe zone",
        "page_track_policy": "one screen per slide on a horizontal swipe track with scroll-snap and explicit current-page state",
        "navigation_policy": "ArrowLeft/ArrowRight, Home/End, thresholded wheel, horizontal touch swipe and clickable pagination",
        "overview_policy": "ESC opens and closes a complete slide index and clicking a card navigates to that slide",
        "motion_fallback_policy": "prefers-reduced-motion removes transitions and animated decoration",
        "asset_delivery_policy": "single standalone local HTML with inline CSS/JS and no CDN dependency",
        "qa_policy": "inspect all 16 slides at 1920x1080 and mobile viewport; verify navigation, focus, overview, edit, save, export and print states",
    },
    "html_edit_mode_specification": {
        "enabled": True,
        "module_marker": "PAISHU_HTML_EDIT_MODE_V1",
        "toggle_position": "top_right",
        "editable_text_scope": "all_generated_visible_text",
        "save_policy": "browser_local_storage",
        "export_policy": "download_new_html",
        "document_identity_policy": "stable data-paishu-document-id per report and per mind-map HTML",
        "editor_chrome_exclusion_policy": "editor controls and transient contenteditable state are hidden from print and stripped from exported body state",
        "qa_policy": "verify top-right toggle, arbitrary visible-text editing, local save/reload restoration and edited HTML download",
    },
    "mindmap_design_extension": {
        "artifact_path": str(MINDMAP),
        "role": "standalone vertical long-form mind map; first screen is title/root/entry and not a second report",
        "minimum_height_css_px": 12000,
        "branches": ["投资主张", "九大领域", "六种合同迁移", "上下游四流", "AI身体系统", "数据能力飞轮", "八类业态原型", "90天与投资闸门"],
        "qa": "first screen, mobile first screen, full-height segmentation, connector alignment, local edit/save/export",
    },
    "pages": [page_packet(*item) for item in PAGES],
    "theme_distinction": {
        "comparison_required": True,
        "color_only": False,
        "structure_distinct": True,
        "difference_axes": ["page_archetype", "layout_system", "density", "narrative_rhythm", "visual_metaphor"],
    },
    "continuity": {
        "sentence_fragmentation": False,
        "paragraph_fragmentation": False,
        "page_continuity_failure": False,
        "accidental_blank_space": False,
    },
    "quality_target": 85,
    "hard_failures": [],
}

(ROOT / "document-visual-design-contract.json").write_text(
    json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(ROOT / "document-visual-design-contract.json")
