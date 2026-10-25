# Frozen promotion plan — approved-pycache-self-open-forward-fix-v2-20260822

本文件是计划，不是批准或 platform permission。

## Portable-first exact targets

| Canonical Portable target | Required pre-SHA-256 | Candidate post-SHA-256 |
|---|---|---|
| `portable-runtime/.codex/agents/paishu-cleaner-agent/scripts/cleanup_engine.py` | `32e26d3f2d45ebaed246ae77c89ed413f519f9858c4afb434051be1261ce0feb` | `9997b237705fd4b9735550d12ba641a1b6ee575b50e7098e0d7311bb9cdb4cad` |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/contracts/cleanup-safety-contract.md` | `c01065a0d2a0d8fbd700eb61ffa7012c313f828c5db76892e3d4b6933a545059` | `d3103a778c52397d66d9b7a89e27b470eb8bd824d2f8a70e376b60baad74564e` |
| `portable-runtime/.codex/agents/paishu-cleaner-agent/tests/test_cleanup_engine.py` | `dc5454d01bf4315e7e01243ef8a5f52331bf061f80c182394a8d7de3d09efc80` | `fe265d000f4fffb52f5755b9fe410a78bfeff12d8f416017a578bfe208494cec` |

## Required later transaction

1. Independent Rule Governor reopens candidate, evidence and waiting packet; recomputes all hashes and exact target set.
2. Obtain a new explicit A1 Portable promotion approval bound to these three targets/prehashes and separate host/platform permission.
3. Apply Portable-first only; any prehash, path, symlink, evidence or target-set drift fails closed before write.
4. Run the full Cleaner suite, focused tests, routing, definition, static shadow and Portable integrity checks against promoted bytes.
5. Stop. Live parity is a separate A2 exact-target authorization and platform-permission transaction.
6. Only after verified Live parity, start a fresh Cleaner SCAN. No old scan/plan/approval/permission/driver binding may cross this boundary.
7. Any future deletion requires a new exact target set, user authorization, independently reviewed platform permission and new engine-bound driver.

## Forbidden in this transaction

- No Portable, Live, Current, Queue or Memory mutation.
- No reuse of old Run `pycache-scan-c62da794785f8c5de2136a38`, Batch `pycache-batch-dfcbebea82b2d29d696ddf2d`, plan SHA `9627bd8e…47a5`, platform receipt or driver SHA `12524ea4…caae`.
- No deletion, rename, quarantine, glob, rmtree, recursive operation or candidate-cache cleanup.
- No claim that the candidate is promoted, installed, Live-discovered or authorized to apply the old ten-target deletion.
