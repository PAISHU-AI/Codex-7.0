---
name: brand-logo-strategy-compiler
description: >-
  Compile a source-grounded logo brief, distinct concept hypotheses, comparison
  rubric, recommendation, and approval-ready handoff when a brand specifically
  needs a new logo direction or a structured selection among logo concepts. Do
  not use for drawing final marks, generic graphic design, trademark clearance,
  or an existing-logo VI rollout.
license: Proprietary
metadata:
  version: "0.1.0-candidate"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  candidate_status: "staged-only"
  primary_owner: "paishu-cbo-agent"
  mutation_authority: false
  source_attribution: "See candidate-manifest.json"
---

# Brand Logo Strategy Compiler

Turn approved brand evidence into a decision-ready logo strategy packet. This
Skill plans and evaluates concepts; it does not draw, render, publish, register,
or silently choose the final identity.

## Activation boundary

Use when the requested deliverable is specifically a logo brief, logo concept
strategy, concept comparison, or logo-selection QA. If the user already has an
approved logo and wants a wider identity system, route to the VI-system planner.
Do not activate for ordinary posters, page layout, interface icons, or general
visual polish.

## Evidence gate

Collect brand name and approved spelling, category, audience, promise,
differentiators, personality, intended applications, existing assets,
competitors or collision concerns, likes, dislikes, and legal or cultural
constraints. Mark every material input as `provided`, `observed`, `inferred`, or
`unknown`. Ask only for missing information that would materially change the
concept direction; do not invent brand facts.

## Workflow

1. Write one logo job statement: what the mark must signal, to whom, and where.
2. Record recognition, reproduction, rights, language, and application limits.
3. Develop two to four meaningfully different construction hypotheses. Change
   the idea, not merely color or styling. Explain the brand evidence behind each.
4. Define wordmark, lettermark, symbol, combination, or emblem behavior only
   where it fits the name and applications.
5. Compare the hypotheses using the rubric in
   [references/logo-decision-rubric.md](references/logo-decision-rubric.md).
6. Recommend one direction with trade-offs and evidence, but keep
   `final_selection=user_required` until the user explicitly approves it.
7. Compile the packet defined in
   [references/output-contract.md](references/output-contract.md).

## Ownership and handoff

- `paishu-cbo-agent` owns brand strategy, concept rationale, recommendation, and
  selection governance.
- Multimedia owns still-image execution. When visual exploration is authorized,
  hand the approved packet to `gpt-image-2-brand-identity-studio`, then to the
  sole built-in image execution chain.
- Content Design coordinates a final multi-carrier content package.
- The Office/file owner controls editable manuals, presentations, documents,
  exports, and carrier QA.

The user may reject, combine, or request revision of any recommendation. Do not
convert a recommendation into approval. Do not claim a concept is original,
registrable, collision-free, or production-ready without the matching human and
legal review.

## Technical and color boundary

Return strategy, specifications, and handoff data only. Do not produce a
code-rendered mark or invoke an external service. Record digital color values
only when supplied or measured from an approved asset. Print-conversion and
spot-color claims require a verified production profile or physical swatch;
otherwise mark them `production_check_required`.

## Completion

Return `complete`, `waiting_input`, or `manual_check` with evidence coverage,
concept comparison, recommended direction, unresolved risks, user selection
state, and next owner.

