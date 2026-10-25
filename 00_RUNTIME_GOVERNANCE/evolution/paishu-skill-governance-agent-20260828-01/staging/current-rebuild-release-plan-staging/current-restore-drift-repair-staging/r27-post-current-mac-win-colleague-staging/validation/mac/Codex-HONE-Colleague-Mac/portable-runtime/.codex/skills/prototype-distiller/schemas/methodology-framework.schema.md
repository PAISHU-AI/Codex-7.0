# Schema · 方法论框架(Methodology Framework)

> Step 2 产出契约。E03 产出,作为 E04 的强制输入。输入 = Step 1 原型卡。

---

## 字段

```yaml
methodology:
  steps:                    # 3-7 步, 每步"动词+对象+标准"
    - "动词 + 对象 + 做到什么程度算完"
  decision_rules:           # ≥ 3 条, 条件可判定 + 动作可执行
    - "If <可判定条件> Then <可执行动作>"
  failure_modes:            # ≥ 1, 复杂对象 2-3
    - combo: "变量A × 变量B 同时崩"
      early_signal: "崩之前可观测的早期信号"
```

## 渲染模板(对外)

```
▌Step 2 · 方法论框架

操作步骤:
1. <动词+对象+标准>
2. <动词+对象+标准>
3. <动词+对象+标准>

决策原则:
- If <条件> Then <动作>
- If <条件> Then <动作>
- If <条件> Then <动作>

失败模式:
- <变量A × 变量B 同时崩> | 早期信号:<可观测前兆>
```

## 校验项

```
☐ 每步三件齐:动词 / 对象 / 标准(防 AP-05)
☐ 每步可追溯到某个 key_variable(防凭空新增)
☐ 决策原则 ≥ 3, 条件可判定、动作可执行
☐ 每个失败模式带早期信号(防 AP-09)
☐ 抹专有名词换同类对象, 框架仍跑得通(防 AP-03)
```

## CONVERT 变体:知识库 → 方法论(反向边 ④)

当本框架由 **E03 §4.5 反向抽象子协议**从已有知识库条目归纳而来(而非从原型推演)时,字段约束多两条:

```
☐ trace 额外含 induced_from: [条目ID/案例引用...] —— 每条步骤/原则/失败模式标明由哪些实例归纳
☐ 每条须回指 ≥1 个真实实例; ≥2 个实例佐证才升格(实例可来自同一条目案例索引或多条同类条目)
☐ 条目里没有的, 一律标"待补充", 禁止凭"方法论应该长这样"补全(防 AP-04)
```

其余字段(steps / decision_rules / failure_modes)与正向产出**同构**,E05 按相同 schema 验收。

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:协议层 · schemas/methodology-framework　|　回主控校准 → SKILL.md
> 契约回执:方法论协议已对照 → 下一步写知识库条目

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 回方法论引擎 | → [`../engines/e03-methodology.md`](../engines/e03-methodology.md) |
| 下一步写知识库条目 | → [`knowledge-base-entry.schema.md`](./knowledge-base-entry.schema.md) |
| 回协议索引 | → [`INDEX.md`](./INDEX.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
