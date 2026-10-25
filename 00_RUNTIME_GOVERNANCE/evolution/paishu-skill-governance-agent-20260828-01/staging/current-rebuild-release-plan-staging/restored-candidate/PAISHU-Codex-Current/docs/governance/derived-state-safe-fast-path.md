# Derived State Provably Safe Fast Path

## Read When

Before deleting, disabling, or deactivating derived runtime state such as vector
projection rows, generated indexes, cache projections, package-derived manifests,
or other machine-rebuildable state.

## Owner

Rule Governor + Project assistant + current domain owner.

## Update Trigger

The project changes how it classifies derived state, proves orphan/supersession
status, prepares pre-action backups, binds deletion identifiers, or continues an
approved cleanup/remediation plan.

## Validation

Check the operation has machine evidence for source absence or supersession,
a fresh pre-action backup, and an exact target-id list. Confirm this document,
`AGENTS.md`, and any task status record agree before claiming the fast path.

## Purpose

This rule defines a narrow fast path for derived state deletion or disablement
when the safety proof is machine-verifiable. It reduces repeated manual round
trips for orphaned or superseded derived records without creating a new
mutation authority.

## Fast Path Preconditions

All conditions are required:

1. The source object is absent or superseded by current machine evidence.
2. A fresh backup or reversible export exists before the action.
3. The target set is bound by exact stable identifiers, not by a broad query,
   fuzzy path pattern, timestamp window, or owner intuition.

The plan must also state the operation type, affected derived-state store,
expected count, validation command, rollback or restore evidence location, and
the current A2/platform permission boundary when mutation is required.

## Allowed Scope

The fast path may apply to derived state that can be rebuilt from retained
authoritative sources, including vector projection rows, generated retrieval
indexes, stale package-derived manifests, disabled cache records, and similar
non-authoritative projections.

It may authorize one continuous execution inside the same exact plan after A2
approval, provided the source evidence, backup path, target identifiers, count,
operation class, and platform permission envelope do not drift.

## Hard Exclusions

This rule does not apply to:

- Canonical Portable runtime assets;
- Live runtime mirrors;
- original durable memory files or memory evidence originals;
- source knowledge files under registered knowledge roots;
- secrets, credentials, provider state, account data, or login state;
- any target whose authoritative replacement, source absence, or backup cannot
  be machine-verified.

These assets still require their normal owner, review, exact plan, and
permission workflow.

## Non-Retroactivity

This rule does not retroactively change prior authorizations, sealed queues,
blocked cleanup findings, Cleaner reports, or historical audit conclusions.
Existing work can use the rule only after a current task binds a fresh plan to
the three required proofs.

## Failure Rules

Stop before mutation when any proof is missing, the target count drifts, a target
identifier is not exact, the backup cannot be verified, the operation reaches a
hard exclusion, or platform permission is unavailable. Do not replace this
failure with a broad Cleaner scan, provider action, Live sync, Current rebuild,
or manual queue edit unless that action has its own current authorization.

<!-- PAISHU_META created_at=2026-07-31T04:54+08:00 updated_at=2026-07-31T04:54+08:00 last_verified_at=2026-07-31T04:54+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
