# 数据字段规范

## 1. 最小诊断字段

```text
platform
market
date_range
timezone
currency
business_goal
spend
attributed_gmv
orders
reported_roi_or_roas
sku_or_product_scope
major_changes_in_period
```

## 2. 盈利判断追加字段

```text
gross_revenue_per_order_or_aov
refund_cancel_rate
seller_funded_discount
cogs
platform_fee
payment_fee
affiliate_or_creator_commission
shipping
fulfillment
other_variable_cost
```

## 3. 内容与达人

```text
creative_id
creative_type
creator_or_account
hook
value_proposition
impressions
clicks_or_content_engagement
orders
gmv
spend_if_available
authorization_status
publish_date
```

## 4. 直播

```text
live_session_id
start_end_time
host
live_gmv
ad_spend
live_views
avg_watch_time_or_retention
product_clicks
orders
product_mix
coupon_or_offer
organic_baseline
```

## 5. 数据质量标记

每份输入添加：

- `source`: 平台导出/财务系统/手工/第三方；
- `definition`: 指标口径；
- `freshness`: 数据截至日期；
- `completeness`: 完整/缺失；
- `known_lag`: 退款/归因/结算延迟；
- `confidence`: high/medium/low。

## 6. 禁止行为

不得为了完成模板而编造字段。缺失值保留 null/unknown，并在结论中说明影响。
