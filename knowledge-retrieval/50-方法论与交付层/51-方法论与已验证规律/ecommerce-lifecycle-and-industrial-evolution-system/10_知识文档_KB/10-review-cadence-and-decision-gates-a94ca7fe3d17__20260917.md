---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17"
knowledge_id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-10-REVIEW-CADENCE-AND-DECISION-GATES-A94CA7FE3D17"
title: "生命周期复核节奏与决策门"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-register.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-20"
last_reviewed: "2026-09-20"
review_due_at: "2026-12-20"
effective_until: null
tags: ["生命周期", "品类演化", "产业链", "产品迭代", "SKU淘汰", "产业融合", "产品组合", "JD-51", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# 生命周期复核节奏与决策门

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-lifecycle-and-industrial-evolution-system`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-20; internal use only.

## Core knowledge

# 生命周期复核节奏与决策门

元数据：{id: ECO-LIFE-GATE-001 | knowledge_type: sop | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、十一道决策门

| 门 | 问题 | 不通过时 |
|---|---|---|
| G0 证据门 | 是否有足够证据进入判断 | 保持未知，建立采集计划 |
| G1 需求门 | 任务、场景和支付行为是否存在 | 停止产品化或回到研究 |
| G2 品类/产业门 | 边界、阶段和进入理由是否成立 | 缩小范围或放弃进入 |
| G3 产品门 | 产品与任务、事实和体验是否匹配 | 迭代、转向或停止 |
| G4 价值链门 | 供给、瓶颈和责任是否可交付 | 补能力或限制规模 |
| G5 渠道门 | 平台角色、闭环和规则是否匹配 | 更换角色或退出平台 |
| G6 经济门 | 单位经济、现金和库存是否成立 | 调价、降本、收缩或停止 |
| G7 规模门 | 组织能否稳定复制 | 暂停放大，先补能力 |
| G8 组合门 | 应放大、防守、收割还是迁移 | 重分配资源 |
| G9 退出门 | 是否应替代、淘汰或退市 | 启动接替与善后 |
| G10 融合门 | 是否存在可验证的融合、重组或再生 | 建立最小融合实验 |

## 二、复核节奏

- 周度：SKU、库存、转化、履约、售后和实验异常。
- 月度：产品线、渠道角色、贡献毛利、客户迁移和资源分配。
- 季度：品类、产业链、产品代际、组合与组织能力。
- 触发式：重大政策、技术、供应、质量、平台规则、竞争或客户行为变化。

## 三、复核流程

1. 冻结对象、范围、时间和来源。
2. 读取上次阶段、决策和未决问题。
3. 收集八维信号及相反证据。
4. 判断阶段是否变化，登记置信度。
5. 判断是否出现迭代、替代、淘汰、融合或重组事件。
6. 通过 G0-G10 决策门。
7. 更新组合桶、资源和 owner。
8. 写明最小动作、护栏、停止条件和下次复核。
9. 将新知识回流 FAQ、SOP、案例、指标和产品卡。

## 四、决策记录

```yaml
gate_decision:
  decision_id: ""
  gate_id: G0-G10
  object_refs: []
  question: ""
  observed_signals: []
  conflicting_signals: []
  evidence_refs: []
  evidence_level: E0 | E1 | E2 | E3 | E4
  uncertainty: []
  downside_risk: []
  reversibility: ""
  decision: proceed | experiment | hold | pivot | harvest | stop | reconfigure
  next_action: ""
  stop_condition: ""
  next_review_at: ""
  owner: ""
```

## 五、教学推演模板

```yaml
case_type: teaching_simulation
real_industry_evidence: false
real_product: false
real_store: false
real_performance_data: false
outcome_status: not_observed
evidence_level: E1
performance_claim_allowed: false
```

教学推演只验证模型和决策过程，不证明阶段、市场规模、替代速度或经营结果。

## Evidence and source mapping

- Legacy KB: `kb/10-review-cadence-and-decision-gates.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md`
