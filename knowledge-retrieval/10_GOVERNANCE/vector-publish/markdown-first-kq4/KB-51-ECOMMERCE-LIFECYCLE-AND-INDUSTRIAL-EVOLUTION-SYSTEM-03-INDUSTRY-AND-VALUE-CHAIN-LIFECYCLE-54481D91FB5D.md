---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D"
knowledge_id: "KB-51-ECOMMERCE-LIFECYCLE-AND-INDUSTRIAL-EVOLUTION-SYSTEM-03-INDUSTRY-AND-VALUE-CHAIN-LIFECYCLE-54481D91FB5D"
title: "产业、产业链与价值链生命周期"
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

# 产业、产业链与价值链生命周期

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-lifecycle-and-industrial-evolution-system`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-20; internal use only.

## Core knowledge

# 产业、产业链与价值链生命周期

元数据：{id: ECO-LIFE-INDUSTRY-001 | knowledge_type: method | owner: PAISHU Commerce Operations Owner | status: active | source: source/source-register.md | tier: internal}

## 一、产业生命周期

产业由需求、技术、供给、标准、资本、政策和参与者共同构成。常见演化为：

```text
技术/需求孕育
→ 早期商业化
→ 供给扩张
→ 标准化与规模化
→ 集中与成熟
→ 利润池迁移和结构重组
→ 衰退、融合或再生
```

判断产业阶段至少看六组信号：

1. 需求：渗透、采用、替代行为和支付能力。
2. 技术：性能、成本、可靠性、标准和迭代速度。
3. 供给：参与者、产能、库存、交期和集中度。
4. 价值：价格带、毛利、利润池和资本占用。
5. 制度：法规、资质、基础设施和行业标准。
6. 竞争：进入退出、并购整合、差异化和主导设计。

## 二、产业链与价值链

- 产业链关注从输入到输出的连续分工、依赖和传导。
- 供应链关注真实采购、生产、库存、物流和交付网络。
- 价值链关注价值在哪些活动被创造、控制、分配和损失。

一个完整节点记录：

```yaml
value_chain_node:
  node_id: ""
  role: material | technology | manufacturing | brand | distribution | service | recovery
  inputs: []
  outputs: []
  upstream_refs: []
  downstream_refs: []
  bottlenecks: []
  capacity_signals: []
  cost_drivers: []
  value_capture: ""
  substitution_risk: ""
  lifecycle_stage: ""
  evidence_refs: []
```

## 三、链条阶段不同步

- 上游扩产可能先于终端需求，形成库存和价格压力。
- 核心零部件短缺可能在终端销售尚未变化时限制增长。
- 制造环节成熟，不代表品牌、服务或回收环节成熟。
- 终端品类衰退时，某项技术、材料或服务能力可能迁移到其他产业。
- 渠道掌握流量不等于掌握最终利润池，必须看费用、履约、退货和现金周期。

## 四、领先与滞后信号

领先候选：研发与专利方向、关键原料订单、设备投资、产能规划、标准草案、招聘结构、渠道测试、用户场景变化。

同步候选：询盘、订单、售价、交期、库存、转化、采用和竞争强度。

滞后候选：财务报表、行业集中度、退出数量、售后质量、回收体系和法规复盘。

任何单一信号只能形成假设。必须说明传导路径、时间滞后和可能的反向解释。

## Evidence and source mapping

- Legacy KB: `kb/03-industry-and-value-chain-lifecycle.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md`
