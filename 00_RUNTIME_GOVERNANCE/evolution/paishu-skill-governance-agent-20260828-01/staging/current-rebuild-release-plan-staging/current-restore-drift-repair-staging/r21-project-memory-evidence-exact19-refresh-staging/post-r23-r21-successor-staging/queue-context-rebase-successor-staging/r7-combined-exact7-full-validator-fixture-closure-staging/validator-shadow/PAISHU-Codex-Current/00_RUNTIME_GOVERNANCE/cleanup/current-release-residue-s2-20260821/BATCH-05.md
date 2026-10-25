# PAISHU Cleaner Scan Report

- Run ID: `current-release-residue-s2-batch-05-20260821`
- Session ID: `session-current-release-residue-s2-20260821`
- Batch ID: `batch-current-release-residue-s2-05-20260821`
- 扫描层级: `S2_DEEP`
- Plan SHA-256: `9ec92a3977dcd6251c2c1f2eebb210c65beaa6fa3cc903b1a5d34f1475d8bf13`
- P0 whole-batch token: `DELETE-P0:current-release-residue-s2-batch-05-20260821:9ec92a3977dcd6251c2c1f2eebb210c65beaa6fa3cc903b1a5d34f1475d8bf13`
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
| /Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/single-finding-prebinding-scope-v3-20260820/shadow-project/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/__pycache__ | directory | complete tree fingerprint obtained, but exact-zone-only policy forbids parent/sibling reference, gitignore, and regeneration inspection; ref=unknown; ignored=False; open=closed; mtime=2026-08-20T04:26:29.999929Z; allocated=724992 | high | P3 | report only; no P1 preview without separately bounded parent evidence |

## P4

| 文件路径 | 类型判定 | 依据 | 置信度 | 处理优先级 | 建议动作 |
|---|---|---|---|---|---|
| - | - | 无 P4 项 | - | P4 | - |

## 计数与边界

- 候选计数: `{'P0': 0, 'P1': 0, 'P2': 0, 'P3': 1, 'P4': 0}`
- 排除计数: `{}`
- 扫描异常: `0`（异常不提升为可执行项）
- 预算状态: `{'status': 'complete', 'reason': None, 'entries_seen': 3, 'completed_roots': ['/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/evolution/paishu-ceo-agent/single-finding-prebinding-scope-v3-20260820/shadow-project/portable-runtime/.codex/agents/paishu-ceo-agent/scripts/__pycache__'], 'pending_roots':...`
- 建议进入 S2_DEEP: `False`
- S1 延后重复候选数: `0`
- 深扫队列: `[]`
- 引用审计: `{'status': 'complete', 'method': 's2_single_pass_bounded_text_index', 'source_files_scanned': 0, 'source_bytes_scanned': 0, 'scope_blockers': [], 'errors': [], 'candidate_limit': 2048, 'candidate_items_total': 1, 'candidate_items_audited': 1, 'candidate_items_deferred': 0}`
- P1 仅分组合并/移动预览；P2 逐项复核；P3 延后/未知/证据不完整且仅报告；P4 保护/禁止/保留且永不处理。
- 高风险治理资产保持在 P0-P4 之外，继续走独立 AUDIT_HIGH_RISK。
- 空间释放结果只在执行后的独立回执中计算。
