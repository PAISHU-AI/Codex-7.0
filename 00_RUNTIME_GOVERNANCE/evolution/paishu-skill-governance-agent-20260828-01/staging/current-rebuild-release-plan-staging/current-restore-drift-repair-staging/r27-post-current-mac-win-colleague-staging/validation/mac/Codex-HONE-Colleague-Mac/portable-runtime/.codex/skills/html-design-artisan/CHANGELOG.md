# CHANGELOG

本 Skill 遵循 [Semantic Versioning](https://semver.org/).

---

## [1.0.1] — 2026-04-19

### 🔧 BUG 修复(M4 诊断 + M7 精修回合产出)

基于 skill-builder-agent E05 九维审计 + 反模式扫描 + 文档-实现对账,发现并修复 6 个 BUG:

**P0 级(误导性错字)**:
- 🔴 修复 `shared/tweaks-protocol.md:159` EDITMODE 闭合标记错字(`{EDITMODE-END*/` → `/*EDITMODE-END*/`)
- 🔴 修复 `shared/anti-patterns.md:37` 同样的 EDITMODE 错字

**P1 级(完整性)**:
- 🟡 精简 `SKILL.md` description 从 1194 字符 → 451 字符,符合 E03 ≤ 500 建议,避免平台字段截断
- 🟡 `SKILL.md §约束层必读场景` 补上 `shared/starter-components.md`(E01/E02/E03/E04 核心依赖,原遗漏)
- 🟡 `SKILL.md` 插入完整"系统目录树"图(E02 §七 硬要求,之前仅 README 有)

**P2 级(转化完整度)**:
- 🔵 `shared/file-management.md` 增补原 Prompt 里提到的 `CLAUDE.md` 项目级持久化指令章节

### 审计得分变化

| 维度 | v1.0.0 | v1.0.1 |
|------|--------|--------|
| A 架构合理性 | 12/12 | 12/12 |
| B 路由精准度 | 11/12 | 12/12 ⬆ |
| C 知识完整性 | 14/14 | 14/14 |
| D Token 效率 | 11/12 | 12/12 ⬆ |
| E 协议执行力 | 10/10 | 10/10 |
| F 风险控制 | 14/14 | 14/14 |
| G 工程规范 | 12/12 | 12/12 |
| H 运维就绪 | 12/14 | 12/14 |
| **总分** | **96** | **98** ⬆ |

---

## [1.0.0] — 2026-04-19

### Initial Release · 初版发布

从 Claude Artifacts 设计 Agent 的完整 System Prompt 编译而成,按 <UserName> Skill Builder Agent 的 M1 升级转化协议产出。

### 架构

- **三维选型**:U0+U5 混合 · T5 导航路由 · A3 引擎路由型
- **骨架参考**:content-strategy-master(中型 A3)+ skill-builder-agent(元级 A3)

### 包含内容

**主控**(1 文件):
- `SKILL.md` · 三层架构 + 8 引擎硬路由 + 五守则 + 质量铁律

**引擎层**(8 文件):
- `engines/e01-deck-maker.md` · 幻灯片设计
- `engines/e02-interactive-prototype.md` · 交互原型
- `engines/e03-animated-video.md` · 动画视频
- `engines/e04-wireframe-explorer.md` · 线框探索
- `engines/e05-tweakable-design.md` · Tweaks 协议
- `engines/e06-export-pipeline.md` · 导出管道
- `engines/e07-frontend-design.md` · 前端美学方向
- `engines/e08-design-system-creation.md` · 设计系统构建

**共享约束层**(8 文件):
- `shared/design-philosophy.md` · 设计哲学总纲
- `shared/workflow-protocol.md` · ASK→EXPLORE→PLAN→BUILD→VERIFY 五阶段
- `shared/starter-components.md` · 7 个 Starter 组件速查
- `shared/react-babel-conventions.md` · React + Babel 硬约束
- `shared/tweaks-protocol.md` · 双向 postMessage 通信规范
- `shared/context-handling.md` · mentioned-element / screen labels
- `shared/file-management.md` · 文件路径与资产
- `shared/anti-patterns.md` · 反模式库(P0 Blocker + P1 Warning + P2 Info)

**参考层**(3 文件):
- `references/available-sub-skills.md` · 13 个子技能清单
- `references/tool-capabilities.md` · 工具能力清单(跨平台兼容)
- `references/github-integration.md` · GitHub recon 链路

**示例**(2 文件):
- `examples/example-deck-flow.md` · Deck 创建全流程
- `examples/example-prototype-flow.md` · 交互原型全流程

**元数据**(2 文件):
- `README.md`
- `CHANGELOG.md`

**总计**:24 个文件,约 4500 行。

### 核心设计决策

1. **保留"设计师意识"**:不是写网页的程序员,是以 HTML 为媒介的专家设计师
2. **工具抽象化**:把原 System Prompt 里的平台特定工具名抽象为"能力动词",原工具清单归档到 `references/tool-capabilities.md`,实现跨平台兼容
3. **五守则内核**:no filler / system first / proper scales / avoid AI slop / respect IP — 作为所有引擎的共通内核
4. **Starter 优先**:deck_stage / animations / design_canvas / device frames 是强制底座,禁止手搓
5. **Tweaks 完整协议**:双向 postMessage + EDITMODE 持久化 + 面板 UX + 反模式清单全覆盖
6. **反模式分级**:P0 Blocker(阻断交付)/ P1 Warning(建议修)/ P2 Info(记录)
7. **工作流强制**:ASK→EXPLORE→PLAN→BUILD→VERIFY 五阶段不可跳

### 从原 Prompt 继承的关键能力

- HTML 设计工作流(deck / prototype / animation / wireframe / frontend / design system)
- React + Babel 版本锁定与作用域规则
- Starter Components(7 种)使用规范
- Tweaks 协议(双向 postMessage)
- PPTX 导出双模式(editable / screenshots)
- PDF / Canva / Standalone HTML / Code Handoff 多种导出
- Speaker Notes 规范
- Napkin Sketch 读取
- GitHub 代码库 recon 完整链路
- 跨项目只读资产管理
- mentioned-element 解码
- 1-indexed data-screen-label
- 版权 UI 拒绝机制
- 5 守则设计品味(no filler / system first / proper scales / anti-slop / respect IP)

### 已知限制 / Future Work

- **v1.1 计划**:增加更多示例(animation / wireframe / design system 全流程)
- **v1.2 计划**:扩充 references/ 下的平台适配指南(Claude Code / Copilot Workspace / 其它)
- **v2.0 可能**:独立配置层(`config.json`),允许用户自定义默认美学方向偏好

---

## 兼容性声明

- **Claude Artifacts / Claude.ai 设计工具环境**:原生适配(源 Prompt 即为该环境设计)
- **Claude Code**:核心方法论可用,部分工具(如 `gen_pptx`、`fork_verifier_agent`)需要映射或降级
- **其它 Agent 平台**:通过 `references/tool-capabilities.md` 的能力映射可迁移,核心方法论(engines/ + shared/)完全平台无关

---

**作者**:<UserName> DESIGN
**版权**:Copyright © 2026 by <UserName>. All rights reserved.
