# PAISHU Cleaner Scan Report

- Run ID: `0ea23889-b983-40f6-a598-51f6253c32ec`
- Session ID: `session-0ea23889-b983-40f6-a598-51f6253c32ec`
- Batch ID: `batch-0ea23889-b983-40f6-a598-51f6253c32ec`
- 扫描层级: `S1_FAST`
- Plan SHA-256: `1e202d49e72ffd536af688f614381cc228a60f8bfe6efeef92000698410c864a`
- P0 whole-batch token: `DELETE-P0:0ea23889-b983-40f6-a598-51f6253c32ec:1e202d49e72ffd536af688f614381cc228a60f8bfe6efeef92000698410c864a`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 20.0 KiB
- 预计 P1 分组合并/移动预览: 0.0 B
- P2 人工复核空间: 0.0 B

## P0 固定审批清单（删除能力禁用）

1. `/Users/hinchamtsang/GPT Codex PAISHU HONE /.DS_Store` (`ee32151cf77b3cb45da3728127b298b3e897e1fada9082f8dd50c0c2d045e24e`)

## P0

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| /Users/hinchamtsang/GPT Codex PAISHU HONE /.DS_Store | file | fixed operating-system metadata residue; ref=not_referenced; ignored=False; open=closed; mtime=2026-09-16T06:34:41.213278Z; allocated=20480 | high | P0 | eligible for the fixed P0 approval plan; shipped mutation is disabled |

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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /OPEN-INSTALLED-CODEX-SKILLS | file | symlink is never followed or acted on; ref=unknown; ignored=False; open=not_checked; mtime=2026-07-05T05:29:25.636768Z; allocated=0 | high | P4 | preserve; Cleaner action is prohibited |

## 计数与边界

- 候选计数: `{'P0': 1, 'P1': 0, 'P2': 0, 'P3': 0, 'P4': 1}`
- 排除计数: `{'configuration_or_manifest': 2, 'declared_keep_root:/Users/hinchamtsang/GPT Codex PAISHU HONE /.quarkclouddrive': 1, 'declared_keep_root:/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE': 1, 'declared_keep_root:/Users/hinchamtsang/GPT Codex PAISHU HONE /PAISHU Knowledge Base': 1, 'declared_keep_root...`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 33, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE '], 'pending_roots': []}`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `2`
- 深扫队列: `[]`
- 引用审计: `{'status': 'disabled_fast_tier', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 0, 'source_bytes_scanned': 0, 'scope_blockers': [], 'errors': []}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
