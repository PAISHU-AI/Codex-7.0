# PAISHU 内容文件设计规范系统

## Read When

Before generating, redesigning, QA-checking, or exporting formal PAISHU content
files: HTML documents, Web Decks（网页版翻页 PPTX）, WeChat layout HTML, reports, SOPs, methodology documents,
training handouts, proposals, white papers, PPTX decks, Word / DOCX documents,
designed PDFs, and Chrome-headless PDF sources.

## Owner

Office Expert + Content Expert + Design Expert + Rule Governor + Project
assistant.

## Update Trigger

The PAISHU content file design specification, A1-A24 document theme adapter,
design-source contract, formal PDF route, Web Deck route, native DOCX/PPTX
route, or content-output visual preflight gate changes.

## Validation

Parse `content-file-design-system/system.json`, parse
`content-document-theme-adapter/themes.json`, run
`node --check content-document-theme-adapter/theme-catalog.js`, confirm all 24
document themes have CSS selectors, run the owned document visual design
contract validator in both design and release phases, confirm every formal
package has a design source, and use local Chrome headless print for a sample
PDF when available.

## Authority

This document is the top-level operating entry for PAISHU content file design.
It is the only standard specification system for formal or near-final PAISHU
HTML, Web Deck, PDF, PPT/PPTX, and Word / DOCX output.
`portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md`
is the single output-rule entry inside that system.

Other themes, templates, skills, or carrier tools may support implementation,
but they cannot replace this system or become a parallel document-output
standard.

It merges the PAISHU content file design specification and the content document
theme adapter into one system:

```text
内容文件设计规范系统
-> PAISHU 内容文件设计规范
-> 内容文档主题适配器
-> A1-A24 文档主题
-> HTML / Web Deck / PDF / PPT / Word carrier rules
```

Formal multi-carrier output is governed by the same system but not by a single
file-format layout. HTML / Web Deck / PDF / DOCX / PPTX must share one content source and
one frozen visual/semantic contract, then each carrier must be generated under
its native rules. HTML can be a mobile/web reading source and the PDF print
source; it must not become the universal layout master for Word / DOCX or PPTX.

Old HTML design-source rules, PDF / Word default-layout rules, PPTX hooks,
cross-format visual methodology, and historical output memory notes have been
absorbed into `final-output-rule.md`. Old rule files are removed from the active
read path; historical evidence cannot decide output scope or override the final
output rule.

Formal packages keep a design source file. Delivery file formats are selected by
user need. Do not automatically generate HTML / Web Deck / PDF / DOCX / PPTX, a three-piece
package, or any historical output bundle unless the user requests it or the
accepted carrier plan justifies it. The user has now set one binding carrier pair:
every PPTX/PPT request must deliver native PPTX plus `web_deck` Web Deck. Do not
interpret this as a requirement to add unrelated HTML, PDF, or DOCX files.

It is content-generation output infrastructure only. It is unrelated to
`光核超级智体`, software UI themes, desktop packaging, app settings, or app
server routes.

## Flexible Execution Rule

Theme numbers decide only the document structure, typography mood, information
density, layout language, narrative rhythm, and print behavior. They do not lock
colors, backgrounds, main visuals, chart skins, industry imagery, or audience
tone.

Colors, backgrounds, charts, visual skins, and main visuals must be selected
dynamically from the topic, brand, industry, audience, and usage scenario.

No document theme or visual skin is globally fixed. Guochao, beige consulting,
dark technical, publication, classroom, or any other successful style is only a
candidate skin for a specific brief, not the default for every future output.

## Mandatory Preflight Gate

Before producing a formal PDF, HTML document, Web Deck, PPT/PPTX, or Word / DOCX document,
first judge and show:

```text
本次建议：
- 文档主题：AXX / XX
- 场景引擎：XX
- 视觉皮肤：XX
- 颜色与背景：XX
- 主视觉策略：XX
- 图表皮肤：XX
- 交付文件格式：HTML / Web Deck（网页版翻页 PPTX）/ PDF / Word-DOCX / PPTX / XLSX / 组合
- 设计源文件：HTML 设计源 / 其他经批准设计源
- 排版规范：层级 / 字体 / 字号 / 行距 / 间距 / 网格 / 安全区 / 分页或分镜规则
- PPTX标准版式（如适用）：固定 16:9 / 封面 / 目录 / 章节 / 正文 / 结束页 / 页眉页脚 / 正文区
- PPTX视觉增强（如适用）：美化排版阶段 / 写实 GPT-Image-2 资产计划 / 图片槽位 / 可编辑层 / 事实边界 / QA
- Web Deck 交互合同（如适用）：16:9 视觉 / 横向翻页 / 键盘、滚轮、触屏、分页 / ESC 总览 / 减弱动画 / 逐页浏览器 QA
- HTML 完整顶部工具栏合同（所有 `local_editable` HTML / Web Deck 必适用）：文字编辑 / 替换素材 / 导出海报 PNG / 导出 Word DOCX / 导出 MD / 下载 PDF / 保存新版 HTML / 右上角编辑模式开关 / 点击任意可见文字直改 / 导出排除编辑控件 / 新版 HTML 保留或内联素材 / PDF 与海报优先完整 HTML 视觉快照并具备 Canvas 兜底和文字自适应 / 无远程上传
- 最终输出规则：旧 PDF / Word / HTML / PPTX 规则已吸收，输出格式按用户需要选择，不启用并行标准
- 跨格式转换合同：同一内容源 / 同一视觉合同 / 必备设计源文件 / 各载体原生生成 / HTML 不作为 DOCX-PPTX 通用布局母版
- 渲染路径：内容结构 -> HTML 设计源文件 -> 本机 Chrome headless print -> PDF（如适用）
```

Do not enter formal design, rendering, or export until the direction is accepted
or the user explicitly says to proceed without confirmation.

For formal reports, this full chain is mandatory:

```text
内容文件设计规范系统 -> 内容文档主题适配器 -> 文档主题 A1-A24 -> 场景引擎 -> 视觉皮肤 -> 颜色/背景 -> 主视觉策略 -> 图表皮肤
```

## Mandatory Document Visual Design Contract

Direction approval is followed by two machine-enforced gates owned by
`paishu-content-file-design`:

```text
direction approval
-> validate-design
-> HTML / Web Deck / PDF / DOCX / PPTX implementation
-> all-page render evidence
-> validate-release
```

`validate-design` freezes typography/layout specification, page archetypes,
layout systems, density and whitespace budgets, title line-break locks, text
safe zones, visual metaphors/assets, editable layers, and carrier mappings
before production. When PPTX/PPT is requested, it also freezes
`pptx_layout_specification`: fixed 16:9 size, cover / table-of-contents /
section-divider / body / closing page types, slide header/footer layer, body
live area, title rules, CJK font policy, font-size ranges, color system, theme
skin, and QA policy. When polished formal PPTX is requested, it also freezes
`pptx_visual_enrichment`: pre-assembly beautification, realistic GPT-Image-2
asset budget, governed image pipeline, image slots, no-text image boundary,
editable layer boundary, factual-integrity boundary, and all-slide QA.
`validate-release` requires artifact SHA-256 values,
all-page evidence, observed title lines, continuity checks, carrier scores of at
least 85, and zero hard failures.

The contract must include `cross_format_conversion` for HTML / PDF / DOCX /
PPTX packages. A PPTX/PPT carrier additionally requires `web_deck`, and Web
Deck packages freeze `web_deck_layout_specification`. Every generated HTML
freezes `html_edit_mode_specification` and embeds `PAISHU_HTML_EDIT_MODE_V1`.
The design gate fails when this contract is missing, when it
does not state single final-output-rule authority and absorbed legacy rules,
when output formats are not tied to user need, when the package treats HTML as
a universal DOCX/PPTX layout authority, or when DOCX / PPTX are flattened into
screenshots instead of native editable files.

A theme family fails when variants differ only by color. A carrier fails when
sentences or paragraphs fragment, page continuity breaks, unexplained blank
space exceeds budget, required editable layers are flattened, or evidence does
not cover every page. PDF QA rasterizes every page. PPTX QA follows
`PPTX -> PDF -> all-page images`; first-page spot checks are insufficient.

## Web Deck Delivery Rule

`Web Deck` is a first-class formal carrier meaning “网页版翻页 PPTX”, not a
synonym for ordinary HTML or a replacement for editable `.pptx`. It is a
browser-delivered 16:9 visual deck with one slide per screen and a horizontal
pagination state. Required delivery QA covers every slide plus keyboard,
wheel, touch, clickable pagination, ESC overview, visible focus, and
`prefers-reduced-motion`. PPTX/PPT always includes this Web Deck pair; they
share content and visual contracts while the PPTX is rebuilt as native editable
slides. Every Web Deck includes the complete top HTML toolbar module, with a
right-side edit-mode switch and the required local export controls.

## HTML Local Toolbar Rule

Every generated `local_editable` HTML artifact embeds the portable
`PAISHU_HTML_EDIT_MODE_V1` complete top toolbar module. The toolbar includes
文字编辑, 替换素材, 导出海报, 导出 Word, 导出 MD, 下载 PDF, and 保存新版 HTML.
The top-right edit-mode switch enables direct editing for every generated
visible text container. Replaced image assets must be preserved in the exported
new HTML. Every export must exclude toolbar/editor chrome and keep the target
file type: HTML, MD, DOCX, PNG poster, or PDF. Poster/PDF export should prefer a
full HTML visual snapshot and must use a Canvas fallback with text fitting when
the browser does not support that snapshot path. It must work when the file is
opened locally, must not require a login or upload, and must be hidden for print
and non-HTML exports. The canonical reference is
`portable-runtime/.codex/skills/paishu-content-file-design/references/html-edit-mode-module.html`.

## PPTX Standard Layout Rule

Standard PPTX/PPT output uses a fixed 16:9 wide-screen deck by default. The
default canvas is `13.333 × 7.5 in`, or equivalent `1920 × 1080` design pixels.
Only user instruction or a delivery-scene constraint may change the size.

Every standard deck must distinguish five page types:

- Cover page: one topic, one subtitle or metadata line, and one main visual
  anchor; no running header by default.
- Table-of-contents page: numbered section entries aligned to the deck grid.
- Section-divider page: chapter number, chapter title, optional one-sentence
  scope, and low-density visual reset.
- Body page: one main judgment, comparison, table, process, chart, or evidence
  unit; title area, body live area, and optional side note or visual well are
  separated.
- Closing page: one conclusion, next action, or contact boundary; no crowded
  recap.

PPTX may borrow PDF running-layer discipline, but it cannot copy PDF paragraph
density. A shallow top identity layer and bottom metadata/page-number layer stay
outside the body live area. Title rules, CJK-complete fonts, font-size ranges,
color system, theme skin, and page-type behavior must be stated before
generation.

## PPTX Visual Enrichment Rule

Formal polished PPTX/PPT output defaults to a pre-assembly beautification stage
plus a realistic GPT-Image-2 asset plan. This is part of the design contract,
not a post-export decoration pass.

The beautification stage freezes page type, one-slide judgment, title
compression, title line-break locks, header/footer, body live area, visual well,
grid, whitespace budget, hierarchy, and reading order. The visual plan freezes
asset budget, image slot, crop anchor, text safe zone, layer order, no-text image
policy, editable layer boundary, factual boundary, and QA method.

Generated PPT visuals use only this path:

```text
gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2
```

Do not use external image APIs, Gamma image generation, SVG, HTML/CSS, Canvas,
Python rendering, screenshots, or any code-rendered fallback as GPT-Image-2
output. Without real source material, generated visuals may show conditional
scenes or neutral objects only; they must not fake real shops, brands, orders,
screenshots, user conversations, performance results, cases, platform rules, or
source evidence.

Images are visual layers only. Slide titles, body text, data, tables, charts,
platform rules, brand promises, masks, gradients, translucent overlays, page
numbers, and layout elements remain editable unless the user explicitly approves
a locked poster-style slide.

## PPT No-Text Main Visual Rule

Standard PPT generation defaults to no-text main visuals for cover pages,
table-of-contents pages, section divider pages, body pages, and closing pages.

The no-text visual may contain only background, scene, atmosphere, subject,
space, and visual anchor. Page titles, body text, data, tables, charts, masks,
gradients, translucent overlays, and layout elements must stay editable unless
the user explicitly requests a flattened visual.

## Formal PDF Route

Formal PDF output defaults to:

```text
内容结构 -> HTML 设计源文件 -> 本机 Chrome headless print 渲染导出 PDF
```

The HTML source must use `@page`, print-safe colors, pagination guards,
background printing rules, 20-22mm document safe areas, and separate page
background / live area / paragraph-indentation layers. Do not silently switch
renderers when Chrome headless print is required.

## Source Files

```text
content-file-design-system/
  README.md
  system.json

portable-runtime/.codex/skills/paishu-content-file-design/references/
  final-output-rule.md
  document-visual-design-contract.md
  html-edit-mode-module.html

content-document-theme-adapter/
  themes.json
  theme-catalog.js
  theme-adapter.css
  print.css
  example.html
```

<!-- PAISHU_META
updated_at: 2026-08-12T11:55+08:00
last_verified_at: 2026-08-12T11:55+08:00
source_hash: unknown
authority_scope: project-content-delivery-system
freshness_status: current
supersedes: old-text-only-html-edit-rule
superseded_by: none
-->
