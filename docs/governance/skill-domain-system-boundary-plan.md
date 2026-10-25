# Skill Domain System Boundary Plan

## Read When

Before classifying, integrating, staging, or proposing domain-level systems for
the 291 PAISHU Skills.

## Owner

Rule Governor + Project assistant + Host.

## Update Trigger

The skill inventory, domain-system candidate list, owner boundary, support-only
rule, or validation gate changes.

## Validation

Keep this plan read-only until a separate frozen evaluation and A2 plan is
approved; run `python3 scripts/audit_portable_runtime.py` after any later
runtime-affecting change.

## Status

The four domain support engines were subsequently installed in Canonical Portable and mirrored to Live. Their current invocation policy is explicit-only; read the current execution-tier manifest for live counts. The Phase 0-3 counts and candidate steps below remain historical planning evidence.

This is a read-only governance plan. It does not authorize Skill creation,
deletion, physical merging, Portable promotion, Live synchronization, Current
rebuild, provider action, queue creation, permission change, or cleanup.

At this plan's 2026-07-21 baseline:

- Canonical Portable skill authority and Live execution mirror: `291/291` skill entries.
- Active route: `PAISHU Source Route`.
- Existing content system: `paishu-content-system-engine`, explicit-only and support-only.
- Current release gate: clean as of the latest local validation.

## Principle

Other Skills can be classified and integrated, but integration must happen at
the domain-system support layer, not by collapsing specialist Skills into broad
owners. A domain system may classify, validate handoffs, surface conflicts, and
return support packets. It must not become the final user-facing delivery owner
unless a future plan explicitly creates a narrow owner for that artifact class.

Every task phase keeps exactly one final-delivery owner. Support systems can
advise that owner; they cannot compete with it.

## Boundary Rules

1. No new active route.
   `PAISHU Source Route` remains the only route-bearing source authority.

2. No physical Skill merge.
   The 291 Skills remain separate lifecycle units unless a later frozen review
   proves a specific duplicate should be retired through normal governance.

3. Explicit-only by default.
   New domain systems start as `explicit-only` and `support-only`. Implicit
   routing requires separate runtime call-path evidence and approval.

4. No owner capture.
   A domain system cannot select itself as final owner just because a task
   crosses multiple categories. It returns a bounded handoff to the selected
   owner.

5. Hard boundaries stay hard.
   CEO, Cleaner, Governance Master, GPT-Image visual engine, provider
   adapters, security, legal, privacy, deletion, deployment, remote publishing,
   signing, and permission changes cannot be bypassed by a domain system.

6. Evidence before promotion.
   Screenshots and category counts are planning heat maps only. They are not
   install, lifecycle, source-review, route, or release evidence.

7. Negative controls are mandatory.
   Every candidate system must prove it does not trigger for same-class CEO,
   Cleaner, GPT-Image engine, provider adapter, legal/security high-risk,
   deletion, deployment, or one-file narrow-owner tasks.

## Candidate Systems

| Candidate | Scope | Must Not Own |
|---|---|---|
| `paishu-engineering-delivery-system` | Frontend, backend, API, database, testing, debugging, performance, DevOps, architecture, product delivery | Production deploys, provider setup, Git commits, security approvals, or final app artifact ownership by default |
| `paishu-knowledge-research-system` | Local knowledge, research, RAG, retrieval, vector projection, training/courseware, structured text | Silent ingestion, vector mutation, source deletion, unsupported factual claims, or content final delivery |
| `paishu-commerce-growth-system` | Ecommerce six-blades, commerce operations, growth, finance, spreadsheet analysis, sales-content handoffs | Remote store actions, ad spend, financial advice, provider authentication, or replacing content final owners |
| `paishu-risk-compliance-system` | Security, legal, policy, compliance, permission and risk evidence gates | Legal conclusions, permission mutation, secret handling shortcuts, deletion, deployment, or remote enforcement |
| `paishu-governance-control-map` | Read-only map for routing, project memory, docs, Skill/Prompt/Runtime governance | CEO, Cleaner, Governance Master, A2 authorization, queues, Live sync, Current rebuild, or mutation authority |

Content and multimedia do not need a second general system now. The existing
`paishu-content-system-engine` remains the content ecosystem support layer.
Future work should extend its registry or handoff contracts only when a concrete
gap is proven.

## Phase Plan

### Phase 0: Baseline Lock

Record the current inventory and validation state without changing runtime
assets:

- Portable/Live Skills count and parity.
- Custom Agent and Agent Skill parity.
- Active route count.
- Compatibility group membership.
- Existing validators and release gates.

### Phase 1: Read-Only Matrix

Build a matrix for all 291 Skills with these fields:

- primary owner;
- support owner;
- domain-system candidate;
- allowed handoff packet;
- forbidden triggers;
- provider or remote boundary;
- privacy/security boundary;
- current validator;
- required negative controls.

No runtime mutation is allowed in this phase.

Current Phase 1 artifact:

```text
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/
```

It contains a 291-row read-only matrix, a summary, and a transparent manual
override file for obvious cross-domain corrections. The matrix remains planning
evidence only and has `mutation_authority=false`.

### Phase 2: Frozen Evaluation

For each candidate system, create frozen routing cases before any Skill package
exists:

- positive cases for real cross-domain work;
- negative cases for narrow owner work;
- negative cases for CEO, Cleaner, Governance Master, GPT-Image, provider
  adapters, legal/security, deletion, deployment, and remote actions;
- regression cases proving existing final owners remain stable.

Current Phase 2 seeds:

```text
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/engineering-delivery-frozen-eval-v1.json
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/knowledge-research-frozen-eval-v1.json
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/commerce-growth-frozen-eval-v1.json
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/risk-compliance-frozen-eval-v1.json
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/governance-control-map-frozen-eval-v1.json
```

The engineering seed covers `paishu-engineering-delivery-system` with positive
cross-domain engineering cases and negative controls for narrow-owner work,
content, knowledge, commerce, risk/compliance, CEO, Cleaner, Governance Master,
GPT-Image, provider adapters, permission mutation, deletion, deployment, and
Git push boundaries.

The knowledge/research seed covers `paishu-knowledge-research-system` with
positive cases for governed local knowledge, research evidence, RAG/vector
readiness, and structured text extraction. Its negative controls keep final
content delivery, commerce growth, engineering implementation, risk/compliance,
CEO, Cleaner, Governance Master, GPT-Image, provider ingestion, vector publish,
source deletion, Live sync, and Current rebuild outside the candidate boundary.

The commerce/growth seed covers `paishu-commerce-growth-system` with positive
cases for ecommerce six-blades, commerce operations, PDP/CRO, product data feed,
local business analysis, and sales-growth handoff coordination. Its negative
controls keep final content delivery, knowledge organization, engineering
implementation, risk/compliance, CEO, Cleaner, Governance Master, GPT-Image,
provider/store actions, financial advice, deletion, ad spend, Live sync, and
Current rebuild outside the candidate boundary.

The risk/compliance seed covers `paishu-risk-compliance-system` with positive
cases for security review, threat modeling, policy/legal evidence, records
lifecycle, e-signature readiness, content-claim substantiation, and permission
risk gates. Its negative controls keep final content, knowledge organization,
engineering implementation, commerce growth, CEO, Cleaner, Governance Master,
GPT-Image, provider enforcement, licensed advice, secrets, permission changes,
deletion, deployment, Live sync, and Current rebuild outside the candidate
boundary.

The governance/control-map seed covers `paishu-governance-control-map` with
positive cases for read-only ownership maps, lifecycle dashboards, docs/ADR
control maps, prompt/router evidence, eval coverage, validator references, and
blocked-action registers. Its negative controls keep final content, knowledge
ingest, engineering implementation, risk judgment, commerce growth, CEO,
Cleaner, Governance Master, GPT-Image, provider actions, A2 authorization, queues,
Portable promotion, Live sync, Current rebuild, deletion, permission changes,
and Skill installation outside the candidate boundary.

These seeds are eval seeds only, not Skill packages.

Current Phase 2 validator:

```bash
python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/engineering-delivery-frozen-eval-v1.json

python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/knowledge-research-frozen-eval-v1.json

python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/commerce-growth-frozen-eval-v1.json

python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/risk-compliance-frozen-eval-v1.json

python3 scripts/validate_skill_domain_system_eval.py \
  --matrix 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/skill-domain-system-matrix.json \
  --eval 00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/governance-control-map-frozen-eval-v1.json
```

The validator checks matrix completeness, zero low-confidence rows, single-route
authority, `mutation_authority=false`, `candidate_creation_authority=false`,
positive support-only behavior, and required negative-control coverage.

Current A2 staged source candidate:

```text
00_RUNTIME_GOVERNANCE/evolution/paishu-engineering-delivery-system-v1-20260721/
```

The staged candidate includes a support-only `SKILL.md`, registry, handoff
schema, example handoff, candidate validator, unit tests, A2 staging plan, and
readiness report. It remains outside Portable/Live/Current and does not
authorize promotion.

### Phase 3: Candidate Staging

Only after Phase 2 passes, stage one candidate at a time as a source package.
The first recommended order is:

1. `paishu-engineering-delivery-system`;
2. `paishu-knowledge-research-system`;
3. `paishu-commerce-growth-system`;
4. `paishu-risk-compliance-system`;
5. `paishu-governance-control-map`.

Phase 2 frozen eval coverage is complete for this five-system order. Phase 3
candidate staging remains separately gated and must still proceed one candidate
at a time.

Phase 2 completion report:

```text
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/PHASE2_COMPLETION_REPORT.md
```

Installation review packet:

```text
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/INSTALLATION_REVIEW_PACKET.md
```

Installation completion report:

```text
00_RUNTIME_GOVERNANCE/audits/skill-domain-system-matrix-20260721/INSTALLATION_COMPLETION_REPORT.md
```

Each staged candidate must remain explicit-only and support-only unless a later
approval changes that exact boundary.

### Phase 4: A2 Separately

Promotion, Live sync, Current rebuild, cleanup, and release remain separate
governance actions. A successful matrix or frozen eval does not grant A2
authority.

## Validation Gates

Before any runtime-affecting change:

```bash
python3 scripts/audit_portable_runtime.py
```

For a candidate system:

- frontmatter validation;
- lifecycle review;
- source-review manifest update;
- execution-tier audit;
- route validation;
- candidate frozen routing eval;
- negative-control suite;
- Portable/Live parity after approved A4 sync;
- `bash scripts/final_release_check.sh --package PAISHU-Codex-Current` after any approved Current rebuild.

## Stop Conditions

Stop before mutation if any candidate:

- creates or implies a second active route;
- acts as a hidden global router;
- makes itself final owner by default;
- bypasses CEO, Cleaner, Governance Master, GPT-Image, provider, legal,
  security, privacy, deletion, deployment, or permission gates;
- lacks negative controls;
- depends only on category counts rather than real Skill contracts.

<!-- PAISHU_META updated_at=2026-09-26T03:15:09+08:00 last_verified_at=2026-09-26T03:15:09+08:00 authority_scope=project source_hash=sha256:0570a92295ae99a2e03c0ed2f4cfca618062ec315f3b7c4eb87906837d9517f5 freshness_status=current supersedes=domain-system-291-candidate-baseline superseded_by=none -->
