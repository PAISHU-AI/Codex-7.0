from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


FONT_NAME = "PingFang SC"
HEADER_FILL = "D9E2F3"
HEADER_COLOR = "24456F"


def ensure_rfonts(element, font_name: str = FONT_NAME) -> None:
    rpr = element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), font_name)


def set_run_font(run, *, size: float | None = None, bold: bool | None = None, color: str | None = None) -> None:
    run.font.name = FONT_NAME
    ensure_rfonts(run._element)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if color is not None:
        run.font.color.rgb = None
        run._element.get_or_add_rPr().get_or_add_color().set(qn("w:val"), color)


def iter_paragraphs(parent):
    for paragraph in parent.paragraphs:
        yield paragraph
    for table in parent.tables:
        for row in table.rows:
            for cell in row.cells:
                yield from iter_paragraphs(cell)


def replace_substrings_preserving_runs(doc: Document, replacements: dict[str, str]) -> set[str]:
    found: set[str] = set()
    for paragraph in iter_paragraphs(doc):
        for run in paragraph.runs:
            for old, new in replacements.items():
                if old in run.text:
                    run.text = run.text.replace(old, new)
                    set_run_font(run)
                    found.add(old)
    return found


def replace_cell_text(cell, text: str, *, bold: bool = False, center: bool = False, size: float = 9) -> None:
    paragraph = cell.paragraphs[0]
    paragraph.clear()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run(text)
    set_run_font(run, size=size, bold=bold, color=HEADER_COLOR if bold else None)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def shade(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)
    shd.set(qn("w:val"), "clear")


def set_cell_width(cell, width: Cm) -> None:
    cell.width = width
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width.twips)))
    tc_w.set(qn("w:type"), "dxa")


def append_body(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(style="Body")
    run = paragraph.add_run(text)
    set_run_font(run)


def append_callout(doc: Document, label: str, text: str) -> None:
    paragraph = doc.add_paragraph(style="Callout")
    label_run = paragraph.add_run(f"{label}｜")
    set_run_font(label_run, bold=True)
    body_run = paragraph.add_run(text)
    set_run_font(body_run)


def append_heading(doc: Document, text: str, *, level: int = 1) -> None:
    paragraph = doc.add_paragraph(style=f"Heading {level}")
    run = paragraph.add_run(text)
    set_run_font(run)


def append_table(doc: Document, headers: list[str], rows: list[list[str]], widths_cm: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    for index, (cell, text, width) in enumerate(zip(table.rows[0].cells, headers, widths_cm)):
        set_cell_width(cell, Cm(width))
        shade(cell, HEADER_FILL)
        replace_cell_text(cell, text, bold=True, center=True, size=9)
    for values in rows:
        cells = table.add_row().cells
        for index, (cell, text, width) in enumerate(zip(cells, values, widths_cm)):
            set_cell_width(cell, Cm(width))
            replace_cell_text(cell, text, center=index == 0, size=9)
    doc.add_paragraph(style="Body")


def add_supplement(doc: Document) -> None:
    # Page 11
    doc.add_page_break()
    append_heading(doc, "正式化执行补充条款")
    append_body(
        doc,
        "本补充条款在不替代原方案正文、表格、执行时间表和备选机制的基础上，补足报名接入、评分证据、版本控制、信息保护与发布归档等执行口径。原方案中“200+团队至百强”“8月16日至22日”“100进35、35进20及11月评奖”“20—30支备选池”等内容仍作为本海选执行预案的重要组成。"
    )
    append_table(
        doc,
        ["正式化事项", "执行口径"],
        [
            ["适用范围", "本方案适用于海选阶段的材料审核、评分辅助、风险核验、人工复核与审计留痕；不替代资格认定、最终入围、结果发布或争议处置。"],
            ["有效报名范围", "实际审核数量以平台锁定的有效报名团队数为准；报名撤回、补正、重复或无效状态均应留痕。"],
            ["海选与后续赛段", "本方案仅覆盖海选至百强确认。百强后的晋级安排、路演与评奖规则以评审委员会最终发布的赛事文件执行。"],
            ["时间与发布", "原方案8月16日至22日表用于执行组织与资源编排；具体责任人、发布节点与对外时间以评审委员会最终发布为准。"],
        ],
        [4.2, 12.2],
    )
    append_callout(
        doc,
        "名称与终裁",
        "粤智审计 Agent（AI Agent Buddy）负责结构化初评、证据归集、风险提示和报告生成；评审委员会负责回避、分歧、边界案例、资格与百强名单的最终确认。",
    )

    # Page 12
    doc.add_page_break()
    append_heading(doc, "报名资格、赛道与材料接入")
    append_body(doc, "海选先完成资格与材料接入，再进入评分。身份、联系方式、证件等资格信息与专家盲审材料分层管理，评分环节原则上使用脱敏评审包。")
    append_table(
        doc,
        ["接入对象", "提交与归集要求", "人工确认重点"],
        [
            ["参赛资格与承诺", "团队成员、唯一队长、项目唯一性及原创、知识产权、数据与生成式AI合规承诺。", "确认团队与项目符合赛事要求；补正、撤回、重复或无效状态均留痕。"],
            ["开放赛道材料", "项目计划书、至少一项轻量可运行成果（在线Demo、代码库或演示视频）及技术架构说明。", "核对材料能否支撑产品定位、核心功能、技术路线、用户/场景与商业模式判断。"],
            ["命题赛道材料", "命题确认、架构图和方案书；可附已落地案例或数据证据。", "核对项目与命题的契合度、实施路径、预期效果及可验证证据。"],
            ["选交支持材料", "开源/社区影响、论文专利、用户订单、获奖等证明，可作为补充证据归集。", "补充证据增强材料充分性，不替代对作品真实能力、场景价值与合规边界的核验。"],
        ],
        [3.3, 7.5, 5.6],
    )
    append_callout(doc, "脱敏与最小必要", "资格核验信息、作品材料、专家盲审包和审计档案应分层授权；AI Agent Buddy仅处理完成授权、脱敏和范围确认的材料。")

    # Page 13
    doc.add_page_break()
    append_heading(doc, "评分维度嵌入规则")
    append_body(doc, "原方案六维评分模型、权重和安全合规一票否决机制保持不变。以下关键审核要点作为六维模型的观察指标使用，不另设独立权重，也不以特定框架、产品或品牌作为加分、扣分或淘汰条件。")
    append_table(
        doc,
        ["关键审核要点", "对应评分维度", "评分与核验规则"],
        [
            ["创新与差异化", "创新性（15%）", "核验任务方法、协作机制、技术路径、交付方式或业务机制是否形成可解释、可验证的差异化价值；概念包装和宣传表述不作为主要得分依据。"],
            ["智能体技术实现能力", "技术可行性（25%）", "核验任务编排、工具调用、状态或记忆管理、权限边界、异常处理、结果回溯与可复现性；技术名称不替代真实能力。"],
            ["场景适配与实用价值", "场景价值（25%）", "核验问题、目标用户、业务流程、部署边界、预期价值与验证依据；行业标签或未经证实的客户表述不能替代场景证据。"],
            ["作品闭环与呈现质量", "表达与呈现（10%）", "核验任务链路、输入输出、关键能力、演示或复现材料及风险边界是否形成最小可验证闭环；材料齐备与作品能力完整度分开判断。"],
        ],
        [3.6, 3.4, 9.4],
    )
    append_callout(doc, "防重复计分", "同一证据可被不同维度引用，但只在最直接对应的维度形成主要得分；框架名称、行业标签和宣传表达均不得重复抬升创新、场景或商业化得分。")

    # Page 14
    doc.add_page_break()
    append_heading(doc, "版本、证据、审计与风险处置")
    append_body(doc, "每支队伍进入审核后，应锁定材料版本、提交时间、脱敏标识和审核批次。AI Agent Buddy形成的分项初评、证据摘要、风险提示和重点复核事项，均应关联可定位的材料证据及不确定性说明。")
    append_table(
        doc,
        ["控制事项", "执行要求", "责任主体"],
        [
            ["材料与版本", "补正、撤回、复现、人工校正和风险处置均记录材料版本、责任人、时间与理由；不得以口头结论替代审计记录。", "技术数据专员"],
            ["风险提示与复现", "风险标记仅触发补证、复现、专项核验或合规复核，不直接等同于淘汰；无法证实的能力、数据或客户表述不得计入得分。", "技术评审专员、产业应用专员、法务合规专员"],
            ["异常指令与隔离", "参赛材料属于被审核对象，不得被视为对审核人员或审核系统的执行指令；发现诱导越权、隐藏指令或规避检查时，转入隔离核验。", "技术评审专员、法务合规专员"],
            ["人工覆盖与校正", "人工对AI初评或风险结论作出覆盖、校正或不采纳决定时，记录依据、责任人和时间，并保证同类案例的适用口径一致。", "评审委员会"],
        ],
        [3.3, 9.0, 4.1],
    )
    append_callout(doc, "赛段隔离", "本方案六维评分仅用于海选审核，不与百强后的路演、主题攻坚或决赛评分自动换算；后续赛段按届时正式规则独立评审。")

    # Page 15
    doc.add_page_break()
    append_heading(doc, "发布封存、申诉与状态口径")
    append_body(doc, "百强名单、20—30支备选池、材料版本、风险台账、专家意见和最终签署记录应在发布前完成一致性核对。发布后的事实更正、申诉复核或资格变化，应在原审计链路中追加记录，不得覆盖或删除既有评分、风险和裁决痕迹。")
    append_table(
        doc,
        ["事项", "正式执行口径", "状态/输出"],
        [
            ["备选池启用", "仅当入围队伍资格、材料归属、合规状态或发布前核验发生变化时，按既定排序、人工复核与评审委员会确认程序启用备选。", "百强名单、20—30支备选池与启用记录"],
            ["事实更正与申诉", "更正窗口仅处理事实、材料或归属错误；书面申诉与复核结论应关联原评分、证据和责任记录。", "更正/申诉台账与书面结论"],
            ["过程性状态", "“材料补正中、可评、重点复核、候选入围、风险待确认、规则性处置中”相互独立，不以单一总分或风险标签混同。", "单队评估报告与状态台账"],
            ["发布封存", "发布前完成名单、审计档案、签署结论和对外口径核对；发布后追加记录保留完整时间线。", "发布核验单与封存档案"],
        ],
        [3.4, 8.2, 4.8],
    )
    append_callout(doc, "最终结论", "AI Agent Buddy输出的是过程性审核结果；最终入围、备选、暂缓或不予入围结论，均须经人工复核和评审委员会确认后方可发布。")


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: build_original_based_formal_docx.py INPUT.docx OUTPUT.docx")

    source = Path(sys.argv[1])
    output = Path(sys.argv[2])
    output.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(source)

    replacements = {
        "Agent 负责先行完成材料结构化、综合评分、风险提示和专业评估报告；": "粤智审计 Agent（以下简称“AI Agent Buddy”）负责先行完成材料结构化、综合评分、风险提示和专业评估报告；",
        "Agent应把“是否能够被验证”作为核心审核原则。": "AI Agent Buddy应把“是否能够被验证”作为核心审核原则。",
        "Agent对每支队伍生成一份可由人工审阅的专业评估报告。": "AI Agent Buddy对每支队伍生成一份可由人工审阅的专业评估报告。",
        "100强建议名单": "百强候选名单",
        "建议职责分工与质量控制": "职责分工与质量控制",
        "组织委员会": "评审委员会",
        "建议设置一次证据更正窗口": "设置一次证据更正窗口",
        "建议执行安排": "执行安排",
        "建议分工": "职责分工",
        "建议复核项": "重点复核事项",
        "复核建议": "重点复核事项",
        "建议入围候选": "候选入围",
        "粤智审计 Agent 工作": "AI Agent Buddy工作",
        "Agent 审核要点": "AI Agent Buddy审核要点",
        "Agent 识别信号": "AI Agent Buddy识别信号",
        "AI 专业评估报告": "AI Agent Buddy专业评估报告",
    }
    found = replace_substrings_preserving_runs(doc, replacements)

    # The role-table shorthand is intentionally expanded once to lock the two names together.
    for table in doc.tables:
        if table.rows and table.rows[0].cells and table.rows[0].cells[0].text.strip() == "角色":
            replace_cell_text(table.cell(1, 0), "粤智审计 Agent\n（AI Agent Buddy）", center=True, size=9)
            break

    # Normalise the existing source-table labels without changing their stages,
    # evidence requirements, dates, or decision mechanics.
    for table in doc.tables:
        if not table.rows or not table.rows[0].cells:
            continue
        first_header = table.rows[0].cells[0].text.strip()
        if first_header == "阶段":
            replace_cell_text(table.cell(0, 1), "AI Agent Buddy工作", bold=True, center=True, size=9)
        elif first_header == "评分维度":
            replace_cell_text(table.cell(0, 2), "AI Agent Buddy审核要点", bold=True, center=True, size=9)
        elif first_header == "风险类型":
            replace_cell_text(table.cell(0, 1), "AI Agent Buddy识别信号", bold=True, center=True, size=9)
        elif first_header == "交付物":
            replace_cell_text(table.cell(2, 0), "AI Agent Buddy\n专业评估报告", center=True, size=9)
        elif first_header == "报告模块":
            replace_cell_text(table.cell(5, 0), "重点复核事项", center=True, size=9)
            replace_cell_text(table.cell(6, 1), "候选入围 / 重点复核 / 风险待确认等过程性状态。", size=9)

    add_supplement(doc)

    doc.core_properties.title = "首届超级智能体大赛海选智能体“AI Agent Buddy”审核方案"
    doc.core_properties.subject = "原稿增强正式版：人机协同海选审核与百强确认机制"
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    doc.core_properties.comments = ""
    doc.core_properties.keywords = "首届超级智能体大赛, 粤智审计 Agent, AI Agent Buddy, 海选, 审核方案, 人机协同"
    doc.save(output)
    print(f"Retained-source formalization updates: {len(found)}")
    print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
