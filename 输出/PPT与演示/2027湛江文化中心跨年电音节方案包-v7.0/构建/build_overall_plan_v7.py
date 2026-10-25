from __future__ import annotations

import html
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent.parent
CONTENT_PATH = ROOT / "内容源" / "master-content.json"
CONTENT = json.loads(CONTENT_PATH.read_text("utf-8"))
HTML_NAME = "潮耀港城·光启新年_2027湛江文化中心跨年电音节整体策划方案_视觉设计源_v7.0.html"
DOCX_NAME = "潮耀港城·光启新年_2027湛江文化中心跨年电音节整体策划方案_v7.0.docx"
HTML_PATH = ROOT / HTML_NAME
DOCX_PATH = ROOT / DOCX_NAME
HERO = ROOT / "共享视觉资产" / "04-湛江文化中心-潮流光效.png"
VENUE_REAL = ROOT / "共享视觉资产" / "04-湛江文化中心-真实原图.png"


PAGES = [
    {"section": "00", "kicker": "EXECUTIVE BRIEF", "title": "项目执行摘要", "refs": ["A02", "A05", "A07"]},
    {"section": "01", "kicker": "BRAND SYSTEM", "title": "品牌与年度叙事架构", "refs": ["A01", "A06", "B09"], "flow_after_previous": True},
    {"section": "02", "kicker": "REGIONAL REALITY", "title": "粤西基本盘与消费判断", "refs": ["A03", "A04", "A10"]},
    {"section": "03", "kicker": "CULTURAL MOTHER SOURCE", "title": "海丝文化母题：从出发到归港", "refs": ["A11"], "flow_after_previous": True},
    {"section": "04", "kicker": "MIDNIGHT RITUAL", "title": "零点前180秒：让城市共同完成一次启航", "refs": ["A12", "B10"]},
    {"section": "05", "kicker": "FLAGSHIP EXPERIENCE", "title": "跨年旗舰内容系统", "refs": ["A13"]},
    {"section": "06", "kicker": "THREE-CITY NETWORK", "title": "一座主场，三城客源与互宣机制", "refs": ["A10", "B05", "C06"]},
    {"section": "07", "kicker": "YEAR-ROUND PLATFORM", "title": "一夜首秀，365天共创", "refs": ["A14", "A15"], "flow_after_previous": True},
    {"section": "07A", "kicker": "WEEKLY IP PARADE", "title": "日常活态经营与按周IP游园巡游", "refs": ["A16", "A16X", "A17"], "flow_after_previous": True},
    {"section": "08", "kicker": "COMMON-INTEREST MODEL", "title": "把跨年变成多方协作的第一件事", "refs": ["A07", "A18", "C04"]},
    {"section": "09", "kicker": "GOVERNANCE", "title": "一个理事会、一个PMO、四本账", "refs": ["A19", "A20"], "flow_after_previous": True},
    {"section": "10", "kicker": "SHAREHOLDER MODEL", "title": "股东不先出钱，也不能只挂名", "refs": ["A08", "A09"], "flow_after_previous": True},
    {"section": "11", "kicker": "CAPITAL DISCIPLINE", "title": "收入多元，但现金与权利边界更清楚", "refs": ["A17", "C17"], "flow_after_previous": True},
    {"section": "12", "kicker": "VENUE VALUE", "title": "文化中心的长期价值：人流、地标与全年运营", "refs": ["B02", "B05", "B06"], "venue": True, "flow_after_previous": True},
    {"section": "13", "kicker": "VENUE PARTNERSHIP", "title": "场地方不是房东，而是拟议共同发起者", "refs": ["B03", "B07", "B08"], "flow_after_previous": True},
    {"section": "14", "kicker": "VENUE OPERATIONS", "title": "先把空间、资产与散场做对", "refs": ["B11", "B12", "B13"], "flow_after_previous": True},
    {"section": "15", "kicker": "VENUE 365", "title": "让年度篇章沉淀为场馆内容资产", "refs": ["B14", "B15", "B16", "B16X"], "flow_after_previous": True},
    {"section": "16", "kicker": "STRATEGIC PARTNER VALUE", "title": "企业购买的不是广告位，而是持续发生的合作场景", "refs": ["C02", "C03", "C05"], "flow_after_previous": True},
    {"section": "17", "kicker": "PARTNER PRODUCT", "title": "伙伴筛选、合作阶梯与共同议题", "refs": ["C07", "C08", "C09"], "flow_after_previous": True},
    {"section": "18", "kicker": "SCENARIO LAB", "title": "港城未来场景实验室", "refs": ["C10", "C11"], "flow_after_previous": True},
    {"section": "19", "kicker": "LOCAL MEMORY", "title": "地域玩法先服务粤西情感，再设计品牌进入", "refs": ["C12", "C13"]},
    {"section": "20", "kicker": "PARTICIPATION & ASSETS", "title": "把客户和员工变成参与者，把内容变成可用资产", "refs": ["C14", "C14X", "C15"], "flow_after_previous": True},
    {"section": "21", "kicker": "PROJECT PIPELINE", "title": "从年度事件进入区域项目发现与退出机制", "refs": ["C16", "C19", "C20"], "flow_after_previous": True},
    {"section": "22", "kicker": "DRONE SUBPROJECT", "title": "500架无人机子项目：文化优先、专账透明、可替代交付", "refs": ["C18", "A12"]},
    {"section": "23", "kicker": "POLICY TASK MAP", "title": "政策不是口号，而是可办理的任务包", "refs": ["A15", "C05"], "flow_after_previous": True},
    {"section": "24", "kicker": "REGIONAL COMMUNICATION", "title": "粤西动员与线上双语表达", "refs": ["A13", "B15", "C06"], "flow_after_previous": True},
    {"section": "25", "kicker": "SAFETY & PERMITS", "title": "安全、许可与天气回退先于舞美", "refs": ["B11", "B13", "A20"]},
    {"section": "26", "kicker": "30/60-DAY ROADMAP", "title": "未来30至60天只购买证据，不购买规模", "refs": ["A21", "B20", "C21"]},
    {"section": "27", "kicker": "NEXT DECISIONS", "title": "三类受众的下一步决议", "refs": ["A22", "B19", "C22"], "flow_after_previous": True},
]


SLIDES = {
    slide["id"]: slide
    for deck in CONTENT["decks"].values()
    for slide in deck["slides"]
}


COLORS = {
    "navy": "071726",
    "deep": "0B2540",
    "cyan": "1DD3F8",
    "blue": "1B76FF",
    "gold": "D9B56D",
    "orange": "FF725E",
    "ink": "142235",
    "muted": "53677E",
    "mist": "EAF3F8",
    "paper": "F7FBFD",
    "white": "FFFFFF",
    "line": "BED0DA",
}


def source_label(source_id: str) -> str:
    source = CONTENT["sources"].get(source_id, {})
    return source.get("label") or source_id


def escape(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def slide_sources(slide: dict) -> str:
    ids = slide.get("source_ids") or []
    return " · ".join(ids) if ids else "策划推演"


def render_html_table(table: dict) -> str:
    headers = table.get("headers") or []
    rows = table.get("rows") or []
    if not headers and not rows:
        return ""
    head = "".join(f"<th>{escape(cell)}</th>" for cell in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def render_html_metrics(metrics: list) -> str:
    if not metrics:
        return ""
    return '<div class="metrics">' + "".join(
        f'<div class="metric"><strong>{escape(row[0])}</strong><span>{escape(row[1] if len(row) > 1 else "")}</span></div>'
        for row in metrics
    ) + "</div>"


def render_html_slide(slide: dict, compact: bool = False) -> str:
    bullets = slide.get("bullets") or []
    bullet_html = ""
    if bullets:
        bullet_html = "<ul>" + "".join(f"<li>{escape(item)}</li>" for item in bullets) + "</ul>"
    return f"""
      <section class="argument {'compact' if compact else ''}" data-slide-id="{escape(slide['id'])}">
        <div class="argument-index">{escape(slide['id'])}</div>
        <div class="argument-body">
          <h3 data-editable>{escape(slide.get('title'))}</h3>
          <p class="claim" data-editable>{escape(slide.get('claim'))}</p>
          {render_html_metrics(slide.get('metrics') or [])}
          {render_html_table(slide.get('table') or {})}
          {bullet_html}
          <p class="sources">来源/口径：{escape(slide_sources(slide))}</p>
        </div>
      </section>
    """


def build_html() -> None:
    meta = CONTENT["meta"]
    nav_items = "".join(
        f'<button data-go="{index + 2}"><span>{page["section"]}</span>{escape(page["title"])}</button>'
        for index, page in enumerate(PAGES)
    )
    page_html = []
    for index, page in enumerate(PAGES, start=3):
        slides = [SLIDES[ref] for ref in page["refs"]]
        classes = "page plan-page"
        venue_media = ""
        if page.get("venue"):
            venue_media = f'<figure class="venue-proof"><img src="共享视觉资产/{escape(VENUE_REAL.name)}" alt="用户确认的湛江文化中心真实照片"><figcaption>场馆事实图｜用户确认的湛江文化中心真实照片</figcaption></figure>'
        cards = "".join(render_html_slide(slide, compact=len(slides) >= 3) for slide in slides)
        page_html.append(f"""
        <article class="{classes}" id="page-{index}">
          <header class="page-head">
            <div><span>{escape(page['section'])}</span><b>{escape(page['kicker'])}</b></div>
            <em>{index:02d}</em>
          </header>
          <div class="chapter-title">
            <p>{escape(meta['annual_cultural_chapter'])}</p>
            <h2 data-editable>{escape(page['title'])}</h2>
          </div>
          {venue_media}
          <div class="argument-grid count-{len(slides)}">{cards}</div>
          <footer><span>{escape(meta['event_title'])}</span><span>深化策划稿 · v7.0</span></footer>
        </article>
        """)

    assumptions = "".join(f"<li><span>A{idx:02d}</span><p data-editable>{escape(item)}</p></li>" for idx, item in enumerate(CONTENT["assumptions"], start=1))
    source_items = []
    for sid, source in CONTENT["sources"].items():
        url = source.get("url") or ""
        link = f'<a href="{escape(url)}">{escape(source.get("publisher") or "用户材料")}</a>' if url else f'<span>{escape(source.get("publisher") or "用户材料")}</span>'
        source_items.append(f'<li><b>{escape(sid)}</b><div><strong>{escape(source.get("label") or sid)}</strong><p>{escape(source.get("use") or "")}</p>{link}</div></li>')
    source_chunks = [source_items[i:i + 9] for i in range(0, len(source_items), 9)]
    source_pages = []
    start_page = 3 + len(PAGES) + 1
    for offset, chunk in enumerate(source_chunks):
        source_pages.append(f"""
        <article class="page source-page" id="page-{start_page + offset}">
          <header class="page-head"><div><span>APP</span><b>SOURCE INDEX</b></div><em>{start_page + offset:02d}</em></header>
          <div class="chapter-title"><p>FACT & POLICY NAVIGATION</p><h2>来源索引 {offset + 1}/{len(source_chunks)}</h2></div>
          <ol class="source-list">{''.join(chunk)}</ol>
          <footer><span>所有实时事项须在报批、签约与发布前再次核验</span><span>v7.0</span></footer>
        </article>
        """)

    css = """
    :root{--navy:#071726;--deep:#0b2540;--cyan:#1dd3f8;--blue:#1b76ff;--gold:#d9b56d;--orange:#ff725e;--ink:#142235;--muted:#53677e;--mist:#eaf3f8;--paper:#f7fbfd;--line:#bed0da;}
    *{box-sizing:border-box}html{background:#03111e;color:var(--ink);font-family:"Alibaba PuHuiTi 3.0",-apple-system,BlinkMacSystemFont,"Source Han Sans CN","Microsoft YaHei",sans-serif;scroll-behavior:smooth}body{margin:0;padding:70px 0 120px;background:radial-gradient(circle at 12% 8%,#0e4168 0,transparent 28%),linear-gradient(135deg,#020b13,#061a2b 58%,#08121e)}
    .toolbar{position:fixed;z-index:20;left:24px;right:24px;top:14px;height:44px;display:flex;align-items:center;gap:9px;padding:7px 10px;border:1px solid rgba(255,255,255,.14);border-radius:14px;background:rgba(4,15,25,.82);backdrop-filter:blur(18px);color:#fff}.toolbar strong{font-size:12px;letter-spacing:.16em;margin-right:auto}.toolbar button{border:1px solid rgba(255,255,255,.2);color:#fff;background:rgba(255,255,255,.07);border-radius:9px;padding:7px 11px;cursor:pointer}.toolbar button:hover{border-color:var(--cyan);color:var(--cyan)}
    .side-index{position:fixed;z-index:15;left:16px;top:74px;bottom:24px;width:210px;overflow:auto;padding:10px;border-radius:16px;background:rgba(4,15,25,.82);border:1px solid rgba(255,255,255,.1);backdrop-filter:blur(16px)}.side-index button{display:flex;width:100%;gap:8px;align-items:flex-start;text-align:left;border:0;border-bottom:1px solid rgba(255,255,255,.07);background:none;color:#9fb7c9;padding:8px 4px;font-size:10px;line-height:1.3;cursor:pointer}.side-index button span{color:var(--cyan);font-weight:800}.side-index button:hover{color:#fff}
    .deck{margin-left:244px}.page{position:relative;width:816px;height:1056px;margin:0 auto 38px;overflow:hidden;background:var(--paper);box-shadow:0 30px 80px rgba(0,0,0,.38);border-radius:4px}.page::before{content:"";position:absolute;left:0;top:0;width:8px;height:100%;background:linear-gradient(var(--cyan),var(--blue) 56%,var(--gold))}
    .cover{color:#fff;background:#061726}.cover .hero{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.cover::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(1,9,17,.95) 0%,rgba(3,18,31,.83) 48%,rgba(3,15,25,.24) 76%),linear-gradient(0deg,rgba(2,11,19,.88),transparent 48%)}.cover-content{position:relative;z-index:2;padding:78px 72px;display:flex;flex-direction:column;height:100%}.cover-top{display:flex;justify-content:space-between;color:#b8d5e7;font-size:11px;letter-spacing:.18em}.cover .eyebrow{margin-top:165px;color:var(--cyan);font-weight:800;letter-spacing:.2em;font-size:12px}.cover h1{font-size:44px;line-height:1.05;letter-spacing:-.04em;margin:16px 0 18px;max-width:620px}.cover h1 span{display:block;color:var(--gold);font-size:25px;margin-top:12px;letter-spacing:.02em}.cover .subproject{max-width:520px;padding-left:18px;border-left:3px solid var(--orange);color:#d5e8f3;line-height:1.65;font-size:14px}.cover .phrase{margin-top:auto;font-size:18px;font-weight:700;max-width:500px}.cover .scope{margin-top:14px;display:inline-flex;gap:10px;font-size:11px;color:#b9d1e0}.cover .scope b{color:var(--cyan)}
    .contents{padding:70px 68px;background:linear-gradient(145deg,#f7fbfd 0%,#e8f4f8 100%)}.contents h2{font-size:35px;margin:5px 0 4px}.contents .lede{margin:0 0 24px;color:var(--muted)}.contents-grid{display:grid;grid-template-columns:1fr 1fr;gap:6px 28px}.contents-grid div{display:flex;gap:10px;border-top:1px solid var(--line);padding:7px 0;font-size:10px}.contents-grid span{color:var(--blue);font-weight:900}.contents .brand-tree{margin-top:28px;background:var(--navy);color:#fff;padding:22px 24px;border-radius:2px}.brand-tree small{color:var(--cyan);letter-spacing:.18em}.brand-tree p{margin:11px 0 0;font-size:14px;line-height:1.7}.brand-tree b{color:var(--gold)}
    .plan-page{padding:42px 56px 58px}.page-head{display:flex;justify-content:space-between;align-items:center;color:var(--muted);font-size:10px;letter-spacing:.16em;border-bottom:1px solid var(--line);padding-bottom:10px}.page-head div{display:flex;gap:12px}.page-head span{color:var(--blue);font-weight:900}.page-head b{font-weight:700}.page-head em{font-style:normal;color:var(--gold);font-size:14px;font-weight:800}.chapter-title{margin:25px 0 20px}.chapter-title p{margin:0;color:var(--blue);font-size:9px;font-weight:800;letter-spacing:.2em}.chapter-title h2{font-size:29px;line-height:1.15;letter-spacing:-.03em;margin:8px 0 0;max-width:680px}.argument-grid{display:grid;gap:14px}.argument-grid.count-2{grid-template-columns:1fr 1fr}.argument-grid.count-3{grid-template-columns:1fr 1fr}.argument-grid.count-3 .argument:first-child{grid-column:1/-1}.argument{display:flex;position:relative;background:#fff;border:1px solid #d8e4ea;min-height:142px;padding:19px 19px 17px 58px;box-shadow:0 8px 26px rgba(14,43,64,.07)}.argument-index{position:absolute;left:17px;top:19px;color:var(--cyan);background:var(--navy);width:28px;height:28px;border-radius:50%;display:grid;place-items:center;font-size:8px;font-weight:900}.argument h3{font-size:16px;line-height:1.25;margin:0 0 7px}.argument .claim{font-size:11px;line-height:1.55;color:var(--deep);font-weight:650;margin:0 0 8px}.argument ul{margin:8px 0 0;padding-left:16px;color:var(--muted);font-size:9px;line-height:1.48}.argument li{margin:4px 0}.argument.compact{padding:15px 15px 13px 52px}.argument.compact h3{font-size:14px}.argument.compact .claim{font-size:10px}.argument.compact ul{font-size:8.6px}.sources{font-size:7.5px!important;color:#7c8f9e!important;margin-top:10px!important}.metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:7px;margin-top:9px}.metric{background:var(--mist);padding:9px}.metric strong{display:block;color:var(--blue);font-size:15px}.metric span{display:block;color:var(--muted);font-size:8px;margin-top:3px}.table-wrap{overflow:hidden;margin-top:10px;border:1px solid var(--line)}table{border-collapse:collapse;width:100%;font-size:8px;line-height:1.3}th{background:var(--deep);color:#fff;text-align:left;padding:7px}td{padding:6px 7px;border-top:1px solid #dbe6eb;vertical-align:top}.venue-proof{margin:0 0 15px;height:150px;position:relative;overflow:hidden;background:#071726}.venue-proof img{width:100%;height:100%;object-fit:cover}.venue-proof figcaption{position:absolute;right:8px;bottom:7px;background:rgba(3,12,21,.72);color:#d8edf6;padding:4px 7px;font-size:7px}.plan-page footer,.source-page footer{position:absolute;left:56px;right:56px;bottom:24px;display:flex;justify-content:space-between;border-top:1px solid var(--line);padding-top:8px;color:#738796;font-size:7.5px}
    .assumptions{padding:48px 56px 54px}.assumption-list{list-style:none;margin:15px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:8px 14px}.assumption-list li{display:flex;gap:9px;border-top:1px solid var(--line);padding:9px 0}.assumption-list span{flex:0 0 30px;color:var(--orange);font-size:9px;font-weight:900}.assumption-list p{font-size:8.4px;line-height:1.45;margin:0;color:var(--muted)}
    .source-page{padding:42px 56px 54px}.source-list{list-style:none;padding:0;margin:0}.source-list li{display:grid;grid-template-columns:34px 1fr;gap:10px;padding:11px 0;border-top:1px solid var(--line)}.source-list li>b{color:var(--cyan);background:var(--navy);height:26px;display:grid;place-items:center;font-size:8px}.source-list strong{font-size:10px}.source-list p{margin:3px 0;color:var(--muted);font-size:8px;line-height:1.4}.source-list a,.source-list span{color:var(--blue);font-size:7.5px;text-decoration:none}
    .closing{color:#fff;background:linear-gradient(135deg,#051421,#0b3552)}.closing::after{content:"";position:absolute;width:700px;height:700px;border:1px solid rgba(29,211,248,.22);border-radius:50%;right:-300px;top:120px;box-shadow:0 0 90px rgba(29,211,248,.18)}.closing-content{position:relative;z-index:2;padding:90px 74px;height:100%;display:flex;flex-direction:column}.closing small{color:var(--cyan);letter-spacing:.18em}.closing h2{font-size:42px;line-height:1.1;max-width:600px;margin:190px 0 18px}.closing p{font-size:17px;color:#cbe1ed;max-width:560px;line-height:1.6}.closing .decision{margin-top:auto;border-top:1px solid rgba(255,255,255,.25);padding-top:18px;color:var(--gold);font-size:12px}
    [contenteditable="true"]{outline:1px dashed var(--cyan);outline-offset:3px}.editing [data-editable]{cursor:text}.editing [data-editable]:hover{background:rgba(29,211,248,.08)}
    @media(max-width:1120px){.side-index{display:none}.deck{margin-left:0}.page{transform-origin:top center}}@media print{html,body{background:#fff;padding:0}.toolbar,.side-index{display:none!important}.deck{margin:0}.page{margin:0;box-shadow:none;border-radius:0;page-break-after:always}@page{size:8.5in 11in;margin:0}}
    """
    cover = f"""
    <article class="page cover" id="page-1">
      <img class="hero" src="共享视觉资产/{escape(HERO.name)}" alt="湛江文化中心潮流光效视觉">
      <div class="cover-content">
        <div class="cover-top"><span>整体策划方案 · 内部深化稿</span><span>V7.0 / 2026.08</span></div>
        <p class="eyebrow">WESTERN GUANGDONG NEW YEAR FLAGSHIP</p>
        <h1 data-editable>{escape(meta['event_title'])}<span>{escape(meta['annual_cultural_chapter'])}</span></h1>
        <p class="subproject" data-editable>含子项目：{escape(meta['subproject_title'])}</p>
        <p class="phrase" data-editable>{escape(meta['ritual_phrase'])}</p>
        <div class="scope"><b>经营半径</b><span>湛江 · 茂名 · 阳江</span><b>年度支点</b><span>跨年首秀 + 全年共创</span></div>
      </div>
    </article>
    """
    contents_items = "".join(f"<div><span>{page['section']}</span><b>{escape(page['title'])}</b></div>" for page in PAGES)
    contents = f"""
    <article class="page contents" id="page-2">
      <p class="eyebrow">MASTER PLAN INDEX</p><h2>整体策划目录</h2>
      <p class="lede">本稿统一A/B/C三套受众方案的母逻辑；落地人数、场地、预算、票价、节目与合作权益仍待证据确认。</p>
      <div class="contents-grid">{contents_items}</div>
      <div class="brand-tree"><small>BRAND ARCHITECTURE</small><p><b>潮耀港城</b> 母IP → <b>光启新年</b> 年度旗舰 → <b>海丝新航线·今夜归港</b> 2027文化篇章 → <b>光影港城·逐梦新年</b> 无人机子项目</p></div>
    </article>
    """
    assumptions_page_no = 3 + len(PAGES)
    assumptions_page = f"""
    <article class="page assumptions" id="page-{assumptions_page_no}">
      <header class="page-head"><div><span>APP</span><b>ASSUMPTIONS & BOUNDARIES</b></div><em>{assumptions_page_no:02d}</em></header>
      <div class="chapter-title"><p>PLANNING BOUNDARY</p><h2>关键假设与不承诺清单</h2></div>
      <ol class="assumption-list">{assumptions}</ol>
      <footer><span>{escape(meta['planning_note'])}</span><span>v7.0</span></footer>
    </article>
    """
    closing_no = start_page + len(source_chunks)
    closing = f"""
    <article class="page closing" id="page-{closing_no}"><div class="closing-content"><small>NEXT: EVIDENCE BEFORE SCALE</small><h2>先把第一件事做成，再决定规模。</h2><p>建议启动30天联合验证：完成场勘、许可路径、文化权利、粤西需求、技术报价、资金条件与多方合作条款，再提交执行版预算与Go / No-Go决议。</p><div class="decision">本稿是合作与决策深化稿，不是政府批复、投资承诺、场地合同或收益保证。</div></div></article>
    """
    document = f"""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{escape(meta['event_title'])}｜整体策划方案 v7.0</title><style>{css}</style></head><body>
    <div class="toolbar" data-editor-chrome><strong>PAISHU VISUAL SOURCE · OVERALL PLAN v7.0</strong><button id="edit">开启文字编辑</button><button onclick="window.print()">打印 / 导出PDF</button><button onclick="document.getElementById('page-1').scrollIntoView()">回到封面</button></div>
    <nav class="side-index" data-editor-chrome>{nav_items}</nav><main class="deck">{cover}{contents}{''.join(page_html)}{assumptions_page}{''.join(source_pages)}{closing}</main>
    <script>const edit=document.getElementById('edit');let editing=false;edit.addEventListener('click',()=>{{editing=!editing;document.body.classList.toggle('editing',editing);document.querySelectorAll('[data-editable]').forEach(el=>el.contentEditable=editing?'true':'false');edit.textContent=editing?'关闭文字编辑':'开启文字编辑';}});document.querySelectorAll('[data-go]').forEach(btn=>btn.addEventListener('click',()=>document.getElementById('page-'+btn.dataset.go)?.scrollIntoView({{behavior:'smooth'}})));</script></body></html>"""
    HTML_PATH.write_text(document, "utf-8")


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=110, bottom=80, end=110) -> None:
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for margin, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{margin}"))
        if node is None:
            node = OxmlElement(f"w:{margin}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_east_asia_font(run, font_name: str = "Source Han Sans CN") -> None:
    run.font.name = font_name
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), font_name)


def add_field(paragraph, code: str) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = code
    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")
    run._r.extend([fld_char_begin, instr_text, fld_char_end])


def add_hyperlink(paragraph, text: str, url: str) -> None:
    part = paragraph.part
    rel_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), COLORS["blue"])
    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.extend([color, underline])
    run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    run.append(text_node)
    hyperlink.append(run)
    paragraph._p.append(hyperlink)


def style_document(doc: Document) -> None:
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Source Han Sans CN"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Source Han Sans CN")
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(COLORS["ink"])
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.22
    for style_name, size, color, before, after in (
        ("Title", 30, COLORS["navy"], 0, 10),
        ("Subtitle", 14, COLORS["blue"], 0, 12),
        ("Heading 1", 21, COLORS["navy"], 4, 12),
        ("Heading 2", 13, COLORS["blue"], 10, 4),
        ("Heading 3", 11, COLORS["deep"], 8, 3),
    ):
        style = styles[style_name]
        style.font.name = "Source Han Sans CN"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Source Han Sans CN")
        style.font.size = Pt(size)
        style.font.bold = style_name != "Subtitle"
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True
    styles["List Bullet"].font.name = "Source Han Sans CN"
    styles["List Bullet"]._element.rPr.rFonts.set(qn("w:eastAsia"), "Source Han Sans CN")
    styles["List Bullet"].font.size = Pt(9.6)


def configure_section(section, first: bool = False) -> None:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(0.68)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.74)
    section.right_margin = Inches(0.74)
    section.header_distance = Inches(0.3)
    section.footer_distance = Inches(0.28)
    section.different_first_page_header_footer = first


def add_header_footer(section) -> None:
    section.header.is_linked_to_previous = False
    section.footer.is_linked_to_previous = False
    header = section.header
    table = header.add_table(rows=1, cols=2, width=Inches(7.02))
    table.autofit = False
    table.columns[0].width = Inches(5.4)
    table.columns[1].width = Inches(1.62)
    left = table.cell(0, 0)
    right = table.cell(0, 1)
    left.text = "潮耀港城·光启新年｜整体策划方案"
    right.text = "V7.0 · 深化稿"
    for cell in (left, right):
        set_cell_shading(cell, COLORS["navy"])
        set_cell_margins(cell, 60, 90, 60, 90)
        for run in cell.paragraphs[0].runs:
            set_east_asia_font(run)
            run.font.size = Pt(7.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor.from_string(COLORS["white"])
    right.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("粤西年度跨年主场 · 湛江 / 茂名 / 阳江   |   ")
    set_east_asia_font(run)
    run.font.size = Pt(7.5)
    run.font.color.rgb = RGBColor.from_string(COLORS["muted"])
    add_field(p, "PAGE")


def add_label(doc: Document, text: str, color: str = COLORS["cyan"]) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    table.columns[0].width = Inches(2.15)
    cell = table.cell(0, 0)
    set_cell_shading(cell, COLORS["navy"])
    set_cell_margins(cell, 65, 100, 65, 100)
    p = cell.paragraphs[0]
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_east_asia_font(run)
    run.font.size = Pt(7.2)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(color)


def add_callout(doc: Document, text: str, fill: str = COLORS["mist"], accent: str = COLORS["blue"], compact: bool = False) -> None:
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(0.08)
    table.columns[1].width = Inches(6.85)
    set_cell_shading(table.cell(0, 0), accent)
    set_cell_shading(table.cell(0, 1), fill)
    vertical = 55 if compact else 115
    set_cell_margins(table.cell(0, 1), vertical, 150, vertical, 150)
    p = table.cell(0, 1).paragraphs[0]
    run = p.add_run(text)
    set_east_asia_font(run)
    run.font.size = Pt(11)
    run.font.bold = True
    text_color = COLORS["white"] if fill in {COLORS["navy"], COLORS["deep"]} else COLORS["deep"]
    run.font.color.rgb = RGBColor.from_string(text_color)
    p.paragraph_format.space_after = Pt(0)


def add_native_table(doc: Document, data: dict, compact: bool = False) -> None:
    headers = data.get("headers") or []
    rows = data.get("rows") or []
    if not headers:
        return
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    usable = 6.95
    for idx, header in enumerate(headers):
        table.columns[idx].width = Inches(usable / len(headers))
        cell = table.cell(0, idx)
        set_cell_shading(cell, COLORS["deep"])
        set_cell_margins(cell, 45 if compact else 80, 100 if compact else 110, 45 if compact else 80, 100 if compact else 110)
        p = cell.paragraphs[0]
        run = p.add_run(str(header))
        set_east_asia_font(run)
        run.font.size = Pt(7.6 if compact else 8)
        run.font.bold = True
        run.font.color.rgb = RGBColor.from_string(COLORS["white"])
    set_repeat_table_header(table.rows[0])
    for row_index, row in enumerate(rows):
        cells = table.add_row().cells
        for col_index, value in enumerate(row):
            cell = cells[col_index]
            set_cell_shading(cell, COLORS["paper"] if row_index % 2 == 0 else COLORS["mist"])
            set_cell_margins(cell, 45 if compact else 80, 100 if compact else 110, 45 if compact else 80, 100 if compact else 110)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            run = p.add_run(str(value))
            set_east_asia_font(run)
            run.font.size = Pt(7.6 if compact else 8.2)
            run.font.color.rgb = RGBColor.from_string(COLORS["ink"])
        row_height = OxmlElement("w:trHeight")
        row_height.set(qn("w:val"), "275" if compact else "340")
        row_height.set(qn("w:hRule"), "atLeast")
        table.rows[-1]._tr.get_or_add_trPr().append(row_height)
    doc.add_paragraph().paragraph_format.space_after = Pt(1)


def add_metrics(doc: Document, metrics: list) -> None:
    if not metrics:
        return
    table = doc.add_table(rows=1, cols=len(metrics))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    width = 6.95 / len(metrics)
    for idx, metric in enumerate(metrics):
        table.columns[idx].width = Inches(width)
        cell = table.cell(0, idx)
        set_cell_shading(cell, COLORS["mist"])
        set_cell_margins(cell, 125, 120, 125, 120)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        strong = p.add_run(str(metric[0]))
        set_east_asia_font(strong)
        strong.font.size = Pt(17)
        strong.font.bold = True
        strong.font.color.rgb = RGBColor.from_string(COLORS["blue"])
        p.add_run("\n")
        note = p.add_run(str(metric[1] if len(metric) > 1 else ""))
        set_east_asia_font(note)
        note.font.size = Pt(7.8)
        note.font.color.rgb = RGBColor.from_string(COLORS["muted"])


def add_slide_content(doc: Document, slide: dict, compact: bool = False) -> None:
    heading = doc.add_heading(slide.get("title") or slide["id"], level=2)
    heading.paragraph_format.keep_with_next = True
    if compact:
        heading.paragraph_format.space_before = Pt(7)
        heading.paragraph_format.space_after = Pt(3)
    claim = slide.get("claim") or ""
    if claim:
        add_callout(doc, claim, compact=compact)
    add_metrics(doc, slide.get("metrics") or [])
    if slide.get("table"):
        add_native_table(doc, slide["table"], compact=compact)
    for bullet in slide.get("bullets") or []:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.23)
        p.paragraph_format.first_line_indent = Inches(-0.14)
        p.paragraph_format.space_after = Pt(1 if compact else 2)
        run = p.add_run(str(bullet))
        set_east_asia_font(run)
        run.font.size = Pt(8.6 if compact else 9.1)
    src_ids = slide.get("source_ids") or []
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2 if compact else 4)
    run = p.add_run(f"来源/口径：{' · '.join(src_ids) if src_ids else '策划推演'}")
    set_east_asia_font(run)
    run.font.size = Pt(7.2)
    run.font.color.rgb = RGBColor.from_string(COLORS["muted"])


def add_cover(doc: Document) -> None:
    meta = CONTENT["meta"]
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run("整体策划方案 · 内部深化稿   V7.0 / 2026.08")
    set_east_asia_font(run)
    run.font.size = Pt(8)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(COLORS["blue"])
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    run = p.add_run("WESTERN GUANGDONG NEW YEAR FLAGSHIP")
    set_east_asia_font(run)
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(COLORS["cyan"])
    title = doc.add_paragraph(style="Title")
    title.add_run(meta["event_title"])
    for run in title.runs:
        set_east_asia_font(run)
        run.font.size = Pt(27)
    subtitle = doc.add_paragraph(style="Subtitle")
    run = subtitle.add_run(meta["annual_cultural_chapter"])
    set_east_asia_font(run)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(COLORS["gold"])
    doc.add_picture(str(HERO), width=Inches(6.35))
    cap = doc.paragraphs[-1]
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(6)
    add_callout(doc, f"含子项目：{meta['subproject_title']}", fill=COLORS["navy"], accent=COLORS["orange"])
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    run = p.add_run(meta["ritual_phrase"])
    set_east_asia_font(run)
    run.font.size = Pt(14)
    run.font.bold = True
    run.font.color.rgb = RGBColor.from_string(COLORS["deep"])
    p = doc.add_paragraph()
    run = p.add_run("经营半径：湛江 · 茂名 · 阳江   |   年度支点：跨年首秀 + 全年共创")
    set_east_asia_font(run)
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string(COLORS["muted"])
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    run = p.add_run(meta["planning_note"])
    set_east_asia_font(run)
    run.font.size = Pt(7.7)
    run.font.color.rgb = RGBColor.from_string(COLORS["muted"])


def add_contents(doc: Document) -> None:
    add_label(doc, "MASTER PLAN INDEX")
    doc.add_heading("整体策划目录", level=1)
    p = doc.add_paragraph("本稿统一A/B/C三套方案的母逻辑，并为下一阶段执行版拆解提供边界。")
    p.runs[0].font.color.rgb = RGBColor.from_string(COLORS["muted"])
    table = doc.add_table(rows=14, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Inches(3.45)
    table.columns[1].width = Inches(3.45)
    for idx, page in enumerate(PAGES):
        row = idx % 14
        col = idx // 14
        cell = table.cell(row, col)
        set_cell_shading(cell, COLORS["paper"] if row % 2 == 0 else COLORS["mist"])
        set_cell_margins(cell, 80, 100, 80, 100)
        p = cell.paragraphs[0]
        n = p.add_run(f"{page['section']}  ")
        set_east_asia_font(n)
        n.font.size = Pt(8)
        n.font.bold = True
        n.font.color.rgb = RGBColor.from_string(COLORS["blue"])
        t = p.add_run(page["title"])
        set_east_asia_font(t)
        t.font.size = Pt(8.5)
        t.font.bold = True
    doc.add_paragraph()
    add_callout(doc, "潮耀港城（母IP） → 光启新年（年度旗舰） → 海丝新航线·今夜归港（2027文化篇章） → 光影港城·逐梦新年（无人机子项目）", fill=COLORS["navy"], accent=COLORS["gold"])


def add_source_appendix(doc: Document) -> None:
    add_label(doc, "APPENDIX · SOURCE INDEX")
    doc.add_heading("来源索引与使用边界", level=1)
    add_callout(doc, "公开资料只支持背景判断与任务匹配；不构成政府支持、资金可得、许可获批或项目效果保证。")
    for sid, source in CONTENT["sources"].items():
        p = doc.add_paragraph()
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.space_before = Pt(5)
        id_run = p.add_run(f"{sid}  ")
        set_east_asia_font(id_run)
        id_run.font.size = Pt(8)
        id_run.font.bold = True
        id_run.font.color.rgb = RGBColor.from_string(COLORS["cyan"])
        title_run = p.add_run(source.get("label") or sid)
        set_east_asia_font(title_run)
        title_run.font.size = Pt(9.4)
        title_run.font.bold = True
        note = doc.add_paragraph(source.get("use") or "")
        note.paragraph_format.left_indent = Inches(0.42)
        note.paragraph_format.space_after = Pt(2)
        for run in note.runs:
            set_east_asia_font(run)
            run.font.size = Pt(8.3)
            run.font.color.rgb = RGBColor.from_string(COLORS["muted"])
        if source.get("url"):
            link_p = doc.add_paragraph()
            link_p.paragraph_format.left_indent = Inches(0.42)
            link_p.paragraph_format.space_after = Pt(4)
            add_hyperlink(link_p, source.get("publisher") or "查看来源", source["url"])


def build_docx() -> None:
    doc = Document()
    doc.core_properties.title = CONTENT["meta"]["event_title"] + "｜整体策划方案"
    doc.core_properties.subject = "粤西年度跨年主场与全年共建平台深化策划"
    doc.core_properties.author = "项目筹备组"
    doc.core_properties.keywords = "湛江文化中心, 跨年电音节, 粤西, 海丝, 无人机, 多方共建"
    style_document(doc)
    configure_section(doc.sections[0], first=True)
    add_header_footer(doc.sections[0])
    add_cover(doc)
    doc.add_section(WD_SECTION.NEW_PAGE)
    configure_section(doc.sections[-1])
    add_header_footer(doc.sections[-1])
    add_contents(doc)
    for page_index, page in enumerate(PAGES):
        # The index table already occupies the remaining contents page. Let the
        # first chapter flow naturally to the next page so Word does not insert
        # a header/footer-only blank leaf; later chapters retain explicit starts.
        if page_index and not page.get("flow_after_previous"):
            doc.add_page_break()
        add_label(doc, f"{page['section']} · {page['kicker']}")
        doc.add_heading(page["title"], level=1)
        if page.get("venue"):
            doc.add_picture(str(VENUE_REAL), width=Inches(6.95))
            caption = doc.paragraphs[-1]
            caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = caption.add_run("用户确认的湛江文化中心真实照片｜场馆事实图")
            set_east_asia_font(run)
            run.font.size = Pt(7)
            run.font.color.rgb = RGBColor.from_string(COLORS["muted"])
        for ref in page["refs"]:
            add_slide_content(doc, SLIDES[ref], compact=page["section"] == "11")
    # Let the assumptions appendix use any remaining space after the final
    # decision chapter; this avoids a two-line continuation orphan page.
    add_label(doc, "APPENDIX · ASSUMPTIONS")
    doc.add_heading("关键假设与不承诺清单", level=1)
    for idx, item in enumerate(CONTENT["assumptions"], start=1):
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        lead = p.add_run(f"A{idx:02d}  ")
        set_east_asia_font(lead)
        lead.font.bold = True
        lead.font.color.rgb = RGBColor.from_string(COLORS["orange"])
        run = p.add_run(item)
        set_east_asia_font(run)
        run.font.size = Pt(9.2)
    add_source_appendix(doc)
    add_label(doc, "NEXT · EVIDENCE BEFORE SCALE")
    doc.add_heading("先把第一件事做成，再决定规模。", level=1)
    add_callout(doc, "建议启动30天联合验证：完成场勘、许可路径、文化权利、粤西需求、技术报价、资金条件与多方合作条款，再提交执行版预算与Go / No-Go决议。", fill=COLORS["navy"], accent=COLORS["gold"])
    p = doc.add_paragraph(CONTENT["meta"]["planning_note"])
    for run in p.runs:
        set_east_asia_font(run)
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor.from_string(COLORS["muted"])
    doc.save(DOCX_PATH)


if __name__ == "__main__":
    build_html()
    build_docx()
    print(json.dumps({
        "html": str(HTML_PATH),
        "docx": str(DOCX_PATH),
        "html_pages": 2 + len(PAGES) + 1 + ((len(CONTENT["sources"]) + 8) // 9) + 1,
        "source": str(CONTENT_PATH),
    }, ensure_ascii=False, indent=2))
