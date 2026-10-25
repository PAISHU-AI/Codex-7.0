# PAISHU 知识库全库治理：2026-09-28 现行导航控制页

- 知识库唯一负责人：PAISHU。本页是前一日[控制页](FULL_LIBRARY_CLOSURE_CONTROL__20260927.md)之后的新业务日增量记录；前页 SHA-256 为 `a2afcee1186145ea2e14cf76c981168aefc44dc086075561fac4df66fc0f0c54`，保留原字节，不追写旧结论。
- 当前正式导航以[全库 r18 JSON](FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json)为准，真实 SHA-256 `1e45077edcd2b77f36bec12db7fc6633387c9ab0387d9393beb965bf44162c7c`、规范摘要 `sha256:39d80e8873511e349efbeec4a405985fd8c19ece6d85414745b50a2ad218280d`；阅读版为[全库 r18 Markdown](FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.md)，真实 SHA-256 `c9e752cf0baf07385675cf43b72380bf536e65965bc69bf474e7f940ac6d409e`。r17 与更早版本保留为历史前态，不再提供已换版 ID 的当前文件路径。

## 今日实际变化与验收（r09 历史节点）

正式 KB 的 8 个 `review/internal` ID 已改为 2026-09-28 当前版本路径：1 项先前的算术窄修订，加上[5 项来源边界修订](REVIEW_REVISION_BATCH5_RECEIPT__20260928.md)和[2 项题名/机构自述修订](REVIEW_REVISION_BATCH2_RECEIPT__20260928.md)。r09 精确复算并仅更新这 8 项的现行路径和内容 SHA；其余 **755/755** 记录逐字段不变。状态、访问级别、处置分类、风险 flags、来源 ID/路径、发布 external ID、向量发布清单均未改。

- r09 节点为 **763 个稳定 ID：93 active、658 review、12 deprecated**。80 份 internal 已发布向量，13 份 confidential 仅本地保留；853 个登记 SOURCE，790 个正式 Markdown 版本，320 个资产索引。
- Markdown-first 全库验证和知识 Skill 闭环验证均为 `ok=true`、0 错误；本地向量服务健康，目标集合 enabled 80；G10 只读对账为 0 Finding、0 mutation、80/80 发布记录同步，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。
- r09 刷新工具的 7 项定向测试通过，包含旧台账/现时输入漂移拒绝、非目标保护与半写回滚；旧 r08 JSON/Markdown 实测 SHA 仍分别为 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` 和 `9c03b278ed41862f80cee635a60edff94fa8483fb4f27256db4ec429119dd999`。

## 历史矩阵与尚未闭合的门

[658 项旧阻碍矩阵](REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json)的成员集合与 r09 当前 `review` 集合 **658/658 完全相同**，但其中 8 项的正式 MD 路径/SHA 已过时。查询这 8 项的当前文件必须走 r09 和四大索引；旧矩阵只作当时来源、权利与适用性风险证据，不得把旧路径当现行写入前态。旧矩阵曾给出的 `ready_for_formal_activation=0` 是当时结论；今日 8 项窄修订均未建立整文现时适用性、第三方再用许可或正式激活回执，因此不能据路径更新推称全库已激活。

本轮没有新增正式激活、外部发布或向量写入。仍有 **658 项 review**，其中已知 1 项 `review_source_access_mismatches` 继续单独处理；历史原件缺失与当下新来源可得仍须分开记录。后续能安全批量做的是按完整 ID 对尚未通过的内容作来源、权利、隐私和适用性分层；只有某一具体版本的来源、权利、隐私、现时适用性和负责人验收均有证据，才可形成精确目标/现时前态/备份/平台权限绑定的激活或投影事务。不能把覆盖、局部勘误或 r09 导航刷新当作 658 份整篇核验完成。

## 本日追加：OTHER99 外层 27 项逐 ID 实质审查

[冻结选择](OTHER99_OUTER27_SUBSTANTIVE_SELECTION__20260928.json)实算 SHA-256 `fd370decfc6174d4b59a825fc4f43e83cf7dfeb8d81d78eaf5d51ba55ea10792`，从旧 OTHER99 的 `not_individually_reviewed` 层精确取 27 个互斥 `review/internal` 完整 ID。CIO 分为选题 4、商学 7、课程 5、外部资料 11 四组，各有独立报告；[集成报告](OTHER99_OUTER27_INTEGRATED_SUBSTANTIVE_REVIEW__20260928.md)实算 SHA-256 `f9d96c8519a3d04571f0875eb4c31405931f45484b7ca12c9233f6aebc0d7018`。Root 独立复算 27 份现行 MD 和 26 个唯一登记 SOURCE 的 **53/53** 真实指纹，四报告 ID 并集与选择集 **27/27** 相等、无范围外 ID；报告未检出实际邮箱、手机号或私钥值。

- 选题 4：第三方 WAIC 汇编可定位部分历史演讲观点，但不能证明 PAISHU 的栏目、品牌与商用决定。
- 商学 7：派生转写现存而历史 HTML/PDF 原件缺失；质量报告旧 `active` 与现行 `review` 及 PDF 覆盖口径存在需裁冲突，不凭旧正文改正式状态。
- 课程 5：登记 PPTX 指纹与同路径现存文件不一致；登记 PDF 字节仍相符。部分历史课件页位和 PAISHU 扩展稿可用于起草限定修订，但案例、学员资料权利与当前 SOP 适用性未整篇通过。
- 外部 11：李继刚专题只有本地整理稿到 MD 的局部链；ZK 方法只有二次清单/映射，原 ZIP 同版及逐包许可未证。外查仅用公开书目词，未外送本机正文；第三方公开仓库许可证不覆盖本地整理或同名包。

本次从“只有外层分流”推进到上述 **27/27 代表主张的有界来源判断**；旧 Matrix 的当时字段保持历史快照，不冒充已自动回写。27 项整文现时适用、第三方权利、完整隐私放行与 PAISHU 对具体版本的接受仍未合取成立，**可直接正式激活 0/27、可直接向量或外发 0/27**。四报告和集成仅为治理证据；正式 KB、已登记 SOURCE、四索引、r09、状态、访问级别、数据库与向量均未因此改写。下一可执行修订须按具体 ID/命题先取得原件或新一方材料、使用权及适用性证据，再冻结现时目标和影响闭包；不重复把此 27 项计为未做任何实质核查。

## 本日追加：HEALTH8 历史 PDF 与现存登记版次核对

[冻结选择](HEALTH8_PDF_VERSION_SELECTION__20260928.json)真实 SHA-256 为 `5b52023af979ea7b0503f6ae35f713e8983036fcbb13e46dc7274223e765a085`；[集成审查](HEALTH8_PDF_VERSION_INTEGRATED__20260928.md)真实 SHA-256 为 `cf3b27309d0da6a86a0e8be99de23c0798cdb7bae50855bc4b8db6c590f82fb6`。四份家族报告按 3+2+2+1 精确覆盖 **8/8** 个不同的 `review/internal` 完整 ID。Root 独立复算了 8 份现行 MD、8 个历史转写与 5 份现存 PDF 的 **21/21** 个唯一文件指纹；8 条历史 PDF 的精确旧路径均不存在，不能把旧记录 SHA 说成这次重算成功。

现存 5 份 PDF 的页数和代表页可核，但养老 PDF 有交叉引用/后段解析错误，癌症摘要有限制复制的权限，且新旧页数/页位不一致。局部主张相符不证明缺失旧 PDF 与现存 PDF 同一物理版本；统计年份、样本口径、权利和 2026 年适用性均保留限定。本批 **可直接激活 0/8、可直接向量或外发 0/8**，正式 SOURCE/KB、状态、访问级别、r09 与向量未因审查改动。

另定位出与上述 8 ID 对应的 **30 个索引日期字段差异**：资产本地 `KNOWLEDGE_INDEX` 的 `last_verified_at` 6 格及 `review_due_at` 8 格，本地与全局 `VERSION_INDEX` 的 `updated_at` 各 8 格。正式 MD 的 `last_verified_at=null` 不得用来源日期冒充核验日期；`updated_at` 有可核的版本内容日期；但两个 `review_due_at` 日期的排期依据尚未裁定。三份候选索引的精确前态哈希及排除项见集成审查。此 Finding 不改变 **93 active / 658 review / 12 deprecated** 的现行状态，也不把旧矩阵计数变成已完成整文复核。

[六格限定修复回执](HEALTH8_FALSE_VERIFICATION_DATE_INDEX_REPAIR__20260928.md)已将本地 `KNOWLEDGE_INDEX.last_verified_at` 中误入的来源日期改回 `null`。后态反向回构前态真 SHA 完全相符，证明仅 6 格变动；上述 Finding 当前剩余 **24 格**，其中复核截止日 8 格仍需排期依据，本地/全局版本索引的更新日期各 8 格仍需与全局目录、r09 哈希联动的独立事务。此限定修复不等于 8 项的知识有效性复核。

[中国太保官网补证](HEALTH8_JMY_PUBLISHER_PAGE_FOLLOWUP__20260928.md)真 SHA-256 `69d20bd545fdadc1ef9e41975d2c1841d4ae5ba3538eab33434f4c5839f9c68d`，支持三条养老白皮书知识的共同发行方和 2021-10-29 发行活动日期；远端 PDF 当前字节未取到，旧原件同版、后段解析、权利和现时适用仍 hold。

## 本日追加：OTHER72 后续 36 项逐 ID 实质审查

[冻结选择](OTHER72_NEXT36_SELECTION__20260928.json)真 SHA-256 `8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1`，与上述 OTHER27 **零重叠**；[集成报告](OTHER72_NEXT36_INTEGRATED__20260928.md)真 SHA-256 `7def6eb17295ab84250c50f6c8aa2d9777c2bfa00dfa51802f7b17847641fa8a`。CONTENT 11、BUSINESS 10、RESEARCH 11、COURSE 4 四份报告的完整 ID 并集与选择集 **36/36** 相等。Root 独立复算 36 份现行 MD 和 144 个唯一登记 SOURCE，**180/180** 真 SHA 与冻结前态相符；232 个 SOURCE 关联不等于 232 个独立来源。

本轮新增的是按具体源段、页、图、课件行位对代表主张的证据关系或明确不能证明的原因，不是再次计算“有文件”。主要未闭口：旧 `source/kb/metadata.yml` 与 `paishu-global-v2` 的当前读法和新三层四索引/v4 口径冲突；具名作者模仿、未经证实的模型规格与“爆款”承诺需权利和事实裁决；商学质量快照不能证明当前业绩；第三方 WAIC 汇编、李继刚整理稿、ZK 清单不能代替各自一方原件；部分课件原件指纹/旧路径漂移。附件隐私、案例授权、全篇时效和 PAISHU 对具体版本的接受均未合取成立，**可直接激活 0/36、向量或外发 0/36**。余下 OTHER99 的 36 项尚未进入这次逐 ID 实质审查，不能计为通过。

截至此记录，全库正式状态仍为 **93 active、658 review、12 deprecated**；80 份 internal 向量投影未改。家族报告只增加治理证据，未改这些 36 份正式 KB、登记 SOURCE、四索引、r09、访问级别、数据库、向量、Provider、Portable、Live 或 Current。

## 本日追加：OTHER99 剩余 36 项的安全分区与 9 项实审

[选择安全纠偏回执](OTHER72_REMAIN36_SELECTION_SAFETY_CORRECTION__20260928.md)真 SHA-256 `940f4df960dce443897d75bb1f5b87034c177f60aef1d5c4e0f24fed3a5a5369`。初稿误将已有敏感性 hold 的 `public/review` 个人记忆卡纳入候选，Root 在正文审查前拒绝该项；执行者报告此前只做元数据和纯字节 SHA，未解码、输出或派发正文。初稿保留为未接受快照。**唯一有效选择**为 [r02](OTHER72_REMAIN36_SELECTION__r02__20260928.json)，真 SHA-256 `84d0feae8183dc30c331d405dad2f7da53e04d34030a9e20dd4a24e90f05e547`：9 项 `review/internal` 入选，27 项排除（25 confidential 仅元数据、1 public 敏感 hold、1 含工作簿/图片/ZIP 且未完成隐私审查）。

[集成审查](OTHER72_REMAIN36_INTEGRATED__20260928.md)真 SHA-256 `c5925e68d1c98776be2cf8166406a9bbede46b8efc0a2e1b56f8735095a1b9d6`，WRITING 2、BUSINESS 4、RUNTIME 3 三报告的 9/9 完整 ID 与 r02 精确相同，且与先前 27+36 零重叠。Root 独立核 OTHER99 的 99 项集合被 **27+36+9 已有界实审、27 安全排除** 精确分区，并复算本批 9 份 MD +12 个唯一登记 SOURCE 的 **21/21** 指纹。海明威稿只能证本地编纂血缘；客户空白模板的 AI 处理选项未勾选；企业数据、法规、健康投资试点和岗位提效倍数缺一方/实测；V5.8 与旧电商 hub 只能作历史导航。9 项均未达到正式修订落地、激活或外发条件，**0/9**。

OTHER99 现在有 **72/99 项完成代表主张级有界审查**；另 27 项只完成安全分区，不能算内容核验，更不能算正式激活。全库仍为 **93 active / 658 review / 12 deprecated**，向量 enabled 80；各阶段证据不替代整文现时适用、权利、隐私和 PAISHU 对具体版本的正式接受。下一可安全工作须优先处理已发现的旧读取协议/具名模仿等可定位冲突与索引剩余 24 格，以及对排除项分别设计本地密级/隐私门；不在本控制页静默改密级、状态、数据库或向量。

## 本日追加：健康区下一批一方新版排重结果

[健康一方候选选择](HEALTH_NEXT_FIRST_PARTY_SELECTION__20260928.json)真 SHA-256 `f1425e07602a53ed07b7347ebbe150ddf9d532d2f389178b4e86d6c278263079`，[0 候选集成回执](HEALTH_NEXT_FIRST_PARTY_INTEGRATED__20260928.md)真 SHA-256 `568ad9c00d80082d4ad70582879340dac66681240467faad0f143420b50c086e`。从 559 条健康 `review` 中排除本日 HEALTH8 的 8 个完整 ID 后，本轮只做 **5 个优先一方官网探针**，没有穷举其余 551 项。四个 URL/代表主张已在旧专项按同一 ID 审过；第五个 2025 中国社会保障学会报告虽有官方页，却不是 2021 艾瑞报告的同版或明确替代。Root 独立复算这 5 项的现行 MD、登记 SOURCE 与旧专项共 **15/15** 唯一路径真 SHA 一致；[中国社会保障学会原页](https://www.caoss.org.cn/news/html?id=16214)的机构与 2025 作品身份也已复核。

因此该**有界探针**新增可入选 ID 为 0，没有伪造新版 PDF 页数、旧件 SHA 或把重复官网核对计作新增治理进度。这不是“健康 559 项均无法继续”的全库结论。下一次只有具明确未审的一方机构/系列与适用主张，才启动新健康批次；否则优先处理已定位的正式知识冲突与治理字段漂移。

## 本日纠偏：从“报告计数”回到正式知识正文

任务偏移审查确认：前述 80 个互异 ID 的审查大多停在代表主张与来源边界，不能把报告数量当作 658 份整文治理完成。为回到用户要求的 Markdown 正文整理，本轮把 `KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4` 的长篇原稿直贴版整理为[当前 v1.2 正式知识 MD](../../50-方法论与交付层/51-方法论与已验证规律/ai-enterprise-decision-cognition/10_知识文档_KB/AI时代的企业决策与认知升级-aa38ab8352f4__20260928.md)：保留 PAISHU 方法判断、适用步骤及来源映射，把微软等第三方数字与因果归入未核证历史叙述；原稿 SOURCE 与旧 v1.0/v1.1 版本不删不改。新 MD 真 SHA-256 `14a3b6c8882dbe7c5c30f5a88ef27621f1fff1f6b5e27361339c31bcf5cfcd10`。

写前 `apply_markdown_review_revision_batch.py` dry-run 通过，限定 1 个 ID、7 个派生导航目标；写后[全库 r10](FULL_CORPUS_DISPOSITION_LEDGER__r10__20260928.json)通过同参数 `--verify-existing`。r09→r10 仅此 ID 的当前路径和 MD SHA 改变，其余 **762/762** 记录逐字段不变；`source_ids`、`source_ref`、`review/internal/pending_review`、访问级别与全库 93/658/12 均不变。正式版本数由 790 增至 **791**，SOURCE 仍 853，索引仍 320；`last_verified_at=null`，未激活、未写向量。Markdown-first 与知识 Skill 验证均 0 error；G10 只读 0 Finding、0 mutation、80/80 已发布投影同步。历史 r09 不再提供本 ID 的当前文件路径。

换版工具最初的 r10 dry-run 被旧 r05→r06 专用血缘门拒绝；Root 把该门精确限制为原迁移版本 `(5,6)`，保留原门的负例，聚焦 42 项测试全通过后才重新 dry-run 与发布 r10。这是工具边界修复，不是给其他状态/密级/来源改动开口。旧读取协议的正式修订仍需要把已登记的新标准加入该知识的 source_ids，现有换版工具禁止静默增加来源；此目标保留待单独受控事务，不以无源正文覆盖。

## 本日追加：AI 读取协议现行路径纠偏

已将 `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17` 的旧 `metadata.yml/governance.md/kb/*.md/source/*` 标准读法，修订为三层、四索引、当前正式 MD 与登记 SOURCE 的[待复核 v1.1 正文](../../90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture/10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260928.md)。旧 v1.0 原字节保留。旧“扁平召回—分层确认—精准回源”的有效方法保留；正文内旧 `active` 自述不再冒充正式状态。

新版本按精确前态清单 `AI_READING_PROTOCOL_REVISION_PRESTATE__20260928.json` 受控换版，只将同资产已登记且真 SHA 相符的 `SRC-20260924-001-01`、`SRC-20260924-001-02` 加入该知识的 `source_ids`，并在本地 SOURCE_INDEX 补关联。原件字节、稳定 ID、`review/internal/pending_review`、`last_verified_at=null`、其余 762 条台账记录、80 份已发布向量均未改变。r10→r11 `--verify-existing` 通过；正式 Markdown 版本数由 791 增至 **792**，SOURCE 仍 853、索引仍 320、状态仍 **93 active / 658 review / 12 deprecated**。

Markdown-first 与知识 Skill 闭环验证均 0 error；G10 本地和 Agent-owned 只读审计均为 0 Finding、0 mutation、80/80 已发布投影同步，摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。本次仅纠正一份正式知识及其导航，不代表 658 项整文复核完成，也不授予激活、外送 Provider、向量写入或 Portable/Live/Current 修改。已知 1 项来源密级差异、健康区 24 格日期索引问题及其他待复核内容继续保留。

## 本日追加：15 份正式 Markdown 限定合批换版

以 r11 真 SHA `e51f82ee8a9bcb1a3770185f8c772cc1109f4fd515fff2a9266f47c9128b6153` 为前态，CIO Primary 与三名只读执行者对互斥范围完成证据核对，Root 验收后统一写入：`paishu-business-methodology` 7 份、`ai-self-media-workflow-corpus` 8 份，均为 `review/pending_review/internal`。15 份旧 MD 与 103 个去重登记 SOURCE 的真 SHA 匹配，SOURCE 原字节不变；`REVIEW_WORDING_BATCH15_PRESTATE__20260928.json` 真 SHA `658593d098d57662f8ec3afae7ee20e6dd693b64e2d331487e137962bece24bf` 绑定了 15 个旧/新 MD、来源、两资产四索引及全局导航。

商学 7 份把“非当前登记候选”纠为“当前登记版本但未激活”；质量报告另纠正“仅保存哈希摘要”和“active 可检索”与已登记 940 段 JSONL、正式 review 的冲突。自媒体 8 份不再把未登记的一方规则材料写成现成入口；营销篇纠正两份来源的题名关系，爆款拆解篇撤下无来源支持的固定 3–10 样本阈值，小红书分析篇明确分位数/时间切分是研究设计而非已验证预测。独特方法、历史记录和源 ID 保留；修订不证明全文事实、权利或适用性通过。

受控换版 dry-run 与 apply 都精确修改两资产当前版本及索引；[r12](FULL_CORPUS_DISPOSITION_LEDGER__r12__20260928.json) `--verify-existing` 复算 **15 个 ID 路径/MD SHA 改变、748 条逐字段不变**。正式 Markdown 版本数 792→**807**，SOURCE 853、索引 320、状态 93 active / 658 review / 12 deprecated 不变。Markdown-first、知识 Skill 与 G10 复验均通过，G10 仍为 0 Finding / 0 mutation / 80/80 同步；本轮没有向量或 Provider 写入。

## 本日追加：HEALTH8 两级版本日期 16 格纠错

按冻结的 HEALTH8 8 个完整 ID 和 8 份正式 MD 的真指纹，仅把资产本地与全局 `VERSION_INDEX.updated_at` 各 8 格由 `2026-09-17` 校正为正式 MD 已有的 `2026-09-22`，并确定性重编全局 `catalog.json`。`repair_health8_version_dates.py` 的 dry-run / apply 均只报告这 **3 个派生文件、16 格**；正式 MD、SOURCE、KNOWLEDGE_INDEX、知识状态、访问级别及向量未改。[r13](FULL_CORPUS_DISPOSITION_LEDGER__r13__20260928.json) 仅刷新两个全局输入指纹，**763/763 条知识记录逐字段不变**。

原 24 格未决差异现余 **8 个本地 `review_due_at`**：资产索引为 2026-09-22，正式 MD 与全局知识索引为 2026-09-17；没有经 PAISHU 确认的下一复核日排期回执，故不凭日期先后裁断。另有 1 项来源访问级别差异、其他待复核项与第三方权利问题；全库仍非闭环，不把本日 15 份文字纠错或索引纠错当成 658 份有效性复核。

## 本日追加：28 份 internal 当前版本误述第二波合批

Root 从 r13 当前记录中筛出 **28 个** `review/internal` 完整 ID：其当前正式 MD 中两句固定的“non-current review candidate / do not treat as current in registered corpus”各出现一次。CIO Primary 将 20/30/50/60 与 70/90 区分派两名只读执行者，逐项核对现行 MD、资产四索引、登记 SOURCE 的路径/真实指纹与访问级别，并检查同日目标路径无占用。两区 28/28 均无“并非当前登记版本”的语义例外；此前 15 个已换版 ID 未重入，**24 个 confidential 和 1 个 public** 候选排除在此 internal 事务之外。

`REVIEW_WORDING_BATCH28_PRESTATE__20260928.json` 真实 SHA-256 `2cb06fa94bc56d2d6ddfd6bb6c06dc45b094a6e8341381913fe0cf91dab8034a` 绑定了 28 个旧/新 MD、55 个去重来源、16 个资产的索引及全局目录。仅把两句治理口径纠为“该稳定 ID 的当前登记版本，但状态仍 `review/pending_review/internal`，不得用于活动检索、外发或向量”；核心正文、已登记 SOURCE、`source_ids/source_ref`、知识状态、密级、`last_verified_at` 与既有 80 份投影不变。受控换版 dry-run/apply 均通过，[r14](FULL_CORPUS_DISPOSITION_LEDGER__r14__20260928.json) `--verify-existing` 复算 **28 个 ID 的现行路径和 MD SHA 改变，其余 735/735 条逐字段不变**。

当前正式 Markdown 版本总数为 **835**，SOURCE 853、索引 320、稳定 ID 763；状态仍 **93 active / 658 review / 12 deprecated**。全库 Markdown-first、知识 Skill、G10 验收均通过，G10 0 Finding / 0 mutation / 80/80 发布投影同步；63 项聚焦测试通过。当前 review 版本中的上述固定旧模板句已无 internal 命中，剩余 **25 项=24 confidential+1 public** 须分别守住敏感级别与许可，不可把此次 internal 工具参数套用其正文。另 8 格复核截止日、1 项来源密级差异及大量整文事实/权利/现时适用性复核仍未闭合，不能把 43 份文字修正当作 658 份有效性复核。

## 本日追加：24 份 confidential 本地限定措辞换版

在 r14 真 SHA `865bb62dd445e743113e039fbdc8a41a1983b30d75b9c1fa4cf82b7faeaf88a4` 前态下，从 25 份 `review/confidential` 中仅选择两句固定旧模板各出现一次的 **24 个互异 ID**；另外 1 份不匹配模板，不纳入。24 份旧 MD 与 29 个去重登记 SOURCE 的实算 SHA 均相符，来源索引 37 次关联均声明 confidential。精确前态[清单](CONFIDENTIAL_REVIEW_WORDING_BATCH24_PRESTATE__20260928.json)真 SHA `b03917e5723bcc66a75134a3417e90684c4c515b1b6fdab546628d99ceb48484`；受控事务 dry-run 和 apply 均通过。

新版本只将“非当前登记候选”改为“该 ID 当前登记版本，但仍为 review/pending_review/confidential，限本地授权复核、不得外送 Provider/向量/Runtime”。未更新 `last_verified_at`，未变更核心知识、`source_ids/source_ref`、密级或状态，也未外送 confidential 正文。[r15](FULL_CORPUS_DISPOSITION_LEDGER__r15__20260928.json) 的 `--verify-existing` 精确复算 **24 项当前路径和 MD SHA 改变、其余 739/739 条逐字段不变**。正式 Markdown 版本总数由 835 增至 **859**；SOURCE 853、索引 320、状态 **93 active / 658 review / 12 deprecated**、向量 enabled 80 不变。66 项聚焦回归通过；Markdown-first 全库为 80 资产、853 SOURCE、859 正式 MD、320 索引、0 错误；知识 Skill 闭环 `ok=true`；在线只读 G10 为 0 Finding、0 mutation、80/80 投影同步，摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。剩余 1 份 `public/review` 敏感候选继续单独 hold；本批措辞修正不是 24 份的整文事实、权利、隐私或现时适用性验收。

## 本日追加：健康短转写 12 项的实质复核与正文整理

从健康 r23 的未审集合中按完整 ID 排重，冻结[12-ID 清单](HEALTH_R24_SHORT12_SELECTION__20260928.json)，真 SHA-256 `184d19c3ac8c3fbfdf6d925f2c9126f0106633caff4558b8978e873216cdf910`。12/12 当时现行 MD 与 12/12 登记 SOURCE 实算指纹匹配；但原 PDF/JPG/DOCX 的旧字节未重新取得。[逐 ID 集成证据](HEALTH_R24_SHORT12_INTEGRATED__20260928.md)按实际源行位区分：7 项仅能整理有限的历史材料描述，5 项单页 OCR 不能提供可靠命题。两份西王食品条目的现存转写高度相似，旧 PDF 指纹不同且原件缺失，不能判定原 PDF 同版或合并来源。

本次并非只新增审查报告：12 份旧“完整转换文本”直贴版已形成正式 v1.1 Markdown，分别保留有限历史陈述或明确“无可靠命题”的 hold 边界；旧版及登记 SOURCE 原字节保留。受控[前态清单](HEALTH_R24_SHORT12_REVISION_PRESTATE__20260928.json)真 SHA `fbd363f2b1b2725a25329545d8b61c4ab04062d7c5342dfd95ea9480da0dc226`，写前 dry-run 和写后 [r16](FULL_CORPUS_DISPOSITION_LEDGER__r16__20260928.json) 的 `--verify-existing` 通过：仅这 12 项当前路径/MD SHA 改变，其余 **751/751** 记录逐字段不变。全库正式 Markdown 版本 **871**、SOURCE 853、索引 320；68 项聚焦测试、Markdown-first、知识 Skill 与在线只读 G10 均通过，G10 仍为 0 Finding / 0 mutation / 80/80 同步。

12 项仍全部 `review/internal/pending_review`、`last_verified_at=null`，不把 2021/2017 的数据、课程转述、证券研报预测当成 2026 年事实、医疗/养老金/投资建议。健康 r23 是历史快照，其本 12 项旧路径不可当写入前态；后续选批必须把本清单 12 个完整 ID 排除，当前导航读 r16 与四索引。全库仍 **93 active / 658 review / 12 deprecated**，没有向量或外部发布；这批正文整理不等于整文适用性和权利验收。

## 本日追加：25 份同文转写的分层核版与正式知识换版

从健康 r23 的未审候选中排除其既有 378 个 ID、HEALTH8 的 8 个 ID 和上一批 12 个 ID，再按登记转写正文等值组冻结[12 组 25-ID 选择](HEALTH_R25_DUPLICATE_TRANSCRIPTION_SELECTION__20260928.json)，真 SHA `c3e70f2be6ea37024d13c01fbe476076b76ccda2daecdb52e33d74e77658217d`。Root 与 CIO 分区只读审查均复算：25/25 当前 MD 与登记 SOURCE 真指纹匹配；各组转写正文相同，但 **12/12 组历史原 PDF 登记指纹均不相同且原件缺失**。这不是可以合并、去重删除或算作独立佐证的 12 份报告。

[逐组集成证据](HEALTH_R25_DUPLICATE25_INTEGRATED__20260928.md)定位了 2011–2021 年的券商、IBM、养老资料的有限历史语境，分开处理 G09“阿里健康/国泰君安”归属冲突、G11 京东/AgeClub 多方归属冲突以及 G07 缺发行日期与机构。25 份正式 Markdown 已换为 v1.1：23 份历史材料卡，2 份仅书目/来源 hold 卡；原转写、旧版和 SOURCE 不删不改。受控[前态清单](HEALTH_R25_DUPLICATE25_REVISION_PRESTATE__20260928.json)真 SHA `aa220d2a961153eda2fcf52c571bcee308dd8dcc8436100cb8029138f4a97e05`；[r17](FULL_CORPUS_DISPOSITION_LEDGER__r17__20260928.json)复算仅这 25 项当前路径/MD SHA 改变，且 G11 的 3 项第三方营销插入标记由 true 改 false，其余 **738/738** 条逐字段不变。当前风险标记 74→**71**，正式 Markdown 871→**896**；SOURCE 853、索引 320、正式状态 **93 active / 658 review / 12 deprecated**、向量 enabled 80 均不变。

70 项聚焦测试、Markdown-first、知识 Skill 与在线只读 G10 均通过；G10 仍 0 Finding / 0 mutation / 80/80 已发布投影一致。25 份新摘要不含登记转写中的邮箱、手机号或原始长文；版权、外发许可、原 PDF 同版与整文现时适用仍 hold。健康 r23 和 r16 本 25 项的旧路径不再作当前导航，下次选批按完整 ID 排除此选择清单；本轮不宣称全库闭环或 25 项激活。

后续健康选批按集合去重：r23 既有普通排除集 378 个 ID，HEALTH8 在其外另有 5 个，R24 另有 12 个，R25 另有 25 个；559 项中按此排除口径尚有 **139 个 ID**。这个数不是“139 份独立可激活报告”，也不把 r23 的历史覆盖字段自动回写为整文通过。下一批仍从当前 r17 与真实 SOURCE 指纹起步。

## 本日追加：658 项完整单队列与一次性机械验收

以 r17 真 SHA `710858cbf157278b4f3eeafc4e31728d1a6d91eaf0b9dca61ee567a1df03c50c` 为唯一现行前态，现已生成[658 项完整机器队列](REVIEW658_SINGLE_PASS_TASK_QUEUE__20260928.json)（真 SHA `864aa814aa9eab11e4d34957a003da0f25a2eafb9283769866b06f2a33c75b18`）及[阅读版](REVIEW658_SINGLE_PASS_TASK_QUEUE__20260928.md)（真 SHA `4c55b4bf50865d809db4a4c2cf71af53dd8dcdcd15018eb01db5393c6565cfe6`）。队列将当前 658/658 个 `review` 完整 ID 一次纳入，依 r17 现行路径实算 658/658 份正式 MD 的 SHA，依现行 SOURCE_INDEX 实算 1,038 次来源关联、796 个去重登记来源文件的真实 SHA，均相符；旧 658 矩阵只作历史风险证据，不再提供当前写入前态。健康区 420 项已有界选批、139 项仍未入选；其他区 72 项已有界代表主张审查、27 项处于安全排除门。r17 的 1 项来源访问级别风险标记保留；当前 SOURCE_INDEX 表层字段直比未发现差异，两种口径不互相抵销，待进一步来源级裁定。

同一前台验收已运行队列生成器 `--verify`、全库 Markdown-first 和知识 Skill：80 资产、853 登记 SOURCE、896 正式 MD、320 索引、`errors=[]`；在线 G10 只读对账 `ok=true`、0 Finding、0 mutation、80/80 活动发布记录同步，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。这些机器验收不证明 658 项的整文现时适用、原件同版、第三方再用权利、隐私放行或负责人接受。正式状态仍为 **93 active / 658 review / 12 deprecated**，向量 enabled **80**；直接可激活或新投影为 **0**。8 格复核日分歧和来源风险标记不得凭自动日期/字节检查静默修正；继续按队列上的全部 ID 处理，不能再把小批次覆盖数当作全库闭环数。

## 本日追加：658 队列既有证据层排重纠正

上一节 r01 队列的 **139** 只表示未进入所列 420 项“代表主张/适用范围选批并集”，**不得读成 139 项从未审查**。对 r01 真 SHA `864aa814aa9eab11e4d34957a003da0f25a2eafb9283769866b06f2a33c75b18`、家族181来源分流 r03 和书目 r04、115身份初筛、54家族裁定、38首方书目与 U7/L12 的真实指纹重新按完整 ID 对账后，这 139 项 **139/139** 均已有家族181来源/书目层记录；其中 **96** 在115项身份初筛内，另 **43** 至少在其他窄审层。`047A28960710` 还已有本地现存一方 PDF 与正式 v1.1 历史调查摘要，不能再按“所有原件均缺”重复开工。上述既有证据仍不构成 139 项整文现时适用或权利验收。

以[现行队列 r02 JSON](REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.json)（真 SHA `4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd`）及[阅读版](REVIEW658_SINGLE_PASS_TASK_QUEUE__r02__20260928.md)（真 SHA `d1d314e09064e24e1164326c6a91fe9bf1c4874313bc1cd11aaa8cfe78bd785e`）取代 r01 的**覆盖解释**；r01 保留为当时快照。r02 保留 658/658 ID 和 r17 的现行 MD/SOURCE 前态，逐 ID 加入既有证据层与本地下一动作，避免重复把书目/身份审查当作尚未开始。原 420 项与 139 项的区别是“特定主张选批”而不是“做过工作／没做工作”。

按现行 r02、本地登记来源与活动发布清单的只读交集核对，31 项健康 `sensitive_stop`、27 项其他区安全排除，以及单独的签到资料来源权限风险共 **59 个互异 ID**，均为 review，**59/59 不在**真 SHA `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` 的 80 项活动向量清单。31 项健康敏感停读的登记 SOURCE frontmatter 与现行来源索引/知识的表层 access 均为 internal，但有独立隐私/权利停读信号，不能因此放行。签到资料原 SOURCE frontmatter 明示 `restricted` 与 `blocked_sensitive_source`，而正式知识和派生 SOURCE_INDEX 仍为 internal；旧权限纠偏计划前态已漂移，不能直接执行。未修改任何正式状态、访问级别、来源、向量或 Provider。

## 本日追加：全 658 份正文的格式质量信号

在 r02 队列真 SHA `4b9c346bd8fefec5d9f2a0d383fb2c9c9c1a42a22e86b4440457424106743fcd` 下，[全库格式质量机器审计](REVIEW658_CORE_FORMAT_AUDIT__20260928.json)真 SHA `7e4e4621a7bb9a63217bd894d7300ef1ae784eecc4257b322a744adab4527c95`、[阅读版](REVIEW658_CORE_FORMAT_AUDIT__20260928.md)真 SHA `25313b60e3be2fdb5acace2729d75741954437988db040a1947e23692d8dbb55`。对 **59** 个已知隐私、保密、附件或来源权限风险 ID 不读正文；其余 **599** 份 review 当前正式 MD 在真 SHA 相符后仅检查 `## Core knowledge` 开头结构：**491** 份（健康 488、其他 3）直接出现原来源 YAML `---` / `title:` 前缀，**108** 份未命中该固定前缀。该信号证明正式知识正文中仍有大规模“源转写直贴”格式质量债；108 份未命中者也不能据此判为整文整理通过。结构 validator 的 0 error 与知识组织质量是不同验收层。

源文件和旧版不动；不能因为前缀命中就批量删正文、凭标题生成结论，或把 491 份一律视为已复核。后续修订应按 r02 的逐 ID 既有书目/身份层复用证据，再对当前要保留的独特命题、日期、范围、权利与敏感内容逐文档做受控 Markdown 换版；无法确认的命题只能明确 hold。此处没有激活、密级变更、SOURCE 删除、向量或 Provider 写入。

8 个 HEALTH8 ID 的本地 KNOWLEDGE_INDEX `review_due_at` 仍为 `2026-09-22`，当前正式 MD 为 `2026-09-17`；两者都已过期，但“已过期”只说明待复核，没有 PAISHU 确认的下一次排期，不能静默选其中一个。签到资料 `KB-71-HEALTH-REPORT-78828578DD37` 的 SOURCE frontmatter 仍为 `restricted/blocked_sensitive_source`，正式知识与两层 SOURCE_INDEX 仍为 internal；其旧 R02 纠偏计划 6 项中 5 项前态已漂移，不能直接套用。该 ID 维持 review、未在活动发布清单；任何密级修正须以当前精确目标、版本/索引影响及平台权限重新绑定，不用本报告自我授权。

## 本日追加：66 份有限历史知识的受控正式换版

从[491 项只读分流](review658-semantic-triage/REVIEW658_DIRECT_PREFIX_SEMANTIC_TRIAGE__20260928.json)真 SHA `97a03a89240318e76f524418e225d054986845d335ea2e38f8c40cec9f188f0d` 中，仅选 66 项有真实 SOURCE 行位且未触发本轮接触模式的完整 ID；其余 425 项未被误标为语义核验。66 项中 65 项只形成一条有限历史陈述或作者判断，1 项只对模板占位片段提出 `no_retain`，不删除整份知识或 SOURCE。Root 复算 66/66 当前旧 MD、登记 SOURCE 真 SHA 与原文行位，三个分区各抽读两条。整文现时适用、再用权、隐私及 PAISHU 对当前版的正式接受均未因此成立。

[精确前态清单](REVIEW658_LIMITED66_REVISION_PRESTATE__20260928.json)真 SHA `8cda8aa47a38624029fbced93b4db62ed9d044d5aacf1e110da43538a492eb46` 绑定 66 旧/新 MD、67 个唯一登记 SOURCE 与资产四索引和全局派生目标；受控引擎 dry-run / apply 均通过。66 份新 v1.1 当前 MD 不复制原转写全文，旧版与登记 SOURCE 原字节保留，`knowledge_id/source_ids/source_ref`、`review/internal/pending_review`、`last_verified_at=null` 不变。全库 [r18](FULL_CORPUS_DISPOSITION_LEDGER__r18__20260928.json) `--verify-existing` 复算仅 66 项现行路径/MD SHA 改变，其余 **697/697** 记录逐字段不变；13 项当前知识摘要不再含旧版第三方插入，当前插入风险标记 **71→58**，镜像水印信号 **8→4**，正式 MD 版本 **896→962**，SOURCE **853**、索引 **320**、93 active / 658 review / 12 deprecated 和向量 enabled **80** 不变。

当前唯一任务队列换为[r03 JSON](REVIEW658_SINGLE_PASS_TASK_QUEUE__r03__20260928.json)，真 SHA `7d6476e77e670058344e1e08490941756c4a58467692977ec7af625c975bb8bf`；旧 r02 的 66 个路径已是历史前态。[现行格式审计 r02](REVIEW658_CORE_FORMAT_AUDIT__r02__20260928.json)真 SHA `29a2c0b5cc362b5771cda50253357dd748051d058d394bac1a942fe4327c5cf0`，实算直接来源 YAML 前缀 **491→425**；59 个既有安全 hold 仍不读正文，其他 174 项不命中该固定前缀并不等于整文通过。Markdown-first 80 资产/853 SOURCE/962 正式 MD/320 索引、0 error；知识 Skill 闭环通过；在线只读 G10 为 0 Finding、0 mutation、80/80 发布投影同步。1 项来源访问级别冲突和 8 格复核日分歧未改，425 项仍须按来源命题继续整理，不能据本批格式换版宣称全库激活。

<!-- PAISHU_META created_at=2026-09-28 updated_at=2026-09-28T23:47:08+08:00 last_verified_at=2026-09-28T23:47:08+08:00 authority_scope=project-governance-control source_hash=sha256:1e45077edcd2b77f36bec12db7fc6633387c9ab0387d9393beb965bf44162c7c freshness_status=current supersedes=FULL_LIBRARY_CLOSURE_CONTROL__20260927.md superseded_by=none -->
