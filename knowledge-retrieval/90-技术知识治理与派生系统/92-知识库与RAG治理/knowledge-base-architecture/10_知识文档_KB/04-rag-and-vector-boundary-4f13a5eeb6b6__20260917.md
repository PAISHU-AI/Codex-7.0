---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-04-RAG-AND-VECTOR-BOUNDARY-4F13A5EEB6B6"
knowledge_id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-04-RAG-AND-VECTOR-BOUNDARY-4F13A5EEB6B6"
title: "RAG 与向量边界"
version: "1.0"
status: "deprecated"
freshness_status: "deprecated"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: null
last_reviewed: "2026-09-23"
review_due_at: "2026-09-17"
effective_until: null
tags: ["知识库架构", "knowledge-retrieval", "RAG", "元数据治理", "AI读取协议", "向量投影边界", "JD-92", "internal", "已弃用"]
supersedes: null
superseded_by: null
---

# RAG 与向量边界

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# RAG 与向量边界

## Read When

当你需要判断一个知识资产是否应该进入 RAG 材料、向量投影、全局检索、`.skill` 编译或仅保留为源资产时读取。

## Owner

Knowledge Base Architect + Rule Governor + Runtime Agent Expert.

## Update Trigger

`paishu-global-v2` 同步规则、vector-publish manifest、检索服务状态、知识 skill 链或源资产状态规则变化时更新。

## Validation

不得从 `knowledge-retrieval/` 存在推断“后台知识库已部署”；需要分别验证源资产、服务健康、投影状态和检索回源。

## 分权模型

PAISHU 知识系统有三层：

| 层 | 权威 | 作用 | 不能做什么 |
|---|---|---|---|
| 源资产 | `knowledge-retrieval/` | 保存 source、kb、metadata、governance、review state。 | 不能证明向量服务已运行。 |
| 检索投影 | `paishu-global-v2` | 语义/关键词检索，可重建。 | 不能反向覆盖源文件。 |
| 知识 skill | `.skill` / Portable skill | 让知识可安装、可分发、可直接调用。 | 不能默认替代源资产或自动安装。 |

元数据：{id: GOV-KB-ARCH-004 | owner: PAISHU | status: active | source: SRC-GOV-KB-ARCH-001 | tier: internal}

## 什么时候只保留源资产

以下情况只保留在 `knowledge-retrieval/`：

- 资产仍是 `draft` 或 `review`。
- 内容是治理规则、方法论或边界说明，但还没有明确检索发布需求。
- 来源、权限、脱敏、复审状态未完全确认。
- 用户只是要“沉淀/整理/落盘”，没有要求全局检索、向量同步或发布。

## 什么时候进入 RAG 材料

适合进入 RAG 友好层的内容：

- FAQ 和问答卡。
- SOP 步骤。
- 原子化概念定义。
- 决策矩阵。
- 可独立引用的规则条款。
- 带同义问法的检索卡片。

RAG 材料仍然应该指回源资产，不应变成孤立片段。

## 什么时候触发向量投影

只有在以下场景触发：

- 用户明确要求全局可检索、向量同步、RAG 发布或入库。
- 当前交付验收要求能通过 `paishu-kb search` 找到并回源。
- 资产状态、权限和来源已经允许派生检索投影。

触发后需要验证：

```text
paishu-kb health
paishu-kb search "<task-specific query>" --top-k 5
python3 scripts/audit_knowledge_governance.py
```

并读取返回的 source URI，不能只相信检索片段。

## 什么时候编译为 `.skill`

只有在明确需要以下能力时才编译：

- 可安装。
- 可分发给同事。
- 可迁移到另一台机器。
- 需要 Codex 直接按 Skill 触发执行。
- 知识结构已经稳定，且不是临时草稿。

否则保持本地知识资产即可。

## 当前资产边界

`knowledge-base-architecture/` 当前是 `active / internal` 治理资产：

- 可用于判断 PAISHU 本地知识库结构。
- 可用于回答“扁平还是分层”“怎么读知识库”“怎么入向量库”。
- 已作为稳定 ID 83 同步到 `paishu-global-v2`，进入默认检索。
- 未编译 `.skill`。
- 不修改 Portable、Live 或 Current。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/04-rag-and-vector-boundary.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
