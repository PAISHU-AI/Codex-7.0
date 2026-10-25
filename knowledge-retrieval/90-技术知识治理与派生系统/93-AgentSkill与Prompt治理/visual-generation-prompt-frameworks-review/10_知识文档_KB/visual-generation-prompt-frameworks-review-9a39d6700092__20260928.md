---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-93-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-9A39D6700092"
knowledge_id: "KB-93-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-VISUAL-GENERATION-PROMPT-FRAMEWORKS-REVIEW-9A39D6700092"
title: "Visual Generation Prompt Frameworks Review"
version: "1.1"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-28"
updated_at: "2026-09-28"
last_verified_at: null
last_reviewed: "2026-07-28"
review_due_at: "2026-09-17"
effective_until: null
tags: ["视觉生成", "分镜", "视频转场", "Prompt治理", "版权边界", "JD-93", "confidential", "待复核"]
supersedes: "10_知识文档_KB/visual-generation-prompt-frameworks-review-9a39d6700092__20260917.md"
superseded_by: null
---

# Visual Generation Prompt Frameworks Review

## Applicable scope

- Proposed mapping: `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/visual-generation-prompt-frameworks-review`
- Mechanical candidate conversion only; owner review and acceptance are pending.

## Core knowledge

# Visual Generation Prompt Frameworks Review

## 1. 合并结论

这些旧候选都属于视觉生成 prompt 系统，不应分别变成多个 runtime 规则。可复用价值在于：镜头/分镜结构、转场逻辑、视觉风格锁、连续性 QA 和多 Agent 工作流边界。

## 2. 可吸收模块

- 分镜字段：故事节拍、主体、动作、镜头、构图、光影、负面约束。
- 视频转场字段：首帧、尾帧、运动桥、材质变化、节奏。
- 电影感绘画字段：景别、色彩、光源、镜头质感。
- 漫画工作流字段：故事改编、角色设定、页面结构、分镜 prompt。

## 3. 必须拒绝或复核

- 直接模仿在世艺术家或受保护作品风格。
- 把外部平台参数当作当前事实。
- 直接生成未授权角色 IP。
- 让 prompt 系统绕过 GPT-Image-2 still-image governance。
- 让多 Agent 工作流自动创建 Agent 或 Skill。

## 4. 使用建议

优先把稳定字段并入现有视觉 SOP 或研究资产。只有当某一方向高频复用且边界清晰时，才考虑新建独立 Skill 候选。

## Evidence and source mapping

- Legacy KB: `kb/visual-generation-prompt-frameworks-review.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:9c28dcce08a94b7d760b9edd1a3b542a5be8fcb0e994eeb754c69ccef4e5978a freshness_status=pending_review supersedes=10_知识文档_KB/visual-generation-prompt-frameworks-review-9a39d6700092__20260917.md superseded_by=none -->
