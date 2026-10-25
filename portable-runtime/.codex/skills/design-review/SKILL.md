---
name: design-review
description: Review implemented web, mobile, desktop, dashboard, landing, and product interfaces for hierarchy, usability, accessibility, responsive behavior, and visual quality. Use when asked to audit, QA, polish, fix, or check a UI.
---

# Design Review

## Purpose

Evaluate an implemented interface against its product goal and existing design system, then produce prioritized, actionable findings. This is a passive Codex skill; it does not start a setup process.

## Workflow

1. Identify the target surface, user, primary task, viewport scope, and available evidence.
2. Read project-local `DESIGN.md`, UI conventions, and relevant source before judging consistency.
3. Review information hierarchy, layout, density, typography, color, states, interaction feedback, accessibility, and responsive behavior.
4. Check empty, loading, error, permission, and long-content states.
5. When the primary task is testable, run a novice-resistance hypothesis pass: attempt it as a first-time, tech-resistant user, then retain only friction reproduced with observable task evidence. Persona complaints alone are not findings.
6. Classify findings as P1 task-blocking, P2 important friction, or P3 polish.
7. For each finding, state evidence, user impact, smallest useful fix, and how to verify it.

## Proposed designs and visual regressions

For a Figma proposal, screenshot, or unimplemented layout, mark observations as design hypotheses and identify what evidence is missing. Compare against the stated task and design system; do not claim runtime behavior or accessibility has passed without an implemented surface. For a visual regression, compare matching viewport and state, identify the exact changed element, and distinguish intentional design changes from defects. Include navigation, keyboard, feedback, error recovery, and whether text fits at target widths when evidence permits.

## Safety and scope

- Stay passive until the user requests a change.
- Read and write only the current project or the user-requested output path.
- Ask before browser automation, screenshots, network access, persistent file writes, or external services.
- Never run home-directory setup, telemetry, dynamic shell sourcing, remote installers, or automatic git commit/push.
- Do not require a clean git tree, stash user work, or overwrite unrelated edits.

## Output

Use findings first:

```text
发现：
- [P1/P2/P3] evidence and impact

修复建议：
- smallest useful change

验证：
- concrete check or viewport
```

Prefer focused fixes over a broad redesign unless the user explicitly requests redesign.
