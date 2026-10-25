---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC"
knowledge_id: "KB-93-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-PROMPT-OPTIMIZATION-METHODOLOGY-REVIEW-895DAB1E14BC"
title: "Prompt Optimization Methodology Review"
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
tags: ["Prompt优化", "Prompt压缩", "神经编译器", "外部能力复现", "Skill边界", "JD-93", "confidential", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "confidential_local_prompt_diagnosis_compression_and_governed_upgrade_method_only"
---

# Prompt Optimization Methodology Review

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/prompt-optimization-methodology-review`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# Prompt Optimization Methodology Review

## 1. 可复用机制

- 需求澄清：先问目标、用户、输入、输出和边界。
- Prompt 诊断：检查角色、任务、上下文、流程、工具、输出契约、验证。
- Prompt 压缩：保留约束和验收，删除重复叙述。
- Prompt 升级：从旧版本抽取稳定机制，标出已过期事实。
- 外部能力复现：只能吸收结构，不复制 provider 私有能力或声称等价。

## 2. 治理边界

- Prompt 不是 Skill。
- Prompt 不是 Custom Agent。
- Prompt 不是当前平台能力事实。
- Prompt 优化不能暗含安装、登录、发布、删除或同步。

## 3. QA

每个优化后的 prompt 至少检查：

- 是否有明确输入。
- 是否有禁止动作。
- 是否有失败分支。
- 是否有输出格式。
- 是否需要事实核验。
- 是否涉及高风险领域。

## Evidence and source mapping

- Legacy KB: `kb/prompt-optimization-methodology-review.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
