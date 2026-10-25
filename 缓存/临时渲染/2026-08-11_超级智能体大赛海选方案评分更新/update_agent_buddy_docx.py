from __future__ import annotations

import copy
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


FONT_NAME = "PingFang SC"
ACCENT = "244A7C"
HEADER_FILL = "D9E5F3"
BODY_FILL = "F5F8FC"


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
        for paragraph in iter_paragraphs(section.header):
            for run in paragraph.runs:
                set_run_font(run)
        for paragraph in iter_paragraphs(section.footer):
            for run in paragraph.runs:
                set_run_font(run)


def shade_cell(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")


def set_cell_text(cell, text: str, bold: bool = False, center: bool = False, color: str | None = None) -> None:
    paragraph = cell.paragraphs[0]
    paragraph.clear()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    run.bold = bold
    run.font.size = Pt(9)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)
    set_run_font(run)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_table_geometry(table, widths_cm: list[float]) -> None:
    widths = [int(Cm(width).twips) for width in widths_cm]
    total = sum(widths)
    table.autofit = False

    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_layout = tbl_pr.first_child_found_in("w:tblLayout")
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    tbl_ind = tbl_pr.first_child_found_in("w:tblInd")
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "0")
    tbl_ind.set(qn("w:type"), "dxa")

    for grid_col, width in zip(table._tbl.tblGrid.gridCol_lst, widths):
        grid_col.set(qn("w:w"), str(width))

    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.tcW
            tc_w.set(qn("w:w"), str(width))
            tc_w.set(qn("w:type"), "dxa")
            cell.width = Cm(width / 567.0)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    header = tr_pr.find(qn("w:tblHeader"))
    if header is None:
        header = OxmlElement("w:tblHeader")
        tr_pr.append(header)
    header.set(qn("w:val"), "true")


def move_after(anchor, block) -> None:
    anchor.addnext(block)


def insert_scoring_reference(doc: Document) -> None:
    # The existing third index table is the six-dimension scorecard.
    scorecard = doc.tables[3]
    scorecard.rows[1].cells[2].text = "智能体架构、任务闭环、任务编排、工具调用、状态或记忆管理、权限边界、异常处理与可复现性。"
    scorecard.rows[1].cells[3].text = "关键能力是否真实可运行、可复现，技术表述是否与提交证据一致。"
    scorecard.rows[2].cells[2].text = "问题定义、目标用户、场景流程、部署边界、落地适配与价值证明。"
    scorecard.rows[2].cells[3].text = "场景是否真实或合理定义，需求是否明确、方案是否具备可用价值。"
    scorecard.rows[3].cells[2].text = "方法新颖性、智能体协作机制、流程创新、技术路径或业务机制的差异化。"
    scorecard.rows[3].cells[3].text = "创新是否来自可解释、可验证的实质方案，而非概念包装、模型名称或常规拼接。"
    scorecard.rows[5].cells[2].text = "可理解、可演示、可核验的最小闭环；材料结构、演示与复现证据的清晰度。"
    scorecard.rows[5].cells[3].text = "报名材料齐备与作品能力闭环分开判断，避免“表达强于产品”。"

    anchor = scorecard._tbl
    heading = doc.add_paragraph(style="Heading 2")
    heading.add_run("琶洲评分维度的嵌入说明（借鉴而非照搬）")
    move_after(anchor, heading._p)
    anchor = heading._p

    body = doc.add_paragraph(style="Body")
    body.add_run(
        "琶洲评分表中的创新、OpenClaw框架、场景贴合、作品完整度四项，仅作为既有六维评分卡的观察指标，不另设权重、不改变满分100分结构。"
        "本赛事覆盖开放、命题双赛道和多类技术路线，评价对象是可验证的作品能力，不以特定框架、产品或品牌为条件。"
    )
    move_after(anchor, body._p)
    anchor = body._p

    table = doc.add_table(rows=5, cols=3)
    table.style = scorecard.style
    set_table_geometry(table, [3.5, 3.4, 9.7])
    headers = ["参考维度", "本赛事落位", "评分与核验原则"]
    for cell, text in zip(table.rows[0].cells, headers):
        shade_cell(cell, HEADER_FILL)
        set_cell_text(cell, text, bold=True, center=True, color=ACCENT)
    rows = [
        (
            "创意创新性",
            "创新性（15%）",
            "判断任务方法、智能体协作机制、技术路径、交付方式或业务机制是否形成可解释、可验证的差异化价值；概念包装、模型名称、功能堆叠或宣传表述不作为创新得分依据。",
        ),
        (
            "OpenClaw框架应用能力",
            "技术可行性（25%）",
            "核验任务编排、工具调用、状态或记忆管理、权限边界、异常处理、结果回溯与可复现性。OpenClaw或同类框架仅作运行证据；框架名称不构成加分、扣分或淘汰条件。",
        ),
        (
            "实用性与场景贴合度",
            "场景价值（25%）",
            "核验是否对应真实或合理定义的问题、目标用户和业务流程，是否说明预期价值、部署边界和验证依据；宽泛行业标签或未经证实的客户表述不能替代场景证据。",
        ),
        (
            "作品完整度",
            "表达与呈现（10%）\n＋技术复核辅助依据",
            "核验可理解、可演示、可复现的最小闭环：任务链路、输入输出、关键能力、演示或复现材料及风险边界。材料齐备属于准入与补正事项，不与作品能力完整度混同。",
        ),
    ]
    for row, values in zip(table.rows[1:], rows):
        for col, (cell, text) in enumerate(zip(row.cells, values)):
            if col < 2:
                set_cell_text(cell, text, bold=False, center=True)
            else:
                set_cell_text(cell, text, bold=False, center=False)
            if row._index % 2 == 0:
                shade_cell(cell, BODY_FILL)
    set_repeat_table_header(table.rows[0])
    move_after(anchor, table._tbl)
    anchor = table._tbl

    callout = doc.add_paragraph(style="Callout")
    callout.add_run(
        "人机核验｜同一证据只在最直接对应的维度形成主要得分。AI仅输出评分建议、引用证据、证据缺口、不确定性和复核建议，不直接生成入围结论。"
        "高低分、临近入围线、材料矛盾、能力难以复现、场景真实性不足或合规风险作品进入人工重点核验；重大风险由人工合规复核及评审委员会依赛事规则确认处置。"
    )
    move_after(anchor, callout._p)

    # The subsequent risk table is wide and dense. Permit normal page flow so
    # it can begin below the new scoring explanation instead of creating a
    # near-empty transition page.
    risk_table = next(table for table in doc.tables if table.cell(0, 0).text == "风险类型")
    for row in risk_table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant_split = tr_pr.find(qn("w:cantSplit"))
        if cant_split is not None:
            tr_pr.remove(cant_split)
    risk_heading = next(
        paragraph for paragraph in doc.paragraphs if paragraph.text == "真实性、一致性与合规核验"
    )
    risk_heading.paragraph_format.keep_with_next = False
    risk_heading.paragraph_format.keep_together = False

    stage_isolation = next(
        paragraph for paragraph in doc.paragraphs if paragraph.text.startswith("赛段隔离｜")
    )
    stage_isolation.clear()
    label = stage_isolation.add_run("赛段隔离｜")
    label.bold = True
    label.font.color.rgb = RGBColor(201, 113, 123)
    stage_isolation.add_run("六维评分仅用于海选，不等同或自动带入百强后路演评分；后续赛段按届时独立规则评审。")


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: update_agent_buddy_docx.py INPUT.docx OUTPUT.docx")
    input_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(input_path)
    insert_scoring_reference(doc)
    apply_font_policy(doc)
    doc.core_properties.title = "首届超级智能体大赛海选智能体“AI Agent Buddy”审核方案（优化版v2）"
    doc.core_properties.subject = "海选评分维度优化：框架中立、证据可核、人机协同"
    doc.core_properties.comments = ""
    doc.core_properties.keywords = "超级智能体大赛, AI Agent Buddy, 海选, 评分模型, 人机协同"
    doc.save(output_path)
    print(output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
