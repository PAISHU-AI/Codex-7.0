---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-72-ZK-SKILLS-METHODS-20260809-04-COMMERCE-VISUAL-DELIVERY-CA0907BE8C8A"
knowledge_id: "KB-72-ZK-SKILLS-METHODS-20260809-04-COMMERCE-VISUAL-DELIVERY-CA0907BE8C8A"
title: "电商视觉交付方法卡"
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

# 电商视觉交付方法卡

## Applicable scope

- Exception migration candidate; current selection is not changed.

## Core knowledge

# 电商视觉交付方法卡

## Read When

当任务需要商品事实到详情页、卖点图组与渠道规格的交付框架。时读取；先根据用户目标与现有 PAISHU 规则选择小范围方法，不因来源包名称自动触发。

## Owner

PAISHU CDO + 对应领域 Owner。

## Update Trigger

本分面来源发生哈希变化、相关方法被证伪、或当前 PAISHU 规则改变。

## Validation

每张卡的来源 ID 可在 `../source/source-index.md` 与治理映射中追溯；实际应用前核验实时事实与权限。

## 方法核

把商品事实、受众任务、卖点证据、画面模块与渠道规格分层；渠道或品类只改变参数，不改变事实校验和合规边界。

### ecom-amazon-baby-care-pdp-renderer（ZK-026）

- 来源：`ecom-amazon-baby-care-pdp-renderer.zip` → `ecom-amazon-baby-care-pdp-renderer/SKILL.md`；归档指纹 `sha256:1466952cbea39191…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-jd-consumer-electronics-selling-point-renderer（ZK-027）

- 来源：`ecom-jd-consumer-electronics-selling-point-renderer.zip` → `ecom-jd-consumer-electronics-selling-point-renderer/SKILL.md`；归档指纹 `sha256:275f1fead91d8451…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-taobao-tmall-haircare-hero-renderer（ZK-028）

- 来源：`ecom-taobao-tmall-haircare-hero-renderer.zip` → `ecom-taobao-tmall-haircare-hero-renderer/SKILL.md`；归档指纹 `sha256:d4bf6b2886acf9a8…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-taobao-tmall-skincare-hero-renderer（ZK-029）

- 来源：`ecom-taobao-tmall-skincare-hero-renderer.zip` → `ecom-taobao-tmall-skincare-hero-renderer/SKILL.md`；归档指纹 `sha256:b42c3fdc6c054356…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-xiaohongshu-shop-cosmetics-hero-renderer（ZK-030）

- 来源：`ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip` → `ecom-xiaohongshu-shop-cosmetics-hero-renderer/SKILL.md`；归档指纹 `sha256:6dc107aaac623201…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### ecom-xiaohongshu-shop-pet-care-campaign-renderer（ZK-031）

- 来源：`ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip` → `ecom-xiaohongshu-shop-pet-care-campaign-renderer/SKILL.md`；归档指纹 `sha256:373dfd151e84ca0c…`；处置 `merge-into-method-core`。
- 结构统计：frontmatter=是；标题层级=14；流程/验证类结构信号=1。
- PAISHU 重述方法：将渠道×品类差异收敛为参数卡：商品事实、受众任务、卖点、画面模块和规格应分别确认，不能把渲染模板当成事实来源。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

### image2-ecommerce-detail-pages（ZK-042）

- 来源：`image2-ecommerce-detail-pages.zip` → `image2-ecommerce-detail-pages/SKILL.md`；归档指纹 `sha256:e6b8bd5055a505ce…`；处置 `keep-method-delta`。
- 结构统计：frontmatter=是；标题层级=11；流程/验证类结构信号=0。
- PAISHU 重述方法：从商品事实、目标人群、卖点证据到模块化详情页叙事；事实缺口必须显式标待补充。
- 关联现有资产：`knowledge-retrieval/02_SOP/structured-long-image-marketing-prompt-framework/`、`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/`。
- 使用边界：来源中的平台、品牌、实时数据、工具命令、第三方素材和效果主张必须在实际任务中重新核验；本卡不构成执行授权。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `06_RESEARCH/zk-skills-methods-20260809`
- Legacy KB: `kb/04-commerce-visual-delivery.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.
