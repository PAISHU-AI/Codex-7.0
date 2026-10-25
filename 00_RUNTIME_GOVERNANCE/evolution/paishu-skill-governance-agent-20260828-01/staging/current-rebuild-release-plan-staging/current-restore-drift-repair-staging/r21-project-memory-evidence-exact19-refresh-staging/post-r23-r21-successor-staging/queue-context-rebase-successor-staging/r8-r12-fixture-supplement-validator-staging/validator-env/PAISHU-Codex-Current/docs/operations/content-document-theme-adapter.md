# PAISHU 内容文档主题适配器

## Read When

After `docs/operations/content-file-design-system.md` has selected the document
theme direction, and before implementing the HTML/CSS/PDF theme layer for HTML
documents, WeChat article layout HTML, reports, SOPs, methodology documents,
training handouts, PPT/PPTX, Word / DOCX, or PDF output through local Chrome
headless print.

## Owner

Office Expert + Content Expert + Design Expert + Project assistant.

## Update Trigger

The PAISHU A1-A24 document theme library, document theme adapter source, print
route, or content-generation default output workflow changes.

## Validation

Run the adapter syntax checks, parse the A1-A24 JSON catalog, confirm CSS
contains all 24 `data-doc-theme` selectors, validate the owned design/release
contract packet, and use local Chrome headless print for a sample PDF when
available.

## Scope Boundary

The document theme adapter is a module inside the top-level PAISHU content file
design system, the only PAISHU HTML / PDF / PPT / Word file-document output
standard. It is a theme implementation module, not an output-rule authority.
Read `docs/operations/content-file-design-system.md` and the canonical
`portable-runtime/.codex/skills/paishu-content-file-design/references/final-output-rule.md`
first for output-format selection and carrier authority.

It remains a global content-output utility. It is not part of `光核超级智体`,
does not inherit software UI themes, and must not be loaded by the desktop app
server, app settings, or UI theme source.

Canonical project source:

```text
content-document-theme-adapter/
```

Global long-memory capture records this as a cross-project user preference:
future PAISHU content output can use the adapter for HTML documents, WeChat
layout HTML, reports, SOPs, methodology documents, PPT/PPTX, Word / DOCX, and
PDF printing after the final output rule has selected those carriers.

## Error Corrections

Correct these mistakes whenever the adapter is used or edited:

- Do not split the catalog into `D01-D10`, `B01-B14`, `T01-T24`, or any other
  visible sub-series. The only user-facing numbering is `A1-A24`.
- Do not make users choose both a theme and a separate base style. A document
  generation task chooses one A-series document theme first.
- Do not treat the old `01-14` base style layer as a renamed list. `A11-A24`
  are full themes with scenario engine, visual language, layout system,
  color/background strategy, main visual strategy, chart skin, and print
  behavior.
- Do not bind a theme to fixed colors, backgrounds, or imagery when the brand,
  industry, audience, and scenario call for a different visual skin.
- Do not claim theme adaptation when variants differ only by color. Distinction
  must be evidenced in page archetypes, layout systems, density, visual
  metaphor, or narrative rhythm across at least three structural axes.

## Flexible Execution Rule

The selected A-series document theme decides structure, typography mood,
information density, layout language, narrative rhythm, and print behavior. It
does not lock brand color overrides, industry imagery, case-specific main
visuals, or audience-specific tone.

Colors, backgrounds, charts, visual skin, and main visual strategy must be
dynamically selected from:

- Topic.
- Brand.
- Industry.
- Audience.
- Usage scenario.

## Mandatory Preflight Direction Gate

Before producing a formal HTML, PDF, PPT/PPTX, or Word / DOCX file, first judge
and show this visual decision package:

```text
本次建议：
- 文档主题：AXX / XX
- 场景引擎：XX
- 视觉皮肤：XX
- 颜色与背景：XX
- 主视觉策略：XX
- 图表皮肤：XX
- 文件载体：HTML / PDF / PPT / Word / 其他
- PPTX视觉增强（如适用）：美化排版阶段 / 写实 GPT-Image-2 资产计划 / 图片槽位 / 可编辑层 / 事实边界 / QA
```

Do not enter formal design, rendering, or export until the direction is accepted
or the user explicitly says to proceed without confirmation.

For formal reports, this full chain is mandatory inside the top-level system:

```text
内容文件设计规范系统 -> 内容文档主题适配器 -> 文档主题 A1-A24 -> 场景引擎 -> 视觉皮肤 -> 颜色/背景 -> 主视觉策略 -> 图表皮肤
```

## Visual Contract Binding

The adapter does not write carrier files directly from a color token set. It
must produce a frozen
`paishu-content-file-design/document-visual-design-contract-v1` packet and pass:

```text
python3 portable-runtime/.codex/skills/paishu-content-file-design/scripts/validate_document_visual_design_contract.py validate-design contract.json
python3 portable-runtime/.codex/skills/paishu-content-file-design/scripts/validate_document_visual_design_contract.py validate-release contract.json
```

The design gate runs before implementation. The release gate runs only after
HTML/PDF/DOCX/PPTX artifacts and all-page evidence exist. It binds artifact
hashes, checked page IDs, observed title lines, continuity findings, editable
layer checks, per-carrier scores of at least 85, and zero hard failures.

## PPT No-Text Main Visual Rule

Standard PPT generation defaults to no-text main visuals for cover pages,
table-of-contents pages, section divider pages, body pages, and closing pages.

The no-text visual may contain only background, scene, atmosphere, subject,
space, and visual anchor. Page titles, body text, data, tables, charts, masks,
gradients, translucent overlays, and layout elements must stay as editable
layers unless the user explicitly asks for a flattened visual.

## PPTX Visual Enrichment Rule

When the selected carrier includes polished PPTX/PPT, the adapter must pass
through the top-level final output rule and freeze `pptx_visual_enrichment`
before implementation. This covers pre-assembly beautification, realistic
GPT-Image-2 visual asset planning, image slots, no-text image policy, editable
layer boundary, factual boundary, and all-slide QA.

The only governed still-image route for PPT visuals is:

```text
gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2
```

Do not use external image generation, Gamma image generation, SVG, HTML/CSS,
Canvas, Python rendering, or screenshots as a substitute for GPT-Image-2
visuals. If no real source material exists, visuals may depict only conditional
scenes or neutral objects, not fake evidence.

## Theme Set

The adapter has one unified A-series catalog. A11-A24 keep the old base-style
source numbers only as internal metadata; that source ancestry is not a separate
selection layer.

| Number | Theme | Adapter ID | Primary Use |
|---|---|---|---|
| A1 | 经典商务 | `dark-console` | AI 工作流说明、技术操作文档、工具手册 |
| A2 | 克制留白 | `apple-frosted` | 高端提案、产品说明、品牌介绍 |
| A3 | 信息网格 | `quantum-geek` | AI 系统文档、技术方案、开发者材料 |
| A4 | 叙事长卷 | `graphite-lab` | 研究笔记、评测报告、方案审查 |
| A5 | 轻量手账 | `jade-terminal` | SOP、自动化手册、技术流程 |
| A6 | 创意拼贴 | `sapphire-grid` | 平台方案、产品路线图、系统架构 |
| A7 | 理性蓝图 | `ember-command` | 行动计划、运营复盘、项目作战图 |
| A8 | 柔和生活 | `paper-ink` | 长文、方法论、内部手册 |
| A9 | 现代复古 | `nebula-black` | 发布文档、AI 产品介绍、前沿科技材料 |
| A10 | 书刊排印 | `titanium-pro` | 商业提案、交付说明、专业报告 |
| A11 | 顾问报告 | `classic-consulting` | 咨询报告、诊断报告、白皮书 |
| A12 | 极简现代 | `modern-minimal` | 产品手册、科技品牌、提案 |
| A13 | 杂志编辑 | `editorial-magazine` | 品牌画册、高端杂志、作品集 |
| A14 | 未来系统 | `tech-system` | AI、SaaS、平台、智能硬件、技术架构 |
| A15 | 东方书卷 | `scholar-book` | 文化机构、致辞、文学、国风 |
| A16 | 作战手册 | `operations-execution` | SOP、执行手册、落地计划、组织分工 |
| A17 | 数据仪表盘 | `data-retrospective` | 经营复盘、KPI 看板、Dashboard、月报季报 |
| A18 | 机构简报 | `newsletter-briefing` | 政企汇报、公文、内部简报 |
| A19 | 轻盈时装 | `airy-fashion` | 美妆快消、时尚品牌、邀请函 |
| A20 | 当代出版 | `modern-publishing` | 深度长文、书籍、研究报告 |
| A21 | 资本叙事 | `ir-finance` | BP、融资路演、上市公司材料、财务模型 |
| A22 | 庄重政务 | `gov-industry` | 政府项目、央国企、产业园、招商引资 |
| A23 | 品牌大片 | `brand-launch` | 品牌提案、产品发布、招商介绍、市场发布 |
| A24 | 课堂讲义 | `training-course` | 课件、内训、工作坊、知识分享、操作教学 |

## Output Contract

Use this HTML carrier in generated document sources:

```html
<link rel="stylesheet" href="./theme-adapter.css" />
<link rel="stylesheet" href="./print.css" />
<script src="./theme-catalog.js"></script>
<body class="doc-document" data-doc-theme="classic-consulting">
```

The A-series document theme sets structure, typography mood, information
density, layout language, narrative rhythm, and print behavior. Brand color,
background, primary visuals, chart skin, and industry assets must still be
adapted to the content topic, brand, industry, audience, and scenario.

## Print Contract

Formal PDF output uses:

```text
content structure -> HTML design source -> local Chrome headless print -> PDF
```

The adapter's `print.css` supplies:

- A4 `@page` rules and separate cover/content page models.
- Print-safe color and explicit background printing.
- 20-22mm live-area behavior without narrowing the page background.
- Pagination rules, `break-inside` guards, and `orphans`/`widows`.
- No ReportLab fallback for formal PAISHU designed documents unless the user
  explicitly changes the renderer after Chrome failure is reported.
