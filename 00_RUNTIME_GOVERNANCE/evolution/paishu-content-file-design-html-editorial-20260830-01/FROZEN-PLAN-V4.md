# PAISHU Editable HTML Generator Self-Contained Production Plan V4

Read When: Before completing the user-requested absorption of HTML, UI/layout, PDF, DOCX, PPTX, Markdown, poster, and editable-HTML generation inside one Skill.

Owner: Host -> paishu-cto-agent -> skill-creator.

Update Trigger: The self-contained carrier set, UI/layout rules, source authority, target hashes, or acceptance evidence changes.

Validation: Build one offline HTML, run static/browser tests, export all six carriers, verify OOXML and native renders, inspect UI at desktop/mobile, and ensure no remote or cross-Skill runtime dependency.

## Supersession And Current Preimage

This plan supersedes `FROZEN-PLAN-V3.md` because the user expanded the current candidate from PPTX absorption to a self-contained production Skill. The current in-progress candidate is frozen as:

- path: `candidate/paishu-editable-html-generator/`
- files: `22`
- tree SHA-256: `2204a34b56a63ae2ad4a545513b716685c70fee4f3a50f76cbf315d4eefd4147`

The preimage already contains the V3 PptxGenJS/vendor/provenance work but has not yet passed its new browser/PPTX regression. V4 validation must cover the complete postimage; no partial V3 claim is allowed.

## Self-Contained Capability Contract

`paishu-editable-html-generator` itself owns implementation of:

1. semantic offline HTML generation and saved editable HTML;
2. UI tokens, responsive layout, typography, spacing, cards, tables, quotes, media, focus, print, and reduced-motion rules;
3. text editing and media replace/restore;
4. PNG poster generation;
5. native-structure DOCX generation;
6. Markdown generation;
7. real PDF generation;
8. native-editable PPTX generation;
9. all carrier type checks and failure/retry behavior.

No other generation Skill is a runtime dependency. Existing PAISHU file-design standards remain source/provenance authority only; the necessary operational rules are absorbed into this candidate so it is executable without a second Skill call.

## Layout Profiles

- `prose`: 680–760px reading measure, 16–18px body, 1.6–1.75 line height.
- `report`: 960–1200px content shell, A4-aware print styles, 20–22mm safe area.
- `web-deck`: fixed common slide ratio, one `[data-paishu-slide]` per page, 5–7% safe zone.
- `poster`: bounded visual canvas with real text in HTML and poster-only raster export.

All profiles use:

- one semantic h1 and non-skipping heading levels;
- warm neutral palette plus one primary/accent and semantic colors only for real state;
- WCAG-oriented contrast;
- 8px spacing grid with 4px micro-adjustment;
- CJK-safe font stacks;
- desktop/mobile gutters and no page-level horizontal overflow;
- explicit component classes and token-based theming.

## Carrier Boundaries

- HTML is the semantic/design source but not the universal layout master for DOCX or PPTX.
- PDF and PNG preserve the visible HTML rendering through bounded Canvas/jsPDF paths.
- DOCX translates semantic headings, paragraphs, lists, tables, images/video labels into OOXML; it must remain text-extractable and editable.
- PPTX translates declared slide semantics into native text/image/table objects and may bake decorative backgrounds only.
- Markdown preserves formal content structure, not editor UI.
- Saved HTML retains the full editor and offline vendor runtime.

## Acceptance Gates

1. Eight top-level controls and exactly six output carriers.
2. HTML includes a self-contained UI/layout system and passes desktop/mobile overflow, heading, focus, and reduced-motion checks.
3. Four vendor libraries plus internal UI/PPTX runtime are hash-bound and inlined; remote requests remain zero.
4. Edited text and replaced media flow into HTML, PNG/PDF, DOCX semantics, Markdown, and PPTX native objects according to each carrier boundary.
5. PNG/PDF/DOCX/PPTX are real, parseable formats; HTML/MD are UTF-8.
6. DOCX and PPTX pass native LibreOffice rendering with visible Chinese text; PPTX also passes PDF/all-slide inspection.
7. Editor chrome is absent from PNG/PDF/DOCX/MD/PPTX and present in saved editable HTML.
8. No upstream Skill, Node/Python/PowerShell generator, CDN, provider, login, Portable, Live, Current, cleanup, or deletion dependency is introduced.
9. Firefox, Safari, iOS, PowerPoint, Keynote, and Google Slides remain `[未验证]` until actually run.

<!-- PAISHU_META updated_at=2026-08-30T02:12+08:00 last_verified_at=2026-08-30T02:12+08:00 authority_scope=project source_hash=sha256:2204a34b56a63ae2ad4a545513b716685c70fee4f3a50f76cbf315d4eefd4147 freshness_status=current supersedes=FROZEN-PLAN-V3.md -->
