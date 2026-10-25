---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF"
knowledge_id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-09-SIGNALS-METRICS-AND-EVIDENCE-E069EC5F4CBF"
title: "生命周期信号、指标与证据"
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

# 生命周期信号、指标与证据

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-lifecycle-and-industrial-evolution-system`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-20; internal use only.

## Core knowledge

# 生命周期信号、指标与证据

元数据：{id: ECO-LIFE-EVIDENCE-001 | knowledge_type: metric-method | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、八维证据

| 维度 | 候选信号 | 不能单独证明 |
|---|---|---|
| 需求 | 搜索、咨询、场景、试用、支付、复购 | 搜索热度不能证明经营价值 |
| 竞争 | 进入退出、价格带、集中、差异化 | 竞品多不必然代表增长 |
| 技术 | 性能、成本、可靠性、标准、迭代 | 专利或发布会不等于采用 |
| 规则 | 法规、资质、标准、平台政策 | 征求意见不等于已生效 |
| 经济 | 毛利、贡献、现金周期、资本占用 | GMV 不等于利润 |
| 供给 | 产能、库存、交期、良率、依赖 | 扩产不等于终端需求 |
| 渠道 | 触达、转化、费用、退款、履约 | 曝光不等于渠道成立 |
| 客户 | 采用、留存、投诉、迁移、流失 | 单次购买不等于关系成熟 |

## 二、阶段判定原则

- 至少包含一个结果信号和一个机制信号。
- 记录相反证据，不只收集支持结论的材料。
- 明确时间窗、地区、人群、平台和对象边界。
- 领先、同步和滞后指标分开。
- 目标、模拟、预测、观测和核验实际使用独立字段。
- 没有证据时返回 E0，不用常识补全。

## 三、阶段置信度

```text
low：E0-E1，只有假设或单一弱信号
medium：至少 E2，多个信号方向一致但仍有冲突
high：E3-E4，口径明确、跨周期或多来源验证
```

置信度不是阶段。即使判断为成长阶段，证据不足时仍应标记低置信度。

## 四、阶段变化事件

```yaml
lifecycle_stage_changed:
  event_id: ""
  object_id: ""
  from_stage: ""
  to_stage: ""
  effective_at: ""
  trigger_signals: []
  evidence_refs: []
  evidence_level: ""
  confidence: ""
  decision_ref: ""
  owner: ""
```

## 五、无真实产品时

可以填写：

- 对象结构；
- 可能阶段与判断问题；
- 需要采集的证据；
- 教学假设、最小实验和停止条件。

不得填写：

- 真实市场阶段；
- 真实销量、增长、份额、利润或淘汰时间；
- 已发生的替代、融合或再生结论；
- PAISHU 已验证的经营结果。

## Evidence and source mapping

- Legacy KB: `kb/09-signals-metrics-and-evidence.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md`
