---
name: paihang-enterprise-risk-register-control-evidence
description: >-
  Explicit-scope <UserName> CRO workbench for enterprise risk registers, control
  matrices, mitigation trackers, and evidence ledgers. Use only for business
  risk/control documentation, not for legal compliance approval or <UserName>
  runtime G01-G15 governance audits.
---

# <UserName> Enterprise Risk Register Control Evidence

## Purpose

Use this skill to build a CRO-owned enterprise risk packet that connects risk
events, controls, evidence, owners, residual exposure, and mitigation actions.

Primary owner: `paihang-cro-agent`.

## Boundary

- This is a <UserName>-owned, provider-neutral, explicit-scope skill.
- It is not a legal opinion, compliance certification, audit sign-off, insurance
  advice, investment advice, or regulated control attestation.
- It does not run <UserName> runtime governance, G01-G15 audits, cleanup, Live sync,
  Current rebuild, or security scanning.
- It does not change routes, triggers, Agent TOML, runtime prompts, validators,
  Live runtime, Current packages, or existing Skills.

## Inputs

Collect:

- Business process, asset, vendor, product, market, finance, operational, or
  compliance domain being assessed.
- Known incidents, obligations, controls, policies, audit requests, findings,
  and evidence artifacts.
- Risk appetite, time horizon, owners, materiality threshold, and reporting
  audience.
- Existing risk register, control matrix, incident log, policy, or evidence
  folder when provided by the user.

## Workflow

1. Define the risk universe and taxonomy.
2. Record each risk with cause, event, impact, owner, affected area, inherent
   severity, likelihood, and confidence.
3. Map controls to each risk. Separate preventive, detective, corrective, and
   compensating controls.
4. Attach evidence references and mark evidence gaps.
5. Estimate residual risk after controls and identify mitigation actions.
6. Prepare escalation items for CCO, CIO, CFO, COO, CDO, CQO, CNO, or CEO.

## Output Packet

Return a packet shaped like:

```yaml
packet_type: paihang-enterprise-risk-control-register/v1
primary_owner: paihang-cro-agent
support_owners: []
risk_scope: ""
risk_register:
  - risk_id: ""
    risk_statement: ""
    category: market|financial|operational|technology|data|legal|compliance|vendor|quality|reputation|other
    cause: ""
    impact: ""
    owner: ""
    inherent_severity: high|medium|low|unknown
    likelihood: high|medium|low|unknown
    confidence: high|medium|low
controls:
  - control_id: ""
    linked_risk_id: ""
    control_type: preventive|detective|corrective|compensating
    owner: ""
    frequency: ""
    evidence_ref: ""
    evidence_status: present|missing|stale|unknown
residual_risk:
  - risk_id: ""
    residual_severity: high|medium|low|unknown
    rationale: ""
mitigation_tracker:
  - action: ""
    owner: ""
    due_date: ""
    dependency: ""
escalations: []
assumptions: []
missing_inputs: []
forbidden_actions_confirmed: true
```

## Owner Handoffs

- CCO support: regulatory obligations, policy alignment, compliance controls.
- CIO support: IT, cybersecurity, vendor, access, infrastructure, and system
  dependency controls.
- CFO support: liquidity, reporting, treasury, tax, and finance controls.
- COO support: process, capacity, continuity, and PMO mitigation actions.
- CDO support: data quality, lineage, privacy handling, and analytics controls.
- CQO support: service quality, CAPA, defect, and audit-readiness controls.

## Quality Gate

Before finalizing, verify:

- Every risk has an owner, category, and evidence confidence.
- Every control links to a risk and has an evidence status.
- Missing evidence is explicit and not treated as proof.
- Legal or compliance conclusions are handed off, not asserted as final.
- No runtime governance audit, provider action, route change, or mutation is
  requested or implied.
