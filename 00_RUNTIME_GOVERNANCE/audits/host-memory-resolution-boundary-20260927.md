# Host Memory Audit Resolution Boundary

- Recorded: 2026-09-27T22:22:12+08:00. Evidence ledger: `host-memory-diff-ledger-20260927.json`, SHA-256 `7bbbb31b695499a722442309df5d037c9f11919e6f31d3788c72c5770ac75e56`.
- Raw `audit_portable_runtime.py` difference count: 221. Exact categories: Portable-only 175, Host-only 23, same-path byte conflicts 23. Skills, Custom Agents and Agent Skills each have zero Portable/Live differences; `source_ok=true`.
- The project rule currently treats `$HOME/.codex/memories` as observe-only, and the available Host tools provide no governed memory import/merge operation. This task has made no Host Memory writes. A filesystem copy, overwrite, deletion, or relabeling of raw parity would violate the current boundary.

## Possible acceptance choices

1. **Hash-bound protected-memory acceptance:** preserve every current byte and report `raw_memory_parity=false`, `raw_difference_count=221`, and `managed_memory_acceptance=true` only after a reviewed exact-hash read-only policy is accepted. The audit must fail if any path, hash, mode, source authority or exclusion changes; it cannot call the raw trees equal. This changes the acceptance contract and needs explicit user selection plus negative tests.
2. **Raw byte parity:** Portable-only rows need a supported Host import; Host-only rows need a reviewed Portable union or a specifically authorized disposition; same-path conflicts need source and semantic review before any mirror. The 23 conflicts include `MEMORY.md`, `memory_summary.md`, `raw_memories.md`, three memory Skill files and 17 rollout summaries. The current toolset does not expose a platform-managed memory reconciliation operation, and direct editing of the memory folder is restricted by higher-priority memory rules. Exact per-file decisions and a supported platform channel are prerequisites; broad approval cannot make this path executable here.

The Current package and external distribution are excluded in either choice. Existing cancelled or historical CEO Queues do not supply current authorization. No outcome is marked complete by this document.

<!-- PAISHU_META updated_at=2026-09-27T22:22:12+08:00 last_verified_at=2026-09-27T22:22:12+08:00 authority_scope=project source_hash=sha256:7bbbb31b695499a722442309df5d037c9f11919e6f31d3788c72c5770ac75e56 freshness_status=blocked-review supersedes=none superseded_by=none -->
