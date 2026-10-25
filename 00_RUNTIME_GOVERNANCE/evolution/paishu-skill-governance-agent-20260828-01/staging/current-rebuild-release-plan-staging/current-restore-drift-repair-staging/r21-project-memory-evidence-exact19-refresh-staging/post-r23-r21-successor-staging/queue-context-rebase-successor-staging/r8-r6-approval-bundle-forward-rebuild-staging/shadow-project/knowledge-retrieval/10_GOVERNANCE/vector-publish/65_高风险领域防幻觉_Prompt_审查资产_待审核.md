---
title: "高风险领域防幻觉 Prompt 审查资产"
source_asset: "10_GOVERNANCE/high-stakes-anti-hallucination-prompt-review"
source_id: "GOV-HIGH-STAKES-ANTI-HALLUCINATION-PROMPT-001"
source_status: "review"
source_owner: "PAISHU Risk / Compliance Owner + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-28"
access_tier: "confidential"
language: "zh-CN"
---

# 高风险领域防幻觉 Prompt 审查资产

来源资产：`knowledge-retrieval/10_GOVERNANCE/high-stakes-anti-hallucination-prompt-review`

## high-stakes-anti-hallucination-prompt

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
