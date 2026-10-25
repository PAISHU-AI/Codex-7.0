# PAISHU Cleaner Scan Report

- Run ID: `d4299a5e-968b-456c-86e6-9e88f04b791c`
- Session ID: `s2-session-20260723-b20-20-queue-termination-v1-20260719-r2`
- Batch ID: `s2-batch-20260723-b20-20-queue-termination-v1-20260719-r2`
- 扫描层级: `S2_DEEP`
- Plan SHA-256: `1170fbbf19e0bf083783a51a8602b39c5721b97d039c0f4c23fe983f2fa72158`
- P0 whole-batch token: `DELETE-P0:d4299a5e-968b-456c-86e6-9e88f04b791c:1170fbbf19e0bf083783a51a8602b39c5721b97d039c0f4c23fe983f2fa72158`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 0.0 B
- 预计 P1 分组合并/移动预览: 720.0 KiB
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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/LICENSE<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=8192 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=57344 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/que... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/q... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termi... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-terminati... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:28:36Z; allocated=393216 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/q... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=131072 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-a... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_agent_definition.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/que... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agen... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/q... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=8192 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termina... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-te... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=98304 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agen... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T15:51:11Z; allocated=98304 | high | P1 | grouped consolidation preview only; never auto-delete |

### P1 分组合并/移动预览

```sh
# CLEANUP_PENDING: P1 grouped consolidation/move preview only.
# No shipped P1 apply/move path exists; current approval cannot activate one.
# P1 is a cleanup priority only, never approval, permission, or mutation authority.
# grouped-consolidation-preview -- dadcbbdacc3b0f39b16075ed
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/LICENSE'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/LICENSE'
# grouped-consolidation-preview -- 8cd1545b53d445e20633c27b
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/build_owner_capsule.py'
# grouped-consolidation-preview -- a0355a2c9dababeacc0a0de9
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/evolution_engine.py'
# grouped-consolidation-preview -- dda022e03113c615c33c917a
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/export_visible_threads.py'
# grouped-consolidation-preview -- 733bd43a01cf3b8c074de8a7
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/governance_master_policy.py'
# grouped-consolidation-preview -- 5ff8ee560a518233a55d0b46
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/knowledge_governance.py'
# grouped-consolidation-preview -- e8788b31d32ae8c12ca76994
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/repetition_store.py'
# grouped-consolidation-preview -- 537f03af6a33a2b05181ec39
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/routing_policy.py'
# grouped-consolidation-preview -- f7f635ec372798d53f8f7ad1
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/skill_factory.py'
# grouped-consolidation-preview -- 8f2074dc2757711b7a086d4b
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/task_queue.py'
# grouped-consolidation-preview -- f9ef909dc591697634c19723
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# grouped-consolidation-preview -- c320b961689d238a7bb7afef
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/validate_ceo_run.py'
# grouped-consolidation-preview -- 1f1388a737247470368110ad
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# grouped-consolidation-preview -- b79ca364342aef3d435715cd
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_agent_definition.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_agent_definition.py'
# grouped-consolidation-preview -- 69463c637222b4a9cd4e423e
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# grouped-consolidation-preview -- a20d8e644ceae9a2266f7c34
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_evolution_engine.py'
# grouped-consolidation-preview -- e84e1e4eeb5ede381d2c3109
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_export_visible_threads.py'
# grouped-consolidation-preview -- 701d2c4fea765c32faa884bc
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_governance_master_policy.py'
# grouped-consolidation-preview -- ebce965433914b98fd70345a
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_internal_capabilities.py'
# grouped-consolidation-preview -- bfe21e28218a69c9c0555bee
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_queue_e2e.py'
# grouped-consolidation-preview -- e575bfe8b3242c626484ccbe
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_repetition_store.py'
# grouped-consolidation-preview -- d7e046b3695bdfaa1756a74e
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_routing_policy.py'
# grouped-consolidation-preview -- 3d4170784034dd6a0bec9209
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_skill_factory.py'
# grouped-consolidation-preview -- df525069ffc3f9af3ec2027e
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_task_queue.py'
# grouped-consolidation-preview -- 5ab0ce74afd1cbbc60f786bc
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# grouped-consolidation-preview -- a2730544579573a7b96348ad
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2/staging/paishu-ceo-agent/tests/test_validate_ceo_run.py'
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

- 候选计数: `{'P0': 0, 'P1': 26, 'P2': 0, 'P3': 0, 'P4': 0}`
- 排除计数: `{'configuration_or_manifest': 39, 'source_or_media_asset': 49}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 179, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719-r2'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `0`
- 深扫队列: `[]`
- 引用审计: `{'status': 'complete', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 142, 'source_bytes_scanned': 1975005, 'scope_blockers': [], 'errors': [], 'candidate_limit': 2048, 'candidate_items_total': 0, 'candidate_items_audited': 0, 'candidate_items_deferred': 0}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
