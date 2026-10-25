# E07 - 📦 多格式产出引擎 · 铸造车间

> 将E03编撰的内容 + E06的设计规范，转化为可交付的PPT/PDF/HTML文件。
> 核心原则：本引擎不独立造文件，而是协调调用已有的公共Skill产出最终文件。

---

## 产出协调协议

```text
本引擎是一个"调度器"，按以下协议调用对应的公共Skill：

PPT产出 → 调用 /mnt/skills/public/pptx/SKILL.md
  → 传入：E06的AI PULSE母版规范 + E03的逐页内容 + 讲师备注
  → 要求：严格遵循AI PULSE配色/字体/母版系统
  → 输出：.pptx文件

PDF产出 → 调用 /mnt/skills/public/pdf/SKILL.md（或 /mnt/skills/user/pdf-generation-artist/SKILL.md）
  → 传入：E06的PDF设计规范 + E03的文案内容
  → 要求：杂志级排版、AI PULSE色彩系统
  → 输出：.pdf文件

HTML产出 → 调用 /mnt/skills/public/frontend-design/SKILL.md
  → 传入：E06的HTML设计规范 + E03的内容
  → 要求：暗色沉浸式、滚动动画、互动元素、响应式
  → 输出：.html文件（单文件自包含）
```

## PPT产出详细协议

```text
结构要求：
  1. 封面页（M1母版）
  2. 课程导览页（今天的旅程：觉→破→立→行）
  3. 课前测评页（如有）
  4. 各阶段章节过渡页（M2母版 · 觉/破/立/行）
  5. 各模块内容页（M3母版 · 按E03六步法逐页）
  6. 数据/对比页（M4母版 · 模型对比表等）
  7. 互动/练习页（M5母版 · 实操任务）
  8. 金句页（M5母版 · 每模块结尾）
  9. 课后测评页
  10. 结尾页（后续资源 + 联系方式 + <UserName>署名）

每页必须包含：
  → 标题（简洁 · ≤10字）
  → 内容（≤80字 · 或图表）
  → 讲师备注（在备注栏 · 不投影）

页数估算：
  1小时课程 → 25-35页
  半天课程 → 50-70页
  1天课程 → 80-120页
  2天课程 → 150-200页
```

## PDF产出详细协议

```text
两种PDF类型：

类型A · 学员讲义
  → 内容：课程重点提炼版（非PPT的逐页打印）
  → 包含：知识点总结、工具清单、提示词模板、练习指引、参考资源
  → 排版：AI PULSE PDF规范（E06）
  → 页数：1天课程约15-25页

类型B · 讲师手册
  → 内容：完整教学脚本 + Live Demo脚本 + Q&A预判 + 时间控制
  → 包含：三温度素材对照表、互动操作指南、翻车救场方案
  → 排版：AI PULSE PDF规范 + 讲师专属标记系统
  → 页数：1天课程约30-50页
```

## HTML产出详细协议

```text
单文件自包含HTML，适用于：
  → 线上培训的互动教程
  → 课后复习的自学材料
  → 嵌入企业内网的AI知识库

结构：
  <header> 课程标题 + 导航
  <nav> 章节侧边栏（觉/破/立/行）
  <main> 滚动内容区
    → 知识讲解（文字+图表）
    → 折叠面板（展开/收起详细内容）
    → 代码块（提示词示例 · 可复制）
    → 互动表格（模型对比 · 可排序）
    → 金句卡片（特殊设计 · 突出显示）
  <footer> 版权 + 更新日期 + <UserName>署名

技术约束：
  → 纯HTML/CSS/JS，无外部依赖（可离线使用）
  → CSS变量对应AI PULSE色彩系统
  → 响应式适配（桌面/平板/手机）
  → 打印友好（@media print样式）
```

## 文件命名规范

```text
[课程简称]-[受众版本]-[格式].[后缀]
示例：
  ai-training-retail-boss-slides.pptx
  ai-training-retail-team-handbook.pdf
  ai-training-retail-trainer-guide.pdf
  ai-training-retail-interactive.html
```

## 学员旅程配套材料产出

```text
COURSE模式下，除核心课件外，还需产出以下配套材料：

Phase 1 配套 · 课前预热包
  → 格式：PDF（1-2页）或 HTML邮件模板
  → 内容：课前认知测评10题 + 工具准备指南 + 1个震撼案例预热
  → 命名：[课程简称]-prework.pdf

Phase 3 配套 · 课后巩固包
  → 格式：PDF（3-5页）
  → 内容：知识点速查卡 + 工具链接清单 + 提示词模板集 + 推荐资源 + 行动计划模板
  → 命名：[课程简称]-postwork.pdf

Phase 4 配套 · 跟进邮件模板
  → 格式：纯文本（3封）
  → 内容：30天调查邮件 + 60天案例征集邮件 + 90天复盘会邀请邮件
  → 命名：[课程简称]-followup-emails.md

注意：MODULE模式和短于半天的课程，配套材料为可选项（非强制）。
```

---
**版权**：Copyright © 2026 by <UserName>. All rights reserved.
