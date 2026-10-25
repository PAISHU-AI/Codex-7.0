---
name: doubt-driven-development
description: Stress-tests important plans, designs, and implementation choices by looking for hidden assumptions, weak evidence, and failure modes. Use when a decision is consequential, ambiguous, high-cost to reverse, or has produced repeated rework.
---

# Doubt-Driven Development

## Purpose

Use structured doubt as an engineering tool. The goal is not to block progress; it is to catch the assumption that will make the plan fail after implementation.

This <UserName> adaptation is intentionally local and Codex-safe. It does not require external model CLIs, automatic subagents, remote tools, or background scripts. If another reviewer, tool, or model would materially improve the review, ask the user before invoking it.

## When to Use

- Architecture, data, security, release, migration, or skill-governance decisions with meaningful blast radius.
- A plan relies on unstated assumptions, stale facts, or incomplete source material.
- The user asks for a skeptical review, red-team pass, challenge, or "what could go wrong".
- Previous attempts failed, churned, or produced conflicting conclusions.
- The cost of reversing the decision is high.

Do not use this for small obvious edits, routine formatting, or already verified mechanical work.

## Process

1. State the decision under review in one sentence.
2. Separate evidence from assumptions.
3. List the top 3-5 failure modes, ordered by likelihood multiplied by impact.
4. For each failure mode, identify the cheapest check that could disprove it.
5. Convert surviving doubt into concrete changes, tests, source reads, or user questions.
6. Stop when remaining uncertainty is either low-risk or explicitly accepted.

## Review Packet

Use this compact packet when the task benefits from a visible challenge pass:

```markdown
## Decision
[One sentence]

## Evidence
- [Observed file, command output, source, or user-provided constraint]

## Assumptions
- [Assumption and why it matters]

## Failure Modes
| Risk | Why it could happen | Cheapest check | Action |
|---|---|---|---|
| ... | ... | ... | ... |

## Result
[Proceed / revise / ask / block], because ...
```

## Rules

- Do not invent evidence. If the needed evidence is missing, say what is missing.
- Do not turn every concern into a blocker. Block only when the risk is material and the check cannot be skipped responsibly.
- Prefer checks that can be run now over abstract debate.
- Respect project authority. In this workspace, portable runtime and project governance files outrank upstream examples.
- Do not use external model review, network services, or remote CLIs without explicit task relevance and approval.

## Source

Adapted from `addyosmani/agent-skills` commit `c1974de476a39cb002a3b8e51e6a7e8e57b808c6`, MIT license. The upstream Claude/subagent/cross-model behavior was narrowed to Codex-local review discipline.
