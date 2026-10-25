# Domain Map

Read only the matching domain row. Domain language must be grounded in user material,
project sources, or verified references when exactness matters.

| Domain | Human phrases to operationalize | Model-ready focus | Do not infer |
|---|---|---|---|
| Software | "做一下", "优化", "修好", "兼容" | behavior, files, interfaces, tests, errors, environments | APIs, versions, repository state |
| AI and agents | "更聪明", "少幻觉", "自动完成" | loop, tools, state, context, evals, failure policy, human gate | model IDs, tool access, credentials |
| Data/analytics | "看下数据", "做个看板" | metric definition, grain, dimensions, period, source, quality | missing values, causality, business truth |
| Security/DevOps | "安全一点", "上线" | trust boundary, permissions, secrets, environment, rollback | authorization, production approval |
| Product | "做个功能", "用户会喜欢" | user/job, trigger, flow, scope, edge cases, acceptance | demand evidence, priority, roadmap commitment |
| UX/UI/design | "高级", "简洁", "有质感" | hierarchy, density, palette, typography, states, responsive behavior | brand assets, exact tokens, accessibility compliance |
| Brand/content | "写得吸引人", "更有网感" | audience, offer, voice, proof, channel, CTA, prohibited claims | testimonials, results, authorization |
| Office/documents | "整理一下", "做成汇报" | audience, document type, sections, tables, length, decision ask | company data, sign-off, official status |
| Legal/compliance | "看看合同", "合规吗" | jurisdiction, parties, clause, obligation, risk, exception, authority | legal conclusion, missing clause, enforceability |
| Finance/procurement | "算下成本", "做预算" | currency, period, tax basis, scenario, approval, source | rates, prices, authority, accounting treatment |
| Strategy/planning | "做个方案", "规划一下" | objective, baseline, options, assumptions, milestones, metrics | market facts, resources, executive commitment |
| Operations/sales/service | "提效", "提高转化" | workflow, owner, SLA, funnel stage, handoff, measurement | current performance, customer consent, targets |
| HR/organization | "优化绩效", "调整团队" | role, process, policy, decision rights, fairness, evidence | personal judgments, employment action authority |
| Research/education | "讲明白", "研究一下" | question, audience level, method, sources, learning evidence | citations, consensus, learner ability |
| Industrial/scientific | specialist shorthand | units, tolerances, standards, conditions, procedure, evidence | safety limits, standards edition, experimental result |

## Cross-domain terms

Translate overloaded terms through context:

- `模型`: AI model, data model, business model, mathematical model, or physical prototype.
- `部署`: software release, organizational rollout, resource assignment, or campaign launch.
- `架构`: software structure, information architecture, organizational design, or brand system.
- `转化`: data conversion, customer conversion, legal transformation, or format conversion.
- `验证`: test execution, evidence review, user validation, legal verification, or identity check.

If context does not select one meaning, use `G2 Branch` instead of guessing.

