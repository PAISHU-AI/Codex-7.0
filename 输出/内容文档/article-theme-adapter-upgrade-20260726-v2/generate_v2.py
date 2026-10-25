from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from pptx import Presentation
from pptx.dml.color import RGBColor as PptRGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches as PptInches
from pptx.util import Pt as PptPt


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "deliverables"
SOURCE_HTML = Path(
    "/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/"
    "内容成品/2026-07-25_电商运营公众号文章_第11篇_24种主题/"
    "电商运营系列_第11篇_页面规则要写清四件事_A1_经典商务.html"
)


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
    "A16": {
        "name": "A16 作战手册",
        "slug": "A16_作战手册",
        "mode": "ops",
        "paper": "#eef1e7",
        "panel": "#fbfcf7",
        "ink": "#162019",
        "muted": "#5d665d",
        "line": "#c9d2c1",
        "accent": "#255c38",
        "accent2": "#b9832d",
        "dark": "#101711",
        "inverse": "#f7f3e8",
        "skin": "低饱和作战绿、黄铜编号、表格式规则卡",
    },
    "A23": {
        "name": "A23 品牌大片",
        "slug": "A23_品牌大片",
        "mode": "brand",
        "paper": "#171311",
        "panel": "#f5efe5",
        "ink": "#f7f0e8",
        "muted": "#c7b8a7",
        "line": "#4a3e35",
        "accent": "#d84a31",
        "accent2": "#d8a94a",
        "dark": "#0f0c0a",
        "inverse": "#1b1612",
        "skin": "深色发布会底、大片标题、红金动作线、编辑式留白",
    },
}

RULES = [
    ("解决什么", "把经验从一句有效，落到用户卡点。"),
    ("改了什么", "记录版本差异，让下一次能复现。"),
    ("看到什么", "区分观察、解释和还不能证明的事。"),
    ("何时失效", "写清条件变化和复核触发点。"),
]


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def lead(text: str, limit: int = 78) -> str:
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit("，", 1)[0] or text[:limit]
    return cut + "。"


def strip_num(title: str) -> str:
    return re.sub(r"^\d+\s*", "", title).strip()


def article_css(theme: dict) -> str:
    mode = theme["mode"]
    shared = f"""
    :root {{
      --paper:{theme['paper']};
      --panel:{theme['panel']};
      --ink:{theme['ink']};
      --muted:{theme['muted']};
      --line:{theme['line']};
      --accent:{theme['accent']};
      --accent2:{theme['accent2']};
      --dark:{theme['dark']};
      --inverse:{theme['inverse']};
      --font-sans:'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif;
      --font-serif:'Noto Serif CJK SC','Source Han Serif SC','Songti SC',serif;
    }}
    * {{ box-sizing:border-box; }}
    html {{ background:var(--paper); }}
    body {{
      margin:0;
      color:var(--ink);
      background:var(--paper);
      font-family:var(--font-sans);
      -webkit-print-color-adjust:exact;
      print-color-adjust:exact;
    }}
    body::before {{
      content:"";
      position:fixed;
      inset:0;
      pointer-events:none;
      background:
        linear-gradient(90deg, rgba(255,255,255,.04) 1px, transparent 1px),
        linear-gradient(0deg, rgba(255,255,255,.04) 1px, transparent 1px);
      background-size:48px 48px;
      opacity:.42;
      z-index:-1;
    }}
    .contract {{ display:none; }}
    .doc {{
      width:min(100%, 1060px);
      margin:0 auto;
      padding:28px 18px 72px;
    }}
    .sheet {{
      position:relative;
      margin:0 auto 22px;
      padding:26mm 22mm 23mm;
      min-height:297mm;
      background:var(--paper);
      overflow:hidden;
      page-break-after:always;
    }}
    .sheet:last-child {{ page-break-after:auto; }}
    .safe {{ position:relative; z-index:1; }}
    h1,h2,h3,p {{ margin:0; }}
    h1,h2,h3 {{
      page-break-after:avoid;
      break-after:avoid-page;
      orphans:3;
      widows:3;
    }}
    p {{
      font-size:15.8px;
      line-height:1.88;
      letter-spacing:0;
      orphans:3;
      widows:3;
    }}
    .body p + p {{ margin-top:13px; }}
    .eyebrow {{
      display:inline-flex;
      gap:10px;
      align-items:center;
      color:var(--accent);
      font-size:12px;
      font-weight:800;
      letter-spacing:.08em;
    }}
    .eyebrow::before {{
      content:"";
      width:34px;
      height:2px;
      background:var(--accent2);
    }}
    .deck-note {{
      margin-top:26px;
      padding:14px 16px;
      border:1px solid var(--line);
      color:var(--muted);
      font-size:12px;
      line-height:1.7;
      break-inside:avoid;
    }}
    .rule-grid {{
      display:grid;
      grid-template-columns:repeat(4,1fr);
      gap:12px;
      margin-top:24px;
      break-inside:avoid;
    }}
    .rule {{
      min-height:118px;
      padding:16px 14px;
      border:1px solid var(--line);
      background:var(--panel);
      break-inside:avoid;
    }}
    .rule b {{
      display:block;
      font-size:24px;
      font-weight:900;
      color:var(--accent);
      line-height:1;
      margin-bottom:10px;
    }}
    .rule strong {{
      display:block;
      font-size:15px;
      margin-bottom:8px;
    }}
    .rule span {{
      color:var(--muted);
      font-size:12px;
      line-height:1.62;
    }}
    .chapter {{
      break-inside:auto;
      page-break-inside:auto;
    }}
    .chapter + .chapter {{ margin-top:28px; }}
    .chapter-head {{
      display:grid;
      grid-template-columns:72px 1fr;
      gap:18px;
      align-items:start;
      margin-bottom:16px;
      break-inside:avoid;
    }}
    .chapter-num {{
      height:72px;
      display:grid;
      place-items:center;
      font-family:var(--font-sans);
      font-size:24px;
      font-weight:900;
      color:var(--panel);
      background:var(--accent);
    }}
    .chapter h2 {{
      font-size:25px;
      line-height:1.22;
      font-weight:900;
    }}
    .summary {{
      margin-top:10px;
      color:var(--muted);
      font-size:14px;
      line-height:1.7;
    }}
    .continuity {{
      margin-top:20px;
      padding:16px 18px;
      border:1px solid var(--line);
      background:rgba(255,255,255,.42);
      color:var(--muted);
      font-size:13px;
      line-height:1.7;
      break-inside:avoid;
    }}
    @media print {{
      @page {{ size:A4; margin:0; background:var(--paper); }}
      body {{ background:var(--paper); }}
      .doc {{ width:210mm; padding:0; }}
      .sheet {{ width:210mm; min-height:297mm; margin:0; box-shadow:none; }}
      .rule,.chapter-head,.continuity,.deck-note {{ page-break-inside:avoid; break-inside:avoid; }}
    }}
    @media (max-width:760px) {{
      .sheet {{ min-height:0; padding:28px 20px; }}
      .rule-grid {{ grid-template-columns:1fr 1fr; }}
      .chapter-head {{ grid-template-columns:52px 1fr; }}
      .chapter-num {{ width:52px; height:52px; font-size:19px; }}
    }}
    """
    if mode == "ops":
        ops_css = """
    .sheet {{
      border:1px solid #d5ddcc;
      box-shadow:0 18px 60px rgba(23,32,24,.10);
    }}
    .cover::before {{
      content:"";
      position:absolute;
      inset:0 auto 0 0;
      width:31mm;
      background:var(--dark);
    }}
    .cover::after {{
      content:"04";
      position:absolute;
      right:19mm;
      top:20mm;
      font-size:154px;
      line-height:.8;
      font-weight:900;
      color:rgba(37,92,56,.10);
    }}
    .cover-visual {{
      position:absolute;
      right:22mm;
      top:31mm;
      width:62mm;
      height:104mm;
      padding:15mm 9mm;
      border:1px solid var(--line);
      background:
        linear-gradient(145deg, rgba(47,107,63,.14), transparent 42%),
        var(--panel);
      z-index:0;
    }}
    .cover-visual b {{
      display:block;
      color:var(--accent);
      font-size:82px;
      line-height:.75;
      font-weight:900;
    }}
    .cover-visual span {{
      display:block;
      margin-top:16mm;
      color:var(--muted);
      font-size:13px;
      line-height:1.7;
    }}
    .cover-grid {{
      display:block;
      padding-left:36mm;
      padding-right:90mm;
      min-height:214mm;
    }}
    .cover .ops-panel {{ display:none; }}
    .cover h1 {{
      font-size:38px;
      line-height:1.12;
      letter-spacing:0;
      max-width:560px;
    }}
    .intro {{
      margin-top:28px;
      padding-left:18px;
      border-left:4px solid var(--accent2);
      color:#354137;
      max-width:72mm;
      font-size:15.6px;
      line-height:1.82;
      font-weight:520;
    }}
    .ops-panel {{
      border:1px solid var(--line);
      background:var(--panel);
      padding:18px;
    }}
    .ops-panel h3 {{
      font-size:15px;
      margin-bottom:12px;
      color:var(--accent);
    }}
    .ops-row {{
      display:flex;
      justify-content:space-between;
      padding:10px 0;
      border-top:1px solid var(--line);
      font-size:13px;
      color:var(--muted);
    }}
    .ops-row strong {{ color:var(--ink); }}
    .chapter {{
      padding:22px;
      border:1px solid var(--line);
      background:linear-gradient(90deg, rgba(255,255,255,.68), rgba(255,255,255,.28));
    }}
    .body {{
      columns:2 260px;
      column-gap:28px;
    }}
        """
        return shared + ops_css.replace("{{", "{").replace("}}", "}")
    brand_css = """
    body::before {{
      background:
        linear-gradient(90deg, rgba(216,169,74,.05) 1px, transparent 1px),
        linear-gradient(0deg, rgba(216,169,74,.04) 1px, transparent 1px);
      background-size:56px 56px;
    }}
    .sheet {{
      background:
        linear-gradient(135deg, rgba(216,74,49,.18), transparent 28%),
        linear-gradient(180deg, #211915 0%, var(--paper) 58%, #0f0c0a 100%);
      color:var(--ink);
      box-shadow:0 20px 70px rgba(0,0,0,.32);
    }}
    .cover::before {{
      content:"";
      position:absolute;
      inset:18mm;
      border:1px solid rgba(216,169,74,.32);
    }}
    .cover::after {{
      content:"RULES";
      position:absolute;
      left:22mm;
      bottom:26mm;
      font-size:126px;
      font-weight:900;
      color:rgba(247,240,232,.055);
      line-height:.78;
    }}
    .cover-visual {{
      position:absolute;
      right:20mm;
      top:27mm;
      width:66mm;
      height:116mm;
      padding:12mm 9mm;
      border:1px solid rgba(216,169,74,.38);
      background:
        linear-gradient(135deg, rgba(216,74,49,.92) 0 28%, transparent 28% 100%),
        linear-gradient(35deg, rgba(216,169,74,.24), transparent 48%),
        #211813;
      z-index:0;
    }}
    .cover-visual b {{
      display:block;
      color:var(--accent2);
      font-size:74px;
      line-height:.82;
      font-weight:900;
    }}
    .cover-visual span {{
      display:block;
      margin-top:15mm;
      color:var(--muted);
      font-size:13px;
      line-height:1.7;
    }}
    .cover-grid {{
      display:block;
      padding-right:76mm;
      min-height:218mm;
    }}
    .cover .poster-mark {{ display:none; }}
    .cover h1 {{
      font-size:40px;
      line-height:1.06;
      letter-spacing:0;
      font-weight:900;
      max-width:98mm;
    }}
    .intro {{
      margin-top:30px;
      max-width:96mm;
      color:#eadfd3;
      font-size:15.8px;
      line-height:1.88;
    }}
    .poster-mark {{
      min-height:430px;
      border:1px solid rgba(216,169,74,.36);
      background:
        linear-gradient(150deg, rgba(216,74,49,.88) 0 18%, transparent 18% 100%),
        linear-gradient(35deg, rgba(216,169,74,.22), transparent 36%),
        #1f1713;
      padding:24px;
      display:flex;
      flex-direction:column;
      justify-content:space-between;
    }}
    .poster-mark b {{
      color:var(--accent2);
      font-size:82px;
      line-height:.86;
      font-weight:900;
    }}
    .poster-mark span {{
      color:var(--muted);
      font-size:13px;
      line-height:1.7;
    }}
    .rule {{
      background:#211915;
      color:var(--ink);
      border-color:rgba(216,169,74,.30);
    }}
    .rule span,.summary,.continuity {{ color:var(--muted); }}
    .chapter {{
      padding:24px 0 28px;
      border-top:1px solid rgba(216,169,74,.34);
    }}
    .chapter-num {{
      background:var(--accent);
      color:#fff7ef;
    }}
    .body {{
      max-width:790px;
    }}
        """
    return shared + brand_css.replace("{{", "{").replace("}}", "}")


def build_article_html(theme: dict, badge: str, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    blocks = []
    for idx, section in enumerate(sections, start=1):
        body = "\n".join(f"<p>{esc(p)}</p>" for p in section.paragraphs)
        blocks.append(
            f"""
            <section class="chapter" data-block-id="s{idx:02d}" data-export-role="section">
              <div class="chapter-head">
                <div class="chapter-num">{idx:02d}</div>
                <div>
                  <h2>{esc(strip_num(section.title))}</h2>
                  <p class="summary">{esc(lead(section.paragraphs[0] if section.paragraphs else section.title, 92))}</p>
                </div>
              </div>
              <div class="body">{body}</div>
            </section>
            """
        )
    rules = "\n".join(
        f"""<div class="rule" data-export-role="rule-card"><b>{i:02d}</b><strong>{esc(k)}</strong><span>{esc(v)}</span></div>"""
        for i, (k, v) in enumerate(RULES, start=1)
    )
    side = (
        """
        <aside class="ops-panel" data-export-role="rule-dashboard">
          <h3>沉淀规则不是写总结，是给下一次改版留可调用接口</h3>
          <div class="ops-row"><span>卡点</span><strong>先写问题句</strong></div>
          <div class="ops-row"><span>动作</span><strong>记录版本差异</strong></div>
          <div class="ops-row"><span>判断</span><strong>观察和解释分开</strong></div>
          <div class="ops-row"><span>复核</span><strong>条件变化即重看</strong></div>
        </aside>
        """
        if theme["mode"] == "ops"
        else """
        <aside class="poster-mark" data-export-role="visual-anchor">
          <b>04<br>RULES</b>
          <span>把一次改对，从短暂运气，压缩成下一轮可以调用的页面规则。</span>
        </aside>
        """
    )
    contract = {
        "binding": "draft-skill-contract-v2",
        "theme": theme["name"],
        "carrier_contracts": ["html-semantic-master", "chrome-print-pdf", "native-docx", "semantic-pptx"],
        "quality_target": {"html": 80, "pdf": 75, "pptx": 70},
    }
    html_text = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{esc(theme['name'])} · 电商运营第11篇 v2</title>
  <style>{article_css(theme)}</style>
</head>
<body>
  <script class="contract" type="application/json">{json.dumps(contract, ensure_ascii=False)}</script>
  <main class="doc" data-theme="{esc(theme['name'])}" data-skill-binding="content-file-theme-adapter-v2">
    <section class="sheet cover" data-block-id="cover" data-export-role="cover">
      <div class="cover-visual" aria-hidden="true"><b>04</b><span>RULE CARD<br>问题、动作、观察、失效条件，一次写清。</span></div>
      <div class="safe cover-grid">
        <div>
          <div class="eyebrow">{esc(badge)} · {esc(theme['name'])}</div>
          <h1>{esc(title)}</h1>
          <p class="intro">{esc(intro)}</p>
        </div>
        {side}
      </div>
    </section>
    <section class="sheet" data-block-id="rule-system" data-export-role="rule-system">
      <div class="safe">
        <div class="eyebrow">THE RULE CARD</div>
        <h2 style="font-size:34px;line-height:1.18;margin-top:18px;">一张页面规则卡，必须写清四件事</h2>
        <div class="rule-grid">{rules}</div>
        <p class="continuity">输出层约束：标题与首段成组；规则卡整体保留；正文自然流分页；PPTX 只按完整判断分页，不把一个句子拆成两页。</p>
      </div>
    </section>
    <section class="sheet" data-block-id="article-flow" data-export-role="article-body">
      <div class="safe">
        {"".join(blocks)}
        <p class="deck-note">PAISHU DESIGN · HTML 是语义母版，PDF 从本页打印，DOCX/PPTX 使用原生结构重建，不从网页截图。</p>
      </div>
    </section>
  </main>
</body>
</html>
"""
    path = OUT / f"电商运营第11篇_{theme['slug']}_文章HTML设计母版_v2.html"
    path.write_text(html_text, encoding="utf-8")
    return path


def deck_css(theme: dict) -> str:
    return f"""
    :root {{
      --bg:{theme['paper']};
      --fg:{theme['ink']};
      --muted:{theme['muted']};
      --accent:{theme['accent']};
      --accent2:{theme['accent2']};
      --line:{theme['line']};
      --panel:{theme['panel']};
      --font:'Noto Sans CJK SC','Source Han Sans SC','PingFang SC',sans-serif;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:#111; font-family:var(--font); color:var(--fg); }}
    deck-stage {{ display:block; width:100%; padding:20px; }}
    .slide {{
      width:min(100%, 1280px);
      aspect-ratio:16/9;
      margin:0 auto 22px;
      position:relative;
      overflow:hidden;
      background:var(--bg);
      color:var(--fg);
      border:1px solid var(--line);
      padding:60px 74px;
      page-break-after:always;
    }}
    .slide::before {{
      content:"";
      position:absolute;
      inset:0;
      background:
        linear-gradient(90deg, rgba(255,255,255,.055) 1px, transparent 1px),
        linear-gradient(0deg, rgba(255,255,255,.045) 1px, transparent 1px);
      background-size:64px 64px;
      opacity:.55;
    }}
    .layer {{ position:relative; z-index:1; }}
    .kicker {{ color:var(--accent2); font-size:20px; font-weight:800; letter-spacing:.08em; }}
    h1 {{ font-size:68px; line-height:1.05; margin:24px 0 0; max-width:840px; }}
    h2 {{ font-size:48px; line-height:1.08; margin:0; max-width:820px; }}
    p {{ font-size:25px; line-height:1.48; margin:0; max-width:760px; }}
    .big {{ position:absolute; right:68px; bottom:38px; font-size:190px; line-height:.8; font-weight:900; color:rgba(216,169,74,.16); }}
    .grid4 {{ display:grid; grid-template-columns:repeat(4,1fr); gap:18px; margin-top:48px; }}
    .card {{ min-height:250px; padding:24px; border:1px solid var(--line); background:rgba(255,255,255,.08); }}
    .card b {{ font-size:48px; color:var(--accent); display:block; }}
    .card strong {{ display:block; font-size:26px; margin:18px 0 12px; }}
    .card span {{ color:var(--muted); font-size:20px; line-height:1.55; }}
    .rail {{ position:absolute; left:0; top:0; bottom:0; width:34px; background:var(--accent); }}
    .footer {{ position:absolute; left:74px; right:74px; bottom:34px; display:flex; justify-content:space-between; color:var(--muted); font-size:15px; z-index:2; }}
    @media print {{ @page {{ size:16in 9in; margin:0; }} body {{ background:white; }} deck-stage {{ padding:0; }} .slide {{ width:16in; height:9in; margin:0; border:0; }} }}
    """


def build_deck_html(theme: dict, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    if theme["mode"] == "brand":
        return build_brand_deck_html(theme, title, intro, sections)
    cards = "\n".join(
        f"""<div class="card"><b>{i:02d}</b><strong>{esc(k)}</strong><span>{esc(v)}</span></div>"""
        for i, (k, v) in enumerate(RULES, start=1)
    )
    chosen = sections[1:5]
    section_slides = []
    for idx, section in enumerate(chosen, start=4):
        section_slides.append(
            f"""
            <section class="slide" data-screen-label="{idx:02d} {esc(strip_num(section.title))}">
              <div class="rail"></div><div class="layer">
                <div class="kicker">STEP {idx-3:02d}</div>
                <h2>{esc(strip_num(section.title))}</h2>
                <p style="margin-top:32px;">{esc(lead(section.paragraphs[0], 88))}</p>
              </div>
              <div class="big">0{idx-3}</div><div class="footer"><span>PAISHU DESIGN</span><span>{idx:02d}/09</span></div>
            </section>
            """
        )
    html_text = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(theme['name'])} Deck v2</title><style>{deck_css(theme)}</style></head>
<body>
<deck-stage data-skill-binding="ppt-master -> paishu-ppt-skill -> html-to-editable-pptx">
  <section class="slide" data-screen-label="01 Cover">
    <div class="rail"></div><div class="layer">
      <div class="kicker">{esc(theme['name'])} · 语义分页</div>
      <h1>{esc(title)}</h1>
      <p style="margin-top:34px;">{esc(intro)}</p>
    </div><div class="big">04</div><div class="footer"><span>PAISHU DESIGN</span><span>01/09</span></div>
  </section>
  <section class="slide" data-screen-label="02 Thesis">
    <div class="layer">
      <div class="kicker">CORE JUDGMENT</div>
      <h2>一次改对，不等于形成规则</h2>
      <p style="margin-top:38px;">要能复用，必须留下问题、动作、观察和失效条件。否则经验只会变成下一次争论的模糊印象。</p>
    </div><div class="footer"><span>PAISHU DESIGN</span><span>02/09</span></div>
  </section>
  <section class="slide" data-screen-label="03 Four Rules">
    <div class="layer"><div class="kicker">RULE SYSTEM</div><h2>四件事，不跨页，不拆句</h2><div class="grid4">{cards}</div></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>03/09</span></div>
  </section>
  {"".join(section_slides)}
  <section class="slide" data-screen-label="08 SOP Card">
    <div class="layer">
      <div class="kicker">MINIMUM SOP</div>
      <h2>把规则做成下一次能调用的四行卡片</h2>
      <p style="margin-top:36px;">用户问题或原话类型；已完成的具体改动；观察到什么、不能说明什么；适用条件和复核触发点。</p>
    </div><div class="big">CARD</div><div class="footer"><span>PAISHU DESIGN</span><span>08/09</span></div>
  </section>
  <section class="slide" data-screen-label="09 Close">
    <div class="layer"><div class="kicker">NEXT ACTION</div><h2>下次改版前，先问四个问题</h2><p style="margin-top:36px;">解决什么卡点？具体改了什么？实际看到了什么？什么变化出现后必须重新验证？</p></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>09/09</span></div>
  </section>
</deck-stage>
</body></html>
"""
    path = OUT / f"电商运营第11篇_{theme['slug']}_PPTX-HTML源_v2.html"
    path.write_text(html_text, encoding="utf-8")
    return path


def build_brand_deck_html(theme: dict, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    extra_css = """
    .brand-cover {
      display:grid;
      grid-template-columns:42% 58%;
      gap:0;
      padding:0;
      border-color:rgba(216,169,74,.34);
    }
    .brand-cover .visual {
      position:relative;
      min-height:100%;
      background:
        linear-gradient(135deg, rgba(216,74,49,.92) 0 23%, transparent 23% 100%),
        linear-gradient(28deg, rgba(216,169,74,.32), transparent 48%),
        #211813;
    }
    .brand-cover .visual::after {
      content:"04";
      position:absolute;
      left:54px;
      bottom:46px;
      font-size:220px;
      line-height:.78;
      font-weight:900;
      color:rgba(247,240,232,.10);
    }
    .brand-cover .copy { padding:78px 74px 60px 42px; }
    .brand-cover h1 { font-size:62px; max-width:680px; }
    .brand-thesis {
      padding:84px 92px;
      background:
        linear-gradient(90deg, #171311 0 58%, #241a15 58% 100%);
    }
    .brand-thesis h2 { font-size:72px; max-width:880px; }
    .brand-thesis p { margin-top:42px; max-width:660px; color:#d6c8b8; }
    .brand-rules .grid4 { grid-template-columns:repeat(2,1fr); max-width:760px; }
    .brand-rules .card { min-height:150px; background:#231a16; border-color:rgba(216,169,74,.32); }
    .brand-step {
      display:grid;
      grid-template-columns:38% 62%;
      padding:0;
      border-color:rgba(216,169,74,.30);
    }
    .brand-step .mark {
      position:relative;
      background:#221813;
      border-right:1px solid rgba(216,169,74,.28);
    }
    .brand-step .mark b {
      position:absolute;
      left:58px;
      top:62px;
      font-size:142px;
      line-height:.78;
      color:var(--accent2);
    }
    .brand-step .mark span {
      position:absolute;
      left:64px;
      bottom:68px;
      width:210px;
      color:var(--muted);
      font-size:18px;
      line-height:1.55;
    }
    .brand-step .copy { padding:84px 82px; }
    .brand-step h2 { font-size:54px; max-width:700px; }
    .brand-step p { margin-top:42px; color:#d8c8b6; }
    .brand-close {
      display:grid;
      place-items:center;
      text-align:center;
      background:#171311;
    }
    .brand-close h2 { font-size:70px; max-width:860px; }
    .brand-close p { margin:34px auto 0; color:#d8c8b6; }
    """
    section_slides = []
    for idx, section in enumerate(sections[1:5], start=4):
        step = idx - 3
        section_slides.append(
            f"""
            <section class="slide brand-step" data-screen-label="{idx:02d} {esc(strip_num(section.title))}">
              <div class="mark"><b>0{step}</b><span>完整判断页，不跨句，不压缩。</span></div>
              <div class="copy layer">
                <div class="kicker">SCENE {step:02d}</div>
                <h2>{esc(strip_num(section.title))}</h2>
                <p>{esc(lead(section.paragraphs[0], 92))}</p>
              </div>
              <div class="footer"><span>PAISHU DESIGN</span><span>{idx:02d}/09</span></div>
            </section>
            """
        )
    cards = "\n".join(
        f"""<div class="card"><b>{i:02d}</b><strong>{esc(k)}</strong><span>{esc(v)}</span></div>"""
        for i, (k, v) in enumerate(RULES, start=1)
    )
    html_text = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{esc(theme['name'])} Deck v2</title><style>{deck_css(theme)}{extra_css}</style></head>
<body>
<deck-stage data-skill-binding="ppt-master -> paishu-ppt-skill -> html-to-editable-pptx">
  <section class="slide brand-cover" data-screen-label="01 Cover">
    <div class="visual"></div>
    <div class="copy layer"><div class="kicker">{esc(theme['name'])} · 发布会式语义分页</div><h1>{esc(title)}</h1><p style="margin-top:34px;">{esc(intro)}</p></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>01/09</span></div>
  </section>
  <section class="slide brand-thesis" data-screen-label="02 Thesis">
    <div class="layer"><div class="kicker">BRAND THESIS</div><h2>经验不是回忆，是下一次行动的接口。</h2><p>一次改对如果没有留下来源、动作、观察和失效条件，就只能停在个人记忆里。</p></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>02/09</span></div>
  </section>
  <section class="slide brand-rules" data-screen-label="03 Four Rules">
    <div class="layer"><div class="kicker">FOUR RULES</div><h2>把四件事做成可调用卡片</h2><div class="grid4">{cards}</div></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>03/09</span></div>
  </section>
  {"".join(section_slides)}
  <section class="slide brand-step" data-screen-label="08 SOP Card">
    <div class="mark"><b>卡</b><span>最小规则卡，不追求长，只追求下一次能用。</span></div>
    <div class="copy layer"><div class="kicker">MINIMUM SOP</div><h2>四行写不清，就还不是规则。</h2><p>用户问题、具体改动、观察边界、复核触发。四行足够，关键是每行都能被追问。</p></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>08/09</span></div>
  </section>
  <section class="slide brand-close" data-screen-label="09 Close">
    <div class="layer"><div class="kicker">NEXT ACTION</div><h2>页面改对一次，才不会只是一场短暂运气。</h2><p>下一次改版前，先问四个问题，再决定要不要重写整页。</p></div>
    <div class="footer"><span>PAISHU DESIGN</span><span>09/09</span></div>
  </section>
</deck-stage>
</body></html>
"""
    path = OUT / f"电商运营第11篇_{theme['slug']}_PPTX-HTML源_v2.html"
    path.write_text(html_text, encoding="utf-8")
    return path


def rgb(hex_color: str) -> RGBColor:
    value = hex_color.strip("#")
    return RGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def set_keep(paragraph, next_: bool = False, lines: bool = False, widow: bool = False) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    if next_:
        p_pr.append(OxmlElement("w:keepNext"))
    if lines:
        p_pr.append(OxmlElement("w:keepLines"))
    if widow:
        p_pr.append(OxmlElement("w:widowControl"))


def set_row_cant_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))


def build_docx(theme: dict, badge: str, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.82)
    section.bottom_margin = Inches(0.78)
    section.left_margin = Inches(0.86)
    section.right_margin = Inches(0.86)
    normal = doc.styles["Normal"]
    normal.font.name = "Noto Sans CJK SC"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans CJK SC")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = rgb(theme["ink"] if theme["mode"] == "ops" else "#1b1612")
    p = doc.add_paragraph(f"{badge} · {theme['name']} · v2")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.runs[0].font.size = Pt(9)
    p.runs[0].font.color.rgb = rgb(theme["accent"])
    h = doc.add_heading(title, level=0)
    h.runs[0].font.name = "Noto Sans CJK SC"
    h.runs[0]._element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans CJK SC")
    h.runs[0].font.size = Pt(25)
    h.runs[0].font.bold = True
    h.runs[0].font.color.rgb = rgb(theme["accent"])
    set_keep(h, next_=True, lines=True)
    intro_p = doc.add_paragraph(intro)
    intro_p.paragraph_format.line_spacing = 1.55
    set_keep(intro_p, lines=True, widow=True)
    table = doc.add_table(rows=1, cols=4)
    table.style = "Table Grid"
    for idx, (key, value) in enumerate(RULES):
        cell = table.rows[0].cells[idx]
        cell.text = f"{key}\n{value}"
    set_row_cant_split(table.rows[0])
    for idx, section_item in enumerate(sections, start=1):
        h2 = doc.add_heading(f"{idx:02d} {strip_num(section_item.title)}", level=1)
        h2.runs[0].font.name = "Noto Sans CJK SC"
        h2.runs[0]._element.rPr.rFonts.set(qn("w:eastAsia"), "Noto Sans CJK SC")
        h2.runs[0].font.color.rgb = rgb(theme["accent"])
        set_keep(h2, next_=True, lines=True)
        for text in section_item.paragraphs:
            p = doc.add_paragraph(text)
            p.paragraph_format.line_spacing = 1.55
            set_keep(p, lines=len(text) < 80, widow=True)
    note = doc.add_paragraph("导出 QA：DOCX 使用原生标题、段落、表格；标题 keepNext，正文 widowControl，规则卡 cantSplit。")
    note.runs[0].font.size = Pt(9)
    note.runs[0].font.color.rgb = rgb(theme["muted"] if theme["mode"] == "ops" else "#5d534b")
    out = OUT / f"电商运营第11篇_{theme['slug']}_DOCX原生适配_v2.docx"
    doc.save(out)
    return out


def ppt_color(hex_color: str) -> PptRGBColor:
    value = hex_color.strip("#")
    return PptRGBColor(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))


def add_box(slide, x, y, w, h, color, transparency=0, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = ppt_color(color)
    shape.fill.transparency = transparency
    if line:
        shape.line.color.rgb = ppt_color(line)
        shape.line.width = PptPt(1)
    else:
        shape.line.fill.background()
    return shape


def add_text(slide, text, x, y, w, h, size, color, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = "Noto Sans CJK SC"
    run.font.size = PptPt(size)
    run.font.bold = bold
    run.font.color.rgb = ppt_color(color)
    return box


def add_footer(slide, theme: dict, index: int, total: int = 9):
    color = theme["muted"]
    add_text(slide, "PAISHU DESIGN", .62, 7.08, 3, .2, 8.5, color, True)
    add_text(slide, f"{index:02d}/{total:02d}", 12.05, 7.08, .7, .2, 8.5, color, True, PP_ALIGN.RIGHT)


def build_brand_pptx(theme: dict, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]
    bg = theme["paper"]
    fg = theme["ink"]
    accent = theme["accent"]
    accent2 = theme["accent2"]
    muted = theme["muted"]
    panel = "#231a16"
    for idx in range(9):
        slide = prs.slides.add_slide(blank)
        add_box(slide, 0, 0, 13.333, 7.5, bg)
        add_box(slide, 0, 0, 13.333, .16, accent)
        add_box(slide, .6, .52, 12.1, 6.44, "#201711", 35, theme["line"])
        add_footer(slide, theme, idx + 1)
    s = prs.slides[0]
    add_box(s, 0, 0, 4.75, 7.5, "#211813")
    add_box(s, 0, 0, 2.95, 1.35, accent)
    add_text(s, "04", .72, 4.35, 2.9, 1.2, 82, accent2, True)
    add_text(s, theme["name"] + " · v2", 5.25, .78, 3.4, .3, 13, accent2, True)
    add_text(s, title, 5.25, 1.55, 6.6, 1.65, 31, fg, True)
    add_text(s, intro, 5.28, 3.72, 5.7, 1.1, 15.5, muted)
    s = prs.slides[1]
    add_text(s, "BRAND THESIS", .82, .88, 3.4, .3, 12, accent2, True)
    add_text(s, "经验不是回忆，是下一次行动的接口。", .82, 1.58, 8.8, 1.7, 40, fg, True)
    add_text(s, "一次改对如果没有留下来源、动作、观察和失效条件，就只能停在个人记忆里。", .86, 4.4, 6.5, .9, 16, muted)
    add_box(s, 9.6, 1.3, 1.7, 4.2, accent, 10)
    add_text(s, "RULES", 9.72, 3.02, 1.45, .5, 24, fg, True, PP_ALIGN.CENTER)
    s = prs.slides[2]
    add_text(s, "FOUR RULES", .82, .82, 2.8, .3, 12, accent2, True)
    add_text(s, "把四件事做成可调用卡片", .82, 1.38, 7.0, .72, 30, fg, True)
    for i, (key, value) in enumerate(RULES):
        x = .92 + (i % 2) * 5.15
        y = 2.48 + (i // 2) * 1.72
        add_box(s, x, y, 4.62, 1.28, panel, 0, theme["line"])
        add_text(s, f"{i+1:02d}", x + .24, y + .2, .7, .28, 16, accent2, True)
        add_text(s, key, x + 1.05, y + .18, 2.3, .3, 15, fg, True)
        add_text(s, value, x + 1.05, y + .66, 2.75, .3, 10.5, muted)
    for offset, section in enumerate(sections[1:5], start=3):
        slide = prs.slides[offset]
        step = offset - 2
        add_box(slide, 0, 0, 4.85, 7.5, "#211813")
        add_text(slide, f"0{step}", .78, 1.05, 2.5, .9, 58, accent2, True)
        add_text(slide, "完整判断页，不跨句，不压缩。", .84, 5.15, 2.55, .62, 13, muted)
        add_text(slide, f"SCENE {step:02d}", 5.45, .88, 2.5, .3, 12, accent2, True)
        add_text(slide, strip_num(section.title), 5.45, 1.55, 6.3, 1.05, 29, fg, True)
        add_text(slide, lead(section.paragraphs[0], 84), 5.48, 3.28, 5.7, 1.05, 15, muted)
    s = prs.slides[7]
    add_box(s, 0, 0, 4.85, 7.5, "#211813")
    add_text(s, "卡", .92, 1.18, 2.2, 1.0, 58, accent2, True)
    add_text(s, "最小规则卡，不追求长，只追求下一次能用。", .9, 5.1, 2.8, .65, 13, muted)
    add_text(s, "MINIMUM SOP", 5.35, .88, 2.9, .3, 12, accent2, True)
    add_text(s, "四行写不清，就还不是规则。", 5.35, 1.58, 6.2, .9, 31, fg, True)
    add_text(s, "用户问题、具体改动、观察边界、复核触发。四行足够，关键是每行都能被追问。", 5.38, 3.35, 5.6, .9, 15, muted)
    s = prs.slides[8]
    add_text(s, "NEXT ACTION", .85, .95, 3.0, .3, 12, accent2, True)
    add_text(s, "页面改对一次，才不会只是一场短暂运气。", .85, 1.72, 9.5, 1.3, 38, fg, True)
    add_text(s, "下一次改版前，先问四个问题，再决定要不要重写整页。", .9, 4.38, 6.8, .85, 16, muted)
    add_text(s, "PAISHU", 9.4, 5.05, 2.3, .55, 27, accent2, True, PP_ALIGN.CENTER)
    out = OUT / f"电商运营第11篇_{theme['slug']}_PPTX可编辑语义版_v2.pptx"
    prs.save(out)
    return out


def build_pptx(theme: dict, title: str, intro: str, sections: list[ArticleSection]) -> Path:
    if theme["mode"] == "brand":
        return build_brand_pptx(theme, title, intro, sections)
    prs = Presentation()
    prs.slide_width = PptInches(13.333)
    prs.slide_height = PptInches(7.5)
    blank = prs.slide_layouts[6]
    bg = theme["paper"]
    fg = theme["ink"]
    accent = theme["accent"]
    accent2 = theme["accent2"]
    panel = theme["panel"]
    muted = theme["muted"]
    for idx in range(9):
        slide = prs.slides.add_slide(blank)
        add_box(slide, 0, 0, 13.333, 7.5, bg)
        add_box(slide, 0, 0, .22, 7.5, accent)
        add_box(slide, 11.05, .55, 1.65, 1.65, accent2, 78)
        add_footer(slide, theme, idx + 1)
    s = prs.slides[0]
    add_text(s, theme["name"] + " · v2", .65, .58, 4, .3, 13, accent2, True)
    add_text(s, title, .65, 1.2, 7.7, 1.55, 34, fg, True)
    add_text(s, intro, .68, 3.15, 6.4, 1.2, 16.5, muted)
    add_text(s, "04", 9.3, 3.0, 2.8, 1.6, 82, accent2, True, PP_ALIGN.RIGHT)
    s = prs.slides[1]
    add_text(s, "CORE JUDGMENT", .65, .72, 3.2, .25, 11, accent2, True)
    add_text(s, "一次改对，不等于形成规则", .65, 1.35, 7.4, .95, 28, fg, True)
    add_text(s, "规则必须能被下一次调用：它解决什么、改了什么、看到了什么、什么时候必须重看。", .68, 3.0, 7.2, .9, 17, muted)
    add_box(s, 8.7, 1.28, 3.2, 3.8, panel, 0, theme["line"])
    add_text(s, "一句有效没有来历，就不能指导下一次工作。", 9.05, 2.05, 2.5, 1.5, 21, theme["inverse"] if theme["mode"] == "ops" else theme["dark"], True, PP_ALIGN.CENTER)
    s = prs.slides[2]
    add_text(s, "RULE SYSTEM", .65, .72, 3.2, .25, 11, accent2, True)
    add_text(s, "四件事，不跨页，不拆句", .65, 1.22, 6.8, .65, 28, fg, True)
    for i, (key, value) in enumerate(RULES):
        x = .68 + i * 3.05
        add_box(s, x, 2.28, 2.7, 2.55, panel, 0, theme["line"])
        add_text(s, f"{i+1:02d}", x + .22, 2.55, .8, .35, 23, accent, True)
        add_text(s, key, x + .22, 3.12, 1.9, .35, 16, theme["inverse"] if theme["mode"] == "ops" else theme["dark"], True)
        add_text(s, value, x + .22, 3.72, 2.18, .6, 12.5, theme["inverse"] if theme["mode"] == "ops" else theme["dark"])
    chosen = sections[1:5]
    for offset, section in enumerate(chosen, start=3):
        slide = prs.slides[offset]
        step = offset - 2
        add_text(slide, f"STEP {step:02d}", .65, .72, 2.1, .25, 11, accent2, True)
        add_text(slide, strip_num(section.title), .65, 1.25, 7.6, .95, 27, fg, True)
        add_text(slide, lead(section.paragraphs[0], 76), .68, 2.72, 6.95, 1.15, 15.5, muted)
        add_text(slide, f"0{step}", 9.15, 2.35, 2.8, 1.1, 64, accent2, True, PP_ALIGN.CENTER)
        add_box(slide, 8.42, 4.22, 3.75, .12, accent)
        add_text(slide, "完整判断页", 8.65, 4.52, 2.8, .35, 16, fg, True)
        add_text(slide, "本页只承载一个判断；解释文字不跨页、不压缩到不可读。", 8.65, 5.02, 3.0, .55, 12.5, muted)
    s = prs.slides[7]
    add_text(s, "MINIMUM SOP", .65, .72, 2.6, .25, 11, accent2, True)
    add_text(s, "把规则做成下一次能调用的四行卡片", .65, 1.25, 7.7, .8, 27, fg, True)
    rows = ["用户问题或原话类型", "已完成的具体改动", "观察到什么、不能说明什么", "适用条件和复核触发点"]
    for i, row in enumerate(rows):
        y = 2.45 + i * .78
        add_box(s, .72, y, 9.8, .52, panel, 0, theme["line"])
        add_text(s, f"{i+1}", .92, y + .11, .35, .2, 12.5, accent, True)
        add_text(s, row, 1.45, y + .09, 5.4, .25, 13.5, theme["inverse"] if theme["mode"] == "ops" else theme["dark"], True)
    s = prs.slides[8]
    add_text(s, "NEXT ACTION", .65, .72, 2.6, .25, 11, accent2, True)
    add_text(s, "下次改版前，先问四个问题", .65, 1.32, 7.2, .8, 29, fg, True)
    add_text(s, "解决什么卡点？具体改了什么？实际看到了什么？什么变化出现后必须重新验证？", .68, 2.78, 7.2, .95, 17, muted)
    add_text(s, "PAISHU", 8.8, 4.28, 2.8, .8, 38, accent2, True, PP_ALIGN.CENTER)
    out = OUT / f"电商运营第11篇_{theme['slug']}_PPTX可编辑语义版_v2.pptx"
    prs.save(out)
    return out


def write_skill_contract(paths: list[dict]) -> Path:
    content = """# 内容文件主题适配器 Skill 绑定草案 v2

本文件不是已安装 Skill，不写入 Portable / Live runtime。它是进入正式 Skill 演进前的冻结评估材料。

## 为什么要绑定 skill

上一版问题不在单个 HTML，而在生成链路没有把主题、载体、QA 三件事绑定成可执行协议。主题适配器必须输出结构合同，而不只是 CSS 颜色变量。

## 建议绑定链

1. `paishu-content-file-design`：唯一文件输出标准，决定 A1-A24 主题、三层页面模型、字体和载体 QA。
2. `html-design-artisan` + `design-html`：生成语义 HTML 母版，要求反模板化、系统先行、真实文本重排。
3. `pdf` / Chrome headless route：从 HTML 母版打印 PDF，不走 ReportLab。
4. `documents`：将 HTML 语义块映射为 DOCX 原生标题、段落、表格和分页保护。
5. `ppt-master` → `paishu-ppt-skill` → `html-to-editable-pptx`：PPTX 不直接从长文 HTML 硬转，而是先生成独立 deck HTML 源，再转为可编辑 PPTX。

## 质量门槛

- HTML：结构归一化必须按主题分组；不得 24 个主题只有 1 个结构组。
- PDF：必须从 HTML 源导出，抽查页面不白边、不空页、标题和首段不断。
- DOCX：必须可抽取正文，标题 `keepNext`，正文 `widowControl`，表格 `cantSplit`。
- PPTX：每页一个完整判断；标题、正文、形状为可编辑层；不得以截图替代整页正文。

## v2 样张

"""
    for item in paths:
        content += f"- {item['theme']}：HTML / PDF / DOCX / PPTX / Deck HTML 源均在同目录生成。\n"
    path = OUT / "内容文件主题适配器_Skill绑定草案_v2.md"
    path.write_text(content, encoding="utf-8")
    return path


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    badge, title, intro, sections = load_article()
    outputs: list[dict] = []
    for theme in THEMES.values():
        article_html = build_article_html(theme, badge, title, intro, sections)
        deck_html = build_deck_html(theme, title, intro, sections)
        docx = build_docx(theme, badge, title, intro, sections)
        pptx = build_pptx(theme, title, intro, sections)
        outputs.append(
            {
                "theme": theme["name"],
                "skin": theme["skin"],
                "article_html": str(article_html),
                "deck_html": str(deck_html),
                "docx": str(docx),
                "pptx": str(pptx),
            }
        )
    contract = write_skill_contract(outputs)
    manifest = {
        "source": str(SOURCE_HTML),
        "source_sections": len(sections),
        "skill_binding": str(contract),
        "outputs": outputs,
        "quality_targets": {"html": 80, "pdf": 75, "pptx": 70},
        "notes": [
            "v2 keeps long-form article HTML and deck HTML as separate sources.",
            "PPTX is generated as native editable shapes/text rather than screenshots.",
            "Formal runtime skill promotion is intentionally not performed in this draft.",
        ],
    }
    (OUT / "theme-adapter-v2-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"out": str(OUT), "count": len(outputs), "contract": str(contract)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
