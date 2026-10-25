# 三类可行动候选：CIO 集成验收（2026-09-26）

## 验收结论

`partial / waiting_approval`：三条只读候选证据与一份总单通过 Primary 首轮内容审查；**正式处置 0 项**，658 review 的 status/access 不变。本轮没有新增事实核验覆盖率，也没有把 `hold` 当作 PAISHU 接受的终态。Parent/Root 可把本文件用于最终总控，但不能据此跳过 A1/A2、Owner 或平台权限。

| 唯一写入报告 | 实算 SHA-256 | Primary 接受的范围与未接受的升级 |
| --- | --- | --- |
| [`ACCESS_TIER_REFREEZE_A2_CANDIDATE__20260926.md`](ACCESS_TIER_REFREEZE_A2_CANDIDATE__20260926.md) | `9da98b6d4e29e6c62df4532c79ad7429a684f9c09a4062405b28cd9346abc865` | 核收单 ID／SOURCE、六现态写目标真 SHA、旧 R02 3/6 漂移、新回执空位、最小 diff、哨兵与外部备份提案；不接受旧 R02 执行、未执行备份或自动权限更改。 |
| [`PUBLIC_MEMORY_LOCAL_SENSITIVITY_REVIEW__20260926.md`](PUBLIC_MEMORY_LOCAL_SENSITIVITY_REVIEW__20260926.md) | `d3be72743e82aef8a19a31873d46b58e68ce919bb2cabd874f9dad60cc572324` | 核收唯一 public/review 的本地风险类别/行定位与未摘录私密正文的边界；机器关键词与直接标识符筛查不等于语义脱敏或公开许可，不接受预选目标级别。 |
| [`HEALTH_POLICY_FIVE_GATE_RECHECK__20260926.md`](HEALTH_POLICY_FIVE_GATE_RECHECK__20260926.md) | `c6345b66787020d7824e3a5322b60a6a42892d0cf27c013b3a2df8504939bb42` | 核收旧计划机械哈希未漂移但后继语义身份门已否决同 ID 替换的区别；不接受执行旧 22 目标、或将局部一方主张升格整文现行/可用。 |
| Primary 总单 [`FULL_CORPUS_ACTIONABLE_CANDIDATES__20260926.md`](FULL_CORPUS_ACTIONABLE_CANDIDATES__20260926.md) | `5a9c49f10c42b67e091b98518e4aa95447155c867cc678d8d1cdac9e5daf2a4a` | 只整合三项互斥候选、机械门和 PAISHU 决策门；没有新全量扫描或正式状态决定。 |

上游三份前态本轮再算：sweep JSON `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`、总控 `92624db2ee79620c67daff22e9ac9a61a6c0af5de60e247b2b8149ee8a5cde2c`、r08 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`，均与任务绑定值一致。A/B/C 各仅新增上表自身报告；Primary 仅新增总单与本验收。未改正式 KB/SOURCE、四索引、root marker、r08、status/access、数据库/向量/Provider/Portable/Live/Current；未复制敏感正文或备份字节。

## 实跑只读验收

| 检查 | 真实输出与结论 |
| --- | --- |
| `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` | exit 0；`ok=true`、`errors=[]`；80 资产、853 SOURCE、782 正式 MD、320 索引；`review_source_access_mismatches=1`、第三方插页 74。冲突仍在，不能报闭合。 |
| `python3 -B scripts/validate_knowledge_skill_closed_loop.py` | exit 0；`ok=true`、`errors=[]`，内含同一 Markdown-first 基线。此项是工作流/知识结构校验，非授权。 |
| `python3 -B scripts/audit_knowledge_governance.py` | exit 0；`audit_mode=read_only`、`findings=[]`、`mutation=0`；80 发布记录，`missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`，1323 disabled extras。G10 0 Finding 不抵消上行 access mismatch 的待纠偏。 |
| 报告与前态 SHA-256 | 四份本阶段报告和三份绑定前态按文件字节重算，均为上列真值；子报告相互独立、无正式写目标重叠。 |

## 残余风险与下一安全动作

1. 签到表为最窄的可拟正式动作，但 `execution_ready=false`：PAISHU 需先决定安全的工作区外加密可恢复备份目的地及保留期，并对新候选真 SHA、六目标及回执路径给精确 A2；平台权限与即时前态/恢复演练各自独立。旧 R02 的新建台账名已被占用，不能复用。
2. public 记忆卡需 PAISHU 本地语义性敏感/权利判定，再决定是否保持或调整访问级别；若调整，另冻结完整消费者/索引目标及受支持枚举，不与签到表同单混写。
3. 五政策旧同 ID 事务**语义失效**；若继续独立政策卡路线，先定新稳定 ID、SOURCE 权利与逐句适用边界、事务引擎/备份/目标集，再取新 A1 与平台许可。不得重用旧摘要或把官方短事实覆盖旧商业报告。

上述步骤均未在本轮获正式执行授权。下一阶段仍保留 658 逐 ID hold/review 台账及其既有审计层级，不将本三项推及其他对象。

<!-- PAISHU_META created_at=2026-09-26T18:22:14+08:00 updated_at=2026-09-26T18:22:14+08:00 last_verified_at=2026-09-26T18:22:14+08:00 authority_scope=project source_hash=sha256:5a9c49f10c42b67e091b98518e4aa95447155c867cc678d8d1cdac9e5daf2a4a freshness_status=blocked-review supersedes=none superseded_by=none -->
