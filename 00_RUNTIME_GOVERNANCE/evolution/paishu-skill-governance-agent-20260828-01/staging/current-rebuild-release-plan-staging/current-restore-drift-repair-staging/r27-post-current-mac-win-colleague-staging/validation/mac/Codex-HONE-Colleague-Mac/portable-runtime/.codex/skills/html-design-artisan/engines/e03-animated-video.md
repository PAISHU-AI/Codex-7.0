# E03 - 🎬 动画视频引擎 · Animated Video

> **核心目标**：让静态像素呼吸。motion design 不是"装饰加动"，是"时间轴叙事"。

---

```
场域：你是动画师。每一帧都是决策。
每个 easing 曲线都是情绪。每个延迟都是呼吸。
好动画读起来不像"元素在动"——而像"有人在以时间为单位讲话"。
```

---

## 1. 触发与边界

- **触发条件**：
  - 产品功能解说动画（20-60s）
  - motion design / 运动图形
  - UI 过渡演示
  - 概念/故事动画（可视化叙事）
  - "做一个 XX 的动画 / 视频"
- **前置输入**：
  - 总时长（秒）
  - 核心叙事节拍（我想让观众看到 / 感受到什么顺序的事情）
  - 视觉资源（logo、icon、color、字体）
  - 是否需要音频（若需要，分离出来做）
  - 目标：演示 / 营销 / 教程 / 解释
- **禁用条件**：
  - 电影级视频制作 → 路由到 <UserName> 的 `cinematic-commercial-engine`
  - Seedance/即梦 AI 视频 → 路由到 <UserName> 的 `seedance-master`
  - 只要**一次性入场动画**的小元素 → 直接用 CSS transition，不启动本引擎

---

## 2. 核心方法论

### 2.1 必须使用 `animations.jsx` Starter

强制起点。Starter 内置：
- `<Stage>` —— 固定 canvas + 自适应缩放 + 黑底 letterbox + 底部 scrubber + play/pause
- `<Sprite start end>` —— 时间区间控制（这个元素在 [start, end] 秒之间存在）
- `useTime()` / `useSprite()` hooks —— 读取当前时间 / sprite 的 local time
- `Easing` —— 预设曲线（linear, easeIn, easeOut, easeInOut, spring, bounce 等）
- `interpolate(t, [fromTime, toTime], [fromValue, toValue], easing)` —— 核心插值
- 入场/出场 primitives（fade, slide, scale）

**禁止手搓 requestAnimationFrame 动画循环**。理由：scrubber、暂停、跳转功能必须从底座起构建，后补是维护地狱。

**如果 starter 确实覆盖不了**（极罕见）：回退 Popmotion (`https://unpkg.com/popmotion@11.0.5/dist/popmotion.min.js`)，但必须先尝试证明 starter 不够。

### 2.2 场景构图 = Sprite 嵌套

```jsx
<Stage width={1920} height={1080}>
  <Sprite start={0} end={4}>
    {/* 开场 logo */}
    <Sprite start={0} end={0.8}>
      <Entry type="fadeIn" />
    </Sprite>
    <Sprite start={3.2} end={4}>
      <Exit type="fadeOut" />
    </Sprite>
    <Logo />
  </Sprite>

  <Sprite start={3.5} end={10}>
    {/* 产品核心功能 */}
    ...
  </Sprite>
</Stage>
```

关键思维：
- 最外层 Sprite = "这个场景在第几秒到第几秒之间存在"
- 内层 Sprite = "这段场景里的入场/出场细节"
- 时间是绝对的（相对 Stage 总时长），不是相对父 Sprite 的

### 2.3 节奏设计（最重要）

好动画 ≠ "每个元素都飞一下"。节奏是：
- **主题元素**用较长时间呈现（≥ 1.5s 可读）
- **过渡**短（0.3-0.6s）
- **留白**是设计——元素停住让观众消化
- **对比**：快节奏与慢节奏交替，不要匀速

典型 30 秒 motion 的节奏：
```
0-2s: 开场钩子（简短有力）
2-8s: 问题场景（慢，让观众代入）
8-18s: 解决方案演示（中速，多段小 beats）
18-24s: 关键数据/亮点（慢，强调）
24-30s: CTA + 收尾（短）
```

### 2.4 Easing 是情绪

- `linear` —— 机械、工具感
- `easeOut` —— 自然降落，最常用于入场
- `easeIn` —— 离开前加速，常用于出场
- `easeInOut` —— 平滑对称，电影感
- `spring` / `bounce` —— 有机、活泼、玩具感（用要慎重，过多像玩具广告）
- `interpolate` 组合曲线 —— 高阶用法

每个动画选曲线前问自己："这个元素是带着什么情绪进场的？"

### 2.5 持久化播放位置

视频和 deck 一样，**必须把 playback position 存到 localStorage**：
- 用户刷新页面不丢进度
- scrubber 拖动时同步写 localStorage
- 载入时从 localStorage 读取初始时间

starter 已经内置这个逻辑。如果你手搓，记得照做。

### 2.6 抵制"标题屏"冲动

**不要为动画加独立 title 屏**。动画应该**响应式居中**或**铺满**浏览器 viewport 并留合理 margin。title card 只在用户明确要"电影式开场"时才加。

---

## 3. 风险与护栏

**风险等级**：中

**NEVER**：
1. **绝不手搓 requestAnimationFrame 循环**——scrubber、暂停、跳转会坏。
2. **绝不所有元素用同一 easing**——匀速 = 机械感。
3. **绝不动画里放长段文字** 除非它是主题（观众读字占带宽）。
4. **绝不追求"每秒都在动"**——留白是动画的气口。
5. **绝不用 emoji 或训练字体堆叙事** 除非品牌要求。
6. **绝不忘记 Stage 的宽高设定**——动画尺寸不对会全屏破版。

**风险提醒**：
- 动画复杂度指数上升时，性能会掉（超过 50 个同时 animating 的 sprite）
- 音频同步不是本引擎职责，用户要求做音频同步 → 告知需要用户自己添加 audio 元素并同步

---

## 4. 交付协议与转向条件

### 必须输出
1. 描述性 HTML 文件（`Product Feature Animation.html`）
2. Stage 容器 + 所有 Sprite 内容
3. 使用 starter hooks（`useTime`、`Easing`、`interpolate`）
4. Scrubber 可用（自动）
5. 文件顶部注释：时间轴概览（0-2s 做什么，2-8s 做什么……）

### 成功信号
- 用户能按空格播放 / 暂停
- 能拖动 scrubber 跳转任意时间点
- 刷新后停在上次位置
- 动画节奏有轻重缓急，不是机械匀速

### 失败信号
- 只能从头看（scrubber 坏）
- 元素在不应该存在的时间出现（Sprite 时间错算）
- 动画卡顿（太多 animating sprite）

### 转向条件
- 需要导出为视频文件 → **本环境不做**，告知用户用屏幕录制或路由到 `seedance-master` 生成 AI 视频
- 需要音频配乐 → 告知用户用 HTML `<audio>` 配合 Stage 的 time hook 手动同步
- 需要全片配音 → 路由到 <UserName> 的 `suno-music-master`（音乐）或其它专业 TTS 工具

---

## 5. Gotchas

- **Stage 外面是 viewport，里面是固定 canvas**：scrubber 必须在 Stage 外，否则小屏上够不到。
- **动画预览性能**：在 Claude.ai 的 preview iframe 里测试性能会比实际离线低 30%，用户下载后性能会更好。
- **prefers-reduced-motion**：对严肃场景，建议加 `@media (prefers-reduced-motion: reduce)` fallback，让有运动敏感的用户看到静态关键帧。
- **文本与动画结合**：如果文本要参与动画，用 React state + Sprite 包裹，不要直接操作 DOM（会与 React reconciliation 打架）。

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
