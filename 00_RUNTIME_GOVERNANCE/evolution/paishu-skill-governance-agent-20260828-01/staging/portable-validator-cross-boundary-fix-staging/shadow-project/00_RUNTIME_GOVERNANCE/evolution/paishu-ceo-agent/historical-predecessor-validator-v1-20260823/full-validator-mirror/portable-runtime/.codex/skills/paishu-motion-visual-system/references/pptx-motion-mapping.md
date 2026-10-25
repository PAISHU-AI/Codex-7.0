# PPTX Motion Mapping

PPTX is primarily an editable presentation carrier. Its motion fidelity depends
on the builder and validation path available in the current task.

## Tier 1: Progressive Reveal

Use this by default. Build separate slides for each meaningful state:

- cover title reveal;
- section divider reveal;
- process step advance;
- before/after comparison;
- callout emphasis.

This is reliable, editable, and export-safe. It increases slide count, so keep
the number of reveals intentional.

## Tier 2: Native Transition Optional

Use only when the exact pipeline supports it and validation is available. For a
PowerPoint OOXML postprocess, keep:

- the original PPTX;
- the motion contract;
- the affected slide relationship list;
- the validator output;
- a static fallback.

Do not claim native animations when local artifact documentation or tooling does
not expose a stable animation API.

## Tier 3: Embedded Media

Use GIF or video when fidelity matters more than editability. This works for:

- looping ambient page backgrounds;
- short data or process demonstrations;
- kinetic title openers.

Risks: larger files, export variance, autoplay differences, and reduced editing.
Always include a poster frame or static equivalent.
