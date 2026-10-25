# Example - 🎞️ Deck 创建全流程示例

> 端到端范例:从用户模糊需求到最终交付 PPTX 的完整流程。

---

## 场景

**用户消息**:
> 帮我做一个 10 页左右的融资路演 deck,B 轮,AI 产品方向。

---

## Step 1:ASK 阶段

```
我来帮你做融资路演 deck。在开工前有几个问题:

1. 设计上下文
   - 有已有的品牌资源吗?(logo / 字体 / 色彩)
   - 有参考你喜欢的其它路演 deck 吗?
   - 需要遵守特定机构的模板要求吗?

2. 内容范围
   - Problem / Solution / Traction / Team / Market / Financials 哪些必讲?
   - 每部分内容你来提供,还是我按标准结构设计占位?
   - 有具体数据要突出吗(MRR / ARR / 用户数 / 融资额)?

3. 产出形态
   - 最终是要 HTML deck 浏览器放映,还是要可编辑 PPTX 发给 VC?
   - 中文 / 英文?

4. Tone
   - 速率感(快速增长) / 专业稳重 / 创新前沿 / 接地气实干?
   - Speaker notes 要不要?(我可以起草讲稿脚本)

5. 变体
   - 要几个视觉方向对比,还是锁定一个方向做到完?
```

**用户回复**(假设):
- 没品牌资源,参考 Linear / Notion 那种克制风
- Problem + Solution + Traction + Team + Ask 五个 section,10 张
- Traction 要突出 MoM 增长率
- 最终导出 editable PPTX 发 VC
- 中文
- 速率感 + 专业
- 加 speaker notes
- 锁定一个方向

---

## Step 2:EXPLORE 阶段

**没有 UI kit → 明确进入 E07 frontend-design 设定方向**

视觉 DNA 决策:
- 受 Linear / Notion 影响 = "Quiet luxury" / "Minimal editorial" 坐标系
- 字体:Heading 用 `Instrument Serif`(有温度但专业),Body 用 `Inter`(妥协之选,因为中文 fallback 需要)
- 色彩:
  - Background: `#FAFAF7`(暖中性,非纯白)
  - Text: `#1A1A1A`(不是纯黑,少一点刺)
  - Accent: oklch(0.55 0.20 260)(深蓝紫,克制)
  - Section starter: 反色 dark bg `#111111`,text `#FAFAF7`
- 层级:hero 96px / h1 56px / h2 32px / body 20px(1920×1080 下 20px 是底线)
- 间距:8 / 16 / 32 / 64 / 128 px
- 圆角:4px(克制) / 0(硬朗)
- 阴影:无(干净不做作)
- Layout 模式:
  - Section A: 左对齐大字 + 右侧留白
  - Section B: 居中 quote 样式
  - Section C: 数据 dashboard 风(传递 Traction)

---

## Step 3:PLAN 阶段

先给用户看文件顶部注释骨架:

```html
<!DOCTYPE html>
<html>
<head>
<!--
=== B轮融资路演 Deck · 设计决策 ===

方向:Minimal editorial + Quiet luxury(参考 Linear / Notion)
意图:速率感来自节奏(section 色彩反差)、专业来自克制(字体 + 留白)
字体:Instrument Serif(heading)+ Inter(body)
色彩:#FAFAF7 / #111111 / #1A1A1A + 深蓝紫 accent
Layout:左对齐大字 / 居中 quote / 数据 dashboard 三种交替

Slide 结构:
01 Title          ← 公司名 + tagline + 融资轮次
02 Problem        ← 现状痛点,数据支撑
03 Solution       ← 产品核心价值,克制描述
04 Product Demo   ← 实际产品 UI(placeholder 等你提供截图)
05 Traction Intro ← Section starter,dark bg
06 Metrics        ← MoM 增长数据 dashboard
07 Market Size    ← TAM/SAM/SOM
08 Team           ← 核心成员
09 Ask Intro      ← Section starter,dark bg
10 Ask            ← 融资额 + 用途 + 里程碑

Speaker notes 已 draft,每张 60-120 秒讲稿。

—————————————————————————————
-->
...
```

用户看到后可能调整("第 4 张产品 demo 我先不放,改成价值主张展开"),这时候调整结构更便宜。

---

## Step 4:BUILD 阶段

### 4.1 用 deck_stage.js starter

```html
<script src="deck_stage.js"></script>

<deck-stage>
  <section data-screen-label="01 Title">
    <!-- 标题页 -->
  </section>
  ...
</deck-stage>
```

### 4.2 CSS Variables 系统

```css
:root {
  --color-bg: #FAFAF7;
  --color-bg-inverse: #111111;
  --color-text: #1A1A1A;
  --color-text-inverse: #FAFAF7;
  --color-accent: oklch(0.55 0.20 260);
  --color-muted: #6B6B6B;
  
  --font-heading: 'Instrument Serif', serif;
  --font-body: 'Inter', -apple-system, 'PingFang SC', sans-serif;
  
  --text-hero: 96px;
  --text-h1: 56px;
  --text-h2: 32px;
  --text-body: 20px;
  
  --space-1: 8px;
  --space-2: 16px;
  --space-3: 32px;
  --space-4: 64px;
  --space-5: 128px;
}

section {
  width: 1920px;
  height: 1080px;
  background: var(--color-bg);
  color: var(--color-text);
  padding: var(--space-5);
  font-family: var(--font-body);
  font-size: var(--text-body);
}

/* Section starter 反色 */
section[data-kind="starter"] {
  background: var(--color-bg-inverse);
  color: var(--color-text-inverse);
}

h1, h2, h3 {
  font-family: var(--font-heading);
  font-weight: 400;  /* Instrument Serif 本身足够有存在感 */
}
```

### 4.3 Section 内容

Slide 01(标题页)示例:

```html
<section data-screen-label="01 Title">
  <div style="display: flex; flex-direction: column; justify-content: space-between; height: 100%;">
    <div>
      <!-- 公司 logo placeholder -->
      <div style="width: 64px; height: 64px; background: var(--color-accent); border-radius: 4px;"></div>
    </div>
    <div>
      <h1 style="font-size: var(--text-hero); line-height: 1.05; margin-bottom: var(--space-2);">
        公司名<br/>
        <span style="color: var(--color-muted);">的 tagline</span>
      </h1>
      <p style="font-size: 24px; color: var(--color-muted);">
        Series B Fundraising · 2026
      </p>
    </div>
    <div style="color: var(--color-muted); font-size: 16px;">
      CONFIDENTIAL
    </div>
  </div>
</section>
```

### 4.4 Speaker Notes

```html
<script type="application/json" id="speaker-notes">
[
  "大家好,我是[创始人名]。今天想用 10 分钟向大家介绍我们的 B 轮融资机会。我们的公司正在解决的是 AI 时代下的 [具体问题]。",
  "让我先说说我们看到的问题。在过去 12 个月里,[问题的规模 / 痛点 / 数据]。这不只是一个小 pain point,这是一个 X 亿美金的市场机会。",
  ...
]
</script>
```

---

## Step 5:VERIFY 阶段

### 5.1 `done("Series B Deck.html")` 
→ 检查 console 是否 clean。若有错,修。

### 5.2 `fork_verifier_agent()` 
→ 后台深度检查(截图、layout、交互)。

### 5.3 PPTX 导出

用户说"现在导出 PPTX"→ 进入 E06:

```
提问:editable 还是 screenshots?
用户:editable(VC 可能会想留注释)

→ gen_pptx({
  width: 1920,
  height: 1080,
  mode: 'editable',
  resetTransformSelector: 'deck-stage',
  hideSelectors: ['.nav-arrow', '.progress-bar'],
  slides: [
    { selector: '[data-screen-label="01 Title"]', showJs: 'goToSlide(0)', delay: 800 },
    { selector: '[data-screen-label="02 Problem"]', showJs: 'goToSlide(1)', delay: 800 },
    ...
  ],
  filename: 'Series B Deck'
})
```

### 5.4 简短收尾

```
Series B Deck 已交付,也导出了 editable PPTX。

Caveats:
· 第 4 张 Product Demo 留了 placeholder,请你放产品截图进去
· 字体在 PowerPoint 里可能 fallback(Instrument Serif 非系统字体)
· 讲稿是初版,你过一遍调整口吻

Next steps:
· 放产品截图
· 调讲稿
· VC 反馈后做 v2 迭代
```

---

## 关键教训

1. **前期 ASK 5 分钟,节省后期 30 分钟重做**
2. **没有设计上下文 → 必须选定明确方向**,而不是做"通用 deck"
3. **用 starter,不手搓**
4. **先骨架让用户看,再填内容**
5. **交付后话少,caveat + next steps**

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
