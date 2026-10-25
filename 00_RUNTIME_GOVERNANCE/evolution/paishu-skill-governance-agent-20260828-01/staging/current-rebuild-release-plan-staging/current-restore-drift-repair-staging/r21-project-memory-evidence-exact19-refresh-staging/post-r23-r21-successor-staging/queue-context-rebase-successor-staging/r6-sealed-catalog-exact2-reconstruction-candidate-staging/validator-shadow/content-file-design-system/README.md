# PAISHU 内容文件设计规范系统

## Read When

Before generating, redesigning, QA-checking, or exporting formal PAISHU content
files: HTML documents, WeChat layout HTML, reports, SOPs, methodology documents,
training handouts, proposals, white papers, PPTX decks, Word / DOCX documents,
designed PDFs, and Chrome-headless PDF sources.

## Owner

Office Expert + Content Expert + Design Expert + Rule Governor.

## Update Trigger

The PAISHU content file design specification, A1-A24 document theme adapter,
design-source contract, formal PDF route, native DOCX/PPTX route, PPTX standard
layout gate, or content-output visual preflight gate changes.

## Validation

Parse `system.json`, parse `../content-document-theme-adapter/themes.json`, run
`node --check ../content-document-theme-adapter/theme-catalog.js`, confirm all
24 document themes have CSS selectors, run the document visual design contract
validator, confirm every formal package has a design source, and use local
Chrome headless print for a sample PDF when available.

## Scope Boundary

This is the top-level and only standard system for PAISHU file/document output.
For formal or near-final HTML, PDF, PPT/PPTX, and Word / DOCX output,
this system is the single normative standard, and
`portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md`
is the single output-rule entry.

Other themes, templates, skills, or carrier tools may support implementation,
but they cannot replace this system or become a parallel document-output
standard.

This system combines the PAISHU content file design specification with the
content document theme adapter. It also absorbs the old HTML design-source rule,
PDF / Word default-layout rule, PPTX hook, cross-format visual methodology, and
historical output-format memory notes. Old standalone rule files are removed
from the active read path; historical evidence is not an execution standard.

Formal packages keep a design source file. Delivery file formats are selected by
user need: HTML, PDF, Word / DOCX, PPTX / PPT, XLSX, or a requested combination.
Do not automatically generate HTML / PDF / DOCX / PPTX, a three-piece package,
or any historical bundle unless the user requests it or the accepted carrier
plan justifies it. Do not interpret "by user need" as "only one format."

It is not part of `光核超级智体`, software UI themes, desktop packaging, app
settings, or app server routes. It is only for content generation output.

## System Composition

The system contains one authority layer plus implementation modules:

1. Final output rule: design source required, delivery formats by user need,
   shared content source, frozen visual/semantic contract, native carrier generation, and
   carrier-specific QA.
2. PAISHU content file design specification: typography, page structure,
   carrier rules, file-quality gates, copyright/signature rules, and trace
   cleanup.
3. A1-A24 content document theme adapter: the document theme catalog, HTML
   theme tokens, PDF print CSS, and theme-selection rules.
4. Formal PDF details: content structure -> HTML design source -> local Chrome
   headless print -> PDF.
5. PPT/PPTX details: fixed 16:9 default size, cover / table-of-contents /
   section-divider / body / closing page types, slide header/footer, body live
   area, title, font, font-size, color, theme, and QA rules, with text, data,
   tables, charts, masks, gradients, translucent overlays, and layout elements
   preserved as editable layers.
6. PPTX visual enrichment: formal PPTX defaults to a pre-assembly
   beautification stage plus a realistic GPT-Image-2 asset plan when a polished
   deck is requested. The plan freezes asset budget, image slots, no-text image
   boundary, editable layer boundary, factual boundary, and all-slide QA.
7. Word / DOCX details: apply the same typography, structure, spacing,
   table/chart, safe-area, attribution, and trace-cleanup rules when the final
   carrier is DOCX or Word content.
8. Cross-format native carrier rule: one content source and one visual contract
   are shared, while HTML, PDF, DOCX, and PPTX are generated under their own
   native carrier rules.

## Flexible Execution Rule

The selected A-series document theme controls structure, typography mood,
information density, layout language, narrative rhythm, and print behavior.

The selected A-series document theme does not lock brand colors, background
style, main visual, chart skin, industry imagery, or audience tone.

Colors, backgrounds, charts, visual skin, and main visuals must be dynamically
selected from the topic, brand, industry, audience, and usage scenario.

No previous successful skin is globally locked. Guochao, beige consulting,
dark technical, publication, classroom, and other visual directions are selected
per brief, not treated as permanent defaults.

## Cross-Format Native Carrier Rule

Formal HTML / PDF / DOCX / PPTX packages must not be implemented as one layout
blindly converted into every other file type.

The required model is:

```text
one content source
-> one visual / semantic contract
-> required design source file
-> native generation per carrier
-> carrier-specific QA
```

Carrier roles:

- HTML: semantic mobile/web reading source and optional validated PDF print
  source; by default it is also the design source file.
- PDF: fixed reading/print artifact exported from a validated HTML print source
  through local Chrome headless print, unless the user explicitly approves
  another route.
- DOCX: native editable Word document with Word styles, headings, paragraphs,
  tables, headers, footers, page numbers, pagination controls, and extractable
  text.
- PPTX: native editable presentation deck with independent slide structure,
  editable text, shapes, charts, masks, overlays, and page numbers.

Forbidden flows:

- HTML layout directly controls DOCX layout.
- HTML layout directly controls PPTX layout.
- PDF pages or full-page screenshots substitute for editable DOCX/PPTX content.
- Theme skin is fixed to guochao or any other single style by default.

## Preflight Direction Gate

Before generating a formal PDF, HTML document, PPT/PPTX, or Word / DOCX file,
first judge and show the visual direction. Do not start formal design,
rendering, or export until the direction is accepted or the user explicitly asks
to proceed without confirmation.

Use this required packet:

```text
本次建议：
- 文档主题：AXX / XX
- 场景引擎：XX
- 视觉皮肤：XX
- 颜色与背景：XX
- 主视觉策略：XX
- 图表皮肤：XX
- 文件载体：HTML / PDF / PPT / Word / 其他
- 排版规范：层级 / 字体 / 字号 / 行距 / 间距 / 网格 / 安全区 / 分页或分镜规则
- PPTX标准版式（如适用）：固定 16:9 / 封面 / 目录 / 章节 / 正文 / 结束页 / 页眉页脚 / 正文区
- PPTX视觉增强（如适用）：美化排版阶段 / 写实 GPT-Image-2 资产计划 / 图片槽位 / 可编辑层 / 事实边界 / QA
- 最终输出规则：旧 PDF / Word / HTML / PPTX 规则已吸收，输出格式按用户需要选择，不启用并行标准
- 跨格式转换合同：同一内容源 / 同一视觉合同 / 各载体原生生成 / HTML 不作为 DOCX-PPTX 通用布局母版
- 渲染路径：内容结构 -> HTML 设计源文件 -> 本机 Chrome headless print -> PDF（如适用）
```

## Formal Report Decision Package

For formal reports, complete this decision chain before writing the designed
source file:

```text
内容文件设计规范系统
-> 内容文档主题适配器
-> 文档主题 A1-A24
-> 场景引擎
-> 视觉皮肤
-> 颜色/背景
-> 主视觉策略
-> 图表皮肤
```

## PPTX Standard Layout Rule

Standard PPTX/PPT output uses a fixed 16:9 wide-screen deck by default. The
default canvas is `13.333 × 7.5 in`, or equivalent `1920 × 1080` design pixels.
Only explicit user instruction or a delivery-scene constraint may change it.

Every standard deck must include or deliberately account for five page types:
cover, table of contents, section divider, body, and closing. The design packet
must freeze slide header/footer, body live area, title rules, CJK-complete font
rules, font-size ranges, color system, and theme skin before generation.

PPTX may borrow PDF running-layer discipline, but it cannot copy PDF
long-paragraph density or use HTML layout as the slide master.

## PPTX Visual Enrichment Rule

When the user requests a polished formal PPTX/PPT, the system must add a
pre-assembly beautification and realistic GPT-Image-2 asset-planning stage
before native PPTX construction.

This stage freezes page type, one-slide judgment, title compression,
header/footer, body live area, visual well, grid, whitespace budget, image
slots, asset budget, no-text image policy, editable layer boundary, factual
integrity boundary, and all-slide QA. Generated visuals use the governed path
`gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`.

Generated images are visual layers only. They must not contain slide titles,
body text, data, tables, charts, platform rules, brand promises, or user quotes
unless the user explicitly approves a locked poster-style slide. Without real
source material, visuals may only depict conditional scenes or neutral objects;
they must not fake real stores, brands, orders, screenshots, conversations,
results, or cases.

## PPT No-Text Main Visual Rule

Standard PPT generation includes no-text main visuals by default for cover
pages, table-of-contents pages, section divider pages, body pages, and closing
pages.

The no-text visual may contain only background, scene, atmosphere, subject,
space, and visual anchor. Page titles, body text, data, tables, charts, masks,
gradients, translucent overlays, and layout elements must remain editable layers
unless the user explicitly asks for a flattened visual.

## Formal PDF Route

Formal PDF output defaults to:

```text
content structure -> HTML design source -> local Chrome headless print -> PDF
```

The HTML source must include `@page` rules, print-safe colors, explicit
background printing rules, pagination guards, background/content-safe-area/
paragraph-indentation separation, and a 20-22mm document safe area unless the
user explicitly changes the print target.

Do not silently switch to ReportLab, WeasyPrint, wkhtmltopdf, Playwright bundled
browser, or another renderer when the PAISHU formal PDF route is required.
Report the blocker and ask before changing renderer.

## Canonical Theme Module

The system uses one unified document theme catalog:

```text
A1-A24
```

A11-A24 are full document themes upgraded from the old PAISHU base style layer.
The old source numbers remain internal metadata only and must not appear as a
second user-facing selection layer.

The theme adapter module lives at:

```text
content-document-theme-adapter/
```

## Quality Gates

- The visual direction packet was stated and accepted before formal HTML / PDF /
  PPT / Word production.
- The selected A-series theme was used as the document theme, not as a fixed
  color palette.
- Fonts have verified CJK coverage; Source Han / Noto CJK remains the default
  for Chinese content unless a verified replacement is explicitly chosen.
- PDF output uses the HTML source and local Chrome headless print route when the
  task is a formal designed PDF.
- The final output rule was used as the only output-rule entry, and old
  PDF/Word/HTML/PPTX rule files were not read or recreated.
- A design source file exists and generated delivery formats match user need or the accepted carrier plan.
- PPTX output preserves editable text, data, tables, charts, masks, gradients,
  translucent overlays, and layout elements.
- Formal PPTX output freezes `pptx_visual_enrichment`, uses the governed
  GPT-Image-2 PPT pipeline when visual assets are generated, and checks all
  slide images after PPTX -> PDF export.
- HTML / PDF / DOCX / PPTX packages preserve shared content and visual DNA while
  proving carrier-native generation and carrier-specific QA.
- Final content has no placeholders, TODOs, internal notes, AI trace text,
  unsupported claims, or version residue.

## Files

```text
content-file-design-system/
  README.md
  system.json

portable-runtime/.codex/skills/paishu-content-file-design/references/
  final-output-rule.md
  document-visual-design-contract.md

content-document-theme-adapter/
  themes.json
  theme-catalog.js
  theme-adapter.css
  print.css
  example.html
```
