# Host Memory: 23 Same-Path Conflict Review

- Reviewed at: 2026-09-27T22:54:12+08:00. Source ledger SHA-256: `7bbbb31b695499a722442309df5d037c9f11919e6f31d3788c72c5770ac75e56`; line-metric supplement SHA-256: `f919a6cc269df8c4f4a4f3b04d09e10dad0e7901de57feea246e253a6ae616f0`. Review is read-only; no Host or Portable memory bytes were changed.
- User-selected acceptance: raw byte parity, not hash-bound report-only acceptance. The raw runtime audit remains red with 221 differences.

## Conflict classes

| Class | Count | Read-only finding | Required decision |
|---|---:|---|---|
| Rollout summaries with identical substantive body | 15 | Ignoring blank lines and one `rollout_path` line, Portable and Host bodies match in order. | Choose a truthful stable provenance pointer; do not read either private session tree to invent evidence. |
| Rollout summaries where Portable is a body superset | 2 | Host has no unique nonblank substantive line absent from Portable; Portable adds 49 and 10 unique lines respectively. | Review the added Portable material and the provenance pointer before selecting final bytes. |
| Aggregate indexes | 3 | `MEMORY.md`, `memory_summary.md`, and `raw_memories.md` are substantially different generations; both sides contain unique index/summary material. | Rebuild from reviewed, scoped source facts; do not concatenate or choose by mtime. |
| Memory Skill files | 3 | `html-editable-delivery`, `office-creative-paishu-execution-layer`, and `paishu-content-file-design` differ in behavior-bearing delivery, route, knowledge or Live wording. | Current Owner must select effective rules from Canonical Portable and verified user/project authority. |

The 17 rollout body comparisons were independently checked by normalized nonblank lines without opening session archives. This content relation does not prove a `rollout_path` is live or that all Portable additions are currently applicable.

## Supported-write channel check

- Current Host tool inventory exposes no bulk Codex-memory merge, restore, import or exact-file mutation tool. `codex --help` exposes no memory subcommand. The only locally documented platform-supported write path is an explicitly requested note append; `docs/migration/portable-runtime-migration.md` says it cannot be repurposed for Host-memory restoration or copied package notes.
- The Agents SDK Sandbox memory API documented by OpenAI is a separate sandbox-workspace feature; its existence does not establish a write channel for this desktop Host's `$HOME/.codex/memories`.
- Therefore the current assistant cannot execute raw byte parity through a supported memory channel. The historical `durable_memory_union.py` contract is not an exception to the current observe-only platform restriction. No filesystem copy, overwrite, deletion, or audit-result relabeling is authorized.
- Next executable step requires a platform-provided memory reconciliation interface and Owner-reviewed exact final bytes for the 23 conflicts plus union decisions for 23 Host-only files. All 221 paths and pre-hashes must be refreshed immediately before that supported operation.

<!-- PAISHU_META updated_at=2026-09-27T22:54:12+08:00 last_verified_at=2026-09-27T22:54:12+08:00 authority_scope=project source_hash=sha256:7bbbb31b695499a722442309df5d037c9f11919e6f31d3788c72c5770ac75e56 freshness_status=blocked-review supersedes=host-memory-resolution-boundary-20260927.md#conflict-classification superseded_by=none -->
