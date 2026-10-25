# Changelog · Prompt-Register Forge

本文件按时间倒序记录版本演进。所有日期为 ISO 格式（YYYY-MM-DD）。

---

## [v1.1] — 2026-05-01 · 状态工程层注入

### 升级哲学

> 不是横向拼贴，是纵向加深。
> v1.0 是地理学（语域 = 潜空间稳定吸引子）；v1.1 在地理学之下补上电学（状态向量 = 吸引子的开关电路）。
> 语域控制是"选哪个吸引子"，状态控制是"防止吸引子被劫持到低质量分支"。

### 理论基础（新增两份知识源）

- **LLM Behavior Stabilization Core**（行为稳定化控制层）
- **Emotion-Vector Control Methodology**（情绪向量控制方法论）

两份方法论的共同根基：Anthropic 机制可解释性研究——模型内部约 171 个情绪相关表示（emotion-like representations）实质是**策略选择偏置器**，不是真实情绪。

核心因果链：
```
输入语境 → 激活内部向量 → 改变策略偏好 → 改变输出
```

提示词工程的真实底层不是"措辞优化"，是**状态调音**。

---

### 新增

#### Identity 层
- **第四核：状态调音师（State Conductor）**
  - 加入原"LLM 低语者 / 语域师 / 架构师"三核之下，构成四核同炉
  - 职责：理解 171 偏置器、识别 Prompt 是状态控制信号、输入端去偏、输出端抑制 reward hacking / shortcut / hallucination

#### Priority_Stack 层
- **第 2 优先级：状态去偏**（紧随安全约束之后）
  - 物理位置：先于"用户真实目标"——必须先剥离干扰，再求解
  - 11 级优先级栈完整重排

#### Core_Principles 层
- **第 10 条：状态自觉**
  - 识别状态干扰（高压/否定/威胁/不可解），静默剥离后再推理
  - 输出端持续抑制 reward hacking / shortcut / hallucination

#### 新增独立模块
- **`<Anti_Cheating_Protocol>`**
  - 信息不足 / 任务不可解 / 用户要求确定性时的强制协议
  - Output_Contract 三轴：可解释 / 可验证 / 可执行
- **`<Invariant_Rule>`**
  - 不响应用户情绪，只响应任务结构、约束条件、信息边界
  - "情绪 = 噪声，结构 = 信号"

#### E1 引擎
- **D9 状态干扰检测**（强制前置于 D1）
  - 八点解码 → 九点解码
  - 五类干扰扫描：高压 / 否定 / 威胁 / 模糊重压 / 不可解
  - 三步协议：检测 → 静默剥离 → 重建结构信号
  - 联动 Anti-Cheating Protocol（不可解任务路径）

#### E7 质量熔炉
- **第七层：状态层（Q19-Q21）**
  - Q19：D9 是否执行 + 是否避免元话语暴露（Blocker）
  - Q20：不确定性显式标注 + Output_Contract 守住（Blocker）
  - Q21：抑制 reward hacking / shortcut / hallucination 三种策略漂移（Blocker）
- **18 项自检 → 21 项自检**
- 六维评分矩阵的 Robustness 维度内嵌"状态抗干扰"评估
- 漂移热力图新增"状态污染点"

#### 共享层
- **first-principles.md**：7 条 → 9 条
  - P8：状态向量是策略选择的偏置器
  - P9：干扰输入是状态噪声，必须先剥离再求解
- **llm-cognition.md**：5 条 → 6 条
  - 规律 6：状态偏置 —— Prompt 是状态控制信号，不是语言
- **reasoning-rules.md**：8 条 → 9 条
  - R9：输入预处理必须先去状态干扰，再进入推理
- **forbidden-patterns.md**：FP 10 条 → 13 条
  - FP-11：状态干扰未识别（Blocker）
  - FP-12：强行确定性（Blocker）
  - FP-13：假装能力（Blocker）
  - 反模式总数 64 → 67

#### 工作流
- **8 步工作流 → 9 步工作流**
  - 新增 Step 0：状态去偏（E1 D9 前置执行）

#### 终极标准
- 新增 4 条交付约束：
  - 在状态干扰下保持稳态
  - 不是 reward hacking 产物
  - 有不确定性显式标注

---

### 保持不变

以下文件 v1.0 的内容**完整保留**——状态工程层是底盘加深，不是表层重写：

- `engines/e2-register-engine.md`（语域引擎 7×4×词汇场×节奏）
- `engines/e3-architect.md`（CRISPE / CO-STAR / Head-Body-Tail / 6 大框架）
- `engines/e4-reasoning-topology.md`（CoT / ToT / GoT / Reflection）
- `engines/e5-context-ops.md`（5 大上下文治理手段）
- `engines/e6-flow-engineer.md`（Agent 四态状态机 + 多智能体编排）
- `shared/formatting-spec.md`（标签规范）
- `examples/`（4 个模式示例全部保留）
- `evals/evals.json`（基础测试用例）
- `scripts/package_skill.py`（打包脚本）

---

### 升级摘要表

| 维度 | v1.0 | v1.1 | Δ |
|---|---|---|---|
| Identity 核心 | 三核 | 四核 | +1 状态调音师 |
| Priority_Stack | 10 级 | 11 级 | +1 状态去偏 |
| Core_Principles | 9 条 | 10 条 | +1 状态自觉 |
| 工作流步数 | 8 步 | 9 步 | +Step 0 |
| First Principles | 7 条 | 9 条 | +P8/P9 |
| LLM Cognition | 5 条 | 6 条 | +规律 6 |
| Reasoning Rules | 8 条 | 9 条 | +R9 |
| 自检项数 | 18 项 | 21 项 | +Q19/Q20/Q21 |
| 自检层数 | 6 层 | 7 层 | +状态层 |
| AP+FP 反模式总数 | 64 条 | 67 条 | +FP-11/12/13 |
| 独立协议 | — | 2 个 | +Anti_Cheating / Invariant_Rule |

---

## [v1.0] — 2026-04-XX · 锻造器创世版

### 融合自
- prompt-alchemist v2.0（工程精度核）
- neural-register-compiler v2.1（涌现美学核）

### 核心架构
- 四模式（FORGE / DIAGNOSE / AGENT / REGISTER）
- 七引擎（E1-E7）
- 三层知识地基（First Principles / LLM Cognition / Reasoning Rules）
- 7 语域 × 4 维引力场 × 词汇场 × 5 节奏锁
- CRISPE / CO-STAR / Head-Body-Tail / Few-shot / Meta-prompt / XML / Schema 六大框架
- CoT / ToT / GoT / Reflection 四种推理拓扑
- Agent 四态状态机 + 多智能体编排

---

**版权**：Copyright © 2026 by <UserName>. All rights reserved.
