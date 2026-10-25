# <UserName> Knowledge OS 2.0 Contract

## Authority Layers

```text
governed source -> structured knowledge units -> rebuildable retrieval projection
                  -> paihang-context-pack/v1 -> bounded consumer -> feedback/review
```

- Governed source assets remain the only semantic authority.
- A structured knowledge unit is an accountable interpretation of that source.
- Keyword indexes, embeddings, relation indexes, ranks and context packs are
  derived projections. They never write conclusions back into the authority.
- A digital employee consumes a context pack under a separate SOP, permission,
  approval and audit contract. Retrieval never grants execution authority.

## Typed Knowledge Unit

Every new or materially revised retrieval-ready unit uses
`schema_version: paihang/knowledge-unit-v2` and one or more knowledge types:

- `fact`: a source-backed entity, event, state, rule text or observed value;
- `judgment`: a conclusion with rationale, evidence and declared uncertainty;
- `action`: an executable instruction with preconditions, steps, stop conditions
  and an accountable owner.

Required common fields:

```yaml
schema_version: paihang/knowledge-unit-v2
id: FAQ-0042
title: 退款时效
knowledge_types: [fact, action]
owner: 售后负责人
status: active
access_tier: internal
source_ref: [source/policy-v3.md]
last_reviewed: "2026-08-12"
valid_from: "2026-01-01"
valid_until: null
related_ids: [SOP-0012]
```

Type-specific requirements:

- `fact`: include the exact claim/value and its source span or source reference.
- `judgment`: include `rationale`, supporting `evidence_refs`, confidence and any
  competing interpretation.
- `action`: include `preconditions`, `steps`, `stop_conditions`, `owner`, and
  `human_approval` when the action can change external state.

`valid_from` and `valid_until` are ISO dates. Missing effective-time metadata
means “not time-filterable”, not “permanently valid”. Relationships use stable
knowledge IDs and typed edges when known; an empty relation list is honest and
must not be filled by model guesswork.

## Retrieval Contract

The retrieval router may use these rebuildable channels:

- exact/keyword for IDs, names, clauses, versions and quoted terms;
- lexical/trigram full-text signals for explicit word overlap; BM25 remains a
  future evaluated option and is not claimed by the current PostgreSQL source;
- semantic/vector retrieval for paraphrases and natural-language intent;
- relationship expansion for stable `related_ids` or governed typed edges.

All candidates pass access tier, active/enabled state, effective-time and
optional knowledge-type filters before fusion. Fusion and governance reranking
must remain inspectable. If an automatic embedding call fails, local exact and
lexical retrieval remain available and the fallback is reported. An explicitly
semantic-only request fails honestly instead of pretending semantic search ran.

## Context Compiler Contract

`paihang-context-pack/v1` is the only 2.0 handoff from retrieval to a consumer. It
contains the task, query route, bounded context items, source citations,
authority statement, constraints and human-review receipt. It must state:

- the retrieval projection is not authority;
- answers must stay within supplied context and cite source IDs;
- retrieval grants no execution authority;
- untraceable, expired, untyped legacy or empty context requires review;
- digital-employee consumption requires a separate human-approval decision.

## Compatibility And Migration

Existing v1 assets remain readable. Missing `knowledge_types`, effective dates
or relationships do not justify invented backfill. They are reported as legacy
coverage gaps and become typed during source-backed review. A bulk classifier
may propose types, but only an owner-reviewed source change can mark them
authoritative or trigger a derived re-index.

## Minimum Acceptance

- Three core Skills remain the deployment chain; do not create a fourth
  context-compiler Skill.
- Query routing, embedding fallback, governance rerank and context compilation
  have deterministic tests that require no database or provider.
- Retrieval results carry source URI, owner, review date, channel and
  verification issues.
- Feedback records only bounded outcome/reason codes; it does not retain raw
  prompts, chunks, secrets or private account data.
