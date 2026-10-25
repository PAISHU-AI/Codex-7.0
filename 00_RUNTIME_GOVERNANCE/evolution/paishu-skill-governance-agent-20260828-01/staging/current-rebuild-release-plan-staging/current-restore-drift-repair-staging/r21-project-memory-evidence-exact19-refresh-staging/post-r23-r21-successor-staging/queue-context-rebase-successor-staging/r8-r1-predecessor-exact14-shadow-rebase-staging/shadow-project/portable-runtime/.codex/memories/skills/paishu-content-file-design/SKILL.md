---
name: paishu-content-file-design
description: Apply PAISHU content file design defaults when creating, editing, redesigning, or QA-checking PAISHU PDFs, PPT decks, Word docs, posters, HTML pages, reports, or social cards.
argument-hint: "[path-or-deliverable] [create|edit|qa]"
user-invocable: true
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash
---

# PAISHU Content File Design

## When to use

Use this skill when the task involves a PAISHU-branded polished content deliverable: PDF, PPT, Word document, poster, HTML page, social card, report, proposal, white paper, diagnosis document, or similar artifact.

Do not use this skill as the default for non-PAISHU brands unless the user explicitly expands the scope again.

If the task is a general Office / Creative Route deliverable rather than a PAISHU-branded design task, use `office-creative-paishu-execution-layer` first and only fall back to this skill when the full PAISHU design/file-output defaults are needed.

## Inputs / context to gather

1. Confirm the deliverable is PAISHU-branded.
2. Check whether the user already specified a visual recipe, fonts, attribution, render route, or output format.
3. Identify the main source file or output path from `$ARGUMENTS`.
4. If the task is QA-only, inspect the current rendered output and the source used to generate it.

## Procedure

1. Apply scope and typography defaults.
   - Default brand scope is PAISHU only.
   - Use only `Noto Sans CJK SC`, `Noto Serif CJK SC`, or `Noto Sans Mono CJK SC`.
   - Treat missing Simplified Chinese glyphs as a delivery failure.
2. Choose the style recipe.
   - Before formal design, state and confirm the visual decision package: `文档主题 A1-A24 + 场景引擎 + 视觉皮肤 + 颜色/背景 + 主视觉策略 + 图表皮肤 + 文件载体`.
   - This content-file design system is the single standard for formal or near-final HTML, PDF, PPT/PPTX, and Word/DOCX deliverables. Theme modules/templates are implementation aids, not competing standards.
   - Choose one document theme from `A1 深色控制台`, `A2 苹果磨砂`, `A3 极客量子`, `A4 石墨实验室`, `A5 青玉终端`, `A6 蓝宝网格`, `A7 琥珀指挥`, `A8 纸墨书写`, `A9 星云黑场`, `A10 钛白专业`, `A11 经典咨询`, `A12 现代极简`, `A13 杂志编辑`, `A14 科技系统`, `A15 文人书卷`, `A16 运营执行`, `A17 数据复盘`, `A18 通讯简报`, `A19 轻盈时尚`, `A20 出版现代`, `A21 投融资 IR`, `A22 政企产业`, `A23 品牌发布`, or `A24 培训课程`.
   - If the user did not specify a theme and the content has no stronger signal, use `A11 经典咨询` as a structure/information-density/narrative-rhythm fallback.
   - `A11 经典咨询`: title `Noto Serif CJK SC` weight 900, body `Noto Sans CJK SC` weight 400.
   - The A-series theme controls structure, typography mood, information density, layout language, narrative rhythm, and print behavior only. Select colors, backgrounds, hero visuals, chart treatment, industry assets, and audience tone independently from theme, brand, industry, audience, and use scenario.
   - Do not mechanically equate `A11 经典咨询` with 米白酒红墨金; that is only an optional visual skin when no stronger brand, industry, audience, or scenario signal applies.
   - Use `paishu-content-file-design/references/final-output-rule.md` as the unique active entry for formal or near-final carrier output. Do not read, recreate, or apply superseded output-rule files as parallel standards.
   - Select HTML, PDF, DOCX, PPTX, XLSX, or their combination only from the user request or an accepted carrier plan; never force a historical full bundle.
   - For a `local_editable` HTML page or Web Deck, apply `PAISHU_HTML_EDIT_MODE_V1`: a top toolbar for text editing, local asset replacement, PNG poster, DOCX, MD, PDF, and saving a new HTML, plus a right-side “编辑模式” switch. Keep controls/status/file inputs out of the editable/exported content. Persist replacement assets in the saved offline-openable HTML; each export must retain its requested file type. Do not add this toolbar to `wechat_publish_no_script` delivery HTML.
3. Apply layout and attribution defaults.
   - Preserve about 22mm margins on all sides for document-style deliverables.
   - Default attribution is `PAISHU` for general files and `PAISHU DESIGN` for design files.
   - Use `Copyright © 2026 by PAISHU. All rights reserved.` when a full copyright line is appropriate.
4. Pick the render route.
   - For formal user-facing PDFs, first create and retain an HTML/CSS design source, then render it through local Chrome headless print.
   - On this macOS workstation, use `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` with `--headless=new`, `--no-pdf-header-footer`, a temporary `--user-data-dir`, and `--print-to-pdf`.
   - If local Chrome is unavailable, blocked, or fails, report the failure and ask before using another renderer. Do not silently fall back to ReportLab, wkhtmltopdf, WeasyPrint, or a bundled browser for formal PDFs.
   - Do not directly author formal reports, proposals, manuals, polished business PDFs, or deck PDFs with ReportLab. It remains acceptable only for explicitly requested technical/utility PDF work.
5. Apply the A4 and pagination gate for every formal PDF.
   - Use A4 portrait or A4 landscape, never a browser-long or content-height PDF.
   - A cover may use `@page cover { size: A4; margin: 0; }` and a fixed full-bleed background. Body pages must retain roughly a `20-22mm` live area; do not set body `@page margin:0` merely to make the background bleed.
   - Keep three layers distinct: full-page background, body content frame/live area, and paragraph/card indentation.
   - Prevent avoidable splits: apply `break-inside: avoid` / `page-break-inside: avoid` to chapter cards, quotes, tables, charts, key blocks, and ordinary short paragraphs. Use `widows` and `orphans` where supported.
   - Unless the user explicitly requests a clean/no-header style, give content pages stable running headers and footers with page numbers. The cover may omit them. Keep this repeatable furniture inside the A4 safe region and out of normal body flow; never use a one-time fake in-flow header.
   - When a page background is specified, treat HTML screen and PDF print as separate release gates. For HTML, inspect `1440x1000`, `1365x768`, `430x932`, and `375x812`: viewport/`html`/`body`/document-canvas backgrounds must agree, left/right/bottom coverage must be continuous, and there must be no horizontal overflow. For PDF, raster-check all four corners of every page; body pages retain the approved background and 20-22mm live area (the approved cover color may differ). Any white edge, gray seam, viewport gutter, collapsed layers, overflow, or missing evidence is P1 and blocks release. [ad-hoc note]
   - Before delivery, run `pdfinfo` to check A4 dimensions and page count, then raster-inspect the cover plus representative opening, middle, and ending pages for white margins, viewer-seam splits, broken cards, and safe-area regressions.
6. Build native carriers from the shared design source.
   - Keep one shared content source and document visual design contract. Default design source is HTML; it can also be a requested delivery artifact.
   - Treat HTML as semantic mobile/web reading and the validated PDF print source, not as a universal DOCX/PPTX layout master.
   - Build DOCX with native Word styles, headings, paragraphs, tables, headers/footers, page numbers, pagination controls, and extractable text.
   - Build PPTX as an independent editable deck. Before production, freeze `pptx_layout_specification`: default 16:9 (`13.333 x 7.5 in` / `1920 x 1080`), cover/contents/section/body/closing page types, header/footer outside the live body, 5%-7% safe zone, CJK-complete type rules, theme/color system, editable layers, and all-slide QA. Change canvas only when the user or delivery scene requires it.
7. Handle WeasyPrint carefully when used.
   - Use fixed-size cover containers for full-page backgrounds.
   - Use continuous flow containers for content pages.
   - Avoid fixed-height content pages combined with `break-inside: avoid` if blank pages appear.
8. Remove internal traces before delivery.
   - Delete version tags, TODOs, AP/FP identifiers, internal comments, and revision leftovers.
9. Report delivery QA.
   - State fonts and weights used.
   - State the style recipe number.
   - State the PDF/render route.
   - Confirm glyph/raster checks for characters such as `业`, `务`, `红`, `势`, `换`, `级`, `验证`, `飞轮`.
   - Confirm the 22mm margin check and blank-page check.
   - Confirm attribution/copyright and trace-removal checks.
   - For standard PPT/deck creation, ensure cover, agenda, section, body, and closing pages each have a no-text hero visual; regular text, tables, charts, data, masks, and layout stay editable layers. Skip only for an explicit text-only, outline-only, minimalist, or no-image request.

## Efficiency plan

1. Confirm PAISHU scope before doing any visual work; if the brand scope is different, stop and switch to the correct system.
2. Decide the A1-A24 document theme, scenario engine, visual skin, color/background, hero-visual strategy, chart skin, and carrier before building; do not reuse `A11 经典咨询` mechanically.
3. For a formal package, decide the requested carrier set early. Preserve the design source, then plan native DOCX/PPTX builds rather than conversion/screenshot shortcuts.
4. For a formal PDF, decide the HTML-source and local-Chrome route early; stop and request approval if Chrome cannot render it.
5. For QA runs, inspect only a few representative pages first: cover, a dense body page, and the final page.

## Pitfalls and fixes

- Symptom: Simplified Chinese glyphs are missing.
  - Likely cause: unsupported or wrong font family.
  - Fix: switch to the allowed Noto CJK SC families and rerender.
- Symptom: PDF generation drifts into low-fidelity manual drawing.
  - Likely cause: the HTML design-source/local-Chrome route was skipped.
  - Fix: create the HTML source and render with local Chrome headless print; ask before any alternative renderer for a formal deliverable.
- Symptom: DOCX or PPTX is a converted HTML/PDF page or screenshot.
  - Likely cause: the design source was treated as a universal layout master.
  - Fix: preserve the shared content/visual contract but rebuild the carrier natively; freeze `pptx_layout_specification` before deck production.
- Symptom: delivery uses a legacy rule file or always emits the same file bundle.
  - Likely cause: superseded standards or historical delivery habits remain active.
  - Fix: use only `final-output-rule.md` and select carrier files from the user request or accepted carrier plan.
- Symptom: every deliverable looks like the same 米白酒红墨金 consulting template.
  - Likely cause: a base style number was incorrectly treated as a locked visual skin.
  - Fix: retain the selected structure/style number, then independently choose colors, backgrounds, visuals, and chart treatment from the actual brief.
- Symptom: blank pages appear in WeasyPrint output.
  - Likely cause: fixed-height page containers plus `break-inside: avoid`.
  - Fix: use flow-based content pages and keep fixed sizing only for covers.
- Symptom: background is full-bleed but body content crosses a PDF viewer seam or loses its safe area.
  - Likely cause: body `@page margin:0` conflated page background with content margin.
  - Fix: use full-page background with `20-22mm` body margins; reserve `margin:0` for a cover only, then rerender and inspect representative pages.
- Symptom: PDF appears correct but HTML exposes a viewport gutter, white edge, gray seam, or horizontal overflow.
  - Likely cause: HTML screen background coverage was assumed from print CSS, or background/live-area/indentation layers were collapsed.
  - Fix: perform the four viewport checks and compare computed `html`, `body`, and document-canvas backgrounds; fix and recheck both HTML and every PDF page corner before release. [ad-hoc note]
- Symptom: external file still contains internal workflow residue.
  - Likely cause: trace-removal QA was skipped.
  - Fix: explicitly scan for version tags, TODOs, AP/FP identifiers, internal comments, and revision leftovers.

## Verification checklist

1. The deliverable is PAISHU-branded or the user explicitly expanded the scope.
2. Fonts are limited to the allowed Noto CJK SC families.
3. The selected style recipe is stated; default is `A11 经典咨询` if unspecified.
4. Margins are about 22mm on all sides for document-style outputs.
5. The render route is stated and matches the actual implementation.
6. PDF is A4 portrait/landscape; `pdfinfo` and cover/first-content/middle/final-page raster checks confirm pagination, full-bleed background, safe area, running header/footer presence, correct page numbers, and no duplicate/colliding furniture.
7. When a specified page background applies, separate HTML viewport evidence covers all four required sizes and PDF raster evidence covers every page corner; no P1 background-coverage defect remains. [ad-hoc note]
8. Glyph/raster checks passed on representative pages.
9. No internal traces remain in the external deliverable.
10. Formal package retains a design source, contains only the requested/accepted carriers, and each DOCX/PPTX carrier is natively editable rather than a rendered-page conversion.
