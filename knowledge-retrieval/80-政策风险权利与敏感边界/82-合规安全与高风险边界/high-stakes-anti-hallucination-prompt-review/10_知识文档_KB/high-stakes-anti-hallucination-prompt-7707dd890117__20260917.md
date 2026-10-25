---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117"
knowledge_id: "KB-82-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-REVIEW-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-7707DD890117"
title: "High Stakes Anti-Hallucination Prompt Review"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: "2026-09-23"
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["防幻觉", "高风险领域", "股票分析", "事实核验", "JD-82", "confidential", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "confidential_local_high_stakes_prompt_process_control_only"
---

# High Stakes Anti-Hallucination Prompt Review

## Applicable scope

- Proposed mapping: `80-政策风险权利与敏感边界/82-合规安全与高风险边界/high-stakes-anti-hallucination-prompt-review`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# High Stakes Anti-Hallucination Prompt Review

## 1. 必备机制

- 明确领域风险。
- 要求当前来源核验。
- 区分事实、推断、建议和不确定项。
- 禁止编造数据、价格、法律条款或医学结论。
- 提供免责声明。
- 缺来源时拒绝给确定结论。

## 2. 输出结构

```text
已核验事实：
来源：
未核验信息：
风险：
可选行动：
不能断言：
需要专业人士复核：
```

## 3. 触发拒答

- 用户要求确定投资收益。
- 缺少实时数据却要求价格判断。
- 法律/医疗结论缺专业资料。
- 请求规避监管、操纵市场或隐瞒风险。

## 4. 使用方式

本资产用于给高风险 prompt 加安全层，不用于输出实际投资、法律、医疗或安全建议。

## Evidence and source mapping

- Legacy KB: `kb/high-stakes-anti-hallucination-prompt.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
