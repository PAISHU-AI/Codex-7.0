---
name: plan-design-review
description: Review and improve the UI and UX decisions in an implementation plan before coding. Use when asked to critique a design plan, review UX decisions, or check a planned interface.
---

# Plan Design Review

## Purpose

Find missing design decisions in a plan and add precise guidance before implementation. The output is an improved plan, not code and not a live-site audit.

## Workflow

1. Read the plan, project conventions, existing `DESIGN.md`, and nearby UI patterns.
2. Clarify the target user, job to be done, primary action, navigation model, and success signal.
3. Map component hierarchy, content density, responsive behavior, keyboard path, and accessibility requirements.
4. Cover loading, empty, error, permission, offline, long-content, and first-use states.
5. Identify generic or decorative decisions that do not serve the task; replace them with specific choices.
6. Mark each gap by impact and write an implementation-ready decision into the plan.

## Boundaries

- Do not change source code or silently rewrite a user's plan.
- Make only user-authorized edits to the current project plan.
- Ask before browser automation, screenshots, network research, or generated visual assets.
- Do not run Claude/gstack setup, home-directory writes, telemetry, dynamic shell sourcing, remote installers, or git commit/push.

## Output

```text
计划审查：
- [P1/P2/P3] missing decision, why it matters, and proposed wording

验收条件：
- user flow, states, responsive behavior, and accessibility checks
```

Keep the review specific enough that an implementation skill can execute it without guessing.
