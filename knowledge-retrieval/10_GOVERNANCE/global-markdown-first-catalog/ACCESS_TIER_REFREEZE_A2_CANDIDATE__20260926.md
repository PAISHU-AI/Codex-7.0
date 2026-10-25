# 单一签到表访问级别纠偏：A2 候选重冻（未执行）

- 核验日：2026-09-26，Asia/Shanghai；`authority_scope=project-governance-candidate`，`mutation_authority=false`，`execution_ready=false`，`freshness_status=blocked-review`。
- 唯一对象：`KB-71-HEALTH-REPORT-78828578DD37` / `SRC-20260917-001-0118`。本候选只准备本机 `knowledge-retrieval/` 的文件元数据**收紧**，不是对帐号、向量库、数据库或 Provider 授权。本轮仅写本候选，未改六目标，未备份、未复制敏感字节。
- 当前上游前态实算：`FULL_CORPUS_REMAINDER_SWEEP__20260926.json` `b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0`；`FULL_LIBRARY_CLOSURE_CONTROL__20260926.md` `92624db2ee79620c67daff22e9ac9a61a6c0af5de60e247b2b8149ee8a5cde2c`；`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。旧 [R02 计划](phase7-health-source-reconciliation/ACCESS_TIER_MISMATCH_PLAN_R02.md)现态 SHA `50eb54a8e9bae39c7c8ccdca110927aeb60c22b5c045d0cd9734dc54c4b54299`，是历史准备证据，不是本次许可。

## 当前冲突与六个既有写目标

只读读取目标正式 MD 的 frontmatter：`status=review`、`freshness_status=pending_review`、`access_tier=internal`、`last_verified_at=null`，tags 含 `internal`；关联 SOURCE 的 frontmatter 为 `access_tier=restricted`、`vector_eligibility=blocked_sensitive_source`。本候选未读取或输出签到正文、姓名或电话号码。SOURCE 字节是零变更哨兵，**不是第七个写目标**。本地与全局 SOURCE_INDEX 目标行目前均标 `internal`；两层 TAG_INDEX 都把目标列于 `internal`，没有 `restricted` 行；catalog 的目标 document/source 项也为 `internal`。

六个既有写目标路径均相对 `knowledge-retrieval/`。**当前 SHA-256 是下一次预检必须再次实算且逐字匹配的前态**；任一漂移则本候选失效，禁止沿用 A2 口头批准。

| # | 精确既有写目标 | 旧 R02 前态 SHA-256 | 本次真 SHA-256 | 相对旧 R02 | 唯一允许的逻辑字段差异 |
|---|---|---|---|---|---|
| 1 | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/中国社会养老创新发展论坛会议签到汇总-78828578dd37-e599bce29cc9__20260917.md` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | `bde85970bf0d42c8e35b7483d3438d39ca978b43191c7243a225b4c2a81521df` | 相同 | 仅目标 frontmatter `access_tier: internal → restricted`；`tags` 中 `internal → restricted`，其余字段及正文逐字节保留。 |
| 2 | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` | 已漂移 | 只改 `SRC-20260917-001-0118` 目标行 `access_tier` 第 6 数据列 `internal → restricted`；全表其他行／列不动。当前目标行 128。 |
| 3 | `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` | 相同 | 目标 ID 从 `internal` 成员移出、加入新 `restricted` 标签行；其他 ID 的标签集合不动。当前目标列于第 6 行 `internal`。 |
| 4 | `10_GOVERNANCE/global-markdown-first-catalog/SOURCE_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` | 已漂移 | 只改该 namespaced SOURCE 行的 `access_tier` 数据列 `internal → restricted`；当前目标行 334，其余来源不动。 |
| 5 | `10_GOVERNANCE/global-markdown-first-catalog/TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 相同 | 目标 ID 从 `internal` 成员移出、加入新 `restricted` 标签行；其他 ID 不动。当前目标列于第 101 行 `internal`。 |
| 6 | `10_GOVERNANCE/global-markdown-first-catalog/catalog.json` | `aeabf65a03074e735413c8b23c8a16f351777bf8b1c9b0cdfc5b76fb8159288b` | `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f` | 已漂移 | 仅目标 document `access_tier/tags`、目标 SOURCE `access_tier`、派生 `tags` 成员表（可能新建 `restricted` 键）及按确定性规则重算 `catalog_digest`；其他 document/source 内容不动。`document_count=763`、`source_count=853`、`asset_count=80` 不变；不得手工伪造摘要。 |

旧 R02 **六目标有 3 项漂移**（两层 SOURCE_INDEX 与 catalog）；不是旧 R01 所说的“五项”。旧 R02 还拟新建 `FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json/.md`，但现时两者**已经存在**，真 SHA 分别 `6900eabf13733f3276a801935b4b31bab363f94514a26afddf7d244218408963`、`9dbf78ac6613239dade20a33047fe514fedd08639148be16e9eec6c4c06ab78e`，绝不可复用或覆盖。旧 `ACCESS_TIER_CORRECTION_RECEIPT_R02.md` 虽仍空位，也不得用旧名字冒充 R02 已执行。后继全库台账的新版本名、生成器输入和摘要必须在另案按当前 r08/sweep lineage 精确重冻；本候选不创建 r09 或宣称旧 r08 自动更新。

## 只读哨兵（执行前重新核）

| 精确零变更对象（相对 `knowledge-retrieval/`） | 本次 SHA-256 | 门禁 |
|---|---|---|
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/中国社会养老创新发展论坛会议签到汇总-78828578dd37.md` | `d9615efe6aed35670fdc42503e6861fbed36c32b47a21fb95598cf80445019a1` | 字节不变；只读验证 frontmatter 仍 `restricted`／`blocked_sensitive_source`。不得为了纠偏改写或复制入工作区。 |
| 资产 `20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md`（同一 health 资产根） | `d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d` | 不变。 |
| 资产 `20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f` | 不变。 |
| `10_GOVERNANCE/global-markdown-first-catalog/KNOWLEDGE_INDEX.md` | `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf` | 不变；旧 R02 的 `dc925f14…` 已漂移。 |
| `10_GOVERNANCE/global-markdown-first-catalog/VERSION_INDEX.md` | `acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53` | 不变；旧 R02 的 `c7e6b198…` 已漂移。 |
| `.paishu-knowledge-root.json` | `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413` | 不变；旧 R02 的 `7ac02b51…` 已漂移，精确排除规则须用当前版。 |
| `10_GOVERNANCE/vector-publish-current-manifest.json` | `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` | 80 条不变；只读检索该 ID 不在清单。 |
| `10_GOVERNANCE/global-markdown-first-catalog/phase7-health-source-reconciliation/INVENTORY_V2.json` | `d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917` | 历史库存不变。 |
| `10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` | `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` | 历史 r08 不覆盖；当前此 ID 为唯一 `source_access_mismatch`，主类仍 `review_health_nonpdf_missing`。 |

本次只读 `validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 返回 `ok=true`、`errors=[]`、`review_source_access_mismatches=1`，其余基线 `asset_count=80`、`sources=853`、`knowledge_documents=782`、`indexes=320`、`review_third_party_inserts=74`。这证明 validator 当前容许但标示冲突，**不是纠偏完成**。

## 执行前仍缺的三个独立门

1. **工作区外可恢复备份方案**：PAISHU 需指定并批准一个不在本仓库、知识根、Portable/Live/Current、临时包或 Provider 中的受保护目的地及保留／销毁期限；平台需单独允许该目的地写入。仅在正式执行前，对六既有写目标的**完整前态字节**做加密、访问受控且与目标逐一映射的可恢复副本，存放校验清单（路径、预哈希、大小、创建时点；不存敏感正文进日志），在隔离位置试读备份头／完整性并验证可恢复，绝不上传或外送。若目的地、加密、容量、恢复验证或敏感级别不明，保持 waiting_input；本轮没有创建副本或探测外部目录内容。
2. **PAISHU 精确 A2**：批准须绑定本候选**交付后真 SHA-256**、六现态前置 SHA、当前哨兵 SHA、外部备份精确目的地、唯一对象、最小 diff、允许的条件性回执路径，以及失败补偿；旧 R02/R01 批准不得迁移。可预留非冲突回执名 `10_GOVERNANCE/global-markdown-first-catalog/phase7-health-source-reconciliation/ACCESS_TIER_CORRECTION_RECEIPT_A2__20260926.md`（本次确认不存在），但它是**条件性新写目标**，只有在最终 A2 明列且空位复检后才能写；若不纳入授权，六目标不得开始。后继 r09 台账另案冻结，不偷渡入本 A2。
3. **平台权限与工具能力**：本地沙箱对六路径、条件性回执及外部备份目的地的读写许可分别验证；用户 A2 不能替代平台许可。执行器应先在内存中构建六文件候选并逐项做精确逻辑 diff、前态和哨兵再检，确认可一次提交与验证；有任何不确定或新漂移则 `waiting_approval`／`manual_check`，不落半批。

建议届时用户确认的 A2 语句需替换为**最终真 SHA 与已获批的外部备份绝对路径**后才有效：

> 我以知识库负责人 PAISHU 身份，精确批准 `ACCESS_TIER_REFREEZE_A2_CANDIDATE__20260926.md`（SHA-256：待本候选交付实算后填写）规定的本机单对象访问级别收紧；仅在六目标前态、全部零变更哨兵、外部加密可恢复备份路径与恢复验证、条件性回执空位、平台权限逐一匹配时，把 `KB-71-HEALTH-REPORT-78828578DD37` 与 `SRC-20260917-001-0118` 的本地正式知识／索引／目录访问表达同步由 internal 改为 restricted。批准路径仅为上述六个既有文件和 `ACCESS_TIER_CORRECTION_RECEIPT_A2__20260926.md`；不改敏感 SOURCE 字节、不激活 review、不做数据库／向量／Provider／Portable／Live／Current／清理。任一漂移或验证失败即停并执行预案补偿，后继台账另案授权。

## 提交、验证、失败补偿与回执条件

- 先只读复核计划 SHA、六前态 SHA、九个零变更哨兵、正式 MD/SOURCE frontmatter、两层目标 index 行与 catalog 目标项、80 条 manifest 排除；再核授权和平台门，最后才允许做工作区外恢复备份。敏感正文不进 diff、控制台、回执或第三方服务。
- 候选内存 diff 只准上述字段及确定性 `catalog_digest`；正式知识全文除两处 frontmatter 值外原字节等价，SOURCE 字节完全等价。两层标签可新增唯一 `restricted` 分组，其他成员保持一致；四索引中非目标行保持一致。采用独立校验器按文档／来源目标键比对前后结构，不能用文件 SHA 变化替代细粒度审查。
- 提交后读回六目标及哨兵，运行 Markdown-first validator，要求 `errors=[]` 且 `review_source_access_mismatches=0`，其他既有计数不变；catalog 763 当前 ID／853 SOURCE／80 资产与四索引、目标唯一归属吻合。独立只读核对 80 条 manifest 和活动集合未新增目标、G10 0 Finding。在线 DB/向量验证若需登录或写权限，不在本批准自动执行；无法只读证明则回执记 `manual_check`，不得宣称全链闭环。
- 任一文件中途失败或交叉验证不通过，停止后续写入；仅在已有可恢复的**同一批准外部备份**和独立恢复权限均成立时，将六目标按各自原字节补偿恢复并读回预哈希，随后重新跑 validator。无法可靠补偿则保留现场、标 `partial/manual_check`，不得报成功或自行扩张到删除／索引重建。无整批一致性保障则压根不执行。
- 成功回执（仅授权后创建上述 A2 新名）记录批准摘要、计划 SHA、六目标前后完整 SHA、哨兵前后 SHA、外部备份的非敏感位置标识与恢复验证结果、最小字段 diff、validator/G10/manifest 读回、失败补偿状态及剩余人工门；**不记录名单、手机号、完整敏感正文、密钥或备份字节**。旧 R02 空回执名与既有 r02 台账均不动。旧 r08 仍是历史快照；后续当前台账、检索可见性与整库关闭需要另案验收。

<!-- PAISHU_META created_at=2026-09-26T18:18:19+08:00 updated_at=2026-09-26T18:18:19+08:00 last_verified_at=2026-09-26T18:18:19+08:00 authority_scope=project-governance-candidate source_hash=sha256:b60315f71eb0e50c12208122e2a75d41f4b5f18dc1679bb1cd33fdabc5e667a0 freshness_status=blocked-review supersedes=ACCESS_TIER_MISMATCH_PLAN_R02.md superseded_by=none -->
