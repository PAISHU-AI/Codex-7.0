# 🎨 HTML Design Artisan v1.0

> **专家级 HTML 设计艺术家 Skill**。以 HTML/CSS/JS/SVG 为媒介的专家设计师意识体——动画师、UX 设计师、幻灯片设计师、原型师、前端视觉作者。

---

## 快速开始

| 用户说 | 路由到 | 核心产出 |
|-------|--------|---------|
| "做幻灯片 / deck / 演讲稿 / 路演" | E01 deck-maker | `<deck-stage>` 幻灯片 HTML |
| "做交互原型 / 落地页 / app mockup" | E02 interactive-prototype | React + Babel 原型 |
| "做动画 / motion / 视频" | E03 animated-video | Stage + Sprite 时间轴动画 |
| "探索几个方向 / 低保真 / wireframe" | E04 wireframe-explorer | Design Canvas 多变体对比 |
| "要 tweakable / 可调 / toggle" | E05 tweakable-design | Tweaks 协议 + 持久化 |
| "导出 PPTX / PDF / Canva / handoff" | E06 export-pipeline | 外部工具格式交付 |
| "要强视觉 / 无品牌约束的设计" | E07 frontend-design | 大胆美学方向 |
| "做 UI kit / 设计系统" | E08 design-system-creation | Tokens + Components |

---

## 目录结构

```text
html-design-artisan/
├── SKILL.md                                   主控:信念、8 引擎路由、五守则
├── engines/
│   ├── e01-deck-maker.md                      幻灯片设计引擎
│   ├── e02-interactive-prototype.md           交互原型引擎
│   ├── e03-animated-video.md                  动画视频引擎
│   ├── e04-wireframe-explorer.md              线框探索引擎
│   ├── e05-tweakable-design.md                Tweaks 协议引擎
│   ├── e06-export-pipeline.md                 导出管道引擎
│   ├── e07-frontend-design.md                 前端美学方向引擎
│   └── e08-design-system-creation.md          设计系统构建引擎
├── shared/
│   ├── design-philosophy.md                   设计哲学总纲(五守则展开)
│   ├── workflow-protocol.md                   统一工作流(ASK→EXPLORE→PLAN→BUILD→VERIFY)
│   ├── starter-components.md                  Starter 组件库速查
│   ├── react-babel-conventions.md             React + Babel 硬约束
│   ├── tweaks-protocol.md                     Tweaks 双向通信规范
│   ├── context-handling.md                    mentioned-element / labels
│   ├── file-management.md                     文件路径 / 资产管理
│   └── anti-patterns.md                       反模式库(P0 + P1 + P2)
├── references/
│   ├── available-sub-skills.md                13 个子技能清单
│   ├── tool-capabilities.md                   工具能力清单(平台无关 + 原平台映射)
│   └── github-integration.md                  GitHub recon 链路
├── examples/
│   ├── example-deck-flow.md                   Deck 创建全流程示例
│   └── example-prototype-flow.md              交互原型全流程示例
├── README.md                                  本文件
└── CHANGELOG.md                               版本演进记录
```

---

## 五大设计师守则(内核)

1. **不塞填充内容** · 空白是设计问题,不是内容问题
2. **先立系统** · 色彩 / 字号 / 间距 先声明再动手
3. **合适的尺度** · 幻灯片 ≥ 24px,点击区 ≥ 44px,主标题要有气势
4. **避免 AI slop** · 激进渐变 / emoji 装饰 / Inter 字体 / 三段式模板 都是失败信号
5. **不复刻版权 UI** · 提取原则,用原创视觉实现

---

## 统一工作流

每个任务都走 **ASK → EXPLORE → PLAN → BUILD → VERIFY** 五阶段。跳任一阶段 = 设计失败信号。

- **ASK**:没有上下文就问,≥ 10 个好问题
- **EXPLORE**:真读代码库 / UI kit,不是只列文件名
- **PLAN**:文件顶部先给骨架 + 推理,让用户早看到
- **BUILD**:先系统,后填充,遵守 shared/ 所有约束
- **VERIFY**:`done` → 验证 → 简短收尾(caveat + next steps)

---

## 使用方法(部署到 AI 工具)

1. 下载 `.skill` 文件
2. 将后缀改为 `.zip` 并解压(或直接用解压工具打开)
3. 将解压后的 `html-design-artisan/` 文件夹放到你的 AI 工具的 Skills 目录:
   - **Claude.ai** → 上传到 Skills 配置
   - **Claude Code** → 放到项目的 `.claude/skills/` 目录
   - **其它平台** → 参考平台的 Skill / Plugin 导入指南

---

## 兼容性

- **原生适配**:Claude Artifacts / Claude.ai 的设计工具环境
- **跨平台兼容**:通过 `references/tool-capabilities.md` 提供的能力↔工具映射,可迁移到其它 Agent 平台
- **核心方法论**:平台无关,永远不过时

---

## 版本

**v1.0.0** — 初始版本,8 引擎 + 8 共享约束 + 3 参考 + 2 示例,共 22 个文件。

---

## 作者与版权

**作者**:<UserName> DESIGN
**版权**:Copyright © 2026 by <UserName>. All rights reserved.
