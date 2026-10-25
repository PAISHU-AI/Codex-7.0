# Typography Direction Method

Read When: controlled text needs a deliberate lettering direction rather than a generic style adjective.

Owner: `gpt-image-2-typography-studio`.

Validation: `python3 scripts/validate_pai_zong_nb_full_intake.py` and `python3 scripts/validate_gpt_image_2_skill_system.py --run-tests`.

## Complexity route

- Simple: one short string, one language, one hierarchy, minimal material treatment.
- Standard: title plus subordinate line, controlled composition, one or two compatible
  lettering treatments.
- Complex: multilingual, multiple hierarchy levels, fusion of styles, cultural references,
  or dense glyph constraints. Complex work requires a glyph-by-glyph ledger and explicit
  fallback when the image result cannot be verified.

## Style library

Route by meaning and usage rather than selecting randomly. The bounded library includes:
geometric sans, humanist sans, neo-grotesk, editorial serif, high-contrast display,
slab, monoline, brush, ink, seal-inspired, calligraphic, blackletter-inspired, rounded,
pixel, stencil, cut-paper, inflated, chrome, glass-like, carved, stitched, neon, and
organic/material lettering. A style label is incomplete until anatomy and material
parameters are set.

## Parameter contract

Record language/script, exact string, reading order, casing, line breaks, glyph count,
width, weight, contrast, terminals, stroke behavior, counters, rhythm, spacing, baseline,
alignment, depth, texture, edge, color, background, lighting, composition, and prohibited
extra text. For mixed scripts, specify hierarchy and visual compatibility without forcing
one script into another script's anatomy.

## Fusion rules

Use at most two primary style families unless the brief proves a third. State which
properties come from each family and preserve legibility. Material effects must not erase
counters, punctuation, diacritics, or small strokes. Cultural references require accurate,
non-caricatured handling.

## Output packet

Return objective, complexity, style rationale, exact-glyph ledger, parameter matrix,
composition, background/material direction, forbidden changes, one primary prompt, bounded
variant axes, and QA. Do not promise an editable font file or claim typeface licensing.

## QA

Check every glyph, punctuation mark, line break, spacing lock, reading order, hierarchy,
anatomy consistency, material legibility, unwanted text, and source fidelity. A single
controlled-text error makes the result `manual_check`. Only `gpt-image-2-visual-engine`
may execute the compiled image job.

## Provenance note

This is a clean-room <UserName> method absorption from the user-owned source asset
`font-design-prompt-generator`. No alternate model, code-rendered text, or direct image
execution path was retained.

## Final evaluation binding

Accept only when the registry stays single-owner, complexity/mixed-script/glyph cases pass,
no code-rendered or alternate path appears, and the source hash is unchanged. Local
structure/test evidence is `observed`; generated glyph quality remains `planned`.
