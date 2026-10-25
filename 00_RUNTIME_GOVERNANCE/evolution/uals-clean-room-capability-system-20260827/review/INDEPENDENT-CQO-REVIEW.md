# Independent CQO Review

**结论：`reject`。** 冻结输入、官方 runner、结构中立性、教育域排除、零 Skill/Agent/route 克隆和独立污染检查均通过；但安全 fail-closed 与“38 项能力已可运行”的质量门不通过，因此当前候选不得提升到 `services/`。

| 门禁 | 结论 | 核心证据 |
|---|---|---|
| 冻结规格与 denylist | `promotion_review_pass` | 两个 SHA-256 精确匹配 |
| 实现树绑定 | `promotion_review_pass` | 25 个 payload 文件，tree `14e7294c...6dccb`，独立重算一致 |
| 官方复验 | `promotion_review_pass` | 隔离副本 runner exit 0，34/34 tests PASS，38 IDs / 76 vectors |
| 污染与相似度 | `promotion_review_pass` | 源 denylist 38/38 命中 fresh extraction；候选 exact match=0，shared protected 8-gram=0，最大 token cosine=0.345，最大 identifier Jaccard=0.151 |
| 教育域/Agent/Skill/route/provider clone | `promotion_review_pass` | 候选命中为 0；无 `SKILL.md`、Agent TOML、installer、vendor endpoint、credential 或 binary asset |
| LLM 评估与 timing 诚实性 | `promotion_review_pass` | `model_results=[]`、`not_run`；timing 只声明本机 deterministic observation |
| 38 项功能覆盖 | `reject` | 注册表精确，但 26 项走通用 receipt、2 项仅 specified、3 项 manual_check；不是 38 项操作契约的完整验证 |
| 安全 fail-closed | `reject` | 同 request 并发触发 8 次 adapter；超时后调用继续；无 rate limit/circuit breaker；未分类内容出站；telemetry 与 platform permission 信任边界失败 |
| promotion manifest | `reject` | 未声明 exact `services/` target，也未绑定实现树、规格、denylist、源归档和独立 review receipt |

主要阻塞：

- 并发幂等不是原子的，存在重复付费调用或重复副作用风险。
- timeout 只停止等待，不能停止底层 adapter；失败返回后仍可能继续计费或出站。
- rate limit、circuit breaker、受控 retry 不存在；通用 provider 异常会逃逸闭合响应。
- 缺失分类默认 `internal`，telemetry 绕过身份/租户授权，客户端可自报 platform permission。
- adapter 可提交负 usage，使预算计数变成负数；预算、cache、audit、idempotency 均没有并发原子性证明。

Promotion 决策：

- 当前不得提升到任何 `services/` 目标。
- 当前 `services/` 下未发现与本候选标签匹配的既有目录，但“目标不存在”不等于已绑定 promotion 权限；候选必须先声明一个 exact absent target，并绑定 precondition 与全部 review hashes。
- “零 Skill target”架构判断成立：这是项目级共享 service core，不是可独立路由的 Skill。因此 Portable Skill promotion、installed index、Skill source-review ledger、Skill tier 与 active-route 更新均为 `not_applicable`。独立污染检查仍然适用，本轮已完成。

修复后复审最小条件：所有 Blocker 有代码和回归测试；能力声明收窄或补齐 capability-specific tests；candidate manifest 绑定 exact target 和全部哈希；重新运行隔离 runner、负向安全探针、污染检查与 manifest parity。

本轮只写 `review/` 五份结论文件和一份可重跑安全探针；探针 SHA-256 为 `e234fe44...ad283`，本轮输出 SHA-256 为 `8507cb20...725ed`。未修改 implementation、candidate、evidence、Portable、Live、Current 或 `services/`。
