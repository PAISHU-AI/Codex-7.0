# PAISHU 内容文档主题适配器

## Read When

After the top-level `content-file-design-system/` has selected the content file
design direction, and before implementing the HTML/CSS/PDF theme layer for HTML
documents, WeChat article layout HTML, reports, SOPs, methodology documents,
training handouts, PPT/PPTX, Word / DOCX, or PDF output through local Chrome
headless print.

## Owner

Office Expert + Content Expert + Design Expert.

## Update Trigger

The A1-A24 document theme library, document tokens, HTML carrier classes, PDF
print rules, or Chrome-headless export route change.

## Validation

Run `node --check theme-catalog.js`, parse the A1-A24 `themes.json`, inspect
CSS selectors, and export a sample PDF with local Chrome when Chrome is
available.

## Scope Boundary

This adapter is a module inside `content-file-design-system/`. It supports the
only PAISHU HTML / PDF / PPT / Word file-document output standard and cannot be
used as a standalone or parallel standard. It is for content-generation output
only and is unrelated to `光核超级智体`, software UI themes, app settings,
desktop packaging, or local Agent product code.

## Correction Model

Known mistakes to avoid:

- Do not split the catalog into `D01-D10`, `B01-B14`, `T01-T24`, or any other
  visible sub-series.
- Do not ask users to choose a visual theme and then separately choose a base
  style. The only user-facing choice is `A1-A24`.
- Do not treat the old `01-14` base styles as renamed labels. `A11-A24` are full
  document themes with visual language, layout system, color/background
  strategy, main visual strategy, chart skin, and PDF print behavior.

## Execution Rules

The selected A-series document theme controls:

- Structure, argument rhythm, and information hierarchy.
- Typography mood, font family, font weight, spacing, and content density.
- Layout language, including cards, tables, chapter rhythm, diagrams, and
  whitespace.
- Print behavior, including pagination, page density, and PDF-safe background
  handling.

The selected A-series document theme does not lock:

- Brand color override.
- Industry imagery.
- Case-specific main visual.
- Audience-specific tone.

Colors, backgrounds, charts, main visuals, and visual skin must be selected
dynamically from the topic, brand, industry, audience, and usage scenario.

## Preflight Direction Gate

Before generating a formal HTML, PDF, PPT/PPTX, or Word / DOCX file, stop and
present this visual decision package:

```text
本次建议：
- 文档主题：AXX / XX
- 场景引擎：XX
- 视觉皮肤：XX
- 颜色与背景：XX
- 主视觉策略：XX
- 图表皮肤：XX
- 文件载体：HTML / PDF / PPT / Word / 其他
```

Do not start formal design, rendering, or export until the direction is accepted
or the user explicitly asks to proceed without confirmation.

## PPT No-Text Main Visual Rule

Standard PPT generation includes no-text main visuals by default for:

- Cover page.
- Table-of-contents page.
- Section divider page.
- Body page.
- Closing page.

The generated visual carries only background, scene, atmosphere, subject,
space, and visual anchor. Title text, body text, data, tables, charts, masks,
gradients, translucent overlays, and layout elements remain editable layers.

## Theme Catalog

The adapter exposes one unified A-series catalog:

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

A11-A24 keep their old base-style source numbers only as internal metadata in
`themes.json`. That source metadata must not appear as a second user-facing
theme selector.

## Files

```text
content-document-theme-adapter/
  themes.json          # Machine-readable 24-theme catalog
  theme-catalog.js     # Browser/Node-readable catalog global
  theme-adapter.css    # Document tokens and HTML document components
  print.css            # A4 @page, print-safe color, pagination, PDF rules
  example.html         # Standalone preview and Chrome-headless source
```

## HTML Usage

```html
<link rel="stylesheet" href="./theme-adapter.css" />
<link rel="stylesheet" href="./print.css" />
<script src="./theme-catalog.js"></script>
<body class="doc-document" data-doc-theme="classic-consulting">
```

## PDF Route

Formal PDF output should use:

```text
content structure -> HTML design source -> local Chrome headless print -> PDF
```

Use `print.css` for A4 `@page`, print-safe color, background printing,
pagination, and 20-22mm content-safe-area rules. Do not silently fall back to
ReportLab, WeasyPrint, wkhtmltopdf, or another renderer when the task requires
the PAISHU Chrome-headless route.
