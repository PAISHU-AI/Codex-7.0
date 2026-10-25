# PAISHU Runtime V7.0 Full Reference

Prompt Revision 7.0.0; compatibility filenames remain v6.0; visible title marker is (v7.0).

The hot-path source is `codex-prompt-v6.0-runtime.md`. The canonical machine
manifest is `portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json`;
Live resolves it from `$CODEX_HOME/skills/yonghu-preferences/references/runtime-manifest.json`
or the documented home fallback. `00_RUNTIME_GOVERNANCE/state/runtime-manifest.json`
is a hash-bound project pointer, not a second authority.

## Layers

- Hot prompt: precedence, authorization, authority, routing order, privacy and acceptance.
- Canonical manifest: runtime-root resolution, owners, route policy entrypoints and budgets.
- Cold guidance: orchestration, engineering, UI, Skill lifecycle, memory, content and providers.
- Project overlay: project stack, commands, modules, protected assets and delivery facts.

## Invariants

- `PAISHU Source Route` is the sole governed Skill route.
- Canonical Portable is source authority; Live and Current are derived.
- User actions are A1/A2 and platform permission is independent.
- Gate order is CEO, Cleaner, Governance Master, Content Design, Executive Owner.
- Every gate has a real policy or registry entrypoint; missing mandatory paths fail closed.
- Skills remain subordinate to one active Owner.
- Historical changelogs are append-only; V7 adds a new entry instead of rewriting V6 evidence.
- Existing communication behavior remains active unless explicitly superseded.
- Secrets, private sessions, credentials and Host-memory overwrite remain excluded.

## Release boundary

Activation requires a current G01-G15 audit, exact pre/post hashes, one writer
per target, a frozen plan and approval, Portable-first apply, negative resolver
tests and fresh-session behavior. Live and Current remain separately authorized.
A candidate or static pass grants no promotion, synchronization, release,
cleanup or deletion authority.

Gate identities: CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, CONTENT_DESIGN_SCOPE_V1, EXECUTIVE_OWNER_DISPATCH_V1. Legal paths: CEO -> Owner -> Skill and Host -> Owner -> Skill.
