# Diff Summary: `skills/paishu-content-file-design/SKILL.md`

- Live source: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/live/skills/paishu-content-file-design/SKILL.md`
- Portable source: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase1-corrected/review/same-path-conflict-variants/portable/skills/paishu-content-file-design/SKILL.md`
- Candidate: `00_RUNTIME_GOVERNANCE/remediation/memory-merge-candidate-20260728-phase3-manual-candidates/candidate/skills/paishu-content-file-design/SKILL.md`
- Live SHA-256: `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71`
- Portable SHA-256: `sha256:aa890ecffbd7ca1ec1b42e9639d69b6bfe10e0d321f64343e5cee6c951ebf047`
- Candidate SHA-256: `sha256:0503613218fa2e34b3a3ed1dc0101eff6987b70a837f15636c21e93a920aab71`
- Mutation authority: `false`
- Apply permission: not granted by this file

## Manual Merge Decision

Candidate uses the Live variant after full-text review because the changed lines tighten or fill current delivery gates while preserving the Portable file structure, frontmatter, use boundary, procedure sections, pitfalls, and verification checklist intent.

## Absorbed Current Rules

- Adds the A4 formal-PDF gate: A4 portrait/landscape only, no browser-long/content-height PDF.
- Separates cover full-bleed background, body safe live area, and paragraph/card indentation.
- Adds `break-inside`/`page-break-inside`, widows/orphans, stable running headers/footers, page numbers, and representative raster QA.
- Keeps cross-carrier HTML/PDF/PPT/PPTX/Word/DOCX output boundary and the standard PPT/deck hero-visual rule from Portable.

## Portable To Candidate Diff

```diff
--- portable/skills/paishu-content-file-design/SKILL.md+++ candidate/skills/paishu-content-file-design/SKILL.md@@ -50,13 +50,20 @@    - On this macOS workstation, use `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome` with `--headless=new`, `--no-pdf-header-footer`, a temporary `--user-data-dir`, and `--print-to-pdf`.
    - If local Chrome is unavailable, blocked, or fails, report the failure and ask before using another renderer. Do not silently fall back to ReportLab, wkhtmltopdf, WeasyPrint, or a bundled browser for formal PDFs.
    - Do not directly author formal reports, proposals, manuals, polished business PDFs, or deck PDFs with ReportLab. It remains acceptable only for explicitly requested technical/utility PDF work.
-5. Handle WeasyPrint carefully when used.
+5. Apply the A4 and pagination gate for every formal PDF.
+   - Use A4 portrait or A4 landscape, never a browser-long or content-height PDF.
+   - A cover may use `@page cover { size: A4; margin: 0; }` and a fixed full-bleed background. Body pages must retain roughly a `20-22mm` live area; do not set body `@page margin:0` merely to make the background bleed.
+   - Keep three layers distinct: full-page background, body content frame/live area, and paragraph/card indentation.
+   - Prevent avoidable splits: apply `break-inside: avoid` / `page-break-inside: avoid` to chapter cards, quotes, tables, charts, key blocks, and ordinary short paragraphs. Use `widows` and `orphans` where supported.
+   - Unless the user explicitly requests a clean/no-header style, give content pages stable running headers and footers with page numbers. The cover may omit them. Keep this repeatable furniture inside the A4 safe region and out of normal body flow; never use a one-time fake in-flow header.
+   - Before delivery, run `pdfinfo` to check A4 dimensions and page count, then raster-inspect the cover plus representative opening, middle, and ending pages for white margins, viewer-seam splits, broken cards, and safe-area regressions.
+6. Handle WeasyPrint carefully when used.
    - Use fixed-size cover containers for full-page backgrounds.
    - Use continuous flow containers for content pages.
    - Avoid fixed-height content pages combined with `break-inside: avoid` if blank pages appear.
-6. Remove internal traces before delivery.
+7. Remove internal traces before delivery.
    - Delete version tags, TODOs, AP/FP identifiers, internal comments, and revision leftovers.
-7. Report delivery QA.
+8. Report delivery QA.
    - State fonts and weights used.
    - State the style recipe number.
    - State the PDF/render route.
@@ -86,6 +93,9 @@ - Symptom: blank pages appear in WeasyPrint output.
   - Likely cause: fixed-height page containers plus `break-inside: avoid`.
   - Fix: use flow-based content pages and keep fixed sizing only for covers.
+- Symptom: background is full-bleed but body content crosses a PDF viewer seam or loses its safe area.
+  - Likely cause: body `@page margin:0` conflated page background with content margin.
+  - Fix: use full-page background with `20-22mm` body margins; reserve `margin:0` for a cover only, then rerender and inspect representative pages.
 - Symptom: external file still contains internal workflow residue.
   - Likely cause: trace-removal QA was skipped.
   - Fix: explicitly scan for version tags, TODOs, AP/FP identifiers, internal comments, and revision leftovers.
@@ -97,5 +107,6 @@ 3. The selected style recipe is stated; default is `01 经典咨询` if unspecified.
 4. Margins are about 22mm on all sides for document-style outputs.
 5. The render route is stated and matches the actual implementation.
-6. Glyph/raster checks passed on representative pages.
-7. No internal traces remain in the external deliverable.
+6. PDF is A4 portrait/landscape; `pdfinfo` and cover/first-content/middle/final-page raster checks confirm pagination, full-bleed background, safe area, running header/footer presence, correct page numbers, and no duplicate/colliding furniture.
+7. Glyph/raster checks passed on representative pages.
+8. No internal traces remain in the external deliverable.
```

## Live To Candidate Diff

```diff
# no diff: candidate bytes equal reviewed Live variant
```
