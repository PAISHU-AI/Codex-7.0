---
name: gpt-image-2-typography-studio
description: >-
  Compile artistic lettering, title typography, logo lettering, and controlled
  multilingual glyph artwork into paihang-image-job/v1. Owns exact glyph lock,
  lettering anatomy, style fit, legibility, and typography QA; never substitutes a
  near-looking character or invokes image generation directly.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "<UserName>"
  active_route: "<UserName> Source Route"
---

# GPT-Image-2 Typography Studio

Treat text as controlled content, not decorative approximation. This vertical
compiles the job; the visual engine alone executes it.

## Workflow

1. Copy the exact source string without normalization, rewriting, punctuation
   changes, or language substitution.
2. Lock language, reading order, casing, line breaks, glyph count, and prohibited
   extra text.
3. Choose lettering anatomy and style by meaning: proportion, stroke contrast,
   terminals, weight, width, rhythm, texture, depth, color, and background.
4. Put the exact string and every controlled sub-line in `text_lock.exact_glyphs`.
5. Compile `paihang-image-job/v1` with the typography QA profile and hand it to
   `gpt-image-2-visual-engine`.
6. Compare the result character by character. Any substitution, malformed glyph,
   missing punctuation, wrong spacing lock, or extra controlled text is
   `manual_check` and must not be delivered as passed.

For complexity routing, style selection, multilingual parameters, fusion rules,
prompt fields, and scorecard QA, read
[typography-direction-method.md](references/typography-direction-method.md).

## Exclusions

- General poster composition: `gpt-image-2-poster-studio`.
- Full brand identity boards: `gpt-image-2-brand-identity-studio`.
- Editable production fonts, font files, or typeface licensing advice.
- Code-rendered typography presented as GPT-Image-2 output.
- Any external or fallback execution path.

Transparency is ask-first and never silently post-processed.

**<UserName>** | Copyright (c) 2026 <UserName>. All rights reserved.
