# Ledger Collage Method

Read When: multiple supplied images must become a structured ledger-like collage while preserving real subjects and facts.

Owner: `gpt-image-2-collage-editor`.

Validation: `python3 scripts/validate_pai_zong_nb_full_intake.py` and `python3 scripts/validate_gpt_image_2_skill_system.py --run-tests`.

“Ledger” here means an organized visual record, not accounting or financial bookkeeping.

## Phase 1: identify and route

Inventory each source image, subject identity, object count, real attributes, labels, image
quality, crop tolerance, orientation, and required factual relationships. Then decide:

- whether every required reference is attached and viewable;
- whether identity/object fidelity can survive the requested crop and overlap;
- whether the result is chronological, categorical, scrapbook-like, comparison-led, or
  evidence-led;
- whether exact text, sequence, captions, numbering, or dates require a glyph ledger;
- whether the request is actually a financial ledger, a free-form new image, or another
  owner’s task.

Stop when a required reference is missing or insufficient. Do not replace it with a
text-invented subject.

## Phase 2: adapt the collage system

Choose a layout logic, focal order, crop count, border/cutout treatment, overlap and
occlusion policy, paper/tape/label vocabulary, density, palette, texture, caption placement,
and negative space. Match style to the source set and user purpose; preserve identity
anchors, product details, clothing, pet markings, ingredients, and labels.

## Compiled edit fields

Return `reference_inventory`, `must_preserve`, `may_change`, `forbidden`, `layout_logic`,
`focal_order`, `crop_plan`, `occlusion_budget`, `material_vocabulary`, `exact_glyphs`,
`output_dimensions`, `edit_instruction`, and `qa_checks`. Every reference ID must be used or
explicitly excluded with a reason.

## Eight-gate QA

1. reference completeness;
2. subject and object identity;
3. attribute and factual fidelity;
4. crop/cutout integrity;
5. overlap and occlusion safety;
6. sequence/category logic;
7. exact text and numbering;
8. output format, transparency request, and visual coherence.

Any failed identity, fact, missing-reference, or glyph gate is `manual_check`. The vertical
only compiles an `edit` job; `gpt-image-2-visual-engine` remains the sole executor.

## Provenance note

This is a clean-room <UserName> method absorption from the user-owned source asset
`taizhang-collage-prompter`. Alternate-model wording was removed; there is no direct or
fallback still-image path.

## Final evaluation binding

Accept only when the registry stays single-owner, all eight gates and missing-reference
cases pass, no invented subject or alternate execution appears, and the source hash is
unchanged. Local structure/test evidence is `observed`; image-quality evidence is `planned`.
