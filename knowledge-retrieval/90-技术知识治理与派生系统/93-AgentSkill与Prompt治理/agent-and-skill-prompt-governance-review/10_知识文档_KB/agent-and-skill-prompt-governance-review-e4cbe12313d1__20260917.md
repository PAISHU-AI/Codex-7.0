---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1"
knowledge_id: "KB-93-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-AGENT-AND-SKILL-PROMPT-GOVERNANCE-REVIEW-E4CBE12313D1"
title: "Agent And Skill Prompt Governance Review"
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
tags: ["Agent", "Skill", "Prompt治理", "SkillsMatrix", "写作Skill", "JD-93", "confidential", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "confidential_local_conceptual_agent_skill_prompt_layer_separation_and_intake_governance_only"
---

# Agent And Skill Prompt Governance Review

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/agent-and-skill-prompt-governance-review`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# Agent And Skill Prompt Governance Review

## 1. 核心判断

Agent prompt、Skill prompt、Skills Matrix 和 Custom Agent 配置不是同一层。旧对话中将它们混合时，必须先拆清楚权威与执行边界。

## 2. 可吸收机制

- Prompt 压缩：保留能力、边界、输出契约和验证项，删除重复叙述。
- 多 Agent 团队：适合沉淀为角色/任务/交接 schema，不直接创建 20 个 Agent。
- 知识库转 Skill：先有结构化知识资产，再判断是否需要 `.skill`。
- Personalized Agent：先明确平台、工具、权限和禁止动作。
- Skills Matrix 融合：只能作为设计素材，不能覆盖当前 runtime 路由。

## 3. 风险门禁

- 不把 prompt 当 Custom Agent TOML。
- 不把 Skill 当 runtime authority。
- 不把旧矩阵当当前已安装事实。
- 不默认创建、安装、同步或发布。
- 不把缺资料的 prompt 直接交付为最终系统提示词。

## 4. 复用方式

先提炼为 SOP、schema 或 governance review。只有重复需求清晰、验证路径明确、无权威冲突时，才进入 Skill 或 Agent 候选流程。

## Evidence and source mapping

- Legacy KB: `kb/agent-and-skill-prompt-governance-review.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
