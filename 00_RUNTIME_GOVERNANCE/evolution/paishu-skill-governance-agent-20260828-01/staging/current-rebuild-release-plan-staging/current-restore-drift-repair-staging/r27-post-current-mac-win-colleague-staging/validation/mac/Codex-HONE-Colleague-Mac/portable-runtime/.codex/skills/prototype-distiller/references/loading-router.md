# Loading Router · 应急全量目录

> **Role**: 链路断了、或调试某条路径时才读的【应急】全量加载图。正常运行靠主控点火表 + 各文件 `下一步` 自导航,不预载本文件。
>
> **Read order**: 按需 · 仅在链路断裂/调试时。

---

## §1 · 三层加载策略

| 层 | 文件 | 何时载 |
|----|------|--------|
| 🔴 必读(3) | `references/knowledge-map.md` · `references/transferability-foundation.md` · `shared/anti-patterns.md` | 每次触发 |
| 🟡 按需 | engines/* · schemas/* · templates/* · checklists/* | 沿 `下一步` 走到才载 |
| ⚪ 可选 | workflows/full-pipeline.md · scripts/* | 需要流程图/打包时 |

---

## §2 · 模式 → 全路径(应急)

| 模式 | 完整引擎链 |
|------|-----------|
| **M1 FULL** | E01 → E02 → E03 → E04 → E05 → checklists/delivery-final-check |
| **M2 STEP** | E01(定位步) → 对应单步引擎 → E05(局部校验) |
| **M5 CONVERT** | E01(认源形态+定声明边) → 边①原型→方法论=E03 / 边②方法论→知识库=E04 / 边③原型→知识库=E04 §4.6 直推 / 边④知识库→方法论=E03 §4.5 反向 → E05(按目标形态验收) |
| **M3 DIAGNOSE** | E05(起手:迁移性自检+反模式+TQS) → 必要时回溯对应步引擎 |
| **M4 BATCH** | 逐对象 E01→E02→E03 → E04 §4.5 横向抽象 → E05 |

---

## §3 · 文件 → 反向入链(防孤儿)

| 文件 | 入链来源 |
|------|---------|
| engines/e01-decoder | SKILL 点火表 + knowledge-map 下一步 |
| engines/e02-prototype | e01 下一步 |
| engines/e03-methodology | e02 下一步 |
| engines/e04-knowledge-base | e03 下一步 |
| engines/e05-quality-gate | e04 下一步 + SKILL 点火表(M3) |
| schemas/* | 对应引擎 下一步 + schemas/INDEX |
| templates/* | e04 下一步 |
| checklists/delivery-final-check | e05 下一步 |
| workflows/full-pipeline | SKILL 模块速查 |

---

**Version**: v1.0 · Genesis Edition · 2026-06
**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这:参考层 · references/loading-router(应急)　|　回主控校准 → SKILL.md
> 契约回执:已定位全量路径 → 回主控按点火表重走

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 链路修好,回主控重走 | → [`../SKILL.md`](../SKILL.md) |
| 要查反模式定义 | → [`../shared/anti-patterns.md`](../shared/anti-patterns.md) |
| 要看端到端流程图 | → [`../workflows/full-pipeline.md`](../workflows/full-pipeline.md) |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → [`../SKILL.md`](../SKILL.md)(回主控重新校准) |
