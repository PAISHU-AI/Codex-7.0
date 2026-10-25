---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-03-HEALTHCARE-BOUNDARY-C63B6A02B6C9"
knowledge_id: "KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-03-HEALTHCARE-BOUNDARY-C63B6A02B6C9"
title: "大健康专门边界"
version: "1.0"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004", "SRC-20260917-001-0005", "SRC-20260917-001-0006", "SRC-20260917-001-0007", "SRC-20260917-001-0008", "SRC-20260917-001-0009", "SRC-20260917-001-0010", "SRC-20260917-001-0011", "SRC-20260917-001-0012"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/business-format-strategy-workbench/cases/public-cases.json"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["JD-51", "internal", "待复核"]
supersedes: null
superseded_by: null
---

# 大健康专门边界

## Applicable scope

- Exception migration candidate; current selection is not changed.

## Core knowledge

# 大健康专门边界

## 业态子类

| 子类 | 可观察的经营形态字段 | 公共案例可用事实 |
|---|---|---|
| 医疗服务 | 服务入口、提供者责任、线上/线下、支付与转诊结构 | 公司正式披露的服务范围、客户类型、交付渠道 |
| 医药零售/履约 | 药房网络、门店/邮寄/专科履约、交易与配送 | 网络与履约形态、业务线关系 |
| 互联网医疗/健康管理 | B2B/B2C 客户、访问费/按次、虚拟服务、医院连接 | 客户与收费模式、线上服务形态 |

同一公司可以跨多个子类，但必须按业务线拆分，不能把集团标签当成一个统一业态。

## 公共案例硬边界

- 不保存或处理姓名、病历、处方、诊断、检测、保险号、设备标识或可回溯个人的健康数据。
- 不从公司披露推断治疗有效、安全、适合某人或符合某项法规。
- 不给诊断、用药、就医或保险选择建议。
- 不把“降低成本”“改善结果”等公司目标或自述当成独立验证结论。
- 涉及许可、处方、跨境数据、广告、保险或支付政策时只列 `manual_legal_or_compliance_review`，不作法律/政策判断。

## INTERNAL_DECISION 的 E4 约束

大健康 E4 只接受获授权的聚合或去标识经营指标，并执行最小必要原则。任何个体级临床数据都超出本 Skill 范围。内部决策仍须由医疗、隐私与合规责任人独立复核。

📍 Next: [公开案例语料](../cases/public-cases.json)

↩ Back: [案例字段与证据等级](02-case-schema-and-evidence.md)

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/business-format-strategy-workbench`
- Legacy KB: `kb/03-healthcare-boundary.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004, SRC-20260917-001-0005, SRC-20260917-001-0006, SRC-20260917-001-0007, SRC-20260917-001-0008, SRC-20260917-001-0009, SRC-20260917-001-0010, SRC-20260917-001-0011, SRC-20260917-001-0012`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.
