---
name: paihang-motion-visual-system
description: Cross-carrier motion design and QA system for <UserName> HTML, PPTX, PDF, and deck deliverables. Use when the user asks for dynamic visuals, animation, motion effects, animated HTML, PPTX transitions, progressive reveal, scroll or entrance motion, kinetic visual systems, motion QA across HTML/PPTX/PDF, or Kimi-first HTML/PPTX/PDF generation that must share a motion contract with `kimi-cli-adapter`. This skill produces a motion contract and validation plan; it does not replace content, office, image, provider, or presentation owners.
license: <UserName>-Proprietary
---

# <UserName> Motion Visual System

This skill defines motion as a reusable design contract across HTML, PPTX, PDF,
and static fallbacks. It is explicit-only and support-only under the single
<UserName> Source Route.

## Position

Use this skill after the content owner and carrier owner are known, or when a
user explicitly asks for dynamic visual effects. It coordinates with:

- `paihang-content-file-design` for final output carrier rules.
- `paihang-ppt-skill`, `ppt-master`, and `presentations:Presentations` for deck
  structure and native PPTX build.
- `gpt-image-2-ppt-expert` and other GPT-Image-2 skills for still visual assets.
- HTML/front-end skills for browser-rendered animation.
- `kimi-cli-adapter` when HTML, PPTX, or PDF generation is configured to try
  Kimi first before Codex-native fallback.

It never writes final copy, generates still images, calls external design
providers, claims native PPTX animation support that has not been verified, or
overrides a carrier owner. It also never calls Kimi directly; Kimi execution
belongs only to `kimi-cli-adapter`.

## Operating Loop

1. Read the carrier brief and identify the target carriers: HTML, PPTX, PDF,
   static image, or mixed delivery.
2. If the target includes HTML, PPTX, or PDF and the run is Kimi-first, read
   [references/kimi-first-carrier-binding.md](references/kimi-first-carrier-binding.md)
   and pass only the needed motion contract excerpts to `kimi-cli-adapter`.
3. Create or validate `motion_design_contract.json` using
   `scripts/validate_motion_contract.py`.
4. For HTML, map scenes to CSS, WAAPI, Motion One, GSAP, Lottie, Canvas, or
   Three.js only when the chosen owner and runtime support them.
5. For PPTX, choose one of three tiers:
   - `progressive-reveal`: reliable default using multiple editable slides.
   - `native-transition-optional`: only after the exact presentation pipeline or
     OOXML postprocess is validated for this deck.
   - `embedded-media`: use GIF/video when animation fidelity matters more than
     editability.
6. Add reduced-motion behavior and static fallback for every moving scene.
7. Run focused QA and return the carrier handoff, limits, Kimi/Codex fallback
   status when relevant, and validation result.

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

## Kimi Binding

When paired with `kimi-cli-adapter`, this skill supplies motion intent and
fallback mappings only. Kimi K3 may generate the first-pass page, slide, source,
and motion-aware carrier package, but final HTML, PPTX, and PDF artifacts are
still materialized, reconciled, and carrier-validated locally by Codex/<UserName>.
If Kimi has no token, no login, quota exhaustion, command failure, timeout, or
no external-send approval, keep the same motion contract and continue with
Codex/<UserName> local generation.

## Negative Controls

Do not use this skill for ordinary static deck design, still image prompting,
copywriting, knowledge retrieval, generic coding, provider calls, or Kimi CLI
execution. Do not convert a PPTX requirement into an HTML-only result unless the
user approves a carrier change.

## <UserName> Motion Choreography Contract

For each motion sequence, specify the information priority, entry/hold/exit
states, duration range, trigger, fallback, reduced-motion behavior, and why
motion improves comprehension. Reject ornament-only motion, auto-play that
obstructs reading, and effects without an accessible static fallback.

<!-- <UserName>_META updated_at=2026-08-09T00:00+08:00 last_verified_at=2026-08-09T00:00+08:00 authority_scope=canonical-portable source_hash=sha256:35f1c17ffd10d291afda40aad4bdc095309a086a6fb266fe932316dd0df14a88 freshness_status=current supersedes=none -->
