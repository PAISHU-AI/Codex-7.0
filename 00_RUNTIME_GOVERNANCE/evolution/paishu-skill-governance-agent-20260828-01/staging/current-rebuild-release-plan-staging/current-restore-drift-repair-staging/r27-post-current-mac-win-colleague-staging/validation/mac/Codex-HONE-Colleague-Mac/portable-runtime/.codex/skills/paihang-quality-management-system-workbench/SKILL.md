---
name: paihang-quality-management-system-workbench
description: >-
  Explicit-scope <UserName> CQO workbench for quality-management systems, quality
  standards, service quality, audit readiness, nonconformance, CAPA, SLA
  review, and quality evidence packets. Use only for QMS planning and evidence,
  not for certification claims, regulated sign-off, or software QA replacement.
---

# <UserName> Quality Management System Workbench

## Purpose

Use this skill to build a CQO-owned quality packet that connects product,
service, process, supplier, or operational quality objectives to standards,
evidence, nonconformance handling, CAPA, and review cadence.

Primary owner: `paihang-cqo-agent`.

## Boundary

- This is a <UserName>-owned, provider-neutral, explicit-scope skill.
- It does not certify compliance, replace regulated quality professionals,
  approve release, approve clinical/financial/safety claims, or perform legal
  sign-off.
- It does not replace software QA, test automation, product analytics, incident
  response, or existing code-review skills.
- It does not change routes, triggers, Agent TOML, runtime prompts, validators,
  Live runtime, Current packages, or existing Skills.

## Inputs

Collect:

- Quality scope: product, service, operations, supplier, support, content, data,
  or process.
- Applicable internal standard, customer promise, SLA, acceptance criterion, or
  external framework when provided.
- Defects, incidents, complaints, audit findings, review notes, root causes,
  corrective actions, and evidence artifacts.
- Owners, review cadence, severity definitions, and quality threshold.

## Workflow

1. Define the quality scope and standards without claiming certification.
2. Build a quality objective matrix: requirement, owner, metric, threshold,
   evidence, review cadence, and status.
3. Record nonconformance items with impact, source, severity, containment,
   root-cause status, and owner.
4. Build CAPA actions with corrective action, preventive action, due date,
   effectiveness check, and evidence reference.
5. Separate quality issues from security, legal, finance, product, and runtime
   governance issues, then hand off to the right owner.
6. Return audit-readiness gaps and next review agenda.

## Output Packet

Return a packet shaped like:

```yaml
packet_type: paihang-quality-management-system-workbench/v1
primary_owner: paihang-cqo-agent
support_owners: []
quality_scope: ""
standards_and_requirements:
  - requirement: ""
    source: ""
    owner: ""
    metric: ""
    threshold: ""
    evidence_ref: ""
    status: met|partial|not_met|unknown
nonconformance_log:
  - item: ""
    severity: high|medium|low|unknown
    impact: ""
    containment: ""
    root_cause_status: known|suspected|unknown
    owner: ""
capa_tracker:
  - corrective_action: ""
    preventive_action: ""
    owner: ""
    due_date: ""
    effectiveness_check: ""
    evidence_ref: ""
audit_readiness_gaps: []
owner_handoffs:
  coo: []
  cio: []
  cco: []
  cro: []
  cdo: []
  cto: []
missing_inputs: []
forbidden_actions_confirmed: true
```

## Owner Handoffs

- COO support: process cadence, operating execution, service delivery.
- CIO/CTO support: system reliability, implementation defects, technical QA.
- CCO/CRO support: regulated quality obligations, control evidence, risk.
- CDO support: data quality, lineage, metric definitions, analytics evidence.
- CNO/CFO support: supplier terms, SLA remedies, credits, or financial exposure.

## Quality Gate

Before finalizing, verify:

- Every quality requirement has a source or is labeled as internal assumption.
- Every nonconformance has an owner and containment status.
- Every CAPA action has an effectiveness check.
- Certification, regulated compliance, and release approval are not asserted.
- No provider action, approval, route change, or mutation is requested or
  implied.
