---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42"
knowledge_id: "KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42"
title: "逐段证据索引"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03", "SRC-20260917-001-04", "SRC-20260917-001-05", "SRC-20260917-001-06", "SRC-20260917-001-07", "SRC-20260917-001-08", "SRC-20260917-001-09", "SRC-20260924-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/paragraph-evidence/paragraphs.jsonl"
source_date: null
effective_from: null
generated_at: "2026-09-24"
updated_at: "2026-09-24"
last_verified_at: null
last_reviewed: "2026-07-22"
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-51", "internal", "待复核"]
supersedes: "10_知识文档_KB/06-paragraph-evidence-index-ff501d657f42__20260917.md"
superseded_by: null
---

# 逐段证据索引

## Applicable scope

《PAISHU 商学方法论》的内部段落定位和证据调试索引。此索引是待复核的来源导航，不把旧版内部“active”说法转化为正式知识状态。

## Core knowledge

### 段落证据范围

SOURCE 中的 `paragraph-evidence/paragraphs.jsonl` 有 940 行；按来源 family 分列的 `global.jsonl`、`philosophy.jsonl`、`strategy.jsonl`、`supplement.jsonl` 分别为 153、301、183、303 行，合计 940。该数量是 2026-09-24 对已登记文件的结构性行数检查，不等于 940 条判断已获事实或公开使用核验。来源：`SRC-20260917-001-02`、`SRC-20260917-001-04`、`SRC-20260917-001-05`、`SRC-20260917-001-07`、`SRC-20260917-001-08`。

### 查询与复核动作

按知识 ID 在四索引定位当前 MD，再通过段落 JSONL 和来源清单查回对应片段。公开引用、企业案例、数字或可识别人物记录必须另查原始证据和权利边界；脱敏摘要不是原件的替代品。示例：若段落支持的是“经营诊断的一个问题”，不能直接写成某企业已发生的经营结果。来源：`SRC-20260917-001-03`、`SRC-20260917-001-09`、`SRC-20260924-001-01`。

### 投影与状态边界

旧记录中的 `paishu-global-v2` 仅是历史投影，不是当前刷新目标。现行项目文本投影名称由注册知识根及其当前说明确定；源索引的正式状态仍是 `review / pending_review`，所以本知识不应进入活动检索。任何后续投影都需要先完成负责人适用性审查和单独的精确发布门禁。来源：`SRC-20260924-001-01`。

## Evidence and source mapping

- 历史段落文件与清单为 `SRC-20260917-001-01` 至 `SRC-20260917-001-09`；其中 `paragraphs.jsonl` 是主检索定位文件。
- 当前知识根说明快照 `SRC-20260924-001-01` 支撑源权威、活动投影与 review 状态的使用边界。
- 旧版所记 940 与 SOURCE 文件行数一致；原始全文未在本次修订中补入，来源/隐私风险仍需审查。

## Conflicts, uncertainty, and missing information

旧版“状态：active”指历史内部使用描述，与正式 frontmatter 的 `review` 不一致；旧 v2 刷新触发器也已不适用。此版纠正口径，但不推断旧段落的真实性或当前有效性。

## Usage boundary

不得以本索引替代原始报告、企业案例证据或公开使用许可；不授权 v4 向量写入、数据库更新或运行时修改。

## Review record

2026-09-24：核对 SOURCE JSONL 行数并修订旧状态/投影措辞；PAISHU 尚未完成来源及适用性复核，`last_verified_at` 维持 null。

<!-- PAISHU_META updated_at=2026-09-24T03:49:10+08:00 last_verified_at=null authority_scope=project source_hash=sha256:886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7 freshness_status=pending_review supersedes=10_知识文档_KB/06-paragraph-evidence-index-ff501d657f42__20260917.md superseded_by=none -->
