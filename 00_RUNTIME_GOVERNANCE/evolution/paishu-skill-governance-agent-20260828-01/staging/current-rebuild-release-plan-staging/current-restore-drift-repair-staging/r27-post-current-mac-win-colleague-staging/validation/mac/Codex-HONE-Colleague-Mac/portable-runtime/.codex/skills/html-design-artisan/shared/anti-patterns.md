# Shared - ⚠️ 反模式库 · Anti-Patterns

> **用途**:交付前必扫,命中任一 P0 级反模式 = Blocker 阻断交付。
> P1 级 = Warning 提示修正。
> **反模式不是建议,是拦截器**。

---

## 一、P0 级反模式(Blocker — 必须修)

### AP-P0-01 · 无设计上下文直接开写 hi-fi
- **症状**:用户没给 UI kit / 设计系统 / 代码库 / 截图,AI 直接堆"通用 SaaS landing"
- **后果**:输出是 AI 平均审美 = 平庸
- **修**:回到 ASK 阶段,明确要求用户提供上下文;如果用户坚持没有,路由到 E07 frontend-design 选明确美学方向

### AP-P0-02 · React 版本未锁定
- **症状**:`react@18` / `react@latest` / 缺 integrity hash
- **后果**:未来行为不一致 / 潜在安全风险
- **修**:用精确版本 `react@18.3.1` + integrity hash

### AP-P0-03 · 多处同名 `const styles = {}`
- **症状**:两个 JSX 文件各自写 `const styles = {...}`
- **后果**:Babel 转译后命名冲突,后加载覆盖先加载,组件白屏
- **修**:用组件名前缀 `const terminalStyles = {}` / `const buttonStyles = {}`

### AP-P0-04 · 使用 localStorage / sessionStorage
- **症状**:在 artifact 里调用浏览器存储 API
- **后果**:托管环境下静默失败,用户困惑
- **修**:用 React state / JS 变量;用户坚持要时解释限制并给替代

### AP-P0-05 · Tweaks 协议顺序错
- **症状**:先 post `__edit_mode_available`,后注册 listener
- **后果**:平台发来的 activate 消息被丢弃,Tweaks 永远不出现
- **修**:先 `window.addEventListener('message', ...)`,然后才 post available

### AP-P0-06 · 多个 EDITMODE 块 / EDITMODE 块在外部文件
- **症状**:根 HTML 里有 2 个 `/*EDITMODE-BEGIN*/{...}/*EDITMODE-END*/` 块 / 或放在 src 引入的 .jsx 里
- **后果**:平台文件持久化失败
- **修**:根 HTML 里**有且只有一个**,且在 inline `<script>` 内

### AP-P0-07 · EDITMODE 块非合法 JSON
- **症状**:单引号 / 尾逗号 / 注释
- **后果**:JSON.parse 失败,tweaks 值无法持久化
- **修**:双引号 key + value,移除注释,移除尾逗号

### AP-P0-08 · Slide `data-screen-label` 0-indexed
- **症状**:`"00 Title" "01 Agenda"`
- **后果**:用户说"第 5 张"指向错误的 slide
- **修**:1-indexed,与用户看到的计数器对齐(`"01"` `"02"`)

### AP-P0-09 · 手搓 deck 缩放逻辑
- **症状**:不用 `deck_stage.js` starter,自己写 transform scale + resize listener
- **后果**:小屏破版 / 刷新丢位置 / 打印错乱
- **修**:用 starter

### AP-P0-10 · 手搓动画循环
- **症状**:不用 `animations.jsx` starter,自己写 requestAnimationFrame loop
- **后果**:scrubber / 暂停 / 跳转全坏
- **修**:用 starter

### AP-P0-11 · 复刻受版权保护的 UI
- **症状**:用户要求 "complete recreate Discord chat UI",用户邮箱域名非该公司
- **后果**:IP 侵权风险
- **修**:拒绝 + 转化请求为原创设计,提取用户想要的设计原则

### AP-P0-12 · 使用 `scrollIntoView`
- **症状**:代码里调用 `element.scrollIntoView()`
- **后果**:可能破坏托管 iframe 的滚动行为
- **修**:用 `element.scroll({...})` 或 `element.scrollTop = N`

### AP-P0-13 · 使用 `<form>` 标签
- **症状**:`<form onSubmit={...}>`
- **后果**:Babel + React 事件 + iframe CSP 三重坑
- **修**:用 `<div>` + `<button onClick={...}>`

### AP-P0-14 · 导出 PPTX 未 reset transform
- **症状**:`gen_pptx` 调用时没传 `resetTransformSelector`
- **后果**:缩放 transform 未 clear,捕获图尺寸错
- **修**:传 `resetTransformSelector: "deck-stage"`(或对应的容器选择器)

### AP-P0-15 · 声称完成但 console 有错
- **症状**:报告"完成"但没跑 `done` 的 console error 检查
- **后果**:用户打开是白屏或功能坏
- **修**:用 `done`,看 errors,修到 clean

---

## 二、P1 级反模式(Warning — 建议修)

### AP-P1-01 · AI Slop 视觉
- 激进渐变背景(purple-pink-orange 三色)
- 每个元素 `shadow-lg` + `rounded-2xl`
- "圆角 card + 左侧 accent 竖条" 信息框
- hero 首屏"全都要"
- SVG 自画小插画
- 每 section 一个 icon

### AP-P1-02 · 字体 Slop
- 默认用 Inter / Roboto / Arial / Fraunces / 系统字体(没有品牌理由)
- 多个字体混用无克制
- 字号层级不明显

### AP-P1-03 · 内容 Slop
- Emoji 装饰(🚀 ✨ 💡 开头)
- 万能模板 "Features / Testimonials / Pricing"
- 空话"Revolutionize your workflow"
- 假数据统计(用户没说过的数字)

### AP-P1-04 · 运动 Slop
- 每个元素都 fade-in
- 滚动触发的数字计数器(除非数据动态)
- hover 元素"跳 5px"

### AP-P1-05 · 填充内容
- 为填版面发明 placeholder 段落(非 wireframe 场景)
- 假 feature/testimonial/FAQ
- 无意义 icon grid

### AP-P1-06 · 不立系统
- 直接写样式,没先声明色彩/字号/间距 scale
- 同一页面多个 radius / shadow 规则
- 色彩随意(没走 custom properties)

### AP-P1-07 · 尺度不当
- 1920×1080 幻灯片用 18px body(太小)
- 打印文档用 10pt(太小)
- 移动 mockup 点击区 < 44px
- hero 主标题 < 48px(弱)

### AP-P1-08 · 单变体"给最终答案"
- 用户要探索,你只给 1 个
- 多变体没梯度(全保守 / 全激进)
- 变体没标 dimension

### AP-P1-09 · 过度解释交付后
- 500 字解释"我为什么选了这个色"
- 每个决策都解释一遍
- 重复用户看得见的信息

### AP-P1-10 · 文件 > 1000 行
- 单文件塞所有逻辑
- 不拆分 components / sections / data
- 用户后续维护困难

### AP-P1-11 · 资产跨项目引用
- HTML 里 `<img src="/projects/xxx/...">`
- 浏览器取不到
- 原项目变更时 artifact 坏

### AP-P1-12 · 标题屏反模式
- 原型 / 动画开头塞独立 "title screen"
- 用户明显没要求
- 浪费第一眼注意力

### AP-P1-13 · ASK 问题少 / 跳过 EXPLORE
- 用户提示含糊,AI 没问就做
- 有 UI kit 但只看了文件名没读内容
- 做歪率 ↑↑↑

### AP-P1-14 · speaker notes 强行加
- 用户没要 speaker notes,AI 默认加
- 增加不必要复杂度
- 除非用户明确要,不加

### AP-P1-15 · 导出 PPTX 没选模式
- 用户说"导出 PPTX",AI 没确认 editable vs screenshots
- 两种性质完全不同,错选 = 重做

---

## 三、P2 级反模式(Info — 记录)

### AP-P2-01 · 过早抽象
- 第 1 次用就抽成 CSS variable
- YAGNI 信号
- 3 次以上再抽

### AP-P2-02 · Tailwind 任意值语法
- `p-[24px]` / `bg-[#3b82f6]`
- 无 compiler 不生效
- 用内联 style 或 CSS var

### AP-P2-03 · 过度动画
- 每个元素都在动
- 失去视觉焦点
- 克制

### AP-P2-04 · 类名过长
- `className="flex flex-col items-center justify-center gap-4 p-6 rounded-lg shadow-md hover:shadow-lg transition-all"`
- 可读性差
- 抽 utility class 或用 @apply(自己项目)

### AP-P2-05 · 魔法数字
- `width: 347px`(莫名其妙)
- 无设计系统节奏
- 用 spacing scale token

---

## 四、自检清单(Final Check)

交付前逐条确认:

```
【硬约束】
☐ React / ReactDOM / Babel 精确版本 + integrity
☐ 无 `const styles =` 命名冲突
☐ 无 localStorage / sessionStorage
☐ 无 scrollIntoView
☐ 无 `<form>`
☐ 无 `type="module"`

【Tweaks(如适用)】
☐ listener 注册在先,post available 在后
☐ EDITMODE 块唯一 + 合法 JSON + 在 inline script
☐ 只 post 变化的 key
☐ 本地 state 同步更新

【Deck(如适用)】
☐ 使用 deck_stage.js starter
☐ data-screen-label 1-indexed
☐ 每个 section 是 <deck-stage> 直接子

【Animation(如适用)】
☐ 使用 animations.jsx starter
☐ 不手搓 RAF loop

【导出(如适用)】
☐ PPTX 选了正确模式(editable/screenshots)
☐ resetTransformSelector 传了
☐ hideSelectors 藏了 chrome

【设计品味】
☐ 基于真实设计上下文(或明确选定美学方向)
☐ 无 AI slop 视觉 / 字体 / 内容 / 运动
☐ 尺度合适(字号 / 点击区)
☐ 立了系统(色彩 / 字号 / 间距)
☐ 变体有梯度(如适用)
☐ 无 placeholder 填充(除非 wireframe)

【工程】
☐ 文件 ≤ 1000 行(或已拆分)
☐ 资产本项目内
☐ 文件名描述性
☐ console clean
```

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
