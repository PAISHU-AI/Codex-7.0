---
name: gpt-image-2-collage-editor
description: >-
  Compile reference-image scrapbook, ledger-style collage, and editorial cutout
  edits into paihang-image-job/v1. Requires source images, locks subject identity and
  factual attributes, declares allowed decoration changes, and consumes only the
  visual engine result.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Collage Editor

This is a reference-image edit vertical. It does not create a substitute subject
from text and does not invoke the built-in surface directly.

## Workflow

1. Require every source image needed to preserve the subject. If a required image
   is missing, stop and ask for it.
2. Inventory identity anchors, real attributes, object count, proportions, colors,
   logos, and details that must remain unchanged.
3. Define the collage system: crop count, white-border cutouts, paper/tape/label
   vocabulary, layering, palette, density, and focal order.
4. Separate `must_preserve`, `may_change`, and `forbidden`. Do not invent real
   product features, clothing details, pet markings, food ingredients, or labels.
5. Compile an `edit` job with required references and hand it to
   `gpt-image-2-visual-engine`.
6. QA source fidelity, cutout integrity, occlusion, object count, and exact glyphs.

For reference sufficiency, collage routing, style adaptation, compiled edit fields,
and the eight-gate QA, read
[ledger-collage-method.md](references/ledger-collage-method.md).

## Exclusions

- Financial ledgers or bookkeeping.
- Collage without a required source image.
- Silent subject replacement or factual embellishment.
- Code-rendered grid pages presented as generated-image output.
- Any alternate execution path.

Transparency remains ask-first; white-border cutouts do not imply an alpha file.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
