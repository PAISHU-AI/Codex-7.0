---
name: migration-deprecation-pro
description: Plan and execute migrations, deprecations, compatibility transitions, API/schema changes, dependency upgrades, framework upgrades, and large reviewable codebase transforms. Use when replacing modules, changing contracts, or removing old paths safely.
---

# Migration Deprecation Pro

## Workflow

1. Define the old and new behavior, consumers, data, compatibility window, exclusions,
   and exact completion condition.
2. Choose a strategy: staged batches, expand/contract, adapter, feature flag, dual write,
   backfill, or coordinated cutover. Do not mix unrelated semantic changes.
3. Establish a reproducible baseline: inventory query, test state, environment/toolchain,
   generated files, and known exceptions.
4. For broad code changes, read
   [batched-codebase-migration.md](references/batched-codebase-migration.md). Freeze the
   transform and batch manifest before editing.
5. Execute one reviewable batch at a time: transform, inspect, test, record residuals,
   and checkpoint. Use structured parsers or codemods for structured code when practical.
6. Keep external issue, PR, CI, merge, and release operations behind their <UserName> owners
   and explicit authority gates. Local migration progress is not remote completion.
7. Run full compatibility and residual checks after the final batch. Update docs, ADRs,
   changelog, and deprecation notices before removing old paths.

## Required Checks

- Who consumes the old contract, including generated code and external integrations?
- What data must move, remain readable, or be reconciled?
- Can old and new versions coexist, and for how long?
- Which operation is irreversible or lossy?
- What is the stop/recovery condition for each batch?
- What tests prove behavior, compatibility, idempotency, and the absence of residuals?
- What user-facing, operational, or support behavior changes?

## Avoid

- Deleting old paths before consumers migrate.
- Irreversible data changes without an approved recovery or forward-fix path.
- Silent API contract changes.
- Framework upgrades mixed with features, formatting, or unrelated cleanup.
- Regex-only transforms when syntax or semantics determine correctness.
- Treating a decreasing match count as proof when exceptions or generated artifacts were
  not classified.

## Output

State strategy, exact transform, inventory, batches, compatibility risk, recovery path,
tests, residual query, exceptions, remote handoffs, and completion evidence.

## Source Boundary

The reviewed `codebase-migrate` folder in
`composio-community/awesome-codex-skills` commit
`9c9da64cf1bbea611d43dd14a10788d55369b353` had no source-folder license and was used
only to identify a gap in the previous compact workflow. No source text, commands,
scripts, examples, or provider behavior were retained. The batched migration contract is
independently authored <UserName> material.
