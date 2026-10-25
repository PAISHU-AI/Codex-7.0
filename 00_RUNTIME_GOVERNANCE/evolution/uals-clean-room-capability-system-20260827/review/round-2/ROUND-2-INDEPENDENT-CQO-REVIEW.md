# Independent CQO Re-review — Round 2

**结论：`reject`。** 修复显著有效，但仍有四个安全 Blocker 和一个 retry 合同缺口；不得把当前候选提升到 `services/paishu-neutral-capability-runtime`。

| 门禁 | 结果 | 证据 |
|---|---|---|
| Payload/candidate 绑定 | `promotion_review_pass` | 27 files，tree `5e8c6b2e…a412`；candidate `abc58815…a5a` |
| 官方全量与 focused 复验 | `promotion_review_pass` | fresh temp runner exit 0；44/44 full、10/10 focused |
| Round 1 findings | `reject` | 10 项通过，2 项仍未完全修复 |
| Round 2 独立 probes | `reject` | 12 pass、4 fail、1 manual_check |
| 38 coverage 诚实边界 | `promotion_review_pass` | 已收窄为 registry/owner/shared-core，不再声称 38 个领域流程已执行 |
| 污染与教育域排除 | `promotion_review_pass` | exact=0、protected 8-gram=0、max cosine=0.479、max identifier Jaccard=0.154；clone/教育域均 0 |
| Exact target | `reject` | `services/paishu-neutral-capability-runtime` 当前不存在且 manifest 已声明，但安全门未通过 |

仍需修复：

- `system_input` 没有进入 egress classification，未分类值可直接到 model adapter。
- telemetry 只分类 `attributes`；`purpose` / `event_type` 可携带未分类内容进入 sink。
- telemetry sink 未走统一 timeout、quarantine 与 circuit breaker；配置 2 ms timeout 时，50 ms sink 仍阻塞并返回 complete。
- `validate_response` 接受非法 state 和数字型 `next_safe_action`，闭合响应契约未闭合。
- bounded exponential retry 未实现。当前单次失败即关闭是安全默认，但不满足冻结 retry 合同；需实现或正式修订规格。

已独立确认通过：并发 exactly-once、timeout 后无 late budget/audit/cache/response settlement、rate limit、circuit open/half-open/recovery、question classification、trusted telemetry入口、host-only authority、principal/provider error closure、有限非负 usage、budget/cache/audit/idempotency locks、request/model-output bounds，以及 38-claim narrowing。

Promotion 决策：不创建 promotion plan，不写 `services/`。目标不存在、candidate 绑定正确和污染通过都不能覆盖安全 Blocker。

零 Skill 判断保持成立：Portable Skill promotion、installed index、Skill source-review、tier 和 active route 更新继续为 `not_applicable`。

本轮所有新文件仅位于 `review/round-2/`；未修改 Round 1、implementation、candidate、evidence、Portable、Live、Current 或 `services/`。
