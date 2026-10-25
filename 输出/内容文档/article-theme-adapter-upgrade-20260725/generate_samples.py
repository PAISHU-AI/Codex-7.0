from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches as PptInches
from pptx.util import Pt as PptPt


ROOT = Path(__file__).resolve().parent
SOURCE_HTML = Path(
    "/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/"
    "内容成品/2026-07-25_电商运营公众号文章_第11篇_24种主题/"
    "电商运营系列_第11篇_页面规则要写清四件事_A1_经典商务.html"
)
OUT = ROOT / "deliverables"


@dataclass
class ArticleSection:
    title: str
    paragraphs: list[str]


class ArticleParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.current_tag: str | None = None
        self.items: list[tuple[str, str]] = []
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"p", "h1", "h2"}:
            self.current_tag = tag
            self._buf = []

    def handle_data(self, data: str) -> None:
        if self.current_tag:
            self._buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == self.current_tag:
            text = re.sub(r"\s+", " ", "".join(self._buf)).strip()
            if text:
                self.items.append((tag, text))
            self.current_tag = None
            self._buf = []


def load_article() -> tuple[str, str, str, list[ArticleSection]]:
    parser = ArticleParser()
    parser.feed(SOURCE_HTML.read_text(encoding="utf-8"))
    badge = ""
    title = ""
    intro = ""
    sections: list[ArticleSection] = []
    current: ArticleSection | None = None
    first_p_seen = False

    for tag, text in parser.items:
        if tag == "h1":
            title = text
        elif tag == "h2":
            if current:
                sections.append(current)
            current = ArticleSection(text, [])
        elif tag == "p":
            if not badge:
                badge = text
            elif not first_p_seen:
                intro = text
                first_p_seen = True
            elif current:
                current.paragraphs.append(text)
    if current:
        sections.append(current)
    return badge, title, intro, sections


THEMES = {
    "A6_创意拼贴": {
        "name": "A6 创意拼贴",
        "slug": "A6_创意拼贴",
        "ink": "#151515",
        "muted": "#5f646b",
        "paper": "#fbf7ef",
        "panel": "#fffdf7",
        "accent": "#e04f2f",
        "accent2": "#1f6f68",
        "line": "#241f1a",
        "font_title": "'Noto Serif CJK SC','Source Han Serif SC','Songti SC',serif",
        "font_body": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "layout": "collage",
        "description": "错位贴片、纸张拼贴、章节便签和规则卡，强调主题探索感。",
    },
    "A16_作战手册": {
        "name": "A16 作战手册",
        "slug": "A16_作战手册",
        "ink": "#172018",
        "muted": "#58605a",
        "paper": "#f2f4ec",
        "panel": "#ffffff",
        "accent": "#2f6b3f",
        "accent2": "#b88732",
        "line": "#c8d0c1",
        "font_title": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "font_body": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "layout": "fieldbook",
        "description": "执行编号、SOP 检查、四件事任务卡，最贴合运营规则沉淀。",
    },
    "A17_数据仪表盘": {
        "name": "A17 数据仪表盘",
        "slug": "A17_数据仪表盘",
        "ink": "#102235",
        "muted": "#607184",
        "paper": "#f3f7fb",
        "panel": "#ffffff",
        "accent": "#176ea6",
        "accent2": "#12a87d",
        "line": "#d6e3ee",
        "font_title": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "font_body": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "layout": "dashboard",
        "description": "指标卡、观察/解释/动作三栏、复核触发点，验证数据复盘主题差异。",
    },
    "A23_品牌大片": {
        "name": "A23 品牌大片",
        "slug": "A23_品牌大片",
        "ink": "#f8f4ee",
        "muted": "#cbbfae",
        "paper": "#171412",
        "panel": "#f8f4ee",
        "accent": "#d94d33",
        "accent2": "#d6a84f",
        "line": "#4b4038",
        "font_title": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "font_body": "'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif",
        "layout": "launch",
        "description": "满版冲击、海报式章节、强判断开场，验证公众号文章视觉上限。",
    },
}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def section_class(i: int, layout: str) -> str:
    if layout == "collage":
        return "note-card tilt-a" if i % 2 else "note-card tilt-b"
    if layout == "fieldbook":
        return "mission-card"
    if layout == "dashboard":
        return "metric-panel"
    return "launch-panel"


def core_css(theme: dict) -> str:
    return f"""
    :root {{
      --paper: {theme['paper']};
      --panel: {theme['panel']};
      --ink: {theme['ink']};
      --muted: {theme['muted']};
      --accent: {theme['accent']};
      --accent2: {theme['accent2']};
      --line: {theme['line']};
      --title-font: {theme['font_title']};
      --body-font: {theme['font_body']};
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: var(--body-font);
      overflow-x: hidden;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    .page-shell {{
      width: min(100%, 980px);
      margin: 0 auto;
      padding: 28px 18px 64px;
    }}
    .export-contract {{
      display: none;
    }}
    .hero, .section, .rule-card, .continuity-card, .triad {{
      page-break-inside: avoid;
      break-inside: avoid-page;
    }}
    .heading-pair {{
      page-break-inside: avoid;
      break-inside: avoid;
    }}
    h1, h2, h3 {{
      font-family: var(--title-font);
      margin: 0;
      page-break-after: avoid;
      break-after: avoid-page;
      orphans: 3;
      widows: 3;
    }}
    p {{
      margin: 0;
      font-size: 16px;
      line-height: 1.9;
      letter-spacing: .01em;
      orphans: 3;
      widows: 3;
    }}
    .body-copy p + p {{ margin-top: 14px; }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 10px;
      color: var(--accent);
      font-size: 13px;
      font-weight: 700;
      letter-spacing: .08em;
      text-transform: uppercase;
    }}
    .lead {{
      font-size: 18px;
      line-height: 1.86;
      font-weight: 520;
    }}
    .rule-card {{
      margin-top: 28px;
      padding: 18px;
      border: 1px solid var(--line);
      background: color-mix(in srgb, var(--panel) 88%, var(--paper));
    }}
    .rule-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
      margin-top: 14px;
    }}
    .rule-item {{
      min-height: 96px;
      padding: 12px;
      border: 1px solid var(--line);
      background: var(--panel);
    }}
    .rule-item strong {{
      display: block;
      margin-bottom: 8px;
      color: var(--accent);
      font-size: 13px;
      letter-spacing: .04em;
    }}
    .rule-item span {{
      display: block;
      color: var(--ink);
      font-size: 14px;
      line-height: 1.55;
    }}
    .export-note {{
      margin-top: 32px;
      padding: 16px;
      border: 1px dashed var(--line);
      color: var(--muted);
      font-size: 13px;
      line-height: 1.7;
    }}
    @media (max-width: 720px) {{
      .page-shell {{ padding: 22px 14px 44px; }}
      .rule-grid {{ grid-template-columns: 1fr; }}
      p {{ font-size: 15.8px; line-height: 1.85; }}
      .lead {{ font-size: 17px; }}
    }}
    @page {{
      size: A4;
      margin: 18mm 20mm 18mm;
      background: var(--paper);
    }}
    @media print {{
      .page-shell {{ width: auto; max-width: none; padding: 0; }}
      body {{ background: var(--paper); }}
      p {{ font-size: 10.5pt; line-height: 1.72; }}
      .lead {{ font-size: 12pt; }}
      .section {{ margin-top: 12mm !important; }}
    }}
    """


def layout_css(layout: str) -> str:
    if layout == "collage":
        return """
        .hero {
          position: relative;
          padding: 34px 24px 30px;
          border: 2px solid var(--line);
          background:
            linear-gradient(90deg, transparent 0 72%, color-mix(in srgb, var(--accent) 14%, transparent) 72%),
            var(--panel);
          box-shadow: 10px 10px 0 color-mix(in srgb, var(--accent2) 32%, transparent);
        }
        .hero h1 { max-width: 780px; margin-top: 18px; font-size: clamp(34px, 6vw, 66px); line-height: 1.05; letter-spacing: -.02em; }
        .lead { max-width: 760px; margin-top: 24px; padding: 18px; border: 1px solid var(--line); background: var(--paper); }
        .section { margin-top: 34px; display: grid; grid-template-columns: 148px 1fr; gap: 20px; align-items: start; }
        .note-index { color: var(--accent); font-size: 44px; line-height: 1; font-family: var(--title-font); }
        .note-card { padding: 22px; border: 2px solid var(--line); background: var(--panel); }
        .tilt-a { transform: rotate(-.35deg); }
        .tilt-b { transform: rotate(.35deg); }
        .section h2 { margin-bottom: 14px; font-size: 25px; line-height: 1.35; }
        @media (max-width: 720px) { .section { grid-template-columns: 1fr; gap: 10px; } .note-index { font-size: 30px; } .tilt-a,.tilt-b{ transform:none; } }
        @media print { .hero { box-shadow: none; } .tilt-a,.tilt-b{ transform:none; } }
        """
    if layout == "fieldbook":
        return """
        .hero { padding: 28px; border: 1px solid var(--line); background: var(--panel); }
        .hero h1 { margin-top: 16px; max-width: 760px; font-size: clamp(32px, 5vw, 54px); line-height: 1.14; letter-spacing: -.01em; }
        .lead { margin-top: 22px; padding: 18px 20px; border-left: 8px solid var(--accent); background: color-mix(in srgb, var(--accent) 7%, var(--paper)); }
        .field-strip { margin-top: 24px; display: grid; grid-template-columns: repeat(4, 1fr); border: 1px solid var(--line); }
        .field-strip div { padding: 12px; border-right: 1px solid var(--line); color: var(--muted); font-size: 13px; }
        .field-strip div:last-child { border-right: 0; }
        .section { margin-top: 26px; padding: 22px; border: 1px solid var(--line); background: var(--panel); }
        .mission-head { display: grid; grid-template-columns: 84px 1fr; gap: 16px; align-items: baseline; margin-bottom: 12px; }
        .mission-no { color: var(--accent); font-weight: 800; letter-spacing: .08em; }
        .section h2 { font-size: 23px; line-height: 1.35; }
        .body-copy { border-top: 1px solid var(--line); padding-top: 14px; }
        @media (max-width: 720px) { .field-strip { grid-template-columns: 1fr 1fr; } .field-strip div { border-bottom:1px solid var(--line); } .mission-head { grid-template-columns: 1fr; gap: 4px; } }
        """
    if layout == "dashboard":
        return """
        .hero { padding: 26px; border: 1px solid var(--line); background: var(--panel); }
        .hero h1 { margin-top: 18px; font-size: clamp(32px, 5vw, 58px); line-height: 1.08; letter-spacing: -.02em; }
        .lead { margin-top: 20px; max-width: 780px; }
        .kpi-grid { margin-top: 24px; display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
        .kpi { padding: 16px; border: 1px solid var(--line); background: color-mix(in srgb, var(--accent) 5%, var(--panel)); }
        .kpi b { display:block; font-size: 26px; color: var(--accent); font-family: 'Noto Sans Mono CJK SC', monospace; }
        .kpi span { display:block; margin-top: 8px; color: var(--muted); font-size: 13px; }
        .section { margin-top: 24px; display: grid; grid-template-columns: 250px 1fr; gap: 16px; }
        .metric-panel { padding: 18px; border: 1px solid var(--line); background: var(--panel); }
        .section h2 { font-size: 22px; line-height: 1.35; color: var(--accent); }
        .triad { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
        .triad div { padding: 12px; border: 1px solid var(--line); background: #fff; }
        .triad strong { display:block; margin-bottom: 6px; font-size: 13px; color: var(--accent2); }
        @media (max-width: 760px) { .kpi-grid,.triad { grid-template-columns: 1fr; } .section { grid-template-columns: 1fr; } }
        """
    return """
    .page-shell { width: min(100%, 1120px); }
    .hero { min-height: 72vh; display: flex; flex-direction: column; justify-content: center; padding: 44px 22px; border-bottom: 1px solid var(--line); }
    .hero h1 { max-width: 930px; margin-top: 18px; font-size: clamp(42px, 8vw, 104px); line-height: .98; letter-spacing: -.04em; }
    .lead { margin-top: 30px; max-width: 760px; color: var(--muted); }
    .section { margin-top: 40px; padding: 26px 0; border-top: 1px solid var(--line); display: grid; grid-template-columns: 38% 1fr; gap: 44px; }
    .section h2 { font-size: clamp(28px, 4vw, 48px); line-height: 1.06; letter-spacing: -.025em; color: var(--ink); }
    .body-copy p { color: var(--muted); }
    .rule-card { background: transparent; color: var(--ink); }
    .rule-item { background: #211d1a; }
    @media (max-width: 760px) { .hero { min-height:auto; } .section { grid-template-columns: 1fr; gap: 16px; } }
    @media print { .hero { min-height:auto; } .section { grid-template-columns: 1fr; } }
    """


def render_section(sec: ArticleSection, idx: int, theme: dict) -> str:
    layout = theme["layout"]
    block_id = f"section-{idx:02d}"
    body = "\n".join(f"<p>{esc(p)}</p>" for p in sec.paragraphs)
    first = esc(sec.paragraphs[0]) if sec.paragraphs else ""
    if layout == "collage":
        return f"""
        <section class="section" data-block-id="{block_id}" data-export-role="article-section">
          <div class="note-index">#{idx:02d}</div>
          <div class="{section_class(idx, layout)}">
            <div class="heading-pair" data-keep-with-next="true">
              <h2>{esc(sec.title)}</h2>
            </div>
            <div class="body-copy">{body}</div>
          </div>
        </section>
        """
    if layout == "fieldbook":
        return f"""
        <section class="section {section_class(idx, layout)}" data-block-id="{block_id}" data-export-role="mission-section">
          <div class="mission-head heading-pair" data-keep-with-next="true">
            <span class="mission-no">TASK {idx:02d}</span>
            <h2>{esc(sec.title)}</h2>
          </div>
          <div class="body-copy">{body}</div>
        </section>
        """
    if layout == "dashboard":
        return f"""
        <section class="section" data-block-id="{block_id}" data-export-role="dashboard-section">
          <div class="{section_class(idx, layout)} heading-pair" data-keep-with-next="true">
            <h2>{esc(sec.title)}</h2>
          </div>
          <div class="body-copy metric-panel">
            {body}
            <div class="triad" data-block-id="{block_id}-triad" data-export-role="keep-card">
              <div><strong>观察</strong><span>{esc(first[:38])}...</span></div>
              <div><strong>解释</strong><span>只保留可验证推断，避免把波动写成结论。</span></div>
              <div><strong>动作</strong><span>下一轮只测试一个主变量，并记录失效条件。</span></div>
            </div>
          </div>
        </section>
        """
    return f"""
    <section class="section {section_class(idx, layout)}" data-block-id="{block_id}" data-export-role="launch-section">
      <div class="heading-pair" data-keep-with-next="true"><h2>{esc(sec.title)}</h2></div>
      <div class="body-copy">{body}</div>
    </section>
    """


def build_html(theme_key: str, theme: dict, badge: str, title: str, intro: str, sections: list[ArticleSection]) -> str:
    css = core_css(theme) + layout_css(theme["layout"])
    rule_labels = ["解决什么", "改了什么", "看到什么", "何时失效"]
    rule_desc = [
        "从用户原话或动作卡点开始，不从解决方案开始。",
        "写成别人能复现的版本差异，标清没有动的变量。",
        "把观察、解释和下一轮测试拆开，不让猜测冒充结论。",
        "绑定商品版本、页面结构、服务边界和复核触发点。",
    ]
    rule_items = "\n".join(
        f"<div class=\"rule-item\"><strong>{esc(a)}</strong><span>{esc(b)}</span></div>"
        for a, b in zip(rule_labels, rule_desc)
    )
    kpi = ""
    if theme["layout"] == "dashboard":
        kpi = """
        <div class="kpi-grid" data-block-id="dashboard-kpis" data-export-role="keep-card">
          <div class="kpi"><b>04</b><span>规则卡核心字段</span></div>
          <div class="kpi"><b>01</b><span>每轮只测主变量</span></div>
          <div class="kpi"><b>03</b><span>观察 / 解释 / 动作</span></div>
          <div class="kpi"><b>∞</b><span>失效条件必须复核</span></div>
        </div>
        """
    field = ""
    if theme["layout"] == "fieldbook":
        field = """
        <div class="field-strip" data-block-id="field-strip" data-export-role="keep-card">
          <div>对象：商品页规则</div><div>周期：一次改版后</div><div>动作：复核与沉淀</div><div>结果：可调用规则卡</div>
        </div>
        """
    section_html = "\n".join(render_section(sec, i + 1, theme) for i, sec in enumerate(sections))
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(theme['name'])}｜页面规则要写清四件事</title>
  <style>{css}</style>
</head>
<body data-theme="{esc(theme['name'])}" data-source-role="semantic-html-master">
  <script type="application/json" class="export-contract">{json.dumps({
      "source": "semantic-html-master",
      "theme": theme["name"],
      "rules": [
          "Split by data-block-id, never by absolute pixel position.",
          "Keep h2 with its first paragraph.",
          "Do not split a rule card, triad card, or KPI card across surfaces.",
          "PPTX is a second narrative cut: one judgment per slide, never one article paragraph per slide.",
      ],
  }, ensure_ascii=False)}</script>
  <main class="page-shell">
    <header class="hero" data-block-id="hero" data-export-role="keep-cover">
      <div class="eyebrow">{esc(badge)} · {esc(theme['name'])}</div>
      <h1>{esc(title)}</h1>
      <p class="lead" data-block-id="lead" data-export-role="keep-with-title">{esc(intro)}</p>
      {field}
      {kpi}
    </header>
    <aside class="rule-card" data-block-id="minimal-rule-card" data-export-role="keep-card">
      <h3>最小规则卡：导出时作为完整组件保留</h3>
      <div class="rule-grid">{rule_items}</div>
    </aside>
    {section_html}
    <footer class="export-note" data-block-id="export-qa-note" data-export-role="keep-footer">
      输出层规则：HTML 是语义母版；PDF 使用 print CSS 和 keep-with-next；Word 映射为原生标题/段落/表格并启用 widowControl、keepNext、cantSplit；PPTX 按语义块二次叙事，不按自然段机械截断。
    </footer>
  </main>
</body>
</html>
"""


def set_keep_next(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_pr.append(OxmlElement("w:keepNext"))


def set_keep_lines(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_pr.append(OxmlElement("w:keepLines"))


def set_widow_control(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    p_pr.append(OxmlElement("w:widowControl"))


def set_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def style_run(run, font: str, size: int, color: str, bold: bool = False) -> None:
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    run.font.size = Pt(size)
    run.font.color.rgb = RGBColor.from_string(color.replace("#", ""))
    run.bold = bold


def build_docx(theme: dict, badge: str, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    doc = Document()
    sec = doc.sections[0]
    sec.start_type = WD_SECTION_START.NEW_PAGE
    sec.top_margin = Inches(0.86)
    sec.bottom_margin = Inches(0.78)
    sec.left_margin = Inches(0.82)
    sec.right_margin = Inches(0.82)
    # The local LibreOffice renderer used for DOCX QA resolves the earlier
    # article DOCX files with STHeiti. Binding to Noto Sans CJK SC here caused
    # missing Chinese glyphs in rendered PNGs on this machine.
    font = "STHeiti"
    accent = theme["accent"].replace("#", "")
    ink = "111111" if theme["layout"] == "launch" else theme["ink"].replace("#", "")

    normal = doc.styles["Normal"]
    normal.font.name = font
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), font)
    normal.font.size = Pt(10.5)

    p = doc.add_paragraph()
    r = p.add_run(f"{badge} · {theme['name']}")
    style_run(r, font, 9, accent, True)
    set_keep_next(p)

    p = doc.add_paragraph()
    r = p.add_run(title)
    style_run(r, font, 22, ink, True)
    p.paragraph_format.space_after = Pt(8)
    set_keep_next(p)

    p = doc.add_paragraph()
    r = p.add_run(intro)
    style_run(r, font, 11, ink, False)
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_after = Pt(12)
    set_keep_lines(p)
    set_widow_control(p)

    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    labels = ["解决什么", "改了什么", "看到什么", "何时失效"]
    values = ["卡点", "版本差异", "观察/解释", "复核触发"]
    for i, cell in enumerate(table.rows[0].cells):
        cell.text = f"{labels[i]}\n{values[i]}"
        for para in cell.paragraphs:
            set_keep_lines(para)
    set_cant_split(table.rows[0])

    for idx, sec_data in enumerate(sections, start=1):
        h = doc.add_paragraph()
        h.style = doc.styles["Heading 1"]
        h_run = h.add_run(f"{idx:02d}  {sec_data.title}")
        style_run(h_run, font, 15, accent, True)
        h.paragraph_format.space_before = Pt(14)
        h.paragraph_format.space_after = Pt(4)
        set_keep_next(h)
        for n, para_text in enumerate(sec_data.paragraphs):
            p = doc.add_paragraph()
            r = p.add_run(para_text)
            style_run(r, font, 10.5, ink)
            p.paragraph_format.line_spacing = 1.45
            p.paragraph_format.space_after = Pt(5)
            set_widow_control(p)
            if n == 0:
                set_keep_lines(p)

    note = doc.add_paragraph()
    run = note.add_run("导出 QA：标题启用 keepNext；正文启用 widowControl；规则卡表格行启用 cantSplit；语义块不按像素位置切分。")
    style_run(run, font, 9, "666666")
    out = OUT / f"电商运营第11篇_{theme['slug']}_导出适配样张.docx"
    doc.save(out)
    return out


def add_textbox(slide, x, y, w, h, text, size=24, color="111111", bold=False, align=None):
    box = slide.shapes.add_textbox(PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    tf = box.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    if align:
        p.alignment = align
    for run in p.runs:
        run.font.name = "Noto Sans CJK SC"
        run.font.size = PptPt(size)
        run.font.color.rgb = PptRGBColor.from_string(color.replace("#", ""))
        run.font.bold = bold
    return box


def build_pptx(theme: dict, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]
    bg = "171412" if theme["layout"] == "launch" else theme["paper"].replace("#", "")
    ink = "F8F4EE" if theme["layout"] == "launch" else theme["ink"].replace("#", "")
    muted = "CBBFAE" if theme["layout"] == "launch" else theme["muted"].replace("#", "")
    accent = theme["accent"].replace("#", "")

    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptRGBColor.from_string(bg)
    add_textbox(slide, .62, .5, 4, .35, theme["name"] + " · PPTX 语义分页样张", 14, accent, True)
    add_textbox(slide, .62, 1.18, 11.6, 1.5, title, 34, ink, True)
    add_textbox(slide, .68, 3.05, 9.8, 1.3, intro, 18, muted)
    add_textbox(slide, .68, 6.64, 7.5, .35, "规则：一页一判断；句子不跨页；规则卡不拆散；内容不足时拆成解释页，不缩字硬塞。", 12, muted)

    selected = sections[:4] + sections[-2:]
    for idx, sec_data in enumerate(selected, start=1):
        slide = prs.slides.add_slide(blank)
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = PptRGBColor.from_string(bg)
        add_textbox(slide, .62, .42, 1.5, .4, f"{idx:02d}", 20, accent, True)
        add_textbox(slide, .62, .92, 11.2, .82, sec_data.title, 28, ink, True)
        body = "\n".join(f"· {p}" for p in sec_data.paragraphs[:2])
        add_textbox(slide, .9, 2.0, 10.9, 3.6, body, 18, muted)
        add_textbox(slide, .9, 6.46, 9.8, .36, "QA：本页来自一个完整语义块；没有把单句截断到下一页。", 12, accent)

    slide = prs.slides.add_slide(blank)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PptRGBColor.from_string(bg)
    add_textbox(slide, .8, .8, 10.8, .8, "最小规则卡", 32, ink, True)
    card_text = "解决什么：用户卡点\n改了什么：版本差异\n看到什么：观察与解释分开\n何时失效：触发复核条件"
    add_textbox(slide, 1.2, 2.0, 10.2, 2.2, card_text, 24, muted, False, PP_ALIGN.LEFT)
    add_textbox(slide, 1.2, 6.28, 10, .38, "这张卡作为整体组件进入 PPTX，不跨页、不拆句、不截图化正文。", 14, accent, True)
    out = OUT / f"电商运营第11篇_{theme['slug']}_PPTX语义分页样张.pptx"
    prs.save(out)
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    badge, title, intro, sections = load_article()
    manifest = {
        "source_html": str(SOURCE_HTML),
        "source_sections": len(sections),
        "outputs": [],
        "qa_rules": [
            "HTML carries data-block-id and data-export-role.",
            "PDF print CSS uses keep-with-next style grouping and break avoidance for cards.",
            "DOCX headings use keepNext, body uses widowControl, and rule-card rows use cantSplit.",
            "PPTX is a semantic narrative cut; it never splits a sentence across slides.",
        ],
    }
    for key, theme in THEMES.items():
        html_text = build_html(key, theme, badge, title, intro, sections)
        html_path = OUT / f"电商运营第11篇_{theme['slug']}_HTML语义母版.html"
        html_path.write_text(html_text, encoding="utf-8")
        docx_path = build_docx(theme, badge, title, intro, sections)
        pptx_path = build_pptx(theme, title, intro, sections)
        manifest["outputs"].append(
            {
                "theme": theme["name"],
                "html": str(html_path),
                "docx": str(docx_path),
                "pptx": str(pptx_path),
                "layout": theme["layout"],
                "description": theme["description"],
            }
        )
    (OUT / "theme-adapter-export-qa-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({"out": str(OUT), "themes": list(THEMES)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
