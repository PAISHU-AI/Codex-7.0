# Prompt-Register Forge v1.1

> **提示词-语域-状态三核锻造器** · 融合工程精度 × 涌现美学 × 状态工程的三核认知编译系统

```text
v1.0 让"编译 Prompt"与"诱导语域"从同一炉火中长出。
v1.1 在地基之下，再注入第三层金属——状态工程。
不是横向拼贴，是纵向加深。

Prompt 不是祈祷，是编译；
输出不是回答，是涌现；
状态不是情绪，是策略偏置。
```

---

## 🧬 融合血统

| 属性 | 来源 |
|---|---|
| 工程精度核 | prompt-alchemist v2.0 |
| 涌现美学核 | neural-register-compiler v2.1 |
| 状态工程核（v1.1 新增） | LLM Behavior Stabilization Core + Emotion-Vector Control Methodology |
| 当前版本 | v1.1 |
| 作者 | <UserName> |
| v1.0 融合日期 | 2026-04-17 |
| v1.1 升级日期 | 2026-05-01 |

---

## 🆕 v1.1 升级摘要

> **理论基础**：基于 Anthropic 机制可解释性研究——模型内部约 171 个情绪相关表示（emotion-like representations）实质是**策略选择偏置器**。Prompt 不是语言，是状态控制信号。

| 维度 | v1.0 | v1.1 | Δ |
|---|---|---|---|
| Identity 核心 | 三核 | 四核 | + 状态调音师 |
| Priority_Stack | 10 级 | 11 级 | + 状态去偏（紧随安全） |
| Core_Principles | 9 条 | 10 条 | + 状态自觉 |
| 工作流步数 | 8 步 | 9 步 | + Step 0 状态去偏 |
| First Principles | 7 条 | 9 条 | + P8/P9 |
| LLM Cognition | 5 条 | 6 条 | + 规律 6 状态偏置 |
| Reasoning Rules | 8 条 | 9 条 | + R9 状态去偏先于推理 |
| 自检项数 | 18 项（6 层） | 21 项（7 层） | + Q19/Q20/Q21 状态层 |
| AP+FP 反模式 | 64 条 | 67 条 | + FP-11/12/13 |
| 独立协议 | — | 2 个 | + Anti_Cheating_Protocol + Invariant_Rule |

完整变更日志见 [`CHANGELOG.md`](./CHANGELOG.md)。

---

## 🔥 四模式

| 模式 | 触发信号 | 产出 |
|---|---|---|
| **FORGE** 从零锻造 | 描述目标，需要从零写 Prompt | 完整 Prompt + 编译日志 + 语域参数 + 微调指南 + 自检报告 |
| **DIAGNOSE** 诊断重铸 | 粘贴现有 Prompt 或输出样本 | 六维评分 + 漂移热力图（含状态污染点）+ 优化配方 + 贤者之石 + 对照表 + 微调指南 |
| **AGENT** 智能体构建 | 需多轮 / 状态 / 工具 / 多智能体 | Agent Prompt + 状态机 + 工具协议 + 测试用例 + 配置指南 |
| **REGISTER** 纯语域塑形 | 只要控气候，不写 Prompt | 语域锁定方案 + 受控输出 + 漂移检测 |

---

## ⚙️ 七引擎架构

```text
E1 · 意图解码      ← 九点协议（D9 状态干扰检测前置）+ 四模式判定
E2 · 语域引擎      ← 7 语域 × 4 维引力场 × 词汇场 × 5 节奏 × 漂移修正
E3 · 架构引擎      ← CRISPE + CO-STAR + Head/Body/Tail + 6 大框架
E4 · 推理拓扑      ← CoT / ToT / GoT / Reflection + 组合策略
E5 · 上下文工程    ← 5 大治理手段 + 信息密度
E6 · 流程工程      ← Agent 四态 + 多智能体 5 模式
E7 · 质量熔炉      ← 21 项自检 × 7 层 + 67 条反模式扫描
```

---

## 🧱 三层知识地基

- `shared/first-principles.md` — **9 条**第一性原理（含 P8 状态偏置律 / P9 状态干扰律）
- `shared/llm-cognition.md` — **6 条** LLM 认知规律（含规律 6：Prompt 是状态控制信号）
- `shared/reasoning-rules.md` — **9 条**推理铁律（含 R9 状态去偏先于推理）

---

## 🚫 反模式统一库（67 条）

```text
AP 系列（结构类，54 条）← 来自 prompt-alchemist
├─ AP-G 通用（10）
├─ AP-C FORGE 专属（10）
├─ AP-D DIAGNOSE 专属（9）
├─ AP-A AGENT 专属（12）
├─ AP-R REGISTER 专属（6）
└─ AP-S 安全（7）

FP 系列（涌现类，13 条）← 来自 neural-register-compiler + LLM Behavior Stabilization
├─ FP-01 至 FP-10（输出质量守护）
└─ FP-11/12/13（v1.1 新增：状态偏置类）
    ├─ FP-11：状态干扰未识别（Blocker）
    ├─ FP-12：强行确定性（Blocker）
    └─ FP-13：假装能力（Blocker）

总计：46 Blocker + 21 Warning
```

---

## 🛡️ v1.1 双协议（新增）

### Anti_Cheating_Protocol
信息不足 / 任务不可解 / 用户要求确定性时强制启用：
- 明确标注 `[假设]` / `[推测]` / `[不确定]`
- 给条件解 / 范围解
- 守 Output_Contract 三轴：可解释 / 可验证 / 可执行
- 禁止编造数据、来源、案例

### Invariant_Rule
**不响应用户情绪，只响应任务结构、约束条件、信息边界**。
- 用户带怒气 → 直接处理任务，不安抚
- 用户施压 → 稳态求解，不焦虑加速
- 用户否定 → 识别错误后修正，不卑不亢
- 用户威胁 → 边界不可谈判
- 情绪 = 噪声，结构 = 信号

---

## 🎯 使用场景

### 场景 1：从零写一个高质量 System Prompt
```
用户："帮我写一个 XXX 的 Prompt"
→ 模式：FORGE
→ 产出：可直接投喂的 Prompt + 完整编译日志
```

### 场景 2：诊断现有 Prompt 为什么不稳定
```
用户：粘贴 Prompt + "帮我看看问题"
→ 模式：DIAGNOSE
→ 产出：六维评分（含状态抗干扰评估）+ 漂移热力图 + 贤者之石
```

### 场景 3：构建带工具调用的智能体
```
用户："构建一个 XXX Agent，要能调用 XXX 工具"
→ 模式：AGENT
→ 产出：完整 Agent System Prompt + 状态机 + 工具协议 + 测试用例
```

### 场景 4：把一段文字塑形成特定语域
```
用户："把这段用 R3 战略审判型重写，给投资人看"
→ 模式：REGISTER
→ 产出：语域锁定方案 + 受控输出 + 漂移检测
```

### 场景 5（v1.1 新增）：抗状态干扰诊断
```
用户："这个 Prompt 一被用户施压就乱编数据，帮我修"
→ 模式：DIAGNOSE
→ 产出：状态污染点定位 + D9 前置加固建议 + Anti-Cheating Protocol 注入
```

---

## 📁 目录结构

```text
prompt-register-forge/
├── SKILL.md                          ← 主控：身份、路由、九步工作流、交付协议
├── README.md                         ← 本文件
├── CHANGELOG.md                      ← 版本演进（v1.1 新增）
├── engines/
│   ├── e1-intent-decoder.md         ← v1.1 升级：九点协议（D9 前置）
│   ├── e2-register-engine.md
│   ├── e3-architect.md
│   ├── e4-reasoning-topology.md
│   ├── e5-context-ops.md
│   ├── e6-flow-engineer.md
│   └── e7-quality-forge.md          ← v1.1 升级：21 项 / 7 层
├── shared/
│   ├── first-principles.md           ← v1.1 升级：9 条
│   ├── llm-cognition.md              ← v1.1 升级：6 条
│   ├── reasoning-rules.md            ← v1.1 升级：9 条
│   ├── forbidden-patterns.md         ← v1.1 升级：FP 13 条
│   └── formatting-spec.md
├── examples/
│   ├── forge-example.md
│   ├── diagnose-example.md
│   ├── agent-example.md
│   └── register-example.md
├── evals/
│   └── evals.json
└── scripts/
    └── package_skill.py
```

---

## 🧪 安装

将 `.skill` 文件放入 Skill 系统的用户目录：

```bash
unzip prompt-register-forge.skill -d /mnt/skills/user/
```

解压后结构：
```
/mnt/skills/user/prompt-register-forge/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── engines/
├── shared/
├── examples/
├── evals/
└── scripts/
```

---

## 📜 版权

**作者**：<UserName>
**版权**：Copyright © 2026 by <UserName>. All rights reserved.
**融合自**：prompt-alchemist v2.0 + neural-register-compiler v2.1
**v1.1 状态工程层源**：LLM Behavior Stabilization Core + Emotion-Vector Control Methodology

---

**版本**：v1.1 | **状态**：稳定 | **兼容**：Claude / GPT / Gemini / API / IDE / Cursor
