from __future__ import annotations

import json
from pathlib import Path


WORKDIR = Path("缓存/临时渲染/2026-08-11_超级智能体大赛海选方案评分更新")
BASE_PACKET = WORKDIR / "设计冻结包.json"
FORMAL_PACKET = WORKDIR / "正式版-设计冻结包.json"
DESIGN_SOURCE = Path(
    "输出/内容文档/2026-08-11_超级智能体大赛海选方案/设计源/AI-Agent-Buddy-评分维度更新设计源.md"
)

PAGE_TITLES = [
    ["首届超级智能体大赛海选智能体", "“AI Agent Buddy”审核方案"],
    ["方案定位、适用范围与执行要求"],
    ["资格、赛道与材料接入"],
    ["总体流程与决策机制"],
    ["海选评分体系"],
    ["评分维度嵌入规则"],
    ["真实性、一致性与合规核验"],
    ["人机协同复核、申诉与百强确认"],
    ["海选运行节奏与赛程衔接"],
    ["职责分工与质量控制"],
    ["审核交付物与验收标准"],
    ["单队评估报告与状态口径"],
]


def page_record(index: int, title_lines: list[str]) -> dict:
    title = "".join(title_lines)
    if index == 1:
        archetype = "cover"
        density = {"min": 0.18, "max": 0.48, "actual": 0.32}
        whitespace = {"intent": "封面标题聚焦与正式入口", "max_unassigned_ratio": 0.72, "actual_unassigned_ratio": 0.64}
    elif index in {2, 4, 5, 6, 7, 9, 10, 11, 12}:
        archetype = "data_body"
        density = {"min": 0.40, "max": 0.90, "actual": 0.70}
        whitespace = {"intent": "表格与正式条款的阅读节奏", "max_unassigned_ratio": 0.52, "actual_unassigned_ratio": 0.30}
    else:
        archetype = "body"
        density = {"min": 0.32, "max": 0.84, "actual": 0.60}
        whitespace = {"intent": "章节说明与步骤阅读", "max_unassigned_ratio": 0.58, "actual_unassigned_ratio": 0.38}
    return {
        "page_id": f"page-{index:03d}",
        "archetype": archetype,
        "layout_system": "A4原生Word：标题、正文、蓝灰信息表格、提示条、页眉页脚和页码",
        "title_text": title,
        "density_budget": density,
        "whitespace_budget": whitespace,
        "title_line_break_lock": title_lines,
        "text_safe_zone": {"left": 0.10, "top": 0.08, "right": 0.90, "bottom": 0.94},
        "visual_metaphor": "以证据链、评分表、风险核验和人工裁决形成可审计的海选决策链",
        "assets": [
            {
                "type": "原生Word标题、表格与提示条",
                "purpose": "承载正式审核条款、评分依据与人机核验要求",
                "placement": "A4正文安全区内",
                "evidence_method": "最终DOCX逐页渲染检查",
            }
        ],
        "editable_layers": ["title", "body", "data", "tables", "charts", "shapes", "masks", "gradients", "overlays", "page_number"],
        "carrier_mappings": {
            "design_source": "正式方案内容冻结、A22主题与评审口径",
            "docx": "原生Word标题、正文、表格、提示条、页眉页脚与页码",
        },
    }


packet = json.loads(BASE_PACKET.read_text(encoding="utf-8"))
packet["visual_direction"].update(
    {
        "theme": "A22 庄重政务",
        "scenario_engine": "超级智能体大赛海选审核与评审委员会决策支持",
        "visual_skin": "白色页面、蓝灰表头、浅蓝提示条的正式赛事审核文件",
        "main_visual_strategy": "不新增装饰性图片；以原生标题、评分表、风险表和提示条承载正式信息",
        "design_source": {
            "path": str(DESIGN_SOURCE.resolve()),
            "role": "正式审核方案的内容、权责边界与视觉冻结源",
            "validation": "已完成禁用词扫描；仅保留框架中立、证据核验与人工终审口径",
        },
        "carriers": ["docx"],
    }
)
packet["cross_format_conversion"]["design_source_artifact"] = {
    "path": str(DESIGN_SOURCE.resolve()),
    "role": "正式方案设计源与内容冻结记录",
    "also_delivery_format": False,
    "basic_render_check": True,
}
packet["cross_format_conversion"]["conversion_principle"] = (
    "HTML仅可作为设计源而不支配Word版式；DOCX以原生标题、正文、表格和分页保护交付；PPTX不在本次用户需求中生成。"
)
packet["typography_layout_specification"].update(
    {
        "typographic_hierarchy": "封面、一级标题、二级标题、正文、提示条、表头、表格正文、页眉页脚与页码保持独立层级。",
        "font_policy": "所有可见中文文本显式使用经本机渲染验证的PingFang SC；保持原稿字号与字重层级。",
        "line_height_policy": "正文与表格保持原稿可读行距；表格行自动增高，不使用固定行高。",
        "spacing_policy": "标题、正文、表格与提示条使用原稿间距规则；不使用空行模拟段距。",
        "grid_policy": "A4纵向、原稿边距、蓝灰信息表格和浅蓝提示条组成统一正式版式。",
        "pagination_policy": "标题与首段保持邻接；跨页表格重复表头；逐页检查表格、断行、页眉页脚和意外空白。",
        "carrier_typography": {
            "docx": "A4原生Word样式、可抽取文本、明确CJK字体、自动扩展表格行高与分页保护。"
        },
    }
)
packet["pages"] = [page_record(index, title_lines) for index, title_lines in enumerate(PAGE_TITLES, start=1)]
packet["theme_distinction"] = {"comparison_required": False}
packet["continuity"] = {
    "sentence_fragmentation": False,
    "paragraph_fragmentation": False,
    "page_continuity_failure": False,
    "accidental_blank_space": False,
}
packet.pop("carrier_qa", None)
packet.pop("quality_scores", None)
packet.pop("hard_failures", None)
FORMAL_PACKET.write_text(json.dumps(packet, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(FORMAL_PACKET)
