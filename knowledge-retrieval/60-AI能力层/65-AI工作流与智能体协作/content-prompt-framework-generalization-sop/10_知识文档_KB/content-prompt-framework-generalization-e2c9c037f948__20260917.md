---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-SOP-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-E2C9C037F948"
knowledge_id: "KB-65-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-SOP-CONTENT-PROMPT-FRAMEWORK-GENERALIZATION-E2C9C037F948"
title: "Content Prompt Framework Generalization SOP"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["内容Prompt", "产品详情页", "长文案", "长图JSON", "写作风格", "JD-65", "confidential", "已核验"]
supersedes: null
superseded_by: null
---

# Content Prompt Framework Generalization SOP

## Applicable scope

- Proposed mapping: `60-AI能力层/65-AI工作流与智能体协作/content-prompt-framework-generalization-sop`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# Content Prompt Framework Generalization SOP

## 1. 通用化流程

1. 抽出内容目标：卖货、科普、详情页、长图、写作风格、公众号文章。
2. 去掉具体品牌、产品、活动、价格、人物和平台参数。
3. 保留结构字段：受众、场景、痛点、证据、卖点、CTA、风格、版式。
4. 区分策略层、文案层、视觉层和交付层。
5. 标记必须人工补充或事实核验的字段。

## 2. 常用模板字段

- Audience。
- Scenario。
- Offer / Product。
- Pain point。
- Proof。
- Content structure。
- Visual or layout requirement。
- Tone。
- Compliance boundary。
- Output format。

## 3. QA

- 是否还残留原品牌或客户事实。
- 是否暗含未核验效果承诺。
- 是否把外部引擎参数写成通用规则。
- 是否和现有长图/商业内容 SOP 重复。
- 是否需要转为案例而不是 SOP。

## Evidence and source mapping

- Legacy KB: `kb/content-prompt-framework-generalization.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- Current governed source knowledge accepted by PAISHU on `2026-09-23`; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this document as current governed source knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
