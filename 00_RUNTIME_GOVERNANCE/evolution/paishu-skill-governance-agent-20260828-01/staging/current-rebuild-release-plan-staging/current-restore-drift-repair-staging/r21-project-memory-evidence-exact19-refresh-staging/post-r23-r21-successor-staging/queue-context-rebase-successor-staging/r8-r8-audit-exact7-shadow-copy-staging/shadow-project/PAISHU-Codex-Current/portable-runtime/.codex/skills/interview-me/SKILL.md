---
name: interview-me
description: Extracts complete requirements by interviewing the user one question at a time. Use when the user's goal is under-specified, consequential, or likely to fail without missing context.
---

# Interview Me

## Purpose

Use a short, disciplined interview to recover missing context before planning or building. The goal is enough confidence to act, not an endless questionnaire.

## When to Use

- The user asks for a deliverable but omits audience, success criteria, constraints, source material, or output format.
- Wrong assumptions would cause rework, data loss, compliance risk, or a poor public-facing result.
- The user asks to be interviewed, questioned, or guided.
- A broad request needs narrowing before choosing skills or tools.

Do not use for simple tasks where a reasonable assumption is safe and reversible.

## Process

1. State the current understanding in one sentence.
2. Ask the single question that most reduces execution risk.
3. After each answer, update the requirement packet.
4. Continue until confidence is high enough to proceed or a blocking unknown remains.
5. Summarize the final packet before execution when the work is substantial.

Prefer one question at a time. Use up to three short questions only when they are independent and low-friction.

## Requirement Packet

```markdown
## Goal
[What the user wants done]

## Audience / User
[Who this is for]

## Inputs
[Files, facts, links, constraints, examples]

## Output Contract
[Format, location, length, quality bar]

## Constraints
[Time, budget, tools, safety, compliance, style]

## Acceptance Criteria
- [Testable condition]

## Open Questions
- [Only unresolved blockers]
```

## Question Selection

Ask about the highest-risk missing field first:

- Public-facing content: audience, source material, compliance, voice, format.
- Code: target behavior, repo boundaries, runtime, tests, compatibility.
- Data: source of truth, schema, privacy, freshness, output grain.
- Skill/runtime governance: canonical authority, install target, cleanup boundary, validation gate.
- Automation or external services: permissions, account, cadence, rollback, notification.

## Rules

- Do not ask questions whose answer can be read from the workspace.
- Do not ask for preferences that do not affect the result.
- If the user asks to proceed, make explicit labeled assumptions and continue.
- For high-risk actions, a confidence estimate is not a substitute for confirmation.

## Source

Adapted from `addyosmani/agent-skills` commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6`, MIT license.
