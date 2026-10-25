# E04 · 共振 & 去 AI 味质检门 — Resonance & De-AI Gate

> **Role**：初稿的质检门。审五件事：共振、金句、价值供给、降维、去 AI 味。任一不过 → 回炉，不放行。这是本 skill 的防御核心。
>
> **Read order**：按需 · 成文后必经。DIAGNOSE 模式借用本门的判据给已有稿打分。

---

## §1 · Iron Rule & Authority

```
出货前必过本门。门不过 = 不交付。
去 AI 味是底线，不是建议——命中即重写，不软化、不打补丁。
```

## §2 · 五项质检

| # | 检查 | 判据 | 不过怎么办 |
|---|------|------|-----------|
| 1 | 共振 | 回应的是字面还是深层意图？ | 漏深层→补齐并点明；漏字面（格式/长度/形态）→补齐；双漏→重做 |
| 2 | 金句 | 有没有 ≥1 句可截图、可单独转发？ | 没有→回 E03 埋一句 |
| 3 | 价值供给 | 说得清这篇给读者哪种价值（情绪/认知/确定/陪伴）？ | 说不清→别发，回炉 |
| 4 | 降维 | 有没有读者接不住的黑话/抽象？ | 有→就地翻译或删 |
| 5 | 去 AI 味 | 过下方自检清单 | 命中→重写 |

## §3 · 去 AI 味自检（唯一真源在反模式库）

逐条过 `shared/anti-patterns.md` 的「去 AI 味红线清单」（结构胶水 / 万能空句 / 强行工整 / 匀速平温 / 语域出戏 / 没有人，共 6 条），命中即重写、不软化。

> 本节不重列清单，避免双处漂移——红线定义以反模式库为准（单一真源）。

## §4 · Anti-Patterns Bound

| AP | 风险 | 防御 |
|----|------|------|
| AP-W6 (P0) | 模板腔/AI 味出货 | §3 清单硬扫 |
| AP-W9 (P0) | 漏深层意图交半成品 | §2 共振检查 |

## §5 · Verdict

```yaml
e04_verdict:
  pass: bool
  failed_items: [...]      # 不过的项
  fix_instruction: 回炉指令（指回 E03 或具体改法）
```

---

**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：CREATE · 第 4 跳 · engines/e04-resonance-and-deai-gate　|　回主控校准 → SKILL.md
> 契约回执：已过五项质检门 → 下一步交付（或诊断打分）

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 过门了，去交付 | → `engines/e05-deliver-or-diagnose.md` |
| 要查完整反模式定义 | → `shared/anti-patterns.md` |
| 要按评分表打分 | → `checklists/delivery-final-check.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
