---
name: scanned-document-reconstructor
description: >-
  Reconstruct scanned PDFs and document images into editable, searchable, traceable office
  artifacts while preserving page order, text, tables, forms, headings, reading order, and
  uncertainty. Use when OCR alone is insufficient and the result needs a page-region
  manifest, confidence review, visual comparison, or editable DOCX/XLSX/PDF handoff. Do
  not invent unreadable text, silently normalize legal or financial records, claim
  handwriting accuracy, or treat an unverified extraction as a faithful reconstruction.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Scanned Document Reconstructor

Rebuild the information structure of a scan, not just its character stream. Every uncertain
region remains traceable to the source page.

## Ownership boundary

This Skill owns scan-to-editable reconstruction and QA. It does not own general PDF editing,
document authoring from scratch, substantive rewriting, translation, legal interpretation,
or spreadsheet analysis.

Use the platform's current PDF, document, presentation, and spreadsheet Skills or tools for
their native file operations. Detect available OCR and rendering capabilities before use;
do not install software or run a bundled external engine without the required authority.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `TRIAGE` | Source quality and output feasibility are unknown | page inventory and method plan |
| `TEXT` | Searchable text with page traceability is primary | text artifact plus confidence map |
| `LAYOUT` | Editable page structure matters | reconstructed DOCX/HTML/PDF-style layout |
| `TABLE` | Tables are the primary information | cell-traceable XLSX/CSV plus page references |
| `FORM` | Labels, fields, marks, and signatures need preservation | editable form map plus uncertain regions |
| `AUDIT` | An existing reconstruction needs checking | omission, substitution, and layout findings |

Combine modes only when the output requires them. A mixed report may need `LAYOUT` plus
`TABLE`; a plain receipt archive may need only `TEXT`.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a reconstruction
manifest. Read [source-attribution.md](references/source-attribution.md) for provenance or
redistribution questions.

## Workflow

### 1. Preserve the source

Record source path, file type, page count, byte hash when possible, language, orientation,
color mode, visible damage, and access constraints. Work from a copy or read-only source.
Do not overwrite the original scan.

For personal, legal, health, employment, finance, identity, or confidential records, keep
processing local unless the user explicitly authorizes a reviewed external service. Avoid
placing sensitive source text in logs or examples.

### 2. Inventory every page

For each page, classify:

- born-digital text mixed with scan;
- clean print;
- skew, blur, low contrast, shadow, or bleed-through;
- columns or complex reading order;
- tables, forms, checkboxes, stamps, seals, annotations, handwriting, signatures, or images;
- language and script changes;
- blank, duplicate, missing, or out-of-order pages.

Choose preprocessing per page. Do not apply one destructive filter to the whole document.

### 3. Select output semantics

Lock what must be preserved:

- exact wording and punctuation;
- page breaks and page references;
- logical headings and lists;
- visual layout and coordinates;
- table cells, merged regions, units, and footnotes;
- form labels, values, marks, and empty fields;
- images, captions, stamps, and annotations;
- redactions and intentionally blank areas.

Choose editable formats by downstream use. Use DOCX for flowing documents, XLSX for true
tables, searchable PDF for archival fidelity, and HTML only when the workflow needs it.

### 4. Extract in layers

Process separately:

1. page image and orientation;
2. regions and reading order;
3. text lines and characters;
4. tables and cell boundaries;
5. form fields and marks;
6. figures, captions, stamps, and annotations.

Retain page number and source bounding box for every uncertain or high-value region. Do not
flatten tables into prose or convert a checkbox into a guessed sentence.

### 5. Normalize conservatively

Repair only transformations justified by the target format, such as line wrapping, repeated
headers, hyphenation, and obvious OCR spacing. Preserve original numbers, names, dates,
units, clause numbering, and field values. Keep uncertain characters visible with a review
marker rather than choosing a plausible replacement.

Never silently correct the substance of a contract, invoice, policy, medical record, form,
or historical document.

### 6. Reconstruct editable structure

Rebuild styles and relationships instead of positioning every character absolutely when a
flowing office document is expected. Preserve:

- heading hierarchy and paragraph sequence;
- lists and numbering;
- page anchors for citations;
- table grid, merged cells, units, and notes;
- labels and values as separate form semantics;
- figure and caption association.

If visual fidelity and editability conflict, state the tradeoff and provide separate
editable and archival outputs when useful.

### 7. Run confidence-driven review

Assign text and layout confidence by page, plus region confidence for tables, form fields,
handwriting, numbers, names, dates, and clauses. Any low-confidence page needs explicit
review regions. Prioritize high-consequence fields even when OCR confidence appears high.

Confidence is a triage signal, not proof of correctness.

### 8. Render and compare

Render the reconstructed artifact and compare it with the scan page by page. Check:

- no omitted, duplicated, or reordered pages;
- reading order and headings;
- line, paragraph, table, and page-break behavior;
- values, units, marks, footnotes, and captions;
- clipped or overlapping content;
- blank areas, redactions, and annotations;
- fonts and spacing only to the fidelity level promised.

Record every reviewed low-confidence region and every accepted deviation.

## Delivery

Return:

1. source and page inventory;
2. editable and archival output paths;
3. reconstruction manifest;
4. low-confidence review queue;
5. omissions, deviations, and unknowns;
6. page-by-page visual QA result.

Validate a JSON manifest with:

```bash
python3 scripts/validate_reconstruction_manifest.py reconstruction-manifest.json
```

## Quality gate

- Source is unchanged and identified by page count and hash where possible.
- Every source page appears exactly once in the manifest.
- Tables, fields, numbers, names, dates, and clauses retain page-region traceability.
- Low-confidence pages have reviewed or unresolved regions; nothing is silently guessed.
- `verified` status has no unresolved region, omission, or failed visual-QA page.
- Editable output is actually editable, and archival output preserves promised fidelity.
- Sensitive material stays within the authorized processing boundary.
- No handwriting, signature, seal, or unreadable text is claimed as certain without review.

