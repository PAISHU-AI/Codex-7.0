# PAISHU Governance Control Map Frozen Eval v1

Read When: Continuing Skill domain-system classification, routing evals, or candidate staging for the governance-control map domain.
Owner: Rule Governor + Project Assistant.
Update Trigger: The matrix, candidate boundary, eval cases, or validator contract changes.
Validation: Run the domain-system eval validator below and `scripts/audit_portable_runtime.py` before any later runtime-impacting proposal.

## Scope

This frozen eval covers `paishu-governance-control-map` as a future
explicit-only, support-only read-only map for routing evidence, project memory,
docs/ADR references, Skill/Prompt/Runtime governance inventory, lifecycle
status, eval coverage, validation commands, and blocked action registers.

It is not a Skill package, install request, Portable promotion, Live sync,
Current rebuild, cleanup plan, CEO route, Cleaner route, Governance Master
route, queue creator, A3/A4 approval source, provider authorization, mutation
authority, or final-delivery owner.

## Boundary

Positive cases require read-only governance mapping support and must hand off to
a final owner selected by the host. Negative controls preserve these boundaries:

- narrow docs edits remain with the file owner;
- final public writing remains with content owners;
- knowledge-base ingestion remains with knowledge/research owners;
- validator or CI implementation remains with engineering delivery;
- legal/privacy/permission judgment remains with risk/compliance;
- complete G01-G15 runtime governance remains with CEO;
- cleanup scanning and deletion planning remains with Cleaner;
- authoritative multi-owner route planning remains with Governance Master;
- still-image work remains inside GPT-Image-2 verticals;
- authenticated remote provider actions remain with explicit provider adapters;
- A3/A4, Portable promotion, Live sync, Current rebuild, deletion, permission
  changes, and skill installation require the owning exact mutation route;
- commerce growth planning remains with commerce owners.

## Validation

```bash
python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/governance-control-map-frozen-eval-v1.json
```

Expected coverage:

- positive support-only cases: 4;
- negative no-route cases: 12;
- required negative kinds include CEO, Cleaner, Governance Master, GPT-Image-2,
  provider adapter, permission mutation, and narrow-owner controls;
- `mutation_authority=false`;
- `candidate_creation_authority=false`;
- active route remains only `PAISHU Source Route`.
