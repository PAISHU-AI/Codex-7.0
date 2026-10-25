#!/usr/bin/env python3
from __future__ import annotations

import re
import json
import html as html_lib
from datetime import datetime
from pathlib import Path

try:
    import markdown
    from bs4 import BeautifulSoup
except ModuleNotFoundError:
    markdown = None
    BeautifulSoup = None


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RUNTIME_CONTRACT = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/state/runtime-version.json"
RUNTIME_VERSION = json.loads(RUNTIME_CONTRACT.read_text(encoding="utf-8"))["runtime_version"]
SOURCE_MD = PROJECT_ROOT / f"docs/V{RUNTIME_VERSION}_BILINGUAL_USER_MANUAL.md"
OUTPUT_HTML = PROJECT_ROOT / f"docs/V{RUNTIME_VERSION}_BILINGUAL_USER_MANUAL.html"
RUNTIME_MANIFEST = PROJECT_ROOT / "00_RUNTIME_GOVERNANCE/manifests/runtime-governance-manifest.json"


def slugify(text: str, fallback: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9\u4e00-\u9fff]+", "-", text).strip("-")
    return slug or fallback


def render_inline(text: str) -> str:
    parts = re.split(r"(`[^`]+`)", text)
    rendered = []
    for part in parts:
        if part.startswith("`") and part.endswith("`"):
            rendered.append(f"<code>{html_lib.escape(part[1:-1])}</code>")
        else:
            rendered.append(html_lib.escape(part))
    return "".join(rendered)


def paragraph_class(text: str) -> str:
    if text.startswith("中文："):
        return ' class="lang-line lang-cn"'
    if text.startswith("English:"):
        return ' class="lang-line lang-en"'
    if text.startswith("Important"):
        return ' class="note-line"'
    return ""


def render_table(lines: list[str]) -> str:
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    if len(rows) < 2:
        return "\n".join(f"<p>{render_inline(line)}</p>" for line in lines)
    headers = rows[0]
    align_right = [cell.endswith(":") for cell in rows[1]]
    body_rows = rows[2:]
    thead = "".join(f"<th>{render_inline(cell)}</th>" for cell in headers)
    body = []
    for row in body_rows:
        cells = []
        for index, cell in enumerate(row):
            style = ' style="text-align: right;"' if index < len(align_right) and align_right[index] else ""
            cells.append(f"<td{style}>{render_inline(cell)}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return '<div class="table-wrap"><table><thead><tr>' + thead + "</tr></thead><tbody>" + "".join(body) + "</tbody></table></div>"


def render_markdown_fallback(source: str) -> tuple[str, list[tuple[str, str]]]:
    lines = source.splitlines()
    output: list[str] = []
    headings: list[tuple[str, str]] = []
    index = 0
    heading_index = 0

    def flush_paragraph(parts: list[str]) -> None:
        if not parts:
            return
        text = " ".join(part.strip() for part in parts if part.strip())
        if not text:
            return
        output.append(f"<p{paragraph_class(text)}>{render_inline(text)}</p>")

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue
        if stripped.startswith(("Read When:", "Owner:", "Update Trigger:", "Validation:")):
            index += 1
            continue

        fence = re.match(r"^```([A-Za-z0-9_-]*)\s*$", stripped)
        if fence:
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith("```"):
                code_lines.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            output.append(f'<pre class="code-panel"><code>{html_lib.escape(chr(10).join(code_lines))}</code></pre>')
            continue

        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading:
            level = len(heading.group(1))
            text = heading.group(2).strip()
            if level == 1:
                output.append(f"<h1>{render_inline(text)}</h1>")
            else:
                heading_index += 1
                section_id = slugify(text, f"section-{heading_index}")
                output.append(f'<h{level} id="{section_id}">{render_inline(text)}</h{level}>')
                if level == 2:
                    headings.append((section_id, text))
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            output.append(render_table(table_lines))
            continue

        if stripped.startswith("- "):
            items = []
            while index < len(lines) and lines[index].strip().startswith("- "):
                items.append(lines[index].strip()[2:])
                index += 1
            output.append("<ul>" + "".join(f"<li>{render_inline(item)}</li>" for item in items) + "</ul>")
            continue

        paragraph = [line]
        index += 1
        while index < len(lines):
            next_line = lines[index]
            next_stripped = next_line.strip()
            if (
                not next_stripped
                or next_stripped.startswith(("```", "|", "- "))
                or re.match(r"^#{1,3}\s+", next_stripped)
            ):
                break
            paragraph.append(next_line)
            index += 1
        flush_paragraph(paragraph)

    return "\n".join(output), headings


def render_markdown_body(source: str) -> tuple[str, list[tuple[str, str]]]:
    if markdown is None or BeautifulSoup is None:
        return render_markdown_fallback(source)

    html_body = markdown.markdown(
        source,
        extensions=["tables", "fenced_code", "sane_lists", "toc"],
        output_format="html5",
    )
    soup = BeautifulSoup(html_body, "html.parser")

    headings = []
    for index, heading in enumerate(soup.find_all(["h2", "h3"]), start=1):
        text = heading.get_text(" ", strip=True)
        heading["id"] = heading.get("id") or slugify(text, f"section-{index}")
        if heading.name == "h2":
            headings.append((heading["id"], text))

    for table in soup.find_all("table"):
        wrapper = soup.new_tag("div", **{"class": "table-wrap"})
        table.wrap(wrapper)

    first_h1 = soup.find("h1")
    if first_h1:
        for sibling in list(first_h1.find_next_siblings()):
            if getattr(sibling, "name", None) == "h2":
                break
            if getattr(sibling, "name", None) == "p":
                text = sibling.get_text(" ", strip=True)
                if text.startswith("Read When:"):
                    sibling.decompose()

    for pre in soup.find_all("pre"):
        pre["class"] = pre.get("class", []) + ["code-panel"]

    for paragraph in soup.find_all("p"):
        text = paragraph.get_text(" ", strip=True)
        if text.startswith("中文："):
            paragraph["class"] = paragraph.get("class", []) + ["lang-line", "lang-cn"]
        elif text.startswith("English:"):
            paragraph["class"] = paragraph.get("class", []) + ["lang-line", "lang-en"]
        elif text.startswith("Important"):
            paragraph["class"] = paragraph.get("class", []) + ["note-line"]

    return str(soup), headings


def build_html() -> str:
    source = SOURCE_MD.read_text(encoding="utf-8")
    counts = {}
    if RUNTIME_MANIFEST.exists():
        counts = json.loads(RUNTIME_MANIFEST.read_text(encoding="utf-8")).get("counts", {})
    full_skills = counts.get("portable_codex_skills", 136)
    agent_skills = counts.get("portable_agent_skills", 2)
    memory_files = counts.get("portable_memory_files", 45)
    route_count = 2
    body_html, headings = render_markdown_body(source)

    toc = "\n".join(
        f'<a href="#{section_id}"><span>{i:02d}</span>{title}</a>'
        for i, (section_id, title) in enumerate(headings, start=1)
    )
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    return f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PAISHU Codex V{RUNTIME_VERSION} Bilingual User Manual</title>
  <style>
    :root {{
      --paper: #f4f0e8;
      --paper-2: #ebe5d8;
      --card: #fbf9f4;
      --ink: #1c1a17;
      --ink-2: #4a453d;
      --ink-3: #81786c;
      --line: #d8d0c0;
      --wine: #6b1f2a;
      --wine-2: #8a2a38;
      --cover-wine: #541622;
      --gold: #a8842c;
      --gold-2: #c4a04a;
      --green: #4a7c59;
    }}

    @page {{
      size: A4;
      margin: 20mm 20mm 18mm 20mm;
      background: var(--paper);
    }}

    @page cover {{
      size: A4;
      margin: 0;
      background: var(--paper);
    }}

    @page content {{
      size: A4;
      margin: 20mm 20mm 18mm 20mm;
      background: var(--paper);
    }}

    * {{
      box-sizing: border-box;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}

    body {{
      margin: 0;
      background: var(--paper);
      color: var(--ink);
      font-family: "STHeiti", "Hiragino Sans GB", "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
      font-size: 10pt;
      line-height: 1.72;
    }}

    .cover {{
      page: cover;
      width: 210mm;
      min-height: 297mm;
      min-height: 100vh;
      padding: 30mm 26mm 24mm;
      background:
        linear-gradient(90deg, var(--cover-wine) 0 23%, transparent 23% 100%),
        radial-gradient(circle at 82% 18%, rgba(168,132,44,.22), transparent 24%),
        var(--paper);
      page-break-after: always;
      position: relative;
    }}

    .cover::before {{
      content: "";
      position: absolute;
      left: 26mm;
      right: 26mm;
      top: 18mm;
      height: 1.8mm;
      background: linear-gradient(90deg, var(--gold), rgba(168,132,44,0));
    }}

    .eyebrow {{
      color: var(--gold);
      font-size: 8.5pt;
      font-weight: 700;
      letter-spacing: .22em;
      text-transform: uppercase;
      margin-left: 34mm;
    }}

    .cover h1 {{
      width: 78%;
      margin: 28mm 0 7mm 34mm;
      font-family: "Songti SC", "Songti", "Noto Serif CJK SC", "Source Han Serif SC", serif;
      font-size: 35pt;
      line-height: 1.08;
      font-weight: 900;
      color: var(--ink);
    }}

    .subtitle {{
      width: 72%;
      margin-left: 34mm;
      color: var(--ink-2);
      font-size: 12pt;
      line-height: 1.7;
      border-left: 3px solid var(--gold);
      padding-left: 5mm;
    }}

    .cover-grid {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 4mm;
      margin: 24mm 0 0 34mm;
    }}

    .metric {{
      background: rgba(251,249,244,.78);
      border: 1px solid var(--line);
      padding: 5mm 4mm;
      min-height: 27mm;
    }}

    .metric strong {{
      display: block;
      color: var(--wine);
      font-size: 18pt;
      line-height: 1;
      font-weight: 900;
      margin-bottom: 3mm;
    }}

    .metric span {{
      color: var(--ink-3);
      font-size: 7.8pt;
    }}

    .cover-footer {{
      position: absolute;
      left: 26mm;
      right: 26mm;
      bottom: 18mm;
      display: flex;
      justify-content: space-between;
      color: var(--ink-3);
      font-size: 7.5pt;
      letter-spacing: .06em;
      border-top: 1px solid var(--line);
      padding-top: 5mm;
    }}

    .toc-page {{
      page: content;
      background: var(--paper);
      page-break-after: always;
      padding-top: 5mm;
    }}

    .toc-title {{
      color: var(--wine);
      font-family: "Songti SC", "Songti", "Noto Serif CJK SC", serif;
      font-size: 22pt;
      font-weight: 900;
      margin: 0 0 7mm;
    }}

    .toc-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 3mm 7mm;
    }}

    .toc-grid a {{
      display: grid;
      grid-template-columns: 12mm 1fr;
      gap: 3mm;
      color: var(--ink);
      text-decoration: none;
      border-bottom: 1px solid var(--line);
      padding: 2.5mm 0;
    }}

    .toc-grid span {{
      color: var(--gold);
      font-weight: 900;
      font-family: "Menlo", "Noto Sans Mono CJK SC", monospace;
    }}

    .doc {{
      page: content;
      background: var(--paper);
    }}

    .doc > h1:first-child {{
      display: none;
    }}

    h2 {{
      margin: 8mm 0 6mm;
      padding-top: 2mm;
      page-break-before: auto;
      break-after: avoid;
      color: var(--wine);
      font-family: "Songti SC", "Songti", "Noto Serif CJK SC", serif;
      font-size: 21pt;
      line-height: 1.25;
      font-weight: 900;
      border-top: 1.5mm solid var(--wine);
      padding-bottom: 3mm;
      border-bottom: 1px solid var(--line);
    }}

    h3 {{
      margin: 8mm 0 3mm;
      color: var(--ink);
      font-size: 13pt;
      line-height: 1.35;
      font-weight: 800;
      border-left: 3px solid var(--gold);
      padding-left: 3mm;
    }}

    p {{
      margin: 0 0 3.2mm;
      color: var(--ink-2);
      text-align: justify;
    }}

    .lang-line {{
      background: rgba(251,249,244,.84);
      border: 1px solid var(--line);
      padding: 3.5mm 4mm;
      margin-bottom: 2.6mm;
    }}

    .lang-cn {{
      border-left: 3px solid var(--wine);
    }}

    .lang-en {{
      border-left: 3px solid var(--gold);
      color: #5d554b;
    }}

    .note-line {{
      border-left: 3px solid var(--green);
      background: #f6f8f1;
      padding: 3mm 4mm;
    }}

    ul, ol {{
      margin: 0 0 4mm 6mm;
      padding: 0;
      color: var(--ink-2);
    }}

    li {{
      margin-bottom: 1.8mm;
      padding-left: 1mm;
    }}

    strong {{
      color: var(--ink);
      font-weight: 800;
    }}

    code {{
      font-family: "Menlo", "Noto Sans Mono CJK SC", monospace;
      font-size: .86em;
      color: var(--wine);
      background: #eee6d8;
      border: 1px solid #e1d7c8;
      border-radius: 3px;
      padding: .3mm 1mm;
      word-break: break-word;
    }}

    .code-panel {{
      margin: 3mm 0 4mm;
      padding: 3.2mm;
      background: #1f1b18;
      color: #f5ebd8;
      border-left: 3px solid var(--gold);
      white-space: pre-wrap;
      word-break: break-word;
      font-family: "Menlo", "Noto Sans Mono CJK SC", monospace;
      font-size: 7.7pt;
      line-height: 1.42;
      page-break-inside: avoid;
    }}

    .code-panel code {{
      color: inherit;
      background: transparent;
      border: 0;
      padding: 0;
    }}

    .table-wrap {{
      margin: 4mm 0 6mm;
      border: 1px solid var(--line);
      background: var(--card);
      page-break-inside: avoid;
      overflow: hidden;
    }}

    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 8.2pt;
      line-height: 1.45;
    }}

    th {{
      background: var(--wine);
      color: #fbf6ea;
      text-align: left;
      font-weight: 800;
      padding: 2.3mm 2.5mm;
      border-right: 1px solid rgba(255,255,255,.18);
    }}

    td {{
      padding: 2.3mm 2.5mm;
      vertical-align: top;
      border-top: 1px solid var(--line);
      border-right: 1px solid var(--line);
      color: var(--ink-2);
      word-break: break-word;
    }}

    tr:nth-child(even) td {{
      background: #f7f2e8;
    }}

    blockquote {{
      margin: 5mm 0;
      padding: 4mm 5mm;
      color: var(--ink-2);
      border-left: 3px solid var(--gold);
      background: var(--card);
    }}

    hr {{
      border: 0;
      height: 1px;
      background: var(--line);
      margin: 7mm 0;
    }}

    a {{
      color: var(--wine);
      text-decoration-color: rgba(107,31,42,.32);
    }}

    .manual-footer {{
      margin-top: 12mm;
      padding-top: 4mm;
      border-top: 1px solid var(--line);
      color: var(--ink-3);
      font-size: 7.5pt;
      display: flex;
      justify-content: space-between;
      gap: 8mm;
    }}

    .no-break {{
      page-break-inside: avoid;
    }}

    @media screen {{
      html {{
        background: #d8d0c0;
      }}

      body {{
        background: #d8d0c0;
        padding: 16mm 0;
      }}

      .cover,
      .toc-page,
      .doc {{
        width: 210mm;
        margin: 0 auto 12mm;
        box-shadow: 0 10mm 30mm rgba(28, 26, 23, .16);
      }}

      .cover {{
        min-height: 297mm;
      }}

      .toc-page,
      .doc {{
        min-height: 297mm;
        padding: 20mm 20mm 18mm;
      }}
    }}

    @media print {{
      html,
      body {{
        background: var(--paper);
      }}

      .cover {{
        width: 210mm;
        height: 297mm;
        min-height: 297mm;
      }}
    }}
  </style>
</head>
<body>
  <section class="cover">
    <div class="eyebrow">PAISHU CODEX RUNTIME GOVERNANCE</div>
    <h1>PAISHU Codex V{RUNTIME_VERSION}<br>Bilingual User Manual</h1>
    <p class="subtitle">中英双语使用说明书。面向第一次接收 PAISHU Codex V{RUNTIME_VERSION} 工作区或同事包的新用户，解释目录、运行镜像、源包、恢复、校验与安全边界。</p>
    <div class="cover-grid">
      <div class="metric"><strong>{full_skills}</strong><span>Installed Codex skills</span></div>
      <div class="metric"><strong>{agent_skills}</strong><span>Installed Agent skills</span></div>
      <div class="metric"><strong>{memory_files}</strong><span>Portable memory content files</span></div>
      <div class="metric"><strong>{route_count}</strong><span>Professional routes only</span></div>
    </div>
    <div class="cover-footer">
      <span>PAISHU DESIGN</span>
      <span>Generated {generated_at}</span>
      <span>Copyright © 2026 by PAISHU. All rights reserved.</span>
    </div>
  </section>

  <section class="toc-page">
    <div class="eyebrow">Contents</div>
    <h2 class="toc-title">目录 / Table of Contents</h2>
    <div class="toc-grid">{toc}</div>
    <div class="manual-footer"><span>PAISHU Codex V{RUNTIME_VERSION}</span><span>Use scripts for final counts and validation.</span></div>
  </section>

  <main class="doc">
    {body_html}
  </main>
</body>
</html>
"""


def main() -> None:
    OUTPUT_HTML.write_text(build_html(), encoding="utf-8")
    print(f"html={OUTPUT_HTML}")


if __name__ == "__main__":
    main()
