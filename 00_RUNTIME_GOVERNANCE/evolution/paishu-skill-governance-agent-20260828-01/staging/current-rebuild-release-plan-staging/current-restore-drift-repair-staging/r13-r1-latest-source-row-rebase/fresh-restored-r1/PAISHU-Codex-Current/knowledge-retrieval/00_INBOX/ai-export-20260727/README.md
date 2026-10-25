# AI Export 20260727 Intake

## Read When

整理、复核或提炼 2026-07-27 导入的外部 AI 导出包时读取。

## Owner

项目助手 + Knowledge Base Architect。

## Update Trigger

原始 ZIP 哈希变化、脱敏索引重建、triage 状态调整、正式沉淀到知识库其他分类时更新。

## Validation

- 原始 ZIP SHA-256 必须等于 `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`。
- 可读索引只能使用 `indexes/` 下脱敏文件。
- 原始 JSON 不展开到本目录；只保留 `source/original-export.zip`。
- 禁止自动合并到 PAISHU 长记忆、Portable Runtime、Live Runtime、Obsidian 或向量投影。

## Scope

本资产是 intake 层，不是正式 active 知识库条目。它保存一个外部 AI 账号导出包的原始源副本、脱敏索引、附件索引和人工复核板。

## Files

- `source/original-export.zip`: 敏感原始源，只作溯源和人工复核，不直接检索。
- `indexes/sanitized-manifest.json`: 汇总统计和治理边界。
- `indexes/sanitized-conversation-index.jsonl`: 对话级脱敏索引。
- `indexes/attachment-index.jsonl`: 附件级脱敏索引，不含附件正文。
- `review/triage-board.md`: 人工复核板。
- `review/category-summary.md`: 粗分类摘要。
- `metadata.yml`: 知识资产元数据。
- `governance.md`: 脱敏、权限、生命周期和后续提炼规则。

## Current Status

`status: review`。下一步是人工选择哪些 `AIEXP-20260727-CONV-*` 条目进入正式提炼。
## Phase 2 Priority Triage

Phase 2 已完成脱敏索引优先级分拣，新增：

- `review/priority-worklist.jsonl`: 全量 262 条优先级工作单。
- `review/top-extraction-candidates.md`: P1/P2 候选摘要。
- `review/extraction-batch-plan.md`: 推荐分批提炼计划。

这些文件仍然不含原始对话正文。正式提炼前需要按候选 ID 只读最小原文范围，并输出脱敏 candidate card。

## Phase 3 Batch A Extraction Pack

Phase 3 已完成 Batch A 前 10 条的脱敏提炼候选包，新增：

- `review/extraction-packs/batch-a-desensitized-extraction-pack.md`
- `review/extraction-packs/batch-a-desensitized-extraction-pack.json`

该候选包仍处于 `review`，不属于正式 `02_SOP`、`05_CASES`、`06_RESEARCH` 或 `10_GOVERNANCE` 资产。后续只有在用户确认具体候选后，才按目标分类创建正式知识资产。
