---
title: "国漫 3D 风格分镜提示词 SOP"
source_asset: "02_SOP/guoman-3d-storyboard-prompt-sop"
source_id: "SOP-STORYBOARD-PROMPT-001"
source_status: "review"
source_owner: "PAISHU Content / Creative Owner + Knowledge Base Architect"
vector_publish_status: "staged"
retrieval_policy: "non-retrievable-until-review"
last_reviewed_at: "2026-07-27"
access_tier: "confidential"
language: "zh-CN"
---

# 国漫 3D 风格分镜提示词 SOP

来源资产：`knowledge-retrieval/02_SOP/guoman-3d-storyboard-prompt-sop`

## rag-cards

# RAG Cards

## Card 1: 剧情怎么拆成分镜？

先提炼主体、动作、变化和情绪转折，再拆成 3 到 5 个镜头：建立场景、引入主体、动作推进、情绪定格、结果收束。每个镜头必须承担不同叙事功能。

## Card 2: 单个分镜 prompt 应包含什么？

单镜头 prompt 建议包含 Story beat、Subject、Character continuity、Action、Camera、Composition、Environment、Lighting、Mood、Style lock 和 Negative constraints。

## Card 3: 这个 SOP 能直接生成图片吗？

不能。它只产出提示词结构。静态图生成必须走当前 GPT-Image-2 still-image system；视频或外部平台能力必须另行核验。

## storyboard-prompt-sop

# Storyboard Prompt SOP

## 1. 适用场景

当输入是一句话剧情、短故事、人物动作或广告情节，需要转成风格化 3D 分镜提示词时使用。

本 SOP 只产出提示词结构。它不直接生成图片或视频；如需静态图，必须进入当前 GPT-Image-2 still-image system。

## 2. 输入要求

最小输入：

- 故事一句话。
- 主角或主体。
- 场景。
- 情绪方向。
- 目标画面数量。

增强输入：

- 角色外观。
- 时间与环境。
- 镜头风格。
- 风格参考。
- 禁止元素。
- 输出用途。

## 3. 工作流

### 3.1 提炼戏剧动作

把剧情拆成：

- 主体是谁。
- 主体想做什么。
- 遇到什么变化。
- 情绪从哪里到哪里。
- 画面要表达的核心瞬间是什么。

如果剧情没有转折，先补一个视觉动作，而不是堆形容词。

### 3.2 锁定风格

风格字段包括：

- 画面类型：3D 动画、电影感、国风幻想、写实动画等。
- 角色连续性：服装、发型、年龄段、关键道具。
- 材质：皮肤、布料、金属、烟雾、水、光效。
- 色彩：主色、辅色、氛围色。
- 画面禁区：水印、文字、畸形肢体、风格冲突、过度写实或过度卡通。

### 3.3 拆分镜头

常用 3 到 5 镜头：

1. 建立场景：交代世界、位置和氛围。
2. 引入主体：展示角色状态和动作起点。
3. 动作推进：表现冲突、移动或关键选择。
4. 情绪定格：强化表情、姿态和光影。
5. 结果镜头：给出视觉收束或悬念。

镜头不宜只是角度变化，必须承载叙事变化。

### 3.4 单镜头 prompt 字段

每个镜头写成以下结构：

- Shot ID。
- Story beat。
- Subject。
- Character continuity。
- Action。
- Camera。
- Composition。
- Environment。
- Lighting。
- Mood。
- Style lock。
- Negative constraints。

### 3.5 QA

检查：

- 角色是否一致。
- 动作是否能被画面表达。
- 每个镜头是否有不同叙事功能。
- 风格词是否自相矛盾。
- 是否含未授权 IP、真实人物或敏感项目语境。
- 是否误把外部平台参数当成当前事实。

## 4. 输出模板

```text
Storyboard Brief
- Story:
- Style lock:
- Character continuity:
- Output count:
- Global negative constraints:

Shot 01
- Story beat:
- Prompt:
- QA note:

Shot 02
- Story beat:
- Prompt:
- QA note:

Shot 03
- Story beat:
- Prompt:
- QA note:
```

## 5. 使用边界

如果用于静态图：进入当前 GPT-Image-2 still-image system。

如果用于视频：必须另行确认视频平台、时长、参考图、首尾帧、音频和字幕能力。

如果用于商业素材：必须先完成内容策略和文案，不要直接从剧情生成画面。
