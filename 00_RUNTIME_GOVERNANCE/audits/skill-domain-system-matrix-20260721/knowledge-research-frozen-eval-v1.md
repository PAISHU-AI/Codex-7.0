# PAISHU Knowledge Research System Frozen Eval v1

Read When: Continuing Skill domain-system classification, routing evals, or candidate staging for the knowledge/research domain.
Owner: Rule Governor + Project Assistant.
Update Trigger: The matrix, candidate boundary, eval cases, or validator contract changes.
Validation: Run the domain-system eval validator below and `scripts/audit_portable_runtime.py` before any later runtime-impacting proposal.

## Scope

This frozen eval covers `paishu-knowledge-research-system` as a future
explicit-only, support-only domain system for local knowledge, research evidence,
RAG/retrieval readiness, vector source parity, courseware/training knowledge,
and structured text extraction.

It is not a Skill package, install request, Portable promotion, Live sync,
Current rebuild, cleanup plan, provider authorization, vector publish
authorization, or final-delivery owner.

## Boundary

Positive cases require cross-domain knowledge support and must hand off to a
final owner selected by the host. Negative controls preserve these boundaries:

- narrow edits remain with the file or docs owner;
- final public writing remains with content/writing owners;
- ecommerce growth loops remain with commerce owners;
- RAG API implementation remains with engineering delivery;
- legal/privacy retention decisions remain with risk/compliance;
- G01-G15 or cross-layer runtime governance remains with CEO;
- stale duplicate scan and deletion planning remains with Cleaner;
- multi-owner read-only route planning remains with Governance Master;
- still-image work remains inside GPT-Image-2 verticals;
- authenticated remote ingestion remains with provider adapters;
- vector/database/source deletion/Live/Current mutations require exact A3/A4 or the owning mutation route.

## Validation

```bash
python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/knowledge-research-frozen-eval-v1.json
```

Expected coverage:

- positive support-only cases: 4;
- negative no-route cases: 12;
- required negative kinds include CEO, Cleaner, Governance Master, GPT-Image-2,
  provider adapter, permission mutation, and narrow-owner controls;
- `mutation_authority=false`;
- `candidate_creation_authority=false`;
- active route remains only `PAISHU Source Route`.
