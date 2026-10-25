---
title: "Prompt 优化方法治理审查资产"
source_asset: "10_GOVERNANCE/prompt-optimization-methodology-review"
source_id: "GOV-PROMPT-OPTIMIZATION-METHODOLOGY-001"
source_status: "review"
source_owner: "PAISHU Prompt / Rule Governor + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-28"
access_tier: "confidential"
language: "zh-CN"
---

# Prompt 优化方法治理审查资产

来源资产：`knowledge-retrieval/10_GOVERNANCE/prompt-optimization-methodology-review`

## prompt-optimization-methodology-review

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
