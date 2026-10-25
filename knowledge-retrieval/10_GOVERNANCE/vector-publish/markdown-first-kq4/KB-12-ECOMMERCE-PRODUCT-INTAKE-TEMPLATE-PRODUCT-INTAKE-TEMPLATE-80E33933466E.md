---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E"
knowledge_id: "KB-12-ECOMMERCE-PRODUCT-INTAKE-TEMPLATE-PRODUCT-INTAKE-TEMPLATE-80E33933466E"
title: "产品事实卡模板"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/schema-basis.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-21"
last_reviewed: "2026-09-21"
review_due_at: "2026-12-21"
effective_until: null
tags: ["产品知识库", "SKU模板", "商品事实", "资质", "库存", "平台适配", "跨平台商品映射", "选品方法", "商品力", "产品生命周期", "产品代际", "SKU退市", "JD-12", "internal", "已核验"]
supersedes: null
superseded_by: null
intentional_placeholders: true
rights_term_scope: "template_fields"
---

# 产品事实卡模板

## Applicable scope

- Proposed mapping: `10-战略层/12-产品与商业化体系/ecommerce-product-intake-template`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-21; internal use only.

## Core knowledge

# 产品事实卡模板

> 当前仅为模板。除模板说明外，以下所有业务字段默认【待补充】。

元数据：{id: PRODUCT-TEMPLATE-001 | owner: PAISHU Product Owner | status: active | source: source/schema-basis.md | tier: internal}

## 一、身份

- `product_id`：【待补充】
- `product_name`：【待补充】
- `product_type`：实物 / 服务 / 数字商品 / 组合【待补充】
- `brand_or_rights_holder`：【待补充】
- `status`：draft
- `owner`：【待补充】
- `source_ref`：【待补充】
- `last_verified_at`：【待补充】

## 一-A、生命周期身份

- `demand_scene_id`：【待补充】
- `category_id` / `subcategory_id`：【待补充】
- `industry_id`：【待补充】
- `value_chain_position`：【待补充；说明上游、制造、品牌、渠道、服务或其他角色】
- `product_generation_id`：【待补充】
- `evolves_from`：【待补充；无则写 none】
- `product_line_id`：【待补充】
- `model_id`：【待补充】
- `sku_ids`：【待补充】
- `lifecycle_scope`：【待补充；地区、人群、平台、时间窗】
- `category_stage_assumption`：【待审核；L0-L6】
- `product_stage_assumption`：【待审核；L0-L6】
- `sku_stage`：【待审核；draft/test_sale/scale/stable/harvest/clearance/inactive】
- `stage_evidence_level`：【E0/E1/E2/E3/E4；当前默认 E0】
- `stage_evidence_refs`：【待补充】
- `predecessor_refs` / `successor_refs`：【待补充】
- `substitution_risk`：【待补充】
- `iteration_trigger`：【待补充】
- `launch_gate` / `scale_gate` / `sunset_gate`：【待补充】
- `next_lifecycle_review_at`：【待补充】

不得从品类阶段自动推导产品或 SKU 阶段；没有真实来源时阶段只可标记为假设。

## 二、用户与场景

- 目标人群：【待补充】
- 使用场景：【待补充】
- 用户任务/痛点：【待补充】
- 现有替代方案：【待补充】
- 不适用人群或禁用场景：【待补充】

## 二-A、选品与商品力判断

| 维度 | 当前证据 | 判断 | 淘汰/继续条件 |
|---|---|---|---|
| 需求任务与场景 | 【待补充】 | 【待审核】 | 无具体任务或只有热度时不进入 |
| 差异化与替代方案 | 【待补充】 | 【待审核】 | 无可解释差异且只能价格战时暂停 |
| 商品事实与证明 | 【待补充】 | 【待审核】 | 核心卖点无证据时停止表达 |
| 贡献毛利空间 | 【待补充】 | 【待审核】 | 可变成本不全时不放量 |
| 供应与履约稳定 | 【待补充】 | 【待审核】 | 关键供给、交期或质量不可控时暂停 |
| 内容与展示潜力 | 【待补充】 | 【待审核】 | 无事实素材时只做结构稿 |
| 合规与售后风险 | 【待补充】 | 【待审核】 | 主体、类目或资质不清时不激活 |
| 复购与关系价值 | 【待补充】 | 【待审核】 | 不适用复购时不得强行设计群发 |

- 商品角色：引流 / 主销 / 利润 / 复购 / 形象 / 测试【待补充】
- Offer 组成：核心商品、组合、权益、证明、限制、交付与售后【待补充】
- 选品结论：进入测试 / 继续观察 / 拒绝【待审核】
- 结论证据等级：D0 假设 / D1 单一信号 / D2 多源信号 / D3 小样本验证 / D4 稳定业务验证【待补充】

## 三、产品事实

| 字段 | 值 | 来源 | 状态 |
|---|---|---|---|
| 规格/型号 | 【待补充】 | 【待补充】 | draft |
| 材质/成分 | 【待补充】 | 【待补充】 | draft |
| 功能 | 【待补充】 | 【待补充】 | draft |
| 使用方法 | 【待补充】 | 【待补充】 | draft |
| 限制/风险 | 【待补充】 | 【待补充】 | draft |
| 包装/交付物 | 【待补充】 | 【待补充】 | draft |
| 保质/有效期 | 【待补充】 | 【待补充】 | draft |

## 四、证据与资质

- 产品图/视频原件：【待补充】
- 检测、认证、许可或知识产权材料：【待补充】
- 可公开使用的证明范围：【待补充】
- 禁止对外表达：【待补充】
- 证据有效期与复核日：【待补充】

## 五、价格与贡献

- 含税/未税售价：【待补充】
- 优惠与适用条件：【待补充】
- 商品成本及计价方法：【待补充】
- 平台/渠道成本：【待补充】
- 履约与售后可变成本：【待补充】
- 贡献毛利口径：【待补充】

## 六、库存与履约

- 可售库存和库存源：【待补充】
- 安全库存/补货周期：【待补充】
- 发货地、承运方式与承诺时效：【待补充】
- 包装、破损和异常处理：【待补充】
- 不可达区域/特殊条件：【待补充】

## 七、商品表达

- 一句话价值主张：【待补充，须由事实支持】
- 卖点—事实映射：【待补充】
- 主要异议与标准回答：【待补充】
- 规格选择指南：【待补充】
- 内容素材授权范围：【待补充】

## 八、售后与复购

- 退换条件与流程：【待补充】
- 质保/服务承诺：【待补充】
- 客服升级条件：【待补充】
- 使用/消耗周期：【待补充】
- 复购触发与授权边界：【待补充】

## 九、平台适配矩阵

| 平台 | 候选角色 | 类目/资质 | 商品属性映射 | 价格/费用 | 库存配额 | 履约/售后 | 内容素材 | 官方规则复核 | 状态 |
|---|---|---|---|---|---|---|---|---|---|
| 淘宝/天猫 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 京东 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 拼多多 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 抖音电商 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 快手电商 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 小红书电商 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 微信小店 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 1688 供给节点 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 美团/本地生活 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |
| 其他/跨境 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | 【待补充】 | review |

- `primary_transaction_platform`：【待补充】
- `growth_content_platform`：【待补充】
- `relationship_repurchase_node`：【待补充】
- `supply_node`：【待补充】
- `local_or_crossborder_node`：【待补充】
- `not_selected_platforms_and_reasons`：【待补充】
- `cross_platform_data_permission`：【待补充；默认不允许合并身份和联系方式】

## 十、迭代、换代与退市

- 本次变化：缺陷修复 / 局部优化 / 同代迭代 / 新代际候选 / SKU 调整 / 退市候选【待补充】
- 核心架构或用户任务是否改变：【待补充】
- 旧产品/旧 SKU 的替代与并存关系：【待补充】
- 内部蚕食与增量价值：【待补充】
- 退市原因与证据：【待补充】
- 最后下单/服务日期：【待补充】
- 库存、客户迁移、质保、备件与售后方案：【待补充】
- 供应商、内容、数据与知识转移：【待补充】
- 退市审批与执行 owner：【待补充；模板不授权真实下架】

## 激活检查

- 所有对外事实有来源；
- 资质和授权可用；
- 价格、库存、履约和售后能力一致；
- 法规与平台规则已按使用日复核；
- 各平台角色、类目、价格、库存、履约和素材映射已分别确认；
- 微信小店按正式平台交易节点核验，不以微商经验替代；
- 跨平台链接、用户迁移、身份合并和消息触达有明确规则与授权；
- owner 明确；
- 生命周期对象、范围、阶段假设、证据和复核日已登记；
- 新代际、替代、淘汰或融合表述有相应证据，不以命名代替判断；
- 退市候选具有接替与善后方案；
- 无【待补充】的关键交易字段；
- 审核人将状态改为 `active`。

## Evidence and source mapping

- Legacy KB: `kb/product-intake-template.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/schema-basis.md`
