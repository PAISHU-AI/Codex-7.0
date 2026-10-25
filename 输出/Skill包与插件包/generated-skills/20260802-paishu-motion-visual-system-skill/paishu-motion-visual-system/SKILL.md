---
name: paishu-motion-visual-system
description: Cross-carrier motion design and QA system for PAISHU HTML, PPTX, and deck deliverables. Use when the user asks for dynamic visuals, animation, motion effects, animated HTML, PPTX transitions, progressive reveal, scroll or entrance motion, kinetic visual systems, or motion QA across HTML and PPTX. This skill produces a motion contract and validation plan; it does not replace content, office, image, or presentation owners.
license: PAISHU-Proprietary
---

# PAISHU Motion Visual System

This skill defines motion as a reusable design contract across HTML, PPTX, PDF,
and static fallbacks. It is explicit-only and support-only under the single
PAISHU Source Route.

## Position

Use this skill after the content owner and carrier owner are known, or when a
user explicitly asks for dynamic visual effects. It coordinates with:

- `paishu-content-file-design` for final output carrier rules.
- `paishu-ppt-skill`, `ppt-master`, and `presentations:Presentations` for deck
  structure and native PPTX build.
- `gpt-image-2-ppt-expert` and other GPT-Image-2 skills for still visual assets.
- HTML/front-end skills for browser-rendered animation.

It never writes final copy, generates still images, calls external design
providers, claims native PPTX animation support that has not been verified, or
overrides a carrier owner.

## Operating Loop

1. Read the carrier brief and identify the target carriers: HTML, PPTX, PDF,
   static image, or mixed delivery.
2. Create or validate `motion_design_contract.json` using
   `scripts/validate_motion_contract.py`.
3. For HTML, map scenes to CSS, WAAPI, Motion One, GSAP, Lottie, Canvas, or
   Three.js only when the chosen owner and runtime support them.
4. For PPTX, choose one of three tiers:
   - `progressive-reveal`: reliable default using multiple editable slides.
   - `native-transition-optional`: only after the exact presentation pipeline or
     OOXML postprocess is validated for this deck.
   - `embedded-media`: use GIF/video when animation fidelity matters more than
     editability.
5. Add reduced-motion behavior and static fallback for every moving scene.
6. Run focused QA and return the carrier handoff, limits, and validation result.

## Motion Contract

Always prefer an explicit contract over scattered animation notes. The contract
must contain:

- `version`: currently `motion-contract/v1`.
- `asset_id`: stable slug for the deck or page.
- `carriers`: list such as `["html", "pptx"]`.
- `principles`: timing, pacing, tone, density, and restraint rules.
- `scenes`: one object per animated moment with HTML and PPTX mappings.
- `qa`: browser, PPTX, reduced-motion, static fallback, and accessibility checks.

Read [references/motion-contract.md](references/motion-contract.md) before
drafting or modifying the contract.

## HTML Boundary

HTML may provide true runtime motion. Keep animation tied to meaning: reveal,
emphasis, navigation, comparison, or spatial continuity. Avoid decorative loops
that compete with reading. Read
[references/html-animation-boundary.md](references/html-animation-boundary.md)
before selecting libraries or runtime effects.

## PPTX Boundary

PPTX animation support depends on the actual build path. When a stable native
animation API is not available, progressive reveal is the reliable default.
Read [references/pptx-motion-mapping.md](references/pptx-motion-mapping.md)
before promising transitions, entrance effects, or embedded motion.

## QA

For HTML:

- Check desktop and mobile viewport screenshots.
- Check console errors and missing assets.
- Check `prefers-reduced-motion`.
- Confirm motion does not block reading or controls.

For PPTX:

- Unzip or inspect the produced PPTX.
- Verify slide count, media references, and static fallback state.
- Render or preview the deck when tooling is available.
- If a native transition postprocess is used, lint the affected OOXML and keep a
  reversible source contract.

Read [references/reduced-motion-qa.md](references/reduced-motion-qa.md) before
final closeout.

## Negative Controls

Do not use this skill for ordinary static deck design, still image prompting,
copywriting, knowledge retrieval, generic coding, provider calls, or Kimi CLI
execution. Do not convert a PPTX requirement into an HTML-only result unless the
user approves a carrier change.
