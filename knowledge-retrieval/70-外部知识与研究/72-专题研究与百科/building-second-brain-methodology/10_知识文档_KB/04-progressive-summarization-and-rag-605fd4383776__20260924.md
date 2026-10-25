---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776"
knowledge_id: "KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776"
title: "渐进式总结与 RAG 化规则"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260921-002", "SRC-20260924-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260924-001/markdown-first-knowledge-ingestion-standard.md"
source_date: null
effective_from: null
generated_at: "2026-09-24"
updated_at: "2026-09-24"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["打造第二大脑", "Building a Second Brain", "Tiago Forte", "CODE", "PARA", "渐进式总结", "Obsidian", "个人知识管理", "知识资产", "RAG", "JD-72", "internal", "待复核"]
supersedes: "10_知识文档_KB/04-progressive-summarization-and-rag-605fd4383776__20260917.md"
superseded_by: null
---

# 渐进式总结与 RAG 化规则

## Applicable scope

PAISHU 内部把外部“渐进式总结”概念应用于可追溯 Markdown 知识资产的待复核方法。Forte Labs 的概念与 PAISHU 的四层工作流分别归属，不把后者写成作者原话或原书内容。

## Core knowledge

### 来源概念与 PAISHU 适配

Forte Labs 公开材料中的渐进式总结强调随使用机会逐层压缩和突出笔记，不要求每条笔记都处理到最高层。PAISHU 在此基础上设计四个内部工作层：L1 捕捉原件、L2 标记问题和可复用点、L3 写成自包含知识单元、L4 在具体任务中输出并回收反馈。四层是 PAISHU 的操作性综合，不是 Forte Labs 的原版层级。来源：`SRC-20260921-002`、`SRC-20260917-001-02`。

### 四层如何对应现行落盘合同

| 层 | 动作 | 合规位置与出口 |
|---|---|---|
| L1 捕捉 | 保存可登记的原件与来源定位 | 原件按批次进入 `00_知识源文件_SOURCE/`；临时收集箱不能代替已登记来源。 |
| L2 重点 | 标记概念、判断、数据、缺口及页/段定位 | 作为整理过程，尚非正式知识；与原件 ID 保持关联。 |
| L3 知识 | 写成事实、判断或行动型的自包含 Markdown | 当前正式文档仅在 `10_知识文档_KB/`，同时维护四个 Markdown 索引。 |
| L4 输出 | 在明确受众与场景中复用知识并记录反馈 | 用户交付物不是 SOURCE 或 KB 原件；向量仅是另行治理的检索投影。 |

这是 PAISHU 的内部流程映射。示例：一份课程 PDF 先保留原文件名和页码，提炼一条有来源 ID 的 FAQ；对外文章可引用经审查的 FAQ，但不能把 PDF 直接扔进正式 KB 文件夹。来源：`SRC-20260924-001-01`。

### RAG 化门禁

一张检索卡只处理一个问题，答案自包含，保留真实问法、来源 ID、适用范围、状态及缺口。只有完成来源与权限审查的当前知识才可进入活动派生投影；`review` 不因生成 embedding 而变成有效知识。不得把整本书、旧对话或未经许可的长摘录直接投影。来源：`SRC-20260917-001-01`、`SRC-20260917-001-02`、`SRC-20260924-001-01`。

## Evidence and source mapping

- `SRC-20260917-001-01`、`SRC-20260917-001-02` 是旧来源清单和整理记录；原书全文未在本资产中登记。
- `SRC-20260921-002` 是已登记的公开概念核验记录，仅支持限定的外部术语和归属。
- `SRC-20260924-001-01` 是现行 Markdown-first 标准的原文件名、逐字节快照，支持三层物理结构和四索引。

## Conflicts, uncertainty, and missing information

旧版把 `source/`、`kb/`、`metadata.yml` 写作当前新资产结构；本版改为三层结构。PAISHU 四层适配的有效性和使用场景仍待负责人核对，原书及付费内容的复制许可未被本记录授予。

## Usage boundary

仅供内部方法候选评估；不授权复制受保护文本、自动入库、向量发布或把 PAISHU 综合归因给外部作者。

## Review record

2026-09-24：依据已登记的概念核验记录和现行标准快照纠正旧布局与来源归属；`review` 与 `last_verified_at: null` 保持不变。

<!-- PAISHU_META updated_at=2026-09-24T03:49:10+08:00 last_verified_at=null authority_scope=project source_hash=sha256:ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551 freshness_status=pending_review supersedes=10_知识文档_KB/04-progressive-summarization-and-rag-605fd4383776__20260917.md superseded_by=none -->
