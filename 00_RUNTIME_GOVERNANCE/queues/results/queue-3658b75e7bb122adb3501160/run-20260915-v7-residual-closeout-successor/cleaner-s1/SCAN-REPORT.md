# PAISHU Cleaner Scan Report

- Run ID: `run-20260915-v7-residual-cleaner-s1-current`
- Session ID: `session-20260915-v7-residual-cleaner-s1`
- Batch ID: `batch-20260915-v7-residual-cleaner-s1`
- 扫描层级: `S1_FAST`
- Plan SHA-256: `68d0d6ce4b9bc0b20a675a06670ffc19f8d7fc5ba919ea4c8eabb8ce3b98c53e`
- P0 whole-batch token: `DELETE-P0:run-20260915-v7-residual-cleaner-s1-current:68d0d6ce4b9bc0b20a675a06670ffc19f8d7fc5ba919ea4c8eabb8ce3b98c53e`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 28.0 KiB
- 预计 P1 分组合并/移动预览: 0.0 B
- P2 人工复核空间: 0.0 B

## P0 固定审批清单（删除能力禁用）

1. `/Users/hinchamtsang/GPT Codex PAISHU HONE /.DS_Store` (`7fcdcd2528c4196ac12205e58c59970e41b4667f26d8f478d7943b8e31a07f15`)
2. `/Users/hinchamtsang/GPT Codex PAISHU HONE /PAISHU标识/.DS_Store` (`d5d0f3b7257a4c2c241205e2dee0b2f9aef3fd7a4c977c2810fecd792340f0c7`)

## P0

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| /Users/hinchamtsang/GPT Codex PAISHU HONE /.DS_Store | file | fixed operating-system metadata residue; ref=not_referenced; ignored=False; open=closed; mtime=2026-09-15T02:15:02.823766Z; allocated=20480 | high | P0 | eligible for the fixed P0 approval plan; shipped mutation is disabled |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /PAISHU标识/.DS_Store | file | fixed operating-system metadata residue; ref=not_referenced; ignored=False; open=closed; mtime=2026-09-10T13:01:58.758953Z; allocated=8192 | high | P0 | eligible for the fixed P0 approval plan; shipped mutation is disabled |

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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /tests/__pycache__ | directory | P0 predicates failed: p0_class_supported, reference_affirmative, same_device_and_safe_tree; ref=unknown; ignored=False; open=closed; mtime=2026-09-15T01:34:23.871776Z; allocated=0 | high | P3 | report only; obtain complete bounded evidence in a fresh scan |

## P4

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P4 项 | - | P4 | - |

## 计数与边界

- 候选计数: `{'P0': 2, 'P1': 0, 'P2': 0, 'P3': 1, 'P4': 0}`
- 排除计数: `{}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 7, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE '], 'pending_roots': []}`
- 建议进入 S2_DEEP: `True`
- S1 延后重复候选数: `0`
- 深扫队列: `[{'id': 'item-8eb2c69fe5bf68f6bb976168', 'path': '/Users/hinchamtsang/GPT Codex PAISHU HONE /tests/__pycache__', 'category': 'build_or_cache', 'reason': 's1_fast_deferred_expensive_evidence', 'recommended_scan_tier': 'S2_DEEP'}]`
- 引用审计: `{'status': 'disabled_fast_tier', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 0, 'source_bytes_scanned': 0, 'scope_blockers': [], 'errors': []}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。

## 精确范围绑定

- 输入候选: `7`；父子去重后逻辑候选: `3`。
- Handoff 语义摘要: `987b73b6e3cd69a485dd5533add08e367c0e101eab13ae00a91e4b337cfc297c`。
- 输入漂移: `detected_and_reaudited`。
- 本次未遍历整个项目，只核验 handoff 的精确候选及必要安全证据。
- 写入仅限本报告与冻结计划；未删除、移动、改名或改写候选。
