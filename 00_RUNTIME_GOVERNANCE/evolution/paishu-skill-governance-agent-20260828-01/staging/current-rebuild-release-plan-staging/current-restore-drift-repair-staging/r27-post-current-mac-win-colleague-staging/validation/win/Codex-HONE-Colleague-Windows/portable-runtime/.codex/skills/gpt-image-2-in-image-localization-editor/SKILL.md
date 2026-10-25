---
name: gpt-image-2-in-image-localization-editor
description: >-
  Compile reference-bound edits that replace approved in-image text across
  languages while preserving composition, objects, brand assets, and visual style
  into paihang-image-job/v1. Translation approval remains upstream.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 In-Image Localization Editor

Replace approved text in an existing image without silently redesigning the image.
This vertical compiles edit jobs and never invokes the built-in surface itself.

## Workflow

1. Require the source image, source locale, target locale, approved translation,
   locked brand terms, text-region map, reading order, and rights confirmation.
2. Build an exact glyph ledger for every source region: approved target text,
   punctuation, numerals, capitalization, line-break preference, and no-change
   regions.
3. Define preservation anchors for composition, people, products, logo, palette,
   texture, lighting, icons, and crop.
4. Compile one reference-bound edit `paihang-image-job/v1`. Scope edits only to the
   approved text regions and explicitly forbid content invention or redesign.
5. Send the job to `gpt-image-2-visual-engine` and consume only a
   `paihang-image-result/v1` result.
6. Perform region-by-region glyph QA, translation match, reading-order checks,
   overflow checks, preservation checks, and target-locale review.

## Exclusions

- Translation authorship, terminology approval, legal review, or cultural claims.
- Localization without a supplied reference image and approved target text.
- Silent composition, identity, product, logo, or brand changes.
- Alpha-channel post-processing or alternate execution.
- Direct image execution.

Transparency is ask-first. If the built-in surface is unavailable, return
`unavailable` or `manual_check`.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
