# PAISHU Portable / Live Memory 高风险只读审计报告

- 运行 ID：`memory-drift-high-risk-audit-20260825-233755`
- 路由：`CLEANER_SCOPE_V1 / AUDIT_HIGH_RISK`
- 状态：`blocked_drift`
- 边界：`outside_p0_p4=true`
- 变更权限：`mutation_authority=false`
- Memory 正文读取：`false`
- Portable / Live / Current / Queue 写入：`0`

## 结论

原先的“50 项差异”绑定已经漂移，审计按强制停止规则终止，未进入修复。

当前仅靠无正文读取的目录与 lstat 元数据，已经证明：Portable 有 `324` 个文件，Live 有 `261` 个文件；Portable-only 为 `63`，Live-only 为 `0`。此外，共同路径中至少有 `7` 个文件大小不同。因此按 `diff -qr` 的真实语义，当前差异下限为 `70`，不可能仍是精确 `50`。

`scripts/audit_portable_runtime.py` 将 `run_diff(... )` 结果截断为前 `50` 条；这里的 `50` 是展示上限，不是总差异计数。该脚本当前 SHA-256 为 `bd91ca63490be804f86163a9eaee25086e7a5ad850f915739b648d06f2d1fc4b`。

## 当前分类（停止点）

| 分类 | 数量 | 判断 |
|---|---:|---|
| Portable-only | 63 | 全部位于 `rollout_summaries/`；Canonical Portable 不得自动降权 |
| Live-only | 0 | 未发现 |
| 同路径字节差异 | 至少 7 | 由 size 不同直接证明；未读取正文，精确内容差异未判定 |
| 生成态/cache/临时或应排除项 | 0 | 除两侧各自的 `.git/` 外，未发现进入本次差异集合的排除项 |
| 权威不明确/manual_check | 7 | 包括 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 和四份 rollout summary |

## 与最近一次 exact69 回执的对账

最近的受审事务回执当前 SHA-256 为 `fe782a662b1badf4b7b1d338349ac36b5dd2a3a1881b0047f76c255b5baf8bbd`，曾记录 Portable/Live 都为 `324`、`difference_count=0`。

当前 `63` 个 Portable-only 中：

- `61` 个恰好等于 exact69 计划的全部 no-overwrite create 集合；该集合 digest 为 `e92b08d4dacd8ac28dff7d57f52a9939c3a663aa37a937ba5a2c5df2182b4e39`，现在 Live 中 `0/61` 存在。
- 另有两项 Portable-only：
  - `rollout_summaries/2026-07-24T18-46-04-DqoP-global_runtime_drift_audit_and_repair_20260725.md`
  - `rollout_summaries/2026-07-26T01-01-17-fpWz-ecommerce_wechat_article_12_delivery.md`
- exact69 的 `8` 个 replacement 目标目前都仍存在，但其中至少部分已发生后续状态变化。

这证明 exact69 结算之后发生了新的 Live 侧状态变化。该变化可标记为 `host_side_effect_observed`，但仅凭元数据不能推断执行者、原因、授权或正确处置。

## 硬保护与独有内容风险

- `MEMORY.md` 与 `memory_summary.md` 是 canonical aggregate hard blocks，不能进入 Cleaner 删除或覆盖路径。
- `raw_memories.md` 和 rollout summaries 具有独有内容风险；未获得内容级、引用、supersession 与 replacement 证据前必须保留。
- Live mtime 较新不能反向覆盖 Canonical Portable，也不能单独证明 freshness authority。
- 本报告不把任何条目放入 P0-P4；P0-P4 是普通清理优先级，不是此类治理资产的授权。

## 是否可确定性修复

**否。** 当前无法形成安全的确定性同步方案，原因有三：

1. 预期差异数已经从“显示上限 50”漂移为至少 70。
2. `63` 个 Portable-only 很可能与 Live 主机侧生命周期有关，但尚无受审 host-side-effect 机制证明。
3. `7` 个同路径 size 差异包含 canonical aggregate 和独有 Memory，必须由 Memory 权威 Owner 做内容感知、脱敏的合并/保留判断。

## 下一安全边界

停在独立 Memory resolution authorization 边界。下一步应由 Memory 权威 Owner 发起 fresh content-aware governed audit，绑定当前 `324/261`、Portable-only `63`、path-set digest `2fc4b7a595e0b983db6077b7c21896c5eeefae7b3221bf85e312b8240ef8dfc9`，并明确区分：

- Live 主机自动生成/裁剪行为；
- canonical aggregate 更新；
- rollout summary 的留存与镜像策略；
- 允许保留、合并或镜像的精确目标。

本轮不执行同步、覆盖、删除、移动、union、Current 重建或 Queue retry。

## 阶段权重进度

- 合同与边界复验：`20/20`
- Inventory/exclusion 语义复验：`30/30`
- 当前路径与 lstat 元数据枚举：`25/25`
- 精确 50 项分类：`0/15`，因差异绑定漂移强制停止
- 修复提案冻结：`0/10`，无确定性 authority
- 本次只读审计总进度：`75%（blocked_drift）`

写入仅限本审计目录中的三份报告证据；Memory、Portable、Live、Current、Queue 写入为 `0`，无需回滚。
