---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C"
knowledge_id: "KB-51-ECOMMERCE-OPERATING-SYSTEM-01-METRICS-DICTIONARY-4939977E543C"
title: "电商指标词典"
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
tags: ["电商经营", "经营闭环", "指标口径", "商品力", "转化", "复购", "平台矩阵", "四层知识体系", "经营方法论", "跨平台协同", "生命周期总图", "产业演化", "JD-51", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# 电商指标词典

## Applicable scope

- Proposed mapping: `50-方法论与交付层/51-方法论与已验证规律/ecommerce-operating-system`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-20; internal use only.

## Core knowledge

# 电商指标词典

## 统一规则

每个指标必须同时声明：业务对象、分子、分母、时间窗、单位、数据源、去重键、退款/取消处理和时区。目标、预测、观测结果分开存储。

元数据：{id: ECO-METRIC-001 | owner: PAISHU Knowledge Steward | status: active | source: source/source-register.md | tier: internal}

## 流量与商品

| 指标 | 定义/公式 | 必须声明 |
|---|---|---|
| 曝光人数 | 时间窗内看见入口的去重用户数 | 去重键、入口、可见阈值 |
| 商品访问人数（UV） | 时间窗内访问商品页的去重用户数 | 页面范围、去重键 |
| 点击率（CTR） | 点击次数 ÷ 可比曝光次数 | 点击与曝光必须同入口同窗口 |
| 加购率 | 加购用户数 ÷ 商品访问用户数 | 去重规则、是否含重复加购 |
| 收藏率 | 收藏用户数 ÷ 商品访问用户数 | 商品或店铺收藏需分开 |

## 交易与转化

| 指标 | 定义/公式 | 必须声明 |
|---|---|---|
| 支付转化率 | 支付买家数 ÷ 商品访问人数 | 归因窗口、取消/风控订单 |
| 支付订单数 | 成功支付且未被即时风控撤销的订单数 | 订单状态口径 |
| 支付金额 | 支付成功订单的商品及约定费用合计 | 是否含运费、税费、优惠 |
| 客单价 | 支付金额 ÷ 支付买家数 | 时间窗、买家去重 |
| 连带率 | 售出商品件数 ÷ 支付订单数 | 退款是否回冲 |

## 售后与履约

| 指标 | 定义/公式 | 必须声明 |
|---|---|---|
| 退款率 | 退款订单数 ÷ 可售后订单数 | 申请或成功口径、时间窗 |
| 退货率 | 成功退回订单数 ÷ 可退货订单数 | 类目例外、签收窗口 |
| 按时发货率 | 承诺时限内发货订单数 ÷ 应发货订单数 | 承诺规则、预售排除 |
| 按时签收率 | 承诺时限内签收订单数 ÷ 可追踪发货订单数 | 偏远/不可抗力排除 |
| 售后首次响应时长 | 售后创建至首次有效人工/规则响应时间 | 工作时段、自动回复是否算 |

## 财务与关系

| 指标 | 定义/公式 | 必须声明 |
|---|---|---|
| 净销售额 | 支付金额－退款金额－取消回冲 | 税费、运费和优惠处理 |
| 商品毛利 | 净销售额－商品成本 | 成本计价方法 |
| 贡献毛利 | 净销售额－商品成本－平台/渠道－履约－售后可变成本 | 费用归集范围 |
| 获客成本（CAC） | 新客获取相关可归因成本 ÷ 新支付买家数 | 新客定义、归因窗口 |
| 复购率 | 窗口内再次购买客户数 ÷ 到期可复购客户数 | 商品周期、观察窗口 |
| 客户生命周期价值（LTV） | 约定周期内客户贡献毛利之和 | 周期、折现、退款和流失处理 |

## 生命周期与组合

| 指标 | 定义/公式 | 必须声明 |
|---|---|---|
| 阶段评估覆盖率 | 已完成有效阶段评估的对象数 ÷ 应评估对象数 | 对象类型、范围、评估有效期 |
| 阶段证据充分率 | E2 及以上阶段评估数 ÷ 全部阶段评估数 | 证据等级、来源和复核日 |
| SKU 有效贡献率 | 正贡献且有独立角色的 SKU 数 ÷ 在售 SKU 数 | 贡献口径、SKU 角色、时间窗 |
| SKU 复杂度负担 | SKU 采购、库存、页面、客服和售后增量成本 | 成本归集、共享成本分配 |
| 新代际接替覆盖率 | 已有合格接替方案的退市对象数 ÷ 退市候选数 | 接替定义、客户与售后覆盖 |
| 组合资源集中度 | 最大对象或阶段桶占用的资金/能力 ÷ 全部资源 | 资源类型、共享能力、时间窗 |
| 融合假设验证率 | 通过最小验证的融合假设数 ÷ 进入验证的融合假设数 | 四道融合门、停止条件 |

## 禁止混用

- 成交总额不等于收入，更不等于利润。
- 支付订单不等于履约完成订单。
- 退款申请不等于退款成功。
- 内容互动不等于商品访问，更不等于支付。
- 目标值、行业参照、模型预测和真实观测必须使用不同字段。
- 生命周期阶段、阶段置信度和对象年龄不得混用。
- `sku_sunset_planned` 只表示形成退市计划，不等于 SKU 已下架或责任已结束。

## Evidence and source mapping

- Legacy KB: `kb/01-metrics-dictionary.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md`
