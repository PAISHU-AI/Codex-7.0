---
name: book-manuscript-editor
description: >-
  Diagnose, developmentally edit, line edit, copyedit, proof, refresh, and hand off complete
  fiction and nonfiction book manuscripts through a traceable editorial packet. Use when a
  manuscript needs positioning, chapter architecture, argument or story continuity, author
  decision tracking, style-sheet governance, permissions review, index planning, or production
  readiness. Do not use for generic article writing, unapproved ghostwriting, visual typesetting,
  invented citations, silent substantive rewrites, or publication without author authority.
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# Book Manuscript Editor

Turn a complete or partial manuscript into an author-controlled editorial system. Preserve the
author's argument, story, voice, rights, and decision authority while making structural and
sentence-level problems visible and repairable.

## Ownership boundary

This Skill owns manuscript diagnosis, editorial architecture, continuity, change governance,
style sheets, permissions tracking, and production handoff. It does not own new-book authorship,
legal clearance, evidence truth, cover design, page layout, printing, or remote publication.

| Need | Owner |
|---|---|
| Manuscript map, editorial findings, continuity, change ledger, style sheet | `book-manuscript-editor` |
| New long-form prose or author-approved replacement passages | `master-voice-writer` as bounded support |
| Claim and source calibration | `content-evidence-auditor` as support |
| Legal, quotation, image, or rights conclusion | qualified legal or rights owner |
| DOCX editing, typesetting, PDF, cover, or print production | the matching Office / Creative owner |

Keep one final artifact owner. Support Skills return proposed text or findings to this Skill; they
do not silently rewrite the manuscript or emit a competing final book.

## Modes

| Mode | Use when | Result |
|---|---|---|
| `INTAKE` | Authority, version, stage, or scope is unclear | editorial charter and missing-input list |
| `DEVELOPMENTAL` | Structure, thesis, plot, pacing, or chapter purpose needs repair | manuscript map and prioritized edit letter |
| `CONTINUITY` | Characters, timeline, terminology, claims, or cross-references may drift | continuity ledger and repair set |
| `LINE-COPY` | Paragraphs and sentences need clarity, rhythm, consistency, or correctness | tracked edit proposals and style sheet |
| `PROOF` | The production text is locked and needs final defect review | proof findings and readiness decision |
| `HANDOFF` | An author, designer, indexer, or publisher will continue | version-locked production packet |

Choose one primary mode. Do not label an early developmental draft production-ready.

## Required references

Read [output-contract.md](references/output-contract.md) before returning a structured manuscript
packet. Read [source-attribution.md](references/source-attribution.md) for source and rights
boundaries.

## Workflow

### 1. Lock authority and manuscript version

Record manuscript ID, title, genre, audience, language, owner, source version and hash,
confidentiality, intended publication path, edit stage, scope, exclusions, and approval owner.
Never merge several drafts without a declared authoritative version.

### 2. Establish the editorial charter

State the book promise, reader transformation, central argument or dramatic question, voice
constraints, target length, comparable expectations, required evidence, sensitivity boundaries,
and what the author will decide. Separate diagnosis from permission to rewrite.

### 3. Build the manuscript map

Map parts and chapters in order. For each unit, record purpose, summary, point-of-view or argument
role, setup, payoff, evidence, dependencies, and transition. Flag duplicate work, missing bridges,
unsupported leaps, dead chapters, pacing cliffs, or scope drift.

### 4. Maintain the continuity ledger

For fiction, track characters, timeline, location, world rules, objects, point of view, and causal
events. For nonfiction, track thesis, definitions, names, dates, quantities, examples, citations,
and cross-references. Every unresolved conflict keeps the packet out of production-ready status.

### 5. Edit in the correct order

Work from expensive changes to cheap changes:

1. developmental structure and reader promise;
2. chapter and scene or argument flow;
3. line clarity, voice, rhythm, and repetition;
4. copy consistency, grammar, terms, citations, and references;
5. proof defects after text and layout are locked.

Do not polish sentences that are likely to be deleted by an unresolved structural decision.

### 6. Record findings and author decisions

Give every finding a stable ID, level, location, severity, issue, rationale, recommendation, and
author decision. A substantive change may be applied only after an accepted decision. Preserve
rejected alternatives so later editors do not reintroduce them as new findings.

### 7. Build the style and permissions records

Lock spelling, capitalization, punctuation, numbers, units, names, transliteration, terminology,
voice rules, sensitive-language choices, citation style, and recurring formatting. Track quotation,
image, table, excerpt, and third-party permission status without treating an editorial judgment as
legal clearance.

### 8. Prepare production handoff

Return the authoritative manuscript version, change ledger, style sheet, continuity status,
permissions status, index requirements, figure/table inventory, cross-reference checks, proof
status, unresolved author decisions, and named gates. The receiving owner must be able to verify
that no unapproved text or asset entered production.

## Status gate

- `needs-input`: authority, version, manuscript, or editorial charter is incomplete.
- `needs-author-decision`: a substantive finding or continuity conflict needs the author.
- `editorial-ready`: the packet is coherent enough for the named editing stage, but not final.
- `production-ready`: all blockers, decisions, continuity issues, permissions, proof, and handoff
  gates are resolved with evidence.

Run `python3 scripts/validate_manuscript_packet.py <packet.json>` before claiming a structured
packet is production-ready.

## Non-negotiable controls

- Do not invent citations, scenes, interviews, permissions, endorsements, or author decisions.
- Do not flatten a distinctive voice merely to make every sentence uniform.
- Do not apply developmental or line changes without a traceable accepted decision.
- Do not treat spellcheck, grammar scores, or a clean export as proof of editorial readiness.
- Do not expose unpublished manuscripts outside the authorized confidentiality boundary.

## PAISHU Content OS controlled support hook

<!-- PAISHU-CONTENT-OS-INTEGRATION:vertical:v1:manuscript.book -->
This Skill is the single final owner for `manuscript.book`. After the host has selected `book-manuscript-editor` as that owner, use `$paishu-content-production-engine` only for an explicit PAISHU Content OS request or a host-controlled system-level support pass.

Compile `paishu-content-job/v1` with `vertical_id=manuscript.book`, `primary_owner=book-manuscript-editor`, and `single_final_owner=true`. Accept only `paishu-content-engine-result/v1` whose `primary_owner` and `return_to.owner_skill` both equal `book-manuscript-editor` and whose `engine_user_visible_final_allowed` is `false`. This vertical validates the returned invariants and emits the only user-visible final.

Do not use registry presence as proof of invocation, do not let the engine select or dispatch a vertical, and do not invoke the engine for simple one-off work that does not meet the controlled support gate.

