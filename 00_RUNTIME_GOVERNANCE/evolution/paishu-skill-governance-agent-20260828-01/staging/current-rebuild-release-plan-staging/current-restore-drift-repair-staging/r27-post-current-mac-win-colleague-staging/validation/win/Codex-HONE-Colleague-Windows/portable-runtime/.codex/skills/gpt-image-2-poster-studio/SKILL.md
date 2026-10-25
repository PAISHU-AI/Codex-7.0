---
name: gpt-image-2-poster-studio
description: >-
  Compile campaign posters, event posters, product posters, image ads, and key
  visuals into paihang-image-job/v1 for the GPT-Image-2 visual engine. Owns poster
  hierarchy, composition, copy lock, series DNA, and poster QA; does not own selling
  strategy, long-form copy, exact-layout code cards, or direct image execution.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Poster Studio

Own the poster/KV visual decision, then compile one engine job. This vertical never
invokes image generation directly.

## Workflow

1. Lock purpose, audience, placement, ratio, required copy, brand constraints, and
   reference assets. Ask at most two decision-critical questions.
2. Define one visual thesis: subject, composition, hierarchy, palette, lighting,
   material, negative space, and attention path.
3. For a series, lock shared visual DNA and vary only the declared theme variables.
4. Put every required on-image string into `text_lock.exact_glyphs`. Keep title,
   subtitle, information, and CTA hierarchy explicit.
5. Compile `paihang-image-job/v1` with `vertical_skill` set to this Skill,
   `direct_invocation_by_vertical: false`, and the poster QA profile.
6. Hand the job to `gpt-image-2-visual-engine`; consume only
   `paihang-image-result/v1`.

## Poster QA

- Message hierarchy reads at thumbnail size.
- Required glyphs match exactly; visual similarity is not enough.
- Subject and copy do not collide; safe zones survive the target crop.
- Contrast, spacing, and focal path support the intended channel.
- Series variants keep the same identity anchors.
- A prompt-only response is not a generated poster.

## Exclusions

- Selling logic and campaign copy: upstream content owners.
- Standalone artistic lettering: `gpt-image-2-typography-studio`.
- Reusable brand identity system: `gpt-image-2-brand-identity-studio`.
- Exact-layout HTML/CSS social cards: the named code-rendered card owner.
- Any alternate or external image execution path.

Transparency remains ask-first. Built-in unavailability returns `unavailable` or
`manual_check`, never a fallback.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
