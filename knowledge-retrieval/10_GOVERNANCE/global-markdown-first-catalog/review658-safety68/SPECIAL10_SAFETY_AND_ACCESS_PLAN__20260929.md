# SAFETY68 特殊 10 项：本机停读与单一访问级别冲突

- 核对日：2026-09-29（Asia/Shanghai）；唯一知识库负责人 PAISHU；`mutation_authority=false`。本文件是本地治理证据和**未获执行授权**的权限纠偏候选，不修改知识、来源、索引、访问级别或服务。
- 冻结输入：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；`REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`；写前控制页 SHA-256 `edacfb510b9da61927c743368e7bf319283e159b6f3c025ea4f229a4110fd3c1`。
- 选择：LIMITED247 的247个完整ID，扣已接受 DATE_NUMERIC110 的110个及 LOCATOR128 的128个，精确余9个，升序逐ID加末尾换行 SHA-256 `14da1b81666f5170ffee722f6bd6d3e3bc8a1e3d612cbfd1d821377089566199`；另加 r22 唯一 `source_access_mismatch=true` 的1个，digest `97ae4e2d5556ed0aff9a0bf0523cc97037525ed318c35537a702487544362a07`。10项与 r22 当前58个 `third_party_insert=true` 的完整ID无交集。这里的“无交集”不抹掉部分卡片旧版的第三方插页历史阻碍。
- 下表 `MD路径` 与 `SOURCE路径` 均由同一完整ID的 `r07.records[].current_md.path` / `registered_sources[0].path` 唯一定位；本报告只写稳定ID与指纹，不重抄含私题的文件名。表中 SHA-256 均已在本机从当前真实字节重算，与 r07 登记值及 r22 当前 MD 指纹一致。哈希只证明该文件当前字节对账，不证明已缺失的历史 PDF 与转写同版。

| 完整 knowledge_id | SOURCE ID；当前 MD / SOURCE 真实 SHA-256 | 当前状态及保守风险 | 下一安全动作；本轮实际未核 |
| --- | --- | --- | --- |
| `KB-71-HEALTH-REPORT-04C3E0FAC3FD` | `SRC-20260917-001-0125`；MD `9f2cb8c91f124b4fc20a930f896664ec3d5dfb64394a48dbcd38ef8f00ab9ab1`；SOURCE `5924c9e05a537a3b37eac7f542dc3d5c545d0ccf64ebf6105546040e6f96a422` | `review/internal/hold`；U7 本地停读，旧商业计划含隐私/权利风险。 | 由有权限负责人在本机单独审隐私、权利和源身份；本轮未读 SOURCE 正文、未外搜私题，未核整文适用。 |
| `KB-71-HEALTH-REPORT-0D59D4EF72CA` | `SRC-20260917-001-0183`；MD `7c49e13c6f38a9bfd17331f934de25a4ffec0109c2a65ff8371e8a0468cd7c3e`；SOURCE `1c386d7eb99c6df8baf92f4ec2566977a27bc0613c63f2a3789c94774b10508d` | `review/internal/hold`；U7 本地停读，投资建议材料可能涉及专有和个人信息。 | 本机限权复核来源、敏感性、权利与实际用途；未读 SOURCE 正文、未外搜私题。 |
| `KB-71-HEALTH-REPORT-18A7221A0DFF` | `SRC-20260917-001-0176`；MD `a9f9b067bdc7f34531ab661fdc667ea47b127d3c57b90d6ffcba5c53d2b65fef`；SOURCE `5bfdbdadab2a418f7c27045e27ed1545d972c950faa3e278b727dee7cf4550e5` | `review/internal/hold`；U7 本地停读，旧 `family_identity_uncertain`。 | 本机限权核原发身份和隐私；未读 SOURCE 正文、未判报告同版或现时业务事实。 |
| `KB-71-HEALTH-REPORT-27904A908579` | `SRC-20260917-001-0036`；MD `872b4b2e00e436c3017fee426ca8a40d82bd76397a21a1da26687cba18d2b028`；SOURCE `ecd7de0e91b422841ae008ab4b2e4e8ef09d319bb5b3f746e9eeadaedd2fdd4c` | `review/internal/hold`；U7 本地停读；旧证据有插页阻碍，但当前短卡的 r22 插页标记为 false。 | 本机限权核旧版插页、同版与隐私，再定可否仅保留历史定位；未读 SOURCE 正文、未外搜私题。 |
| `KB-71-HEALTH-REPORT-2B425E930463` | `SRC-20260917-001-0430`；MD `284c380e6d2dc50dd2172a8461922acfe110e47dc286f14ac2c4064046e58fcb`；SOURCE `d34a087852f98a2b962365629d03858b311be287ff72c6c1468ae19cb0715c6d` | `review/internal/hold`；已有局部占位片段，`no_retain` 仅为待裁定建议，不是删除许可。 | 限于已定位的 `L239-L242` 作保留价值/模板身份审议；本轮不删 SOURCE 或知识，不作健康事实与版权放行。 |
| `KB-71-HEALTH-REPORT-4E7A066F3B67` | `SRC-20260917-001-0210`；MD `aa6015b0c94580e4dc600a119b224d03ca058f1890af7f5cd4e1e9dd4708e3a8`；SOURCE `5f666af6331cf044acb5615a2a607eebdeb103b7f8f27be86e7565ebc83d920c` | `review/internal/hold`；此前 SOURCE 指定 `L101-L103` 邻域有联系方式形态，必须 local-only。 | 本机经授权做局部脱敏/权利方案；本轮不再读邻域原值、不复述联系方式，未核整文隐私与一方原版。 |
| `KB-71-HEALTH-REPORT-7470BA41A302` | `SRC-20260917-001-0055`；MD `dd3d2ffdfeb9e4bbaa02d2d513e20099bfeb34b5c9a3ff3d90720f43307b2f63`；SOURCE `e68e3615992dad86a8b2999c97332e06a7afb04edeba249849c2aa8876fe4f5e` | `review/internal/hold`；U7 本地停读；旧插页阻碍不因当前短卡无命中而消失。 | 本机限权核隐私、同版、插页和权利；未读 SOURCE 正文、未外搜私题。 |
| `KB-71-HEALTH-REPORT-A5282E2B2EE6` | `SRC-20260917-001-0160`；MD `26c10a2c6a4774478204c1ebd0d26bad36f321f4a9db1f3055c299d73b129602`；SOURCE `da257d19fd191763c57a28285927dd152afdc37d8b26c5bf0402f57d17ba5a21` | `review/internal/hold`；U7 本地停读，项目成本/商业资料需权利和隐私审查。 | 本机限权复核来源/商业敏感性；未读 SOURCE 正文、未核实际成本或外部使用权。 |
| `KB-71-HEALTH-REPORT-E209D5109DA6` | `SRC-20260917-001-0395`；MD `5140f36518dea1742a3fd4f679a50af77b6c894d6812a82b21127899e36600a5`；SOURCE `2b6cdc38e02de9e35fe08e8499cc4cae1d431830fd97f367be51c88d157656f7` | `review/internal/hold`；U7 本地停读，旧 `family_identity_uncertain`。 | 本机限权核原发身份、同版和隐私；未读 SOURCE 正文、未外搜私题。 |
| `KB-71-HEALTH-REPORT-78828578DD37` | `SRC-20260917-001-0118`；MD `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df`；SOURCE `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1` | `review/pending_review/internal/hold`；SOURCE frontmatter `restricted`、`vector_eligibility=blocked_sensitive_source`，正式知识/索引/catalog 为 `internal`，本地访问级别冲突。 | 仅提出下述精确纠偏候选；未读 SOURCE 正文或联系人，未更改 tier、标签、索引、数据库或向量。 |

前九项主因互斥：U7 本地元数据停读7、联系邻域1、占位1。九份 SOURCE 正文在本次未读；旧行位/阻碍复用 [LIMITED247 集成](../review658-health485-currentness/limited247/LIMITED247_INTEGRATED__20260929.md)和各 PART 报告，不升级为新实质核验。9项与上两轮238项无交叉。十项正式知识均未激活，未刷新 `last_verified_at`；`review_due_at` 到期不等于失效。

## 单一访问级别冲突：现时只读纠偏候选，R02 不可执行

[旧 R02](../phase7-health-source-reconciliation/ACCESS_TIER_MISMATCH_PLAN_R02.md) 是2026-09-25的历史计划，列出的六目标中**四项已漂移**。下列 SHA-256 为本次现时实算；目标路径用 `knowledge-retrieval/` 下相对定位，`资产` 指该 ID 所在 `health-industry-reports-2026/20_治理索引_GOVERNANCE/`，`全局` 指 `10_GOVERNANCE/global-markdown-first-catalog/`。正式 KB 文件的精确相对路径由 r07 同 ID 给出。

| 候选既有写目标（本轮只读） | 现时完整 SHA-256 | 对旧 R02 | 未来仅可考虑的差异 |
| --- | --- | --- | --- |
| 目标正式 MD | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | 相同 | 只将 frontmatter `access_tier` 与 `internal` 标签收紧为 `restricted`；正文及其余元数据不变。 |
| 资产 `SOURCE_INDEX.md` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` | **漂移** | 只将该 SOURCE ID 的派生 tier 与受限原件一致；其他行不变。 |
| 资产 `TAG_INDEX.md` | `a3a06234a659cd292a3fbec5e84af95c6ae5a1ab9af2568bfc01d92b2c7ea79b` | **漂移** | 只调该知识的 `internal/restricted` 标签成员关系；其他 ID 不变。 |
| 全局 `SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` | **漂移** | 只调该 namespaced SOURCE 行 tier；其他行不变。 |
| 全局 `TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 相同 | 只调该知识的标签成员关系；其他 ID 不变。 |
| 全局 `catalog.json` | `a5d772006a908262a189760f42384bf4050e7c2a4819f839a843c07b3d13dfc4` | **漂移** | 只调该知识/来源的派生 tier、标签和确定性摘要；其他记录不变。 |

本次仅查看 SOURCE frontmatter，不读名单正文。SOURCE 真实 SHA 仍为 `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1`，其 `access_tier=restricted`；正式 MD 的 `status=review`、`freshness_status=pending_review`、owner `PAISHU`、`last_verified_at=null`。资产与全局 SOURCE_INDEX 对该 SOURCE 的行仍标 `internal`；全局 catalog 的 `documents[378]` 与 `sources[329]` 亦为 `internal`。活动向量发布清单 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`，该完整知识 ID 不在其中；本轮未查数据库实况。

未来若要纠偏，必须以本表**现时完整前置指纹**和当时重新实算的 SOURCE/哨兵指纹形成新绑定计划，先完成不含名单正文的精确差异预演、权限与平台门，再以单一事务同步六目标及所需派生台账。不得复用旧 R02 的四个失配 SHA；任何再次漂移应停。整批验收须证明 SOURCE 原字节、核心知识、其他762个ID、`review/pending_review`、时间字段、80份活动向量均未变，资产/全局 SOURCE/TAG 与 catalog tier 一致，Markdown-first `review_source_access_mismatches` 从1变0，G10为0 Finding；否则不得标“已纠偏”。本报告**不是**该事务的授权，也没有将 `restricted` 外送或改为 `internal`。

本轮未运行外网检索；U7/联系邻域原值未送外部。未执行 SOURCE 全文隐私审查、旧 PDF 同版审查、商业再用权核查、PAISHU 对当前版本的正式接受、数据库或向量写入。证据不足保持 `review/hold`，并不等同于内容被反证或正式失效。

<!-- PAISHU_META created_at=2026-09-29 updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->
