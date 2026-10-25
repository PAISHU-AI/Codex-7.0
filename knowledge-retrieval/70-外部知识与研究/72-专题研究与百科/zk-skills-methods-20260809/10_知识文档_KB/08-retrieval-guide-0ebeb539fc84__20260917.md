---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-ZK-SKILLS-METHODS-20260809-08-RETRIEVAL-GUIDE-0EBEB539FC84"
knowledge_id: "KB-72-ZK-SKILLS-METHODS-20260809-08-RETRIEVAL-GUIDE-0EBEB539FC84"
title: "检索与复用指南"
version: "1.0"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-17"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["外部Skill蒸馏", "方法论Wiki", "来源治理", "设计方法", "内容方法", "产品方法", "视频方法", "Agent工作流", "JD-72", "internal", "待复核"]
supersedes: null
superseded_by: null
---

# 检索与复用指南

## Applicable scope

- Exception migration candidate; current selection is not changed.

## Core knowledge

# 检索与复用指南

## Read When

当需要用此资产定位某个可复用方法、或验证检索结果是否在安全边界内时读取。

## Owner

PAISHU Knowledge Steward。

## Update Trigger

方法卡、来源处置或检索投影策略变化。

## Validation

向量检索命中后应回读本资产对应方法卡与其 source ID；不得把向量片段当作事实或授权。

## 推荐检索问法

| 问题 | 首选分面 | 相关来源 ID 代表 |
|---|---|---|
| 如何用证据做文案修改，而非只改语气？ | 内容 / 增长 / SEO | `copy-editing`, `copywriting`, `humanizer` |
| 产品竞争分析、功能拆解和设计评审如何分工？ | 产品策略 / 分析 | `pm-competitive-compare`, `pm-feature-teardown`, `pm-design-review` |
| 如何规划电商详情页的图组结构？ | 电商视觉交付 | `image2-ecommerce-detail-pages`, `ecom-taobao-tmall-skincare-hero-renderer` |
| 分镜、镜头语言与视频剪辑如何形成闭环？ | 视频 / 叙事 / 剪辑 | `ai-storyboard`, `video-directing`, `video-processing-editing` |
| 怎样在 UI 审查中兼顾信息层级、可访问性和风格？ | 视觉 / UI / 设计系统 | `ui-ux-pro-max`, `ux-designer`, `audit-and-fix` |
| 外部 Skill 为什么不能直接安装或执行？ | 工具 / 集成边界 / Agent 元方法 | `skill-vetter`, `skill-creator`, `pua` |

## 使用顺序

1. 以用户任务、产出和风险为条件检索“方法”，不要检索或调用“Skill 名”。
2. 先确认方法卡是否为 `hold-boundary-only`：此类只用于风险识别，不可直接执行。
3. 再确认来源的实时性与权利；事实、指标、平台规则、外部命令和登录流程不从本库直接继承。
4. 最终方案必须服从当前 PAISHU project rules、已选 Owner 与用户最新明确指令。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/zk-skills-methods-20260809`
- Legacy KB: `kb/08-retrieval-guide.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.
