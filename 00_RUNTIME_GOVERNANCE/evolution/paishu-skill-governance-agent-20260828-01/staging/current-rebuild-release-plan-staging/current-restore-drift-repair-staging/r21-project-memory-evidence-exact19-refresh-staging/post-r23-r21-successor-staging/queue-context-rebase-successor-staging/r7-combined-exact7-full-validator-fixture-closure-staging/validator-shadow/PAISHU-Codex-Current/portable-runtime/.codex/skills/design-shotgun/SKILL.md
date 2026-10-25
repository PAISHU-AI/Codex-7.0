---
name: design-shotgun
description: Explore several concrete UI design directions for a product screen or page, compare their trade-offs, and converge on an approved direction. Use when asked to explore designs, show options, create variants, or run a visual brainstorm.
---

# Design Shotgun

## Purpose

Create a small, comparable set of design directions before implementation so the user can choose a clear visual and interaction path.

## Workflow

1. Gather audience, job to be done, existing product context, user flow, constraints, and edge cases.
2. Read project-local `DESIGN.md` and existing component patterns when available.
3. Propose two to four genuinely different directions, each with layout, type, color, interaction, and trade-off notes.
4. If visual assets are requested and available, create project-local previews under a user-approved output path.
5. Compare directions against task clarity, accessibility, responsive behavior, implementation cost, and brand fit.
6. Record the selected direction and unresolved decisions before implementation.

## Boundaries

- Do not open a browser, call a network service, generate media, or write files without user authorization.
- Keep previews and metadata in the current project or requested output path.
- Do not run Claude/gstack setup, home-directory writes, telemetry, dynamic shell sourcing, remote installers, or automatic git commit/push.
- Do not treat an unapproved variant as the project's design source of truth.

## Output

For each direction, provide:

- Name and visual premise.
- Screen structure and key states.
- Typography, color, spacing, and motion choices.
- Accessibility and responsive notes.
- Trade-offs and recommendation.

End with the chosen direction, evidence for the choice, and a short handoff brief for implementation.
