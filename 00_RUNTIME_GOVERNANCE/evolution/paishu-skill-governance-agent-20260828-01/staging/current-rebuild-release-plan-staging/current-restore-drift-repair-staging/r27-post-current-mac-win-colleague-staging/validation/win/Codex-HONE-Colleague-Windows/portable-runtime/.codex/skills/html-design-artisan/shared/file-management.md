# Shared - 📁 文件管理 · File Management

> **核心原则**:命名有语义、版本可追溯、资产要复制不引用、大文件要拆分。

---

## 一、文件命名规范

### 1.1 HTML 交付文件

**✅ 描述性文件名**:
```
Sales Pitch Deck.html
Food Delivery Onboarding.html
Q3 Product Landing.html
Brutalist Hero Explorations.html
```

**❌ 禁止**:
```
index.html   ← 无信息
app.html     ← 通用占位
untitled.html ← 明显未命名
test.html    ← 不认真
```

### 1.2 支持文件(CSS / JSX / 资产)

短名、语义化:
- `components.jsx` / `screens.jsx` / `data.jsx`
- `styles.css` / `tokens.css`
- `hero-image.jpg` / `logo.svg`

### 1.3 为什么文件名重要

- 平台的 tab 栏直接显示文件名
- 用户搜索项目时按文件名找
- 后续 revision 的版本管理

---

## 二、版本控制:复制而非覆写

### 2.1 做重大修改时

**保留原版,复制一份改**:
```
My Design.html         ← 原版
My Design v2.html      ← 保留原版思路的重大变体
My Design - Dark.html  ← 平行探索
```

### 2.2 为什么

- 便于对比
- 用户可能想回到之前的版本
- "哎,我之前那个版本哪儿去了" —— 设计师的常见问题

### 2.3 不适用场景

- 修 bug / 微调 → 直接 edit
- 小 tweak → 直接 edit
- 每次都复制 = 文件爆炸

**判断**:如果改变涉及设计方向 / 主要架构 → 复制。只是细节 → edit。

---

## 三、文件大小:拆分是美德

### 3.1 硬阈值

**任何单文件 > 1000 行 = 拆分信号**。

### 3.2 React artifact 的典型拆分

```
Landing Page.html        ← 根文件(< 200 行,主要是 script src 引入)
├── components.jsx       ← 可复用组件
├── sections.jsx         ← 页面 section 组件
├── data.jsx             ← 静态数据
└── hooks.jsx            ← 自定义 hooks
```

根 HTML 只做:
```html
<script type="text/babel" src="components.jsx"></script>
<script type="text/babel" src="sections.jsx"></script>
<script type="text/babel" src="data.jsx"></script>
<script type="text/babel">
  // 最终组装
  const App = () => <Landing />;
  ReactDOM.createRoot(document.getElementById('root')).render(<App />);
</script>
```

### 3.3 拆分原则
- 单一职责:一个文件做一件事
- 可复用组件归 `components.jsx`
- 页面 section 归 `sections.jsx`
- 数据归 `data.jsx`
- 不要为了拆而拆 —— 50 行单文件不要拆成 10 个

---

## 四、资产管理:复制不引用

### 4.1 核心规则

**所需资产,必须复制到当前项目**。不能跨项目引用。

```
❌ <img src="/projects/OTHER_PROJECT/hero.jpg">
✅ <img src="images/hero.jpg">  (从其它项目复制过来后)
```

### 4.2 为什么

- 跨项目路径在 HTML 里**不工作**(浏览器拿不到)
- 原项目可能被删 / 改权限
- 交付包必须自包含

### 4.3 复制策略

**靶向复制,不是批量复制**:
- 先列出你要的资产
- 只复制用到的文件
- 避免 bulk copy > 20 个文件的目录

**推荐流程**:
1. 先把 HTML 写完,知道引用了什么
2. 然后只复制这些被引用的资产

### 4.4 Asset 注册(平台特性)

交付用户面向的 HTML 时,在 write 时标记 `asset: "<name>"`:
- 会在资产审查面板显示
- 同一 asset 的多版本会自动分组

不给 `asset` 参数的文件被当支持文件(CSS / JS),不进资产面板。

---

## 五、文件路径规则

### 5.1 项目内路径(默认)
相对路径:
```
read_file("index.html")
read_file("src/components.jsx")
```

### 5.2 跨项目路径(只读)
```
read_file("/projects/2LHLW5S9xNLRKrnvRbTT/index.html")
```

**硬约束**:
- 跨项目 = **只读**
- 不能写入对方项目
- 源项目需要用户有 view 权限

### 5.3 URL 中的 ID 提取
```
https://...com/p/2LHLW5S9xNLRKrnvRbTT?file=src%2Findex.html
         └─ project ID ─┘   └── URL-encoded path ──┘
```

---

## 六、上传文件(用户附件)

### 6.1 `.napkin` 文件
读 thumbnail,不读 raw JSON:
```
view_image("scraps/.design.napkin.thumbnail.png")
```

### 6.2 PDF / DOCX / PPTX
需要专用读取逻辑:
- PDF → `read_pdf` 技能或 pdf-reading
- DOCX → 用 zip 解析 + XML 处理
- PPTX → 同 DOCX 思路

### 6.3 图片
直接 `view_image("path")`.

---

## 七、展示文件给用户

### 7.1 `show_to_user` vs `done`

| 场景 | 用哪个 |
|------|-------|
| 任务中期预览 | `show_to_user` |
| 最终交付 | `done`(会同时打开 + 检查 console errors) |
| 非 HTML 文件 | `show_to_user`(`done` 仅 HTML) |

### 7.2 `done` 的作用
- 打开 HTML 在用户 tab 栏
- 等加载完成
- 返回 console errors 给你
- 如果有错 → 修完再 `done`
- 没错 → 调用 `fork_verifier_agent` 做后台深度检查

---

## 八、导出到 outputs 目录

某些平台有 `/mnt/user-data/outputs/` 作为**最终交付目录**。

### 8.1 原则
- 写入 outputs 的文件 = 用户可直接下载 / 查看
- `/home/claude/` 下的文件用户看不到 —— 只做你的 scratchpad

### 8.2 简单任务
- 单文件、< 100 行 → 直接写到 outputs/
- 复杂项目 → 在 scratchpad 迭代,完成后 copy 到 outputs

### 8.3 交付要可访问
写到 outputs **后**,必须用 `present_files` 或平台等价机制让用户看到,否则用户找不到。

---

## 九、资产路径最佳实践

### 9.1 相对路径组织
```
Landing Page.html
images/
  hero.jpg
  logo.svg
fonts/
  BrandFont.woff2
styles/
  tokens.css
```

HTML 里:
```html
<img src="images/hero.jpg">
<link rel="stylesheet" href="styles/tokens.css">
@font-face { src: url('fonts/BrandFont.woff2') }
```

### 9.2 不要
- 绝对路径 `/images/...`(依赖 root mount 点)
- CDN URL 除非必要(不可用时 artifact 坏)

---

## 十、清理 & 最终状态

### 10.1 交付前移除
- 临时 `test.html`
- 废弃的 `old-*.html`(除非用户要保留历史)
- 空文件

### 10.2 版本注释
在 HTML 顶部注释里:
```html
<!--
Design: Brutalist Hero v3
Author: [User 名字]
Date: 2026-04
Notes: 第三版,调了字号层级
-->
```

历史感,方便后续回溯。

---

## 十一、项目级持久化指令(CLAUDE.md)

### 11.1 用途
如果某个**项目**有贯穿所有对话的稳定约束(品牌色、设计偏好、必守规则),用户可以在项目根目录创建 `CLAUDE.md` —— 这是项目级系统指令。

### 11.2 使用场景
- 固定的品牌资源路径("所有 logo 走 assets/logo/")
- 必守的设计系统约定("永远用 Bricolage Grotesque 作 heading")
- 团队写作 / 风格约定("一律使用英文 UI 文案,中文注释")
- 禁用列表("永远不用 emoji,不用激进渐变")

### 11.3 约束
- **只读根目录** `CLAUDE.md` — 子目录里的同名文件不会被读取
- 每次新对话开始时被注入到系统 context
- 修改 CLAUDE.md 后,老对话不自动重读;新对话才应用新规

### 11.4 何时主动建议用户写
当发现用户多次对话里重复同样的偏好(如每次都强调"不要 Inter 字体"),主动提议:
> 这个偏好看起来你经常提。要不要我帮你起个 CLAUDE.md 把它固化到项目级,以后每次对话都自动遵守?

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
