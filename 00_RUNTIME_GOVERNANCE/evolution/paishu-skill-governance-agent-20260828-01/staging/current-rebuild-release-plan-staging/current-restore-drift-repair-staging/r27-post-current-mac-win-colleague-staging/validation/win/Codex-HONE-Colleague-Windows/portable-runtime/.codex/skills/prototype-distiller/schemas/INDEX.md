# Schemas · 输出协议索引

> **Role**: 三步产出的结构契约。FULL 模式下每步输出须符合对应 schema 才能作为下一步强制输入;CONVERT 模式下 E05 按**目标形态**的 schema 验收。三份 schema 即三种知识形态本身,转换边在它们之间连线(见下)。
>
> **Read order**: 按需 · 写对应步产出时载入。

| 步骤 | 引擎 | 协议 |
|------|------|------|
| Step 1 原型卡 | E02 | [`prototype-card.schema.md`](./prototype-card.schema.md) |
| Step 2 方法论框架 | E03 | [`methodology-framework.schema.md`](./methodology-framework.schema.md) |
| Step 3 知识库条目 | E04 | [`knowledge-base-entry.schema.md`](./knowledge-base-entry.schema.md) |

**形态转换边(M5)**:原型卡 →② 方法论框架 →② 知识库条目(正向);原型卡 ⇢③ 知识库条目(直推·跳层);知识库条目 ⇢④ 方法论框架(反向抽象)。无论走哪条边,产出都必须符合**目标形态**的 schema。详见 [`../workflows/full-pipeline.md`](../workflows/full-pipeline.md) §转换边。

---

## 输出格式总规(对应源 Prompt Output_Format)

- 每步以独立区块输出,区块标题:`▌Step N · [步骤名]`
- 关键变量加粗
- 结构关系用 `→`(驱动) `⊣`(制约)
- 知识库模块用表格/清单,确保可直接复制使用
- 长度控制:Step1 ≤ 400字 · Step2 ≤ 500字 · Step3 ≤ 800字

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:协议层 · schemas/INDEX　|　回主控校准 → SKILL.md
> 契约回执:已索引三步协议 → 下一步查对应步 schema

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 写原型卡 | → [`prototype-card.schema.md`](./prototype-card.schema.md) |
| 写方法论框架 | → [`methodology-framework.schema.md`](./methodology-framework.schema.md) |
| 写知识库条目 | → [`knowledge-base-entry.schema.md`](./knowledge-base-entry.schema.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
