---
name: paihang-deal-room-negotiation-packet
description: >-
  Explicit-scope <UserName> CNO workbench for major negotiation packets, issue
  lists, BATNA/ZOPA framing, concession maps, deal evidence, stakeholder
  interests, and decision handoffs. Use only for preparation and synthesis, not
  for binding commitments, signatures, deal-room setup, or legal/financial
  approval.
---

# <UserName> Deal Room Negotiation Packet

## Purpose

Use this skill to prepare a CNO-owned negotiation packet for partnerships,
procurement, M&A preparation, strategic collaboration, enterprise sales, vendor
renewals, or major commercial terms.

Primary owner: `paihang-cno-agent`.

## Boundary

- This is a <UserName>-owned, provider-neutral, explicit-scope skill.
- It does not sign, approve, transmit, publish, upload, execute, or bind any
  agreement.
- It does not create provider deal rooms, invite counterparties, contact
  parties, approve legal terms, approve spend, or perform financial valuation.
- It does not change routes, triggers, Agent TOML, runtime prompts, validators,
  Live runtime, Current packages, or existing Skills.

## Inputs

Collect:

- Deal objective, counterparty, current stage, deadline, decision owner, and
  desired outcome.
- Non-negotiables, preferred terms, fallback terms, BATNA, walk-away line, and
  approval gates.
- Counterparty interests, constraints, leverage, objections, and known asks.
- Evidence: prior emails, term sheets, pricing, redlines, market comps,
  board direction, legal notes, or meeting summaries when provided by the user.

## Workflow

1. Clarify deal type, authority limits, and forbidden actions.
2. Build an issue list: item, position, evidence, owner, risk, and open question.
3. Frame BATNA, ZOPA, must-haves, tradeables, concessions, and walk-away line.
4. Separate negotiation strategy from legal/finance/compliance approvals.
5. Prepare a meeting plan with opening position, questions, asks, concessions,
   evidence references, and escalation triggers.
6. Return a decision handoff that marks which items require CFO, CCO, CRO, CBO,
   CIO, or CEO approval before commitment.

## Output Packet

Return a packet shaped like:

```yaml
packet_type: paihang-deal-room-negotiation-packet/v1
primary_owner: paihang-cno-agent
support_owners: []
deal_context:
  counterparty: ""
  deal_type: ""
  stage: ""
  deadline: ""
  decision_owner: ""
authority_limits:
  can_commit: false
  approval_gates: []
issue_list:
  - issue: ""
    current_position: ""
    preferred_position: ""
    fallback_position: ""
    evidence_refs: []
    risk: ""
    owner: ""
concession_map:
  - concession: ""
    cost: ""
    exchange_for: ""
    approval_required: true
batna: ""
zopa_assumption: ""
counterparty_interests: []
meeting_plan:
  opening_position: ""
  questions: []
  asks: []
  escalation_triggers: []
decision_handoffs:
  cfo: []
  cco: []
  cro: []
  cbo: []
  cio: []
  ceo: []
missing_inputs: []
forbidden_actions_confirmed: true
```

## Owner Handoffs

- CFO support: valuation, commercial terms, payment, runway, margin, financing.
- CCO support: contract language, regulatory obligations, approval path.
- CRO support: counterparty, market, operational, and residual risk.
- CBO support: brand/reputation exposure and external positioning.
- CIO/CDO support: technology, data, integration, and vendor dependency terms.

## Quality Gate

Before finalizing, verify:

- Every concession has a requested exchange or explicit reason.
- Every commitment has an approval gate.
- BATNA, ZOPA, and walk-away line are labeled as assumptions unless sourced.
- Legal, finance, compliance, and signature authority are not asserted.
- No provider action, upload, invite, signature, route change, or mutation is
  requested or implied.
