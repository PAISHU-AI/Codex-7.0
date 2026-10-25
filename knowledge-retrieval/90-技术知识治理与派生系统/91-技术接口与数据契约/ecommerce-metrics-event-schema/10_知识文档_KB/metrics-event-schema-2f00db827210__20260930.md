---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-91-ECOMMERCE-METRICS-EVENT-SCHEMA-METRICS-EVENT-SCHEMA-2F00DB827210"
knowledge_id: "KB-91-ECOMMERCE-METRICS-EVENT-SCHEMA-METRICS-EVENT-SCHEMA-2F00DB827210"
title: "电商指标与事件契约"
version: "1.2"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/schema-rationale.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-29"
review_due_at: "2026-09-17"
effective_until: null
tags: ["电商数据", "事件模型", "指标口径", "实验", "RAG", "跨平台归因", "平台指标映射", "证据分级", "业绩证据", "生命周期事件", "演化事件", "组合决策", "JD-91", "internal", "待复核"]
supersedes: "10_知识文档_KB/metrics-event-schema-2f00db827210__20260928.md"
superseded_by: null
---

# 电商指标与事件契约

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/91-技术接口与数据契约/ecommerce-metrics-event-schema`
- 登记主题：《电商指标与事件契约》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# 电商指标与事件契约

元数据：{id: ECO-EVENT-001 | owner: PAISHU Data Owner | status: active | source: source/schema-rationale.md | tier: internal}

## 公共字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `event_id` | string | 事件唯一标识 |
| `event_name` | enum | 受控事件名 |
| `occurred_at` | datetime | 事件发生时间，必须含时区 |
| `source_system` | string | 来源平台/系统；未接入时为【待补充】 |
| `platform_code` | enum | taobao_tmall / jd / pinduoduo / douyin / kuaishou / xiaohongshu / weixin_shop / 1688 / meituan / other |
| `platform_role` | enum | primary_transaction / growth_content / relationship_repurchase / supply / local_service / secondary_test |
| `touchpoint_code` | string/null | 平台内搜索、店铺、商品卡、短视频、直播、笔记、生态内容等触点；须由来源映射 |
| `transaction_platform` | string/null | 实际订单所属平台，不得由曝光平台自动推断 |
| `origin_platform` | string/null | 合法可归因的上游平台；无法证明时为 null |
| `cross_platform_path_id` | string/null | 仅记录经规则、授权和数据证据确认的跨平台路径 |
| `identity_scope` | enum | platform_only / consented_first_party / aggregate_only；默认 platform_only |
| `source_record_id` | string | 来源记录标识，按权限脱敏 |
| `user_key` | string/null | 受控去重键，不存联系方式 |
| `session_key` | string/null | 会话标识 |
| `product_id` | string/null | 指向产品事实卡 |
| `sku_id` | string/null | 指向真实 SKU；当前【待补充】 |
| `lifecycle_object_id` | string/null | 需求、品类、产业、价值链、产品、渠道、品牌/客户或能力对象 |
| `lifecycle_object_type` | enum/null | demand_scene / category / industry / value_chain / product_system / channel_platform / brand_customer / capability_knowledge |
| `lifecycle_stage` | enum/null | L0 / L1 / L2 / L3 / L4 / L5 / L6 |
| `stage_confidence` | enum/null | low / medium / high；不是阶段本身 |
| `evolution_event_id` | string/null | 指向迭代、替代、淘汰、融合或重组事件 |
| `portfolio_id` | string/null | 指向组合记录 |
| `order_id` | string/null | 受控订单标识 |
| `channel` | string | 搜索、推荐、直播、私域、广告等 |
| `campaign_id` | string/null | 活动/实验标识 |
| `value_class` | enum | target / simulation / prediction / observation / verified_actual |
| `evidence_class` | enum | teaching_simulation / practitioner_heuristic / observed_practice / verified_operational_evidence |
| `evidence_ref` | string/null | 受控来源引用；真实业绩必须可定位 |
| `evidence_sha256` | string/null | 真实业绩原始来源哈希 |
| `quantity` | number/null | 件数 |
| `amount` | decimal/null | 金额，必须附币种和含税/优惠口径 |
| `currency` | string/null | ISO 货币代码 |
| `status` | string | 事件业务状态 |
| `ingested_at` | datetime | 数据进入分析层的时间 |
| `schema_version` | string | 契约版本 |

## 受控事件

| event_name | 业务含义 | 必要字段 | 典型指标 |
|---|---|---|---|
| `impression` | 一个入口被展示 | channel, product_id | 曝光、CTR |
| `product_view` | 商品页被访问 | product_id, user_key | UV、转化率 |
| `add_to_cart` | 加入购物车 | sku_id, quantity | 加购率 |
| `checkout_started` | 发起结算 | order_id | 结算漏斗 |
| `payment_succeeded` | 支付成功 | order_id, amount, currency | 支付订单、支付金额 |
| `order_cancelled` | 订单取消 | order_id, reason_code | 取消率 |
| `shipment_dispatched` | 已发货 | order_id, occurred_at | 按时发货率 |
| `shipment_delivered` | 已签收 | order_id, occurred_at | 按时签收率 |
| `refund_requested` | 退款申请 | order_id, reason_code | 退款申请率 |
| `refund_completed` | 退款完成 | order_id, amount | 净销售额、退款率 |
| `return_received` | 退货收货 | order_id, reason_code | 退货率 |
| `service_case_opened` | 客服/售后问题创建 | order_id/null, reason_code | 问题分布 |
| `service_case_resolved` | 问题解决 | source_record_id, status | 响应/解决时长 |
| `repeat_purchase` | 符合口径的再次购买 | user_key, order_id | 复购率 |
| `lifecycle_stage_assessed` | 完成一次对象阶段评估 | lifecycle_object_id, lifecycle_stage, evidence_ref | 阶段分布、复核覆盖 |
| `lifecycle_stage_changed` | 受治理的阶段变化生效 | lifecycle_object_id, from_stage, lifecycle_stage | 阶段迁移 |
| `product_generation_released` | 新产品代际正式发布 | product_id, evidence_ref | 代际发布 |
| `sku_sunset_planned` | 形成 SKU 退市计划，不等于已下架 | sku_id, evidence_ref | 退市候选 |
| `successor_activated` | 接替对象通过激活门 | lifecycle_object_id, successor_ref | 接替覆盖 |
| `convergence_hypothesis_created` | 形成产业融合假设 | evolution_event_id, evidence_ref | 融合假设数 |
| `convergence_hypothesis_validated` | 融合假设经来源和实验验证 | evolution_event_id, evidence_sha256 | 已验证融合 |
| `portfolio_role_changed` | 对象组合角色变化 | portfolio_id, lifecycle_object_id | 资源迁移 |

## 状态与原因码

- 订单状态不得用单一布尔值：至少区分创建、支付、取消、发货、签收、退款和完成。
- 原因码应分为商品、表达、价格、物流、服务、用户选择、风险和其他；保留原始说明的受控引用。
- 目标、预测、观测分别使用 `target_value`、`predicted_value`、`observed_value`，不得复用一个字段。
- 教学模拟值使用 `simulated_value`；只有通过主体权限、指标口径、时间窗和来源哈希复核的值才能进入 `verified_actual_value`。

## 数据质量门

1. 唯一性：`event_id` 不重复。
2. 完整性：指标所需字段齐全。
3. 时间一致性：发生时间、入库时间和业务日期可解释。
4. 状态一致性：非法状态跃迁进入异常队列。
5. 金额一致性：币种、税费、优惠、退款和运费口径固定。
6. 隐私：知识库不存手机号、地址、证件、支付凭据或原始聊天。
7. 可追溯：每个汇总能回到受控来源记录。
8. 平台隔离：订单、用户与平台原生指标先按 `platform_code` 隔离。
9. 身份边界：不得用手机号、设备或推测规则私自拼接跨平台用户。
10. 口径映射：先保留平台原生指标，再映射统一业务指标；无法映射时不直接相加。
11. 证据分级：目标、模拟、预测、观测和已核验实际结果不得互相覆盖。
12. 业绩门：`verified_operational_evidence` 必须同时具备授权主体、时间窗、指标定义、原始来源和哈希。
13. 生命周期门：每个阶段评估绑定对象、范围、时间、证据和置信度；父子对象不得自动继承。
14. 演化门：目标、假设、观察、验证和拒绝状态分开；`sku_sunset_planned` 不等于真实下架。
15. 融合门：`convergence_hypothesis_validated` 必须说明新增任务、接口/标准、经济单元或价值网络。

## 生命周期记录契约

```yaml
lifecycle_assessment:
  assessment_id: ""
  lifecycle_object_id: ""
  lifecycle_object_type: ""
  scope: {}
  lifecycle_stage: ""
  observed_signals: []
  conflicting_signals: []
  evidence_class: teaching_simulation | practitioner_heuristic | observed_practice | verified_operational_evidence
  evidence_refs: []
  stage_confidence: ""
  decision: ""
  next_review_at: ""
```

```yaml
evolution_event:
  evolution_event_id: ""
  event_type: iteration | substitution | elimination | convergence | restructuring | regeneration
  subject_refs: []
  affected_refs: []
  mechanism: ""
  evidence_refs: []
  evidence_level: E0 | E1 | E2 | E3 | E4
  status: hypothesis | observed | verified | rejected
```

## 跨平台归因边界

- 同一内容主题在多个平台出现，不证明用户跨平台迁移。
- `origin_platform` 只有在平台规则、用户授权和来源数据共同支持时才能填写。
- 微信小店、视频号、公众号、小程序等触点的身份与行为关系按官方数据权限映射，不凭生态同属微信而自动合并。
- 跨平台 GMV、转化率、退款率和复购率必须声明平台集合、去重范围、时间窗和缺失数据。

## 真实平台映射模板

| 逻辑事件 | 平台字段/接口 | 官方来源 | 权限 | 时间语义 | 状态 |
|---|---|---|---|---|---|
| payment_succeeded | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | not-configured |

## 平台原生指标映射模板

| platform_code | 原生指标 | 统一指标 | 分子 | 分母 | 时间窗 | 去重范围 | 官方来源 | 状态 |
|---|---|---|---|---|---|---|---|---|
| 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | platform_only | 【待补充】 | not-configured |

## Evidence and source mapping

- Legacy KB: `kb/metrics-event-schema.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/schema-rationale.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but its knowledge status remains review/pending_review/internal; source applicability, rights, and owner acceptance are pending.

## Usage boundary

- Use only as an internal review reference. An embedded legacy active label is historical metadata, not the current formal status; do not treat this version as verified or eligible for active retrieval, external publication, or provider/vector/runtime delivery.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:7c8a00d05758d4ed84b2a2654ec338abe06a6047f8a92f84ccf7e013fd9dde12 freshness_status=pending_review supersedes=10_知识文档_KB/metrics-event-schema-2f00db827210__20260928.md superseded_by=none -->
