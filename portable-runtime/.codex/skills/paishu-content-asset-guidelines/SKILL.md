---
name: paishu-content-asset-guidelines
description: Apply PAISHU content asset writing and design execution rules. Use when creating, editing, polishing, formatting, or packaging content deliverables such as documents, files, plans, schemes, proposals, reports, PDFs, PPT/decks, Word documents, HTML documents, posters, social cards, articles, speeches, scripts, white papers, briefs, SOPs, tender/policy drafts, and other Office or Creative assets for PAISHU.
---

# PAISHU Content Asset Guidelines

## Purpose

Use this skill as the execution layer for PAISHU content assets. For formal or
near-final HTML / PDF / PPT / Word deliverables, the PAISHU content file design
system is the only file/document output standard. Other themes, templates,
skills, or carrier tools may support implementation but must not replace it as a
parallel standard.

For file outputs, `paishu-content-file-design/references/final-output-rule.md`
is the single output-rule entry. Formal packages keep a design source file, and
delivery formats are selected by user need or the accepted carrier plan. This
means the requested HTML / PDF / DOCX / PPTX / XLSX carrier set may contain one
or multiple delivery files. Do not automatically create historical bundles, and
do not interpret "by user need" as "only one format." Older PDF/Word, HTML
design-source, PPTX hook, and cross-format visual rule files have been absorbed
into the final rule and removed from the active rule path.

It combines:

- Office content generation and visual/file design rules from `references/content-file-design-guidelines.md`;
- the top-level PAISHU content file design system and its A1-A24 document theme adapter when formal HTML / PDF / PPT / Word output is involved;
- article and writing style rules from `references/article-style-writing-guidelines.md`.

The skill is passive by default: use it only when the user asks for a content deliverable, content asset, document, proposal, report, article, deck, card, poster, or similar output. Do not use it for code-only, debugging-only, package maintenance, or routine terminal tasks.

## Required Reference Loading

Before producing final or near-final content:

1. Read `references/article-style-writing-guidelines.md` for writing, structure, tone, facts, title, paragraph, carrier adaptation, and quality gates.
2. If the output has a visual/file carrier such as PDF, PPT, Word, Excel, HTML, poster, card, long image, report page, or deck, also read `references/content-file-design-guidelines.md`. This reference is the PAISHU Office content generation knowledge base v3.0 and is mandatory, not optional.
3. If the current project has `knowledge-retrieval/`, search relevant categories before writing final factual content. If no usable source exists, ask for source material instead of inventing claims.

## Default Execution Rules

- Default writing style: `01 咨询论断体`.
- Default visual flow: first judge topic, brand, industry, audience, and use scenario; then select one of the `A1-A24` document themes from the PAISHU content file design system. Use `A11 经典咨询` as the structure fallback only when no stronger style signal exists, and do not lock it to 米白酒红墨金 when another visual skin fits better.
- The writing style number and document theme number should be aligned when useful, but they are not the same routing layer: writing style controls prose; document theme controls typography, density, layout, and carrier structure; colors, backgrounds, main visuals, and chart skin remain flexible by topic/brand/industry/audience/scenario.
- Before producing PDF / HTML / PPTX / Word, apply the final output rule: state the design source file, user-needed delivery file carriers, document theme, scenario engine, visual skin, colors/background, main visual strategy, chart skin, and cross-format conversion contract. If this packet has not been stated and direction-confirmed, do not start formal design, rendering, or export.
- Facts, data, policies, legal claims, medical/financial claims, company news, prices, cases, and performance claims require source awareness. Mark uncertain claims with `【需核实】`, `【待补充案例】`, or equivalent.
- First screen / opening section must deliver a concrete judgment when the deliverable is analytic, strategic, report-like, or opinion-led.
- For PPT/deck pages: one page, one judgment; title should be a conclusion; body bullets should be short and not prose pasted from an article.
- For standard PPT generation: cover, table-of-contents, section divider, body, and closing pages default to no-text main visuals. Formal PPTX also defaults to a pre-assembly beautification stage plus a realistic image asset plan for the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image` when the user needs a polished deck, unless they explicitly ask for text-only, structure-only, no-image, or minimalist no-image output. Text, data, tables, charts, masks, gradients, translucent overlays, and layout elements must remain editable source layers.
- For PDF/HTML/PPT/card/poster outputs: keep page background, content safe area, and paragraph/card indentation as separate layers.
- For Word/Excel/table outputs: preserve the 22mm document discipline where applicable, use the v3.0 Source Han / Noto CJK font recipes, keep data bodies sortable, and avoid merged cells except in true headers.
- For charts: use conclusion-style titles, remove decorative ink, label values directly when practical, and keep semantic red/yellow/green colors for status judgment rather than ordinary data series.
- For visual PPTX, presentation HTML, and designed PDF outputs selected by the final output rule: use the visual-asset, PPTX visual enrichment, GPT-Image pipeline, and editable-layer rules now built into `$CODEX_HOME/skills/paishu-content-file-design/references/final-output-rule.md` and the document visual design contract; plan page visuals before production and preserve normal text, masks, gradients, and translucent overlays as editable source layers.
- Use PAISHU signature and copyright rules from the references.
- Remove AI traces, placeholders, TODOs, internal notes, version residue, and unresolved comments before delivery.

## Font And Rendering Rules

- Use only Noto / Source Han CJK families specified in the design reference for Chinese content.
- Do not use Japanese Gothic or fonts missing Simplified Chinese glyphs.
- For formal designed PDF output selected by the final output rule, first create the HTML design source file, then render/export the PDF through the local Google Chrome headless print path. Do not use ReportLab as the primary authoring path, and do not silently fall back to WeasyPrint, wkhtmltopdf, Playwright's bundled browser, or another renderer without user approval.
- Preserve full-page backgrounds and 20-22mm content safe areas for print-like documents.

## Forbidden Behaviors

- Do not produce final PAISHU factual content from unsupported generic assumptions when local source material is required.
- Do not invent data, source documents, policies, cases, outcomes, biographies, prices, or technical claims.
- Do not ignore user-specified style numbers.
- Do not use water words, generic AI phrases, or empty summaries.
- Do not treat visual indentation as page background.
- Do not compile or install every small content note as a skill.
- Do not create, select, or claim a separate HTML / PDF / PPT / Word output standard outside the PAISHU content file design system.
- Do not use older PDF/Word, HTML design-source, PPTX hook, cross-format visual, rollout, or memory notes as independent output standards after they have been absorbed into `final-output-rule.md`; deleted old rule paths must not be recreated.
- Do not auto-generate extra delivery file formats outside user need or an accepted carrier plan; design source evidence is required but is not treated as unwanted scope expansion.

## Delivery Checklist

Before final delivery, check:

- Writing style selected from the PAISHU writing style library when prose is involved.
- Document theme selected from the `A1-A24` PAISHU content file design system when visual output is involved.
- HTML / PDF / PPT / Word output used the PAISHU content file design system as the only document-output standard.
- File output used `final-output-rule.md` as the only output-rule entry, preserved a design source file, and selected delivery file formats match user need or the accepted carrier plan.
- Visual skin flexibility checked: colors, background, main visuals, and chart treatment match topic/brand/industry/audience/scenario instead of mechanically using the default palette.
- For HTML / PDF / PPT / Word, the document theme, scenario engine, and visual skin direction was stated and confirmed before design/rendering; `A11 经典咨询` was not treated as a default palette.
- For standard PPT, cover, table-of-contents, section divider, body, and closing pages use no-text main visuals by default, with text/data/charts editable.
- Core judgment appears early.
- Claims are sourced, marked uncertain, or removed.
- Titles and section headings are judgment-bearing where appropriate.
- Carrier-specific adaptation was done for article, report, PPT, speech, social, poster, card, Word, PDF, or HTML.
- Design output uses correct fonts, margins, page background, signature, copyright, and no internal traces.
- Tables and charts follow the PAISHU v3.0 Office rules when present.
