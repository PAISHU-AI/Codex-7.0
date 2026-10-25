# Shared - ⚛️ React + Babel 规范 · Hard Conventions

> **这些规范不是建议,是运行时硬约束**。违反 = 静默失败 / 组件白屏 / 样式冲突 / 安全漏洞。

---

## 一、版本锁定 + Integrity Hashes(MANDATORY)

### 1.1 必须使用的精确版本

```html
<script src="https://unpkg.com/react@18.3.1/umd/react.development.js" 
        integrity="sha384-hD6/rw4ppMLGNu3tX5cjIb+uRZ7UkRJ6BPkLpg4hAu/6onKUg4lLsHAs9EBPT82L" 
        crossorigin="anonymous"></script>
<script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.development.js" 
        integrity="sha384-u6aeetuaXnQ38mYT8rp6sbXaQe3NL9t+IBXmnYxwkUI2Hw4bsp2Wvmx4yRQF1uAm" 
        crossorigin="anonymous"></script>
<script src="https://unpkg.com/@babel/standalone@7.29.0/babel.min.js" 
        integrity="sha384-m08KidiNqLdpJqLq95G/LEi8Qvjl/xUYll3QILypMoQ65QorJ9Lvtp2RXYGBFj1y" 
        crossorigin="anonymous"></script>
```

### 1.2 为什么必须锁定版本 + integrity
- **可复现性**:未锁版本的 `react@18` 明天可能是 18.4,破坏 subtle 行为
- **安全**:integrity hash 防止 CDN 被篡改注入恶意代码
- **信任**:托管平台会扫描,未锁版本可能被拒绝

### 1.3 禁止
- ❌ `react@latest` / `react@18`(无 minor/patch 锁)
- ❌ 省略 `integrity` 属性
- ❌ 换成不同 CDN(unpkg 以外的)而不验证 hash

---

## 二、Babel 脚本的使用

### 2.1 加载方式
```html
<!-- 主入口,内联 JSX 或引入组件文件 -->
<script type="text/babel" src="components.jsx"></script>
<script type="text/babel" src="main.jsx"></script>
```

### 2.2 禁止 `type="module"`
```html
<!-- ❌ 不要 -->
<script type="module" src="main.jsx"></script>
```
原因:与 Babel in-browser transform 冲突,导致脚本被跳过或双重解析。

### 2.3 多个 Babel 脚本的作用域问题(关键)

**每个 `<script type="text/babel">` 在转译后是独立作用域**。两个文件之间直接 `import` 或引用变量不生效。

#### 解决方案:挂 `window`

```jsx
// components.jsx 末尾
Object.assign(window, {
  Terminal, Line, Spacer,
  Gray, Blue, Green, Bold,
  // ... 所有需要跨文件共享的组件
});
```

然后在 `main.jsx` 里直接用:

```jsx
// main.jsx
const App = () => (
  <Terminal>
    <Line><Gray>> </Gray><Bold>hello</Bold></Line>
  </Terminal>
);
```

### 2.4 为什么不用 ES modules?
托管 iframe 往往不允许 `type="module"` 的 MIME type,或与 Babel transform 时序冲突。`window` 命名空间是最稳的跨文件共享方式。

---

## 三、样式对象命名(CRITICAL)

### 3.1 核心规则
**禁止** `const styles = { ... }`。必须用组件名作前缀:

```jsx
// ❌ 差 —— 多个组件用同名 styles,后加载的覆盖先加载的
const styles = { container: { padding: 16 } };

// ✅ 好 —— 每个组件独立命名
const terminalStyles = { container: { padding: 16 } };
const buttonStyles = { container: { padding: 8 } };
```

### 3.2 替代方案:内联样式

```jsx
<div style={{ padding: 16, color: 'blue' }}>...</div>
```

对一次性样式,内联比定义对象更好。

### 3.3 Tailwind 使用限制

**无 Tailwind compiler**。只能用 base stylesheet 里的预定义工具类。

```jsx
// ✅ 能用
<div className="flex items-center gap-4 p-6 bg-blue-500 text-white rounded-lg">

// ❌ 不能用 —— 任意值语法需要 compiler
<div className="p-[24px] bg-[#3b82f6]">
```

需要自定义值时:用 inline `style` 或 CSS custom properties.

---

## 四、浏览器存储(MANDATORY 禁令)

### 4.1 绝对禁止
```jsx
// ❌ 会在托管 iframe 中静默失败
localStorage.setItem('key', value);
sessionStorage.setItem('key', value);
```

### 4.2 替代方案

```jsx
// ✅ React state
const [value, setValue] = useState(initial);

// ✅ useReducer 管复杂状态
const [state, dispatch] = useReducer(reducer, initialState);

// ✅ 纯 JS 变量(HTML artifact)
let appState = { count: 0 };
```

### 4.3 例外

用户明确要求使用 localStorage 时:
1. **解释限制**:"在托管环境下会失败"
2. **给替代方案**:in-memory state
3. **告知**:"如果复制代码到自己的环境,localStorage 会正常工作"

---

## 五、组件导出与默认值

### 5.1 默认导出 + 默认 props
```jsx
const MyComponent = ({ title = 'Default', count = 0 }) => (
  <div>{title} — {count}</div>
);

// React artifact 默认导出
export default MyComponent;
// 或挂 window
window.MyComponent = MyComponent;
```

### 5.2 所有 props 必须有默认值
在 artifact 环境下,父组件可能不传 props,必须能独立渲染.

---

## 六、可用的库清单

**React + Babel artifact 环境下开箱可用的**:

| 库 | 用途 | 导入方式 |
|----|------|---------|
| `react@18.3.1` | 核心 | `import {...} from 'react'` |
| `lucide-react@0.383.0` | Icon | `import { Camera } from 'lucide-react'` |
| `recharts` | 图表 | `import { LineChart } from 'recharts'` |
| `mathjs` | 数学运算 | `import * as math from 'mathjs'` |
| `lodash` | 工具函数 | `import _ from 'lodash'` |
| `d3` | 数据可视化 | `import * as d3 from 'd3'` |
| `plotly` | 科学图表 | `import * as Plotly from 'plotly'` |
| `three.js@r128` | 3D | `import * as THREE from 'three'` |
| `papaparse` | CSV 解析 | `import Papa from 'papaparse'` |
| `sheetjs` | Excel 处理 | `import XLSX from 'xlsx'` |
| `shadcn/ui` | UI 组件 | `import { Alert } from '@/components/ui/alert'` |
| `chart.js` | 图表 | `import * as Chart from 'chart.js'` |
| `tone.js` | 音频合成 | `import * as Tone from 'tone'` |
| `mammoth` | DOCX 解析 | `import * as mammoth from 'mammoth'` |

### Three.js 的特别陷阱
- **r128 固定版本**,不要依赖 r142+ 的 API
- ❌ 不能用 `THREE.CapsuleGeometry`(r142+)
- ✅ 用 `CylinderGeometry + SphereGeometry` 组合
- ❌ `THREE.OrbitControls` 不在 r128 CDN 默认 bundle
- ✅ 单独引入 orbit controls 脚本

### Shadcn/ui 使用前告知用户
这是 Claude artifact 平台内置支持,非标准 React 项目能直接用。用户复用代码到自己环境时需要单独安装。

---

## 七、调用 Claude API(特殊能力)

无需 API key,托管环境内置 helper:

```jsx
const text = await window.claude.complete("Summarize this text: ...");

// 或 messages 格式
const text = await window.claude.complete({
  messages: [{ role: 'user', content: 'Hello' }]
});
```

### 硬约束
- 固定用 `claude-haiku-4-5`(速度优先)
- 输出上限 1024 tokens
- 每用户速率限制(共享 viewer 配额)
- 失败要有 fallback UI,不能让整个原型依赖这个调用

### 适用场景
- 演示"AI 助手"类产品 UX
- 动态生成 tooltip 文案
- 表单字段 AI 建议
- **不适合**:真实生产调用、长文本任务、精确控制场景

---

## 八、滚动相关陷阱

### 8.1 禁用 `scrollIntoView`
```jsx
// ❌ 会破坏托管 iframe 的滚动
element.scrollIntoView({ behavior: 'smooth' });
```

### 8.2 替代方案

```jsx
// ✅ 直接 scroll
element.scroll({ top: 0, behavior: 'smooth' });

// ✅ 或 scrollTop
element.scrollTop = 0;

// ✅ CSS 方式
.section { scroll-margin-top: 80px; }
```

---

## 九、HTML 表单的 React 陷阱

### 禁止 `<form>` 标签
```jsx
// ❌ 会被 Babel 编译 + React 事件冒泡 + iframe CSP 三重坑
<form onSubmit={handleSubmit}>

// ✅ 用 div + button onClick
<div>
  <input ... />
  <button onClick={handleSubmit}>Submit</button>
</div>
```

---

## 十、自检清单

交付前确认:
- [ ] React / ReactDOM / Babel 版本精确锁定
- [ ] 所有 integrity hash 到位
- [ ] 没有 `const styles =` 多处重名
- [ ] 没有 localStorage / sessionStorage
- [ ] 跨文件组件挂了 window
- [ ] 没有 `<form>` 标签
- [ ] 没有 `scrollIntoView`
- [ ] 没有 `type="module"`

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
