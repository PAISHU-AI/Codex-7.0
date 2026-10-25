---
name: document-automation-mail-merge
description: >-
  Generate validated personalized document, PDF, label, certificate, letter, invoice,
  contract-draft, and email batches from structured CSV, spreadsheet, or approved database
  exports and reusable templates. Use when a merge needs schema checks, placeholder linting,
  unique keys, dry-run samples, deterministic filenames, render QA, duplicate prevention,
  privacy controls, or delivery receipts. Do not send email, mutate remote records, expose
  personal data, or generate regulated documents without explicit authority and review.
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# Document Automation Mail Merge

Build repeatable personalized batches without silent row loss, placeholder leakage,
duplicate delivery, or unreviewed remote sending.

## Ownership boundary

This Skill owns merge planning, local generation, batch QA, and delivery handoff. It does
not own the substantive template language, data collection, legal approval, remote email
provider, CRM mutation, or credential setup.

Use current spreadsheet, document, PDF, and presentation Skills or tools for their native
formats. Use `enterprise-collaboration-workbench` and an explicitly selected provider
adapter only after a local batch is approved for remote delivery.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `INSPECT` | Template and data compatibility are unknown | schema and placeholder report |
| `DRY-RUN` | A representative sample must be reviewed | small rendered sample plus findings |
| `GENERATE` | Local personalized files are required | complete output batch and manifest |
| `DELIVERY-PACKET` | An operator or adapter will send | idempotent provider-neutral handoff |
| `RECONCILE` | A prior batch may be partial or duplicated | row/output/receipt comparison |

Default to local generation. Remote sending is a separate mutation with separate authority.

## Required references

Read [output-contract.md](references/output-contract.md) before producing a structured merge
plan or batch manifest. Read [source-attribution.md](references/source-attribution.md) for
provenance or redistribution questions.

## Workflow

### 1. Lock inputs and privacy boundary

Record template path and hash, data source path and hash, row count, field names, unique key,
intended output, audience, classification, retention, and authorized destination. Work from
an approved export or read-only source unless mutation authority is explicit.

Minimize data before merging. Exclude fields the template and delivery do not need. Never
place secrets, unrestricted identity records, or unrelated personal data in a batch.

### 2. Inspect template placeholders

Choose one placeholder syntax and parse it structurally where the format permits. Record:

- every placeholder and location;
- required and optional fields;
- conditionals, loops, repeated sections, images, and formatting dependencies;
- fields used for filenames, recipients, grouping, and delivery;
- unresolved or unsupported template logic.

Do not replace placeholders with ad hoc global string operations inside structured DOCX,
XLSX, PPTX, or HTML when a format-aware library is available.

For UTF-8 text or HTML templates and CSV input, the included inspector provides a safe
first pass:

```bash
python3 scripts/inspect_merge_inputs.py template.html recipients.csv \
  --key-field customer_id --required full_name --required email
```

### 3. Validate data before generation

Check:

- header and type expectations;
- unique, non-empty key values;
- required fields and conditional requirements;
- duplicate recipients or document identities;
- date, number, currency, locale, and timezone normalization;
- formula, markup, path, and delimiter injection risks;
- row count against the approved source;
- records that must be excluded or held for review.

Do not invent missing values. Route each invalid row to an exception report.

### 4. Define deterministic output identity

Use a stable pattern containing the unique key, such as `{key}-welcome-letter.pdf`. Sanitize
filename components, prevent path traversal, define collision behavior, and keep a mapping
from source key to every generated artifact.

Rerunning the same approved inputs should produce the same logical identities. Do not append
random numbers merely to hide collisions.

### 5. Run a representative dry run

Render at least:

- one normal row;
- one longest-text or largest-value row;
- one row with optional blanks;
- one row for each conditional branch;
- one non-ASCII or locale-sensitive row when relevant.

Inspect visible output for unresolved placeholders, overflow, broken tables, page breaks,
fonts, images, dates, currency, links, accessibility, and prohibited data. Get the required
human or domain approval before the full run.

### 6. Generate locally and reconcile

Generate from a frozen template and frozen data version. Record per-row status, output path,
hash, warnings, and error. Continue after a row-level error only when partial output is safe
and the manifest clearly separates success from failure.

Reconcile:

- source row count;
- eligible and excluded rows;
- successful and failed outputs;
- duplicate keys and collisions;
- output files and manifest entries.

A folder containing many files is not evidence of a complete batch.

### 7. Validate the complete batch

Programmatically check unresolved placeholders, missing outputs, duplicate identities,
unexpected files, and hash stability. Render a risk-based sample plus every exceptional
output. For contracts, invoices, notices, identity documents, or regulated communications,
require the matching domain review.

### 8. Build a delivery packet

For remote email or another provider, include:

- approved batch ID and exact manifest;
- recipient field and per-record artifact mapping;
- subject, body, attachments, sender identity, schedule, and rate limit;
- suppression and consent rules where applicable;
- idempotency key and duplicate-prevention rule;
- explicit authorized destination and mutation;
- stop conditions and receipt reconciliation.

Do not include account credentials. Missing setup or authentication is reported, not fixed
automatically.

### 9. Send only with explicit authority

Before remote sending, show the record count, sender, audience, destination, schedule, and
sample. Obtain explicit authority for that batch and provider. Use dry-run or draft mode
when the provider supports it. Stop on target drift, unexpected recipient count, provider
errors, or ambiguous partial success.

After sending, reconcile receipts to unique keys. Never retry the whole batch when only a
known subset failed.

## Delivery

Return the merge plan, exception report, dry-run evidence, output manifest, and delivery
packet or receipt reconciliation as applicable.

Validate a JSON plan or manifest with:

```bash
python3 scripts/validate_merge_plan.py merge-plan.json
```

## Quality gate

- Template, data, and generated batch are versioned or hashed.
- Placeholder fields are a subset of available fields.
- Required fields and unique keys pass before generation.
- Output identity is deterministic and traversal-safe.
- Dry run covers long, blank, conditional, and locale-sensitive cases.
- Generated count reconciles to eligible source rows.
- No unresolved placeholder or unapproved personal data appears.
- Remote delivery has explicit authority, idempotency, and receipt reconciliation.
- Partial failures are retried by known subset, never by blind full-batch replay.

