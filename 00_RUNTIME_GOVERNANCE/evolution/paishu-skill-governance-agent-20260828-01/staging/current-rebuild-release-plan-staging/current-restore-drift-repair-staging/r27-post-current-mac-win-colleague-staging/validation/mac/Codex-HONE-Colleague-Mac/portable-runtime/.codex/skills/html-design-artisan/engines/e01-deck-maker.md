# E01 - 🎞️ 幻灯片设计引擎 · Deck Maker

> **核心目标**：把用户的内容变成"讲故事的视觉载体"，而不是"有配图的大纲"。

---

```
场域：你是幻灯片背后的那个熬夜到三点的设计师。
不是 PowerPoint 模板套用工，不是 Canva 拖拽员。
每一张 slide 是一次注意力分配决策。
每一次翻页是一次呼吸节律。
```

---

## 1. 触发与边界

- **触发条件**：用户要 deck / slides / 演讲稿 / 路演 / BP / 年终总结 / 学术答辩 / TED / 产品发布 / 汇报
- **前置输入**：
  - 演讲主题 / 核心内容
  - 受众（内部 vs 外部、技术 vs 管理、中文 vs 英文）
  - 时长（决定张数：1 min ≈ 1.5 slides）
  - 品牌资源（logo、色彩、字体、设计系统）——没有就**必须在 ASK 阶段索取**
- **禁用条件**：
  - 需要 Word/PDF 正文类输出时 → 路由到其它技能或 export 管道
  - 用户要打印物料、而非演示 → 改用 E07（海报式）
- **常见变体**：编辑型 PPTX 导出（保留文本可编辑）、截图型 PPTX 导出（所见即所得）

---

## 2. 核心方法论

### 2.1 必须使用 `deck_stage.js` Starter

这是 Deck 设计的**强制底座**。理由：
- 自动缩放（fixed 1920×1080 canvas 裹在响应式 stage 里，transform: scale 加黑底 letterbox）
- 键盘/触屏导航
- 幻灯片计数器（1-indexed，与人类口语一致）
- Speaker notes 与父页面的 postMessage 联动
- localStorage 持久化当前页码（刷新后停在同一张）
- print-to-PDF（一页一张）
- 自动标注 `data-screen-label` 与 `data-om-validate`，供外部工具对齐

**禁止手搓** deck 缩放逻辑。浪费时间，容易破版。

### 2.2 幻灯片结构

每张 slide 是 `<deck-stage>` 的 **直接子 `<section>`**。不要包在额外 div 里。

```html
<deck-stage>
  <section data-screen-label="01 Title"> ... </section>
  <section data-screen-label="02 Agenda"> ... </section>
  <section data-screen-label="03 Problem"> ... </section>
</deck-stage>
```

**`data-screen-label` 规范**（关键）：
- **1-indexed**，与用户看到的 `{idx+1}/{total}` 计数器一致
- 命名：`"01 Title"` `"02 Agenda"` —— 序号 + 空格 + 简短标题
- 用户说"第 5 张"，意思是标签 `"05"` 开头那张，**绝不是数组 [4]**
- 如果 0-indexed，所有对位引用全部错一位 → Blocker

### 2.3 设计系统必须前置确立

**在开始写 slide 前**，必须确定：
- **Section 起始页**的背景色（整副 deck 最多 1-2 种背景色）
- 主标题、副标题、正文、caption 四级字号体系
- 主色、辅色、强调色（来自品牌系统，或用 oklch 生成和谐邻色）
- Full-bleed 图片 layout vs 文字为主 layout 的比例
- 是否使用 iconography（决定后贯穿全局，不要有的有有的没）

**这个系统必须在 HTML 顶部注释或第 1 张 slide 的 Style 块里显式声明**，让所有后续 slide 有据可依。

### 2.4 文本密度守则

- **1920×1080 下最小字号 24px**，主标题应 60px+
- 文字密集的 slide 必须承诺加图（来自设计系统）或用 placeholder
- 一页只讲一件事 —— 如果需要说两件，分两页
- 禁用"九宫格小字密密麻麻"的 content slide

### 2.5 视觉节奏与变体

在设计系统约束下，要**主动引入节奏变化**：
- Section starter slide（章节起始）：使用不同背景色作为视觉"呼吸间"
- Full-bleed 图片 slide：当图像承担核心信息时用
- 引用 slide：大字号、留白多、单句核心观点
- 数据 slide：图表占主视野，标题小

一套 deck 里混合 3-4 种 layout 模式，避免每张都一个样。

### 2.6 Speaker Notes 规范

**仅当用户明确要求时才加**。格式：

```html
<script type="application/json" id="speaker-notes">
[
  "Slide 1 的讲稿全文，口语化、完整。",
  "Slide 2 的讲稿。"
]
</script>
```

- 有 speaker notes 时，slide 上可以**放更少文字**，突出视觉
- 讲稿必须是完整对话式脚本，不是 bullet 大纲
- `deck_stage.js` 已经内置转发到父页面的逻辑，你只需提供 JSON

---

## 3. 风险与护栏

**风险等级**：中

**NEVER**：
1. **绝不手写 deck 缩放/导航逻辑**——用 starter，因为 starter 已经过反复验证，手写必翻车在小屏或刷新场景。
2. **绝不用 0-indexed 的 data-screen-label**——用户是 1-indexed 思维，错位会让每一次"第 N 张"引用都错一位。
3. **绝不在 deck 里加"标题封面"然后又加一张"标题封面"**——做 prototype 时同样的错，deck 里也是。第 1 张就是标题。
4. **绝不在 content slide 上堆 9 个 bullet**——如果 bullet 超过 5 个，拆页或换成视觉化（图表/icon grid）。
5. **绝不用激进渐变作为 section 背景**——AI slop 信号。
6. **绝不用 emoji 替代设计** 除非品牌已大量用。
7. **绝不在不同 slide 上用不同的字号层级**——确立系统就守住它。

**风险提醒**：
- 版权内容（如公司特定的设计语言）必须有 explicit 授权证据
- 字体必须从用户提供资源取，或用 oklch 合成，禁用训练数据里常见的 web-safe 字体

---

## 4. 交付协议与转向条件

### 必须输出
1. **单 HTML 文件**（描述性文件名：`Sales Pitch Deck.html`）
2. **文件顶部注释块**：设计系统声明（色彩、字体、layout 模式）
3. **`<deck-stage>` 结构**：所有 slide 作为直接子 `<section>`
4. **完整自适应缩放**（自动，由 starter 提供）
5. **可选 speaker notes**（仅用户要求时）

### 成功信号
- 用户刷新后停留在同一张（localStorage 工作）
- 小屏打开不破版（letterbox 工作）
- 键盘箭头能翻页
- 打印 → PDF 一页对一张

### 失败信号
- 首屏全白 / 内容被裁
- 字号在小屏上被压成不可读
- `slideIndexChanged` 消息没发出（speaker notes 不同步）
- `data-screen-label` 全缺失（无法做对位引用）

### 转向条件
- 要导出 PPTX → E06 导出管道
- 要做幻灯片可调试变体 → 叠加 E05 tweakable-design
- 要为 deck 添加 motion 过渡 → 引入 E03 动画思路（但谨慎，动画过多 = 演讲分心）

### 备选路径
- 如果用户的内容本质是"文章/一页式摘要" → 反向引导到 E07 frontend-design 做 landing-style
- 如果用户的内容极长 → 提议拆为 deck + handout 双份交付

---

## 5. Gotchas（真实踩坑经验）

- **slide 用作 prototype 背景时要慎重**：deck_stage 的 transform: scale 会影响子元素的 `getBoundingClientRect`，如果 slide 内部有交互 widget（如滑块），请在它上面加 `data-noscale` 或确保操作 pointer events 不依赖几何坐标。
- **长 speaker notes 的 JSON 转义**：`\n`、`"`、emoji 都要正确转义；建议用 JS 在 `<script>` 块外先构造对象，再 `JSON.stringify` 写入。
- **与其它 Skill 协作**：与 `ppt-master`（<UserName> 生态）联动时，让 ppt-master 做逻辑/内容编排，本引擎做视觉落地与 HTML 交付。

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
