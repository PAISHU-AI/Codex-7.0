# PAISHU Cleaner Scan Report

- Run ID: `bd68021f-3a32-4e11-8394-fc4f0ec13c82`
- Session ID: `session-bd68021f-3a32-4e11-8394-fc4f0ec13c82`
- Batch ID: `batch-bd68021f-3a32-4e11-8394-fc4f0ec13c82`
- 扫描层级: `S1_FAST`
- Plan SHA-256: `2828229c086011ac74fad11497ff72ffec394c5d560780ff8f3c61f43706c352`
- P0 whole-batch token: `DELETE-P0:bd68021f-3a32-4e11-8394-fc4f0ec13c82:2828229c086011ac74fad11497ff72ffec394c5d560780ff8f3c61f43706c352`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 4.0 KiB
- 预计 P1 分组合并/移动预览: 0.0 B
- P2 人工复核空间: 0.0 B

## P0 固定审批清单（删除能力禁用）

1. `/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/agent-validation/cleaner-fixture/.DS_Store` (`09a1ecc417e01afd8a761aa2f1192b46bafc47cf84ab23cc9a99bf314e8ef19c`)

## P0

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/agent-validation/cleaner-fixture/.DS_Store | file | fixed operating-system metadata residue; ref=not_referenced; ignored=False; open=closed; mtime=2026-10-03T09:23:00.300177Z; allocated=4096 | high | P0 | eligible for the fixed P0 approval plan; shipped mutation is disabled |

## P1

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P1 项 | - | P1 | - |

### P1 分组合并/移动预览

```sh
# CLEANUP_PENDING: P1 grouped consolidation/move preview only.
# No shipped P1 apply/move path exists; current approval cannot activate one.
# P1 is a cleanup priority only, never approval, permission, or mutation authority.
# no P1 items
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

- 候选计数: `{'P0': 1, 'P1': 0, 'P2': 0, 'P3': 0, 'P4': 0}`
- 排除计数: `{'declared_keep_root:/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/agent-validation/cleaner-fixture/keep.md': 1}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 2, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-next-evidence-pass-20261003/primary/agent-validation/cleaner-fixture'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `1`
- 深扫队列: `[]`
- 引用审计: `{'status': 'disabled_fast_tier', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 0, 'source_bytes_scanned': 0, 'scope_blockers': [], 'errors': []}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
