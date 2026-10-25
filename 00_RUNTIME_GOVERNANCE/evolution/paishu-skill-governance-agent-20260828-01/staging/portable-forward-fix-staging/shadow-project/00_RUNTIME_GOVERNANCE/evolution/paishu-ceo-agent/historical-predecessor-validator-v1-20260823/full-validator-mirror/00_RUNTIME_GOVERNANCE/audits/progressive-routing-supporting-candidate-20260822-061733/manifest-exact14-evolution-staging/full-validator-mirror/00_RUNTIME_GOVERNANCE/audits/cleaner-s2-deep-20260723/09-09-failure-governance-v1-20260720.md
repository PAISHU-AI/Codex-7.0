# PAISHU Cleaner Scan Report

- Run ID: `c1204bcd-266d-4790-a3b2-d77fe8437038`
- Session ID: `s2-session-20260723-b09-09-failure-governance-v1-20260720`
- Batch ID: `s2-batch-20260723-b09-09-failure-governance-v1-20260720`
- 扫描层级: `S2_DEEP`
- Plan SHA-256: `0856733ae4d67584d8529a14531c48ac2c5a8c810802940177ecef1f0613af92`
- P0 whole-batch token: `DELETE-P0:c1204bcd-266d-4790-a3b2-d77fe8437038:0856733ae4d67584d8529a14531c48ac2c5a8c810802940177ecef1f0613af92`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 0.0 B
- 预计 P1 分组合并/移动预览: 12.0 KiB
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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720/integration-staging/portable-agent/tests/test_failure_governance.py<br>/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720/... | duplicate_group | content hashes match; no canonical original is inferred; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-20T06:08:24.163296Z; allocated=24576 | high | P1 | grouped consolidation preview only; never auto-delete |

### P1 分组合并/移动预览

```sh
# CLEANUP_PENDING: P1 grouped consolidation/move preview only.
# No shipped P1 apply/move path exists; current approval cannot activate one.
# P1 is a cleanup priority only, never approval, permission, or mutation authority.
# grouped-consolidation-preview -- 9d8f8a77f25cb18d61e68662
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720/integration-staging/portable-agent/tests/test_failure_governance.py'
# member -- '/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720/staging/paishu-ceo-agent/tests/test_failure_governance.py'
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

- 候选计数: `{'P0': 0, 'P1': 1, 'P2': 0, 'P3': 0, 'P4': 0}`
- 排除计数: `{'configuration_or_manifest': 26, 'source_or_media_asset': 14}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 96, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/failure-governance-v1-20260720'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `0`
- 深扫队列: `[]`
- 引用审计: `{'status': 'complete', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 81, 'source_bytes_scanned': 1250652, 'scope_blockers': [], 'errors': [], 'candidate_limit': 2048, 'candidate_items_total': 0, 'candidate_items_audited': 0, 'candidate_items_deferred': 0}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
