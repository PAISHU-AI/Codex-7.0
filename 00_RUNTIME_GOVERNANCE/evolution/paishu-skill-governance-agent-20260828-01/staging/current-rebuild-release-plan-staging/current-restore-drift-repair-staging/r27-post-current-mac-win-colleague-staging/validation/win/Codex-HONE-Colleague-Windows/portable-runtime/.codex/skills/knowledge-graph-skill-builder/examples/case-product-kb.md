# 范例 · SaaS 产品知识库 → KG-as-Skill

> 一个真实形态的小库(~10 节点),完整展示节点 / 边 / 索引,并走两次检索:一次 RAG(0 跳)、一次 SAG(多跳),看清 SAG ⊇ RAG 怎么落地。

---

## 1. graph/nodes.jsonl(节选)

```json
{"id":"plan-free","title":"Free 套餐","type":"entity","aliases":["免费版","Free plan"],"keywords":["价格","免费","席位"],"file":"entries/plan-free.md","source_ref":"pricing-2026Q2 §1","last_verified":"2026-06-01"}
{"id":"plan-pro","title":"Pro 套餐","type":"entity","aliases":["专业版","Pro plan","高级版"],"keywords":["价格","席位","并发","SLA"],"file":"entries/plan-pro.md","source_ref":"pricing-2026Q2 §3","last_verified":"2026-06-01"}
{"id":"feature-sso","title":"SSO 单点登录","type":"feature","aliases":["单点登录","SSO","SAML"],"keywords":["登录","安全","企业认证"],"file":"entries/feature-sso.md","source_ref":"security-doc §2"}
{"id":"feature-api","title":"开放 API","type":"feature","aliases":["API","开放接口"],"keywords":["接口","集成","自动化"],"file":"entries/feature-api.md","source_ref":"api-doc"}
{"id":"limit-rate","title":"API 速率限制","type":"rule","aliases":["限流","rate limit","速率限制"],"keywords":["限流","429","并发","配额"],"file":"entries/limit-rate.md","source_ref":"api-doc §5","last_verified":"2026-05-20"}
{"id":"integ-slack","title":"Slack 集成","type":"case","aliases":["Slack","通知集成"],"keywords":["通知","集成","webhook"],"file":"entries/integ-slack.md","source_ref":"integrations §4"}
```

## 2. graph/edges.jsonl(节选)

```json
{"src":"plan-pro","dst":"feature-sso","type":"part-of","weight":1.0,"note":"Pro 起含 SSO"}
{"src":"plan-pro","dst":"feature-api","type":"part-of","weight":1.0}
{"src":"plan-free","dst":"feature-api","type":"contradicts","weight":0.9,"note":"Free 不含 API"}
{"src":"feature-api","dst":"limit-rate","type":"depends-on","weight":1.0,"note":"用 API 即受限流约束"}
{"src":"integ-slack","dst":"feature-api","type":"depends-on","weight":0.8,"note":"Slack 集成走 API"}
{"src":"plan-pro","dst":"plan-free","type":"refines","weight":0.7,"note":"Pro 是 Free 的升级"}
```

## 3. graph/index.md(节选)

```
实体索引: plan-pro → entries/plan-pro.md ...
别名表:   专业版/Pro plan/高级版 → plan-pro ; 单点登录/SSO/SAML → feature-sso
倒排:     价格 → plan-free, plan-pro ; 限流/429 → limit-rate ; 集成 → integ-slack, feature-api
```

---

## 4. 检索走查 A — RAG 路径(0 跳)

> 用户问:「**Pro 套餐多少钱?**」

```
S1 实体=Pro套餐, 关键词=[价格], 类型=定义/单点事实
S2 入口定位:别名表「专业版/Pro plan」→ plan-pro ✓
S3 load entries/plan-pro.md
S4 单点事实 → 直接答,不遍历
   → 「Pro 套餐 ¥X/席位/月,含 SSO 与开放 API…(source: pricing-2026Q2 §3, verified 2026-06-01)」
```

一次入口命中即答 = 标准 RAG。**0 跳就是 RAG。**

---

## 5. 检索走查 B — SAG 路径(多跳)

> 用户问:「**我用 Slack 集成,会不会撞到什么限制?**」
> 注意:`limit-rate` 条目里根本不提「Slack」——纯向量 RAG 召不到它。但图能走到。

```
S1 实体=Slack集成, 类型=因果/依赖(撞到什么)
S2 入口定位:别名表「Slack」→ integ-slack ✓
S3 load entries/integ-slack.md
S4 非单点事实 → 需遍历
S5 选边:依赖型 → depends-on
S6 BFS depth≤2:
   hop1: integ-slack --depends-on--> feature-api      load feature-api.md
   hop2: feature-api --depends-on--> limit-rate        load limit-rate.md  ← 命中关键约束
S7 命中 3 节点 < K(8),不截断
S8 聚合作答:
   「Slack 集成底层走开放 API,因此受 API 速率限制约束:
    超过 {配额} 会返回 429。高频通知场景建议…
    (source: integrations §4 → api-doc §5, verified 2026-05-20)」
```

**两跳 depends-on 把『措辞无关但关系强相关』的 limit-rate 牵了出来——这就是 SAG 相对 RAG 的增量。** 同一张图,A 用 0 跳、B 用 2 跳,一套结构两条路径。

---

## 6. 这个库该不该上图谱?

10 节点、关系密集(套餐↔功能↔限制层层依赖)→ 适合 SAG。
若只是 8 条互不相关的 FAQ → 走 AP-10,扁平 entries + index 即可,别硬建边。

---

## 📍 下一步

> 🧭 你在这:端到端范例 · examples/case-product-kb.md
> ↩ 重锚纪律:连续跳 ≥3 个文件、或记不清当前在执行哪个模式/主索引 → 回主路由 SKILL.md 重新点火再继续。

| 当前处境 | 下一步 |
|----------|--------|
| 照着起手 | → `templates/kb-skill-skeleton.md` |
| 回看遍历协议细节 | → `references/traversal-protocol.md` |
| 打包成品 | → `scripts/package_skill.py` |

---

**<UserName>** | **Copyright © 2026 by <UserName>. All rights reserved.**
