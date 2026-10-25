---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF"
knowledge_id: "KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF"
title: "客户素材需求清单：结构化字段"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02", "SRC-20260917-001-03"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_原始版.docx"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["客户素材", "图片需求", "视频需求", "品牌资料", "合规资料", "版权授权", "交付验收", "JD-25", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# 客户素材需求清单：结构化字段

## Applicable scope

- Proposed mapping: `20-资产层/25-模板与组件/client-materials-intake`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# 客户素材需求清单：结构化字段

## 1. 项目基本信息

| code | 字段 | 用途 | 必填 |
|---|---|---|---|
| project.brand_name | 品牌/公司名称 | 关联品牌与资料 | 是 |
| project.project_name | 项目名称/产品名称 | 生成文件名和检索标签 | 是 |
| project.contact | 对接人及联系方式 | 资料补交与反馈 | 是 |
| project.goal | 本次项目目标 | 区分上新、转化、种草、品牌或活动 | 是 |
| project.channels | 目标平台/渠道 | 决定尺寸、时长和发布要求 | 是 |
| project.audience_scene | 目标受众与使用场景 | 决定内容方向和镜头场景 | 是 |
| project.timeline | 素材截止与上线时间 | 排期与交付验收 | 是 |
| project.budget_boundary | 预算或制作边界 | 判断制作范围 | 否 |

## 2. 图片需求

包括图片类型、尺寸与比例、语言版本、风格色调、必须包含元素、禁止使用元素、输出格式、源文件需求和命名规则。

关键校验：

- 尺寸应按平台分别填写，不用“高清”替代具体像素或比例。
- 价格、参数、卖点数据、认证和功效文字必须由客户确认。
- 竞品截图和参考图仅作为研究参考，不默认获得复用权。

## 3. 视频需求

包括视频类型、时长、画面比例、语言/配音、字幕、封面、首批数量、滚动产量、平台发布要求和工程文件需求。

关键校验：

- 口播、人物、场地、音乐、字体和贴纸需要分别确认授权。
- 历史投放视频应附平台、时间、版本和可公开的数据范围。
- 平台审核和发布结果由客户或账号方最终确认，不能在清单中承诺。

## 4. 品牌、产品与合规资料

包括说明书、检测/认证/专利、品牌故事、固定话术、历史内容与数据、店铺/账号链接、竞品链接、广告及行业限制、客户案例和用户评价。

关键校验：

- 认证必须提供证书编号、有效期、适用产品和可公开范围。
- 功效和对比表述必须有来源；不确定内容标记为 `待审核`。
- 涉及医疗、保健食品、化妆品、食品、金融、教育等领域时，补充行业审核口径。

## 5. 版权、授权与信息安全

包括素材版权、肖像与声音、音乐/字体/第三方资产、商标与 Logo、AI 处理授权、隐私脱敏和最终审核责任。

## 6. 交付与验收

包括交付批次、文件类型、验收标准、修改轮次、反馈方式、最终确认人、文件归档和命名规则。

## Evidence and source mapping

- Legacy KB: `kb/checklist-schema.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02, SRC-20260917-001-03` at `00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_原始版.docx`

## Conflicts, uncertainty, and missing information

- Current governed source knowledge accepted by PAISHU on `2026-09-23`; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this document as current governed source knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
