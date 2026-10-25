---
name: gpt-image-2-character-consistency-studio
description: >-
  Compile character sheets, expression and pose sets, wardrobe variants, reference
  edits, and multi-scene identity-consistent imagery into paihang-image-job/v1.
  Character narrative and IP strategy remain upstream.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Character Consistency Studio

Preserve approved identity anchors across a controlled image family. This vertical
compiles jobs and never invokes the built-in image surface itself.

## Workflow

1. Require an approved character brief and, for identity-sensitive work, usable
   reference images plus consent and usage constraints.
2. Build an identity anchor packet: facial structure, silhouette, proportions,
   age presentation, hair, wardrobe, palette, signature objects, and forbidden
   drift. Do not infer sensitive traits.
3. Separate invariant anchors from allowed variation such as pose, expression,
   camera, lighting, and scene.
4. Compile a reference-aware `paihang-image-job/v1` for a character sheet or each
   bounded variant. Preserve the same anchor packet across the family.
5. Send jobs to `gpt-image-2-visual-engine` and consume only
   `paihang-image-result/v1` results.
6. QA facial and body continuity, wardrobe logic, object continuity, age stability,
   pose anatomy, scene fit, and required glyphs.

## Exclusions

- Character IP strategy, story development, casting, or identity claims.
- Unconsented impersonation, sensitive-attribute inference, or identity swapping.
- Silent face, body, age, wardrobe, or signature-object changes.
- Direct or alternate image execution.

If the built-in surface is unavailable, return `unavailable` or `manual_check`.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
