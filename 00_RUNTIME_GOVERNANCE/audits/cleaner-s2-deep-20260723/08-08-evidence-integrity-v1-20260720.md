# PAISHU Cleaner Scan Report

- Run ID: `8efa187f-fcf2-40a7-b58b-2270c2fb46f1`
- Session ID: `s2-session-20260723-b08-08-evidence-integrity-v1-20260720`
- Batch ID: `s2-batch-20260723-b08-08-evidence-integrity-v1-20260720`
- 扫描层级: `S2_DEEP`
- Plan SHA-256: `d1003e019252b64339eb4329cd81bdcb9dff239089ac024aa6f4702c25a0d750`
- P0 whole-batch token: `DELETE-P0:8efa187f-fcf2-40a7-b58b-2270c2fb46f1:d1003e019252b64339eb4329cd81bdcb9dff239089ac024aa6f4702c25a0d750`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 0.0 B
- 预计 P1 分组合并/移动预览: 2.4 MiB
- P2 人工复核空间: 0.0 B

## P0 固定审批清单（删除能力禁用）

无 P0 目标；不得执行 apply-p0。

## P0

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P0 项 | - | P0 | - |

## P1

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/LICENSE<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.274382Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integrat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.284577Z; allocated=114688 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/durable_memory_union.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integra... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283774Z; allocated=131072 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283582Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/exact_residue_delete.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integra... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283193Z; allocated=147456 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integ... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.282295Z; allocated=98304 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/int... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.284349Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/knowledge_governance.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integra... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.282104Z; allocated=163840 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.282477Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-s... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283015Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-st... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.281500Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283379Z; allocated=262144 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/validate_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-202607... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.283971Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_agent_definition.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integrat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279760Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integ... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.280129Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_durable_memory_union.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/inte... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.277716Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integrat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279589Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_exact_residue_delete.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/inte... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.278316Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/in... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.280674Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_failure_governance.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integr... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.278841Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.280306Z; allocated=36864 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.278127Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/int... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.278499Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_queue_e2e.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/pais... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.281021Z; allocated=110592 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_queue_persistence_safety.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.277929Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integrat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279933Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_restore_retry_preflight.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/i... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279414Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integratio... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279239Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.278673Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-st... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.280852Z; allocated=212992 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.280500Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integrat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:06:13.279028Z; allocated=196608 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:23:37.099343Z; allocated=786432 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-2026... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T16:23:37.098980Z; allocated=135168 | high | P1 | grouped consolidation preview only; never auto-delete |

### P1 分组合并/移动预览

```sh
# CLEANUP_PENDING: P1 grouped consolidation/move preview only.
# No shipped P1 apply/move path exists; current approval cannot activate one.
# P1 is a cleanup priority only, never approval, permission, or mutation authority.
# grouped-consolidation-preview -- 59d451c53698616b4eccacce
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/LICENSE'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/LICENSE'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/LICENSE'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/LICENSE'
# grouped-consolidation-preview -- f50cb24b0ab48fd14dcd02dc
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/build_owner_capsule.py'
# grouped-consolidation-preview -- 1274d7ccee8cb3ea75664e73
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/durable_memory_union.py'
# grouped-consolidation-preview -- 2e47124c5a308e9ced33c5b6
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/evolution_engine.py'
# grouped-consolidation-preview -- 0ad3a567abf68af4e7844fef
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/exact_residue_delete.py'
# grouped-consolidation-preview -- 02aa921fd69a37874f05eec0
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/export_visible_threads.py'
# grouped-consolidation-preview -- 11189115bd058f7ee48df979
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/governance_master_policy.py'
# grouped-consolidation-preview -- b860d219d8e8a152c442ba25
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/knowledge_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/knowledge_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/knowledge_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/knowledge_governance.py'
# grouped-consolidation-preview -- 1833c833ed69c0c535d3422c
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/repetition_store.py'
# grouped-consolidation-preview -- a0a2a531ce0aaee3bca9d300
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/routing_policy.py'
# grouped-consolidation-preview -- 1b092efb18a5d98fea8b7c88
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/skill_factory.py'
# grouped-consolidation-preview -- d69d8fb30c9686fe3ea0cb9c
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/validate_ceo_run.py'
# grouped-consolidation-preview -- db520331a5b0ca281199fb1d
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# grouped-consolidation-preview -- 93ff6f704ac5e635e6edb66e
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_agent_definition.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_agent_definition.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_agent_definition.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_agent_definition.py'
# grouped-consolidation-preview -- 70f276861b1a7ec1b2e25f82
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# grouped-consolidation-preview -- 12d1a4bb77315fd3d72a1b9a
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_durable_memory_union.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_durable_memory_union.py'
# grouped-consolidation-preview -- afc53b210c8dfc0842c46885
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_evolution_engine.py'
# grouped-consolidation-preview -- b895ebdbfafc54400b5e9ed8
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_exact_residue_delete.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_exact_residue_delete.py'
# grouped-consolidation-preview -- aa5c1faf3ba5990ad5dc058b
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_export_visible_threads.py'
# grouped-consolidation-preview -- 2d4f69f0f271a20e01464ec9
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_failure_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_failure_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_failure_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_failure_governance.py'
# grouped-consolidation-preview -- d85614ded46923b90d7e8d50
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_fresh_session_memory_settlement.py'
# grouped-consolidation-preview -- e8da9dd587db1a7ecfa6d202
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_governance_master_policy.py'
# grouped-consolidation-preview -- 8b327c8706ce9605c0b4ae2f
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_internal_capabilities.py'
# grouped-consolidation-preview -- 936d8cfedf4b36766828801f
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_queue_e2e.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_queue_e2e.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_queue_e2e.py'
# grouped-consolidation-preview -- 25b85a568822ff689513d988
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_queue_persistence_safety.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_queue_persistence_safety.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_queue_persistence_safety.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_queue_persistence_safety.py'
# grouped-consolidation-preview -- eda73257ff718fe0718316d1
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_repetition_store.py'
# grouped-consolidation-preview -- c981330e465059d06b616c5a
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_restore_retry_preflight.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_restore_retry_preflight.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_restore_retry_preflight.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_restore_retry_preflight.py'
# grouped-consolidation-preview -- 4df2858e0352c9cfd55a0449
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_routing_policy.py'
# grouped-consolidation-preview -- 67f1c2ae6b17bac24eca95f9
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_skill_factory.py'
# grouped-consolidation-preview -- ea479493c126898699f14879
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_task_queue.py'
# grouped-consolidation-preview -- 5aa37ab57500e456eeb03152
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# grouped-consolidation-preview -- 0e05df2cb8985184b204e132
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/baseline-r2/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# grouped-consolidation-preview -- 93577e4aa19271c8fbf2d7c5
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/task_queue.py'
# grouped-consolidation-preview -- 3ab58524c575e31475b519b0
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/integration-staging/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging-r3/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720/staging/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
```

## P2

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P2 项 | - | P2 | - |

## P3

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P3 项 | - | P3 | - |

## P4

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P4 项 | - | P4 | - |

## 计数与边界

- 候选计数: `{'P0': 0, 'P1': 34, 'P2': 0, 'P3': 0, 'P4': 0}`
- 排除计数: `{'configuration_or_manifest': 84, 'source_or_media_asset': 56}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 311, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/evidence-integrity-v1-20260720'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `0`
- 深扫队列: `[]`
- 引用审计: `{'status': 'complete', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 275, 'source_bytes_scanned': 4607202, 'scope_blockers': [], 'errors': [], 'candidate_limit': 2048, 'candidate_items_total': 0, 'candidate_items_audited': 0, 'candidate_items_deferred': 0}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
