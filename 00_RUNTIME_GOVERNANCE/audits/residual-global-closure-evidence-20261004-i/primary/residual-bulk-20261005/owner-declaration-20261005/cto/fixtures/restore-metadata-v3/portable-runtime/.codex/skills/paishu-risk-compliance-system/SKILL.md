---
name: paishu-risk-compliance-system
description: >-
  Explicit-only PAISHU Risk Compliance System support engine. It coordinates security review, threat modeling, policy/legal evidence, records lifecycle, e-signature readiness, content-claim substantiation, and permission/risk gates. It returns support handoffs to the selected
  final owner and never performs provider actions, queue creation,
  permission changes, runtime mutation, or user-visible final delivery
  by default.
license: Proprietary
metadata:
  version: "1.0.0"
  author: "PAISHU"
  active_route: "PAISHU Source Route"
  activation: "explicit-only"
  role: "support-only"
---

# PAISHU Risk Compliance System

`paishu-risk-compliance-system` is installed in Canonical Portable and mirrored to Live
as an explicit-only, support-only Skill. It helps the Host and selected final
owner map domain-system work across existing Skills while preserving one
final-delivery owner.

Its installation does not make it a semantic route, final owner, provider
executor, or permission source. Current is a separate delivery derivative;
future lifecycle changes require their own exact approval and validation.

## Boundary

The system may:

- classify domain slices and existing owners;
- identify a selected final owner and support owners;
- produce `paishu-risk-compliance-handoff/v1`;
- list required validation gates;
- surface conflicts and stop conditions.

The system may not:

- select itself as final user-facing owner;
- act as a global router;
- bypass CEO, Cleaner, or Governance Master;
- licensed professional advice;
- secret handling shortcut;
- permission mutation;
- record deletion;
- provider enforcement;
- modify Portable, Live, Current, prompts, Skills, Agents, memories, or provider state.

## Integration Flow

```text
user or upstream workflow
  -> Host selects one final owner
  -> PAISHU Risk Compliance System support gate
  -> support packet with owner slices, handoffs, risks, validators
  -> selected final owner executes or plans the artifact
  -> normal project validation and governance gates
```

## Validation

Run from this directory:

```bash
python3 scripts/validate_risk_compliance_system.py validate-candidate
python3 -B -m unittest discover -s tests
```

The validator is standard-library only and performs no remote calls.

<!-- PAISHU_META updated_at=2026-09-26T03:12:25+08:00 last_verified_at=2026-09-26T03:12:25+08:00 authority_scope=portable source_hash=sha256:ade4786b3c1f83e7bd040bc1c3f1f2bbce7e56c8d33d63cb2aa2df53edb052eb freshness_status=current supersedes=none superseded_by=none -->
