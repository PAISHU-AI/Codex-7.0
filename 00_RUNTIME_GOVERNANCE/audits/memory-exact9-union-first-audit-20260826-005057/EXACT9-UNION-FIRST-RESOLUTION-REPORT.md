# PAISHU Memory Exact9 Union-First Authority / Freshness 审计报告

- 运行 ID：`memory-exact9-union-first-audit-20260826-005057`
- 路由：`CLEANER_SCOPE_V1 / AUDIT_HIGH_RISK / HIGH_RISK_SEPARATE`
- 状态：`complete_read_only`
- `outside_p0_p4=true`
- `mutation_authority=false`
- Memory 正文、raw transcript、secret、token 与账号信息输出：`0`
- Portable / Live / Current / Queue / Memory 写入：`0`

## 基线复验

开始时以下绑定全部稳定：

- Exact61 apply receipt SHA-256：`17662d0776c9725c03aec133442f255113f75ea7113d3a74bb6d6ebf64875949`
- Exact61 postgate receipt SHA-256：`f9d847e3802beced47b31874baffed767f9e5a101b24e28ed3777839bf06f39c`
- Portable / Live：`324 / 322`
- Portable-only / Live-only：`2 / 0`
- Same-path conflicts：`7`
- Difference count：`9`
- Portable-only set digest：`1567380bcd70a943b8d5812b3af226a2d92ca03ddb489931cc0ea61ab1b87aed`
- Conflict set digest：`0e2cc1f53e37ca453efe03d23bb32a6ffa895135fae69d58597fb6608e4b7843`

## Exact9 分类

| 分类 | 数量 | 结论 |
|---|---:|---|
| `SAFE_CREATE_LIVE_FROM_PORTABLE` | 2 | Portable 有受审逐文件 SHA，Live absent，可以 no-overwrite create |
| `PORTABLE_FIRST_MERGE_REQUIRED` | 7 | Live 在 parity 后重新出现不同大小的 aggregate/raw/session 变体，必须先合并到 Portable candidate |
| `SAFE_REPLACE_LIVE_FROM_PORTABLE` | 0 | 没有任何现有冲突可直接替换 |
| `NO_ACTION` | 0 | Exact9 均需要处置 |
| `MANUAL_CHECK` | 0 | 分类方向已唯一确定；A1 仍需独立内容感知 Owner 冻结当前 Live prehash 和 candidate posthash |

## Exact2：可立即进入独立 A2a 授权边界

两个 Portable-only 文件均满足：

- Canonical Portable 是权威源；
- post-A4 inventory 提供当前可连续验证的逐文件 SHA；
- 当前 size/mode 匹配，Portable ctime 早于该 SHA 证据；
- 历史 merge inventory 将其登记为 redacted rollout summary；
- exact69 diff0 证明它们曾是合法 Live mirror；
- Live 当前 absent，无 Live bytes 会被覆盖。

冻结 A2a：

- Target count：`2`
- Target digest：`c0a5bc5847b6bbbfc8ca79e7e9192d07650e8c832d1e33df79dc7524680483e8`
- Apply digest：`35403fb268ed79ffbe22da0b23d579d61ccdd543798adff3feea663b9d1f5194`
- Closure digest：`d1fa960feb9343f63f0bbb12883d445df608082ca3b58fde0aaf8c912272bf8c`
- Plan digest：`d0805b9351d74622ddb29edf2dae1ee898dbf7a1ad3b83ee669bc9589a9d3a24`

该阶段只是 `mutation_authority=false` 提案；本审计没有生成或消费 A2 授权。

## Exact7：必须先 A1 Portable-first merge

七个冲突由以下三类组成：

1. Canonical aggregate：`MEMORY.md`、`memory_summary.md`；
2. Raw/private history：`raw_memories.md`；
3. 同 session 的 compact Portable summary 与重新出现的 Live session variant：四份 rollout summary。

历史 preservation proposal、A3/A4 receipts 与 post-A4 inventory 证明这些 Live 变体曾需要 union addendum、private sibling 或 compact-summary preservation。当前 Live 又在 exact69 parity 后重新产生不同大小版本，因此至少包含可能的独有记录。根据 authority-first 与 union-first：

- Live 不得直接覆盖 Portable；
- Portable 也不得直接覆盖尚未 union 的 Live unique information；
- mtime 只能说明 intake freshness，不能决定输赢；
- 必须先形成每个 exact path 的无损 Portable candidate，再独立 A1 提升。

冻结 A1 requirement：

- Target count：`7`
- Target digest：`b593b5d6796173fd9b71fac0ac0de72e8d38ea4a8572431bcb36ce1a6df0572d`
- Apply digest：`41d9eb1e8cfec4310b006462444c2ee9c071e7c19d03d712a319e6b4b3b187eb`
- Closure digest：`764609910138d2099dbfda18359f58e6b30c9b52594fbf520ad01936b370c453`
- Plan digest：`0bf38c13cb76111891e5be053f87227f0ccf3d3bbd115c1a626f27eb197aa8bd`

A1 目前不能授权，因为当前 exact7 Live source SHA 与 candidate posthash 必须由独立内容感知 Memory Owner 在不泄露正文的条件下冻结。

## 后续 A2b：仅在 A1 提升后

Exact7 A2b 只能把已提升的 Portable merge result 镜像回 Live，并且必须绑定 apply 前的 Live current prehash。

- Target count：`7`
- Target digest：`a35fbf06f2f8b772c61aa7515aac48a1e680ecb7ef80d2cb023bbc20eea53856`
- Apply digest：`b53770a1e695b4cb7ee340a95d1c4be29b2a2d6d406f125966519be294be9b57`
- Closure digest：`961645a2a4cf677e9d1a71d36271a245b989918601674b5926f562ad8ba01cd1`
- Plan digest：`c7f3674774fe48775aa26bf62147aefa8aee19691760bef6eaa77248cabec0e3`

Overall staged plan digest：`23db2e2c1ad67e1bbd1e7919c8661dd5392a6c89b0a1e62a74dec632ca0dcecc`。

## 当前授权边界

- 可以立即单独申请：**A2a exact2 no-overwrite creates**。
- 必须先完成 Portable candidate：**A1 exact7 union-first merge**。
- 暂不可申请：**A2b exact7 Live mirror**。
- 完整 Memory parity / release：**尚未就绪**。

A2a 即使成功，也只能把 `324/322` 变为 `324/324`，仍保留 exact7 byte conflicts；不得据此声明 `difference_count=0`。

## 强制 postgates

最终 A1→A2b 闭环后必须重新证明：

- Portable / Live `324/324`；
- Portable-only `0`；
- Live-only `0`；
- same-path conflict `0`；
- difference count `0`；
- symlink `0`；
- receipt-style tree digests 一致；
- runtime audit 中 Memory diffs 为 `0`；
- restore dry-run readiness 重新验证。

## 阶段权重进度

- 基线与 receipt 复验：`15/15`
- 外部 authority / preservation evidence 对账：`25/25`
- Exact9 union-first 分类：`25/25`
- A2a / A1 / A2b 分阶段提案与 digests：`25/25`
- 零运行时写入与最终基线复验：`10/10`
- 本次只读审计完成度：`100%`

下游修复尚未执行；本阶段无需回滚。
