---
name: paihang-content-calibration-loop
description: Build a manual, evidence-bound prediction and retrospective loop for a content series. Use only when the user wants to score a draft before publishing, record a measurable content hypothesis, compare an outcome after a stated observation window, or recalibrate a scoring rubric from their own results.
---

# <UserName> 内容校准预测循环

Copyright © 2026 <UserName>. All rights reserved.

This is an explicit-only decision skill. It does not promise virality, scrape platforms, access accounts, install dependencies, publish content, or create tracking hooks. It makes a content decision falsifiable: a pre-publish judgment, an observation window, and a later comparison against the same conditions.

## Use Boundary

Use only after the content owner has frozen the target audience, channel, format, and permitted facts. If the request is only to write, polish, publish, or browse content, use the appropriate existing capability instead.

The user must supply at least one of:

- a draft or a content brief;
- historical results from the same channel and content type; or
- a manual performance record after publication.

Never request account credentials, cookies, private analytics export, or competitor data. A user may paste aggregated, non-sensitive metrics voluntarily.

## Workflow

1. Define the comparison class: channel, format, audience, objective, publication cadence, and observation window. Do not compare unlike content classes.
2. Set a small rubric of 3–5 observable dimensions. Suggested dimensions are relevance, opening clarity, proof specificity, emotional/novel tension, and action fit. A dimension without a plain-language definition is invalid.
3. Score the draft as a hypothesis, not a fact. Record the score, the strongest reason for it, the principal uncertainty, and the single change most likely to improve it.
4. State one measurable prediction in a bounded form: expected performance band, relative rank among comparable posts, or a directional outcome. Include the null/failure condition.
5. After the agreed window, compare the observed result with the prediction. Record context that can distort the comparison: timing, paid distribution, format change, major event, or missing data.
6. Recalibrate only after a meaningful set of comparable observations. Change one rubric definition or threshold at a time; preserve the prior version and explain the evidence for the change.

## Required Checks

- Do not convert a subjective score into a claim of future reach or revenue.
- Do not use other creators' unpublished data or platform-specific rules without permission and current verification.
- Do not treat views, likes, saves, clicks, or conversion as interchangeable metrics.
- Do not change the rubric and judge its improvement on the same small sample.
- If the data is too sparse, return `calibration_status: insufficient-data` and propose the smallest next observation set.

## Output

Use this compact record:

```text
内容校准记录
- 比较类：
- 观察窗口：
- 已知事实与限制：

发布前假设
- 评分维度：
- 总体判断：
- 预测：
- 预测可能失败的原因：
- 单一可测试改动：

发布后复盘（如已有数据）
- 实际结果：
- 是否命中预测：
- 干扰因素：
- 下一轮只调整：
- calibration_status: ready | insufficient-data
```

Read `references/calibration-ledger-template.md` when the user needs a reusable series ledger or wants to revise a rubric.

<!-- <UserName>_META updated_at=2026-08-08T00:00+08:00 last_verified_at=2026-08-08T00:00+08:00 authority_scope=canonical-portable source_hash=unknown freshness_status=current supersedes=none -->
