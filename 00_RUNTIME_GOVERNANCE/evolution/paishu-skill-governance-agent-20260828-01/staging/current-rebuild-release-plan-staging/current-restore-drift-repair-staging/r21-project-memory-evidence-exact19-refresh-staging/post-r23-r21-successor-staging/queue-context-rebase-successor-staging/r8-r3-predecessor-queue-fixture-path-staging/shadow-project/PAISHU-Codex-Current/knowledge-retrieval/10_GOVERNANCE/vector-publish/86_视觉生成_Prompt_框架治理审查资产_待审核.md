---
title: "视觉生成 Prompt 框架治理审查资产"
source_asset: "10_GOVERNANCE/visual-generation-prompt-frameworks-review"
source_id: "GOV-VISUAL-GENERATION-PROMPT-FRAMEWORKS-001"
source_status: "review"
source_owner: "PAISHU Content / Creative Owner + Rule Governor + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-28"
access_tier: "confidential"
language: "zh-CN"
---

# 视觉生成 Prompt 框架治理审查资产

来源资产：`knowledge-retrieval/10_GOVERNANCE/visual-generation-prompt-frameworks-review`

## visual-generation-prompt-frameworks-review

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
