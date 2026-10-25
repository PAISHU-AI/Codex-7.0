# PAISHU Runtime V7.0 Full Reference

Prompt Revision 7.0.0; prompt filenames use v7.0; visible title marker is (v7.0).

The hot-path source is `codex-prompt-v7.0-runtime.md`. The canonical machine
manifest is `portable-runtime/.codex/skills/yonghu-preferences/references/runtime-manifest.json`;
Live resolves it from `$CODEX_HOME/skills/yonghu-preferences/references/runtime-manifest.json`
or the documented home fallback. `00_RUNTIME_GOVERNANCE/state/runtime-manifest.json`
is a hash-bound project pointer, not a second authority.

## Layers

- Hot prompt: precedence, authorization, authority, routing order, privacy and acceptance.
- Canonical manifest: runtime-root resolution, owners, route policy entrypoints and budgets.
- Cold guidance: orchestration, engineering, UI, Skill lifecycle, memory, content and providers.
- Project overlay: project stack, commands, modules, protected assets and delivery facts.

## System adaptation

The Host and current machine determine the real Skill catalogue, model choices,
reasoning levels, Plugin tools and filesystem permissions. The active PAISHU
runtime uses `yonghu-preferences`, the manifest-registered five gates and the
single `PAISHU Source Route`. Do not substitute another project's `zhuluyou`,
three-entry catalogue, orchestrator, design gate or module checker unless those
assets are actually installed, registered and authorized for this runtime.

Keep simple tasks on the direct path. Reuse validated context; inspect only the
source and rule slice needed for a new decision. After the Host gates, select one
primary Owner and one matching primary Skill, with at most two necessary support
assets. Search results are candidates; Host discovery, file validity, tool
dependencies and semantic task fit must all be checked before invocation.

For independently owned work, the Primary first freezes expected behavior,
interfaces, dependencies, write ownership and acceptance checks. Agent reports
are inputs to Primary review. The Primary reads the integrated code and relevant
callers, checks real test output, and takes over repair after the first failed
acceptance. Do not infer a model or reasoning override from prompt text.

For code changes, preserve the repository's language and stack. Use clear
business boundaries, readable error handling and risk-matched validation.
Rust-specific checks are conditional on a Rust project and its actual MSRV,
feature combination and toolchain; do not impose `--all-features` or a foreign
module layout on this workspace. Formatting, schema checks, rendered artifacts
and model summaries are each partial evidence; behavior and integration need
their own checks. Recheck after source changes, then stop broad retesting once
required checks pass and no concern remains.

Read/write scope, memory destination, Live synchronization, Current packaging
and release authority remain separate decisions. A project AGENTS file contains
current rules, while project facts and history stay in the relevant project
sources. A session adaptation never silently becomes a global user preference.

## Invariants

- `PAISHU Source Route` is the sole governed Skill route.
- Canonical Portable is source authority; Live and Current are derived.
- User actions are A1/A2 and platform permission is independent.
- Gate order is CEO, Cleaner, Governance Master, Content Design, Executive Owner.
- Every gate has a real policy or registry entrypoint; missing mandatory paths fail closed.
- Skills remain subordinate to one active Owner.
- Historical changelogs are append-only; V7 adds a new entry instead of rewriting V6 evidence.
- Existing communication behavior remains active unless explicitly superseded.
- Every reply puts its complete main result in one copyable fence in the normal
  chat bubble: `markdown` for prose/mixed content, the actual language for
  code/commands/data, and `text` or `diff` for logs/patches. Mixed types use
  one outer Markdown fence with nested snippets. Add at most one useful,
  non-duplicative explanation block tagged by its content: `markdown` for
  narrative, valid `yaml` for structured fields, or actual code language for
  executable examples. Explanation-only replies use the matching format.
  Never move or repeat the deliverable in the explanation block.
  Rendered UI and clickable artifact navigation stay outside the fences.
  Format prose/YAML as readable short lines and code only at syntax-safe breaks.
  Where bubble styling is controllable, user tail points right, Codex tail
  left, and each bubble is at most 50% of the usable conversation-column width.
  Native Codex bubble chrome and word wrap are client-owned; never claim that
  prompt text changed them without visual verification.
- Every task renders the compact V7.0 role title UI with actual roles; when
  staged evidence is clear, `COMM-007` combines title and progress in one UI
  at opening and verified nodes. Simple tasks use title-only UI and answer
  directly; final answers need no duplicate progress card.
- Every turn validates the Live manifest and reads its fixed bootstrap before
  role selection or a user-facing reply, including simple conversation. Read
  role-mesh when its trigger matches and show only actually activated roles;
  use `# 🎭 <dialogue title displays> (v7.0)` only as rendering fallback;
  simple conversation uses only the validated assistant name, and missing
  mandatory bootstrap context is `manual_check`.
- Secrets, private sessions, credentials and Host-memory overwrite remain excluded.

## Release boundary

Activation requires a current G01-G15 audit, exact pre/post hashes, one writer
per target, a frozen plan and approval, Portable-first apply, negative resolver
tests and fresh-session behavior. Live and Current remain separately authorized.
A candidate or static pass grants no promotion, synchronization, release,
cleanup or deletion authority.

Gate identities: CEO_SCOPE_V1, CLEANER_SCOPE_V1, GOVERNANCE_MASTER_SCOPE_V1, CONTENT_DESIGN_SCOPE_V1, EXECUTIVE_OWNER_DISPATCH_V1. Legal paths: CEO -> Owner -> Skill and Host -> Owner -> Skill.
