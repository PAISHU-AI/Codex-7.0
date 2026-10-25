# Prompt Slimming Contract — V7 Candidate

## Read When

Before changing the active V7 prompt pair, project `AGENTS.md`, startup boot
rules, runtime-version contract, or machine-checkable routing facts.

## Owner

Rule Governor + Runtime Agent Expert + Project assistant.

## Update Trigger

The prompt budget, active prompt files, runtime manifest, registered gate
dependencies, validators, or startup boot contract changes.

## Purpose

Keep pre-routing safety and orchestration invariants hot. The canonical runtime
manifest lives in Portable and resolves in Live from the validated runtime root.
Machine facts, policy entrypoints and budgets stay in contracts; workflows stay cold.
V7 role and routing evidence is owned by the canonical runtime manifest,
`role-mesh-style.md`, exact policy/registry hashes and the routing behavior
validator. The thin prompts retain bootstrap anchors, not duplicated long-form
role or workflow markers. V6 compatibility validation remains available for
legacy contracts without making it the V7 source of truth.

## Acceptance

- `CODEX_HOME` absolute-path and unset-home behavior pass; empty/relative values fail.
- All five gates bind existing policy or registry paths.
- Historical changelogs and active communication behavior remain unchanged.
- Prompt, bootstrap, hot-closure and registered-dependency budgets pass.
- Negative resolver, missing-policy, owner-conflict and gate-order cases pass.
- Missing policy, stale evidence hash and display/compatibility mismatch cases fail.
- Source-only audit passes independently of expected Live, Current and Host-memory drift.
- Candidate validation grants no apply, Live, Current, provider, memory, install or delete authority.

## Validation

Run the V7 manifest and prompt validators against the payload overlay, their
negative unit tests, current runtime routing controls and the isolated payload-v3
validator. Fresh-session semantic behavior remains a separate post-apply gate.

<!-- PAISHU_META updated_at=2026-09-16T13:10+08:00 last_verified_at=2026-09-16T13:10+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
