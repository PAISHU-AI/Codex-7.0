# PAISHU Runtime 7.0 Full Reference

This is the audit and operator reference for the thin V7 runtime prompt. The
executable hot-path source is `codex-prompt-v7.0-runtime.md`; machine facts come
from `00_RUNTIME_GOVERNANCE/state/runtime-manifest.json` and
`runtime-version.json`.

## Layering

- Hot prompt: precedence, authority, routing order, privacy and acceptance.
- Machine contracts: versions, paths, owners, routes, budgets and validators.
- Cold guidance: orchestration, engineering, UI, Skill lifecycle, project memory,
  content/Office/media and provider workflows.
- Project overlay: stack, commands, modules, protected assets and delivery facts.

## Invariants

- `PAISHU Source Route` is the sole route for governed Skill assets.
- Canonical Portable is source authority; Live and Current are derived.
- User actions are A1/A2; platform permission is independent.
- Gate order is CEO, Cleaner, Governance Master, Content Design, Executive Owner.
- Skills are subordinate to one active Owner and never bypass the control plane.
- Secrets, private sessions, credentials and Host-memory overwrite are excluded.
- Current facts are validator evidence, never hard-coded prompt claims.

## Release

Activation requires current G01-G15 evidence, exact pre/post hashes, one writer
per target, frozen plan/approval, Portable-first apply, fresh-session behavior,
then separately authorized Live and Current gates. A candidate or test pass does
not grant promotion, synchronization, release, cleanup or deletion authority.
