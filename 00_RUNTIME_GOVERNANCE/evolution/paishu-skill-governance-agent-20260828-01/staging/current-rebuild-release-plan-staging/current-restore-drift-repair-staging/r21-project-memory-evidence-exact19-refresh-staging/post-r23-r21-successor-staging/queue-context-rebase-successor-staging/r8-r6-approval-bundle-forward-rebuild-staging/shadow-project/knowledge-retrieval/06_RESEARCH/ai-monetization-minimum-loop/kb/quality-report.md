# 质量报告

## Read When

审计本资产是否已完成源文件保留、结构化提炼、元数据、治理、RAG 卡片、向量同步和后续复审闭环时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

新增源文件、补充真实案例、执行向量同步、修复审计问题或改变资产状态时。

## Validation

运行 `python3 scripts/audit_knowledge_governance.py`、`python3 scripts/validate_knowledge_skill_closed_loop.py`；若发布到向量库，追加 `paishu-kb health`、ingest 和 smoke search。

## Source Coverage

| Source | Status | Evidence |
|---|---|---|
| 原始 ZIP | preserved | `source/original-qixin-dongnian.zip` |
| 原始 PDF | comparison preserved | `source/original-qixin-dongnian-ai-monetization.pdf`，用于比对校验。 |
| ZIP `.md` 分享稿 | extracted | `source/sharing-script-from-zip.md` |
| PDF 页面文本 | extracted | `source/pdf-extracted-pages.md` |
| 视觉附件 | preserved / text-consistent | `source/attachments/`, 23 webp files；用户确认图片与文字内容应一致。 |
| 源哈希 | recorded | `source/source-hashes.sha256`, `source/source-manifest.yml` |

## Quality Gates

| Gate | Result | Note |
|---|---|---|
| 分类层级清晰 | pass | 资产使用 `06_RESEARCH/<asset>/source + kb` 标准结构。 |
| 元数据齐全 | pass | `metadata.yml` 已包含 owner、status、access、source、vector 状态。 |
| 治理说明 | pass | `governance.md` 已写明来源边界、复审、公开使用和向量边界。 |
| RAG 友好 | pass | `kb/rag-cards.md` 提供 12 张自包含问答卡和同义问法。 |
| SOP 可执行 | pass | `kb/02-seven-day-test-sop.md` 提供 7 天执行步骤和复盘字段。 |
| 工具模板 | pass | `kb/03-tools-resource-card-service-sheet.md` 提供资源卡和服务单模板。 |
| 来源角色边界 | pass | ZIP `.md` 分享稿和配图为主源；PDF 作为比对源；图片逐图 OCR 不是本次必要缺口。 |
| 不确定内容标记 | pass | 商业结果、真实反馈、当前经营状态均标为待补充或待审核。 |
| 脱敏 | pass | 未写入账号、私聊、客户身份或群成员资料；示例保留为通用场景。 |
| 向量同步 | pass | 已派生到 `paishu-global-v2`：`ingested=24`、`skipped=62`、`failed=0`；post-audit 对本发布根为 `missing_documents=0`、`changed_documents=0`，3 条 smoke search 均可回源。 |

## Open Items

- 【待补充】真实客户对话记录和原话样本。
- 【待补充】资源卡和一页服务单的真实行业样例。
- 【待补充】7 天测试后的成交、拒绝、修改建议和复盘记录。
- 【待审核】对外公开时的收益表达、社群承诺和案例真实性。
- 【按需】若未来要做视觉级检索、逐图引用或图文差异审计，再补 webp 附图 OCR / 人工校对；本次按用户确认视为图文一致。

## Recommended Smoke Searches

向量同步后，至少测试：

1. `AI变现最小商业闭环六步是什么`
2. `资源对接卡怎么写`
3. `7天AI变现测试怎么安排`

每条结果必须能回源到本资产的 publish 文档或 `kb/` 源文件。

## Vector Sync Residual

- `KG-VECTOR-ENABLED-EXTRA` 仍有 23 个已启用 database-only extra 文档。
- 该项不属于本资产源发布根缺失或变更；本次授权未包含 `enable_document`、`disable_document`、`delete_document`、`create_collection` 或 `delete_collection`。
- 若要把全库审计变为完全 `ok=true`，需要另行评审这些 extra 文档的保留、禁用或迁移策略。

<!-- PAISHU_META updated_at=2026-08-02T19:27+08:00 last_verified_at=2026-08-02T19:27+08:00 authority_scope=project source_hash=sha256:93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28 freshness_status=current supersedes=none -->
