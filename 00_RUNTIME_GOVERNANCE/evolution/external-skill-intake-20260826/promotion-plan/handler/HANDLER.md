# Hash-bound promotion handler

## Status

`check-only delivered`; no authorization artifact exists and no real apply was run. Handler metadata keeps `mutation_authority=false`.

## Contract

- Default mode is the read-only `--check` path.
- The handler contains no plan-specific digest or target count. A reviewed plan must bind the current handler through `plan.handler.sha256`; the handler independently recomputes the plan's embedded canonical digest and target-set digest.
- Check validates exact source/postimage, target preimage or absence, symlink status, type, mode, hashes, CQO evidence, target scope, and normalized tree inventory.
- Check validates every plan-bound `validation_assets` record and requires those records to cover every script token used by `check_argv` or `postgate_argv`; script substitution or hash drift fails closed.
- Apply is unreachable without both a separate mode-0600 authorization artifact matching `authorization.schema.json` and the exact confirmation token `APPLY_EXACT_PLAN_<FULL_UPPERCASE_PLAN_SHA256>`. This delivery creates neither.
- Staging is created inside the project root and must share a filesystem with every target.
- The two Skill trees and the exact plan-bound derived-file set form one all-or-rollback transaction.
- The plan-bound frozen preimages manifest and every file/tree record are verified before staging. Rollback staging is built from those frozen preimages, not from an ungoverned runtime capture.
- After commit, every exact `plan.postgate_argv` entry runs with `shell=False`, project-root cwd, and its bound timeout. Any nonzero result, timeout, or internal postflight failure triggers rollback.
- On commit or postgate failure, derived files and the Distillation tree are restored from exact frozen staged preimages; only the transaction-created Whiteboard tree is removed.
- Live, Current, Berkshire, provider, cleanup, unrelated rules, absolute targets, symlinks, and target drift are rejected.

## Interface

```text
python3 promotion_handler.py --plan <promotion-plan.json> --project-root <project-root>
python3 promotion_handler.py --check --plan <promotion-plan.json> --project-root <project-root>
```

The future apply interface exists for a separately governed task but must not be used without the exact authorization artifact and platform permission:

```text
python3 promotion_handler.py --apply --plan <promotion-plan.json> --project-root <project-root> --authorization <authorization.json> --authorization-flag APPLY_EXACT_PLAN_<FULL_UPPERCASE_PLAN_SHA256>
```

The handler prints bounded JSON only. It creates no apply receipt, authorization, Live mirror, or Current package.

## Current frozen-plan check

- Plan file SHA-256: `794cacc4705a49bd7cab3491e930b0fbb4f518924ee19b4d947cf7e321e544a6`.
- Embedded plan SHA-256: `d21df0ac2b9836d94e44be876a9d069d2e2cbbcaecba5149b5b2f21d431b4372`.
- Target-set SHA-256: `1827c0fd0adb94b143b9ba2c86638b2a37b58b00a8fc08fa22e72fbde048b49c`.
- Handler SHA-256: `89d56f1915fd9c55d09546b9d34a4451361e56700ad14ee4287b7498c8e0f06d`.
- Frozen preimages manifest SHA-256: `76997a384e08978d6a37e68ff31daeaf5cb2bb35d20c26320cd17fe54a90f661`.
- Logical targets: 9 — two trees plus seven derived files.
- Default and explicit `--check`: `ready`, target count 9, zero writes.
- No authorization artifact exists and apply was not run.

## Validation

Tests exercise only temporary directories: check/no-write, apply success, missing and drifted authorization, target and frozen-preimage hash/mode/symlink drift, injected mid-commit failure, exact plan-command postgate failure, exact rollback, and Live/Current sentinels.
