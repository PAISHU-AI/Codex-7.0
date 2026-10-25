---
name: paihang-vendor-procurement-due-diligence-workbench
description: >-
  Explicit-scope <UserName> CIO workbench for provider-neutral vendor,
  procurement, RFI/RFP, commercial, security, legal, data, and operational due
  diligence packets. Use only for evaluation and handoff materials, not for
  purchases, provider setup, login, contract approval, or spending.
---

# <UserName> Vendor Procurement Due Diligence Workbench

## Purpose

Use this skill to structure vendor and procurement decisions without taking any
provider action. It produces an evidence-backed due diligence packet that a CIO
can use with CFO, CNO, CCO, CRO, CDO, CQO, or COO support.

Primary owner: `paihang-cio-agent`.

## Boundary

- This is a <UserName>-owned, provider-neutral, explicit-scope skill.
- It does not log in to vendors, create accounts, place orders, approve spend,
  approve contracts, execute procurement, or perform provider/plugin/MCP
  actions.
- It does not replace provider adapters, legal review, finance approval,
  security testing, compliance authority, or negotiation authority.
- It does not change routes, triggers, Agent TOML, runtime prompts, validators,
  Live runtime, Current packages, or existing Skills.

## Inputs

Collect:

- Business need, purchasing scenario, decision deadline, and must-have criteria.
- Candidate vendors, products, or solution categories.
- Available pricing, contract terms, security documents, privacy documents,
  SLAs, support model, implementation scope, and integration requirements.
- Data categories, regulated data exposure, user volume, and operational
  dependency.
- Existing RFI/RFP, procurement notes, email extracts, or vendor decks when
  provided by the user.

## Workflow

1. Define the procurement question and exclude out-of-scope vendor actions.
2. Build a criteria matrix with weights for capability, integration, security,
   data, compliance, finance, support, quality, risk, and exit cost.
3. Convert vendor claims into evidence rows. Mark unsupported claims as unknown.
4. Identify deal risks: lock-in, data residency, audit rights, SLA gaps,
   implementation burden, hidden cost, security exception, and renewal risk.
5. Prepare handoff notes for finance, legal/compliance, risk, negotiation, data,
   and operations owners.
6. Return a recommendation state: proceed, proceed with conditions, compare
   further, hold, or reject. Do not present it as final approval.

## Output Packet

Return a packet shaped like:

```yaml
packet_type: paihang-vendor-procurement-due-diligence/v1
primary_owner: paihang-cio-agent
support_owners: []
procurement_question: ""
decision_deadline: ""
criteria_matrix:
  - criterion: ""
    weight: 0
    owner: ""
    evidence_needed: ""
vendor_assessments:
  - vendor: ""
    score: ""
    strengths: []
    weaknesses: []
    evidence_refs: []
    unknowns: []
risk_register:
  - risk: ""
    category: security|data|finance|legal|operational|quality|vendor|other
    severity: high|medium|low|unknown
    mitigation: ""
handoffs:
  cfo: []
  cno: []
  cco: []
  cro: []
  cdo: []
  coo: []
recommendation_state: proceed|proceed_with_conditions|compare_further|hold|reject|unknown
approval_required: true
forbidden_actions_confirmed: true
```

## Owner Handoffs

- CFO support: budget, TCO, ROI, payment terms, renewal exposure.
- CNO support: negotiation plan, BATNA, concessions, issue list.
- CCO support: contractual obligations, regulated terms, policy alignment.
- CRO support: enterprise risk, third-party risk, control evidence.
- CDO support: data classification, analytics, lineage, retention, governance.
- CQO support: SLA, defect handling, service quality, support performance.

## Quality Gate

Before finalizing, verify:

- Each vendor score has evidence or an explicit unknown.
- Any recommendation is advisory and approval-bound.
- Security, privacy, finance, legal, and operational risks are separated.
- No procurement action, account creation, payment, signature, or provider
  mutation is requested or implied.
