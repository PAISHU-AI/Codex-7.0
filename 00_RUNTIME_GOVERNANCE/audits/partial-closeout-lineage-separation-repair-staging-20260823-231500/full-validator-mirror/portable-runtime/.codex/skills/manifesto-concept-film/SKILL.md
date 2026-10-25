---
name: manifesto-concept-film
description: "Explicit-call only. Turn a supplied viewpoint or brand thesis into an approval-gated manifesto concept-film production package: English VO, 21:9 zero-text visual grammar, symbolic beat map, sound plan, and edit score. Use only when the user explicitly asks for a manifesto/concept film or calls $manifesto-concept-film; do not take over generic video, reference-video copying, Seedance prompting, media generation, or publishing."
---

# 宣言式概念短片

把一个立场或品牌命题编译为可交付给制作团队的概念短片蓝图。成片不是故事、广告、Vlog、MV、微短剧或参考视频复刻；它以一个可复述的定义、一条英文旁白和一组符号化画面立论。

## 边界

- 仅在用户显式调用或明确要求“宣言式概念短片”时使用。
- 只产出创意与制作蓝图，终态为 `production-package-ready`；不要声称已生成关键帧、视频、配音、音乐、剪辑或导出成片。
- 不选择、登录、配置或调用任何媒体供应商；不要处理账号、Voice ID、付费、上传、发布或导出。
- 不写 Seedance 专属语法、`@` 素材别名或参考视频复刻方案。此类工作交给用户显式选择的下游适配器。
- 不把事实、业绩、项目进展、背书或人物声音编造进短片。对可识别人物、声音或素材先确认权利范围。

## 不可违背的成片约束

- 全链路母版为 **21:9、1080p**。不能确认目标工具支持 21:9 时，停止在制作蓝图，不降级为 16:9 或裁切替代。
- 用户沟通用中文；旁白文本用英文。英文旁白定稿与实际录制时长是时间权威。
- 画面与后期画面均为 **零文字**：没有字幕、标题、片尾卡、品牌字标、UI、招牌、标签、水印或可读字母。
- 每个节拍只表达一个明确命题与一个可见动作；拒绝匿名空镜、素材库商务镜头、纯装饰景深和“AI 史诗感”。
- 先定策略与 VO，再定画面、声音和剪辑；不可用画面或音乐替代尚未成立的论点。

## 使用前读取

- 开始策略与事实边界时，读取 [intake-and-claims.md](references/intake-and-claims.md)。
- 写英文旁白与时长账本时，读取 [vo-and-timing.md](references/vo-and-timing.md)。
- 画分镜、关键帧与运动蓝图时，读取 [visual-grammar.md](references/visual-grammar.md)。
- 写声音与剪辑决策表时，读取 [audio-edit-score.md](references/audio-edit-score.md)。
- 用户准备让外部工具执行时，读取 [provider-neutral-handoff.md](references/provider-neutral-handoff.md)。
- 交付前，读取 [qa.md](references/qa.md)。

## 工作流

### 1. 立场解读与策略闸门

先提炼已知事实、叙事惯性、对立项、核心困境、不可替代特长和跨时代特性。创意信息不完整时，不要发一张填空表；在不虚构事实的前提下，先给一个可讨论的策略判断。

输出恰好三条一句话策略，均应是可传播的新定义：

1. 正确且稳妥；
2. 形式做到极致、不可替代；
3. 尖锐、不适但站得住。

每条都要说明其解决的张力。用户确认其中一条前，不写分镜或制作方案。

### 2. Manifesto / VO 闸门

围绕已确认策略，提供三种英文 VO 方向，而非三条平行制作线。方向确认后，只写一条最终 VO，并同时交付：

- `manifesto-vo-en`：短句、可念、定义式；
- `vo-timing-ledger`：每句、停顿、预估时长，以及哪些句需要 2–3 帧蒙太奇；
- `target-duration-range`：依据念白的临时估算，明确实际 VO 录制后会回填。

未经确认，不进入视觉开发。详情见 [vo-and-timing.md](references/vo-and-timing.md)。

### 3. 单轨预制作包

在 VO 锁定后，生成一条而非三条制作路径：

1. `concept-film-brief`
2. `strategy-tension-and-one-line-thesis`
3. `visual-grammar-and-negative-boundaries`
4. `beat-to-image-motion-map`
5. `provider-neutral-keyframe-and-motion-briefs`
6. `sound-design-and-edit-decision-list`

每个节拍都要标明：VO 句、时窗、画面主体与动作、场景、符号化方法、景别、关键帧锚点、运动意图、静默或音乐提示。关键帧阶段结束后暂停，等用户确认视觉系统。

### 4. 运动、声音与剪辑闸门

视觉确认后，补全运动蓝图、声音设计和以 VO 为骨架的剪辑表。运动方案确认后再次暂停；不要假装已经产出媒体文件。实际录制的 VO 时长一旦可得，更新时码并把它作为全片主时钟。

### 5. 适配器交接与 QA

仅当用户另行选择具体执行工具后，输出 [provider-neutral-handoff.md](references/provider-neutral-handoff.md) 定义的交接包。最后按 [qa.md](references/qa.md) 给出 `PASS`、`REVISE` 或 `BLOCKED`，并标明下一步需要的确认或权利材料。

## 交付格式

默认按以下顺序输出，标题可保持中文，VO 与关键帧/运动提示按需要使用英文：

```text
【概念短片 Brief】
【一句话策略】
【已锁定的 Manifesto / VO】
【VO 时长账本】
【视觉语法与禁区】
【节拍—画面—运动映射】
【声音与剪辑决策表】
【供应商中立交接包】
【QA】
```

只在策略和 VO 方向阶段给三案；一旦用户确认，后续全部沿单一路径推进。任何事实、权利、画幅或零文字约束无法满足时，明确阻断原因并停在对应闸门。
