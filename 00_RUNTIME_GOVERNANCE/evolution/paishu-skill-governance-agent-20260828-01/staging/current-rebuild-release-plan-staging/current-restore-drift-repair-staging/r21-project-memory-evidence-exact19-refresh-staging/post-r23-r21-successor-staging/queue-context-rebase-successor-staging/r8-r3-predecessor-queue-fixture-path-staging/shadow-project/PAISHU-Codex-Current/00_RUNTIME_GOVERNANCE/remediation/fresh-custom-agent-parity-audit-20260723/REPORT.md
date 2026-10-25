# Fresh Custom-Agent Parity Evidence Report

- Queue binding: `queue-6c7b8d94e02bc2d6b0f87a92`, revision `38`, `AUDIT`, no active lease.
- Scope: Canonical Portable `portable-runtime/.codex/agents` versus Live `$HOME/.codex/agents`.
- Evidence mode: A1/A2 only. No Runtime mutation, no package rebuild, no install, and no deletion.
- Transient boundary: seven `__pycache__` files were excluded, matching the runtime audit's managed-difference rule.

## Exact governed parity differences

All seven rows are governed Agent runtime code or contract assets, not Agent TOML identities and not secret-bearing paths. Canonical Portable remains the source. Every proposed Live change is `A4`, exact-target, Portable-to-Live, atomic-copy-no-delete, and requires a fresh post-audit plus a new host/platform permission. There are no Live-only rows and no Portable A3 candidate in this set.

| Relative path | Direction | Portable SHA-256 / mode | Live precondition | Recommendation |
|---|---|---|---|---|
| `paishu-ceo-agent/contracts/status-audit-remediate-queue.md` | same-path conflict | `7fcdfc2d9cd5f666a372ab4b7ee93c3667ed68376afc3604c8c5e1b67a330c83` / `0644` | `bdf4e2df6e36295e6f2f1802004d31f586df2767c36345dc30c167a49f9125b9` / `0644` | A4 mirror after frozen plan + approval + platform permission |
| `paishu-ceo-agent/scripts/generate_audit_artifacts.py` | Portable-only | `4930df635421bc3cc5b277079871acfb2bee8832b9cfd95e939f4e73a4506f9b` / `0644` | absent | A4 add only; no delete |
| `paishu-ceo-agent/scripts/task_queue.py` | same-path conflict | `5f5cd548f2f373afb6952c47253f4177f917b7bd62032096893c27307c18814f` / `0600` | `07a4a3930f838be0503c5ae5cce18b843c5cc1be0bea9e2ed16f27b7d1a1fbd9` / `0644` | A4 mirror after frozen plan + approval + platform permission |
| `paishu-ceo-agent/tests/test_failure_governance.py` | same-path conflict | `665d5a13767571bd881295a90a39ad1c93cf7f21e6943504a41d53e3c1d368c7` / `0644` | `dff60010323ba6d96267eff5c8e9ac780e61ae385ac38806bd8e5cb45f042c9b` / `0644` | A4 mirror after frozen plan + approval + platform permission |
| `paishu-ceo-agent/tests/test_generate_audit_artifacts.py` | Portable-only | `ec420711abaeaefd652b30a61ff5c9ea9aa01c59962b0da087ba5ac589c670b2` / `0644` | absent | A4 add only; no delete |
| `paishu-ceo-agent/tests/test_queue_e2e.py` | same-path conflict | `9de5407157f46345a51cbc61008f3df37104f104c09ca54d8b935e2d225dd7d0` / `0644` | `5427711065b1e2afb8704a0fd5a12c7a5832fe1e1d4ff9e320b5c980e2b1635a` / `0644` | A4 mirror after frozen plan + approval + platform permission |
| `paishu-ceo-agent/tests/test_task_queue.py` | same-path conflict | `3679c499e78aabd7cee11f846f52b27220aed3add287853606d7f4befbbb0a40` / `0600` | `da3026acc88351ab6636bf8d992283960688474fd4b7aa0d9b74c8ff10050512` / `0644` | A4 mirror after frozen plan + approval + platform permission |

## Existing validator signals

- Restore dry-run is read-only by parser/source inspection. It reports `restore_dry_run_ready=0`: `portable-runtime/.codex/agents` has five same-path conflicts; target-only count is zero. This is expected from the five conflict rows above.
- Current freshness validator reports stale Portable-to-package directory and ZIP plus stale source-to-package directory and ZIP. Package and ZIP layouts are valid; checksum is valid. Rebuild remains prohibited until the fresh audit, agent parity, post-audit, and settlement gates complete.

## Exact future Current A4 prehash proposal

| Target | Current SHA-256 |
|---|---|
| `PAISHU-Codex-Current` | `16ce58bba1a6877a473c9143c0e8884002ea7a7ce7c68fc254c51a8ddf9944a5` |
| `PAISHU-Codex-Current.zip` | `ac77ec19ae521ff2801015888d7ada15a46eb7d8ec881ff223abc679ee4ae93b` |
| `PAISHU-Codex-Current.SHA256.txt` | `5c11b08ed252475d90d4e56c225c2b2fdcc8117f75c8da3589bf3a22fb0df3d2` |

This is a future `VERIFY-BUILD-CURRENT-PACKAGE` A4 proposal only. It needs a separate current approval and host/platform permission after all predecessor gates pass.
