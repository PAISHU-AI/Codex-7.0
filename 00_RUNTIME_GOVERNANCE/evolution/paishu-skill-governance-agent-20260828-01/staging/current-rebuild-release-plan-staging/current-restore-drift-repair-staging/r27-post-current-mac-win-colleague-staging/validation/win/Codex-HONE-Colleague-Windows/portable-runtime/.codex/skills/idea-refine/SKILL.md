---
name: idea-refine
description: Turns a rough idea into a clear one-page concept, scope, constraints, risks, and next-step plan. Use when the user has an early product, feature, content, or workflow idea that needs structured refinement before implementation.
---

# Idea Refine

## Purpose

Refine a vague idea into a concise, testable concept without prematurely building it. The output should make the next decision obvious: proceed, narrow, research, prototype, or discard.

This <UserName> adaptation is interactive but not tool-dependent. Ask short questions in normal conversation unless a native choice tool is available and appropriate. Do not run helper scripts or create files unless the user asks for a saved artifact.

## When to Use

- The user describes an idea but the audience, problem, value, scope, or constraints are unclear.
- A project needs a one-page concept before a spec, prototype, or implementation plan.
- Multiple versions of the same idea need comparison.
- The user asks to brainstorm, sharpen, refine, or turn an idea into a plan.

Do not use when the user already provided a complete spec and wants execution; route to planning or implementation skills instead.

## Refinement Loop

1. Capture the raw idea in one sentence.
2. Identify the primary user, buyer, or operator.
3. Name the job-to-be-done and the pain or opportunity.
4. Define the smallest valuable outcome.
5. List constraints: time, platform, data, budget, compliance, integrations, and existing assets.
6. Surface the main risks and unknowns.
7. Produce a one-page concept or ask the next highest-value question.

Ask one to three questions at a time. If the user wants speed, make labeled assumptions and continue.

## One-Page Concept

```markdown
# [Idea Name]

## Core Concept
[One paragraph]

## User and Job
- User:
- Situation:
- Desired outcome:

## Smallest Useful Version
- Must have:
- Nice later:
- Explicitly out of scope:

## Constraints
- [Constraint]

## Risks and Unknowns
| Risk / Unknown | Why it matters | Next check |
|---|---|---|
| ... | ... | ... |

## Next Step
[Research / prototype / write spec / implement slice / discard], because ...
```

## Local References

Optional supporting material:

- `references/frameworks.md`
- `references/refinement-criteria.md`

## Source

Adapted from `addyosmani/agent-skills` commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6`, MIT license. Upstream Claude-specific question and script flow was rewritten for Codex-local use.
