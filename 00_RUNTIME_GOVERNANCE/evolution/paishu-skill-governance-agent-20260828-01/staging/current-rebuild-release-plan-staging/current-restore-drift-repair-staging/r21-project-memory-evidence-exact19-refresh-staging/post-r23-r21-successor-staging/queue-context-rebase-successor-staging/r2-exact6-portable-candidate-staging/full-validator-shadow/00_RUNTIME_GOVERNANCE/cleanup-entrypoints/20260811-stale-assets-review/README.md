# PAISHU stale asset delete entrypoints - 2026-08-11

本目录只生成删除入口，不代表已经执行删除。

## 入口 1：可申请删除

预览：

```bash
bash "00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/delete-safe-candidates.sh"
```

执行删除：

```bash
PAISHU_CONFIRM_DELETE=SAFE_CANDIDATES_20260811 \
bash "00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/delete-safe-candidates.sh"
```

路径清单：`safe-delete-paths.txt`

## 入口 2：不建议直接删

预览：

```bash
bash "00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/delete-review-required-candidates.sh"
```

执行删除：

```bash
PAISHU_CONFIRM_DELETE=REVIEW_REQUIRED_20260811 \
PAISHU_ASSUME_HIGH_RISK_DELETE=1 \
bash "00_RUNTIME_GOVERNANCE/cleanup-entrypoints/20260811-stale-assets-review/delete-review-required-candidates.sh"
```

路径清单：`review-required-delete-paths.txt`

## 强保护边界

两个入口都不会删除：

- `portable-runtime/`
- `Asset package ZIP/`
- `docs/memory/`
- `.codex/` 或 `.agents/`
- `AGENTS.md`
- `.ai_project.md`

第二个入口还拒绝删除完整 `00_RUNTIME_GOVERNANCE/queues/` 和完整 `00_RUNTIME_GOVERNANCE/audits/`，只允许删除本次只读审查中列出的 stale `.lock` 文件和指定候选区。
