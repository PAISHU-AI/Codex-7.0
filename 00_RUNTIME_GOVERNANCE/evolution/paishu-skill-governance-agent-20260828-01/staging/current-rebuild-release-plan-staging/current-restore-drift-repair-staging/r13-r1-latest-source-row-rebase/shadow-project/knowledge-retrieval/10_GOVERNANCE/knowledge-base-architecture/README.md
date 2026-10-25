# 知识库架构专题资产

Read When: 当你需要判断知识库资料怎么分类、目录该扁平还是分层、AI 应该如何读取、元数据怎么维护、源文件与向量库如何分权时读取。

Owner: Project assistant + Knowledge Base Architect.

Update Trigger: `knowledge-retrieval/` 分类规则、AI 读取协议、元数据字段、向量投影边界、知识资产状态或治理脚本变化时更新。

Validation: 使用前对照 `knowledge-retrieval/README.md`、`docs/knowledge/local-knowledge-base-workflow.md`、`docs/knowledge/knowledge-skill-closed-loop-run-card.md` 和 `knowledge-base-architect` 当前规则；本资产已作为 ID 83 同步到 `paishu-global-v2` 默认检索，但不触发 Skill 编译、Portable/Live 修改或 Current 重建。

## 资产说明

本资产沉淀 PAISHU 本地知识库的架构原则。它回答五类高频问题：

- 资料应该放到哪个一级分类。
- 知识资产应该扁平化读取，还是按分类和层级读取。
- AI 检索时应该先读索引、元数据、正文，还是源文件。
- 一个知识资产什么时候需要元数据、治理说明和复审状态。
- `knowledge-retrieval/` 与 `paishu-global-v2` 向量投影之间的权威边界是什么。

## 文件结构

- `source/source-reference.md`：本资产依据的本地权威来源说明。
- `kb/01-architecture-principles.md`：知识库分类、分层、命名和资产边界原则。
- `kb/02-ai-reading-protocol.md`：AI 读取知识库时的优先级和回源规则。
- `kb/03-metadata-and-governance.md`：元数据、状态、复审、权限和质量门禁。
- `kb/04-rag-and-vector-boundary.md`：源资产、RAG 材料和向量投影边界。
- `kb/rag-cards.md`：检索友好的问答卡片。
- `metadata.yml`：治理元数据。
- `governance.md`：维护、使用边界和待办项。

## 核心结论

PAISHU 知识库采用“分类存储 + 扁平召回 + 精准回源”的混合架构：

```text
keyword / vector / metadata recall
-> category and asset README
-> metadata.yml and governance.md
-> relevant kb/*.md
-> source/* only when facts, provenance, or conflict resolution require it
```

目录不应全扁平，也不应过度多层。正式知识资产优先保持：

```text
knowledge-retrieval/<category>/<asset>/
  README.md
  source/
  kb/
  metadata.yml
  governance.md
```

## 当前状态

`active / internal`。这是本地治理知识资产，已同步为 `paishu-global-v2` ID 83 默认检索文档；它不是 runtime 修改，不是可安装 `.skill` 包。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
