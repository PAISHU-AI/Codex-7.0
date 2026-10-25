---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746"
knowledge_id: "KB-51-ECOMMERCE-PRACTICE-PATTERN-LIBRARY-02-PRODUCT-FULFILLMENT-PATTERNS-8A7A6C26F746"
title: "商品、库存与履约经验卡"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/pattern-basis.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-21"
last_reviewed: "2026-09-21"
review_due_at: "2026-12-21"
effective_until: null
tags: ["电商实战经验", "经营诊断", "战术卡", "失败模式", "转化", "履约", "利润", "生命周期", "产业融合", "JD-51", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# 商品、库存与履约经验卡

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-practice-pattern-library`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-21; internal use only.

## Core knowledge

# 商品、库存与履约经验卡

元数据：{id: ECO-PATTERN-DELIVERY-001 | knowledge_type: practitioner_heuristic | owner: PAISHU Commerce Operations Owner | status: active | source: source/pattern-basis.md | tier: internal}

## EXP-007 差评多，先让客服灭火

- 常见误判：把所有负反馈归为客服态度。
- 诊断顺序：产品缺陷 → 预期错配 → 选择困难 → 履约 → 服务。
- 最小动作：按原因码抽样，把问题回流到产品、页面、规格或仓配 owner。
- 停止：原因样本不足时只列候选，不做比例结论。

## EXP-008 退货高，先降价

- 风险：价格更低可能扩大不匹配订单。
- 先查：商品不符、描述、规格、质量、物流、冲动购买、活动和售后。
- 最小动作：针对最大可控原因修复一环。
- 主指标：对应原因退货率，不只看总退货率。

## EXP-009 多平台库存相加

- 风险：各平台展示库存不是独立真实库存，可能导致超卖。
- 最小动作：建立真实库存、可售库存、平台配额三层，并定义锁库和取消回补。
- 护栏：超卖、取消、延迟和缺货退款。

## EXP-010 页面承诺快，仓库按旧流程

- 信号：转化改善但延迟发货、咨询和投诉上升。
- 先查：截单、库存同步、拣配、包装、承运与异常地区。
- 最小动作：让页面时效与真实履约分层一致。
- 停止：无法稳定兑现时降低承诺，而不是继续扩量。

## EXP-011 规格越多越容易卖

- 反例：规格过多会增加选择成本、库存深度和错选售后。
- 最小动作：按需求和贡献保留核心规格，给出清晰选择规则。
- 主指标：规格咨询、错选退货、SKU 周转和贡献。

## EXP-012 爆款后立刻备大量库存

- 风险：内容热度不等于稳定需求，补货周期与退款滞后可能放大积压。
- 最小动作：区分一次性峰值与可复现需求，按补货周期和安全库存分批决策。
- 停止：需求来源不可解释或贡献/现金不足时不追量。

## Evidence and source mapping

- Legacy KB: `kb/02-product-fulfillment-patterns.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/pattern-basis.md`
