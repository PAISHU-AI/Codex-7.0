---
name: "superpowers-requesting-code-review"
description: "Use when completing tasks, implementing major features, or before merging to verify work meets requirements"
---

<!-- PAISHU_ADAPTER_START -->
## PAISHU Host execution adapter

Invocation follows the unchanged Host gates, the selected Owner and the current
execution tier under PAISHU Source Route. This Skill creates no authorization,
platform permission, provider access, installation, cleanup or release authority.
A REVIEW/read-only handoff remains read-only: command examples are proposals,
not instructions to execute. Commit, push, merge, external replies, installation,
deployment and deletion require exact target/environment authorization and
platform permission. Reuse valid existing authorization; never infer it from a
passing test, reviewer feedback, a menu choice covering another action or a path.

`general-purpose` in the official template is a role label, not a guaranteed
Host agent type or a Task tool. Only the current Primary may authorize and
dispatch a bounded reviewer using discovered Host collaboration tools. Use an
explicit registered quality Owner, such as `paishu-cqo-agent`, with a legal
REVIEW/domain-quality handoff, `fork_turns="none"` and actual slot availability.
Before candidate reads, require confirmation of the received Owner identity and
its mandatory contract. A builtin `default` or `worker` and a fresh history do
not prove developer-role isolation. If identity differs or admission is refused,
stop without reviewing and report manual_check; do not change role/name/model
or interface to bypass the refusal. The reviewer does not spawn children.
Keep code-reviewer.md beside this entrypoint. Map caller placeholders
{DESCRIPTION}, {PLAN_OR_REQUIREMENTS}, {BASE_SHA}, {HEAD_SHA} to the template's
[DESCRIPTION], [PLAN_OR_REQUIREMENTS], [BASE_SHA], [HEAD_SHA] respectively before
dispatch. Preserve the official read-only and no-subagents sections. A reviewer
needing another revision requests a separately authorized Host working copy;
the illustrative git-worktree example does not grant creation permission.


Active route: PAISHU Source Route. Execution tier: intent-routed.
<!-- PAISHU_ADAPTER_END -->


# Requesting Code Review

Dispatch a code reviewer subagent to catch issues before they cascade. The reviewer gets precisely crafted context for evaluation — never your session's history.

**Core principle:** Review early, review often.

## When to Request Review

**Mandatory:**
- After each task in subagent-driven development
- After completing major feature
- Before merge to main

**Optional but valuable:**
- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing complex bug

## How to Request

**1. Get git SHAs:**
```bash
BASE_SHA=$(git rev-parse HEAD~1)  # or: git merge-base origin/main HEAD
HEAD_SHA=$(git rev-parse HEAD)
```

**2. Dispatch code reviewer subagent:**

The current Primary dispatches an explicitly registered quality Owner in
REVIEW mode after identity/contract/capacity checks, filling
[code-reviewer.md](code-reviewer.md). `general-purpose` is only the upstream
conceptual label, not a role-isolation guarantee.

**Placeholders:**
- `{DESCRIPTION}` - Brief summary of what you built
- `{PLAN_OR_REQUIREMENTS}` - What it should do
- `{BASE_SHA}` - Starting commit
- `{HEAD_SHA}` - Ending commit

**3. Act on feedback:**
- Fix Critical issues immediately
- Fix Important issues before proceeding
- Note Minor issues for later
- Push back if reviewer is wrong (with reasoning)

## Example

```
[Just completed Task 2: Add verification function]

You: Let me request code review before proceeding.

BASE_SHA=$(git log --oneline | grep "Task 1" | head -1 | awk '{print $1}')
HEAD_SHA=$(git rev-parse HEAD)

[Dispatch code reviewer subagent]
  DESCRIPTION: Added verifyIndex() and repairIndex() with 4 issue types
  PLAN_OR_REQUIREMENTS: Task 2 from docs/superpowers/plans/deployment-plan.md
  BASE_SHA: a7981ec
  HEAD_SHA: 3df7661

[Subagent returns]:
  Strengths: Clean architecture, real tests
  Issues:
    Important: Missing progress indicators
    Minor: Magic number (100) for reporting interval
  Assessment: Ready to proceed

You: [Fix progress indicators]
[Continue to Task 3]
```

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I'll just review the diff myself instead of dispatching a reviewer" | You're the coordinator — reviewing the diff inline burns the context window you need to keep driving the work. Dispatch a reviewer subagent: the diff and the evaluation live in its context, and only the findings come back to you. |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session's history. That keeps the reviewer on the work product, not your thought process. |

## Red Flags

**Never:**
- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback

**If reviewer wrong:**
- Push back with technical reasoning
- Show code/tests that prove it works
- Request clarification

See template at: [code-reviewer.md](code-reviewer.md)

<!-- PAISHU_META created_at=2026-10-02T13:52:10.455899+00:00 updated_at=2026-10-02T15:27:15.095853+00:00 last_verified_at=2026-10-02T15:27:15.095853+00:00 authority_scope=portable source_hash=sha256:bc7de8fc464a9fa9bf4b5195c3b8d4553f3f0dd8e1567a6e58442b7c06d565c9 freshness_status=current supersedes=none superseded_by=none -->
<!-- PAISHU_REVIEW_SCOPE source-and-applicability=accepted-scoped; paper-review=qualified; helper-contracts=bounded; full-skill-production=not-verified; Host-discovery=not-verified; promotion=requires-exact-approval -->
