# 指标与单位经济

## 1. 三套口径必须分开

### 平台投放口径
以平台报表定义为准，例如平台归因 GMV、广告消耗、ROI/ROAS、订单、CPO。该口径适合平台内优化，不自动等于财务利润或因果增量。

### 财务经营口径
用于回答“赚不赚钱”。至少包含：实际成交收入、退款/取消、卖家承担优惠、货品成本、平台/支付费、达人佣金、物流、履约、售后和广告成本。

### 增量口径
用于回答“广告是否带来额外生意”。需要对照基线、地理/人群/时间实验、暂停/重启、边际变化或其他可识别设计；没有实验时只能做近似判断。

## 2. 单位经济基础公式

设：

- `G`：每单用于经营模型的毛收入；
- `r`：退款/取消率；
- `D`：卖家承担的每单优惠；
- `f_platform`：平台费率；
- `f_payment`：支付费率；
- `f_affiliate`：达人/联盟佣金率；
- `COGS`：货品成本；
- `Ship`：物流成本；
- `Fulfill`：履约/仓配；
- `Other`：其他变动成本。

期望净收入：

`NetRevenue = G × (1-r) - D`

费率型成本：

`RateCost = NetRevenue × (f_platform + f_payment + f_affiliate)`

广告前贡献利润：

`PreAdContribution = NetRevenue - RateCost - COGS - Ship - Fulfill - Other`

保本 CPA/CPO：

`BreakEvenCPA = PreAdContribution`

若平台 ROI/ROAS 的分子按 `G` 计：

`BreakEvenROAS = G / BreakEvenCPA`

广告成本率上限：

`BreakEvenAdCostRate = BreakEvenCPA / G`

如要求每单目标贡献利润 `TargetProfit`：

`AllowedCPA = PreAdContribution - TargetProfit`

`RequiredROAS = G / AllowedCPA`

> 若费率基数、退款损失、折扣承担方式与实际平台/财务口径不同，必须按真实结算规则调整，不得机械套公式。

## 3. 规模与效率联合判断

至少同时查看：

- GMV / 净 GMV；
- 消耗；
- 订单与客单；
- ROI/ROAS；
- CPA/CPO；
- 贡献利润与贡献利润率；
- 新客占比与 LTV（若有）；
- 退款/取消；
- 边际 ROAS/边际利润。

典型误判：

- ROI ↑、GMV ↓、利润 ↓：可能只是缩量，不是改善。
- GMV ↑、ROI ↓、利润 ↑：可能是可接受的高质量扩量。
- 平台 ROI ↑、财务利润 ↓：常见于退款、佣金、优惠或归因结构变化。

## 4. 边际决策

预算扩量看“下一块钱”的回报，而不是历史平均 ROI。建议比较最近预算增量带来的 `Δ净GMV / ΔSpend` 与 `Δ贡献利润`。若无法计算，至少把平均指标与新增区间表现分开。

## 5. 脚本

`scripts/unit_economics.py` 用于确定性计算。输入 JSON 示例：

```json
{
  "gross_revenue_per_order": 100,
  "refund_rate": 0.10,
  "seller_discount_per_order": 5,
  "cogs_per_order": 30,
  "platform_fee_rate": 0.05,
  "payment_fee_rate": 0.01,
  "affiliate_commission_rate": 0.10,
  "shipping_per_order": 6,
  "fulfillment_per_order": 3,
  "other_variable_cost_per_order": 1,
  "target_profit_per_order": 5
}
```
