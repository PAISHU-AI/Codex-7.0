---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-LONG-IMAGE-PROMPT-SOP-3528B130F545"
knowledge_id: "KB-61-STRUCTURED-LONG-IMAGE-MARKETING-PROMPT-FRAMEWORK-LONG-IMAGE-PROMPT-SOP-3528B130F545"
title: "结构化长图营销提示词 SOP"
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
tags: ["长图营销", "Segment", "结构化提示词", "视觉一致性", "内容生产SOP", "详情页", "JD-61", "confidential", "待复核"]
supersedes: "10_知识文档_KB/long-image-prompt-sop-3528b130f545__20260930.md"
superseded_by: null
---

# 结构化长图营销提示词 SOP

## Applicable scope

- Proposed mapping: `60-AI能力层/61-提示词资产/structured-long-image-marketing-prompt-framework`
- 已在用户授权范围内开展本地最小必要风险定位与脱敏整理；既有安全 hold 不解除，review 状态、访问级别及对外再用限制保持；public 标记不构成公开或再用许可。局部凭据不读取或输出，未知权利和事实不作正面认定。
- 当前访问级别为 `confidential`。机密资料仅按现有权限在本地管理，禁止由本条外层整理推定正文可外送。
- 来源日期当前为 `null`；空值保持未知，不用采集、转换、文件生成或修改日期补造来源日期。
- `review_due_at=2026-09-17` 仅为复核期限，到期表示待复核，不直接判为失效；`last_verified_at=null` 不因外层整理而刷新。
- 对正文的后续处理须依据该 ID 的既有风险、访问和来源证据；本条说明不放宽原有权限，不增加事实结论或授权。

## Core knowledge

### 本地有界审阅记录

长图先锁全局视觉再拆传播任务；段数和生成参数为方法建议，不构成当前模型能力。

- 本次只核对本地正文结构、风险位置及上述有界摘要，未完成整文事实、时效性或权利核验。
- 已去标识 0 处确认的联系字段；模糊残片及其他未确认风险继续保留核查，不宣称全文匿名。
- 既有安全 hold、review 状态和访问级别保持；本地可读不等于公开或再用许可。
- 来源和完整历史版本保留；last_verified_at 不刷新。


# 结构化长图营销提示词 SOP

## Read When

当你需要把一个营销内容、产品详情页、知识产品销售页、课程页或服务说明页拆成多个可拼接图像 Segment，并要求主体、风格、字体、颜色和叙事节奏保持一致时读取。

## Owner

PAISHU 内容生产负责人 + 多媒体负责人。

## Update Trigger

长图生成流程、Segment 字段、视觉一致性标准、平台能力、版权边界或输出验收标准变化时更新。

## Validation

每次使用前确认：目标平台/模型能力是当次核验结果；所有产品事实和宣传承诺都有来源；生成图像路径符合当前 PAISHU GPT-Image-2 still-image 系统或已明确标记为外部平台 `待审核`。

## 核心定义

结构化长图营销提示词，是把一张长图拆成多个可独立生成、可无缝拼接、可单独复用的 Segment，并用统一的视觉锁定规则控制主体、色彩、字体、构图、CTA 和叙事顺序。

元数据：{id: SOP-LONG-IMAGE-PROMPT-001 | owner: PAISHU | status: review | source: AIEXP-20260727-CONV-0211 | tier: confidential}

## 触发条件

当任务同时满足以下条件时启动本 SOP：

- 目标是营销长图、详情页、系列图或图文销售页。
- 内容需要拆成多个 Segment。
- Segment 之间必须保持主体、风格、字体、颜色或拼接连续性。
- 需要先输出结构化提示词/设计说明，再进入图像生成或人工设计。

## 适用场景

- 产品详情页、课程介绍页、服务销售页、知识产品长图。
- 小红书、朋友圈、私域、落地页或电商详情页的长图拆段。
- 需要“每张图能单独发，又能拼成一套完整详情页”的视觉内容。
- 需要先规划完整内容，再逐段生成或人工设计的工作流。

## 不适用场景

- 只需要一张单图海报，不需要 Segment 拼接。
- 产品事实、价格、承诺、效果数据没有来源。
- 需要实时核验外部平台能力，但尚未核验。
- 用户要求直接生成图片；此时应转交当前注册的 GPT-Image-2 垂直工作流，而不是把本 SOP 当作生成器。

## 输入材料

1. 营销目标：转化、说明、种草、招募、成交、复购或教育。
2. 目标受众：谁在看、处于什么购买阶段、最大疑虑是什么。
3. 产品/服务事实：名称、核心卖点、机制、证据、限制、合规边界。
4. 视觉基准：主体、品牌色、风格关键词、字体倾向、画面比例。
5. Segment 计划：预计 4-8 段；每段有单独目标。
6. 输出载体：长图、详情页、系列图或图文混排。

缺任何事实材料时，标 `【待补充】`，不得替用户编造。

## 标准流程

### Step 1：锁定全局视觉规则

建立全局视觉锁，至少包括：

- 主体锁：主产品、人物、角色或核心视觉物必须统一。
- 色彩锁：主色、辅助色、背景色和强调色统一。
- 字体锁：中文/英文风格、字号层级和加粗规则统一。
- 构图锁：边距、留白、主视觉位置、标题区、CTA 区统一。
- 材质/光影锁：摄影感、插画感、3D 感或界面感一致。

检查点：任何 Segment 单独看都像同一套品牌资产。

### Step 2：拆 Segment 叙事

每个 Segment 只解决一个传播任务，推荐顺序：

1. 封面/利益钩子：一句话让用户停下。
2. 痛点/场景：证明用户为什么需要。
3. 方案/机制：说明产品如何解决。
4. 证据/对比：展示理由、结果或差异。
5. 细节/步骤：拆解使用方式、课程结构或服务流程。
6. CTA/转化：明确下一步动作。

检查点：同级 Segment 数量控制在 4-8 个；超过 8 个应拆成两套长图。

### Step 3：为每个 Segment 写结构字段

每个 Segment 至少包含：

- `segment_id`：唯一编号。
- `role`：该段承担的营销任务。
- `headline`：主标题，不超过一屏可读范围。
- `copy_points`：正文要点，控制在 3-5 条。
- `visual_subject`：画面主体。
- `composition`：构图、视角、主体位置。
- `background`：背景、场景、空间层级。
- `style_lock`：继承全局风格的规则。
- `continuity_reference`：与前一段/后一段保持一致的元素。
- `text_area`：文字安全区和排版规则。
- `cta`：可选转化动作。
- `negative_constraints`：禁止项，例如风格漂移、字体变化、主体变形、信息过载。

检查点：字段自包含；单独取出一个 Segment 也能执行。

### Step 4：用完整结构承载连续生成逻辑

不要把提示词拆成多个互相丢失上下文的零散 prompt。正确做法是在一个完整结构里写清：

- 全局视觉规则。
- 所有 Segment 的目标和字段。
- Segment 之间的连续性规则。
- “后一段参考前一段实际生成结果”的执行说明。
- 拼接验收标准。

检查点：操作者拿到一个完整结构，就知道每一段怎么生成、怎么复核、怎么拼接。

### Step 5：逐段执行与回看修正

执行时可以逐段生成，但每次生成后要回看：

1. 当前 Segment 是否满足本段目标。
2. 主体、色彩、字体、构图是否与前段一致。
3. 上下边缘是否适合拼接。
4. CTA、标题和正文是否在安全区。
5. 是否需要把前一段生成结果作为下一段参考。

If 当前段风格漂移 Then 先修复当前段，再进入下一段。  
If 当前段信息过多 Then 拆分为两个 Segment 或删掉低优先级文案。  
If 拼接边缘不连续 Then 调整背景、留白、过渡元素或裁切策略。

### Step 6：整图验收

长图完成后按 7 项验收：

- 单段可读：每段独立成立。
- 整体连贯：从痛点到方案到 CTA 顺序清楚。
- 视觉一致：主体、色彩、字体、构图稳定。
- 拼接自然：上下段边缘无明显断裂。
- 文案克制：每段只有一个重点。
- 事实可证：所有产品事实、数字和承诺有来源。
- 合规可控：无绝对化承诺、无未经授权素材、无平台禁用表达。

终止条件：所有 Segment 通过单段验收和整图验收，并已记录来源与版本。

## 输出模板

```json
{
  "project_goal": "【待补充】",
  "audience": "【待补充】",
  "global_visual_lock": {
    "subject": "【待补充】",
    "colors": "【待补充】",
    "typography": "【待补充】",
    "composition_rules": "【待补充】",
    "negative_constraints": ["style drift", "subject inconsistency", "text overload"]
  },
  "segments": [
    {
      "segment_id": "S01",
      "role": "cover_hook",
      "headline": "【待补充】",
      "copy_points": ["【待补充】"],
      "visual_subject": "【待补充】",
      "composition": "【待补充】",
      "background": "【待补充】",
      "continuity_reference": "inherits global_visual_lock",
      "text_area": "safe readable area",
      "cta": "optional",
      "negative_constraints": ["do not change subject", "do not change typography"]
    }
  ],
  "sequential_execution_rule": "Generate or design segment by segment; after each segment, use the accepted result as continuity reference for the next segment.",
  "stitching_acceptance": ["consistent subject", "consistent color", "natural edge transition", "readable copy"]
}
```

## 示例：课程销售长图

场景：一个 AI 训练营销售长图。

- S01：封面钩子，讲清训练营结果。
- S02：痛点场景，展示学习者常见卡点。
- S03：方法框架，展示课程路径。
- S04：训练机制，说明练习、反馈和作业。
- S05：成果证明，放学员作品或脱敏案例。
- S06：报名 CTA，明确行动和注意事项。

该示例只演示结构，不代表任何真实课程事实。

## 常见错误

- 一次写 20 个 Segment，导致视觉和叙事都失控。
- 每段都换风格，长图拼接后像素材拼盘。
- 在 JSON 里只写画面，不写文字安全区和 CTA。
- 把外部平台能力写成永久事实。
- 把未经核验的销售承诺写进画面。

## 复审清单

- `【待补充】` 是否已补齐？
- 外部平台或模型能力是否当次核验？
- 是否符合当前 PAISHU 图片生成路径？
- 是否有版权、肖像、商标或素材授权风险？
- 是否需要拆成更小的 SOP、案例或模板？

## Evidence and source mapping

- Legacy KB: `kb/long-image-prompt-sop.md`
- Candidate source: `SRC-20260917-001-01, SRC-20260917-001-02` at `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but it remains review/pending_review/confidential and is local-only.

## Usage boundary

- Use only for authorized local review. Do not publish, retrieve as active, or send this confidential content to a provider/vector/runtime.

## Review record

- 2026-09-30：完成本地有界正文核查、已确认联系字段去标识及阅读权限边界修正；既有安全 hold 和对外再用限制保持。

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:2f16abf6bcee778c269f288ca60d659427f97502a5a844fbb938cf10af8cdf69 freshness_status=pending_review supersedes=10_知识文档_KB/long-image-prompt-sop-3528b130f545__20260930.md superseded_by=none -->
