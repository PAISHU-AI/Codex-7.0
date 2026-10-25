# E05 · 交付 / 诊断 — Deliver or Diagnose Engine

> **Role**：流水线出口。CREATE 路径交付成文 + 一行说明；DIAGNOSE 路径接已有稿，按 WQS 打分、定位失分、给修法。一个引擎两条出口。
>
> **Read order**：按需 · CREATE 末跳 / DIAGNOSE 首跳。

---

## §1 · Engine Position

```
[E04 过门稿] → E05 交付        （CREATE 出口）
[用户已有稿] → E05 诊断打分     （DIAGNOSE 入口，借 E04 判据 + WQS）
```

## §2 · 交付路径（CREATE / REWRITE / MIMIC）

输出三件：

| 件 | 内容 |
|----|------|
| 正文 | 成篇文章（默认公众号长文；指定平台按该平台形态） |
| 一行说明 | 本篇主(+副)语域、钩子类型、给读者的价值，各一句 |
| 多版本（按需） | 用户要选向时，给 2 个不同语域的开头/版本对比 |

## §3 · 诊断路径（DIAGNOSE）

0. **先加载判据**：`checklists/delivery-final-check.md`（WQS 六维表）+ `shared/anti-patterns.md`（去 AI 味红线）。DIAGNOSE 是首跳，这两份不在常驻层，打分前必须先读。
1. 读已有稿，按 WQS 六维打分。
2. 逐维定位失分点，指到具体句子/段落。
3. 给可执行修法（不是"建议优化"，是"这句这样改"）。
4. 判主问题：是语域没立、还是钩子弱、还是 AI 味重、还是没价值供给。

## §4 · Critical Rules

1. **[ONE-LINE NOTE]** CREATE 交付必附一行语域/钩子/价值说明，方便用户判方向。
2. **[ACTIONABLE FIX]** DIAGNOSE 的修法必须可执行，定位到具体句段，禁止"建议加强"这类空话。
3. **[STANCE GUARD]** MIMIC 仿写只交手艺，不交作者争议立场（继承主控 STYLE NOT STANCE，红线 AP-W10）。

## §5 · Output

```yaml
deliver:
  article: 成文
  note: {voice, hook, payload}
diagnose:
  wqs: {六维分}
  weak_points: [{位置, 问题, 修法}]
  root_cause: 主问题
```

---

**Author**: <UserName> | **License**: Copyright © 2026 by <UserName>. All rights reserved.

---

## 📍 Next-Read Recommendations · 下一步

> 🧭 你在这：CREATE 末跳 / DIAGNOSE 首跳 · engines/e05-deliver-or-diagnose　|　回主控校准 → SKILL.md
> 契约回执：已交付成文 / 已出诊断报告 → 收尾或按修法回炉

| 当前处境 Your Context | 下一步 Next |
|----------------------|-------------|
| 要按 WQS 评分表打分 | → `checklists/delivery-final-check.md` |
| 诊断出 AI 味重，要查红线 | → `shared/anti-patterns.md` |
| 要重写某段，回成文 | → `engines/e03-draft-six-gear.md` |
| 走了 ≥3 跳 / 偏离主线 / 拿不准 | → `SKILL.md`（回主控重新校准） |
