# Knowledge Alchemist Pro v2.0 升级包

> 从 v1.0 到 Pro v2.0 的完整升级交付物。
> **作者**：<UserName> | **版权**：Copyright © 2026 by <UserName>. All rights reserved.

---

## 升级概要

| 维度 | v1.0 | Pro v2.0 |
|------|------|---------|
| 引擎数 | 7 | **9**（+E08 切片 +E09 调度） |
| 模式数 | 5 | **7**（+SLIDESHOW +FULL） |
| 输出形态 | HTML/MD/PDF | + **.pptx + 演讲台本** |
| KQS 维度 | 6 维 30 分 | **7 维 35 分**（+演奏度） |
| 阻断数 | 5 | **6**（+B6 演奏阻断） |
| 主题系统 | HTML 三主题 | **HTML 三主题 + PPT 双轨主题（继承+独立）** |
| 协作技能 | pdf | + **pptx + ppt-master** |

---

## 文件清单

```
knowledge-alchemist-pro/
├── README.md                                  ← 本文件，升级总览
├── SKILL.md                                   ← 主控（升级版，425 行/21KB）
├── engines/
│   ├── e08-ppt-slicing.md                    🆕 PPT 切片引擎（264 行/8.6KB）
│   └── e09-performance-orchestrator.md       🆕 演奏调度引擎（276 行/9.1KB）
└── shared/
    ├── s05-slide-component-library.md        🆕 切片组件库（25 类组件）
    ├── s06-ppt-theme-binding.md              🆕 PPT 主题绑定（3 继承+8 独立）
    └── s07-ppt-master-handoff.md             🆕 ppt-master 协作契约
```

**新增文件**：1 改 + 5 新增 = 6 个文件
**未变动**：e01-e07.md / s01-s04.md / examples/ 全部保留 v1.0 原样

---

## 部署方式

### 方式 A：原地升级（推荐）

把本目录下的所有文件覆盖到原 skill 路径：

```bash
# 备份原 skill
cp -r /mnt/skills/user/knowledge-alchemist /mnt/skills/user/knowledge-alchemist.v1.bak

# 部署新文件
cp SKILL.md /mnt/skills/user/knowledge-alchemist/SKILL.md
cp engines/e08-ppt-slicing.md /mnt/skills/user/knowledge-alchemist/engines/
cp engines/e09-performance-orchestrator.md /mnt/skills/user/knowledge-alchemist/engines/
cp shared/s05-slide-component-library.md /mnt/skills/user/knowledge-alchemist/shared/
cp shared/s06-ppt-theme-binding.md /mnt/skills/user/knowledge-alchemist/shared/
cp shared/s07-ppt-master-handoff.md /mnt/skills/user/knowledge-alchemist/shared/
```

### 方式 B：并行测试

把本目录改名为 `knowledge-alchemist-pro` 部署到 `/mnt/skills/user/`，与 v1.0 并存。
新触发词建议：`knowledge-alchemist-pro` 或 `知识炼金术Pro`。

---

## 升级前后对比

### 用户视角的能力变化

**v1.0 能做**：
- 上传知识材料 → 杂志级深度拆解 HTML 文章
- 上传知识材料 → 结构化学习笔记 MD
- 上传知识材料 → 精排版 PDF
- 跨窗口传承指令

**Pro v2.0 新增**：
- 上传知识材料 → **演讲级 PPT 文件（.pptx）**
- 上传知识材料 → **完整演讲台本（speaker notes + MD 版）**
- 一份知识矿石 → **同时产出 HTML 文章 + PPT 全套**
- PPT 智能识别"分享会 / 培训 / 路演"三种场景，各自切片协议
- PPT 视觉默认继承 HTML 气质，可一键切换至 8 套独立主题（Apple/麦肯锡/TED 等）
- 默认走轻量内置引擎（快），可一键调用 ppt-master 精修（精）
- PPT 诊断与风格切换（DIAGNOSE 与 STYLE 模式扩展支持 PPT）

### 用户喊话方式的变化

| 场景 | v1.0 喊话 | Pro v2.0 喊话 |
|------|---------|--------------|
| 拿一篇文章 | "拆解这份课程" | "拆解这份课程"（不变） |
| 拿一份 PPT | ❌ 不支持 | "把这份课程做成培训 PPT" |
| 全套交付 | ❌ 不支持 | "文章+PPT 全套都要" |
| 切换 PPT 风格 | ❌ 不支持 | "PPT 用 TED 风重做" |
| 调用专业设计 | ❌ 不支持 | "用 ppt-master 重做这版" |

---

## 三个核心架构亮点

### 亮点 1：双轨分流架构

E01-E04 是知识炼金的核心价值（共享前段，不动）。E05-E06 与 E08-E09 是双轨分流——一条走"阅读形态"，一条走"演讲形态"。两条管线在 E07 质量门汇合。

**意义**：PPT 不是文章的视觉切片，而是从知识本体重新生长出 PPT。同一份知识矿石，"读"和"讲"是两种完全不同的结构化方式。

### 亮点 2：PPT 三轨形态智能路由

讲解型（25-40 页）/ 培训型（50-80 页）/ 路演型（15-30 页），每种形态有独立切片协议、组件配比、密度规则。E08 通过四层路由（用户指令/场景关键词/受众规模/默认）智能判定。

**意义**：避免"一种 PPT 通吃所有场景"的伪通用。

### 亮点 3：PPT 双轨引擎（轻量 vs ppt-master）

默认走轻量内置（调用 pptx 公共技能），快速闭环；用户喊"专业设计"则走 ppt-master 联动，按 handoff 契约协作。knowledge-alchemist 不越位生产 ppt-master 擅长的事。

**意义**：尊重 Skill 生态的分工。炼金归炼金，演奏归演奏。

---

## 已知遗留与下一步迭代建议

### 当前版本未涉及

- 视频/音频形态（如生成讲解视频、录音演讲稿）
- 互动型 HTML 演讲（如 reveal.js / impress.js）
- 多语言 PPT（中英双语对照）
- PPT 动画与转场细节（当前由 ppt-master 处理或留白）

### 建议下一阶段（v2.1 候选）

1. **演讲台本朗读版**：自动生成带停顿/语气提示的朗读稿，可直接送 TTS
2. **PPT 案例标杆库**：跟 examples/example-reference.md 对应，新增 example-ppt-deck.md 标杆
3. **多语言切换**：FULL 模式支持中英文双版本同步产出

---

## 校验通过项

- ✅ description 字符数：727（Anthropic 硬上限 1024）
- ✅ SKILL.md 行数：425（Anthropic 软上限 500）
- ✅ 所有引擎/共享文件的命名遵循原 skill 规范
- ✅ 无破坏性变更（v1.0 用户的 DISTILL/QUICK/DIAGNOSE/STYLE/INHERIT 行为完全保留）
- ✅ 与 ppt-master、pptx、pdf 三个外部 skill 的协作边界明确
- ✅ 演讲台本归 knowledge-alchemist（核心血脉不让渡）

---

## 版权与署名

```
作者：<UserName>
版本：Pro v2.0
升级日期：2026-05
版权：Copyright © 2026 by <UserName>. All rights reserved.
```

