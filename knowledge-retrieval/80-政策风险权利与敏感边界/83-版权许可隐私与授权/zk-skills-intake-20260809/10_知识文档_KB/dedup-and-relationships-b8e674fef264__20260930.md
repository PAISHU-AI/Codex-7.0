---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264"
knowledge_id: "KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264"
title: "去重与关系账本"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["judgment", "action"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-0001", "SRC-20260917-001-0002", "SRC-20260917-001-0003", "SRC-20260917-001-0004"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["外部Skill审查", "来源治理", "权利边界", "风险矩阵", "去重账本", "JD-83", "internal", "待复核"]
supersedes: "10_知识文档_KB/dedup-and-relationships-b8e674fef264__20260917.md"
superseded_by: null
---

# 去重与关系账本

## Applicable scope

- 登记主题：《去重与关系账本》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# 去重与关系账本

## Read When

当要更新来源、避免方法卡重复、或判断新来源应 merge / delta / hold 时读取。

## Owner

PAISHU CDO + Knowledge Base Architect。

## Update Trigger

来源哈希、文本相似/重复关系或现有 PAISHU 知识资产覆盖改变。

## Validation

字节级重复组由同一次 ZIP 扫描得出；方法层合并保持所有来源 ID 可追溯。

## 字节级跨归档重复

- D01 · `sha256:08eba9e83e405e0c…`：`ai-storyboard.zip` → `ai-storyboard/references/visual-language.md`；`storyboard-creation.zip` → `ai-storyboard/references/visual-language.md`
- D02 · `sha256:21e8d445b6a8025d…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-sharp-edges.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-sharp-edges.md`
- D03 · `sha256:2f165bc340b5e374…`：`ai-storyboard.zip` → `ai-storyboard/references/image-to-storyboard.md`；`storyboard-creation.zip` → `ai-storyboard/references/image-to-storyboard.md`
- D04 · `sha256:75ee72648b1191f5…`：`ai-storyboard.zip` → `ai-storyboard/references/composite-image-guide.md`；`storyboard-creation.zip` → `ai-storyboard/references/composite-image-guide.md`
- D05 · `sha256:7653f0a2f60f6d04…`：`critique.zip` → `critique/reference/cognitive-load.md`；`impeccable.zip` → `impeccable/reference/cognitive-load.md`
- D06 · `sha256:76f6672ab80e3208…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-patterns.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-patterns.md`
- D07 · `sha256:ad5807301cae2846…`：`ai-storyboard.zip` → `ai-storyboard/references/video-prompt-guide.md`；`storyboard-creation.zip` → `ai-storyboard/references/video-prompt-guide.md`
- D08 · `sha256:bc0993d3a7b6f619…`：`ai-storyboard.zip` → `ai-storyboard/references/character-scene-design.md`；`storyboard-creation.zip` → `ai-storyboard/references/character-scene-design.md`
- D09 · `sha256:c047724521f6f73e…`：`critique.zip` → `critique/reference/heuristics-scoring.md`；`impeccable.zip` → `impeccable/reference/heuristics-scoring.md`
- D10 · `sha256:c06060f5fbe7463e…`：`ai-storyboard.zip` → `ai-storyboard/references/cinematography-techniques.md`；`storyboard-creation.zip` → `ai-storyboard/references/cinematography-techniques.md`
- D11 · `sha256:c493df4615a167b0…`：`ai-storyboard.zip` → `ai-storyboard/references/scene-templates.md`；`storyboard-creation.zip` → `ai-storyboard/references/scene-templates.md`
- D12 · `sha256:cac02b735eee6941…`：`critique.zip` → `critique/reference/personas.md`；`impeccable.zip` → `impeccable/reference/personas.md`
- D13 · `sha256:dda0752731e204ae…`：`ai-storyboard.zip` → `ai-storyboard/references/storyboard-methodology.md`；`storyboard-creation.zip` → `ai-storyboard/references/storyboard-methodology.md`
- D14 · `sha256:fe283def177a721e…`：`ai-storyboard.zip` → `ai-storyboard/references/directing-validations.md`；`storyboard-creation.zip` → `ai-storyboard/references/directing-validations.md`

## 方法层合并规则

- `ai-storyboard.zip` 与 `storyboard-creation.zip`：保留为同一分镜方法核的两个来源，避免重复正文。
- 电商渲染族（`ecom-amazon-baby-care-pdp-renderer.zip`, `ecom-jd-consumer-electronics-selling-point-renderer.zip`, `ecom-taobao-tmall-haircare-hero-renderer.zip`, `ecom-taobao-tmall-skincare-hero-renderer.zip`, `ecom-xiaohongshu-shop-cosmetics-hero-renderer.zip`, `ecom-xiaohongshu-shop-pet-care-campaign-renderer.zip`）：归入同一“商品事实 → 图组规划 → 渠道/品类参数”方法核，保留渠道×品类差异为参数卡。
- `humanizer*`、`copy-editing`、`copywriting`、`polish`：只形成“语言质量检查”方法核，排除风格模仿和规避检测主张。
- PM 四件套：作为“拆解 → 比较 → 设计审查 → 分析报告”的评审矩阵，而不是四份独立结论。
- 高风险来源：仅保留边界卡，不与任何执行型方法合并。

## 与现有 PAISHU 资产的关系

- 分镜/视频：补充 `knowledge-retrieval/06_RESEARCH/ai-visual-storyboarding-knowledge-system/` 与 `knowledge-retrieval/02_SOP/video-generation-prompt-director-framework/`。
- 视觉与电商图组：补充 `knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production/` 和长图/视觉 SOP；不能覆盖 GPT-Image-2 生成治理。
- 写作/内容：补充既有 `writing-skills` 等资产，不覆盖 PAISHU 内容风格与事实边界。
- Agent/Skill 元方法：补充现有治理审查资产，不构成 runtime Skill 或安装决定。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy asset: `10_GOVERNANCE/zk-skills-intake-20260809`
- Legacy KB: `kb/dedup-and-relationships.md`
- Typed source IDs: `SRC-20260917-001-0001, SRC-20260917-001-0002, SRC-20260917-001-0003, SRC-20260917-001-0004`

## Conflicts, uncertainty, and missing information

- Mechanically preserved content; applicability and factual currency remain pending review.

## Usage boundary

- No provider, vector, runtime, or CURRENT_SELECTION action is authorized.

## Review record

- Generated `2026-09-17`; `last_verified_at` remains null.

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55 freshness_status=pending_review supersedes=10_知识文档_KB/dedup-and-relationships-b8e674fef264__20260917.md superseded_by=none -->
