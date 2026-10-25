# Content Asset Production Style

| Field | Value |
|---|---|
| Status | Active |
| Version | 1.6 |
| Owner | 任务入口与路由专家刘亦菲 + 运行时治理专家吉恩·金 |
| Last Updated | 2026-08-06 |

## Purpose

Make PAISHU content writing and file-design instructions passively trigger whenever Codex creates substantial content assets.

This is a global executable user preference. It should apply across projects unless a higher-priority project rule or user instruction overrides it.

## Trigger Conditions

Read before producing, editing, polishing, formatting, or packaging any final or near-final content asset, including:

- documents, files, plans, schemes, proposals, reports, strategy memos, white papers;
- PDF, PPT/deck, Word, Excel, HTML, poster, social card, long image, article, newsletter;
- speech, script, brief, SOP, FAQ, tender/policy/legal-style draft;
- brand, product, case, people, research, ecommerce, event, culture, or IP content;
- any request where the user asks to "生成文档", "生成文件", "写方案", "做报告", "写文章", "做 PPT", "出海报", "做卡片", or similar content deliverables.
- operations-growth-commander style operations plans, marketing operations plans, campaign execution plans, business growth plans, and similar formal proposal packages.

Do not trigger for code-only implementation, debugging, dependency installation, terminal checks, Git operations, package maintenance, or purely mechanical file moves unless the output itself is a content deliverable.

## Behavior Rules

- Route to the professional skill `paishu-content-asset-guidelines` before final content production.
- Apply the PAISHU writing guide for text structure, style number, title, headings, facts, evidence, carrier adaptation, water-word removal, signature, copyright, and trace cleanup.
- Apply the PAISHU content file design system when the output has a visual/file carrier: PDF, PPT, Word, Excel, HTML, poster, card, report page, handout, chart/table workbook, or similar. For formal or near-final HTML / PDF / PPT / Word output, this system is the only file/document output standard. Other themes, templates, skills, or carrier tools may support implementation but must not replace it as a parallel standard. The system merges the v3.0 content file design guide with the A1-A24 content document theme adapter.
- The single authoritative output rule is `paishu-content-file-design/references/final-output-rule.md`. It absorbs the old HTML design-source rule, PDF / Word default-layout rule, PPTX hook, cross-format visual methodology, and historical memory notes. Old rule files must be removed from the active read path; their useful details now live inside the final rule, and historical evidence must not be used as an execution standard.
- Treat the system's core iron rules as mandatory: Source Han / Noto CJK font family only unless explicitly overridden with verified CJK completeness, zero missing glyphs, mandatory `A1-A24` document theme selection before formal HTML / PDF / PPT / Word production, 20-22mm document safe area for document carriers, fixed 16:9 standard size for PPTX/PPT unless the user explicitly requests another size, separated page background/live area/indentation layers, PAISHU signature/copyright, trace cleanup, consistency before novelty, reduction before addition, and conclusion-first information capture.
- Output file formats are decided by user need. "Formats" means the actual delivery carrier set such as HTML, PDF, Word / DOCX, PPTX / PPT, XLSX, or a requested combination like HTML + PDF, HTML + PDF + DOCX, or HTML + PDF + PPTX. Do not automatically expand a task into HTML / PDF / DOCX / PPTX, a three-piece package, or any historical carrier bundle unless the user requests it or the carrier plan has a clear task reason; also do not interpret "by user need" as "only one format." Formal file packages must preserve a design source file. For formal external PDF and Word / DOCX outputs that are actually selected, use the PDF/DOCX details now built into `paishu-content-file-design/references/final-output-rule.md`: A4, full-page background, 20-22mm safe area, stable body-page running header/footer, footer-left `Copyright © 2026 by PAISHU. All rights reserved.`, footer-right page number, no technical labels, no in-flow fake headers/footers, no body copyright paragraph, CJK-complete fonts, pagination protection, trace cleanup, and PDF/Word layout QA.
- For formal HTML / PDF / DOCX / PPTX packages, treat cross-format conversion as a native carrier contract, not a one-file-to-many-file shortcut. The carriers must share one content source, one design source, and one frozen visual/semantic contract, but each output must be rebuilt under its own rules: HTML for semantic mobile/web reading or design source, PDF from a validated print source as a fixed reading/printing artifact, DOCX with native Word styles and pagination, and PPTX as an independent editable deck. HTML may be the PDF print source or a reading/design source; it must not become the universal layout master for DOCX or PPTX. When PPTX/PPT is requested, freeze `pptx_layout_specification`: fixed 16:9 default size, cover / table-of-contents / section-divider / body / closing page types, slide header-footer layer, body live area, title rules, font rules, font-size ranges, color system, theme skin, and all-slide QA. When polished PPTX/PPT is requested, also freeze `pptx_visual_enrichment`: pre-assembly beautification stage, realistic image asset budget for `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`, governed image pipeline, image slots, no-text image policy, editable-layer boundary, factual boundary, and all-slide QA.
- Do not lock formal file generation to guochao, 米白酒红墨金, consulting style, or any other single visual skin. Choose the A-series document theme, scenario engine, visual skin, colors/background, main visual strategy, and chart skin from the current topic, brand, industry, audience, and use scenario. The theme DNA should carry across files, while carrier-specific typography, pagination, interaction, editability, and QA rules remain native.
- Default writing style for prose remains `01 咨询论断体` when the user gives no prose style, but visual/file output must not default straight to `A11 经典咨询`. First judge topic, brand, industry, audience, and use scenario, then select one of the `A1-A24` document themes.
- `A11 经典咨询` is only a structure / information-density / narrative-rhythm fallback. It does not lock colors, background, main visuals, chart skin, or the 米白酒红墨金 palette for general visual carriers. For formal external PDF and Word / DOCX outputs, the final output rule supplies the absorbed carrier details; the current task decides whether those carriers are produced and which visual skin is selected.
- Before producing PDF / HTML / PPTX / Word, explicitly state and confirm the visual direction packet: design source file, requested delivery file formats, document theme, scenario engine, visual skin, colors/background, main visual strategy, chart skin, and carrier layout specification. For PPTX/PPT, the packet must also state fixed 16:9 size, five standard page types, and `pptx_visual_enrichment` when a polished deck is requested. If this packet has not been stated and direction-confirmed, do not start formal design, rendering, or export.
- Keep writing style number and A-series document theme aligned only when useful; do not force document theme `A11` just because prose defaults to `01 咨询论断体`.
- Before final factual Office / Creative output, check `knowledge-retrieval/` when present. If relevant local knowledge is missing, ask for source material instead of inventing claims.
- If the user asks for brainstorming, outline, checklist, translation, proofreading, or mechanical formatting and supplies all source content, this rule can run in a lighter form.
- When facts are uncertain, mark them explicitly rather than smoothing over the gap.
- For formal files, plans, proposals, reports, PPT/decks, articles, and public-facing content, use data as proof for the argument rather than decoration or page filler. Key business judgments should have necessary data support when available: problem existence, opportunity size, option comparison, priority, risk, cost/benefit, assumptions, and expected effect. Do not force data into every sentence, method paragraph, workflow description, value proposition, or narrative transition.
- Keep data sparse and high-signal: prefer a small number of relevant figures, comparisons, trends, ranges, or source-backed facts that materially strengthen the conclusion. If reliable data is unavailable, mark `待补充数据`, `需核实来源`, or state that the point is based on logic / experience rather than verified data. Never invent ROI, percentages, saved hours, market size, platform rules, case results, user quotes, or performance claims.

## Formal Operations Plan Four-Piece Execution Queue

For formal operations-plan package deliverables, instantiate this as an execution queue, not a passive checklist. This queue applies to operations plans, marketing operations plans, campaign execution plans, business growth plans, and similar proposal / handoff packages where the user expects files.

This queue does not replace the locked PPT Trio implementation workflow and does not apply to ordinary PPT / PDF / HTML deck tasks. The PPT Trio rule is a subordinate deck-production chain under the PAISHU content file design system, not a parallel file/document output standard. For HTML-to-editable-PPTX conversion, `html-to-editable-pptx` is only a Q2 conversion helper when a finished slide HTML source exists; it is not a four-piece package producer.

Unless the user explicitly says "仅要草稿", "不出文件", "演练 only", "不要文件", or equivalent, execute the queue in order and report any skipped item with a reason:

1. `Q1 HTML operations plan`: create the canonical designed HTML source, including the full narrative, visual system, page structure, and data tables.
2. `Q2 PPTX slideshow`: derive the slide deck from the stable HTML narrative / deck source and keep the locked PPT Trio workflow in force. Use `html-to-editable-pptx` only when converting an existing slide HTML deck into editable PPTX.
3. `Q3 XLSX operations budget / quotation sheet`: create the budget/quotation workbook from the same scope, assumptions, line items, totals, and version as the plan.
4. `Q4 PDF operations plan`: export the final approved HTML version, or run a dedicated design pipeline when PDF needs print/submission-specific treatment.

Queue rules:

- Treat Q1 as the source-of-truth artifact for narrative, data, version, and visual system unless the user provides another approved source.
- Do not ask whether to produce the four files when the task is a formal operations-plan deliverable; the default is to run the queue.
- Do not stop after Q1, Q2, or Q3 unless the user explicitly downgrades scope or a required source-data blocker is reported.
- If budget inputs are incomplete but the plan scope clearly includes budget / quotation, create Q3 as a draft workbook with stated assumptions, editable line items, and clearly marked fields that need user confirmation instead of silently omitting the workbook. Do not invent unsupported amounts.
- If the request has no budget / quotation basis at all, mark Q3 as blocked and ask for pricing, scope, or costing inputs rather than fabricating a workbook.
- If the task is only a strategy rehearsal, outline, or internal draft, state the lighter output mode before executing and mark Q2-Q4 as intentionally skipped.

## Formal Visual Pipeline

For formal or customer-facing HTML / PDF / PPT / Word deliverables, including operations-plan packages and standard PPT generation, visual quality is a delivery requirement, not decoration. Keep the content complete, but do not release plain, flat, block-stacked, or low-design files.

Apply this five-step pipeline for formal proposal-grade output:

1. Generate no-text visual backgrounds through the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image` for each page type: cover, table of contents, section divider, body, and closing page.
2. Inject the real page copy, data, tables, and charts on top of the no-text visual base as editable layers; add auxiliary visuals from that image surface when useful.
3. Execute professional typography, hierarchy, grid, whitespace, and image/text layout.
4. Add gradients, masks, translucent overlays, and edge-softening layers to avoid pasted-on collage effects.
5. Export final HTML / PDF / PPT / Word files only after the first four steps are complete and inspected.

Standard PPT generation defaults to no-text main visuals for all five page types: cover page, table-of-contents page, section divider page, body page, and closing page. Normal text, data, tables, charts, masks, gradients, translucent overlays, and layout elements must remain editable source layers rather than being baked into a full-page screenshot.

Chapter divider pages and closing pages must not lazily reuse the same background with only text swapped. Each page type needs an appropriate no-text visual design. For ordinary internal drafts, the pipeline may be downgraded to a unified visual system plus key-page no-text backgrounds plus professional body-page layout, but the downgrade must be explicit.

## Source Files

Canonical installed skill references:

- `$CODEX_HOME/skills/paishu-content-asset-guidelines/references/content-file-design-guidelines.md`
- `$CODEX_HOME/skills/paishu-content-asset-guidelines/references/article-style-writing-guidelines.md`

Packaged source references:

- `skills/paishu-content-asset-guidelines/references/content-file-design-guidelines.md`
- `skills/paishu-content-asset-guidelines/references/article-style-writing-guidelines.md`

## Forbidden Behaviors

- Do not wait for the user to remind you to apply these rules when the task is a content asset.
- Do not produce final user-specific content from generic assumptions when source material is required.
- Do not ignore the PAISHU font and page-background rules for designed documents.
- Do not ignore the PAISHU v3.0 Word, Excel, chart, data-visualization, contrast, font-weight-binding, and shipment self-check rules when those carriers are involved.
- Do not use unsupported data, policy, legal, medical, financial, company, price, or case claims.
- Do not turn formal content into number stacking: avoid filling pages with loosely related metrics when a few proof points plus clear logic are stronger.
- Do not leave AI phrases, placeholders, TODOs, internal notes, or version residue in final deliverables.
- Do not apply this rule to unrelated coding tasks just because the word "document" appears in code comments or docs tooling.
- Do not apply the four-piece operations-plan queue to ordinary deck-only PPT / PDF / HTML tasks; those remain governed by the PPT Trio implementation rule under the PAISHU content file design system.
- Do not treat the four-piece operations-plan requirement as an optional checklist; for formal operations-plan packages it is an execution queue.
- Do not deliver only HTML/PPTX/PDF and forget the XLSX quote/budget workbook unless the user explicitly removed it or Q3 is blocked for missing budget / quotation inputs.
- Do not treat `html-to-editable-pptx` as a four-piece producer; it is only an editable PPTX conversion helper for existing slide HTML.
- Do not skip the no-text visual background step or the gradient / mask / translucent-overlay step for formal HTML / PDF / PPT / Word operations-plan deliverables.
- Do not skip the standard PPT no-text main visual rule for cover, table-of-contents, section divider, body, and closing pages unless the user explicitly requests a structure draft, pure-text draft, or no-image version.
- Do not skip `pptx_visual_enrichment` for polished formal PPTX/PPT. Deck visuals must go through `gpt-image-ppt-expert -> gpt-image-visual-engine -> system-built-in-gpt-image-surface`, whose provenance is `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`; no external generator, Gamma image generation, SVG, HTML/CSS, Canvas, Python rendering, or screenshots can substitute for its output.
- Do not treat correct content as sufficient when the visual layer is flat, plain, or visibly pasted together.
- Do not expose the old `01-14` base visual layer as a second user-facing theme selector; use the unified `A1-A24` document theme catalog.
- Do not create, select, or claim a separate HTML / PDF / PPT / Word output standard outside the PAISHU content file design system.
- Do not use old PDF / Word, HTML design-source, PPTX hook, cross-format visual, rollout, or memory notes as independent output standards after they have been absorbed into `final-output-rule.md`.
- Do not automatically produce all formats. Output HTML, PDF, DOCX, PPTX, XLSX, Markdown, image, or other carriers only when the user requests them or the accepted carrier plan justifies them.
- Do not claim a format conversion is complete merely because the visible theme survived. Word/DOCX and PPTX must not inherit broken layout, font fallback, flattened text, screenshots, page seams, or non-native structure from the HTML/PDF source.
- Do not treat 国潮、米白酒红墨金、A11 顾问报告, or any previous successful style as the default skin for every future file package.

## Output / Acceptance Checks

- The content asset used a PAISHU style route or an explicit user override.
- Visual deliverables used the PAISHU content file design guide.
- Office/table/chart deliverables used the PAISHU v3.0 Office content generation and file-design rules.
- Factual content is source-grounded or marked as requiring confirmation.
- Key judgments use necessary data proof when available, while non-critical narrative avoids unnecessary numeric clutter.
- Final content has no obvious AI traces, placeholders, or internal notes.
- Project/local knowledge was checked when relevant and available.
- The content file design system selected one A-series document theme when a formal visual/file carrier was involved.
- Formal or near-final HTML / PDF / PPT / Word output used the PAISHU content file design system as the only document-output standard.
- Formal or near-final file output used `final-output-rule.md` as the only output-rule entry; old carrier rule files were not read or recreated.
- Requested delivery output formats match user need or the accepted carrier plan; no fixed historical bundle was generated by default, and "by user need" was not misread as single-format output.
- A design source file was preserved and linked to the requested delivery formats.
- Polished PPTX/PPT work froze `pptx_visual_enrichment`, preserved editable text/data/layout layers, and used the governed PPT image path with `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image` only when generating visual assets.
- Formal operations-plan package work reports the queue state for Q1 HTML, Q2 PPTX, Q3 XLSX, and Q4 PDF: produced, skipped by explicit downgrade, or blocked with reason.
- Formal HTML / PDF / PPT / Word work confirms the five-step visual pipeline or an explicit user-approved downgrade.
- Standard PPT work confirms fixed 16:9 size, cover / table-of-contents / section-divider / body / closing page types, header-footer layer, body live area, title/font/font-size/color/theme rules, no-text main visuals when appropriate, and text/data/charts preserved as editable layers.
- Multi-carrier HTML / PDF / DOCX / PPTX packages confirm one content source, one design source, one frozen visual/semantic contract, carrier-native generation, no HTML-as-universal-layout-master behavior, and carrier-specific QA for every requested file.

## Related Profile Entries

- CONTENT-001
- CONTENT-002
- CONTENT-005

## Change Log

| Date | Change | Evidence |
|---|---|---|
| 2026-08-30 | Replaced the retired duplicate Q2 HTML-to-PPTX helper reference with the retained canonical `html-to-editable-pptx` converter before exact Portable/Live Skill deletion. | User explicitly requested deletion of the duplicate converter; file/template comparison and active route review confirmed `html-to-editable-pptx` is retained. |
| 2026-08-06 | Added the data-as-proof rule: data should support important judgments in files and content without turning every paragraph into numeric clutter; missing reliable data must be marked rather than invented. | User explicitly said future files and content should include argued data, but not require data everywhere or produce pages full of numbers. |
| 2026-07-28 | Tightened PPTX/PPT into a standard layout requirement: fixed 16:9 default size, five required page types, slide header/footer, body live area, title/font/font-size/color/theme rules, and all-slide QA must be frozen before generation. | User explicitly asked that PPTX layout become more standard, including cover, directory, chapter, body, ending pages, fixed 16:9 size, and PDF-like header/footer/body/title/font/size/color/theme rules. |
| 2026-07-28 | Promoted `final-output-rule.md` as the unique output-rule entry; absorbed older PDF/Word, HTML design-source, PPTX hook, cross-format visual, and memory-derived format rules into the final rule, then removed old rule files from the active read path. Output delivery formats are selected by user need, while a design source file is always preserved for formal packages. | User explicitly requested that original PDF/Word/HTML/PPTX rules be absorbed into the new rule, the new rule become the only output rule, old rules be cleared, and output formats mean requested HTML/PDF/Word/PPTX combinations rather than a single-format default. |
| 2026-07-28 | Added the mandatory cross-format native carrier contract for HTML / PDF / DOCX / PPTX packages: shared content and visual contract, carrier-native generation, HTML not as the DOCX/PPTX layout master, and no fixed guochao or single-skin default. | User explicitly confirmed the rule and asked to write it into global preferences, long memory, and contract protocols. |
| 2026-07-25 | Declared the PAISHU content file design system as the only file/document output standard for formal or near-final HTML / PDF / PPT / Word deliverables. | User explicitly said: “内容文件设计规范系统，作为html、PDF、PPT、word唯一一个文件文档输出标准规范系统”. |
| 2026-07-25 | Merged PAISHU content file design rules with the content document theme adapter into the top-level PAISHU content file design system; visual/file output now uses unified `A1-A24` document themes instead of the old `01-14` base visual selector. | User explicitly asked to combine “PAISHU内容文件设计规范” and the document theme adapter into a “内容文件设计规范系统”. |
| 2026-07-10 | Tightened the operations-plan four-piece rule into a scoped package queue: Q1 HTML, Q2 PPTX, Q3 XLSX, Q4 PDF, with deck-only and HTML-to-PPTX conversion boundaries. | User asked to re-audit whether the four-piece rule was wrong; review found the rule needed sharper queue order and scope boundaries. |
| 2026-07-09 | Added formal operations-plan four-piece delivery queue and proposal-grade visual pipeline; this legacy entry is superseded by the 2026-07-25 unique `HTML / PDF / PPT / Word` content file design system authority above. | User approved upgrading the old operations plan three-piece default by adding PDF and a five-step visual quality standard. |
| 2026-07-07 | Created passive trigger for PAISHU content asset writing and design instructions. | User explicitly asked the two instruction files to install, enter long memory, and trigger automatically for documents, files, plans, and other content assets. |
