---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-STORYBOARD-PROMPT-SOP-8ED5E0EF8C87"
knowledge_id: "KB-65-GUOMAN-3D-STORYBOARD-PROMPT-SOP-STORYBOARD-PROMPT-SOP-8ED5E0EF8C87"
title: "Storyboard Prompt SOP"
version: "1.3"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["action", "judgment"]
owner: "PAISHU"
access_tier: "confidential"
source_ids: ["SRC-20260917-001-01", "SRC-20260917-001-02"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: "2026-07-27"
review_due_at: "2026-09-17"
effective_until: null
tags: ["分镜", "视觉叙事", "提示词", "3D风格", "镜头语言", "JD-65", "confidential", "待复核"]
supersedes: "10_知识文档_KB/storyboard-prompt-sop-8ed5e0ef8c87__20260930.md"
superseded_by: null
---

# Storyboard Prompt SOP

## Applicable scope

- Proposed mapping: `60-AI能力层/65-AI工作流与智能体协作/guoman-3d-storyboard-prompt-sop`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

故事动作转为分镜字段及连续性检查；只提供提示词结构，不授予生成工具执行权限。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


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

## Evidence and source mapping

- Legacy KB: `kb/storyboard-prompt-sop.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:aece06dbb366d8391b19dbf94121459c360d7461130d0583172356b4d4065da3 freshness_status=pending_review supersedes=10_知识文档_KB/storyboard-prompt-sop-8ed5e0ef8c87__20260930.md superseded_by=none -->
