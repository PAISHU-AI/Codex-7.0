# 起心动念 AI 变现最小闭环知识资产

## Read When

设计 AI 变现入门分享、个人副业起步、AI+实体/服务/资源连接路径、资源对接卡、一页服务单、客户对话、7 天市场测试或社群共创转化闭环时。

## Owner

Knowledge Base Architect + PAISHU Knowledge Steward.

## Update Trigger

用户补充第二期分享稿、真实客户对话、成交/拒绝反馈、社群运营数据、服务单样例、资源卡样例，或需要将本资产同步到 `paishu-global-v2` / 编译为 `.skill` 时。

## Validation

检查 `source/` 原件、`source/source-manifest.yml`、`metadata.yml`、`governance.md` 与 `kb/` 条目可追溯；运行 `python3 scripts/audit_knowledge_governance.py` 和 `python3 scripts/validate_knowledge_skill_closed_loop.py`；若执行向量投影，还需 `paishu-kb health`、publish root rebuild、ingest 和 3 条回源 smoke search。

## State

- 状态：`active`，内部方法论资产。
- 资产类型：方法论 Wiki + SOP 工具包 + RAG 问答卡。
- 来源覆盖：用户提供的 ZIP 内 `.md` 分享稿和 23 张配图为主源；35 页 PDF 演示稿用于内容比对校验。用户确认图片与文字内容应一致，本次不把逐图 OCR 列为缺口。
- 默认用途：AI 变现闭门分享、社群成员入门训练、个人资源盘点、服务设计、内容表达、成交对话和 7 天测试。
- 向量投影：已于 2026-08-02 派生到 `paishu-global-v2`；3 条回源 smoke search 均命中本资产发布文档。库内仍有 23 个已启用的 database-only extra 文档，需另行授权评审，未纳入本次派生变更。

## Scope

本资产把《起心动念 · AI 变现分享》整理为 PAISHU 可复用的最小商业闭环：

- 用 A/B/C 三类起点判断个人变现切口。
- 用五条路径选择最接近优势、客户和现金流的 AI 变现方向。
- 用六步流水线从资源盘点推进到复盘沉淀。
- 用资源对接卡、一页服务单、三段表达和五问客户对话降低连接和成交成本。
- 用 7 天测试拿到真实市场反馈，而不是停留在学习收藏。
- 用学习线、实战线、复盘线维持长期节奏。

## Structure

- `source/original-qixin-dongnian.zip`：用户提供的原始 ZIP。
- `source/original-qixin-dongnian-ai-monetization.pdf`：用户提供的原始 PDF。
- `source/sharing-script-from-zip.md`：从 ZIP 中规范化提取的分享稿。
- `source/pdf-extracted-pages.md`：35 页 PDF 文本抽取。
- `source/attachments/`：ZIP 中 23 张 webp 附图。
- `source/source-manifest.yml`：来源清单、哈希与边界。
- `kb/00-methodology-map.md`：总图、目标受众和闭环结构。
- `kb/01-core-concepts.md`：核心概念卡。
- `kb/02-seven-day-test-sop.md`：7 天最小测试 SOP。
- `kb/03-tools-resource-card-service-sheet.md`：资源卡与一页服务单模板。
- `kb/04-content-sales-dialogue.md`：公开表达与客户对话方法。
- `kb/terminology.md`：术语表。
- `kb/rag-cards.md`：检索友好问答卡。
- `kb/quality-report.md`：质检、缺口和下一步。

## Related Assets

- `knowledge-retrieval/06_RESEARCH/paishu-business-methodology/`
- `knowledge-retrieval/09_RAG_MATERIALS/ai-self-media/`
- `knowledge-retrieval/09_RAG_MATERIALS/ai-content-engineering-course/`
- `knowledge-retrieval/02_SOP/aigc-training-ops-message-template-sop/`

## Skill Boundary

当前不修改 Portable / Live skills。`knowledge-base-architect` 负责源资产、结构、元数据和治理；`paishu-vector-knowledge-service` 仅在授权后负责 `paishu-global-v2` 派生投影；不需要把本资产默认编译成 `.skill`。

<!-- PAISHU_META updated_at=2026-08-02T19:27+08:00 last_verified_at=2026-08-02T19:27+08:00 authority_scope=project source_hash=sha256:93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28 freshness_status=current supersedes=none -->
