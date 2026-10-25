# PAISHU Cleaner Scan Report

- Run ID: `dca2ab11-8304-4dad-ab8e-e95d852bbe06`
- Session ID: `s2-session-20260723-b19-19-queue-termination-v1-20260719`
- Batch ID: `s2-batch-20260723-b19-19-queue-termination-v1-20260719`
- 扫描层级: `S2_DEEP`
- Plan SHA-256: `8a66fc5c86fc5d57ee83a1c1075217f2451347941793c7e827e38bb0973c49cd`
- P0 whole-batch token: `DELETE-P0:dca2ab11-8304-4dad-ab8e-e95d852bbe06:8a66fc5c86fc5d57ee83a1c1075217f2451347941793c7e827e38bb0973c49cd`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 0.0 B
- 预计 P1 分组合并/移动预览: 716.0 KiB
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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/LICENSE<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/st... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.291859Z; allocated=8192 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.305228Z; allocated=57344 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.304654Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.301383Z; allocated=49152 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queu... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.305053Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-te... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.301208Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.301562Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-terminat... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.304295Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-terminati... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.300643Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.301028Z; allocated=385024 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queu... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.300815Z; allocated=81920 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.304476Z; allocated=131072 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agen... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.304865Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_agent_definition.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.298984Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_build_owner_capsule.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.299375Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_evolution_engine.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.296246Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_export_visible_threads.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/que... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.299774Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_governance_master_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/q... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.295149Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_internal_capabilities.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queu... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.295376Z; allocated=8192 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-terminatio... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.300148Z; allocated=65536 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_repetition_store.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.299184Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_routing_policy.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termi... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.296023Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_skill_factory.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termin... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.295608Z; allocated=16384 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-terminati... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.299961Z; allocated=98304 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_audit_artifacts.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/q... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.299562Z; allocated=32768 | high | P1 | grouped consolidation preview only; never auto-delete |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_ceo_run.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-ter... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-19T16:02:02.295812Z; allocated=98304 | high | P1 | grouped consolidation preview only; never auto-delete |

### P1 分组合并/移动预览

```sh
# CLEANUP_PENDING: P1 grouped consolidation/move preview only.
# No shipped P1 apply/move path exists; current approval cannot activate one.
# P1 is a cleanup priority only, never approval, permission, or mutation authority.
# grouped-consolidation-preview -- bc7c93dff9b2aa5a20c30e23
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/LICENSE'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/LICENSE'
# grouped-consolidation-preview -- 60e2eb7297495e8c3ec4d75c
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/build_owner_capsule.py'
# grouped-consolidation-preview -- d0937b03506248d996e746ea
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/evolution_engine.py'
# grouped-consolidation-preview -- 544e38ad588641e6a7ebf23c
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/export_visible_threads.py'
# grouped-consolidation-preview -- 7223769a1ef7589ec76cf0dd
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/governance_master_policy.py'
# grouped-consolidation-preview -- 6c3cee8c76a3dc9938db8d9d
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/knowledge_governance.py'
# grouped-consolidation-preview -- 1e502d1d7971ea13328cc6d5
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/repetition_store.py'
# grouped-consolidation-preview -- fbeacadf28dd5f66a729247a
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/routing_policy.py'
# grouped-consolidation-preview -- 043bbe44dd33277f03a2c271
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/skill_factory.py'
# grouped-consolidation-preview -- bacb789617101dfdc9ad162d
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/task_queue.py'
# grouped-consolidation-preview -- 115c6f80c09a93ef9420ad39
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/validate_audit_artifacts.py'
# grouped-consolidation-preview -- 9bfcc9d2080747f14c9b9176
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/validate_ceo_run.py'
# grouped-consolidation-preview -- abaa56a0337df03131ba75af
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/scripts/validate_internal_capabilities.py'
# grouped-consolidation-preview -- f3c77c9142b4ef13c2d6c5a3
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_agent_definition.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_agent_definition.py'
# grouped-consolidation-preview -- 6f50797b552cc6a170970909
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_build_owner_capsule.py'
# grouped-consolidation-preview -- b4f189a095804c30934faf34
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_evolution_engine.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_evolution_engine.py'
# grouped-consolidation-preview -- 74d4537a75cef6d401244460
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_export_visible_threads.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_export_visible_threads.py'
# grouped-consolidation-preview -- 6c4dd1002d51f232f47af15b
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_governance_master_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_governance_master_policy.py'
# grouped-consolidation-preview -- 47e98f1a0d6ffe8ae96198d2
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_internal_capabilities.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_internal_capabilities.py'
# grouped-consolidation-preview -- 61e33709b0c0ce100f7cbf6d
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_queue_e2e.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_queue_e2e.py'
# grouped-consolidation-preview -- 84f46c22eb012d7608eed7d4
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_repetition_store.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_repetition_store.py'
# grouped-consolidation-preview -- 41e34a8991e46727da5d67b5
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_routing_policy.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_routing_policy.py'
# grouped-consolidation-preview -- 52094a83e5da878d4c2cbb81
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_skill_factory.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_skill_factory.py'
# grouped-consolidation-preview -- 85398ce376bd172b2b92c265
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_task_queue.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_task_queue.py'
# grouped-consolidation-preview -- fbc51f5be4621d5e8a15f6ed
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_validate_audit_artifacts.py'
# grouped-consolidation-preview -- d3302e5c9460f41c8fe576ab
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/integration/portable-runtime/.codex/agents/paishu-ceo-agent/tests/test_validate_ceo_run.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719/staging/paishu-ceo-agent/tests/test_validate_ceo_run.py'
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
- 排除计数: `{'configuration_or_manifest': 33, 'source_or_media_asset': 49}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 173, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/queue-termination-v1-20260719'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `0`
- 深扫队列: `[]`
- 引用审计: `{'status': 'complete', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 136, 'source_bytes_scanned': 1927880, 'scope_blockers': [], 'errors': [], 'candidate_limit': 2048, 'candidate_items_total': 0, 'candidate_items_audited': 0, 'candidate_items_deferred': 0}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
