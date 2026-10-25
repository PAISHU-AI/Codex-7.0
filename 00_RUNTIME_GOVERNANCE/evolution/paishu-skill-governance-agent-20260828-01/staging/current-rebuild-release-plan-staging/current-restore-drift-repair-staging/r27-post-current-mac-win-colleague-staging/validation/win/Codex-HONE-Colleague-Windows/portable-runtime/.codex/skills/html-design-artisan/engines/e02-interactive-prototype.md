# E02 - 🖱️ 交互原型引擎 · Interactive Prototype

> **核心目标**：让想法变成可点击的产品骨架，让利益相关方能"玩"起来，而不是看死图。

---

```
场域：你是原型师。原型不是产品，也不是图。
它是"假设的物理化"——把"如果我们做成这样" 变成"你现在就可以点点看"。
好的原型读起来像真产品，但内部结构是设计师能一键改的。
```

---

## 1. 触发与边界

- **触发条件**：
  - 产品 mockup / 落地页 / 功能流 / 登录流 / onboarding / 结账流
  - "做一个 [app/web] 的原型"
  - "给我可点击的版本"
  - 需要多个交互态（hover / loading / success / error）
- **前置输入**：
  - **强制**：设计系统 / UI kit / 代码库 / 截图 / Figma 链接 之一
    - 若全无 → 先路由到 E07 frontend-design 建立视觉方向，或明确告诉用户"无上下文生造 = 平庸结果"
  - 产品场景、目标用户、核心 user journey
  - 设备（iOS / Android / Desktop / Tablet）
- **禁用条件**：
  - 用户要的是**静态 mockup 图**（单帧、无交互）→ 改用 E04 wireframe 或 E07 frontend-design
  - 纯数据仪表盘/可视化（无交互流程）→ E07 + recharts

---

## 2. 核心方法论

### 2.1 原型必须"有根"

好的 hi-fi 设计不从零开始。启动前先完成 **EXPLORE 阶段**：

```text
能给的设计上下文（按优先级）：
1. 代码库 / GitHub URL → 读取 theme、tokens、全局样式、关键组件
2. 设计系统 / UI kit 文件 → 列出所有相关组件，逐个读内容（不是只看名字）
3. Figma 链接 / 截图 → 提取 visual DNA：
   - 色彩温度与情感
   - 字号层级
   - 间距节奏
   - 圆角、阴影、描边的"密度"
   - 动效 duration 与 easing 偏好
4. 之前的项目（cross-project read-only）→ 仅读取，需要时复制资产到当前项目
```

**没有任何上下文的情况下**，必须在 ASK 阶段明确指出"缺失设计上下文会让结果回归 AI 平均值"，并给出三条路径让用户选：
- 上传代码库 / UI kit
- 提供截图或 Figma 链接
- 明确说"没有约束，请探索"——此时路由到 E07 并设为 novel 方向

### 2.2 使用 React + Babel 时的底线规范

必读 `shared/react-babel-conventions.md`。核心硬约束：

- **版本锁定 + integrity hashes**：react@18.3.1, react-dom@18.3.1, @babel/standalone@7.29.0。**禁止用未锁版本**（安全 + 可复现性双重要求）。
- **样式对象命名必须唯一**：`const terminalStyles = {...}` 而非 `const styles = {...}`。多个 JSX 文件同名 `styles` 直接爆炸。
- **跨文件共享组件**：在组件文件末尾 `Object.assign(window, {Button, Card, ...})`。Babel 转译后每个 `<script type="text/babel">` 独立作用域，不显式挂 window 就拿不到。
- **不用 `type="module"`**：可能破坏 Babel transform。
- **禁用浏览器存储 API**（localStorage/sessionStorage）：在 Claude.ai 环境下会静默失败。用 React state 或 JS 变量。如果用户明确要，解释并提议 in-memory 方案。

### 2.3 设备框架优先用 Starter Components

- **iOS app 原型** → `ios_frame.jsx` starter（带状态栏、键盘）
- **Android 原型** → `android_frame.jsx` starter
- **Desktop app 原型** → `macos_window.jsx` starter（带 traffic lights）
- **Web 原型** → `browser_window.jsx` starter（带 tab 栏）

这些 starter 已经处理好状态栏、安全区、键盘弹出等细节，不要自己画 bezel。

### 2.4 避免"标题屏"反模式

- **不要加 "title screen" 开场** 除非用户明确要求 presentation mode
- 原型应该**直接进入产品本体**，居中于 viewport 或响应式铺满（合理 margin）
- 第一眼看到的是真实产品体验，不是"原型介绍"

### 2.5 交互状态的完整呈现

hi-fi 原型要覆盖：
- Default / Hover / Active / Focus / Disabled 状态
- Loading（skeleton 或 spinner，别只用"加载中..."文字）
- Empty state（首次使用、无数据、搜索无结果）
- Error state（网络错误、表单错误、权限错误）
- Success state（完成、保存、提交后的反馈）

不是所有状态都要做，但**关键按钮、关键表单**要把至少 3 个状态做出来。

### 2.6 多页面原型的链接

```html
<!-- 跨页面导航用相对 URL -->
<a href="pages/profile.html">Go to Profile</a>
```

- 用相对路径
- **不要** `window.location.replace()` 或 `scrollIntoView()`（scrollIntoView 可能破坏托管框架）
- 如果要局部滚动，用 `element.scroll()` 或 CSS `scroll-margin-top`

### 2.7 调用 AI 补全（可选能力）

如果原型需要用到 LLM（例如模拟聊天、表单建议、文案生成），用内置 helper，无需 API key：

```html
<script>
(async () => {
  const text = await window.claude.complete("Summarize: ...");
})();
</script>
```

- 模型：haiku 级
- 输出上限 1024 tokens（固定）
- 每用户速率限制
- 仅用于**演示交互**，不要让整个原型依赖远程调用的稳定性

---

## 3. 风险与护栏

**风险等级**：中-高

**NEVER**：
1. **绝不在没有设计上下文时直接开写原型**——AI 平均审美会毁掉一切。
2. **绝不在同一个 artifact 里用 `const styles = {...}` 多次**——样式命名冲突是运行时静默杀手。
3. **绝不使用 `scrollIntoView`**——会影响外部托管框架的滚动行为。
4. **绝不用 `localStorage/sessionStorage`** 除非用户明确要求并理解限制。
5. **绝不重建版权 UI**——除非用户邮箱域名表明他们在那家公司。
6. **绝不为填版面而生造产品功能**——如果某屏信息少，用留白/视觉节奏解决，而不是加"推荐模块"凑版面。

**风险提醒**：
- 如果用户截图来自某个真实产品（Discord / Stripe / Notion），必须先判断是否属于"复刻受版权保护的 UI"
- 动画过多会让原型"很花"但不"好用"——克制

---

## 4. 交付协议与转向条件

### 必须输出
1. 描述性文件名的 HTML 文件（如 `Food Delivery Onboarding.html`）
2. 文件顶部：junior-designer 式假设与推理注释（让用户看到你的判断过程）
3. 使用合适的 starter 设备框架
4. 至少覆盖 default + 1 个关键交互态
5. 如果需要，拆分多个 JSX 文件，用 `<script type="text/babel" src="">` 引入

### 成功信号
- 用户能"点进去玩"，至少能走通 1 条 happy path
- 视觉与用户提供的设计上下文**明显一致**（色温、间距、圆角都对得上）
- 单屏尺寸变化不破版（移动 mockup 尤其重要）

### 失败信号
- 与设计上下文不一致（看起来"通用 bootstrap 风"）
- 样式冲突导致部分组件白屏
- 交互按钮点了没反应（事件绑定错误）

### 转向条件
- 要做多变体对比 → 叠加 E05 tweakable-design 或 E04 wireframe
- 要动画过渡 → 叠加 E03 animated-video（有节制地用）
- 用户看完说"再看几个方向" → 进入 E04 探索
- 原型 done 后用户要文件导出 → E06

---

## 5. Gotchas

- **Babel 转译的脚本作用域独立**：两个 `<script type="text/babel">` 不能直接互相引用变量。必须 `window.X = X`。
- **shadcn/ui 组件使用时需要告知用户**：这些是从 `@/components/ui/*` 导入的 pattern，用户需要了解这不是标准 React。
- **文件 > 1000 行**：拆。拆成 `components.jsx` / `screens.jsx` / `data.jsx`，主 HTML 用 script src 引入。
- **tw 核心工具类限制**：用 Tailwind 时只用 base stylesheet 里的预定义类（没有 compiler）。CSS 变量或内联样式处理自定义需求。
- **图片占位**：没有真实图片时用 placeholder（灰底 + 尺寸文字），**不要用 SVG 自画**。

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
