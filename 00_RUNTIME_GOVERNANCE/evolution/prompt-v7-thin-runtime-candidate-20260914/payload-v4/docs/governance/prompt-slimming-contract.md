# Prompt Slimming Contract — V7 Candidate

## Purpose

Keep pre-routing safety and orchestration invariants hot. The canonical runtime
manifest lives in Portable and resolves in Live from the validated runtime root.
Machine facts, policy entrypoints and budgets stay in contracts; workflows stay cold.

## Acceptance

- `CODEX_HOME` absolute-path and unset-home behavior pass; empty/relative values fail.
- All five gates bind existing policy or registry paths.
- Historical changelogs and active communication behavior remain unchanged.
- Prompt, bootstrap, hot-closure and registered-dependency budgets pass.
- Negative resolver, missing-policy, owner-conflict and gate-order cases pass.
- Candidate validation grants no apply, Live, Current, provider, memory, install or delete authority.

## Verification

Run the V7 manifest and prompt validators against the payload overlay, their
negative unit tests, current runtime routing controls and the isolated payload-v3
validator. Fresh-session semantic behavior remains a separate post-apply gate.
