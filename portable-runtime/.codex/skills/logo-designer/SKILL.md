---
name: logo-designer
description: Compile an evidence-grounded logo brief, distinct concept directions, evaluation rubric, and user-selection receipt. Use for explicit logo direction and selection work, not direct rendering or trademark clearance.
---

# Logo Designer

Turn verified brand inputs into a decision packet for logo direction. The Skill owns the brief, concept logic, comparison, and selection gate; visual production stays with the registered image owner.

## Entry evidence

Require the approved brand name and spelling, offer, audience, differentiators, personality, primary applications, existing assets, desired and rejected patterns, cultural constraints, known legal constraints, and provenance for supplied references, fonts, icons, stock, or other third-party material. Label material claims `provided`, `observed`, `inferred`, or `unknown`. Missing rights evidence remains `rights_unknown` and cannot support a commercial-clearance claim.

## Workflow

1. Define what the mark must communicate and rank the real use cases, including small-size and monochrome needs.
2. Review the category for overused symbols and confusion risks. Do not claim trademark clearance.
3. Develop a bounded set of meaningfully different concept hypotheses using the brand name, category context, and core value. Each direction needs its own recognition device and rationale; color changes do not create a new direction.
4. For each direction, specify mark type, monochrome intent, silhouette, negative-space logic, wordmark relationship, proportion, clear-space logic, smallest-use test, application strengths, evidence coverage, and risks.
5. Score every direction using [references/logo-concept-and-selection-rubric.md](references/logo-concept-and-selection-rubric.md). Explain each score and reject any hard-fail direction.
6. Send only qualifying, genuinely distinct directions to the registered visual chain: `gpt-image-brand-identity-studio -> gpt-image-visual-engine -> system-built-in-gpt-image-surface`, with `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
7. Requalify every returned visual artifact before presentation: verify exact brand glyphs, monochrome behavior, the smallest required size, silhouette, construction integrity, reference independence, provenance, and credible confusion risks. Failed artifacts are repaired or excluded; unreadable evidence, glyph mismatch, unresolved rights, or credible similarity risk returns `manual_check` rather than a clearance claim.
8. Present only qualifying, genuinely distinct options for user comparison. Until the user explicitly chooses, return `waiting_user_selection` with `final_selection=user_required`; no owner or score may select on the user's behalf.
9. After the user chooses, bind concept ID, artifact ID, visual checks, rights unknowns, user approval, and unresolved risks in `logo-selection-receipt/v1` for `vi-system-designer`.

## Boundaries

This Skill does not render SVG, HTML, or other carrier code; call Playwright or computer-use surfaces; generate images outside the registered visual chain; promise originality; perform trademark clearance; invent verified CMYK or spot-color values; choose for the user; publish; or modify Portable, Live, or Current.
