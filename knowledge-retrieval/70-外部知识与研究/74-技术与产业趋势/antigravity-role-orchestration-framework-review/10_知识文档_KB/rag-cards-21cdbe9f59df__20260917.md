---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-RAG-CARDS-21CDBE9F59DF"
knowledge_id: "KB-74-ANTIGRAVITY-ROLE-ORCHESTRATION-FRAMEWORK-REVIEW-RAG-CARDS-21CDBE9F59DF"
title: "RAG Cards"
version: "1.0"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: "2026-07-27"
review_due_at: "2026-09-17"
effective_until: null
tags: ["角色编排", "workflow", "multi-skill", "external-framework", "待核验", "JD-74", "confidential", "待复核"]
supersedes: null
superseded_by: null
---

# RAG Cards

## Applicable scope

- Proposed mapping: `70-外部知识与研究/74-技术与产业趋势/antigravity-role-orchestration-framework-review`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# RAG Cards

## Card 1: 角色编排框架的核心字段是什么？

核心字段是 Role、Task、Constraint、Tool/Skill 和 Output。Role 定职责边界，Task 定输入与完成标准，Constraint 定安全和事实边界，Tool/Skill 定可调用能力，Output 定交付与未验证项。

## Card 2: 这个研究卡能当成当前外部产品事实吗？

不能。来源上下文不完整，外部产品能力、API、角色模型和集成方式全部需要重新核验。本卡只保留抽象研究价值。

## Card 3: 多 Skill 调用的主要风险是什么？

主要风险是触发过宽、职责重叠、权威不清、provider adapter 占领通用意图，以及 Skill 越权修改 Runtime。

## Evidence and source mapping

- Legacy KB: `kb/rag-cards.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is a non-current review candidate. Mapping, freshness, and owner acceptance remain pending.

## Usage boundary

- Do not treat this candidate as current in the registered corpus or publish it to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.
