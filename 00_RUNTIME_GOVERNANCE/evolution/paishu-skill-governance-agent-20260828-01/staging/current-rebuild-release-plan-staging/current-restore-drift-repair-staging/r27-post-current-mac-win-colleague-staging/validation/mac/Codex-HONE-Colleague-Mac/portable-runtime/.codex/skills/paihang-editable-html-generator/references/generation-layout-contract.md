# Self-Contained Generation And Layout Contract

Read When: Before generating the HTML/UI shell, choosing a layout profile, or translating the same content into PDF, DOCX, Markdown, PPTX, PNG, or saved editable HTML.

Owner: `paihang-editable-html-generator`.

Update Trigger: The UI tokens, layout profiles, typography, component rules, carrier mappings, or release checks change.

Validation: Build the offline HTML, test desktop/mobile viewports, inspect every exported carrier natively, and compare visible content against the same edited source.

## Source And Ownership

This contract absorbs the operational HTML/UI/layout and carrier rules needed by this Skill. It does not call another generation Skill at runtime. The current <UserName> file-design standard remains provenance and conflict context; this file is the executable local copy for `paihang-editable-html-generator`.

This is the compact implementation subset. The complete system rule body and carrier coverage are in [all-content-file-output-layout-rules.md](all-content-file-output-layout-rules.md); on conflict, the complete rule body's authority/supersession section wins.

## Generation Order

1. Freeze allowed facts and the content outline. Layout defaults may be inferred; facts, metrics, cases, legal claims, and brand claims may not.
2. Select one layout profile: `prose`, `report`, `web-deck`, or `poster`.
3. Resolve one carrier size profile through [content-output-size-table.md](content-output-size-table.md) and [size-profile-registry.json](size-profile-registry.json). Explicit dimensions/profile/orientation win over intent and heuristics.
4. Create semantic HTML first: one h1, non-skipping headings, paragraphs/lists/tables/figures, stable editable IDs, and replaceable media markers.
5. Apply the bundled token/UI system. Do not hardcode random one-off colors, radii, shadows, and spacing when a token exists.
6. Verify desktop/mobile layout before exporting. Fix page-level horizontal overflow, clipped text, unreadable contrast, missing focus, and unstable media dimensions.
7. Export each requested carrier from the same edited semantic source under its native mapping and resolved dimensions below.

## Layout Profiles

| Profile | HTML contract | Cross-carrier behavior |
|---|---|---|
| `prose` | 680–760px measure, 16–18px body, 1.6–1.75 line height, generous heading rhythm | PDF/PNG preserve reading layout; DOCX uses native document hierarchy; PPTX uses `semantic-document-v1` and may recompose rather than visually clone a long page. |
| `report` | 960–1200px shell, grid/card/table support, A4 print styles and 20–22mm safe area | PDF is A4-aware; DOCX preserves report styles/tables; PPTX uses declared slides or bounded semantic conversion. |
| `web-deck` | one measurable `[data-paihang-slide]` per page, common ratio, 5–7% safe zone | PPTX maps each slide to one native slide; PDF/PNG capture slides without editor UI. |
| `poster` | bounded visual canvas with real selectable HTML text and media | PNG/PDF may rasterize the poster; DOCX/MD use semantic content; PPTX uses native overlay objects when declared. |

## Color And Contrast

- Use one primary hue, at most one or two accents, warm neutral steps, and semantic colors only for real states.
- Large backgrounds remain low-saturation unless the user provides a brand/hero direction.
- Ordinary text targets at least 4.5:1 contrast; large text at least 3:1. Do not use light gray body copy merely for atmosphere.
- Components reference semantic aliases such as page/surface/subtle background, primary/secondary text, default border, and interactive states.
- Do not use color as the only carrier of meaning.

## Typography

- Default CJK-safe sans stack: system UI, PingFang SC, Hiragino Sans GB, Microsoft YaHei, Noto/Source Han Sans SC, sans-serif.
- Use the serif stack only for intentional editorial reading; use monospace only for code/parameters.
- Limit one page to three practical weights: 400 body, 500/600 emphasis, 700 headings.
- Base scale: 12, 14, 16, 18, 20, 24, 30, 36, 48, 60–72px. Use responsive clamps for display headings.
- Heading line height 1.2–1.3; body 1.5–1.75. Heading top space must exceed bottom space so the heading groups with what follows.
- Chinese body text stays left-aligned by default. Avoid arbitrary letter spacing; short Latin uppercase labels may use restrained tracking.

## Spacing And Components

- Use an 8px grid with 4px micro-adjustment. Standard steps: 4, 8, 12, 16, 24, 32, 48, 64, 96px.
- Related items are close; unrelated sections use at least 24px separation. Component padding is smaller than section margin.
- Page gutters: 16–20px mobile, 32–48px desktop. Cards: 16px mobile, 24px desktop.
- Card boundaries use either a quiet border or a restrained shadow. Avoid toy-like large radii and thick borders everywhere.
- Tables keep text left, numbers right with tabular numerals, weak zebra rows, horizontal scroll on narrow viewports, and no dense vertical grid.
- Images declare dimensions/aspect ratio, use meaningful alt text, and do not cause layout shift.
- Focus is visible; touch controls are at least 44×44px; reduced-motion preference disables nonessential animation.

## Native Carrier Mapping

### HTML

- Remains the semantic/design source and complete offline editor runtime.
- Saved HTML keeps editor chrome and inlined vendor/runtime bytes.
- It must not depend on a CDN, login, upload, or another Skill.
- Ordinary HTML uses `html_responsive`; fixed portrait/landscape document previews use `html_document_portrait` or `html_document_landscape`.

### PDF

- The browser action uses the visible HTML reconstruction plus jsPDF and validates a real PDF Blob.
- Formal document QA verifies page count, intended paper size, background, safe area, breaks, clipping, fonts, and every rasterized page.
- PDF is fixed-layout output, not a source for DOCX or editable PPTX.
- Default `print_a4_portrait`; use `print_a4_landscape` for wide content. Do not hardcode portrait after a size plan has resolved.

### DOCX

- Translate headings, paragraphs, lists, tables, quotes, images/video labels, and section geometry to OOXML.
- Text must remain extractable/editable; do not put a PDF page or screenshot in place of the Word body.
- Verify ZIP parts, Chinese glyphs, pagination, tables, and native rendering.
- `w:pgSz`, `w:orient`, and `w:pgMar` must come from the same resolved print profile used by the requested paper/orientation.

### Markdown

- Preserve formal headings, paragraphs, lists, links, tables, images, and video filename/poster semantics.
- Remove editor UI and binary media.

### PPTX

- Follow [pptx-export-contract.md](pptx-export-contract.md).
- HTML is not a universal PowerPoint box-model master. Use declared slide semantics and dynamic unit conversion.
- Keep text, images, and tables native. Bake only decorative backgrounds/effects.
- Consume a deck profile: 16:9 landscape by default, 9:16 portrait for vertical presentation, and 4:3 only when explicitly constrained.

### PNG Poster

- Capture formal content only. Validate the PNG signature and real decode.
- A tainted/oversized/failed Canvas does not produce an empty or downgraded file.
- Produce the exact preset pixel dimensions or a declared dynamic longform width; record `profile_id` in the saved HTML size-plan set.

## Hard Failures

- duplicate edit toggle or missing action;
- remote executable dependency in a claimed offline file;
- horizontal page overflow at required viewports;
- skipped heading levels, missing h1, hidden focus, or editor chrome inside content exports;
- fake DOCX/PDF/PPTX created by MIME/extension renaming;
- screenshot-only DOCX/PPTX body;
- unsupported CORS/media/layout silently omitted;
- corrupt output, missing native render evidence, or unreported lossy translation.
- exporter-specific hardcoded dimensions that ignore the resolved size plan;
- mixed slide sizes inside one PPTX or unverified platform dimensions treated as permanent truth.

<!-- <UserName>_META updated_at=2026-08-30T03:05+08:00 last_verified_at=2026-08-30T03:05+08:00 authority_scope=isolated-candidate source_hash=unknown freshness_status=intake-candidate supersedes=none -->
