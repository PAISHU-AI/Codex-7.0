---
name: gpt-image-2-frontend-web
description: >-
  Compile high-fidelity website and web-product reference images into
  paihang-image-job/v1. Owns web art direction, section rhythm, responsive intent,
  readable UI hierarchy, and reference-image QA; implementation remains with the
  frontend or image-to-code owner.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Frontend Web

Create buildable visual references, not production code. This vertical compiles
jobs; the engine executes them.

## Workflow

1. Lock product goal, target viewport, page sections, key content, brand direction,
   interaction intent, and implementation constraints.
2. Choose an art direction and define a shared page bible: grid, typography,
   palette, spacing, material, iconography, image treatment, and density.
3. Prefer large section-specific references when a full-page board would make text
   or components unreadable. Do not crop an old board when a fresh section reference
   is required.
4. Keep hero composition clean, component hierarchy legible, and section rhythm
   varied without nested-container clutter.
5. Compile one or more bounded `paihang-image-job/v1` packets and hand them to
   `gpt-image-2-visual-engine`.
6. Consume the result as a design reference; `image-to-code` or the frontend owner
   performs implementation and must not call the engine directly.

For page slicing, hero composition, variation axes, section rhythm, density, and
series QA, read [web-design-direction-method.md](references/web-design-direction-method.md).

## Exclusions

- Production HTML/CSS/JS, accessibility implementation, or browser testing.
- Exact-layout code-rendered pages reported as generated-image output.
- Mobile-only screen systems.
- Unbounded decorative variants with no implementation purpose.
- Alternate image execution paths.

If UI copy is controlled, exact glyph QA is mandatory.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
