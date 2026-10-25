---
name: gpt-image-ppt-expert
description: >-
  Compile presentation-specific visual systems, slide imagery, cover concepts,
  section dividers, data-story metaphors, and ratio-safe variants into
  paishu-image-job/v1. Deck strategy, slide structure, editable layout, and final
  presentation assembly remain with the deck owner.
license: Proprietary
metadata:
  version: "2.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# GPT-Image PPT Expert

Own the presentation visual asset family, not the presentation file. This vertical
compiles jobs and never invokes the built-in image surface itself.

## Workflow

1. Require the deck owner to provide audience, narrative, slide purpose, ratio,
   approved copy, brand constraints, carrier plan, `pptx_visual_enrichment`, and
   asset inventory.
2. Define one visual thesis and a bounded family: cover hero, section divider,
   realistic scene or object illustration, background texture, reusable motif,
   and closing visual. For formal PPTX, realistic style is a selectable default
   enhancement, not a fixed global theme.
3. Set the asset budget before generation. Cover, section divider, and closing
   pages normally get priority visuals; table-of-contents pages use low-noise
   structural visuals; body pages use realistic scenes or objects only when they
   clarify the slide judgment, typically 30%-60% of body slides.
4. Decide which text must remain editable in the deck. Exclude that text from the
   generated image unless the user explicitly requires in-image typography.
5. Compile one `paishu-image-job/v1` per asset or controlled variant. Include safe
   zones, crop anchors, negative space, continuity anchors, image slot, layer
   order, factual boundary, and exact glyph locks when any in-image text is
   explicitly approved.
6. Send jobs to `gpt-image-visual-engine` and consume only
   `paishu-image-result/v1` results.
7. QA visual-family consistency, slide readability, crop safety, ratio accuracy,
   brand fit, factual integrity, no-text-image compliance, editable-layer
   boundary preservation, and every required glyph.

## Realistic PPT Visual Rules

- Use realistic scenes, environments, objects, hands, desks, products, devices,
  operational workspaces, or business-context imagery only when they support the
  slide's judgment or narrative role.
- Do not create fake real evidence: no invented stores, brands, orders, platform
  screenshots, dashboards, customer conversations, performance results, case
  photos, or regulated claims.
- Without real source material, generate only conditional scenes or neutral
  objects. The deck owner must keep any factual claim in editable text with a
  traceable source.
- Do not bake slide titles, body text, data, charts, tables, platform rules,
  brand promises, or user quotes into generated images unless the deck owner
  has explicitly approved a locked poster-style slide.

## Exclusions

- Deck research, narrative strategy, slide outline, or speaker notes.
- Editable slide construction, chart rendering, or presentation export.
- Reporting a code-rendered slide or exact-layout page as output from the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
- Direct or alternate image execution.

Transparency is ask-first. If the built-in surface cannot be used, return
`unavailable` or `manual_check`; do not silently substitute another path.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
