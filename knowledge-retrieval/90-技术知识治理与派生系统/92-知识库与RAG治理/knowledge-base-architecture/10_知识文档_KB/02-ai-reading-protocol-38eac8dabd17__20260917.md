---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17"
knowledge_id: "KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17"
title: "AI 读取协议"
version: "1.0"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: "2026-07-29"
review_due_at: "2026-09-17"
effective_until: null
tags: ["知识库架构", "knowledge-retrieval", "RAG", "元数据治理", "AI读取协议", "向量投影边界", "JD-92", "internal", "待复核"]
supersedes: null
superseded_by: null
---

# AI 读取协议

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# AI 读取协议

## Read When

当 AI 需要从 `knowledge-retrieval/` 查找、判断、引用或复用知识时读取。

## Owner

Project assistant + Knowledge Base Architect.

## Update Trigger

检索入口、RAG 卡格式、AI 读取顺序、source 回溯规则、内容生产知识门禁或向量检索策略变化时更新。

## Validation

读取流程必须能回到具体文件路径；不能只依据记忆摘要、向量片段或搜索结果做最终事实判断。

## 核心结论

AI 读取 PAISHU 知识库时，默认使用“扁平召回 + 分层确认 + 精准回源”。

元数据：{id: GOV-KB-ARCH-002 | owner: PAISHU | status: active | source: SRC-GOV-KB-ARCH-001 | tier: internal}

## 标准读取顺序

```text
1. 明确任务主题、受众、交付物和风险等级
2. 用 rg / metadata / RAG 卡 / 向量检索做扁平候选召回
3. 读取根目录或分类 README，确认分类边界
4. 读取候选资产 README，确认该资产是否适用
5. 读取 metadata.yml，确认状态、权限、来源和标签
6. 读取 governance.md，确认可用边界和复审要求
7. 读取相关 kb/*.md，提取可复用知识
8. 涉及事实、冲突、版权、权限或高风险结论时读取 source/*
9. 交付时标明缺口、待审核项或未验证事实
```

## 什么时候先读索引

这些场景先读索引：

- 用户问“有没有这个知识点”。
- 用户不确定资料在哪里。
- 任务主题跨多个一级分类。
- 需要判断某个知识是否已成资产。

优先入口：

- `knowledge-retrieval/README.md`
- 对应一级分类的 `README.md`
- 资产级 `README.md`
- `kb/rag-cards.md`

## 什么时候读 metadata

这些场景必须读 `metadata.yml`：

- 要判断资产是否 active、review 或 draft。
- 要判断能否用于对外内容、客户交付、合规、高风险输出。
- 要判断是否已同步向量、是否可编译 `.skill`。
- 要判断 owner、access_tier、source_ref 和 confidence。

## 什么时候读 governance

这些场景必须读 `governance.md`：

- 资产会影响流程、策略、规则、权限或长期维护。
- 内容要被用作知识门禁、创作依据或系统治理依据。
- 用户要求“以后都按这个来”。
- 需要确认不能做什么。

## 什么时候读 source

这些场景必须回到 `source/`：

- 引用具体事实、数字、日期、作者、规则或法律/平台要求。
- 多个资产说法冲突。
- 需要判断来源可靠性。
- 需要做高风险内容、公开内容或客户交付。
- 向量检索返回了片段，但需要最终依据。

## 输出要求

AI 最终输出不应说“知识库里有”就结束。高质量回答应说明：

- 命中的资产路径。
- 当前资产状态。
- 是否是源文件、结构化正文、RAG 卡或向量投影。
- 是否需要人工复核、补材料或授权同步。

<!-- PAISHU_META updated_at=2026-07-29T18:50+08:00 last_verified_at=2026-07-29T18:50+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/02-ai-reading-protocol.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
