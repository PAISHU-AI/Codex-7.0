# 658 份 review 全库剩余项机器证据处置 sweep

- 生成：2026-09-26T17:58:21+08:00（Asia/Shanghai）；仅治理证据；`mutation_authority=false`。本报告配套 JSON 真 SHA-256 `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`。
- 精确分母取 r08 的 `status=review`：658 个唯一 ID，health 559、other 99 互斥；other 为 73 internal、25 confidential、1 public。r08 的 13 个 confidential active、80 个 internal enabled vector 与 12 deprecated 不在本分母。
- 658/658 记录均有当前正式 MD、全部登记 SOURCE 路径与真实 SHA、r08 状态/访问、已有 r02/r07/专项证据层级、时点/整文适用边界、权利边界、hold 原因、最小下一动作和精确 MD/SOURCE 预哈希。1036 条 SOURCE 关联逐份当前字节复算。
- 本次**没有**新做 658 篇一方事实审核。r02 已完成的全量外层格式与时间扫描只是复用；health 的 68 项和 other 的 73 项有既有有界审计，仍不等于全文接受。其余记录只作现有证据门禁分类。

## 机器分层与实际未闭门禁

| 分区 | ID | 已有证据 | 保留的门禁 |
| --- | ---: | --- | --- |
| health | 559 | r07 登记 SOURCE 字节 559/559；代表主张外部证据 true 70；一方版次 true 13；权利风险已审 92；有界批次已审 68（其中 27 个目标主张仍 null） | 整文现时适用 0、Owner 接受 0、外部再用许可 0；历史 PDF 缺失/不符只按具体问题处理。 |
| other internal | 73 | 52 个 ID 有专项逐源/版次/权利映射，21 个有 other-wave 有界源主张报告 | 仍需按 ID 核整文适用、权利、Owner 接受；先审不自动 active。 |
| other confidential | 25 | 仅本地元数据/时间风险审查 | 私密正文未读；只允许授权本地 Owner 闭门复核，不联网/Provider 外送。 |
| other public | 1 | 仅格式/时间初筛 | public 只是既有标签，不是敏感性清理或发布授权；需本地访问级别决策。 |

全体 658 项当前机器处置均为 `hold_review`，正式动作 ready=0。某些代表主张可在既有报告限定下 `qualified`，但机器台账从未把这提升为整篇 `active`、授权再用或向量资格。

## 精确候选包，不是执行许可

- 签到表 `KB-71-HEALTH-REPORT-78828578DD37`：登记 SOURCE 为 restricted/敏感，正式卡为 review/internal；既有 A2 六目标计划 `50eb54a8e9bae39c7c8ccdca110927aeb60c22b5c045d0cd9734dc54c4b54299` 但至少三项索引/目录前态漂移。先本地重冻、敏感/Owner 核、可恢复备份、精确 A2 与平台权限；当前不得送默认 internal 检索。
- 五份健康政策候选：KB-71-HEALTH-REPORT-074FD6402746, KB-71-HEALTH-REPORT-775C81CD57D6, KB-71-HEALTH-REPORT-DCB9B5017419, KB-71-HEALTH-REPORT-F396C4ADFBDA, KB-71-HEALTH-REPORT-F493DE88FB31。现有 22 目标计划 `11b7b36ae2cfc514720a4653c7b94a029749ed8f46085e2a6d0c1507c1d19a9e`、摘要 `2730183658dd467661a0825b4cd49860e946554805f1a81b5890af665534735c` 均 `execution_ready=false`；仍需五篇范围/权利 Owner 核、工作区外可恢复备份、精确 A1 与执行时平台/预哈希门。候选仅为 review 新版本，不是激活。
- 本轮只读重跑 `preflight_health_policy_five_candidates.py --project-root .`：`ok=true`、五对候选及 22 目标前态结构通过，但 `execution_ready=false`、`mutation_authority=false`；未执行 `--apply` 或任何正式切换。
- 8 份 PDF mismatch：按太保 3、IBM 2、FAO 2、WCRF 1 的来源家族分别核旧/新 PDF 页图和权利；新同题 PDF 不等于旧字节，也不自动合并 ID。74 份第三方插页只作风险队列，不执行批量删页或“去广告即激活”。
- 唯一 public review 记忆卡 `KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A`：其 SOURCE 标 sensitive-review；先本地隐私/访问级别 Owner 判定及消费影响，再决定是否需要独立降级事务，不与签到表合并。

### 签到表的六目标当前预哈希（proposal-only）

旧 R02 计划三项以上前态已漂移，下表是本轮现态重冻候选，不替代执行时即时复算。写域只允许目标 ID 的访问元数据由 `internal` 收紧为 `restricted` 并同步相关 SOURCE/TAG 索引及 catalog；原 SOURCE、正文、其它 ID、status、日期、80 条活动向量、数据库/Provider/Portable/Live/Current 均排除。

| 唯一写目标（相对项目根） | 当前 SHA-256 |
| --- | --- |
| `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国社会养老创新发展论坛会议签到汇总-78828578dd37-e599bce29cc9__20260917.md` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` |
| `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` |
| `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` |
| `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` |
| `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` |
| `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/catalog.json` | `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f` |

只读哨兵：登记 SOURCE `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，活动向量清单 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；其它资产/全局索引、根 marker 和 r08 亦需执行时再冻。工作区外可恢复备份的目标路径、内容清单与读回收据尚未绑定；PAISHU 的精确 A2、平台权限均未取得，当前不能写。

唯一 public 记忆卡 `KB-93-PAISHU-MEMORY-PAISHU-MEMORY-CARD-C40F693FA50A` 的当前 MD SHA `229cdb099da7fe154f9256c9741df1521ca6b1e5d4d13001ddb593456959b1b7` 与登记 SOURCE SHA `742b3047319ce654002fefa72aec4bb8771a6c6ed1823a6b7efdac7dc2824748` 仅供本地 Owner 私密复核。若确认敏感，再在 `internal`/`restricted` 中选择目标级别，并单独冻结其 MD、SOURCE/TAG 索引、catalog、消费者影响、备份与授权；本轮不预选降权级别、不读私密正文。

## 结案范围与下一安全动作

- 本批完成的是 658/658 **机器可复核证据处置**：分母、状态、来源字节、证据层级、阻碍和候选执行门均成台账。没有足够证据声明 658 篇整文现在有效、版权已获许可或可自动发布。
- Root 可按附带精确 ID/预哈希的候选包决定优先顺序；真正正式修改须重冻目标、来源权利/敏感与 Owner 接受、备份/回退可用性、A1/A2 绑定和平台权限。其它 ID 按各行 `next_safe_action` 定点补证，不重复 r02 全量格式扫描，也不将 null 叫“从未看过”。

<!-- PAISHU_META created_at=2026-09-26T17:58:21+08:00 updated_at=2026-09-26T17:58:21+08:00 last_verified_at=2026-09-26T17:58:21+08:00 authority_scope=project-governance-evidence source_hash=sha256:b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0 freshness_status=current supersedes=none superseded_by=none -->
