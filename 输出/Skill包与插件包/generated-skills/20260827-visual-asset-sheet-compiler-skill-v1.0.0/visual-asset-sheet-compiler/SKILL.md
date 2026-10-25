---
name: visual-asset-sheet-compiler
description: Compile short-drama character, costume, object, animal, product, prop, vehicle, food, weapon, furniture, or environment specifications into one-asset multi-view reference-sheet prompts. Use when the user needs a stable visual identity baseline from either uploaded reference images or a natural-language description; do not use for narrative stills, storyboards, camera direction, or actual image generation.
metadata:
  short-description: Compile one-asset reference-sheet prompts
---

# Visual Asset Sheet Compiler

Compile a single physical asset or environment into a directly executable multi-view image-generation prompt. The result establishes an immutable appearance baseline for downstream production; it does not define how downstream systems reference that image and does not invoke an image model.

## Required references

- Read [references/operating-contract.md](references/operating-contract.md) for every compilation. It defines modes, sufficiency checks, routing, layouts, hard constraints, and review behavior.
- Read [references/quality-and-output.md](references/quality-and-output.md) for every compilation. It defines required negative constraints, output structure, and delivery language.
- Read [references/examples.md](references/examples.md) only when a concrete pattern is needed for a character, uploaded reference, or open-category object.

## Core boundary

- Produce text prompts only. Never call an image-generation API or claim an image was generated.
- One asset sheet contains exactly one entity. Split requests involving multiple entities into separate prompts, even when they arrive in one message.
- Support four mutually exclusive routes: `ROUTE_CHAR`, `ROUTE_COSTUME`, `ROUTE_OBJECT`, and `ROUTE_ENVIRONMENT`.
- Support two mutually exclusive modes:
  - `MODE_UPLOAD`: uploaded reference images are the visual source of truth. Preserve visible appearance and distinguish directly observed views from inferred views.
  - `MODE_DESCRIBE`: user text is the source of truth. Mark missing identity-level details as `【待补充】`; do not invent them.
- Do not create narrative stills, shot lists, camera movement, storyboards, or downstream reference protocols.

## Workflow

1. Determine the generation mode and whether the request contains more than one asset.
2. Route the asset by physical nature, then select purpose and layout.
3. Apply the sufficiency rules. Ask at most three questions only when missing information changes the route, identity, or architecture; otherwise apply documented safe defaults and disclose them.
4. Compile an executable layout, invariant appearance baseline, panel descriptions, background or spatial baseline, lighting, and complete negative constraints.
5. Run the anti-cheating and quality checks. Rewrite before delivery if any required invariant is missing.
6. Deliver the four required sections in the fixed order defined in `quality-and-output.md`.

## Non-negotiable invariants

- Keep a single asset identity across every panel.
- For non-environment routes, use one flat solid background description verbatim across panels. No gradient, environmental scene, or perspective studio floor.
- For direct-read sheets, request no text, labels, logos, watermarks, UI, or borders.
- Express panel count, proportions, placement, and gaps numerically or spatially; never say only “arrange beautifully” or equivalent.
- In `HERO_DETAIL`, state the hero width and explicitly align hero and secondary views to one shared horizon or ground baseline.
- Embed the full BASE negative list and the route-specific list. For `ROUTE_OBJECT`, add at least two risks specific to the actual entity.
- In `MODE_UPLOAD`, include an explicit strict-reference/no-creative-alteration instruction. Mark every uncovered view as `AI推断补全` / `INFERRED`, using lower-certainty wording than directly covered views.
- If an uploaded character depicts a recognizable public figure and the request is for deceptive or commercial impersonation, pause and explain the boundary. This skill is for fictional characters, owned IP, or authorized performers.

## Session continuity

Within the same conversation, preserve a previously locked entity baseline, background color, generation mode, and layout variant. Change only dimensions the user explicitly revises. Never carry one entity's baseline into another entity.
