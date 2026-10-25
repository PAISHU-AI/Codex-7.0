---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E"
knowledge_id: "KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E"
title: "跨平台协同经营模型"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/official-source-register.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["电商平台矩阵", "淘宝天猫", "京东", "拼多多", "抖音电商", "快手电商", "小红书电商", "微信小店", "1688", "本地生活", "平台层边界", "渠道生命周期", "JD-71", "internal", "已核验"]
supersedes: null
superseded_by: null
acceptance_scope: "internal_cross_platform_operating_simulation_framework"
---

# 跨平台协同经营模型

## Applicable scope

- Proposed mapping: `70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# 跨平台协同经营模型

元数据：{id: ECO-MATRIX-OPS-001 | owner: PAISHU Commerce Operations Owner | status: active | source: source/official-source-register.md | tier: internal}

## 一、共享与隔离

| 对象 | 可共享的底座 | 必须按平台隔离 |
|---|---|---|
| 商品 | 规格、材质、功能、限制、资质、品牌与版权事实 | 类目映射、标题、素材顺序、活动与平台专属属性 |
| 价格 | 成本底座和最低可持续贡献边界 | 标价、优惠、平台费用、活动约束和价格规则 |
| 库存 | 真实总库存、批次、补货和安全库存 | 可售配额、锁库、取消回补、超卖保护 |
| 内容 | 事实、核心场景、证据和素材授权 | 载体、节奏、商业标识、链接和平台内成交路径 |
| 订单 | 统一状态模型与指标定义 | 平台订单号、支付、退款、履约和售后责任 |
| 用户 | 聚合人群洞察 | 身份、联系方式、会员、消息和授权范围 |
| 数据 | 统一业务指标词典 | 平台原生指标、时间窗、归因、去重和接口权限 |

## 二、协同流程

1. 冻结共享产品事实与证据。
2. 用平台评分卡选择最小组合和角色。
3. 为每个平台建立原生商品、内容、交易、履约和售后闭环。
4. 设计价格、库存、活动和客服冲突检查。
5. 建立统一业务指标与平台原生指标映射。
6. 只在规则和授权允许时建立跨平台关系；否则保持平台隔离。
7. 按平台分别复盘，再做矩阵层资源增减。

## 三、冲突矩阵

| 冲突 | 预防 | 触发后动作 |
|---|---|---|
| 价格冲突 | 登记各平台价格规则、活动条件和最低可持续贡献 | 暂停冲突活动，按官方规则和已承诺权益处理 |
| 库存冲突 | 共享真实库存底座，按平台分配可售配额并预留安全库存 | 停售/降库存建议、订单优先级和补货复核 |
| 内容冲突 | 共用事实底座，平台化表达；禁止修改事实 | 下线或修正文案，保留变更证据 |
| 履约冲突 | 分平台记录发货、到店/到家或数字交付承诺 | 按订单所属平台规则处理 |
| 售后冲突 | 订单、责任和承诺按平台隔离 | 回到原平台订单和售后链路 |
| 数据冲突 | 指标保留平台、口径、时间窗和去重范围 | 不做直接相加，重新映射后分析 |
| 导流冲突 | 各平台优先原生闭环，外链/联系方式当次核验 | 停止未经核验的跨平台动作 |

## 四、组合示例

以下均为教学推演，不代表必须开设或一定有效：

- 实物标准品：1688 供给候选 + 淘宝/京东/拼多多中的一个主货架 + 抖音/快手/小红书中的一个内容增长节点 + 微信小店关系服务候选。
- 生活方式新品：小红书或抖音做内容验证 + 淘宝/天猫或京东做主交易 + 微信小店做微信生态交易与服务候选。
- 本地服务：美团或抖音本地生活作为主交易/核销节点 + 微信生态作为内容与服务触点候选。
- 跨境商品：先完成主体、税务、知识产权、物流与目标市场规则审查，再选择跨境平台；不得直接复用国内平台方案。

## Evidence and source mapping

- Legacy KB: `kb/03-cross-platform-operating-model.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/official-source-register.md`

## Conflicts, uncertainty, and missing information

- Current governed local knowledge accepted by PAISHU; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this as current governed local knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
