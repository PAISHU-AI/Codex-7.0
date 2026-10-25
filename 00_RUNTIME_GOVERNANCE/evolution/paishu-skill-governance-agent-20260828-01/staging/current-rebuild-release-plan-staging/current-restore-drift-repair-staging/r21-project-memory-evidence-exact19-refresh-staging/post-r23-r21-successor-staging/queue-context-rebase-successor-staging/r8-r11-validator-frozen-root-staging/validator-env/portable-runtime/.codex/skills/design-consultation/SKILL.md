---
name: design-consultation
description: Define or improve a product design system covering audience, product posture, typography, color, layout, spacing, motion, components, and accessibility. Use when asked for a design system, brand guidelines, or DESIGN.md.
---

# Design Consultation

## Purpose

Turn product context into a coherent, reusable design system that can guide implementation and review.

## Workflow

1. Gather product type, audience, core job, brand posture, platform, and existing constraints.
2. Read any project-local `DESIGN.md`, component library, and representative screens before proposing changes.
3. Define the visual direction, typography roles, color tokens, spacing rhythm, surfaces, borders, icon style, motion rules, and responsive principles.
4. Define component states and content rules for loading, empty, error, disabled, focus, and permission-limited cases.
5. Explain trade-offs and offer a small set of concrete alternatives only where a real decision is needed.
6. Produce or update `DESIGN.md` only after the user authorizes the write.

## Boundaries

- Keep all artifacts in the current project or requested output path.
- Ask before web research, browser automation, image generation, or persistent writes.
- Do not run home-directory setup, telemetry, dynamic shell sourcing, remote installers, or automatic git commit/push.
- Do not invent brand facts, audience research, or design-system decisions that were not supplied or clearly labeled as proposals.

## Output

Include:

- Design premise and audience.
- Token table for type, color, spacing, radius, elevation, and motion.
- Component and state rules.
- Responsive and accessibility requirements.
- Implementation and verification notes.

Prefer a small system that can be applied consistently over a large catalog of decorative options.
