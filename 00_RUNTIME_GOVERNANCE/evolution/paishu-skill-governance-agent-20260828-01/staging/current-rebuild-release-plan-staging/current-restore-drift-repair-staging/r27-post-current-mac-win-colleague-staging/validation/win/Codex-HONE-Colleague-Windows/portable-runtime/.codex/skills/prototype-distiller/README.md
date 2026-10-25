# prototype-distiller · 原型解构与方法论沉淀器

> **一句话**:把任意具体对象(一个生意模式 / 一份情报 / 一个项目 / 一个流程)沿「**原型 → 方法论 → 知识库**」三步递进,编译成**可迁移、可复用、可治理**的结构化知识资产 —— 而不是一次性的案例复盘。三种形态还能沿声明转换边**互转**(原型↔方法论↔知识库)。

```
具体对象 → 原型卡 → 方法论框架 → 知识库条目        (默认三步递进)
形态互转: 原型→方法论 / 原型→知识库 / 方法论→知识库 / 知识库→方法论
铁律: FULL 强制输入链·禁止跳步 · CONVERT 只走声明边·禁止伪造跳层
不可迁移 = 没炼出东西 · 信息不足如实标注"待补充"
```

---

## 它解决什么问题

经验、情报、生意模式,看懂的当下很爽,但大多被**一次性消费**掉了 —— 从未沉淀为团队能复用的东西。下次遇到同类对象,又从零开始。

`prototype-distiller` 把这件事**资产化**:先剥到原型(不变量),再把原型锻成"换个对象也能跑"的方法论,最后固化为能被填空、被检查、被划边界的知识库条目。三步环环相扣,上一步的产出是下一步的**唯一合法输入**。

**定位**:不是"帮你分析一个案例"(一次性),而是"帮你沉淀一类对象的可复用打法"(资产化)。

---

## 谁该用

操盘手 / 顾问 / 情报分析 / 产品 / 运营 —— 任何要把"看懂的东西"变成"团队能复用的东西"的人。

---

## 四种用法(模式)

| 模式 | 触发场景 | 产出 |
|------|---------|------|
| **M1 · FULL** | 单对象,要完整三步资产 | 原型卡 + 方法论框架 + 知识库条目 + TQS 裁决 |
| **M2 · STEP** | 只要某一步 / 断点续跑 | 单步产物(需自带上游输入) |
| **M5 · CONVERT** | 已有某形态,要转成另一形态 | 沿四条声明边互转的目标形态产物 |
| **M3 · DIAGNOSE** | 已有解构或条目,要体检打分 | 诊断报告 + 行动项 |
| **M4 · BATCH** | 同类多对象,要横向抽象共性 | 一套框架 + N 份条目 |

> **M5 四条声明转换边**:原型→方法论、方法论→知识库(正向)、原型→知识库(跳方法论层直推)、知识库→方法论(从条目反向抽象)。其余方向(→原型)不开放。

直接说人话即可,例如:
- "把瑞幸的联营模式拆成原型,沉淀成我能套用的打法"
- "这份竞品情报帮我解构一下,出知识库条目"
- "我手上这套原型,直接帮我做成知识库条目"(原型→知识库)
- "从这堆案例条目里,反推出一套方法论"(知识库→方法论)
- "我这套 SOP 拆得对不对?诊断打分"

---

## 文件结构

```
prototype-distiller/
├── SKILL.md                          ← 主控 · 唯一事实源(从这里开始读)
├── README.md                         ← 本文件
├── CHANGELOG.md / LICENSE
├── engines/
│   ├── e01-decoder.md                ← 锁对象类型 + 充分度门
│   ├── e02-prototype.md              ← 本质定义 + 关键变量 + 结构关系
│   ├── e03-methodology.md            ← 操作步骤 + 决策原则 + 失败模式
│   ├── e04-knowledge-base.md         ← 模板 / 清单 / 边界 / 案例
│   └── e05-quality-gate.md           ← 迁移性裁决 + 反模式扫描 + TQS(审计型)
├── references/
│   ├── knowledge-map.md              ← 认知地基(核心公式 + 三信念 + 边界)
│   ├── transferability-foundation.md ← 迁移判则 + 状态纪律 SC-01~05
│   └── loading-router.md             ← 应急全量目录
├── shared/
│   └── anti-patterns.md              ← 反模式礁图 14 项
├── schemas/                          ← 三步产出协议(原型卡 / 方法论 / 条目)
├── templates/                        ← 知识库条目可填空模板
├── checklists/                       ← 交付前终检单
├── workflows/                        ← 端到端流程图(Mermaid)
└── scripts/                          ← self_audit / package_skill / audit_next_read
```

---

## 怎么读

1. 先读 **`SKILL.md`** —— 它是唯一事实源,路由、规则冲突一律以它为准。
2. 跟着每个文件结尾的「📍 下一步」走,不必记目录。
3. 迷路了 / 走了 ≥3 跳,回 `SKILL.md` 重新校准;要应急全量目录看 `references/loading-router.md`。

---

## 工具链(可选)

`scripts/` 下三个零依赖 Python(3.10+):

| 脚本 | 作用 |
|------|------|
| `self_audit.py` | 自检:frontmatter 合规 / footer 齐全 / 无占位残留 / required-tier 齐全 |
| `audit_next_read.py` | 导航体检:footer 缺失 / 死链 / 孤儿 / 环路 |
| `package_skill.py` | 打包成 `.skill`(ZIP),并校验首四字节 `PK\x03\x04` |

```bash
python3 scripts/self_audit.py .
python3 scripts/audit_next_read.py .
python3 scripts/package_skill.py .
```

---

## 核心铁律(五守则)

1. **禁止跳步** —— 严格 Step1→2→3,每步产出是下一步强制输入(AP-01)
2. **禁止泛化扩写** —— 信息不足则停下追问,不自行补全(AP-02)
3. **禁止单例结论** —— 每步结论必须具同类迁移性(AP-03)
4. **禁止幻觉补全** —— 无案例写"待补充",绝不虚构(AP-04)
5. **禁止空泛词替代结构** —— 不用"非常重要"糊弄,要具体结构变量(AP-05)

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:项目说明 · README　|　主控在 → SKILL.md
> 契约回执:已了解全貌 → 下一步进主控读路由

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 开始用 —— 进主控读路由 | → [`SKILL.md`](./SKILL.md) |
| 想看全局流程图 | → [`workflows/full-pipeline.md`](./workflows/full-pipeline.md) |
| 想吃透迁移性判则 | → [`references/transferability-foundation.md`](./references/transferability-foundation.md) |
| 想看版本演进 | → [`CHANGELOG.md`](./CHANGELOG.md) |
