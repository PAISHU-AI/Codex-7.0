---
name: paihang-executive-operating-cadence-scorecard
description: >-
  Explicit-scope <UserName> COO workbench for executive operating cadence,
  recurring business reviews, cross-owner scorecards, decision logs, and PMO
  follow-through. Use only when the user asks for an operating rhythm or
  executive scorecard packet, not for generic project planning or existing
  operations-growth work.
---

# <UserName> Executive Operating Cadence Scorecard

## Purpose

Use this skill to turn CEO intent into a repeatable COO-led operating packet:
cadence, metrics, decisions, owner commitments, blockers, and next review.

Primary owner: `paihang-coo-agent`.

## Boundary

- This is a <UserName>-owned, provider-neutral, explicit-scope skill.
- It does not change routes, triggers, Agent TOML, runtime prompts, validators,
  Live runtime, Current packages, or existing Skills.
- It does not perform project management tool actions, send messages, create
  tickets, spend money, approve budgets, or mutate provider systems.
- It does not replace `operations-growth-commander`, `planning-and-task-breakdown`,
  `business-strategy-commander`, or software delivery skills. Use those only
  when their existing trigger rules independently apply.

## Inputs

Collect only what is needed for the packet:

- CEO objective, time horizon, and review cadence.
- Active owners and their expected outcomes.
- KPI definitions, current values, and source confidence.
- Decisions needed, unresolved blockers, and dependency owners.
- Existing plan, PMO board, meeting notes, or operating review material when
  provided by the user.

## Workflow

1. Lock the cadence: weekly, monthly, quarterly, or event-driven.
2. Normalize outcomes into owner-level operating commitments.
3. Build a scorecard with metric, owner, target, current value, trend, source,
   confidence, and status.
4. Separate decisions from discussion notes. Every decision needs an owner,
   due date, dependency, and evidence link or source note.
5. Mark blockers as cross-owner, resource, data, risk, compliance, vendor, or
   execution blockers.
6. Prepare the next-cycle agenda from overdue actions, red metrics, unresolved
   decisions, and CEO escalations.

## Output Packet

Return a packet shaped like:

```yaml
packet_type: paihang-exec-operating-cadence-scorecard/v1
primary_owner: paihang-coo-agent
support_owners: []
cadence:
  period: ""
  review_date: ""
  horizon: ""
scorecard:
  - metric: ""
    owner: ""
    target: ""
    current: ""
    trend: ""
    source: ""
    confidence: high|medium|low
    status: green|yellow|red|unknown
decision_log:
  - decision: ""
    owner: ""
    due_date: ""
    evidence: ""
    status: open|decided|blocked
action_tracker:
  - action: ""
    owner: ""
    due_date: ""
    dependency: ""
    next_step: ""
risks_and_blockers:
  - item: ""
    type: ""
    owner: ""
    escalation_needed: true|false
next_review_agenda: []
assumptions: []
missing_inputs: []
forbidden_actions_confirmed: true
```

## Owner Handoffs

- CFO support: budget variance, runway, margin, FP&A, or board-finance metrics.
- CIO/CDO support: system, data-source, BI, or reporting pipeline confidence.
- CRO/CCO support: risk, control, compliance, or regulated decision concerns.
- CQO support: quality, service-level, audit-readiness, CAPA, or defect themes.
- CGO/CMO/CBO support: growth, market, brand, or customer metric interpretation.

## Quality Gate

Before finalizing, verify:

- Every metric has an owner and source confidence.
- Every open decision has a decision maker or explicit escalation path.
- Every red item has a next action, due date, or missing-input flag.
- Unsupported claims are marked as assumptions.
- No provider action, approval, spending, route change, or runtime mutation is
  implied.
