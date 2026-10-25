from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


FONT_NAME = "PingFang SC"


def ensure_rfonts(element, font_name: str = FONT_NAME) -> None:
    rpr = element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)


def set_run_font(run, font_name: str = FONT_NAME) -> None:
    run.font.name = font_name
    ensure_rfonts(run._element, font_name)


def set_style_font(style, font_name: str = FONT_NAME) -> None:
    style.font.name = font_name
    ensure_rfonts(style._element, font_name)


def iter_paragraphs(parent):
    for paragraph in parent.paragraphs:
        yield paragraph
    for table in parent.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from iter_paragraphs(cell)


def apply_font_policy(doc: Document) -> None:
    for style in doc.styles:
        try:
            set_style_font(style)
        except Exception:
            continue
    for paragraph in iter_paragraphs(doc):
        for run in paragraph.runs:
            set_run_font(run)
    for section in doc.sections:
        for part in (section.header, section.footer):
            for paragraph in iter_paragraphs(part):
                for run in paragraph.runs:
                    set_run_font(run)


def replace_paragraph_text(paragraph, text: str) -> None:
    paragraph.clear()
    run = paragraph.add_run(text)
    set_run_font(run)


def replace_exact(doc: Document, replacements: dict[str, str]) -> set[str]:
    found: set[str] = set()
    for paragraph in iter_paragraphs(doc):
        if paragraph.text in replacements:
            replace_paragraph_text(paragraph, replacements[paragraph.text])
            found.add(paragraph.text)
    return found


def replace_substrings(doc: Document, replacements: dict[str, str]) -> set[str]:
    """Use only for formal terminology where run-level styling is non-semantic."""
    found: set[str] = set()
    for paragraph in iter_paragraphs(doc):
        original = paragraph.text
        revised = original
        for source, target in replacements.items():
            if source in revised:
                revised = revised.replace(source, target)
                found.add(source)
        if revised != original:
            replace_paragraph_text(paragraph, revised)
    return found


def find_table(doc: Document, first_header: str):
    for table in doc.tables:
        if table.rows and table.rows[0].cells and table.rows[0].cells[0].text == first_header:
            return table
    raise RuntimeError(f"Cannot find table with first header: {first_header}")


def replace_prefix(doc: Document, prefix: str, text: str) -> bool:
    for paragraph in iter_paragraphs(doc):
        if paragraph.text.startswith(prefix):
            replace_paragraph_text(paragraph, text)
            return True
    return False


def set_cell_text(cell, text: str, *, bold: bool = False, center: bool = False) -> None:
    paragraph = cell.paragraphs[0]
    replace_paragraph_text(paragraph, text)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    for run in paragraph.runs:
        run.bold = bold
        run.font.size = Pt(9)
        set_run_font(run)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def formalize_scorecard(doc: Document) -> None:
    table = find_table(doc, "评分维度")
    set_cell_text(table.cell(0, 1), "评分权重", bold=True, center=True)


def formalize_evidence_table(doc: Document) -> None:
    table = find_table(doc, "参考维度")
    headers = ["评分要点", "对应维度", "评分与核验规则"]
    for cell, text in zip(table.rows[0].cells, headers):
        set_cell_text(cell, text, bold=True, center=True)

    rows = [
        (
            "创新性",
            "创新性（15%）",
            "核验任务方法、智能体协作机制、技术路径、交付方式或业务机制是否形成可解释、可验证的差异化价值。概念包装、模型名称、功能堆叠或宣传表述不作为创新得分依据。",
        ),
        (
            "智能体技术实现能力",
            "技术可行性（25%）",
            "核验智能体架构、任务编排、工具调用、状态或记忆管理、权限边界、异常处理、结果回溯与可复现性。所采用的技术框架仅作为实现证据，不构成加分、扣分或淘汰条件。",
        ),
        (
            "场景贴合度",
            "场景价值（25%）",
            "核验是否对应真实或合理定义的问题、目标用户和业务流程，是否说明预期价值、部署边界和验证依据。宽泛行业标签或未经证实的客户表述不能替代场景证据。",
        ),
        (
            "作品完整度",
            "表达与呈现（10%）\n＋技术复核辅助依据",
            "核验可理解、可演示、可复现的最小闭环，包括任务链路、输入输出、关键能力、演示或复现材料及风险边界。材料齐备属于准入与补正事项，不与作品能力完整度混同。",
        ),
    ]
    for row, values in zip(table.rows[1:], rows):
        for index, (cell, text) in enumerate(zip(row.cells, values)):
            set_cell_text(cell, text, center=index < 2)


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: formalize_agent_buddy_docx.py INPUT.docx OUTPUT.docx")

    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(input_path)

    replacements = {
        "面向200+报名团队、百强建议与发布审核的人机协同评估机制": "面向200+报名团队、百强遴选与发布审核的人机协同评估机制",
        "适用范围：以有效报名数 N 为准，按200+团队处理能力设计，服务百强建议、发布审核与后续赛程衔接": "适用范围：以有效报名数 N 为准，按200+团队处理能力设计，服务百强遴选、发布审核与后续赛程衔接",
        "方案定位、边界与参数冻结": "方案定位、适用范围与执行要求",
        "实施前需由组委会冻结的参数": "海选执行参数与责任分工",
        "需确认内容": "执行要求",
        "海选窗口与发布节奏": "海选运行窗口与发布节奏",
        "评分卡与重点复核阈值": "评分标准与重点复核阈值",
        "名称与权限边界": "系统名称与权限边界",
        "核心边界｜ AI Agent Buddy 输出的是候选判断、评分依据、风险状态与建议复核项，不直接生成最终百强名单；任何高风险、低分、材料缺失或规则性问题均须经人工核验后生效。": "核心边界｜AI Agent Buddy 输出候选判断、评分依据、风险状态与复核事项，不直接生成最终百强名单；任何高风险、低分、材料缺失或规则性问题均须经人工核验后生效。组委会负责海选执行参数、发布与规则性事务的组织管理；评审委员会负责评审分歧、边界案例及百强名单的最终确认。",
        "名单建议与封存": "候选名单与评审档案封存",
        "海选评分模型（方案建议）": "海选评分体系",
        "琶洲评分维度的嵌入说明（借鉴而非照搬）": "评分维度嵌入规则",
        "人机协同复核、申诉与百强建议": "人机协同复核、申诉与百强确认",
        "形成百强建议与备选池：": "形成百强候选名单与备选池：",
        "百强建议、备选池与公示记录": "百强名单、备选池与公示记录",
    }
    found = replace_exact(doc, replacements)

    # Replace the substantive paragraphs that must change from explanatory
    # optimization language into standalone, executable plan language.
    substantive_replacements = {
        "赛事背景资料显示，大赛采用“海选＋三大赛段”的整体安排，海选承担系统自动评测、评委盲评与百强建议的任务。本方案仅服务海选审核：其评分卡、复核阈值和风控动作须由组委会冻结后执行，不替代后续赛段的独立评审标准。": "按照大赛“海选＋三大赛段”的总体安排，海选承担系统自动评测、评委盲评与百强遴选任务。本方案仅适用于海选审核；后续赛段按独立规则组织评审。",
        "背景材料中的赛程标注为拟定；系统采用 T-6 至 T0 的运行节奏，具体日期与发布时点以组委会最终排期为准。": "本方案以组委会发布的最终赛程为准，T0 为百强名单官方发布节点，各项工作按 T-6 至 T0 的相对节奏推进。",
        "背景赛程中的海选时间为拟定。本方案采用相对节奏管理：T0 为发布/确认节点，具体日期、责任人和最终发布安排以组委会最新赛程为准。": "本方案以组委会发布的最终赛程为准，T0 为百强名单官方发布节点，各项工作按 T-6 至 T0 的相对节奏推进。",
        "六维评分、样本抽查、分歧阈值、复现要求及备选池规模均作为本方案建议，须在赛前固化。": "六维评分、样本抽查、分歧阈值、复现要求及备选池规模应在同一批次评审前书面固定，确保评审口径一致；如需调整，应留存调整依据、责任主体、生效时间和影响范围。",
        "评审委员会签署百强结论、备选池与发布前核验结果。": "评审委员会确认百强名单、备选池与发布前核验结果。",
        "以下六维评分卡用于海选阶段的排序、分层与复核建议，满分100分。其权重属于本审核方案建议，须在实施前由组委会确认；AI Agent Buddy 只能依据已提交和可定位的证据评分，人工可在复核后校正并说明理由。": "本方案采用六维评分体系，用于海选阶段的排序、分层与重点复核，满分100分。AI Agent Buddy 仅依据已提交且可定位的证据完成初评；人工复核可对评分进行校正，并应记录校正理由。",
        "琶洲评分表中的创新、OpenClaw框架、场景贴合、作品完整度四项，仅作为既有六维评分卡的观察指标，不另设权重、不改变满分100分结构。本赛事覆盖开放、命题双赛道和多类技术路线，评价对象是可验证的作品能力，不以特定框架、产品或品牌为条件。": "海选评分以创新性、智能体技术实现能力、场景价值与作品闭环等关键要点为基础，统一纳入六维评分体系。赛事不以特定框架、产品或品牌作为参赛门槛、加分、扣分或淘汰条件，所有评分均以可验证的作品能力和提交证据为依据。",
        "人机核验｜同一证据只在最直接对应的维度形成主要得分。AI仅输出评分建议、引用证据、证据缺口、不确定性和复核建议，不直接生成入围结论。高低分、临近入围线、材料矛盾、能力难以复现、场景真实性不足或合规风险作品进入人工重点核验；重大风险由人工合规复核及评审委员会依赛事规则确认处置。": "人机核验｜同一证据仅在最直接对应的维度形成主要得分。AI Agent Buddy 应输出分项初评、引用证据、证据缺口、不确定性和复核事项，不得直接生成最终入围结论。高低分、临近入围线、材料矛盾、能力难以复现、场景真实性不足或存在合规风险的作品，均应进入人工重点核验；重大风险由人工合规复核及评审委员会依赛事规则确认处置。",
        "建立重点复核队列：高风险队伍、临近入围线队伍、专家与AI判断明显分歧队伍，以及关键证据不足队伍，均进入优先复核。": "建立重点复核队列：高风险队伍、临近入围线队伍、专家与AI判断明显分歧队伍，以及关键证据不足队伍，均进入优先复核。",
        "候选名单、备选池、边界复核纪要。": "百强候选名单、备选池、边界复核纪要。",
        "建议排序、最终签署信息、发布前核验、公示申诉和事实更正记录。": "候选排序、最终签署信息、发布前核验、公示申诉和事实更正记录。",
        "六维评分、证据摘要、风险提示、不确定性和建议复核项。": "六维评分初评、证据摘要、风险提示、不确定性和复核事项。",
        "技术、场景、创新、商业化、表达、安全合规的分项建议与理由。": "技术、场景、创新、商业化、表达与安全合规的分项初评与理由。",
        "需要专家判断的问题、材料矛盾、未验证事项与优先级。": "需要专家判断的问题、材料矛盾、未验证事项与复核优先级。",
    }
    found.update(replace_exact(doc, substantive_replacements))
    if replace_prefix(
        doc,
        "核心边界｜",
        "核心边界｜AI Agent Buddy 输出候选判断、评分依据、风险状态与复核事项，不直接生成最终百强名单；任何高风险、低分、材料缺失或规则性问题均须经人工核验后生效。组委会负责海选执行参数、发布与规则性事务的组织管理；评审委员会负责评审分歧、边界案例及百强名单的最终确认。",
    ):
        found.add("核心边界")
    if replace_prefix(
        doc,
        "按冻结评分卡生成分项初评、",
        "按海选评分体系生成分项初评、证据摘要、来源定位与不确定性提示。",
    ):
        found.add("AI初评与证据抽取")

    found.update(
        replace_substrings(
            doc,
            {
                "百强建议": "百强候选名单",
                "建议排序": "候选排序",
                "建议复核项": "复核事项",
                "评分建议": "评分初评",
                "复核建议": "复核事项",
                "分项建议": "分项初评",
                "待确认状态": "待人工复核状态",
                "方案建议": "本方案",
            },
        )
    )
    found.update(
        replace_substrings(
            doc,
            {
                "确认百强候选名单": "确认百强名单",
                "百强候选名单、备选池与发布前核验结果": "百强名单、备选池与发布前核验结果",
            },
        )
    )

    formalize_scorecard(doc)
    formalize_evidence_table(doc)

    # Defensive pass: all user-visible optimization-source language must be gone.
    visible_text = "\n".join(paragraph.text for paragraph in iter_paragraphs(doc))
    forbidden = ["琶洲", "借鉴", "建议", "待确认", "OpenClaw"]
    present = [term for term in forbidden if term in visible_text]
    if present:
        raise RuntimeError(f"Formalization did not remove all internal/optimization terms: {present}")

    apply_font_policy(doc)
    doc.core_properties.title = "首届超级智能体大赛海选智能体“AI Agent Buddy”审核方案"
    doc.core_properties.subject = "海选审核执行方案：六维评分、证据核验与人机协同复核"
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.comments = ""
    doc.core_properties.keywords = "首届超级智能体大赛, AI Agent Buddy, 海选, 审核方案, 人机协同"
    doc.save(output_path)
    print(f"Updated {len(found)} formalization slots")
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
