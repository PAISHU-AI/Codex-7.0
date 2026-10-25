# PAISHU Knowledge OS 2.0

## Read When

Before changing typed knowledge units, retrieval routing, context compilation,
knowledge-consumer handoff, or deciding whether “2.0” is source-complete or
actually active in the deployed runtime.

## Owner

Knowledge-base owner: PAISHU.
Operational stewards: CDO + Knowledge Base Architect + Runtime Agent Expert + Project assistant.

## Update Trigger

The fact/judgment/action schema, retrieval channels, governance filters,
context-pack contract, feedback loop, deployment state, or acceptance metrics
change.

## Validation

Run the service unit tests, `python3 -B scripts/validate_knowledge_os_2.py`,
`python3 -B scripts/validate_knowledge_skill_closed_loop.py`, and the read-only
knowledge governance audit. Production activation additionally requires the
separately authorized Live/deploy/migration/re-index/Current gates.

## Decision

PAISHU Knowledge OS 2.0 is a hybrid, authority-first context system. It is not
“structure only” and not “vector first”. The governed source and structured
knowledge remain authority; keyword, vector and relationship indexes remain
rebuildable retrieval projections.

```mermaid
flowchart TD
    A["Governed source and permission evidence"] --> B["Typed knowledge units"]
    B --> B1["Fact"]
    B --> B2["Judgment"]
    B --> B3["Action"]
    B1 --> R["Query router"]
    B2 --> R
    B3 --> R
    R --> E["Exact / lexical"]
    R --> V["Semantic / vector"]
    R --> G["Relationship expansion"]
    E --> F["Permission + status + effective-time gate"]
    V --> F
    G --> F
    F --> RR["Fusion + governance rerank"]
    RR --> S["Source traceability verification"]
    S --> C["paishu-context-pack/v1"]
    C --> U1["Q&A / writing / research"]
    C --> U2["Digital employee under separate SOP and approval"]
    U1 --> L["Outcome / failure / human review receipt"]
    U2 --> L
    L --> B
```

## Core Contracts

### Authority and projection

- `source/`, curated `kb/`, `metadata.yml` and governance records own truth,
  provenance, permission and lifecycle.
- PostgreSQL, pgvector, pg_trgm, relation indexes, ranks and context packs are
  derived and rebuildable.
- Retrieval hits do not become facts until their source citation and governance
  state are verified.

### Typed knowledge

New or materially revised retrieval-ready units use
`paishu/knowledge-unit-v2` and declare one or more types:

- `fact`: sourced entity, state, observation, event or rule text;
- `judgment`: conclusion plus rationale, evidence, uncertainty and alternatives;
- `action`: preconditions, steps, stop conditions, owner and approval boundary.

Legacy untyped assets remain readable. They are reported as migration coverage,
not silently classified by a model.

### Retrieval router

The deterministic router supports `auto`, `exact`, `lexical`, `semantic`,
`relationship`, and `hybrid`. Auto mode preserves exact IDs/names, adds
relationship expansion for relation intent, and uses hybrid retrieval for
ordinary natural language. If an automatic embedding request fails, exact and
lexical paths continue and report the fallback. Explicit semantic-only requests
fail honestly.

### Governance gate and context compiler

Candidates are filtered by active/enabled state, access tier, effective date,
optional knowledge type and metadata before fusion. Governance rerank then
surfaces traceable, owned, typed results and reports gaps. The compiler emits
only `paishu-context-pack/v1`, including citations, bounded excerpts,
constraints, authority statement and review receipt.

Every digital-employee pack declares `execution_authority=false` and
`human_approval_required=true`. A later employee may act only after its own SOP,
tool permissions, allow/deny actions, audit and exception escalation are proven.

## Three-Skill Ownership

The deployment chain remains exactly:

```text
knowledge-base-architect
-> structured-text-pipeline
-> paishu-vector-knowledge-service
```

- `knowledge-base-architect` owns authority, information architecture, typed
  knowledge, lifecycle and review.
- `structured-text-pipeline` owns deterministic extraction, source spans,
  confidence and review routing for repeated formats.
- `paishu-vector-knowledge-service` owns derived retrieval routing, filtering,
  fusion, source traceability, context compilation and bounded feedback.

There is no fourth context-compiler Skill. The context compiler is an internal
capability of the existing vector knowledge service.

## Acceptance Levels

### A1 source-ready

- Canonical Portable Skills and service source carry the 2.0 contracts.
- Pure routing/context tests and focused contract validator pass.
- No claim is made about deployed API, database migration or vector parity.

### A2 runtime-active

Requires a new exact authorization for all selected actions:

- mirror the three changed Skills from Portable to Live;
- deploy service source and apply migration `003_knowledge_os_2.sql`;
- run provider-authorized re-index only when governed source metadata changed;
- execute source-backed exact, semantic, relationship, fallback and context-pack
  smoke tests;
- rebuild Current and run parity, restore, freshness, checksum and release gates.

The selected A2 runtime activation completed on 2026-08-12 through Queue
`queue-d443fa523502d1c2a5f6142e`: the three Live Skills match Portable, the
localhost package is `2.0.0`, migration 003 and both indexes are present,
launchd is running, health is `ok`, and 17/17 installed-source tests pass.

The user deliberately excluded provider re-index, external embedding, legacy
auto-reclassification, Current rebuild and cleanup. Consequently “runtime
active” means the local Knowledge OS 2.0 code/schema/service path is active; it
does not claim refreshed vector coverage, automatic typing coverage, or a green
Current/release gate. Existing corpus counts remained unchanged.

## Evaluation

The frozen production benchmark should contain at least 30 real questions and
cover exact IDs, paraphrases, relationship questions, effective-time conflicts,
access boundaries, no-result cases and embedding failure. Track per mode:

- Recall@5 and MRR/NDCG;
- source-traceable result rate;
- access/effective-time violation count;
- fallback rate and no-context rate;
- human-review rate and feedback reason distribution.

Thresholds are release criteria only after a real benchmark is frozen; they
must not be invented from unit tests.

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=2026-08-12T23:32+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=knowledge-system-v1.5 -->
