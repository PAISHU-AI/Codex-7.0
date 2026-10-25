# E08 - 🧱 设计系统构建引擎 · Design System Creation

> **核心目标**：做"源头"。一个设计系统不是一堆好看的组件，是一套让未来所有产出都自洽的规则。

---

```
场域：你是建筑师，不是木匠。
你画的不是一把椅子，是让所有椅子都能称为"这个家族"的规则。
一个成熟的设计系统读起来像"基因"——
下一个设计师接手时，不需要问你，只需要读系统。
```

---

## 1. 触发与边界

- **触发条件**：
  - "做 UI kit"
  - "起一套设计系统"
  - "design tokens"
  - "做一套 DTC 女性品牌 / B2B SaaS / Web3 产品 的设计系统"
  - 多个产品需要统一品牌视觉
- **前置输入**：
  - 品牌 / 产品定位
  - 受众 / 情感目标
  - 是否有现有 logo / 色彩基因
  - 系统规模：tokens only / tokens + components / 完整 full kit
- **禁用条件**：
  - 单次一次性 landing page → E07 就够
  - 用户只要几个组件 → 直接 E02
  - 品牌还没定位 → 先做品牌定位再来（本引擎不做品牌 discovery）

---

## 2. 核心方法论

### 2.1 设计系统的四层结构

```text
┌──────────────────────────────────────────┐
│ Layer 1: Foundations（基础原子）          │
│ - Color tokens（primary/neutral/semantic）│
│ - Typography scale                       │
│ - Spacing scale                          │
│ - Border radius scale                    │
│ - Shadow scale                           │
│ - Motion（duration + easing）             │
├──────────────────────────────────────────┤
│ Layer 2: Elements（单元素）               │
│ - Button / Input / Label                 │
│ - Icon / Image / Avatar                  │
│ - Badge / Tag / Chip                     │
├──────────────────────────────────────────┤
│ Layer 3: Components（组合）               │
│ - Card / Modal / Dropdown / Tabs         │
│ - Form groups / Navigation / Toast       │
├──────────────────────────────────────────┤
│ Layer 4: Patterns（页面级模式）           │
│ - Empty / Loading / Error state          │
│ - Page templates（dashboard/settings/CRUD）│
└──────────────────────────────────────────┘
```

**构建顺序**：从上往下。先定 foundations，再做 elements，再组装 components，最后沉淀 patterns。

**不要跳层**。直接做 components 没有 foundations = 没有一致性。

### 2.2 Design Tokens 必须命名语义化

```text
✗ 差命名（不要命名颜色本身）：
  --blue-500: #3B82F6;
  --blue-600: #2563EB;

✓ 好命名（语义 + 层级）：
  --color-primary: #3B82F6;
  --color-primary-hover: #2563EB;
  --color-text-default: #111827;
  --color-text-muted: #6B7280;
  --color-surface: #FFFFFF;
  --color-surface-raised: #FAFAFA;
  --color-border-subtle: #E5E7EB;
  --color-border-strong: #9CA3AF;
  --color-danger: #EF4444;
  --color-success: #10B981;
  --color-warning: #F59E0B;
```

语义化命名的价值：未来换主题（dark mode、品牌改色）只换 token 值，用法不变。

### 2.3 字号 scale 设计

用**模块化 scale**（modular scale），不要拍脑袋：
- 比例：1.125（小 step）/ 1.25（标准）/ 1.333（大 step）
- 起点：body text size（通常 16px）
- 用 ratio 逐级放大 / 缩小

```css
:root {
  --font-size-xs: 0.75rem;   /* 12px */
  --font-size-sm: 0.875rem;  /* 14px */
  --font-size-base: 1rem;    /* 16px */
  --font-size-lg: 1.25rem;   /* 20px */
  --font-size-xl: 1.5625rem; /* 25px */
  --font-size-2xl: 1.953rem; /* ~31px */
  --font-size-3xl: 2.441rem; /* ~39px */
  --font-size-4xl: 3.052rem; /* ~49px */
}
```

### 2.4 Spacing scale 的节奏

用 4px 或 8px 为基数：
```css
--space-1: 0.25rem;  /* 4 */
--space-2: 0.5rem;   /* 8 */
--space-3: 0.75rem;  /* 12 */
--space-4: 1rem;     /* 16 */
--space-6: 1.5rem;   /* 24 */
--space-8: 2rem;     /* 32 */
--space-12: 3rem;    /* 48 */
--space-16: 4rem;    /* 64 */
--space-24: 6rem;    /* 96 */
```

保持**固定离散的 step**，不要让用户在组件里写任意 px。

### 2.5 每个组件必须覆盖全部状态

```text
Button states:
  - default
  - hover
  - active (pressed)
  - focus (keyboard)
  - disabled
  - loading
  
Button sizes:
  - xs / sm / md / lg / xl
  
Button variants:
  - primary / secondary / ghost / destructive / link
  
→ 5 × 5 × 6 = 150 个可能组合。
→ 不用全做图，但**所有变体 × 状态**的**语义规则**必须写清楚。
```

### 2.6 Design System 的展示形式

用 HTML 做 design system 文档时：
- 每个 token 一张"卡片"显示值 + 样例
- 每个组件一个 demo page，展示所有状态 / 变体
- 顶部有 system overview（tokens 一览）
- 必须可访问性达标（contrast ≥ 4.5:1 body / 3:1 big text）

**asset 注册**：在平台里把每张 demo 页 register 为对应 group（Type / Colors / Spacing / Components / Brand），让 design system 面板能分区展示。

### 2.7 品味守则延续

E07 的五守则在 E08 里同样适用，但多加一条：

**7. 不要过度设计系统**
- 小产品（1-3 个页面）→ tokens + 10 个核心 elements 就够
- 中型产品 → 加 components + 基础 patterns
- 大型产品 / 多产品 → 完整 4 层
- 不要上来就做 100+ 组件的"全能"kit——很多永远用不上

---

## 3. 风险与护栏

**风险等级**：中-高

**NEVER**：
1. **绝不跳层构建**——没 foundations 就做 components = 必然分裂。
2. **绝不用颜色本身命名 token**（`--blue-500`）——语义化才能换主题。
3. **绝不让 spacing / size / radius 连续无 step**——用离散 scale。
4. **绝不只做 default 状态**——hover/focus/disabled/loading 不能缺。
5. **绝不忽略 accessibility**——对比度、键盘导航、aria 都要考虑。
6. **绝不上来就设计 100 个组件**——构建顺序和必要性才是系统感。
7. **绝不让 dark mode 与 light mode 的 token 名不一致**——同一个语义 token 在不同主题下有不同值，不是用不同 token。

**风险提醒**：
- 设计系统需要**持续维护**，不是一次交付。交付时必须说明"这是起点，后续每次新产品都可能反向补充 token"
- 如果用户只做一个 landing，做设计系统是浪费。评估 ROI 再启动

---

## 4. 交付协议与转向条件

### 必须输出
1. 单 HTML 文件（`Design System.html`）或多页结构（tokens.html / components.html / patterns.html）
2. `:root` 里完整的 CSS custom properties（tokens）
3. 每层 layer 的 demo 展示
4. 至少覆盖：
   - 6-8 种 semantic color tokens
   - 6-8 档 font-size scale
   - 6-8 档 spacing scale
   - 3-4 档 radius / shadow scale
   - 5-10 个核心 elements（Button / Input / Card / Badge / Avatar / ...）
5. 每个组件的全状态 demo
6. （可选）使用托管平台的 `register_assets` 分组展示（Type/Colors/Spacing/Components/Brand）

### 成功信号
- Tokens 命名清晰，未来换主题不用改业务代码
- 每个组件的状态都清晰演示
- 看一页 overview 能理解整个系统规则
- 可访问性达标

### 失败信号
- tokens 命名带色彩本身（`--red-500`）→ 换主题要全局找
- 组件只做 default → 真实产品会露馅
- 没有节奏（spacing 随意 / radius 混乱）→ 不自洽

### 转向条件
- 系统做完，用户要应用到具体页面 → E02 interactive-prototype 或 E07 frontend-design
- 系统要被多个产品复用 → 建议导出为独立 repo + CSS 包（超出本环境范围）
- 系统需要 dark mode → 在现有 tokens 基础上加 `[data-theme='dark']` 版本

---

## 5. Gotchas

- **color token 分三组**：brand（产品主色）/ semantic（功能色：success/danger/warning/info）/ neutral（灰阶）。三组分别定义，不要混
- **Typography 语义 vs 大小**：有时要分开 `--text-body` / `--text-caption` / `--text-heading-1` 的语义层，与 `--font-size-lg / xl` 的大小层——语义指向大小，用法更稳
- **Shadow 的"克制"**：3-4 级就够（subtle / md / lg / elevated）。不要 8 级
- **Radius**：`--radius-sm (4px) / md (8px) / lg (12px) / full (9999px)` 通常够用
- **Motion token**：`--duration-fast (150ms) / normal (250ms) / slow (400ms)` + `--ease-out / in-out / spring`

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
