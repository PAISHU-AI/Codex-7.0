---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120"
knowledge_id: "KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120"
title: "电商平台矩阵总图"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260921-002", "SRC-20260921-003"]
source_ref: "00_知识源文件_SOURCE/SRC-20260921-003/official-web-verification-correction.md"
source_date: "2026-07-29"
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-21"
last_verified_at: "2026-09-21"
last_reviewed: "2026-09-21"
review_due_at: "2026-10-21"
effective_until: null
tags: ["电商平台矩阵", "淘宝天猫", "京东", "拼多多", "抖音电商", "快手电商", "小红书电商", "微信小店", "1688", "本地生活", "平台层边界", "渠道生命周期", "JD-71", "internal", "已核验"]
supersedes: null
superseded_by: null
known_gaps_preserved: true
verification_scope: "official_entry_and_role_model_only"
use_policy: "qualified"
platform_rules_recheck: "required_at_point_of_use"
evidence_correction_source: "SRC-20260921-003"
---

# 电商平台矩阵总图

## Applicable scope

- Proposed mapping: `70-外部知识与研究/71-行业与市场研究/ecommerce-platform-matrix`
- Source and applicability review completed by Codex evidence reviewer on 2026-09-21; internal use only.

## Core knowledge

# 电商平台矩阵总图

元数据：{id: ECO-PLATFORM-MATRIX-001 | owner: PAISHU Knowledge Steward | status: active | source: source/official-source-register.md | tier: internal}

## 一、定义

电商平台矩阵不是“所有平台都开店”，也不是把同一份商品链接到处复制。它是把不同平台当作供给、需求承接、内容发现、交易、履约、关系经营和本地服务等不同节点，并为每个节点设定角色、进入条件、平台内闭环、共享事实与退出条件。

## 二、六类经营节点

| 节点 | 代表平台 | 矩阵角色 | 当前知识状态 |
|---|---|---|---|
| 供给与批发 | 1688 | 寻源、批发、代发或供应协同候选 | 官方入口已核验；真实供应商与商品【待补充】 |
| 综合货架 | 淘宝/天猫、京东、拼多多 | 承接搜索、类目浏览、商品比较与平台内交易 | 平台角色模型 active；类目和账号条件须当次核验 |
| 内容发现与内容成交 | 抖音电商、快手电商、小红书电商 | 通过短视频、直播、笔记等内容发现需求，并在平台内完成商品经营 | 官方入口已核验；具体能力与规则须当次核验 |
| 微信生态交易 | 微信小店 | 结合微信内容、社交触点、店面、交易与支付能力形成生态内经营节点 | 微信小店定义已由腾讯官方来源核验 |
| 本地生活 | 美团、抖音本地生活等 | 到店、到家、团购、即时履约或本地服务承接 | 角色槽位 active；城市/类目/履约条件须当次核验 |
| 扩展节点 | 闲置二手、跨境平台、垂直平台 | 处理特定货品生命周期、地区或垂直人群 | review，须新增官方来源后使用 |

## 三、核心平台角色卡

| 平台 | 建议经营角色 | 重点能力假设 | 不应被简化为 |
|---|---|---|---|
| 淘宝/天猫 | 综合货架、搜索需求承接、店铺与品牌经营阵地 | 商品体系、搜索承接、详情表达、店铺、活动、评价与会员 | 全部电商的代名词 |
| 京东 | 货架成交、品质/服务信任与供应链履约承接 | 标准化商品、服务承诺、库存、履约和售后 | “另一个淘宝” |
| 拼多多 | 综合货架、价格与供给效率场景的候选节点 | 商品、库存、订单、履约和成本效率 | 只等于低价 |
| 抖音电商 | 内容激发、兴趣发现、短视频/直播与平台内交易 | 内容、直播、商品、达人协同和内容归因 | 只做广告投流 |
| 快手电商 | 内容、直播、商品交易与服务经营节点 | 内容信任、直播、商品、订单和售后 | 只做直播 |
| 小红书电商 | 生活方式内容、需求教育、口碑发现与商品经营节点 | 笔记、直播、商品表达和种草到交易 | 只能发笔记 |
| 微信小店 | 微信生态内的标准化商品、店面与交易经营节点 | 与微信社交互动、内容服务和支付能力协同 | 传统微商或朋友圈私聊卖货 |
| 1688 | B2B 供给、批发、代发与下游分销候选节点 | 商品、订单、店铺、供应和分销 | 终端零售平台 |
| 美团 | 本地生活、到店/到家和本地履约节点 | 本地供给、服务半径、核销或履约 | 全国货架电商 |

上表中的“建议经营角色”是 PAISHU 内部决策模型，不是平台官方承诺。

## 四、最小有效组合

在没有真实产品时，只能做组合推演。真实业务优先从以下最小组合中选择，不默认全开：

```text
1 个主交易平台
+ 1 个增长/内容平台
+ 1 个关系与复购节点
+ 按需增加供给、本地生活、闲置或跨境节点
```

选择原则：商品适配、人群行为、内容能力、供给稳定性、履约能力、毛利、售后、合规、数据权限和团队资源。

## 五、矩阵硬边界

1. 共享产品事实，不共享未经核验的平台专属规则。
2. 可适配标题、素材和卖点顺序，不得改变产品事实。
3. 各平台分别核算价格、费用、履约、售后和贡献毛利。
4. 各平台优先闭环成交，不预设允许跨平台导流。
5. 不跨平台拼接个人身份、订单、会员或联系方式。
6. 统一指标定义与平台原生口径同时保留，不能直接把不同口径相加。

## Evidence and source mapping

- Legacy KB: `kb/00-platform-matrix.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/official-source-register.md`
