# Shared - 🧰 Starter Components · 预制组件库

> **核心原则**:能用 Starter 绝不手搓。Starter 是经过反复验证的骨骼,手写重来 = 浪费时间 + 容易踩坑。

---

## 一、Starter 组件目录

| Starter | 扩展名 | 用途 | 何时使用 |
|---------|-------|------|---------|
| `deck_stage.js` | `.js`(vanilla WC) | 幻灯片容器 | 任何幻灯片 / 演示 (E01) |
| `design_canvas.jsx` | `.jsx`(React) | 多选项并排对比 | 2+ 静态变体展示 (E04) |
| `ios_frame.jsx` | `.jsx` | iOS 设备框架 | iOS app 原型 (E02) |
| `android_frame.jsx` | `.jsx` | Android 设备框架 | Android app 原型 (E02) |
| `macos_window.jsx` | `.jsx` | macOS 窗口 chrome | Desktop app 原型 (E02) |
| `browser_window.jsx` | `.jsx` | 浏览器 chrome | Web 原型展示 (E02/E07) |
| `animations.jsx` | `.jsx` | 时间轴动画引擎 | 任何 motion / 视频 (E03) |

**关键**:载入时扩展名必须对 ——  `.js` 用 `<script src>`, `.jsx` 用 `<script type="text/babel" src>`。传错扩展名会导致 Babel 解析失败或反之。

---

## 二、`deck_stage.js` · 幻灯片底座

### 功能清单
- 固定 1920×1080 canvas(默认,可改)
- 响应式 stage 缩放,`transform: scale()` + 黑底 letterbox
- 前后翻页控件(在 stage 外,小屏可用)
- 键盘导航(← → Home End)
- 触屏滑动
- 幻灯片计数器(1-indexed)
- localStorage 持久化当前页码
- print-to-PDF(一页一张)
- 自动挂 `data-screen-label` 和 `data-om-validate`
- speaker notes postMessage 转发

### 用法

```html
<script src="deck_stage.js"></script>

<deck-stage>
  <section data-screen-label="01 Title">...</section>
  <section data-screen-label="02 Agenda">...</section>
  <section data-screen-label="03 Content">...</section>
</deck-stage>
```

### 强制约定
- 每个 slide 是 `<deck-stage>` 的 **直接子** `<section>`
- `data-screen-label` **1-indexed**(`"01 Title"` 而非 `"00 Title"`)
- `<script type="application/json" id="speaker-notes">` 放在 head 里(如需备注)

---

## 三、`design_canvas.jsx` · 多选项画布

### 功能清单
- 网格 layout,自动适配变体数
- 每个 cell 带 label
- 支持标注 dimension(这个变体在探索什么)
- 统一滚动容器

### 用法

```jsx
<DesignCanvas>
  <CanvasCell label="Variant 1: Classic SaaS">
    <VariantA />
  </CanvasCell>
  <CanvasCell label="Variant 2: Card-First">
    <VariantB />
  </CanvasCell>
  <CanvasCell label="Variant 3: Editorial">
    <VariantC />
  </CanvasCell>
</DesignCanvas>
```

### 用于
- E04 wireframe explorer (多变体对比)
- 任何"一眼看全部"的静态对比

---

## 四、`ios_frame.jsx` / `android_frame.jsx` · 设备框架

### 功能清单
- 状态栏(时间、电量、信号)
- 动态岛 / notch (iOS)
- 键盘弹出(当 input focused)
- Safe area 处理
- 导航栏 / tab bar(按需)

### 用法

```jsx
<IOSFrame>
  <YourAppContent />
</IOSFrame>
```

### 禁止事项
- **不要自己画 bezel** —— 用 starter,它已处理好 notch / dynamic island / 安全区
- 不要强改状态栏时间(保持默认自然感)

---

## 五、`macos_window.jsx` / `browser_window.jsx` · 桌面窗口

### 功能清单
- macOS:traffic lights(红黄绿)、title bar、窗口 shadow
- Browser:tab 栏、URL bar、返回/前进 buttons
- 支持明/暗主题

### 用法

```jsx
<MacOSWindow title="Your App">
  <AppContent />
</MacOSWindow>

<BrowserWindow url="https://yourbrand.com" title="Your Brand">
  <WebContent />
</BrowserWindow>
```

---

## 六、`animations.jsx` · 动画引擎

### 功能清单
- `<Stage>`:自动缩放 + 黑底 letterbox + 底部 scrubber + play/pause + localStorage 时间持久化
- `<Sprite start end>`:时间区间控制(元素在 [start, end] 秒之间存在)
- `useTime()` hook:当前时间(相对 Stage)
- `useSprite()` hook:当前 sprite 的 local time
- `Easing`:预设曲线(linear/easeIn/easeOut/easeInOut/spring/bounce)
- `interpolate(t, [t0,t1], [v0,v1], easing)`:核心插值函数
- 入场/出场 primitives:`<Entry type="fadeIn" />` / `<Exit type="slideOut" />`

### 用法

```jsx
<Stage width={1920} height={1080}>
  <Sprite start={0} end={5}>
    <Scene1 />
  </Sprite>
  <Sprite start={5} end={12}>
    <Scene2 />
  </Sprite>
</Stage>
```

### 回退
仅当 starter 确实无法覆盖时,退化到 Popmotion (`popmotion@11.0.5`),但必须先证明 starter 不够。

---

## 七、组合使用的最佳实践

### 7.1 Deck 里嵌 Animation
```jsx
<deck-stage>
  <section data-screen-label="01 Intro">
    <Stage width={1920} height={1080}>
      ...animated content...
    </Stage>
  </section>
</deck-stage>
```
⚠️ 注意 deck_stage 的 scale 与 Stage 的 scale 会嵌套 —— 最好在动画 slide 上 `data-noscale`,只让 Stage 管。

### 7.2 Design Canvas 里嵌原型
```jsx
<DesignCanvas>
  <CanvasCell label="iOS Version">
    <IOSFrame>...</IOSFrame>
  </CanvasCell>
  <CanvasCell label="Android Version">
    <AndroidFrame>...</AndroidFrame>
  </CanvasCell>
</DesignCanvas>
```

### 7.3 Browser Window + 响应式内容
```jsx
<BrowserWindow url="...">
  <YourLandingPage />
</BrowserWindow>
```
让 `YourLandingPage` 本身响应式,`BrowserWindow` 只提供 chrome.

---

## 八、何时不用 Starter

- 极短实验片段(< 50 行,单一元素演示)→ 直接手写
- 纯静态一屏产出(无交互,无多屏,无动画)→ 直接手写
- 平台不支持 React/Babel 的场景 → 用 vanilla 实现

**但默认选择 Starter**。偏离必须有理由。

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
