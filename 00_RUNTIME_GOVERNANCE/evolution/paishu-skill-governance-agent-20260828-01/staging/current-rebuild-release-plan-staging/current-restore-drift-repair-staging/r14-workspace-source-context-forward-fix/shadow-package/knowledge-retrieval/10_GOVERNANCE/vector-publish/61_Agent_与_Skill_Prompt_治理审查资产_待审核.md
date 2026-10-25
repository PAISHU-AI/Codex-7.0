---
title: "Agent 与 Skill Prompt 治理审查资产"
source_asset: "10_GOVERNANCE/agent-and-skill-prompt-governance-review"
source_id: "GOV-AGENT-SKILL-PROMPT-001"
source_status: "review"
source_owner: "PAISHU Rule Governor + Agent/Prompt Owner + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-28"
access_tier: "confidential"
language: "zh-CN"
---

# Agent 与 Skill Prompt 治理审查资产

来源资产：`knowledge-retrieval/10_GOVERNANCE/agent-and-skill-prompt-governance-review`

## agent-and-skill-prompt-governance-review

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
