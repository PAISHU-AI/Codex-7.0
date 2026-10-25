---
name: vi-system-designer
description: Compile a traceable visual identity system specification after explicit logo selection. Use for VI manuals and cross-application identity rules, not logo exploration or final carrier production.
---

# VI System Designer

Create an evidence-bound visual identity specification from an approved logo selection receipt. Every extension must trace back to the approved identity or to a separately approved rule.

## Entry gate

Require brand spelling, strategy evidence, audience, application scope, constraints, approved artifact ID, user approval evidence, and selection digest. Recompute the digest with a deterministic host surface. An ID or digest mismatch returns `manual_check`.

If no approved logo exists, return `waiting_input` with a typed handoff request to `logo-designer`. Do not begin VI extension until `final_selection=user_required` has been resolved by the user and a valid `logo-selection-receipt/v1` exists.

## Specification workflow

1. Freeze the identity lock: approved mark, variants, prohibited substitutions, approval evidence, unresolved checks, and authoritative artifact digest.
2. Extract a visual-gene record covering structure, angles and corner treatment, proportions, stroke behavior, negative space, color roles, typography character, reusable motif, and brand tone. Record evidence or mark the item unknown.
3. Define mark use, clear-space logic, minimum-size tests, typography roles, color roles, layout behavior, imagery, iconography, auxiliary graphics, and optional motion. Do not introduce an element whose source cannot be traced to the approved identity or a separately approved brand rule.
4. Add only the application families required by the brief. For each, state format, dimensions or responsive behavior, safe area, editable elements, production constraints, and acceptance checks.
5. Distinguish measured digital values from print-production values. CMYK, Pantone, substrate, and process claims require a named profile, supplier proof, or production test.
6. Maintain a rights ledger for fonts, icons, imagery, photography, stock, references, and supplied assets. Record source, evidence, allowed use, and status. Missing evidence remains `rights_unknown` or `manual_check`; never claim commercial clearance.
7. Apply the completeness and quality gates in [references/vi-system-specification-rubric.md](references/vi-system-specification-rubric.md). Unknown production values and rights remain open checks rather than invented specifications.
8. Emit `vi-system-plan/v1` with evidence, visual genes, rules, applications, scores, hard fails, production unknowns, rights unknowns, and typed handoffs.
9. When new visual examples are required, route them through `gpt-image-brand-identity-studio -> gpt-image-visual-engine -> system-built-in-gpt-image-surface`, with `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.

## Boundaries

This Skill does not choose or redesign a logo, render SVG or HTML, call Playwright or computer-use surfaces, build Office files, export PDFs, claim trademark clearance, publish, or modify Portable, Live, or Current. Multimedia and Office/file owners produce and validate final artifacts.
