---
name: paishu-content-file-design
description: PAISHU content file design and delivery standard. Use when creating, editing, redesigning, or QA-checking PAISHU PDFs, PPT decks, Web Decks (网页版翻页 PPTX), Word documents, posters, HTML pages, social cards, reports, proposals, white papers, diagnosis documents, or other polished content deliverables that need PAISHU typography, layout, color, rendering, attribution, or final delivery checks.
---

# PAISHU Content File Design

## Core Rule

For PAISHU content deliverables, apply the PAISHU content file design system
unless the user gives a newer explicit instruction for the current task. For
formal or near-final HTML / Web Deck / PDF / PPT / Word output, this system is the only
file/document output standard; other themes, templates, skills, or carrier tools
may support implementation but must not replace it as a parallel standard.

Read [references/final-output-rule.md](references/final-output-rule.md) before producing, converting, exporting, or revising any formal or near-final user-facing file. It is the single authoritative output rule: every formal package keeps a design source file, delivery formats are selected from the user's requested HTML / Web Deck / PDF / DOCX / PPTX / XLSX carrier set, requested carriers share one content source and visual/semantic contract, and each carrier is generated natively. **Every PPTX/PPT delivery is a mandatory pair: native editable PPTX plus Web Deck (`web_deck`).** `local_editable` HTML embeds `PAISHU_HTML_EDIT_MODE_V1`, now defined as the complete top toolbar module with text editing, asset replacement, poster PNG, Word DOCX, Markdown, PDF, and new-HTML export; an explicitly frozen `wechat_publish_no_script` carrier is the narrow exception for directly publishable WeChat HTML and must remain script-free. The old PDF/Word default, HTML design-source, PPTX hook, text-only HTML edit rule, and cross-format visual rule files have been absorbed and removed from the active rule path.

For standalone `local_editable` content HTML and Web Deck work, also read [references/html-editable-delivery-contract.md](references/html-editable-delivery-contract.md). Its runtime revision 2 keeps the compatibility marker `PAISHU_HTML_EDIT_MODE_V1` but corrects the browser contract: one edit switch, exactly six top-level actions, a real OOXML/DOCX ZIP, a real jsPDF output, PNG/PDF/DOCX signature checks, bounded media replacement with recovery, and a hash-verified offline vendor bundle. Do not inject this editor into ordinary Web Apps, product-site source, email HTML, third-party pages, CSP-script-blocked pages, or `wechat_publish_no_script` output.

For formal or near-final HTML, PPTX, and PDF generation, automatically trigger
the PAISHU Kimi-first carrier route decision and adapter preflight: Codex first
grounds local knowledge, then `kimi-cli-adapter` calls Kimi K3 to generate the
first-pass carrier source package through a redacted prompt envelope only when
current-task external send is approved. Call the adapter with the matching
`--formal-carrier html|pptx|pdf` flag; unless explicitly overridden, the Kimi
carrier generation run defaults to Kimi model
`K3-256k` and requested thinking `high`. Current Kimi CLI exposes `--model` but
may not expose a thinking flag, so thinking can be carried in the prompt
envelope and manifest instead of an unsupported CLI argument. Codex/PAISHU then
materializes, reconciles, and verifies the native files locally. If Kimi is
missing, unauthenticated, out of token/quota, blocked, returns a clear provider
error, or is not approved for external send, immediately continue with
Codex/PAISHU local generation and record the fallback including
`selected_model`, `selected_thinking`, and
`thinking_delivery` when a Kimi run was attempted. Do not keep sending Kimi
prompts merely to reach 3 attempts; three attempts are only an explicit
transient-retry ceiling.

The Kimi-first rule also applies when an HTML/PPTX/PDF carrier generation run is
delegated to a sub-agent, AgentSwarm, cluster-agent, or background-agent worker:
the worker inherits `K3-256k`, requested thinking `high`, the same
external-send gate, and the same fallback rules. The Kimi prompt envelope may
include the complete approved visual plan: layout, typography, font families,
font sizes, color palette, spacing grid, PPTX layout specification, document
visual design contract, motion/static fallback contract, and PAISHU-ppt visual
rules. This is only a prompt-envelope allowance; Kimi must not read local files
directly. For PPT/deck visuals, treat the output as guizang-ppt-equivalent in
visual capability semantics only. The actual chain is PAISHU-ppt plus PAISHU
visual plans plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local
materialization and QA; do not claim `guizang-ppt` was called, used as owner,
or used as execution evidence.

Read [references/design-spec.md](references/design-spec.md) and [references/ui-content-layout-practical-standard.md](references/ui-content-layout-practical-standard.md) before producing or revising the deliverable when the task involves final visual files, PDF rendering, typography, layout, data tables, charts, rich text, Office formatting, or delivery QA. `design-spec.md` is the v4.0 PAISHU index and conflict-resolution layer; `ui-content-layout-practical-standard.md` is the current replacement/correction source for visual aesthetics and content layout details. Before implementing any formal or near-final HTML, PDF, DOCX, or PPTX, also read and freeze [references/document-visual-design-contract.md](references/document-visual-design-contract.md). Do not read deleted old rule files or recreate them as annexes.

## Workflow

1. Classify the deliverable: PDF, PPTX / PPT, Web Deck（网页版翻页 PPTX）, Word, poster, HTML, social card, report, proposal, white paper, diagnosis document, or other content file.
   - Always keep a design source file for formal packages. Generate the delivery file formats the user requests or that the carrier plan justifies. Do not automatically expand a task into HTML / Web Deck / PDF / DOCX / PPTX because a historical rule once used that combination, and do not interpret "by user need" as "only one format."
2. Select the document theme and visual skin:
   - If the user gives an A-series document theme number, use it.
   - If unspecified, first judge topic, brand, industry, audience, and use scenario. Use `A11 顾问报告` only as the structure fallback when no stronger style signal exists.
   - Use the unified A-series catalog in the PAISHU content file design system: `A1-A24`.
   - The document theme controls structure, typography mood, information density, layout language, narrative rhythm, and print behavior. It does not lock colors, backgrounds, main visuals, chart skin, or industry assets; select those dynamically from the topic/brand/industry/audience/scenario.
3. Freeze the mandatory document visual design contract before implementation. It must bind the final output rule authority, visual direction, cross-format conversion contract, typography/layout specification, HTML edit-mode specification, PPTX standard layout specification when PPTX is requested, PPTX visual enrichment when PPTX is requested, page archetypes, layout system, density and whitespace budgets, title line-break locks, text safe zones, visual metaphors/assets, editable layers, carrier mappings, per-page QA, quality target, and zero-hard-failure release rule. Release evidence must use `paishu-content-file-design/carrier-visual-evidence-v2` and must be generated from real ordinary artifacts and real per-page renders, never from declarations alone.
   - For formal HTML / PDF / DOCX / PPTX packages, "smooth conversion" means the carriers share one content source and visual contract, then each carrier is generated under its own native file rules. HTML may be the PDF print source or mobile reading source, but it is not a universal layout master for DOCX or PPTX.
   - The contract must state that the final output rule is the only authority, legacy rules have been absorbed, old rule files have been removed from the active rule path, a design source is required, output formats follow user need, and no parallel format standard is active.
   - Do not lock the visual skin to guochao, consulting beige, or any single theme. Select document theme, scenario engine, visual skin, colors/background, visual assets, and chart skin from the current topic, brand, industry, audience, and use scenario.
4. Use only these font families unless the user explicitly overrides with a verified CJK-complete font:
   - `Noto Sans CJK SC`
   - `Noto Serif CJK SC`
   - `Noto Sans Mono CJK SC`
5. Treat missing Simplified Chinese glyphs as a hard failure. Do not use Japanese Gothic fonts or fonts with incomplete Simplified Chinese coverage.
6. Bind real Source Han / Noto CJK font weights; do not trust a CSS or Office `font-weight`/bold button unless the target renderer actually selects the intended static or variable weight.
7. Keep page background, live area/content safe area, and paragraph/card indentation as three independent layers. Preserve a 20–22mm document-style content safe area unless the format genuinely requires a different edge treatment; a full-page background must not be narrowed by that safe area or by a paragraph/card indent.
8. For formal external PDF and Word outputs, apply the absorbed PDF/DOCX details now written in [references/final-output-rule.md](references/final-output-rule.md): A4 or specified paper, full-page background, 20–22mm safe area, stable body-page running header/footer, footer-left copyright, footer-right page number, no technical header labels, no in-flow fake headers/footers, CJK-complete fonts, pagination protection, trace cleanup, and rendering/layout QA.
9. Use PAISHU attribution:
   - General deliverables: `PAISHU`
   - Design deliverables: `PAISHU DESIGN`
   - Full copyright line when appropriate: `Copyright © 2026 by PAISHU. All rights reserved.`
10. Remove internal traces before delivery: version labels, TODOs, AP/FP identifiers, internal comments, and revision leftovers.
11. For Excel and tabular assets, keep data areas sortable: freeze headers, use consistent number/date formats, avoid merged cells in the data body, and limit conditional formats.
12. For charts, use conclusion-style titles, the current practical standard's color discipline, direct data labels, and no 3D effects or decorative grid clutter.
13. For premium visual outputs, plan a dedicated visual asset for every page and follow the page-type, cutout, editable-overlay, and render-check rules now absorbed into [references/final-output-rule.md](references/final-output-rule.md) and the document visual design contract.
14. For standard PPT/PPTX generation, use fixed 16:9 wide-screen size by default, define the five standard page types (cover, table of contents, section divider, body, closing), freeze the slide header/footer layer, body live area, title rules, font rules, font-size ranges, color system, theme skin, and PPTX visual enrichment before building. Every PPTX/PPT delivery must also ship the matching `web_deck` Web Deck; it uses the same content and visual contract but remains a browser-native, editable HTML presentation. Formal PPTX defaults to a pre-assembly beautification stage plus a realistic GPT-Image-2 visual asset plan unless the user explicitly asks for text-only, structure-only, no-image, or minimalist no-image output. Use no-text main visuals by default when appropriate; route image generation only through `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`, and keep title text, body text, data, tables, charts, masks, gradients, translucent overlays, and layout elements editable.

## Mandatory Document Visual Design Contract

The contract is a release gate, not an optional design note. Keep `paishu-content-file-design` as the sole Skill owner; generic software-UI Skills must not become a parallel owner or output standard.

Before writing carrier files:

1. Freeze one `paishu-content-file-design/document-visual-design-contract-v1` packet.
2. Run `validate-design <packet.json>` before implementation. This stage validates the frozen direction, page system, budgets, title locks, safe zones, assets, editable layers, and carrier mappings without pretending post-export evidence already exists.
3. After rendering/export, append computed artifact hashes, carrier-native all-page render evidence, observed title lines, independent producer/reviewer run IDs, P0/P1/P2 findings, six-dimension page scores, and the B+ `artifact-manifest-v1` / `qa-evidence-v1` / `delivery-package-v1` receipt hashes, then run `validate-release <packet.json>`.
4. Block implementation or release when theme variants differ only by color, whitespace exceeds its approved intent/budget, titles reflow outside their line-break lock, sentences or paragraphs fragment, page continuity fails, required editable layers are flattened, evidence does not cover every page, or carrier QA is incomplete.
   Block design as well when the `cross_format_conversion` contract is missing, incomplete, keeps legacy rules as parallel standards, leaves old rule files in the active path, lacks a design source, auto-expands output formats outside user need, misreads user-needed format combinations as a single-format output, or treats HTML as the universal DOCX/PPTX layout authority. When PPTX is requested, also block design if `pptx_visual_enrichment` is missing or bypasses the `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2` path.
5. Require every page and every requested carrier to reach the evidence-derived six-dimension score `>=90`, require open `P0=0` and open `P1=0`, and require `hard_failures` to be empty. Scores never average away a hard failure and cannot replace evidence.
6. For PDF, rasterize and inspect every page. For PPTX, export `PPTX -> PDF -> all-page images` and inspect every slide image while preserving editable text, data, shapes, masks, gradients, overlays, and page numbers. A PPTX over 10 slides must use at least four layout families, may not repeat one family for more than three consecutive slides, and may not let one body family exceed 40% without an artifact-bound exception approved by the independent reviewer.
7. Release must fail when an artifact or page-evidence file is missing, empty, unreadable, symlinked, hash-mismatched, undecodable, dimensionally invalid, duplicated, out of page order, or not bound to the current artifact SHA-256. `producer_run_id` and `reviewer_run_id` must differ, and the B+ three receipts must cross-bind the same run, artifact ID, exact path, and artifact SHA-256.

Validate the owned contract specification itself with:

```text
python3 scripts/validate_document_visual_design_contract.py validate-spec
python3 scripts/validate_document_visual_design_contract.py validate-design path/to/contract.json
python3 scripts/validate_document_visual_design_contract.py validate-release path/to/contract.json
```

## PDF Route

For formal designed PDF output, use an HTML-first route and keep the HTML source as the design authority.

Default route:

```text
content / structure -> HTML design source -> local Chrome headless print -> PDF
```

For DOCX and PPTX, keep the HTML design source as production evidence and visual/semantic source, then rebuild the file natively. Do not use the HTML layout as a forced Word or PowerPoint layout master.

Use the local Google Chrome executable when available:

```text
/Applications/Google Chrome.app/Contents/MacOS/Google Chrome
```

The normal export path should use Chrome headless print with `--headless=new`, `--no-pdf-header-footer`, a temporary `--user-data-dir`, a bounded `--virtual-time-budget`, and `--print-to-pdf`.

Do not use ReportLab as the primary PDF authoring path for formal reports, proposals, manuals, decks exported as PDFs, or polished business documents. Do not silently fall back to WeasyPrint, wkhtmltopdf, Playwright's bundled browser, or another renderer; if local Chrome is unavailable, blocked, or fails, report the failure and ask before changing PDF path.

For Chrome rendering, give a full-page background to the page layer (`@page`) or to a fixed-size A4 page container; do not rely on a `body` or content-container background when `@page` has margins. Avoid fixed-height content pages with `break-inside: avoid` because they can create large blank gaps.

When a PDF uses generated scenes or independent visual objects, keep the editable HTML/PPTX source as the design authority, then inspect the exported PDF for transparency, gradients, image crop, and text-safe-zone regressions.

## Delivery QA

Before final delivery, verify or report:

- Font families and weights used.
- Style recipe number.
- Rendering route.
- Glyph/raster check, especially `业`, `务`, `红`, `势`, `换`, `级`, `验证`, `飞轮`.
- Real font-weight check: rendered title weight must visibly match the selected Source Han / Noto CJK weight, not just the declared CSS or Office bold setting.
- Page-background check on at least one body page: all four page-edge corners must carry the intended page color; content safe area and paragraph/card indentation must not change the page-color boundary.
- 20–22mm content-safe-area check and blank-page check for document files.
- Contrast check: weak text color such as `--ink3` must not be used for small body copy.
- Table/chart check when applicable: data remains sortable, chart titles carry conclusions, and data colors do not borrow semantic red/yellow/green status colors for ordinary series.
- PAISHU attribution/copyright check.
- Internal trace removal check.
- Page-type visual strategy, asset-to-claim fit, and the editable source layer check for PPTX/HTML/PDF visual outputs.
- Frozen document visual design contract validation, real `carrier-visual-evidence-v2`, independent producer/reviewer evidence, open `P0=0`, open `P1=0`, six-dimension page/carrier scores `>=90`, B+ three-receipt cross-binding, and zero hard failures.
- UI/content layout practical-standard check: color roles, typography hierarchy, spacing, rich-text/Office carrier rules, P0/P1/P2 issue class, and applicable 100-point scorecard evidence.
- PDF metadata check: run `pdfinfo` or an equivalent local metadata inspector before raster QA to confirm A4 or specified paper dimensions and page count; metadata inspection does not replace per-page raster QA.
- PDF per-page raster QA when PDF is requested.
- PPTX-to-PDF-to-all-page-image QA when PPTX is requested; spot checks are insufficient.
- PPTX visual enrichment QA when PPTX is requested: beautification stage, asset budget, realistic GPT-Image-2 pipeline, image slot policy, no-text image boundary, factual-integrity boundary, editable layer preservation, and all-slide preview.

If any check cannot be run, state the reason clearly.

<!-- PAISHU_META updated_at=2026-08-17T17:22+08:00 last_verified_at=2026-08-17T17:22+08:00 authority_scope=canonical-portable source_hash=unknown freshness_status=current supersedes=none -->
