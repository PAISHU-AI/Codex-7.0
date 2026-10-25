---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0"
knowledge_id: "KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0"
title: "AIGC 视觉常见失败定位"
version: "1.0"
status: "active"
freshness_status: "current"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/troubleshooting.md"
source_date: null
effective_from: null
generated_at: "2026-09-17"
updated_at: "2026-09-23"
last_verified_at: "2026-09-23"
last_reviewed: "2026-09-23"
review_due_at: "2027-03-23"
effective_until: null
tags: ["JD-65", "internal", "已核验"]
supersedes: null
superseded_by: null
---

# AIGC 视觉常见失败定位

## Applicable scope

- Proposed mapping: `60-AI能力层/65-AI工作流与智能体协作/aigc-visual-production`
- Source and applicability reviewed and accepted by knowledge-base owner PAISHU on `2026-09-23`; source date remains `null` where the original states no date.

## Core knowledge

# AIGC 视觉常见失败定位

| 症状 | 优先检查 | 修正方向 |
|---|---|---|
| 人物换脸或换装 | 主体锚点与负向约束 | 固定可辨识特征，只改一个变量组 |
| 运镜像机械直推 | 空间纵深与主运动轴 | 补起止点、转折节点和速度变化 |
| 首尾帧断裂 | 关键帧关系 | 先统一景别、光向和主体位置 |
| 画面出现引导线/文字 | 图像编辑与视频提示词 | 在输入和输出两侧明确“标注不得出现在成片” |
| 风格漂移 | 色彩、光线、镜头锚点 | 减少风格形容词，保留可观察参数 |
| 成片信息不清 | 目标与镜头数量 | 每条片段只服务一个叙事或转化目标 |

## Evidence and source mapping

- Legacy KB: `kb/troubleshooting.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/legacy_knowledge_artifact/kb/troubleshooting.md`

## Conflicts, uncertainty, and missing information

- Current governed source knowledge accepted by PAISHU on `2026-09-23`; vector publication remains separately authorization-bound.

## Usage boundary

- Treat this document as current governed source knowledge; provider/vector/runtime publication requires separate authorization.

## Review record

- PAISHU source and applicability review completed on `2026-09-23`; registered source bytes remain preserved.
