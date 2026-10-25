# <UserName> · 内容文件视觉排版规范索引（v4.0）

> 本文件是 `paihang-content-file-design` 的视觉排版索引与冲突裁决层。
> 当前详细审美、内容排版、Web、富文本、PDF、Word、PPTX、设计治理和评分标准由 `references/ui-content-layout-practical-standard.md` 承载。
> 正式或准正式文件输出仍以 `references/final-output-rule.md` 为唯一入口。
> 版本：v4.0（UI 审美与内容排版实操手册吸收版）｜ Copyright © 2026 by <UserName>. All rights reserved.

## 0. Authority

执行优先级：

1. `references/final-output-rule.md`：唯一文件输出入口，负责载体、设计源、跨格式合同、原生生成、PDF / PPTX / GPT-Image-2 路径、硬失败和交付 QA。
2. `references/ui-content-layout-practical-standard.md`：当前视觉与内容排版细则，负责审美质量、颜色、字体、空间、组件、Web / 富文本、PDF / Word / PPTX 实操、设计师总控、评分表和培训治理。
3. 本文件：负责 <UserName> A1-A24 文档主题、动态视觉皮肤选择、冲突裁决和执行摘要。
4. `references/document-visual-design-contract.md`：把本次视觉方向、排版规范、页面合同、载体映射和 QA 冻结成可验证 packet。

旧 v3.0 中的颜色、字号、CSS、PDF、Word、PPT、图表或审美细节不再独立生效。若旧记忆、旧模板、旧 hook、旧 user-skill 或旧规范与本文件或新手册冲突，以 `final-output-rule.md` 和 `ui-content-layout-practical-standard.md` 为准。

## 1. What Changed

本次替代 / 校正的范围：

- 色彩：从单一历史皮肤与模板化配色，升级为色彩角色、饱和度、面积占比、对比度、语义色边界和可评分的色彩纪律。
- 字体：从“字体族 + 字重示例”升级为中文字体层级、字号 / 行高 / 字距边界、CJK 覆盖、Office 可用性和可读性检查。
- Web / HTML：从基础字号行高，升级为移动端、Web UI、富文本、公众号和组件排版实操。
- PDF / Word / PPTX：从历史载体经验，升级为按载体目标、页面节奏、页眉页脚、断页、可编辑性、评分和 QA 执行。
- 治理：新增设计师总控、P0/P1/P2 问题分级、100 分评分表、RACI、SLA、例外库、培训和交接机制。

## 2. Non-Negotiable Corrections

以下裁决覆盖旧 v3.0 细节：

- PDF 正式路径仍为 HTML design source -> local Chrome headless print -> PDF。不得因新手册中出现其他工具说明而静默改用 ReportLab、WeasyPrint、wkhtmltopdf、Playwright bundled browser 或其他 renderer。
- `ui-content-layout-practical-standard.md` 中的 UI / Web / SVG / Canvas / HTML/CSS 说明不替代 GPT-Image-2 静态图片系统；PPTX 写实配图仍走 `gpt-image-2-ppt-expert -> gpt-image-2-visual-engine -> system-built-in-gpt-image-2`。
- A11、米白酒红墨金、咨询风、国潮、深蓝科技感、蓝紫渐变或任何历史样式都不能成为默认皮肤。视觉皮肤必须按主题、品牌、行业、受众和场景判断。
- 前端 / Web UI 默认 `letter-spacing: 0`；不得用负字距制造高级感。印刷或标题特殊追踪只能在视觉合同中声明，并经过渲染检查。
- 中文正文不默认 `text-align: justify`。仅在长文 / 印刷 / 富文本场景中经过行长、字间距、断行和移动端检查后使用。
- `Microsoft YaHei` 只能作为系统可用的 Office / Web fallback 或用户指定字体；<UserName> 默认仍优先 `Noto Sans CJK SC`、`Noto Serif CJK SC`、`Noto Sans Mono CJK SC` 或已验证 CJK 完整字体。
- `15px`、`17px` 等字号不是“野值”本身；只有未绑定层级、载体、行高和阅读距离的随意字号才是问题。
- 图表标题保持结论式；语义红黄绿不作普通数据序列色；新手册评分表不能用平均分抵消硬失败。

## 3. A1-A24 Document Theme Catalog

文档主题决定表达结构、字体气质、信息密度、版式语言、叙事节奏和打印行为；不锁定颜色、背景、主视觉或图表皮肤。

| 编号 | 方案名 | 标题 | 正文 | 适用场景 |
|------|--------|------|------|----------|
| A1 | 经典商务 | 思源黑体 Bold | 思源黑体 Regular | AI 工作流说明、技术操作文档、工具手册 |
| A2 | 克制留白 | 思源黑体 Bold | 思源黑体 Regular | 高端提案、产品说明、品牌介绍 |
| A3 | 信息网格 | 思源黑体 Black | 思源黑体 Regular + 思源等宽 Medium | AI 系统文档、技术方案、开发者材料 |
| A4 | 叙事长卷 | 思源黑体 Bold | 思源黑体 Regular | 研究笔记、评测报告、方案审查 |
| A5 | 轻量手账 | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Medium | SOP、自动化手册、技术流程 |
| A6 | 创意拼贴 | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Medium | 平台方案、产品路线图、系统架构 |
| A7 | 理性蓝图 | 思源黑体 Bold | 思源黑体 Regular | 行动计划、运营复盘、项目作战图 |
| A8 | 柔和生活 | 思源宋体 SemiBold | 思源宋体 Regular | 长文、方法论、内部手册 |
| A9 | 现代复古 | 思源黑体 Black | 思源黑体 Regular | 发布文档、AI 产品介绍、前沿科技材料 |
| A10 | 书刊排印 | 思源黑体 Bold | 思源黑体 Regular | 商业提案、交付说明、专业报告 |
| A11 | 顾问报告 | 思源宋体 Black | 思源黑体 Regular | 咨询/诊断报告、白皮书；只作结构兜底，不作默认视觉皮肤 |
| A12 | 极简现代 | 思源黑体 Black | 思源黑体 Light | 产品手册、科技品牌、提案 |
| A13 | 杂志编辑 | 思源宋体 ExtraLight | 思源黑体 Light | 品牌画册、高端杂志、作品集 |
| A14 | 未来系统 | 思源黑体 Black | 思源黑体 Regular + 思源等宽 Medium | AI、SaaS、平台、智能硬件、技术架构 |
| A15 | 东方书卷 | 思源宋体 Medium | 思源宋体 Light | 文化机构、致辞、文学/国风 |
| A16 | 作战手册 | 思源黑体 Bold | 思源黑体 Regular | SOP、执行手册、落地计划、组织分工 |
| A17 | 数据仪表盘 | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Bold | 经营复盘、KPI 看板、Dashboard、月报季报 |
| A18 | 机构简报 | 思源黑体 Bold | 思源黑体 Regular | 政企汇报、公文、内部简报 |
| A19 | 轻盈时装 | 思源黑体 Light | 思源宋体 Light | 美妆快消、时尚品牌、邀请函 |
| A20 | 当代出版 | 思源宋体 SemiBold | 思源宋体 Regular | 深度长文、书籍、研究报告 |
| A21 | 资本叙事 | 思源黑体 Bold | 思源黑体 Regular + 思源等宽 Medium | BP、融资路演、上市公司材料、财务模型 |
| A22 | 庄重政务 | 思源黑体 Bold | 思源黑体 Regular | 政府项目、央国企、产业园、招商引资 |
| A23 | 品牌大片 | 思源黑体 Black / 思源宋体 Black | 思源黑体 Regular | 品牌提案、产品发布、招商介绍、市场发布 |
| A24 | 课堂讲义 | 思源黑体 Bold | 思源黑体 Regular | 课件、内训、工作坊、知识分享、操作教学 |

选型逻辑：

- 用户指定 A 系编号时直接使用该文档主题。
- 用户未指定时，先判断主题、品牌、行业、受众、场景和载体，再选 A 系主题。
- `A11 顾问报告` 只在内容结构适合咨询论断且没有更强行业 / 品牌 / 场景信号时作结构兜底。
- 颜色、背景、主视觉、图表皮肤和组件语言必须在 `document-visual-design-contract` 中单独冻结。

## 4. Practical Standard Mapping

正式文件或内容页面实现前，必须把新手册映射到合同字段：

- `visual_direction.colors_background`：引用新手册色彩角色、饱和度、面积占比、对比度和语义色边界。
- `typography_layout_specification.font_policy`：引用新手册中文字体、字号、字重、行高和载体可读性规则。
- `typography_layout_specification.spacing_policy`：引用新手册空间系统、段距、组件间距、富文本段落和禁止空行模拟。
- `typography_layout_specification.grid_policy`：引用新手册 Web / Office / PPTX 栅格、容器、卡片、页面安全区和背景层级。
- `typography_layout_specification.carrier_typography`：按 HTML、PDF、DOCX、PPTX 的原生载体规则分别写明字号、行高、页面节奏和 QA。
- `theme_distinction`：不能只换颜色；至少在页面原型、版式系统、密度、叙事节奏或视觉隐喻中形成结构差异。
- `quality_target`：最低 `90`，且硬失败为零；发布分必须由真实逐页证据的六维评分计算，不能只填写声明值。
- `visual_evidence`：发布阶段使用 `paihang-content-file-design/carrier-visual-evidence-v2`，绑定真实普通文件、计算得到的 SHA-256、载体原生逐页渲染、独立 `producer_run_id` / `reviewer_run_id`、逐页 P0/P1/P2 finding 与六维评分。
- `bplus_receipts`：每个载体的 `artifact-manifest-v1`、`qa-evidence-v1`、`delivery-package-v1` 都要以真实文件哈希交叉绑定同一 run、artifact ID、精确路径与 artifact SHA-256。
- PPTX 超过 10 页时：至少四种 layout family；同一 layout family 不得连续超过三页；单一正文 layout family 不得超过正文页 40%，除非存在由独立 reviewer 批准并绑定当前 artifact SHA-256、dominant family 与实测比例的例外。

## 5. Delivery Checklist

每次正式交付至少检查：

- 是否先读取 `final-output-rule.md`，并按用户需要选择载体。
- 是否读取本文件和 `ui-content-layout-practical-standard.md`，没有沿用旧 v3.0 视觉细节。
- 是否冻结 `document-visual-design-contract`，且合同中引用新手册的颜色、字体、空间、组件和载体实操标准。
- 是否保留设计源，并让 HTML / PDF / DOCX / PPTX 各自原生生成。
- 是否执行新手册的设计评分 / P0-P2 问题分级；发布时 open `P0=0`、open `P1=0`、六维评分 `>=90`，硬失败不被平均分抵消。
- 是否完成 PDF 全页栅格 QA、PPTX 全页预览 QA、DOCX 原生结构检查、HTML 移动端 / 富文本检查。
- 是否验证真实 artifact / SHA-256 / 页数 / 逐页图像、producer 与 reviewer 独立、PPTX 布局重复门，以及 B+ 三凭证 cross-bind；声明字段不能代替文件证据。
- 是否清除内部痕迹，保留 <UserName> 署名和必要版权。

## 6. One-Line Invocation

- “做正式报告 / 方案 / 手册 / PPT / HTML / 公众号排版” -> 先读 `final-output-rule.md`，再读本文件和 `ui-content-layout-practical-standard.md`，冻结合同后按载体原生生成。
- “按新审美标准来” -> 使用 `ui-content-layout-practical-standard.md` 替代旧视觉排版细则，并按本文件的冲突裁决执行。
- “纠正旧标准” -> 移除旧 v3.0 细节的独立权威，只保留 A1-A24 主题选择、最终输出入口和合同门禁。

*Copyright © 2026 by <UserName>. All rights reserved.*

<!-- <UserName>_META updated_at=2026-08-17T17:22+08:00 last_verified_at=2026-08-17T17:22+08:00 authority_scope=portable source_hash=unknown freshness_status=current supersedes=paihang-content-file-design/references/design-spec.md#v3.0-visual-details -->
