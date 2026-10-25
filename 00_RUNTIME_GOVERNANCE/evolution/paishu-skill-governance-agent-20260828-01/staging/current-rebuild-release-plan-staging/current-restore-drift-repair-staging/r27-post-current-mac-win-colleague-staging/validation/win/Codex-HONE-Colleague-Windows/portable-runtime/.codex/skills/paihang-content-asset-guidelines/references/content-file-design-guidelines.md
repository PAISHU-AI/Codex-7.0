# <UserName> · Office 内容生成知识库（融合版）

> 本文件是一套**可移植的设计执行指令 + 通用内容规范**。任何 AI 助手在为 <UserName> 生成内容文件时，**必须严格遵循本规范**。
> 适用范围：PDF、PPT、Word、Excel、海报、HTML、图文卡片等一切对内或对外交付物。
> 优先级：**第一章「核心铁律」> 专项规范 > 通用规范**。冲突时以铁律为准。
> 版本：v3.0（<UserName> v2 规范 × 通用 Office 知识库融合）｜ Copyright © 2026 by <UserName>. All rights reserved.

---

## 第一章 · ⚖️ 核心铁律（最高优先级，不可绕过）

1. **字体只用思源家族**：标题/正文一律从「字体库 7 套」中选，基于思源黑体（Noto Sans CJK SC）/ 思源宋体（Noto Serif CJK SC）/ 思源等宽（Noto Sans Mono CJK SC）。
2. **零缺字**：严禁使用日文 Gothic（如 fonts-japanese-gothic.ttf）或任何缺简体字的字体。日文字体缺大量简体字（实测 571 常用字缺 166 个：换/级/务/业/红/势/验/动/线…），会导致文字丢失或留白。**这是硬错误。**
3. **先选 A1–A24 文档主题，再定视觉皮肤**：生成 HTML / PDF / PPT / Word 时，用户未指定风格也必须先根据主题、品牌、行业、受众和使用场景选择 `A1–A24` 文档主题；`A11 经典咨询` 只可作为结构、信息密度和叙事节奏的兜底，不得作为默认视觉方案，不得机械绑定米白酒红墨金。
4. **页边距舒展**：四边约 **22mm**，宁可内容往版心里缩，绝不为填满版面而收窄边距。
5. **三层分离**：**页面底色层（page background）／版心安全区（live area）／段落缩进（indentation）** 三者物理分离——页面底色必须覆盖整张纸或整块画布，不随版心、卡片、表格或段落缩进而收窄；缩进只作用于文字内容本身。
6. **署名**：通用基础 → `<UserName>`；设计类 → `<UserName> DESIGN`；完整版权 → `Copyright © 2026 by <UserName>. All rights reserved.`
7. **去痕**：对外交付物出货前清除内部痕迹（版本号、TODO、AP/FP 编号、内部注释、修订残留）。
8. **一致性 > 创意性，减法 > 加法，结论先行**：统一的平庸胜过混乱的惊艳；每删一个冗余元素，重点就清晰一分；核心信息 3 秒内可被捕获。
9. **最终输出规则唯一**：正式或准正式文件输出只以 `paihang-content-file-design/references/final-output-rule.md` 为唯一规则入口。旧 HTML 设计源、PDF / Word 默认排版、PPTX hook、跨格式视觉方法论和历史记忆规则已经吸收进最终规则；旧规范文件必须从执行路径删除，不得作为第二套标准读取。
10. **按用户需要选择交付格式并保留设计源**：输出 HTML、PDF、DOCX、PPTX、XLSX、Markdown、图片或其他格式组合，必须由用户需要或已接受的 carrier plan 决定；不得自动固定生成四件套、三件套或任何历史组合，也不得误解为只能输出单一格式。正式文件包必须保留设计源文件；被选中的载体共享内容源和视觉/语义合同，但按各自原生规则生成和 QA。

---

## 第二章 · 🖋️ 内容文档主题库 · A1-A24 标准主题

全部基于思源家族，零缺字。每套标注「标题字体·字重 + 正文字体·字重」与适用场景。文档主题只决定表达结构、字体气质、信息密度、版式语言、叙事节奏和打印行为；颜色、背景、主视觉和图表皮肤必须按主题、品牌、行业、受众和使用场景灵活决定。

| 编号 | 方案名 | 标题 | 正文 | 适用场景 |
|------|--------|------|------|----------|
| **A11** 结构兜底 | 经典咨询 | 思源宋体 Black | 思源黑体 Regular | 咨询/诊断报告、白皮书 |
| A12 | 现代极简 | 思源黑体 Black | 思源黑体 Light | 产品手册、科技品牌、提案 |
| A13 | 杂志编辑 | 思源宋体 ExtraLight | 思源黑体 Light | 品牌画册、高端杂志、作品集 |
| A14 | 科技系统 | 思源黑体 Black | 思源黑体 Regular + 思源等宽 Medium | AI、SaaS、平台、智能硬件、技术架构 |
| A15 | 文人书卷 | 思源宋体 Medium | 思源宋体 Light（全宋） | 文化机构、致辞、文学/国风 |
| A16 | 运营执行 | 思源黑体 Bold | 思源黑体 Regular | SOP、执行手册、落地计划、组织分工 |
| A17 | 数据复盘 | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Bold | 经营复盘、KPI 看板、Dashboard、月报季报 |
| A18 | 通讯简报 | 思源黑体 Bold（宽字距） | 思源黑体 Regular（宽字距） | 政企汇报、公文、内部简报 |
| A19 | 轻盈时尚 | 思源黑体 Light（宽字距） | 思源宋体 Light | 美妆快消、时尚品牌、邀请函 |
| A20 | 出版现代 | 思源宋体 SemiBold | 思源宋体 Regular | 深度长文、书籍、研究报告 |
| A21 | 投融资 IR | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Medium | BP、融资路演、上市公司材料、财务模型 |
| A22 | 政企产业 | 思源黑体 Bold | 思源黑体 Regular | 政府项目、央国企、产业园、招商引资 |
| A23 | 品牌发布 | 思源黑体 Black / 思源宋体 Black（二选一） | 思源黑体 Regular | 品牌提案、产品发布、招商介绍、市场发布 |
| A24 | 培训课程 | 思源黑体 Bold | 思源黑体 Regular | 课件、内训、工作坊、知识分享、操作教学 |

> **选型逻辑**：未指定 → 先判断主题/品牌/行业/受众/场景，再选择 `A1–A24`。若只有内容结构适合咨询论断、且没有更强行业/品牌/场景风格信号，可用 `A11 经典咨询` 作为结构兜底；视觉皮肤仍需另判。科技品牌/产品手册 → A12；高级留白/品牌内容 → A13；AI/平台/系统架构 → A14；文化温润 → A15；执行落地/SOP → A16；数据复盘/经营看板 → A17；端庄公文 → A18；轻奢时尚 → A19；出版长文 → A20；融资/IR → A21；政企产业/招商 → A22；品牌发布/市场发布 → A23；培训课程/工作坊 → A24。用户可直接报 A 系编号指定。

### 2.1 字重 → CSS font-weight 对照表

思源家族的静态字重（非可变字体）中，黑体与宋体字重**不对齐**：黑体有 Thin/DemiLight，宋体没有；宋体有 ExtraLight/SemiBold，黑体没有。二者仅在 Light/Regular/Medium/Bold/Black 五档重叠。

| 字重名 | font-weight | 思源黑体 | 思源宋体 |
|--------|-------------|:---:|:---:|
| Thin | 100 | ✓ | — |
| ExtraLight | 200 | — | ✓ |
| Light | 300 | ✓ | ✓ |
| DemiLight | 350 | ✓ | — |
| Regular | 400 | ✓ | ✓ |
| Medium | 500 | ✓ | ✓ |
| SemiBold | 600 | — | ✓ |
| Bold | 700 | ✓ | ✓ |
| Black | 900 | ✓ | ✓ |

### 2.2 ⚠️ 字重绑定的技术隐患（必须遵守）

思源静态字体通常按字重拆成不同 family name（如 `Noto Sans CJK SC Black`），而非靠 `font-weight` 数值动态选中：

```css
/* 危险写法：很多渲染环境会回退成 Regular，标题"看起来没变粗" */
h1 { font-family:'Noto Serif CJK SC'; font-weight:900; }
```

**正确做法二选一：**

1. **优先用可变字体**：`Noto Serif CJK SC VF` / `Noto Sans CJK SC VF`，同一 family 内 `font-weight` 原生可调，Chromium/Playwright 渲染最稳。
2. **静态字体显式 `@font-face` 绑定**：

```css
@font-face {
  font-family: '<UserName>-Serif';
  src: local('Noto Serif CJK SC Black');
  font-weight: 900;
}
@font-face {
  font-family: '<UserName>-Serif';
  src: local('Noto Serif CJK SC Regular');
  font-weight: 400;
}
/* 之后统一用 font-family:'<UserName>-Serif' + font-weight 调用 */
```

> 出货自检必含："标题字重是否真的渲染成了目标字重"——栅格化后肉眼核对粗细，不能只看代码写了 900。

### 2.3 各方案 CSS 速查

```css
/* A11 经典咨询（结构基型） */
.t { font-family:'Noto Serif CJK SC'; font-weight:900; }
.b { font-family:'Noto Sans CJK SC';  font-weight:400; }

/* A12 现代极简 */
.t { font-family:'Noto Sans CJK SC'; font-weight:900; letter-spacing:-.01em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:300; }

/* A13 杂志编辑 */
.t { font-family:'Noto Serif CJK SC'; font-weight:200; letter-spacing:.04em; }
.b { font-family:'Noto Sans CJK SC';  font-weight:300; }

/* A14 科技系统 */
.t { font-family:'Noto Sans CJK SC'; font-weight:900; letter-spacing:-.01em; }
.b { font-family:'Noto Sans CJK SC';  font-weight:400; }
.mono { font-family:'Noto Sans Mono CJK SC'; font-weight:500; }

/* A15 文人书卷 */
.t { font-family:'Noto Serif CJK SC'; font-weight:500; letter-spacing:.03em; }
.b { font-family:'Noto Serif CJK SC'; font-weight:300; line-height:2; }

/* A16 运营执行 */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:.01em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; line-height:1.75; }
.label { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:.04em; }

/* A17 数据复盘 */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:0; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; }
.num { font-family:'Noto Sans Mono CJK SC'; font-weight:700; }

/* A18 通讯简报 */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:.05em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; letter-spacing:.04em; }

/* A19 轻盈时尚 */
.t { font-family:'Noto Sans CJK SC';  font-weight:300; letter-spacing:.18em; }
.b { font-family:'Noto Serif CJK SC'; font-weight:300; }

/* A20 出版现代 */
.t { font-family:'Noto Serif CJK SC'; font-weight:600; letter-spacing:.01em; }
.b { font-family:'Noto Serif CJK SC'; font-weight:400; line-height:1.95; }

/* A21 投融资 IR */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:-.005em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; }
.num { font-family:'Noto Sans Mono CJK SC'; font-weight:500; }

/* A22 政企产业 */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:.03em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; line-height:1.85; }

/* A23 品牌发布 */
.t { font-family:'Noto Sans CJK SC'; font-weight:900; letter-spacing:-.01em; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; }
.alt-title { font-family:'Noto Serif CJK SC'; font-weight:900; }

/* A24 培训课程 */
.t { font-family:'Noto Sans CJK SC'; font-weight:700; letter-spacing:0; }
.b { font-family:'Noto Sans CJK SC'; font-weight:400; line-height:1.8; }
.note { font-family:'Noto Sans CJK SC'; font-weight:400; }
```

### 2.4 文档主题编号与视觉皮肤的关系（必须遵守）

文档主题编号不是固定模板皮肤。编号只锁定以下内容：

- 表达结构：结论先行、叙事弧线、信息层级和页面节奏。
- 字体气质：标题/正文/数字/标签的字族、字重、字距和密度。
- 版式语言：卡片、流程、图表、留白、分栏、目录和章节节奏。
- 内容密度：咨询密度、执行清单密度、演讲大字密度、培训步骤密度等。

编号不锁定以下内容：

- 颜色体系。
- 页面背景。
- 主视觉类型。
- 图表皮肤。
- 行业图像和品牌资产。

实际制作 HTML / PDF / PPT / Word 前，必须先给出并确认视觉方向判断；未给出并确认该判断，不得进入正式设计、渲染或导出：

```text
本次建议：
- 文档主题：AXX / XX
- 场景引擎：XX
- 视觉皮肤：基于主题 / 品牌 / 行业 / 受众 / 场景选择 XX
- 颜色与背景：XX
- 主视觉策略：XX
- 图表皮肤：XX
- 文件载体：按用户需要选择 HTML / PDF / DOCX / PPTX / XLSX / 其他
- PPTX视觉增强（如适用）：美化排版阶段 / 写实 GPT-Image-2 资产计划 / 图片槽位 / 可编辑层 / 事实边界 / QA
- 最终输出规则：旧 PDF / Word / HTML / PPTX 规则已吸收，不启用并行标准
```

示例：`A11 经典咨询` 可以使用米白酒红墨金，也可以根据主题改为深蓝科技、黑金金融、政务蓝、社区安全绿或品牌主色。只要保留咨询结构、结论先行、商业判断、图表克制和行动导向，就仍然是 A11。

### 2.5 标准 PPT 无字主视觉规则（必须遵守）

标准 PPT 生成默认包含五类页面的无字主视觉：

- 封面页。
- 目录页。
- 章节页。
- 正文页。
- 结束页。

无字主视觉只承载背景、场景、氛围、主体物、空间和视觉锚点；页面标题、正文、数据、表格、图表、遮罩、渐变、半透明叠层和版式元素必须保留为可编辑层。除非用户明确要求结构稿、纯文字稿或不生成图片，否则不得跳过该规则。

正式 PPTX 若是 polished deck，默认在原生组装前完成美化排版和写实 GPT-Image-2 资产计划。美化排版先锁定页型、单页判断、标题分行、页眉页脚、正文版心、图文区域、栅格、留白预算和阅读顺序；视觉计划再锁定封面、目录、章节、正文和结束页的资产预算、图片槽位、裁切锚点、文字避让、安全区和 QA。写实配图只通过 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2` 生成，不得用外部图片 API、Gamma 生图、SVG、HTML/CSS、Canvas、Python 渲染或截图替代。没有真实素材时只能生成条件式场景或中性对象，不得伪造真实店铺、品牌、订单、平台截图、用户对话、业绩或案例。

---

## 第三章 · 🎨 01-A 可选视觉皮肤 ·「米白酒红墨金」咨询风

米白酒红墨金是 `A11 经典咨询` 的一个可选视觉皮肤，适合无品牌约束、无行业强约束、且明确需要传统咨询质感的对外咨询/诊断报告。它不是默认视觉方案，也不是 `A11` 的唯一视觉皮肤；若主题、品牌、行业、受众或场景更适合其他色彩与背景，应保留 `A11` 的咨询结构和版式骨架，同时替换视觉皮肤。

### 3.1 配色板

```css
:root {
  --paper:  #f4f0e8;  /* 米白纸底（主背景）*/
  --paper2: #ebe5d8;  /* 略深米色 */
  --ink:    #1c1a17;  /* 近黑墨（主文字）*/
  --ink2:   #4a453d;  /* 次级文字 */
  --ink3:   #8a8378;  /* 弱化文字——仅限 ≥12pt 辅助信息，见 3.2 */
  --wine:   #6b1f2a;  /* 酒红主色（页眉色块/强调）*/
  --wine2:  #8a2a38;  /* 酒红亮 */
  --cover-wine: #541622; /* 封面满版深酒红，防止导出后偏粉 */
  --gold:   #a8842c;  /* 墨金（点睛线/编号）*/
  --gold2:  #c4a04a;  /* 亮金 */
  --line:   #d8d0c0;  /* 分隔线 */
  --card:   #fbf9f4;  /* 卡片底 */
  /* 判定三色（红绿灯语义色）*/
  --green:  #4a7c59;  /* 健康/通过 */
  --amber:  #b8862f;  /* 注意/警告 */
  --red:    #a83246;  /* 红灯/失守 */
  /* 数据可视化扩展色（禁止再借用判定三色）*/
  --data-1: #6b1f2a;  /* 酒红（主序列）*/
  --data-2: #a8842c;  /* 墨金 */
  --data-3: #4a6b7c;  /* 灰蓝（唯一非暖色，制造区分度）*/
  --data-4: #8a8378;  /* 灰褐（第四序列）*/
}
```

### 3.2 无障碍对比度核查（WCAG 2.1 AA：正文 4.5:1 / 大字 3:1）

| 文字色 | 背景色 | 实测对比度 | 结论 |
|---|---|---|---|
| `--ink` #1c1a17 | `--paper` | ≈ 14.8:1 | 正文安全，AAA 级 |
| `--ink2` #4a453d | `--paper` | ≈ 7.6:1 | 次级文字安全，AA 以上 |
| `--ink3` #8a8378 | `--paper` | **≈ 3.3:1** | **未达 AA 正文标准**——仅限 ≥12pt 页眉/页脚/标签，禁止用于正文段落 |
| 白色 | `--wine` | ≈ 11.3:1 | 安全，色块内大字可用 |
| 白色 | `--cover-wine` | ≈ 13.6:1 | 安全 |

> `--ink3` 误用于正文小字，打印或黑白复印后会糊掉。这是硬性规则，不是审美偏好。

### 3.3 版式要素

- **封面**：酒红满版色块（贴齐画布边界），优先 `--cover-wine`；底部墨金渐变点睛线；思源宋体大标题（字阶 L1）；底部 confidential 脚注。
- **内容页**：米白底；运行页眉（左：文件名 / 右：<UserName>·章节号，酒红）+ 运行页脚（左：机构名 / 右：页码）；`// 00` 工程编号（金色斜杠，仿技术图纸索引）。
- **强调框**：左侧 3px 色边（酒红/金/绿任选），卡片底 `--card`，标签文字全大写 + 宽字距。
- **判定标签**：绿/橙金/红三档语义色，浅色底 + 同色文字。
- **段分隔**：金色文字 + 两侧横线。

### 3.4 网格系统

- **列网格**：A4 版心内切 **12 栏**，栏间距 4mm。正文占 8–10 栏，图表/卡片可跨栏对齐，禁止图文边界"大概齐"。
- **基线网格**：以正文行高为基准单位（01 方案：10pt×1.75 ≈ 17.5pt），标题、图注、间距均取整数倍，保证垂直节奏统一。
- **CJK 字身框对齐**：中文全角字符是等宽等高的"字身框"（em-box），中文正文块以**字身框**为对齐基准而非西文 baseline；中西混排时数字/字母服从西文基线微调，避免"中文顶齐了、数字却偏上/偏下"。

### 3.5 字阶（Type Scale，比例 1.333 / 大三度）

| 层级 | 字号 | 用途 |
|---|---|---|
| L1 封面主标题 | 42pt | 封面唯一使用 |
| L2 章节大标题 | 28pt | 每章开篇 |
| L3 段落标题 | 18.5pt | 二级小节 |
| L4 强调/图注标题 | 13pt | 卡片标题、图表标题 |
| Body 正文 | 10pt | 正文 |
| Caption 辅助文字 | 8pt（仅配 `--ink2` 以上颜色，禁配 `--ink3`） | 脚注、来源标注 |

层级区分**靠字重 + 字号双重变量**，不靠单一加粗硬撑对比。

---

## 第四章 · 🛠️ 技术路线（生成 PDF 时）

> 关键约束：**优先 HTML/CSS 设计 + 渲染引擎出 PDF**，不要用 ReportLab 逐块"画"——做不出设计感（卡片像后台报表、留白节奏乱）。

### 4.1 渲染引擎优先级

1. **首选 Playwright / 无头 Chromium**（CSS 能力最全，渐变/字体/网格完美）。
2. **装不上 Chromium 时 → weasyprint**（纯 Python，支持渐变、满版背景、自定义字体、`@page` 分页，≥69.0 实测胜任）。

```bash
pip install weasyprint --break-system-packages
```
```python
import weasyprint
weasyprint.HTML('report.html').write_pdf('output.pdf')
```

### 4.2 术语厘清：出血 ≠ 满版

- **出血（bleed）**：商业印刷术语，裁切线外预留约 3mm 色彩延伸，抵消裁切误差。仅在"送印刷厂裁切"场景有意义。
- **满版（full-bleed / edge-to-edge）**：数字画布内颜色铺满到边界，不涉及裁切容差。

本规范的 PDF/HTML 均为**数字场景**，统一使用「满版」，除非确需送商业印刷。

### 4.3 weasyprint 踩坑清单

- **满版背景**：`@page` 背景只覆盖页边距内区域，无法满版。封面等需满版的页用**固定尺寸 div**（`width:210mm; height:297mm`）承载背景。
- **防空白页**：内容页不要用"固定高度 `.page` 容器 + `break-inside:avoid`"——卡片放不下会被整体推到下一页留大片空白。正确做法：**连续流式容器** + `@page content` 自动分页 + `counter(page)` 页码 + running header/footer。
- **封面固定页 + 内容流式页混用**：

```css
@page cover { size:A4; margin:0; }
@page content {
  size:A4; margin:20mm 22mm 18mm;
  @top-left    { content:"文件名"; font-family:'Noto Sans CJK SC'; font-size:7.5pt; color:#4a453d; }
  @top-right   { content:"<UserName>"; font-family:'Noto Sans CJK SC'; font-size:7.5pt; color:#6b1f2a; font-weight:600; }
  @bottom-right{ content:"— " counter(page) " —"; font-size:7.5pt; color:#4a453d; }
}
.cover-page { page:cover; width:210mm; height:297mm; }  /* 封面固定页 */
.flow { page:content; }                                  /* 内容流式自动分页 */
```

> 有黑白打印/扫描需求时，页眉页脚用 `--ink2 #4a453d`（如上例），牺牲一点"弱化感"换取可读性。

### 4.4 Chromium / HTML 打印注意事项

- **不要只靠 `@page margin` 做视觉留白**：用 `@page { background: var(--paper); }` 或全画布容器承载背景色，内容容器只负责 20–22mm 版心。
- **screen 与 print 分开写**：屏幕预览 `.page { width:210mm; min-height:297mm; margin:auto; padding:20mm 22mm; background:var(--paper); }`；打印用 `@page` 或固定 A4 容器保证背景满铺。
- **封面保色**：大面积深色背景加 `-webkit-print-color-adjust:exact; print-color-adjust:exact;`，封面用 `--cover-wine` 防偏粉。
- **三层模型**：page background / live area / indentation 各司其职，互不替代。

---

## 第五章 · 📽️ PPT / Word / 海报专项规范

### 5.1 字体应用（受 2.2 字重绑定隐患约束）

- **PPT**：**直接选中对应字重的独立字体文件名**（如 `Noto Serif CJK SC Black`），不要"选 Noto Serif CJK SC 再加粗"——后者在 PPT 里几乎总是触发"伪粗体"算法，边缘发虚。
- **Word**：标题样式 → 思源宋体对应字重；正文 → 思源黑体/宋体对应字重；页边距 22mm；同样避免"加粗按钮"代替真实字重文件。
- **海报/图文卡片**：标题用重字重制造视觉锤，配色沿用米白酒红墨金或按场景另选；可放宽 12 栏网格改用自由视觉引导线，但仍需保留字阶比例。

### 5.2 PPT 版式通用规则

- 比例统一 **16:9**，安全边距四周留 5–8%。
- **一页一主题**；每页文字 ≤ 6 行 × 每行 6 词（6×6 法则）。
- 字号红线：正文 ≥ 18pt，任何文字 **≥ 14pt**。
- 页面类型：封面 → 目录（3–6 章节）→ 过渡页（大号章节数字）→ 内容页（结论式标题）→ 数据页（一页一图表）→ 结尾页（呼应封面）。
- 切换动画全片统一 1 种（淡入/推入，≤0.5s）；内容动画只服务分步讲解；阅读型 PPT 无动画。
- 图片同色调滤镜、统一圆角（0 或 8px 全文一致）、分辨率 ≥1920px 宽；图标线性/面性二选一、粗细一致；使用免版权源。

### 5.3 Word / 公文补充

- 行距：正文 1.5–1.75 倍（对齐基线网格）；公文固定值 28–30 磅。
- 首行缩进：公文缩进 2 字符；商务左对齐不缩进（二选一，全文统一）。
- 标题编号：公文 `一、`→`（一）`→`1.`→`（1）`；商务/技术 `1`→`1.1`→`1.1.1`（不超三级）。
- 孤行控制：避免段末孤字、标题落在页尾。

### 5.4 Excel 表格规范

- 表头加粗 + 主题色浅色填充，冻结首行；数字右对齐、文本左对齐、日期统一 YYYY-MM-DD。
- 千分位必加，金额小数位统一；隔行浅色填充提升可读性。
- **数据区禁止合并单元格**（仅表头允许），确保可排序可透视。
- 条件格式不超过 2 种规则。

---

## 第六章 · 📊 图表与数据可视化

### 6.1 图表选型速查

| 表达意图 | 首选 | 备选 | 禁止 |
|---|---|---|---|
| 占比构成 | 饼图/环形图（≤5 项） | 堆叠条形图 | 3D 饼图 |
| 趋势变化 | 折线图 | 面积图 | 过多系列折线 |
| 类别对比 | 柱形图/条形图 | 雷达图 | 类目过多饼图 |
| 相关关系 | 散点图 | 气泡图 | — |
| 流程/结构 | 流程图/SmartArt | 桑基图 | 纯文字描述 |

### 6.2 设计规则

- 配色使用 `--data-1` ~ `--data-4` 序列，**禁止借用判定三色**做普通序列。
- 去墨水化：删网格线、边框、阴影、3D 效果；数据标签直接标注在图形上。
- 突出关键数据用主色，其余灰化；柱形图坐标轴强制从 0 开始。
- 每张图表用**结论式标题**（"Q2 华东区营收增长 32%"，而非"营收情况"）。
- 红绿对比数据需辅以形状/标签区分（色盲友好）。

---

## 第七章 · ✍️ 文字与写作规范

### 7.1 结构（金字塔原理）

结论先行 → 以上统下 → 归类分组（MECE）→ 逻辑递进。
封面/摘要一句话说清核心结论 → 背景目标 → 3 点论证 → 结论与行动项（谁、何时、做什么）。

### 7.2 标点与细节

- 中文语境全角标点；代码/英文半角。
- 中英文之间留一个空格；数字与单位之间留空格（10 GB、25 ℃），百分号除外（95%）。
- 省略号"……"，破折号"——"；引号外层""内层''。
- 单句 ≤ 40 字，一句一意；主动语态；数据具体化（"大幅增长"→"同比增长 47%"）。

---

## 第八章 · ✅ 出货前自检清单

- [ ] 字体是否全部思源家族？有无误用日文字体？
- [ ] 栅格化抽查（`pdf2image` 转图）确认**零缺字**——尤其「业/务/红/势/换/级/验证/飞轮」等高频字。
- [ ] **标题字重是否真的渲染成目标字重**（肉眼核对粗细，不能只看代码写了 900）。
- [ ] 页边距是否 22mm？有无异常空白页？
- [ ] 页面背景是否铺满整页/整卡？是否被正文、表格、卡片或缩进错误收窄？
- [ ] **`--ink3` 是否被误用在 <12pt 正文或大段文字上**？
- [ ] HTML 预览从目录页起是否仍有画布边界与四边留白？
- [ ] PDF 是否存在白色页边距 + 内容区断层？若使用酒红封面，是否偏粉？
- [ ] 是否先按最终输出规则判断用户实际需要的交付文件格式组合，且未被旧规则强行扩大、缩小或误读为单一格式？
- [ ] 是否保留设计源文件，并说明设计源与 PDF / DOCX / PPTX 等交付格式的关系？
- [ ] 图表标题是否结论化？数据来源是否标注？
- [ ] 错别字、标点、中英文空格是否检查完毕？目录页码是否已更新域？
- [ ] 署名与版权声明是否就位？内部痕迹是否清除？
- [ ] 文件命名：`项目名_文档类型_版本_日期.ext`

---

## 第九章 · 📖 术语速查表

| 术语 | 准确定义 | 常见误用 |
|---|---|---|
| 出血 Bleed | 印刷裁切线外的色彩延伸容差（约 3mm） | 被泛指为"铺满整页" |
| 满版 Full-bleed | 数字画布内颜色铺到边界 | 与"出血"混用 |
| 版心 Live area | 页边距内的实际内容区域 | 简称"安全区"丢失准确性 |
| 基线网格 Baseline grid | 以行高为单位的垂直节奏系统 | 只留页边距、忽略垂直节奏 |
| 字身框 Em-box | 中文全角字符等宽等高外框，CJK 对齐单位 | 直接套用西文 baseline 规则 |
| 字阶 Type scale | 按比例递增/递减的字号系统 | 用孤立数值代替 |

---

## 第十章 · 🗣️ 一句话调用约定

- "做个咨询报告/诊断报告" → 先按 `paihang-content-file-design/references/final-output-rule.md` 判断用户需要的交付文件格式组合，并保留设计源文件，再做主题/品牌/行业/受众/场景判断。文档主题可优先评估 `A11 经典咨询`，但视觉皮肤必须另判。只有在确认无品牌、行业、受众和场景色彩约束，且需要传统咨询质感时，才使用米白酒红墨金。正式 PDF 路径为 HTML 设计源文件 → 本机 Chrome headless print → PDF；Chrome 不可用时先报告并询问，不得静默切换 ReportLab / WeasyPrint / wkhtmltopdf / Playwright bundled browser。DOCX 与 PPTX 从同一设计源和视觉合同原生重建；若请求 polished PPTX，还要冻结 `pptx_visual_enrichment` 并按受众/行业/场景规划写实 GPT-Image-2 视觉资产。
- "用 A19 做这个邀请函" → 直接切 A19 轻盈时尚。
- "这个要科技感" → 优先判断 A12 现代极简或 A14 科技系统；产品手册偏 A12，平台/架构/AI 系统偏 A14。
- "这个要执行手册/SOP" → A16 运营执行。
- "这个要经营复盘/数据看板" → A17 数据复盘。
- "这个要融资/BP/IR" → A21 投融资 IR。
- "这个要政企/产业/招商" → A22 政企产业。
- "这个要品牌发布/市场发布" → A23 品牌发布。
- "这个要培训/课件/工作坊" → A24 培训课程。
- 任何时候报 A 系编号（A1–A24）即按对应文档主题执行，但仍需根据主题、品牌、行业、受众和场景判断颜色、背景、主视觉和图表皮肤。

---

*Copyright © 2026 by <UserName>. All rights reserved. · 本规范可随设计库迭代更新版本。*
