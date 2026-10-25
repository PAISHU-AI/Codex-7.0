---
title: "AIGC视觉生产：工作流与质检"
source_asset: "09_RAG_MATERIALS/aigc-visual-production"
source_id: "aigc-visual-production"
source_status: "active"
source_owner: "PAISHU Knowledge Base Architect"
vector_publish_status: "active"
retrieval_policy: "active-default-retrieval"
last_reviewed_at: "2026-07-10"
access_tier: "internal"
language: "zh-CN"
---

# AIGC视觉生产：工作流与质检

来源资产：`knowledge-retrieval/09_RAG_MATERIALS/aigc-visual-production`

## troubleshooting

# AIGC 视觉常见失败定位

| 症状 | 优先检查 | 修正方向 |
|---|---|---|
| 人物换脸或换装 | 主体锚点与负向约束 | 固定可辨识特征，只改一个变量组 |
| 运镜像机械直推 | 空间纵深与主运动轴 | 补起止点、转折节点和速度变化 |
| 首尾帧断裂 | 关键帧关系 | 先统一景别、光向和主体位置 |
| 画面出现引导线/文字 | 图像编辑与视频提示词 | 在输入和输出两侧明确“标注不得出现在成片” |
| 风格漂移 | 色彩、光线、镜头锚点 | 减少风格形容词，保留可观察参数 |
| 成片信息不清 | 目标与镜头数量 | 每条片段只服务一个叙事或转化目标 |

## workflow

# AIGC 视觉工作流

1. 构思：明确受众、用途、叙事目标、画幅与视觉锚点。
2. 生图：固定主体、构图、光线、色彩和负向约束，先获得关键帧静态基准。
3. 图转视频桥接：选择首尾帧、关键帧序列与主运动轴；明确允许变化项。
4. 生视频：写出时间推进、镜头运动、声音/节奏、负向约束与验收标准。

| 交接 | 必带信息 |
|---|---|
| 构思 → 生图 | 视觉锚点、主体约束、画幅、用途 |
| 生图 → 桥接 | 已验收关键帧、景别/空间、允许变化项 |
| 桥接 → 生视频 | 起止帧、路径或主运动轴、节奏、声音意图 |
| 生视频 → 质检 | 成片、提示词版本、失败现象、下一轮单变量假设 |

一轮任务只允许改变一个变量组。主体、服饰、光线、空间、镜头语言至少保留四项，才可判断某一调整是否有效。
