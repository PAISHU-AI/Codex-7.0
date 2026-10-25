# Commercial Content Image Chain

## Read When

Before creating, auditing, or revising commercial selling materials that need strategy analysis, ad copy, and image generation.

## Owner

Office Expert + Content Expert + Multimedia Expert.

## Update Trigger

The default commercial content skill chain, platform selling workflow, or image-production route changes.

## Validation

Check `image-generation-governance-style.md`, `skill-router-style.md`, and the generated image registry remain consistent.

## Purpose

This document records the project-level instruction for commercial content production inside the legacy compatibility-group PAISHU Codex runtime.

Commercial selling materials include training-pack posters, Xianyu / Xiaohongshu listings, ecommerce assets, product ads, course-pack sales images, carousel copy, teaser pages, and image-ad campaigns.

## Default Chain

Use this workflow in order under `PAISHU Source Route`:

1. `content-strategy-master`: diagnose audience, buying scene, pain point, offer ladder, objections, proof, compliance risk, and channel angle.
2. `ad-copywriter`: produce slogan, headline, subhead, body copy, CTA, listing text, teaser copy, and platform-safe wording.
3. Matching GPT-Image-2 vertical owner: compile the finalized visual demand into `paishu-image-job/v1`.
4. `gpt-image-2-visual-engine`: uniquely invoke the system built-in GPT-Image-2 surface and return `paishu-image-result/v1`.

Typical owners are `gpt-image-2-poster-studio` for posters/image ads and `gpt-image-2-ecommerce-visual-studio` for main images, SKU variants, packaging, food/product photography, and ratio variants. The generated registry decides the owner; the engine never does.

## Operating Rules

- Analysis comes before copy. Copy comes before image generation.
- The selling point must match the actual product, delivery method, audience maturity, and channel.
- For AI / Codex / training-pack products, describe the offer as non-official tutorial resources, templates, workflow packs, or learning materials unless official authorization is verified.
- Do not create false urgency, fake platform policy statements, invented performance promises, fake endorsements, or unsupported price comparisons.
- Apply the content-production knowledge gate before final or near-final public-facing copy: read relevant local knowledge first; ask the user for missing source material when none exists.
- In old assets this may still be labeled `Content / Creative compatibility group`; in canonical portable assets it belongs inside `PAISHU Source Route`.

## Acceptance Checks

- Audience and buying-scene logic are visible in the output or internal route.
- Copy includes a clear hook, value point, proof or teaser, and CTA.
- The compiled image job matches the copy, platform, and target-user emotion.
- Compliance-sensitive claims are verified, softened, or explicitly marked as needing user confirmation.
- The final delivery can be used directly for listing, posting, or image generation.

## Related Runtime Files

- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/image-generation-governance-style.md`
- `portable-runtime/.codex/skills/gpt-image-2-visual-engine/registry/image-generation-registry.json`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/skill-router-style.md`
- `portable-runtime/.codex/skills/yonghu-preferences/user-skills/installed-professional-skills-index.md`
