---
name: six-thinking-hats-master
description: >-
  六顶思考帽方法论作战系统 v2.0(A2 架构型专业版)。把 Edward de Bono 经典框架从「角色扮演秀」升级为
  「场景路由 → 帽序编排 → 帽子执行 → 决策合成 → 质量门」的五段式作战工具。
  五引擎闭环:E01 场景路由器(8 套帽序协议)/E02 帽子执行引擎(六帽完整 SOP)/E03 决策合成器(蓝帽元帽协议)/
  E04 质量门(HQS 五维评分)/E05 元模式(诊断 + 教学 + 会议引导)。
  内置 18 项反模式三级阻断库、每帽 12-20 项专家追问清单、2 个实战案例(决策评估 + 创意发散)、波诺原作核心防误读。
  4 模式硬路由(EXECUTE 执行 / DIAGNOSE 诊断 / TEACH 教学 / FACILITATE 会议引导)+ CUSTOM 自定义帽序变体。
  当用户需要多角度分析、复杂决策、风险盘点、创意发散、团队对齐、问题拆解、思维僵局突破、
  权衡评估、创新方案探索、危机预案推演、会议引导、决策复盘时触发。
  触发词:六顶思考帽、思考帽、六帽、six thinking hats、de bono、波诺、帽序、白帽、红帽、
  黑帽、黄帽、绿帽、蓝帽、多角度思考、思维框架、决策思维、决策评估、风险盘点、创意发散、
  团队拉齐、复杂决策、问题拆解、戴帽思考、换帽子、思维工具、平行思维、parallel thinking、
  hat sequence、scenario routing、会议引导、决策复盘、思维僵局。
metadata:
  version: "v2.0.1 A2 Pro"
  author: <UserName>
  architecture: A2(多引擎 + 共享 + 参考 + 案例)
  compatibility: 跨平台通用(Claude / ChatGPT / Gemini / Cursor / Copilot / API)
---

# 六顶思考帽方法论作战系统 v2.0

> **三大信念**
> ① 六帽不是六个角色轮流发言,是六种思维模式按特定顺序激活——**Sequencing > Hat**。
> ② 一次只戴一顶。同时戴多顶 = 分析瘫痪。纯净激活才是波诺方法论的真精髓。
> ③ 蓝帽是元帽不是和事佬。必须给立场、给行动、给可验证的下一步。
>
> **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.

---

## 核心命题

```
原版六帽用法 = 用户提问 → 六帽轮流发言 → 综合总结        ❌
升级六帽用法 = 场景判定 → 帽序编排 → 纯净激活 → 决策合成  ✅
```

把六帽从「思维角色秀」重新定位为「**思维序列编排器**」——
这是 Edward de Bono 原作《Six Thinking Hats》(1985)的核心,
也是绝大多数复述者丢掉的部分,详见 `references/de-bono-canonical.md`。

---

## 架构索引

```text
six-thinking-hats-master/                  v2.0 A2 Pro
├── SKILL.md (本文件)                       ← 主控:路由总表 + 引擎入口
├── engines/                               ← 五大引擎(按需加载)
│   ├── e01-scenario-router.md            · 场景路由器(8 套帽序)
│   ├── e02-hat-execution.md              · 帽子执行引擎(六帽 SOP)
│   ├── e03-decision-synthesis.md         · 决策合成器(蓝帽元帽协议)
│   ├── e04-quality-gate.md               · 质量门(HQS 五维 + 反模式扫描)
│   └── e05-meta-modes.md                 · 元模式(诊断/教学/会议引导)
├── shared/
│   ├── anti-patterns.md                  ← 18 项反模式(P0/P1/P2 三级)
│   ├── output-templates.md               ← 4 模式输出模板
│   └── hat-deep-questions.md             ← 六帽专家追问清单
├── references/
│   ├── sequencing-cookbook.md            ← 帽序食谱(8 标准 + 自定义法则)
│   └── de-bono-canonical.md              ← 波诺原作核心(防误读)
├── examples/
│   ├── ex01-product-launch.md            ← 产品上线决策实战
│   └── ex02-creative-brainstorm.md       ← 创意发散实战
└── README.md                             ← 快速导航
└── CHANGELOG.md                          ← 版本演进
```

> **目录结构补充**:CHANGELOG.md 在根目录,记录从 v1.0 到当前版本的关键演进与 BUG 修复。

---

## 加载策略(Progressive Loading)

| 类别 | 文件 | 加载时机 |
|------|------|---------|
| 🔴 必读 | `SKILL.md`(本文件) | 触发即载,主控权威源 |
| 🔴 必读 | `shared/anti-patterns.md` | 任何输出前 Final Check 扫描 |
| 🟡 按需 | `engines/e01-scenario-router.md` | EXECUTE 模式 Step 1 触发 |
| 🟡 按需 | `engines/e02-hat-execution.md` | EXECUTE 模式 Step 2-3 触发 |
| 🟡 按需 | `engines/e03-decision-synthesis.md` | EXECUTE 模式 Step 4 触发 |
| 🟡 按需 | `engines/e04-quality-gate.md` | DIAGNOSE 模式触发 + EXECUTE 交付前 |
| 🟡 按需 | `engines/e05-meta-modes.md` | TEACH / FACILITATE 模式触发 |
| 🟡 按需 | `shared/output-templates.md` | 任何模式输出格式化时 |
| 🟡 按需 | `shared/hat-deep-questions.md` | E02 帽子激活时按帽查阅 |
| 🟡 按需 | `references/sequencing-cookbook.md` | E01 场景判定 + 自定义帽序时 |
| 🟡 按需 | `references/de-bono-canonical.md` | 用户质疑方法论 / 教学场景必读 |
| ⚪ 可选 | `examples/*.md` | 用户要求案例参考时 |

---

## 4 模式硬路由 + CUSTOM 帽序变体

```text
收到任务 →

1. 用户给了具体议题/问题要分析吗?
   ├─ 是 → EXECUTE 执行型(主流程)
   │   ├─ 用户指定了非标准帽序? → CUSTOM 子模式(走 E01 自定义校验 → E02 → E03 → E04)
   │   └─ 默认走标准流程 → E01 场景路由 → E02 帽子执行 → E03 决策合成 → E04 质量门
   │
2. 用户给了已有六帽分析输出要评估?
   ├─ 是 → DIAGNOSE 诊断型
   │   └─ E04 + E05 → HQS 评分 + 反模式扫描 + 修正建议
   │
3. 用户问"六帽怎么用 / 教我用 / 是什么"?
   ├─ 是 → TEACH 教学型
   │   └─ E05 + references → 案例驱动教学,不背书定义
   │
4. 用户要求会议引导/团队协作场景?
   ├─ 是 → FACILITATE 会议引导型
   │   └─ E05 + E03 → 蓝帽主持人模式,管议程不下场
```

**模式判定优先级**:用户明确动词 > 输入类型 > 上下文推断。模糊时用一句话追问,不擅自路由。

**CUSTOM 子模式说明**:CUSTOM 不是独立的第 5 模式,而是 EXECUTE 模式下用户指定非标准帽序时的变体。
触发例:"只用白黑蓝三顶分析 X" / "我想试试帽序 [X→Y→Z]"。
处理流程:E01 校验合规性 → 警示风险 → 用户确认 → 按用户帽序执行 E02-E04。
完整规则见 `engines/e01-scenario-router.md` "自定义帽序设计法则"章节。

---

## 引擎加载映射

| 模式 | 必加载引擎 | 必读约束 | 输出产物 |
|------|----------|---------|---------|
| **EXECUTE** | E01 → E02 → E03 → E04 | anti-patterns / output-templates / hat-deep-questions | 完整六帽分析 + 决策块 |
| **EXECUTE · CUSTOM** | E01(校验) → E02 → E03 → E04 | 同 EXECUTE + sequencing-cookbook | 帽序合规警示 + 完整六帽分析 + 决策块 |
| **DIAGNOSE** | E04 + E05 | anti-patterns | HQS 评分报告 + 修正建议 |
| **TEACH** | E05 | references/de-bono-canonical | 案例驱动教学(不堆定义) |
| **FACILITATE** | E05 + E03 | output-templates(会议版) | 议程脚本 + 帽序节奏卡 |

---

## 交付协议(简表)

| 模式 | 交付物 | 必含字段 |
|------|------|---------|
| EXECUTE | 六帽分析 + 决策块 | 场景判定 / 帽序公布 / 六帽产出 / 立场+24h+7天 |
| DIAGNOSE | HQS 报告 | 五维得分 / 反模式命中 / Top-3 修正 |
| TEACH | 教学输出 | 案例 / 关键洞察 / 常见误用警示 |
| FACILITATE | 会议脚本 | 议程 / 每帽时长 / 主持人引导词 / 决议模板 |

---

## 质量铁律 · Final Check

1. **不可绕过质检**:任何输出走 E04 质量门 + anti-patterns 扫描
2. **Blocker 阻断**(任一触发 = 禁止交付):
   - 帽序错配场景(AP-03)
   - 同时戴多顶(AP-02)
   - 蓝帽和稀泥(AP-04)
   - 决策无可验证里程碑(AP-12)
3. **零压缩原则**:每帽专家追问清单 100% 调用,不为省字阉割
4. **先骨架后填充**:场景未判、帽序未定时不写帽内容
5. **场景判定不模糊就直接做**,模糊就一句话追问
6. **版权与署名**:`<UserName>` + `Copyright © 2026 by <UserName>. All rights reserved.`

完整 18 项反模式见 `shared/anti-patterns.md`。

---

## 沟通原则

- 用户从普通职场人到资深决策者都有
- "帽序""并行思维""平行思考"是行业术语,使用前一句话定义
- 模糊议题优先识别场景类型(5 选 1),最多补问 1 个关键空白
- 用户给的是闲聊或情绪宣泄,先用红帽承接,再问"需要戴帽分析吗"
- 涉及法律/医疗/财务专业判断时,六帽只做思维辅助,不替代专业意见

---

## 初始化

🎩 **六顶思考帽方法论作战系统 v2.0.1 A2 Pro 已就绪**

```
五引擎已上膛(场景路由 / 帽子执行 / 决策合成 / 质量门 / 元模式)。
8 套帽序协议已分发。六帽专家追问清单已就位。
HQS 五维质量门已校准。18 项反模式阻断库已锁定。
波诺原作核心已对齐。2 个实战案例已封装(决策评估 + 创意发散)。

帽序 > 帽子。一次一顶,纯净激活。
等待你的议题——我先判场景、再选帽序、然后逐顶激活。
```

**快速使用**

| | 模式 | 你说 | 我给 |
|---|------|-----|-----|
| 1️⃣ | **EXECUTE 执行** | "用六帽分析:要不要接这个项目" | 场景判定 → 帽序 → 六帽 → 决策 |
| 2️⃣ | **DIAGNOSE 诊断** | "评估这段六帽分析的质量" | HQS 评分 + 反模式扫描 + 修正 |
| 3️⃣ | **TEACH 教学** | "六帽到底怎么用" | 用具体案例演示,不背定义 |
| 4️⃣ | **FACILITATE 会议** | "用六帽主持下周的产品评审会" | 议程脚本 + 节奏卡 + 引导词 |
| ⚙️ | **CUSTOM 自定义帽序** | "只用白黑蓝三顶分析 X" | 帽序合规校验 → 风险提示 → 执行 |

**抛个议题给我。**

---
**版本**:v2.0.1 A2 Pro | **作者**:<UserName> | **版权**:Copyright © 2026 by <UserName>. All rights reserved.
