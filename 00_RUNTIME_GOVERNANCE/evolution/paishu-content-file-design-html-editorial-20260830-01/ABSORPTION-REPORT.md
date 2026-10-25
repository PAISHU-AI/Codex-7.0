# PAISHU Editable HTML Generator Absorption Report

Read When: Before reviewing, promoting, or further evolving the rules-complete self-contained `paishu-editable-html-generator` candidate.

Owner: Host -> paishu-cto-agent -> skill-creator.

Update Trigger: The absorbed GitHub source, six-carrier implementation, UI/layout system, package hash, or validation boundary changes.

Validation: Re-run the V4 browser/native-output evidence and `VALIDATION-RECEIPT-V5.json` rules/source/package checks against the current candidate.

## Outcome

The requested mechanisms are absorbed into one Skill. The candidate has no runtime dependency on `Claude-design-html-to-pptx`, `Codex-design-html-to-pptx`, `html-to-editable-pptx`, `paishu-content-file-design`, or another generation Skill.

Top-level controls:

1. `文字编辑`
2. `替换素材`
3. `导出海报`
4. `导出 Word`
5. `导出 MD`
6. `下载 PDF`
7. `导出 PPTX`
8. `保存新版 HTML`

Real output carriers:

`PNG / DOCX / MD / PDF / PPTX / HTML`

The candidate now includes one shared size system rather than exporter-specific hardcoded dimensions:

- 36 machine profiles in `references/size-profile-registry.json`;
- a readable table and decision contract in `references/content-output-size-table.md`;
- one browser/Node resolver in `assets/html-editorial/size-profile-runtime.js`;
- build-time request injection and offline persistence through `data-paishu-size-request`, `data-paishu-size-registry`, and `data-paishu-size-plan`.

Selection precedence is explicit dimensions -> carrier profile -> direction -> verified platform/client constraint -> carrier and intent -> content metrics -> default. PDF/DOCX/print HTML share print profiles; PPTX/Web Deck share deck profiles; PNG uses exact content-version pixels; ordinary HTML/UI remain responsive unless a fixed document/deck/poster profile applies.

## Absorbed Sources

### Claude-design-html-to-pptx

- Source: `https://github.com/PAISHU-AI/Claude-design-html-to-pptx`
- Commit: `6f9fa6df806d072094fc6b8e3745b3ff309b18d9`
- License: MIT; retained in the candidate.
- Absorbed: dynamic source-to-slide unit conversion, native editable objects, decorative-background baking, letter-spacing risk, one-presentation-instance rule, unsupported-CSS ledger, and PPTX -> PDF -> all-slide QA.
- Rejected: Claude install paths, global npm/pip setup, Node template dependency, Pillow/PyMuPDF/PowerShell runtime dependency, unused `sharp`, screenshot-only decks, and pixel-perfect/fully-editable overclaim.

### PAISHU content-file output and layout rules

The complete current rule map is now readable in `references/all-content-file-output-layout-rules.md`. It covers the knowledge gate, carrier selection, A1-A24 themes, general visual layout, local editable HTML, Web Deck, WeChat no-script HTML, PDF, DOCX, PPTX, XLSX, Markdown, poster/long-image/card output, charts/data/tables, cross-format consistency, the operations-plan queue, machine design contracts, page-level evidence, B+ receipts, and hard failures.

`references/content-output-rule-sources.json` binds 17 current source files by SHA-256. `final-output-rule.md` remains the only upstream final-output authority; the consolidated document is an executable copy for this isolated Skill, not a parallel authority. `references/generation-layout-contract.md` is now only the compact runtime subset, and `assets/html-editorial/ui-system.css` remains the actual UI token implementation.

The current acceptance floor is `>=90` for every page and carrier. Stale `>=85` text in older project operating documents is not used. The old `html-edit-mode-module.html` is also excluded because it contains a duplicate edit entry and fake DOCX/PDF paths.

The candidate remains an implementation Skill, not a competing source authority. It carries the rules it needs locally so one invocation can produce the complete artifact without loading another generation Skill.

## Self-Contained Runtime

- UI/layout token system and four profiles: `prose`, `report`, `web-deck`, `poster`.
- `html2canvas 1.4.1` for bounded visual reconstruction.
- `jsPDF 3.0.3` for real PDF generation.
- `JSZip 3.10.1` for real DOCX packaging and OOXML inspection.
- `PptxGenJS 4.0.1` for browser-native editable PPTX.
- Internal PPTX runtime for semantic DOM mapping, background baking, native text/images/tables, and OOXML validation.
- Internal validators for built HTML and browser-generated PPTX.

Every third-party byte is fixed-version, SHA-256-bound, licensed, and inlined into the generated HTML. The validated browser run made zero remote requests.

## Verified Behavior

- Chrome desktop: text editing, image replacement, image recovery, all six carrier downloads.
- Saved editable HTML: offline `file://` reopen, eight controls, four vendor globals, and repeated PPTX export.
- Mobile 375px: no page-level horizontal overflow, one h1, eight controls.
- PPTX: 1 slide, 2 native text shapes, 2 picture objects, edited Chinese title in slide XML, 1200×675 replacement media in `ppt/media`, no editor labels.
- PPTX and DOCX: LibreOffice native open, PDF conversion, Chinese glyph visibility, and visual inspection.
- PNG/PDF: editor UI absent and visible content preserved.
- Size resolver: 36 unique profiles and deterministic routes for PDF, DOCX, print HTML, PPTX, Web Deck, PNG, UI, and HTML.
- Landscape chain: A4 PDF `841.89 × 595.276pt`, DOCX `16838 × 11906 twip` with `orient=landscape`, PPTX `13.333 × 7.5in`, PNG `1920 × 1080`.
- Portrait chain: A4 PDF `595.276 × 841.89pt`, DOCX `11906 × 16838 twip`, PPTX `7.5 × 13.333in`, PNG `1080 × 1920`.
- Both browser runs: eight controls, all six downloads, zero console errors/warnings, zero remote requests, mobile no-overflow, saved-HTML offline reopen, and repeated PPTX export.

## Boundaries

- `semantic-document-v1` can create a structured presentation but does not promise a long HTML page will retain its web box model.
- `web-deck-v1` requires measurable, common-ratio slide nodes.
- Unsupported CSS effects may be baked or reported; ordinary text and replaceable images remain native.
- PowerPoint, Keynote, Google Slides, Firefox, Safari, and iOS remain unverified in this run.
- The system XLSX rules are included in the consolidated rule body, but this Skill does not expose an XLSX exporter and does not claim that capability.
- `wechat_publish_no_script` is documented as a separate carrier mode and never receives the local editable runtime.
- LibreOffice opens and preserves both PPTX page sizes and native objects, but its current headless font-substitution path renders the Chinese test title as missing-glyph boxes. The candidate therefore does not claim LibreOffice CJK visual acceptance for PPTX V6; Microsoft PowerPoint/Keynote verification remains required for a full release claim.
- The candidate and package are not installed or promoted. Canonical Portable, Live, Current, route tables, and existing HTML-to-PPTX Skills remain unchanged.

<!-- PAISHU_META updated_at=2026-08-30T03:10+08:00 last_verified_at=2026-08-30T03:10+08:00 authority_scope=project source_hash=sha256:733f0a5bf98a9a418db2953b81579b1c6084748f7866380a044e412e2f91f00e freshness_status=current supersedes=none -->
