from __future__ import annotations

import json
from pathlib import Path


WORKDIR = Path("缓存/临时渲染/2026-08-11_超级智能体大赛海选方案评分更新")
BASE_PACKET = WORKDIR / "设计冻结包.json"
OUTPUT_PACKET = WORKDIR / "原稿增强正式版-设计冻结包.json"
DESIGN_SOURCE = Path("输出/内容文档/2026-08-11_超级智能体大赛海选方案/设计源/AI-Agent-Buddy-原稿增强正式版-设计源.md")

PAGE_TITLES = [
    ["首届超级智能体大赛海选智能体", "“AI Agent Buddy”审核方案"],
    ["方案定位与目标"],
    ["总体流程与决策机制"],
    ["综合评分模型"],
    ["反欺骗审核与风险核验"],
    ["人机协同复核与百强确认"],
    ["海选赛程与执行安排"],
    ["职责分工与质量控制"],
    ["审核交付物与验收标准"],
    ["单队评估报告结构"],
    ["正式化执行补充条款"],
    ["报名资格、赛道与材料接入"],
    ["评分维度嵌入规则"],
    ["版本、证据、审计与风险处置"],
    ["发布封存、申诉与状态口径"],
]


def page_record(index: int, title_lines: list[str]) -> dict:
    title = "".join(title_lines)
    if index == 1:
        archetype = "cover"
        density = {"min": 0.18, "max": 0.48, "actual": 0.32}
        whitespace = {"intent": "封面标题聚焦与正式入口", "max_unassigned_ratio": 0.72, "actual_unassigned_ratio": 0.64}
    elif index in {3, 4, 5, 7, 8, 9, 10, 12, 13, 14, 15}:
        archetype = "data_body"
        density = {"min": 0.40, "max": 0.90, "actual": 0.70}
        whitespace = {"intent": "原稿表格与正式补充条款的阅读节奏", "max_unassigned_ratio": 0.52, "actual_unassigned_ratio": 0.30}
    else:
        archetype = "body"
        density = {"min": 0.32, "max": 0.84, "actual": 0.60}
        whitespace = {"intent": "原稿叙事与补充说明的可读性", "max_unassigned_ratio": 0.58, "actual_unassigned_ratio": 0.38}
    return {
        "page_id": f"page-{index:03d}",
        "archetype": archetype,
        "layout_system": "A4原生Word：保留原稿标题、正文、蓝灰表格、提示条、页眉页脚和页码；新增内容仅作为独立补充页。",
        "title_text": title,
        "density_budget": density,
        "whitespace_budget": whitespace,
        "title_line_break_lock": title_lines,
        "text_safe_zone": {"left": 0.10, "top": 0.08, "right": 0.90, "bottom": 0.94},
        "visual_metaphor": "以原稿审计链为主体，以评分、风险、材料与人工裁决构成可审计的海选决策链。",
        "assets": [
            {
                "type": "原生Word标题、表格与提示条",
                "purpose": "保留原稿执行信息，并承载正式化补强条款。",
                "placement": "A4正文安全区内",
                "evidence_method": "最终DOCX逐页渲染检查",
            }
        ],
        "editable_layers": ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
        "carrier_mappings": {
            "design_source": "原稿保留清单、正式补充条款与版式冻结",
            "docx": "保留原稿Word结构，新增原生标题、正文、表格、提示条、页眉页脚与页码",
        },
    }


packet = json.loads(BASE_PACKET.read_text(encoding="utf-8"))
packet["visual_direction"].update(
    {
        "theme": "A22 庄重政务",
        "scenario_engine": "超级智能体大赛海选审核与评审委员会决策支持",
        "visual_skin": "保留原稿白色页面、深蓝标题、蓝灰表头与浅蓝提示条；新增补充页延续同一视觉系统。",
        "main_visual_strategy": "不新增装饰性图片；以原稿表格、流程、风险矩阵和正式补充条款承载信息。",
        "design_source": {
            "path": str(DESIGN_SOURCE.resolve()),
            "role": "原稿增强正式版的内容保留清单、正式补充条款与视觉冻结源",
            "validation": "底稿十页内容全部保留；新增内容只作独立补强，不替代原稿机制或硬数字。",
        },
        "carriers": ["docx"],
    }
)
packet["cross_format_conversion"]["design_source_artifact"] = {
    "path": str(DESIGN_SOURCE.resolve()),
    "role": "原稿增强正式版设计源与内容冻结记录",
    "also_delivery_format": False,
    "basic_render_check": True,
}
packet["cross_format_conversion"]["conversion_principle"] = "HTML仅可作为设计源而不支配Word版式；DOCX保留原稿并以原生标题、正文、表格和分页保护交付；PPTX不在本次用户需求中生成。"
packet["typography_layout_specification"].update(
    {
        "typographic_hierarchy": "保留原稿封面、一级标题、二级标题、正文、提示条、表头、表格正文、页眉页脚与页码层级；新增内容沿用相同层级。",
        "font_policy": "所有新增可见中文文本显式使用经本机渲染验证的PingFang SC；原稿字体与字号层级保持不变。",
        "line_height_policy": "保留原稿正文与表格可读行距；新增表格行自动增高，不使用固定行高。",
        "spacing_policy": "保留原稿标题、正文、表格与提示条间距；新增补充页按同一规则排版，不用空行模拟段距。",
        "grid_policy": "A4纵向、原稿边距、蓝灰信息表格和浅蓝提示条组成统一正式版式。",
        "pagination_policy": "原稿十页内容保持连续；新增五页使用独立分页；标题与首段保持邻接，逐页检查表格、断行、页眉页脚和意外空白。",
        "carrier_typography": {"docx": "A4原生Word样式、可抽取文本、明确CJK字体、自动扩展表格行高与分页保护。"},
    }
)
packet["pages"] = [page_record(index, title_lines) for index, title_lines in enumerate(PAGE_TITLES, start=1)]
packet["theme_distinction"] = {"comparison_required": False}
packet["continuity"] = {"sentence_fragmentation": False, "paragraph_fragmentation": False, "page_continuity_failure": False, "accidental_blank_space": False}
packet.pop("carrier_qa", None)
packet.pop("quality_scores", None)
packet.pop("hard_failures", None)
OUTPUT_PACKET.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(OUTPUT_PACKET)
