# PAISHU Cleaner Scan Report

- Run ID: `68773251-901c-4aab-9503-c5eec0c67b8e`
- Session ID: `session-68773251-901c-4aab-9503-c5eec0c67b8e`
- Batch ID: `batch-68773251-901c-4aab-9503-c5eec0c67b8e`
- 扫描层级: `S1_FAST`
- Plan SHA-256: `8a7326c45d4753eb2fe33a1d1f89c635cf3d99c486f31873f4674d3368229097`
- P0 whole-batch token: `DELETE-P0:68773251-901c-4aab-9503-c5eec0c67b8e:8a7326c45d4753eb2fe33a1d1f89c635cf3d99c486f31873f4674d3368229097`
- Report schema: `paishu-cleaner/scan-report-v2`
- 状态: 仅扫描；未执行清理写入（cleanup_writes_performed=false）
- 边界: P0-P4 只是清理优先级，不是 A0-A4、批准、平台权限或变更授权。
- 预计 P0 可释放: 0.0 B
- 预计 P1 分组合并/移动预览: 0.0 B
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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /tests/__pycache__ | directory | P0 predicates failed: p0_class_supported, reference_affirmative, same_device_and_safe_tree; ref=unknown; ignored=False; open=closed; mtime=2026-09-16T13:36:40.026335Z; allocated=0 | high | P3 | report only; obtain complete bounded evidence in a fresh scan |
| /Users/hinchamtsang/GPT Codex PAISHU HONE /tests/test_rights_source_selection_v2.py | file | version/replacement keyword is only a candidate; bounded code, config, and document reference audit is not affirmative; ref=unknown; ignored=False; open=not_checked; mtime=2026-09-15T13:34:49.472260Z; allocated=4096 | low | P3 | retain; obtain affirmative bounded reference audit before P1 |

## P4

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P4 项 | - | P4 | - |

## 计数与边界

- 候选计数: `{'P0': 0, 'P1': 0, 'P2': 0, 'P3': 2, 'P4': 0}`
- 排除计数: `{'configuration_or_manifest': 2}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 56, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /tests'], 'pending_roots': []}`
- 建议进入 S2_DEEP: `True`
- S1 延后重复候选数: `51`
- 深扫队列: `[{'id': 'item-8eb2c69fe5bf68f6bb976168', 'path': '/Users/hinchamtsang/GPT Codex PAISHU HONE /tests/__pycache__', 'category': 'build_or_cache', 'reason': 's1_fast_deferred_expensive_evidence', 'recommended_scan_tier': 'S2_DEEP'}, {'id': 'item-b55a35cd1fea3aa506a37dca', 'path': '/Users/hinchamtsang/GPT Codex PAISHU HO...`
- 引用审计: `{'status': 'disabled_fast_tier', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 0, 'source_bytes_scanned': 0, 'scope_blockers': [], 'errors': []}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
