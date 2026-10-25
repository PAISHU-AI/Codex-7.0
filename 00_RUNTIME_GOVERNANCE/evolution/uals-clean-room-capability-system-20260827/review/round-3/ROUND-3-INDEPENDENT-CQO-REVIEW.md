# Independent CQO Final Re-review — Round 3

**结论：`reject`。** Round 2 的 system input、telemetry、closed response 与大部分 retry 修复均有效，但完整 model egress 分类和 retry total deadline 仍有可复现 Blocker。

| 门禁 | 结果 | 证据 |
|---|---|---|
| Payload/candidate/repair 绑定 | `promotion_review_pass` | 28 files，tree `0b1a7aa0…79a8`；candidate `17aa8b00…fec5`；repair `4d9f6e1b…3d6f` |
| 官方隔离复验 | `promotion_review_pass` | 49/49 full、10/10 Round 1 focused、5/5 Round 2 focused、76 vectors |
| Round 3 独立探针 | `reject` | 7 pass、2 fail、1 manual_check；输出哈希连续两次一致 |
| Contamination/scope | `promotion_review_pass` | exact=0、protected 8-gram=0、max cosine=0.497、max identifier Jaccard=0.154；clone/教育域均 0 |
| Exact target | `reject` | `services/paishu-neutral-capability-runtime` 仍不存在，但安全门未通过 |

已通过：

- `system_input` 缺分类即阻断，完整分类后才进入 model。
- Telemetry `event_type`、`purpose`、attributes 必须精确分类，并走 timeout、late-result quarantine 与 circuit breaker。
- Response state、request ID、`next_safe_action` 和响应字节数已闭合。
- Retry 仅接受 `RetryableAdapterError`，最多三次；authorization、PII、budget、rate、circuit-open、timeout 和普通 provider error 不重试。
- Retry 保持同一 request ID、并发 idempotency、一笔逻辑 budget accounting 与一个 audit event。

仍阻塞：

- Model adapter 请求仍带原始 `subject_id`、`model_class` 和 `locale`；这些字段没有进入 egress classification/pseudonymization。当前代码与“每个 outbound field 都分类”的声明不一致。
- Retry backoff 若耗尽 total deadline，循环仍会创建并启动下一次 provider attempt；探针观察到第二次 attempt 在 deadline 之后开始。
- 默认 backoff hook 是 no-op，只生成 10/20 ms 数值但不实际延迟。需内建 deadline-aware backoff，或把合规 hook 设为启动失败关闭的必需依赖。

Cooperative cancellation 边界披露真实且明确：Python 不能强制停止任意 provider code；runtime 只保证 cooperative token、late-result quarantine 与零 late settlement。生产 adapter 的 provider-side cancellation/idempotency 仍是 `manual_check`，没有被包装成已验证能力。

本轮不签发 A1 promotion prerequisites，不创建或应用 promotion plan，不写 `services/`。零 Skill 判断继续成立，Portable Skill promotion/index/source-review/tier/route 更新仍为 `not_applicable`。

所有 Round 3 新文件仅写入 `review/round-3/`。
