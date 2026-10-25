# 微信公众号文章排版规范

## Read When

Before designing, copying, QA-checking, or publishing a WeChat Official Account article body from rendered HTML/rich text.

## Owner

Content Expert + Design Expert + Project assistant.

## Update Trigger

The WeChat copy path, component library, compatibility evidence, visual baseline, or backend acceptance criteria changes.

## Validation

Render the publish source, paste into the actual backend, save and reopen the draft, then check the editor and mobile previews.

> **适用对象**：从浏览器复制富文本到微信公众平台后台的文章正文。
>
> **核心判断**：公众号排版的第一目标不是在浏览器里做出复杂页面，而是在公众号后台粘贴、保存、重开与手机预览之后，仍然有清晰的信息层级和稳定的阅读节奏。设计只能增强内容，不能承载内容。

## 0. 规范等级与使用边界

本规范是 PAISHU 的发布执行标准，不是对微信公众平台 HTML/CSS 支持范围的官方白名单声明。平台会在粘贴、保存和预览时清洗富文本；实际表现会受后台版本、账号、编辑路径和客户端影响。

因此，所有样式分为三层：

| 层级 | 定义 | 发布规则 |
| --- | --- | --- |
| A. 基线能力 | 文字、标题、段落、列表、链接等，即使样式被清洗仍能阅读 | 默认可用 |
| B. 增强能力 | 内联字色、边框、少量浅色底卡、间距等 | 必须经“粘贴—存草稿—重开—手机预览”验证后使用 |
| C. 禁止依赖 | 复杂布局、样式表、脚本、背景图等 | 不进入发布版 |

**底色规则**：不是“不能用”，而是 B 级增强。一个底色块失效时，读者仍应能通过标题、序号、边框和文字理解它是“判断”“提示”或“行动”。

## 1. 唯一发布路径

```text
发布版 HTML 在浏览器中渲染
  → 选择 article 正文的渲染结果（不是源代码）
  → 复制富文本
  → 粘贴到微信公众号后台正文区
  → 保存草稿
  → 重新打开草稿
  → 后台预览 + 手机预览
  → 通过后发布
```

禁止以下路径：

- 直接把 HTML 源码文字粘入编辑器；
- 依赖 `<style>`、外链 CSS、`class`、`id` 或 JavaScript 才能成立的版式；
- 只看浏览器截图就认定样式可发布；
- 用深底白字、颜色本身或图片内文字传递关键含义。

对于同一篇文章，建议保留两个版本：

| 文件 | 用途 | 约束 |
| --- | --- | --- |
| `*-design.html` | 浏览器审稿与视觉设计源 | 可以表达设计意图，但仍应尽量内联与语义化 |
| `*-wechat-paste.html` | 公众号复制发布源 | 只使用本规范 A/B 级组件 |

## 2. HTML 与 CSS 的兼容写法

### 2.1 标签策略

| 用途 | 默认使用 | 说明 |
| --- | --- | --- |
| 文章容器 | `article`、`section` | 容器不应承载唯一关键信息 |
| 正文与标题 | `p`、`h1`、`h2`、`h3`、`br` | 标题层级不超过三级；文章标题只出现一次 |
| 强调 | `strong`、`em`、`span` | `span` 只用于短句或词语强调 |
| 步骤 | `ol`、`ul`、`li` | 方法、清单优先用语义列表 |
| 判断/引文 | `blockquote` | 适合“核心判断”和来源提示 |
| 跳转 | `a` | 链接文本本身要说明去向 |

`div` 仅可作非关键包裹层；不要依赖 `table`、`figure`、`aside`、`details`、`iframe`、`form`、空标签或复杂嵌套做排版。

### 2.2 样式策略

所有发布样式必须直接写在元素的 `style` 属性中。默认优先级如下：

| 优先使用 | 条件使用（后台实测） | 禁止依赖 |
| --- | --- | --- |
| `color`、`font-size`、`line-height`、`font-weight`、`text-align`、`text-decoration` | `margin`、`padding`、`letter-spacing`、`border-*`、`background-color`、`border-radius` | `<style>`、外链 CSS、class/id 选择器、CSS 变量、伪元素、动画、滤镜、变形、定位、浮动、Flex/Grid、复杂 `calc()` |

不要使用 `background` 简写。需要底色时，仅使用明确的 `background-color:#xxxxxx`；不要使用渐变、背景图、透明叠色或把图案当作信息载体。

**章节编号补充规则**：不要把编号放入标题行内，再通过 `display:inline-block`、负 `margin`、`vertical-align` 或相对定位去“贴齐”。公众号可能保留编号框却丢失其定位关系。编号应是标题上方的独立短段（如 `CHAPTER 03 · OPERATING LOOP`），标题文本本身保持原样。

## 3. 视觉基线：先让内容好读

### 3.1 字体与节奏

| 元素 | 推荐值 | 执行边界 |
| --- | --- | --- |
| 正文 | 15–16px，`line-height:1.8–2`，深灰 `#1F2933` / `#333` | 手机预览中单段不超过约 6 行 |
| H1 主标题 | 22–24px，加粗，全文唯一 | 标题必须展示，但不做封面式复杂装饰 |
| H2 章节标题 | 19–21px，加粗 | 3–6 个章节；保持同一种编号方式 |
| H3 小节标题 | 16–17px，加粗 | 仅在章节内需要细分时使用 |
| 辅助信息 | 12–14px，降低对比但保持可读 | 不放关键信息 |

- 正文以白底、深色文字为基线；不使用黑底。
- 每段只承担一个推进动作；长段落优先拆段，而不是靠缩小字号。
- 全篇主色、辅助色、点缀色合计不超过 3 种；正文强调每段不超过 2 处。
- 800–1200 字至少形成一个视觉断点：优先使用章节、短判断、列表或引用，不为了断点硬塞装饰。

### 3.2 色彩系统

| 角色 | 推荐色 | 用法 |
| --- | --- | --- |
| 正文 | `#1F2933` | 所有正文的基线 |
| 品牌深色 | `#1E5358` | 章节编号、标签、链接或左边框 |
| 暖强调 | `#B7791F` | 行动编号、少量关键字 |
| 浅青灰 | `#EDF3F6` | 来源/提示卡（B 级） |
| 浅米色 | `#FBF5EA` | 行动清单（B 级） |

每篇最多使用 2–3 个浅色底卡，且不要连续堆叠。底色消失后的替代信号必须存在：例如“判断 / JUDGMENT”标签、左边框、编号或加粗小标题。

## 4. 组件化文章骨架

文章标题由公众号后台独立填写，但正文顶部仍必须展示主标题，使用普通 H1 或等效的加粗段落；不另做封面化设计。

| 组件 | 目的 | 内容结构 | 发布版写法 |
| --- | --- | --- | --- |
| 栏目信息卡 | 交代期数、主题、阅读对象 | 小号标签 + 期数/关键词 | 纯文本 + 细边框或短横线，不依赖底色 |
| 主标题 | 明确文章判断 | 一句话主标题 | H1，左对齐，留白胜过装饰 |
| 开场判断 | 让读者快速知道立场 | 场景 + 结论 + 本文范围 | `blockquote` 或左边框段落 |
| 章节编号 | 建立秩序 | `01` + 章节标题 | 数字标签 + H2，全文统一 |
| 正文卡 | 承接论证 | 观点—证据—解释—条件/反例 | 普通段落；需要强调时左边框卡 |
| 信息/来源卡 | 补充背景与出处 | 结论 + 来源链接 | 浅青灰底可选，必须保留“来源”文字 |
| 判断模块 | 强化关键观点 | 一句明确判断 + 一句解释 | 左边框 + 强调，不以大色块取胜 |
| 方法步骤 | 降低执行门槛 | 3–7 个原子步骤 | `ol/li`，每项一个动作 |
| 行动区 | 把阅读落到下一步 | 今天做什么、何时复盘 | 浅米色底可选；无底色时仍是完整编号清单 |
| 结尾收束 | 回收主题、给低风险行动 | 重申判断 + 下一步 | 分隔线 + 加粗段落 |

## 5. 可直接复用的发布组件

以下代码是**发布版**组件：在浏览器打开后复制渲染结果。请勿复制代码文字本身到公众号后台。

### 5.1 开场判断模块（A 级）

```html
<blockquote style="margin:22px 0 24px;padding:0 0 0 14px;border-left:3px solid #1E5358;color:#1F2933;font-size:16px;line-height:1.9;">
  <strong style="color:#1E5358;">开场判断：</strong>排版不是把文章做花，而是让读者在手机上更快看懂重点，并愿意读到下一节。
</blockquote>
```

### 5.2 章节编号模块（A 级）

```html
<section style="margin:34px 0 16px;">
  <p style="margin:0 0 8px;color:#1E5358;font-size:12px;font-weight:700;letter-spacing:1.2px;">SECTION 01 · JUDGMENT</p>
  <h2 style="margin:0;color:#1F2933;font-size:20px;line-height:1.45;">一、先把“能否复制”当作设计约束</h2>
</section>
```

### 5.3 信息/来源卡（B 级）

```html
<section style="margin:20px 0;padding:16px 18px;border-left:3px solid #1E5358;background-color:#EDF3F6;color:#29414A;font-size:15px;line-height:1.85;">
  <p style="margin:0 0 8px;font-weight:700;">来源提示</p>
  <p style="margin:0;">这张卡只补充背景；即使浅色底未保留，左边框、标题和正文也应保持完整可读。</p>
</section>
```

### 5.4 层级化行动区（B 级）

```html
<section style="margin:28px 0;padding:18px 20px;border-left:3px solid #B7791F;background-color:#FBF5EA;color:#2D2925;">
  <p style="margin:0 0 10px;font-size:12px;font-weight:700;letter-spacing:1.2px;color:#8A5A14;">ACTION PAGE · START WITH ONE CARD</p>
  <h3 style="margin:0 0 12px;font-size:17px;line-height:1.55;color:#2D2925;">今天只做一件事：验证一个组件</h3>
  <ol style="margin:0;padding-left:22px;font-size:15px;line-height:1.9;">
    <li>复制该组件的浏览器渲染结果到后台。</li>
    <li>保存草稿并重新打开，确认底色、边框和序号。</li>
    <li>若底色消失，保留白底边框版作为默认组件。</li>
  </ol>
</section>
```

## 6. 后台验收：把“显示”变成可验证结果

每次新增组件、换编辑路径或更新模板，都必须完成下面的验收；浏览器预览不替代后台验收。

### 6.1 结构验收

- 正文只有一个主标题；H1 → H2 → H3 不跳级。
- 粘贴后的文字、链接、段落与列表顺序和发布源一致。
- 没有空白占位块、无意义符号或只靠颜色区分的信息。
- 关键来源、事实边界、广告/AI/版权提示仍可见、可读、可点。

### 6.2 样式验收

- 标题、正文、加粗、段距、列表编号、分隔线与链接可正常阅读。
- 至少测试一张“来源/提示”浅色卡和一张“行动”浅色卡。
- 浅色卡必须经过：粘贴后台 → 保存草稿 → 重新打开草稿 → 后台预览 → 手机预览。
- 底色、圆角或间距任一失效时，组件自动降级为白底 + 左边框 + 标签文字；不能手工硬修到另一种不可复用写法。

### 6.3 移动端验收

- 在 375px 与 430px 宽度预览中无横向溢出、截断、重叠或异常大空白。
- 深色正文与浅色底之间保持可读；不使用深底白字。
- 图片不是唯一的信息载体，图片上的文字在正文或图注中另有说明。

### 6.4 可发布判定

只有同时满足以下条件，文章才标记为“可发布”：

1. 后台草稿保存并重开后，文字与结构无丢失；
2. 手机预览中层级和行动区仍清楚；
3. 所有 B 级组件在当前账号/当前复制路径下通过实测，或已降级为 A 级方案；
4. 内容事实、来源、版权和平台要求已按文章生产 SOP 完成复核。

## 7. 常见误区与处理规则

| 误区 | 为什么会失败 | 标准处理 |
| --- | --- | --- |
| “浏览器看得到，后台一定能看到” | 粘贴与保存过程会清洗富文本 | 以保存并重开的后台草稿为准 |
| “底色都不能用” | 结论过度；内联 `background-color` 在部分路径可保留 | 归为 B 级，逐账号/逐路径验证 |
| “底色能用，就多做几张卡” | 过多色块打断阅读，也放大兼容风险 | 每篇 2–3 张以内，模块有明确功能 |
| “用 class 方便统一管理” | 公众号编辑器常不保留样式表或类选择器 | 发布版必须内联样式；设计源可保留注释但不依赖它 |
| “用黑底更高级” | 黑底在复制后可能消失，白字会不可见 | 发布版固定白底深字；深色只作非发布预览 |
| “用双栏/复杂卡片显得专业” | Flex/Grid/定位类布局不稳定，手机阅读也更累 | 用单栏、序号、边框和留白建立层级 |

## 8. 组件库维护与版本规则

每一个想复用的新组件先进入“候选组件”状态，记录：HTML 片段、测试日期、账号、复制路径、后台保存结果、手机预览截图与降级方案。只有连续两次发布通过，才进入默认组件库。

当公众号后台、使用的排版工具或复制方式发生变化时，重新抽测以下最小套件：主标题、章节编号、判断模块、信息卡、行动区、链接和有序列表。任一 B 级组件失效，立即降级，不把旧截图当作兼容证据。

## 9. 信息来源与证据边界

- 本项目本地知识：[`SOP：公众号文章生产流程`](../../knowledge-retrieval/09_RAG_MATERIALS/ai-self-media/sop-wechat-viral-article/kb/SOP：公众号文章生产流程.md)——要求以当前后台与品牌规范为准，发布前完成事实、权益与预览检查。
- [腾讯云开发者社区：微信公众号内容编辑器加入复制按钮功能](https://developer.cloud.tencent.com/article/2436347)——技术实践说明了内联样式和复制渲染富文本的思路；它不是微信公众平台官方兼容性白名单。
- [VerySmallWoods：Markdown to WeChat copy/paste](https://www.verysmallwoods.com/blog/20260119-wechat-markdown-copy-paste)——当前实践对内联 CSS、`background-color`、`<style>` 清洗的经验说明，需以本账号后台实测为准。
- [Toolbox365：Markdown 转微信公众号排版常见坑](https://www.toolbox365.cn/tutorials/markdown-to-wechat-typesetting-traps/)——补充了 class/id、外链样式与 `<style>` 不应作为发布依赖的工程经验。

<!-- PAISHU_META updated_at=2026-07-31T17:45+08:00 last_verified_at=2026-07-31T17:45+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
