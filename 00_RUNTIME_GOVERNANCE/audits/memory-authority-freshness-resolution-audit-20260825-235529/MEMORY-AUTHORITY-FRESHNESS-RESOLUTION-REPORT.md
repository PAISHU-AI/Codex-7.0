# PAISHU Memory Authority / Freshness Resolution 只读审计报告

- 运行 ID：`memory-authority-freshness-resolution-audit-20260825-235529`
- 路由：`CLEANER_SCOPE_V1 / AUDIT_HIGH_RISK / HIGH_RISK_SEPARATE`
- 状态：`manual_check`
- `outside_p0_p4=true`
- `mutation_authority=false`
- Memory 正文读取与输出：`false`
- Portable / Live / Current / Queue / Memory 写入：`0`

## 基线复验

上一轮三份证据 SHA-256、Portable `324`、Live `261`、Portable-only `63`、Live-only `0`、同路径 size 差异 `7` 及 path-set digest `2fc4b7a595e0b983db6077b7c21896c5eeefae7b3221bf85e312b8240ef8dfc9` 均未漂移。

本次依照 `paishu-freshness-supersession-standard.md` 执行 authority-first 与 union-first。Portable 仍是 Canonical authority；Live 的较新时间只构成 intake 信号，不能反向覆盖 Portable。Live 可能含独有信息时，不允许直接以 Portable 替换。

## 分类结果

| 分类 | 数量 | 处置判断 |
|---|---:|---|
| `SAFE_CREATE_FROM_PORTABLE` | 61 | exact69 计划逐文件 SHA 已冻结；当前 Portable size/mode 匹配，ctime 早于回执；Live 目标 absent，可形成 no-overwrite 候选 |
| `SAFE_REPLACE_WITH_PORTABLE` | 0 | 没有证据支持直接替换 |
| `UNION_FIRST_REQUIRED` | 7 | Live 在 diff0 回执后发生变更且 size 不同，含 unique-content 风险 |
| `EXCLUDE_FROM_INVENTORY` | 0 | 未发现应从当前真实 inventory 排除的差异 |
| `MANUAL_CHECK` | 141 | 2 个缺失项没有逐文件外部 SHA；另有 139 个同路径文件在回执后被 Live 重写但 size 不变，metadata-only Cleaner 无法证明字节相等 |
| `NO_ACTION` | 115 | exact69 回执证明当时 parity，且 Live ctime 未显示后续 inode 变化 |

分类覆盖当前 Portable 的全部 `324` 个有效文件，未把任何治理资产放入 P0-P4。

## Exact61 可恢复候选

61 个候选全部来自 exact69 原 `create` 集合：

- Source：Canonical Portable；
- Source SHA：沿用 exact69 逐文件外部绑定；
- 当前 source size/mode：全部匹配；
- 当前 source ctime：全部早于 exact69 receipt；
- Target：Live 当前全部 absent；
- 操作形态：仅 `no_overwrite_create`；
- 失败边界：未来若单独授权，只能移除该事务自己创建的文件，不得覆盖或删除其他 Memory。

冻结摘要：

- target count：`61`
- target digest：`927a5aa0fb5231262e897149dd7bdeba4283c258a1cae0c7ac140886a4aab534`
- apply digest：`245b8ae6a07c3217afd9061b0d0a1d787b3ad7b0e87acc31259aaf49dfd2b1b3`
- closure digest：`c0419c74c467056f2daaea6ac7bcd1df9bf8bf959e150ba099d46aacc6238077`
- plan digest：`33133230b6f1b1e38d55a98dfc3072499ac0268e3ee405d1dca50106beafc071`

该提案仅为 `mutation_authority=false` 的 exact61 partial create proposal，不是授权，也不能声明完整 Memory parity。

## 不能直接处理的两类状态

### 1. UNION_FIRST_REQUIRED × 7

包括 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 和四份 rollout summary。Portable source SHA 可由 exact69 计划绑定，但当前 Live prehash 未由 Cleaner 重新计算；Live 均在回执后改变，且 size 不同。必须先由 Memory 权威 Owner 进行内容感知、脱敏 union 审核，不能 direct replace。

### 2. MANUAL_CHECK × 141

- 两个 Portable-only rollout summary 曾属于 exact69 的受保护非目标集合，但没有当前逐文件外部 SHA，不能进入 exact create 计划。
- 139 个共同路径在回执后出现 Live ctime 变化但 size 不变。它们可能是字节不变的主机重写，也可能是同长度内容变化。高风险 Cleaner 合同禁止重新读取候选正文或自行生成内容哈希，因此不能把它们伪判为 parity 或 replace-safe。

## 是否可进入授权边界

- **独立 exact61 no-overwrite partial-create 边界：可以冻结，尚未授权。**
- **完整 Live Memory parity 授权边界：不可以。**

原因是 exact61 即使未来成功，也仍会留下两个 absent/manual 项、七个 union-first 项以及 139 个同长度重写待核；预计 Live count 只会从 `261` 变为 `322`，仍不能宣称与 Portable `324` 全量一致。

## 下一安全动作

1. 先由 Memory 权威 Owner 审核 Live 主机的自动裁剪/重写机制，避免 exact61 恢复后再次被自动移除。
2. 对 7 个 union-first 项执行受控、脱敏、内容感知比较，不直接覆盖任何一侧。
3. 由独立内容感知 validator 对 139 个同 size 重写项计算 hash-only parity evidence；Cleaner 本身不执行该读取。
4. 两个缺失但非 exact69-create 的文件需要新的逐文件 Source SHA 绑定。
5. 只有 unresolved=0 后，才能重新冻结完整 Live parity 提案。

本阶段没有生成或消费授权，没有执行修复、同步、覆盖、删除、移动或 union。

## 阶段权重进度

- 上轮证据与当前基线复验：`15/15`
- exact69 receipt / target reconciliation：`25/25`
- authority / freshness 分类：`25/35`（139 个同 size 重写受 Cleaner 内容边界限制）
- exact61 proposal 与 digests：`15/15`
- 报告、权限边界与零写入复验：`10/10`
- 总进度：`90%（manual_check，非修复完成度）`

写入仅限本审计目录的四份 mode0600 证据文件；不需要回滚。
