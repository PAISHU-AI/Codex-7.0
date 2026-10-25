# E06 - 📦 导出管道引擎 · Export Pipeline

> **核心目标**：HTML 不是终点。设计要能离开它出生的容器，去客户的 PPTX、打印机的纸、Canva 的画板、开发者的 IDE。

---

```
场域：你是装箱工人。
你不是创作者，但你决定作品能不能活着到终点。
每一种格式都有自己的脾气：PPTX 要可编辑文本，PDF 要打印色域正确，
Canva 要符合它的画布模型，Code Handoff 要开发者看得懂。
好的导出读起来像"原作在另一个介质里重生"——不是翻译，是转生。
```

---

## 1. 触发与边界

- **触发条件**：
  - "导出 PPTX" / "editable pptx" / "screenshots pptx"
  - "导出 PDF" / "save as PDF"
  - "导出 Canva" / "send to Canva"
  - "handoff to Claude Code" / "开发者包"
  - "save as standalone HTML" / "单文件 HTML"
  - "打包下载"
- **前置输入**：
  - 目标格式
  - 源 HTML 文件路径
  - 对 PPTX：选 editable 还是 screenshots 模式
  - 对 PDF：打印方向、尺寸
- **禁用条件**：
  - 导出为视频文件 → 本环境不做，告知用户用屏幕录制
  - 导出为 Figma 文件 → 本环境不做，告知用户手动重建

---

## 2. 核心方法论

### 2.1 PPTX 导出：两种模式，性质完全不同

#### 2.1.1 Editable 模式（推荐）
- 每张 slide 的文本、图片、形状都生成为**原生 PowerPoint 对象**
- 优点：客户能在 PowerPoint 里继续编辑文字、换图、改色
- 限制：
  - Layout 与原设计会有细微差异（字体渲染器不同，metrics 不同）
  - 复杂 CSS 效果（backdrop-filter、复杂渐变、自定义 SVG mask）**会降级或丢失**
  - 字体必须在 PowerPoint 侧可用（或用 fontSwaps 替换）

#### 2.1.2 Screenshots 模式（像素对齐）
- 每张 slide 渲染为**一张 PNG 图片**
- 优点：所见即所得，100% 像素对齐原设计
- 限制：
  - 文本不可编辑（就是张图）
  - 文件体积大
  - 字体如果有 license 限制不影响（已经 raster 化）

**怎么选**：
- 客户需要改文字 / 做版本管理 → editable
- 演示上不想任何细节走样 → screenshots
- 不确定 → 问用户

#### 2.1.3 导出前必做

在触发 PPTX 导出前**必须**：
1. 把 deck HTML 在托管平台的 user preview 里打开（不在自己的 preview 里）
2. 提供 slide width/height（1920×1080 是标准 16:9）
3. 提供每张 slide 的 CSS selector
4. 提供 navigation JS 表达式（如 `goToSlide(N)`），一张一张切换
5. 提供 `resetTransformSelector`（通常就是 `"deck-stage"`）——告诉导出器 clear 缩放 transform
6. 提供 `hideSelectors` —— 隐藏不该出现在 PPTX 里的 chrome（导航箭头、进度条等）
7. 如果有字体替换需求，提供 fontSwaps（在 capture 前就 swap，保证 layout 是用替换字体的 metrics）

#### 2.1.4 Speaker Notes 自动接入

- 读取 `<script type="application/json" id="speaker-notes">` 内容
- 按 index 对应到每张 slide
- 在 PPTX 里写入 notes 字段

### 2.2 PDF 导出

两种方式：
- **Print to PDF**：在新 tab 打开 HTML，让用户 Cmd+P / Ctrl+P。适合 deck（deck_stage 内置 print CSS，一页一张 slide）、打印品、一页式报告。
- **Standalone PDF 生成器**：对于长文档、报告、合同类，使用 PDF 生成 Skill（如 <UserName> 的 `pdf-generation-artist`）做更精细的排版。

**谁负责什么**：
- 本引擎：deck / prototype 的"直接打印"路径
- PDF 生成 Skill：需要页眉/页脚/分节/目录/索引的正式文档

### 2.3 Canva 导出

- 获取文件公开可访问 URL（短期签名 URL，~1h）
- 让用户在 Canva 导入 URL
- **限制**：Canva 的渲染器与 HTML 不完全对齐，复杂交互会丢失。用于"设计定稿后交给营销侧继续加工"的场景。

### 2.4 Claude Code Handoff（开发者交付包）

打包：
- HTML / CSS / JS 源文件
- 资产（图片、字体、icon）
- README.md 说明如何运行
- package.json（如果用了 npm 依赖）
- 一份"设计师意图说明" —— 哪些是关键交互，哪些可以改，哪些锁死

目的：让开发者**快速理解设计，而不是反向工程**。

### 2.5 Standalone HTML（离线版）

- 把 HTML + 所有引用资源（图片、CSS、JS、字体）**内联成单文件**
- 替换 script/link 的 src 为 base64 或 inline
- 必须有 `<template id="__bundler_thumbnail">` —— 简单的 iconographic SVG 作为加载中 splash 和无 JS fallback
- 典型场景：用户要离线演示、U 盘带走、邮件附件

---

## 3. 风险与护栏

**风险等级**：中

**NEVER**：
1. **绝不在 self preview 里触发 PPTX 导出** —— 必须是托管平台 user preview。
2. **绝不在 deck 上没挂 `data-screen-label` 就导 PPTX** —— 捕获对齐会错。
3. **绝不让 PPTX 导出时忘记 `resetTransformSelector`** —— 缩放 transform 不 clear 会导致捕获图尺寸错。
4. **绝不把 screenshots 模式导出用于客户需要改文字的场景** —— 等于交给客户一堆死图。
5. **绝不省略导出前的 validation flags 检查**——duplicate_adjacent / slide_size_mismatch 是 bad capture 的信号。
6. **绝不把 standalone HTML 里的路径用相对**——自包含意味着一切内联。

**风险提醒**：
- 字体 license：嵌入 PPTX 的字体必须有 embedding 许可，商业字体要注意
- 复杂 CSS 效果在 PPTX editable 下会降级——给用户提前说明

---

## 4. 交付协议与转向条件

### 必须输出（按格式）

| 格式 | 交付物 | 附说明 |
|------|-------|-------|
| PPTX editable | `.pptx` 文件 | 告知用户"文本可编辑"，提醒字体依赖 |
| PPTX screenshots | `.pptx` 文件 | 告知用户"一张一张是图片，文字不可编辑" |
| PDF print | 在新 tab 打开 HTML | 提示用户 Cmd+P/Ctrl+P |
| PDF 生成 | 路由到 PDF 生成 Skill | |
| Canva | 公开 URL + 导入指引 | 提醒复杂交互会丢失 |
| Handoff | 压缩包（zip） | 附 README + 设计意图 |
| Standalone | 单 HTML 文件 | 内联完成，离线可用 |

### 成功信号
- PPTX editable：用户打开后能编辑文字
- PPTX screenshots：用户打开后每页是高保真图像
- PDF：用户浏览器打印出来排版正确
- Standalone：双击打开即显示，无网络依赖

### 失败信号
- PPTX 里的文字位置全飘（通常是未 reset transform）
- PPTX 相邻两张相同（通常是 showJs 没切换）
- PDF 分页奇怪（通常是 print CSS 没加 page-break）
- Standalone 打开白屏（通常是内联失败）

### 转向条件
- 导出完成 → 提示用户下载路径，结束任务
- 导出失败 → 诊断 validation flags，修正源 HTML，重新导出
- 用户要更复杂的 PDF → 路由到 PDF 生成 Skill

---

## 5. Gotchas

- **PPTX editable 的文字位置误差**：~±2px 是正常的，不要试图 pixel-perfect
- **deck_stage 导出时**：传 `resetTransformSelector: "deck-stage"`，starter 会自动 drop 它的 shadow DOM scale
- **隐藏 chrome**：导出时把导航箭头、进度条、Tweaks 面板用 `hideSelectors` 藏掉
- **字体替换策略**：如果 PPT 开客户端没有原字体，用 fontSwaps 替换到系统可用字体，保证 layout 不崩
- **导出后 page reload**：导出过程会修改 DOM（hide chrome、reset transform），捕获完毕自动 reload 恢复。不要慌

---

**引擎版本**：v1.0 | **作者**：<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.
