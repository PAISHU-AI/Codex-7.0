# REVIEW658 分区 A：健康 559 份只读全量核验

- 核验时点：2026-09-27（Asia/Shanghai）；负责人：PAISHU；执行范围：仅 `HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json.records` 中的 559 个完整 `knowledge_id`。本报告是只读证据，不更改任何正式知识、SOURCE、索引、状态、密级、数据库或向量。
- 冻结前态与实算 SHA-256：`HEALTH_559_EVIDENCE_COVERAGE__r23__20260927.json` = `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；`HEALTH_R23_FAMILY181_BIBLIOGRAPHIC__r04__20260927.json` = `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` = `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。三者均与任务绑定值一致。
- 口径：`true` 只表示该列所述有界检查已做，不等于主张被证实、全文有效、商业再用许可或 Owner 接受；`false` 在原字节列表示明确不匹配；`null` 保留“尚未确证”，不得推断为通过。r04 的同源、封面候选、书目定位均不得填补 r23 的主张、现时适用、权利许可或正式验收空位。

## 全量与字节回执

| 核验对象 | 实测结果 | 验收边界 |
|---|---:|---|
| r23 记录 / 唯一完整 ID | 559 / 559 | 无缺行、无重复；排序后每 ID 加换行的 SHA-256 为 `73dcc2d0a6f2c4ddd7ba03cadad245a4fa7acff5ee4de25577d1a9e0e19ef433`。 |
| r08 全库内健康待复核集合 | 559 | 与 r23 ID 集合完全相等，双向差集均 0；r08 的路径、前缀化 SHA、正式状态与 access 逐 ID 对 r23 一致 559/559。 |
| 正式 MD 现存字节 | 559/559 匹配 | `knowledge-retrieval/` + r23 `path`，逐件实算 SHA-256 对 `sha256`；前置元数据 `knowledge_id/status/access_tier` 亦逐件相符。按 ID 排序的 `ID + MD SHA` 回执摘要为 `a8293be12f23e84b6acce4677023e378006a514f07c907a5757a4c0424532e0e`。 |
| 登记 SOURCE 现存字节 | 567/567 链接匹配 | 564 个唯一 SOURCE ID；逐链接按 r23 `source_links.path/sha256` 实算。此为**登记转写件**的字节完整性，绝不是已删历史 PDF 的重算或相同版次认证。 |
| r23 引用及 r04 证据报告 | 157/157 唯一路径哈希匹配 | 按 r23 `input_reports` 和 r04 `adjudication/recheck/source_triage/bibliographic_audit` 引用路径去重实算，0 个缺失或漂移。 |
| r04 目标与 nearest 对象 | 181/181 目标 MD/SOURCE、181/181 nearest MD/SOURCE 哈希匹配 | nearest 只供谱系比较，不是独立权威来源或互相继承的知识版本。 |
| 正式状态 / access | `review/internal` 559/559 | 对比 r23、r08 与现存正式 MD 头部；SOURCE 侧另有 1 个 access 冲突信号，不静默改级。 |

按 r23 `disposition` 的**互斥**历史原件/转换分区为：历史 PDF 缺失 533、历史非 PDF 缺失 18、PDF 原字节不匹配 8，合计 559。533 与 18 表示历史原件不可按登记路径实核，8 表示已记录的明确原字节不匹配；不可把现存 SOURCE Markdown 的 567/567 匹配写成“原 PDF 均找回”。`original_byte_match=true` 为 0、`false` 为 8、`null` 为 551。

## 不可相加的证据状态

| r23 每 ID 检查字段 | true | false | null | 本次解释 |
|---|---:|---:|---:|---|
| `format_checked` | 559 | 0 | 0 | 格式检查，不授事实有效。 |
| `registered_source_sha_checked` | 559 | 0 | 0 | 登记 SOURCE 字节，不是历史原件。 |
| `representative_claim_checked` | 209 | 0 | 350 | 仅代表性局部主张的有界来源检查；不等于 209 份全文通过。 |
| `first_party_version_checked` | 15 | 0 | 544 | 有界一方版次曾明示核对；不等于历史原 PDF 原字节相符或再用许可。 |
| `original_byte_match` | 0 | 8 | 551 | 无一份原件字节证实相符。 |
| `rights_checked` | 349 | 0 | 210 | `true` 仅为再用限制/不确定性被检查；**权利许可已核准 = 0**。 |
| `current_applicability_checked` | 0 | 0 | 559 | 全文现时适用性未被 Owner 确认。 |
| `owner_accepted` | 0 | 0 | 559 | 正式接受尚无证据。 |
| `temporal_signal_triaged` | 194 | 0 | 365 | 局部时间语义梳理，非事实与适用性认证。 |

以上列为**非互斥**阻碍层，不能把数字求和为剩余文档数。同一 ID 可同时缺历史 PDF、同版发行材料、底表、再用许可、现时适用与 Owner 接受。r23 每个 ID 的 `checks/evidence/blocker_codes` 是本报告的逐 ID 机器底表；本轮逐行核了当前路径、字节与状态，没有把 `null` 改成 `true`、没有把 `hold` 改成可用。

## r04 谱系、复核、身份与书目的覆盖叠加

- r04 有 181 个唯一完整 ID，全部属于 r23 的 559；另 378 个 ID 不在该新增谱系底表。其四类证据挂载分别为：谱系裁决 54、U7/L12 局部复核 19、身份首屏分诊 115、一方书目有界核验 8。这四个计数**不互斥**：复核与谱系重叠 7，书目与身份分诊重叠 8；四类合并去重仍恰 181，不是 196 个新 ID，也不是 181 份通过审计。
- 54 个谱系裁决为 `same_source_confirmed` 46、`different_period_confirmed` 1、`uncertain` 7。`same_source_confirmed` 的范围只是现存转写谱系，不能继承 partner 的主张、权利、状态或历史原 PDF 字节；7 个不确定保留 `hold`。
- 115 个身份分诊为 `publisher_cover_candidate` 38、`sensitive_stop` 31、`metadata_only` 27、`unreadable` 12、`conflict` 7。38 个只是窄范围后续书目候选，不是已核发行版次；31 个敏感停止保持 local-only 的审计处理，不因此修改正式 `access_tier`。
- 19 个局部复核包含 U7 与 L12，其中 7 个已属于 54 谱系，12 个为本地权利/访问风险边界；所有复核仅处理指定局部，不构成全文有效与公开许可。
- 8 个书目核验均 `use_policy=hold`，同版一方原页/PDF 实读 `false`；发行方栏目可访问、关联一方材料可读或第三方镜像均不等于目标同版原页。它们已包含在 115 个身份分诊中，不可再加为 8 份新知识。r04 `header` 记录的商业再版授权数 0。

## 异常与下一步边界

- r08/r23 交叉标记 `third_party_insert` 为 74 个 ID、`source_access_mismatch` 为 1 个 ID（`KB-71-HEALTH-REPORT-78828578DD37`）；它们与上述缺证据层重叠，不作为新增分区。这个 access 信号要求单独本地核权，禁止依据内文或无敏感关键词自动放宽访问。
- 原始字节不匹配的 8 个 ID 与历史缺原件的 551 个 ID 是不同问题；新找到的同题报告、较新版本或第三方副本不可自动替代登记原件。
- **可立即安全激活/发布候选数 = 0。** 严格定义为同一完整 ID 同时满足：正式 `review/internal` 无密级冲突；登记字节与历史原件字节均匹配；代表主张及同版一方证据已核；再用权利获明确许可；全文现时适用经核；PAISHU Owner 正式接受；且无未决 blocker。r23 中 `original_byte_match=true`、`current_applicability_checked=true`、`owner_accepted=true` 三列各为 0，任何一列已使候选集为空；本报告不能替代这些门。
- 可安全继续的工作是**只读、本地、按完整 ID 有界核证**：先处理 1 个 access 冲突与敏感停止件，再对非敏感书目候选收集合法第一方同版原页和权利边界；高影响医学/金融数字仍需原表、年份/分母及现行适用复核。任何状态/访问/发布变更须另有精确目标、现时前态、权利与 Owner/平台权限，不由本统计报告触发。

<!-- PAISHU_META updated_at=2026-09-27T05:39:22+08:00 last_verified_at=2026-09-27T05:39:22+08:00 authority_scope=governance-evidence source_hash=91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed freshness_status=current supersedes=none superseded_by=none -->
