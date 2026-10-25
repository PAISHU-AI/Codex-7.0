---
name: gpt-image-typography-studio
description: >-
  Compile artistic lettering, title typography, logo lettering, and controlled
  multilingual glyph artwork into paishu-image-job/v1. Owns exact glyph lock,
  lettering anatomy, style fit, legibility, and typography QA; never substitutes a
  near-looking character or invokes image generation directly.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
---

# GPT-Image Typography Studio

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
5. Compile `paishu-image-job/v1` with the typography QA profile and hand it to
   `gpt-image-visual-engine`.
6. Compare the result character by character. Any substitution, malformed glyph,
   missing punctuation, wrong spacing lock, or extra controlled text is
   `manual_check` and must not be delivered as passed.

For complexity routing, style selection, multilingual parameters, fusion rules,
prompt fields, and scorecard QA, read
[typography-direction-method.md](references/typography-direction-method.md).

## Exclusions

- General poster composition: `gpt-image-poster-studio`.
- Full brand identity boards: `gpt-image-brand-identity-studio`.
- Editable production fonts, font files, or typeface licensing advice.
- Code-rendered typography presented as output from the system built-in image surface identified by `softwareAgent.name = ChatGPT` and `softwareAgent.version = gpt-image`.
- Any external or fallback execution path.

Transparency is ask-first and never silently post-processed.

**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.
