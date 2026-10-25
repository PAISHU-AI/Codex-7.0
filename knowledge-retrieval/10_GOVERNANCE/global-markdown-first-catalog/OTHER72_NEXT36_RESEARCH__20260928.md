# OTHER72 Next36：RESEARCH 家族 11 项实质复审

- 审查日：2026-09-28（Asia/Shanghai）；唯一写入为本报告，`mutation_authority=false`。只覆盖下列 11 个完整 knowledge ID，不外推到同资产其他文档。
- 冻结选择 `OTHER72_NEXT36_SELECTION__20260928.json` 真 SHA-256：`8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1`；现行 r09 真 SHA-256：`a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` 真 SHA-256：`2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。三者前态一致，11 项 r09 均为 `review/review_other`。
- 检索范围：只查这 11 项所在五个资产的四索引、11 份现行正式 Markdown、18 个去重登记 SOURCE；共享来源按每 ID 绑定复用。11 份正式 MD 和 18 个 SOURCE 的本轮 SHA-256 均等于冻结选择，五资产共 20 个四索引文件的真 SHA-256 均等于旧 Matrix 登记指纹。上述只是字节/导航门，不是语义验收。全部 11 份正式 MD 为 `review/pending_review/internal`，`source_date=null`、`last_verified_at=null`、`review_due_at=2026-09-17`；过期仅表示待复核。
- 隐私预筛：对本批可读文本 SOURCE/MD 本机仅做邮箱、绝对家目录、账号标识、凭据词形筛查；命中的是路径/术语等线索，不据此判定泄密或隐私放行。未把正文、路径、人名、内部事实发往外部服务；本轮没有外网查询。PDF 只在本机按选定页读取，未复制全文到报告。

## 来源指纹账（每个 ID 在下文指向其实际登记集合）

| 简称 | asset / 登记 SOURCE ID | 现存登记文件 | 本轮实算 SHA-256 与证据角色 |
| --- | --- | --- | --- |
| W1 | WAIC / `SRC-20260917-001-01` | `2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` | `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`；230 页第三方汇编，不是逐人签发原稿 |
| W2 | WAIC / `SRC-20260917-001-02` | `source-note.md` | `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c`；来源说明，不是第二份独立演讲 |
| B1 | 第二大脑 / `SRC-20260917-001-01` | `public-source-index.md` | `b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300`；Forte Labs/出版社公开链接的本地摘录索引 |
| B2 | 第二大脑 / `SRC-20260917-001-02` | `source-manifest.yml` | `728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12`；2026-07-29 范围、版权与 PAISHU 综合声明，网页内容未按页保存 |
| B3 | 第二大脑 / `SRC-20260921-002` | `forte-labs-concept-verification.md` | `6dcd5eb2ba47b603722e0b85180e4fc88fa4ec1f3b44e742d234d65758acb860`；2026-09-21 的限定术语核验回执 |
| B4 | 第二大脑 / `SRC-20260924-001-01` | `markdown-first-knowledge-ingestion-standard.md` | `ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551`；现行三层/四索引标准的登记快照 |
| L1–L5 | 李继刚体系 / `SRC-20260917-001-01` 至 `-05` | `提示词技巧深度剖析.md`、`提示词知识体系框架.md`、`提示词逻辑体系剖析.md`、`提示词道与术知识体系.md`、`提示词风格分析.md` | 依次 `b1d3399aa8ab5245935b555434b67ce7c21fd190b51819f418bc15d0fc64f759`、`ad75054c02cb7418cbb598220ddfddee7cfa8321f6a636ad406c8f2389946c81`、`2cd3e770ff074a5b8b03d83e59999a22fb63daa71393854733ca7c8c4b91ae35`、`20e6829c9536291d4dcb51d8e174113b1ce05ddd294e9ae7ccd32645826e005d`、`e868c4e07a3ad5b7a4be18550fc27d2595081b42c5fd0eacc623a1838e478aa2`；项目内提炼稿，非作者原始作品证明 |
| Z1–Z4 | ZK intake / `SRC-20260917-001-0001` 至 `-0004` | `source-inventory.json`、`source-index.md`、`parser-quality-report.json`、`source-to-method-map.json` | 依次 `26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55`、`83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef`、`a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55`、`59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1`；88 包汇总/映射/质量信号，不是登记的原 ZIP 逐成员字节 |
| K1 | 知识库架构 / `SRC-20260917-001-01` | `source-reference.md` | `6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9`；2026-07-29 旧布局和旧向量名说明 |
| K2–K3 | 知识库架构 / `SRC-20260924-001-01`、`-02` | `README.md`、`markdown-first-knowledge-ingestion-standard.md` | `13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658`、`ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551`；2026-09-24 的项目知识根及 Markdown-first 标准快照 |

上表的 SHA 均对实际路径重新计算；L1–L5、Z1–Z4、K2–K3 的简称仅在本报告内使用。SOURCE 中的链接、书目或脚本声明不因被登记而获得更高权威。七类处置的词汇是 `add / supplement / replace / coexist / conflict / no_retain / unknown`；已有 ID 不需 `add`，`no_retain` 也不是删除。各项候选是语义判断，正式修订仍须单独绑定当前字节与 owner 接受。

## 逐 ID 语义对照与处置

### 1. `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E`

- 当前 MD：`00-index-90dd1b44b31e__20260925.md`，真 SHA-256 `e23640bc3129af4a10296d1baab9c8b23bea534340f6acf8f9ce6fbc977c35d9`；登记 SOURCE W1、W2，真实 SHA 见上表。版本 1.1，前版在 VERSION_INDEX 明列；源 PDF 文件页序非印刷页码。
- 代表主张：索引把“智能体由信息提供走向任务执行”作为 PAISHU 工作定义的主题证据。W1 物理第 219 页“二十一、其他论坛（一）”将该转向归于林松涛/腾讯演讲核心观点；第 223 页又将“能想→能干”归于刘韧磊/网易有道。两段只证明第三方汇编这样归纳讲者观点，**没有共同定义“工具调用/闭环”的全部要件**，更不证明 WAIC 官方词典或产业总体效果。W1 第 1 页署“华信咨询设计研究院有限公司整理，2026 年 7 月”；W2 同称第三方整理稿。
- 日期/范围：2026-07 的选定演讲样本和 2026-09-25 内部索引，不代表对 230 页全量编码或 2026-09-28 整个产业现况。权利/隐私：演讲者姓名及第三方链接可作内部定位；完整演讲转载、逐字引语、课程化及第三方整理稿再加工权利未由 W1/W2 授予，未外发内部路径/正文。
- 七类处置候选：`coexist` 不同讲者主张与 PAISHU 综合定义；若取得各讲者一方来源，可逐定义 `supplement`。未获一方原文和授权的定义细节为 `unknown`，不能 `replace` 为官方标准；未发现全篇 `no_retain` 或同范围已证 `conflict`。
- 结论：允许内部导航候选，**正式修订可起草逐定义“讲者原话/综合定义”两层证据表；激活 hold**。最小下一证据是对应讲者一方原稿/发布页、日期、逐定义范围与引述许可、PAISHU 当前适用签核。

### 2. `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83`

- 当前 MD：`02-industry-cards-3268091d5a83__20260925.md`，真 SHA-256 `9d32c30dcdb01dfe8b82a3889204aa3df3a62c95aeff60917268eb3e1bd2e279`；登记 SOURCE W1、W2，真实 SHA 见上表。版本 1.1 的八卡均仍在 review。
- 代表主张：C01 的“企业专属数据/隐性知识被强调”可定位到 W1 物理第 215 页 `Enterprise AGI` 论坛中汇编归韩歆毅/蚂蚁集团的摘要；它是企业演讲主张，不证明因果意义的生产力提升。C06 医疗 AI 卡在 W1 物理第 221 页可定位到汇编归京东健康王国鑫的产品自述及“超 140 科室/百万级病案”评测说法；W1 没附该评测的设计、基准、结果和原始论文，故不能由 PDF 页存在推定临床可靠性。W2 只证明第三方整理血缘。
- 日期/范围：2026-07 大会汇编的行业线索，不是采购、医疗、投资或招聘现时证据。权利/隐私：讲者和企业公开身份不能替代汇编转载许可；医疗评测可能涉及临床数据来源和患者隐私，但本轮未见原始数据处理授权，绝不输出病例。
- 七类处置候选：保留 C01–C08 为不同讲者/行业的 `coexist` 导航；一方材料、实测或监管证据取得后逐卡 `supplement`。C06 临床效果、C02 投资拐点、C05 个人入口、C07 十年招聘预测均为 `unknown/hold`；无可证 `replace` 或整篇 `no_retain`，也不能把讲者观点与行业共识混作已裁定的 `conflict`。
- 结论：可准备逐卡修订表，**激活和外部行业判断 hold**。下一证据是各卡一方原稿、指标/效果原始研究、具体日期、第三方汇编使用许可及医疗/投资专业审核。

### 3. `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-03-PARA-PAISHU-ADAPTATION-605A3AF39BAC`

- 当前 MD：`03-para-paishu-adaptation-605a3af39bac__20260917.md`，真 SHA-256 `3b9510786a390de87a41c5acae073b9f88dcfd709c68f21dc3aa348185cfd3b5`；登记 SOURCE B1、B2，真实 SHA 见上表。版本 1.0，2026-07-29 方法整理机械迁入。
- 代表主张：`PARA 原则` 段把 Projects/Areas/Resources/Archives 解释为按行动关系组织；B1 的 `src-004` 行确记 Forte Labs PARA 公开文章及四类、行动导向范围，B2 亦把该网页列入 2026-07-29 摘录。`PAISHU 映射表` 把 Projects 映射为 Codex 当前任务等，则是项目综合；B1/B2 未逐条记载用户批准此映射或实际使用效果。`关键分层` 仍写 `paishu-global-v2`，与当前知识根 README 的 v4 文本投影口径不符。
- 日期/范围：外部 PARA 概念的本地 2026-07-29 摘录和当时 PAISHU 适配，不能把固定文件落点或 v2 当作 2026-09-28 现行规则。权利/隐私：公开概念可在署名边界内内部讨论，原书/课程长文本和页面复制权未被 B1/B2 授予；PAISHU 路径及个人笔记范围应保持 internal。
- 七类处置候选：外部 PARA 与 PAISHU 适配 `coexist`；当前项目路径、向量名和落点规则需按更高权威项目规则 `supplement` 或明确替代旧命题，原网页未保存内容字节和 owner 适配回执使全篇关系仍有 `unknown`。旧 v2 与现行 v4 是同一任务范围的明确 `conflict` 信号，不应当成两个并列当前目标。
- 结论：**可起草修订，激活 hold**；最小下一证据是 PARA 一方相关段落的现时核对、PAISHU 适配接受回执，以及当前项目布局/投影与 Obsidian 边界的精确重审。

### 4. `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-04-PROGRESSIVE-SUMMARIZATION-AND-RAG-605FD4383776`

- 当前 MD：`04-progressive-summarization-and-rag-605fd4383776__20260924.md`，真 SHA-256 `0a4bee678e5f9a77491d2f17d18c4fde11c1811bb374fb7927c10ba03674a535`；登记 SOURCE B1、B2、B3、B4，真实 SHA 见上表。版本 1.1 明列前版，2026-09-24 修订。
- 代表主张：`来源概念与 PAISHU 适配` 把渐进式总结定义为机会式分层压缩，并明说 L1–L4 是 PAISHU 工作流而非 Forte 原层级。B3 的主张判定 C4 支持“分层、机会式压缩、不要求每条最高层”，C5 明确反驳把 RAG 卡/中间成果包归作者；B4 的 `Required Asset Layout` 支持 SOURCE/KB/GOV 三层与四索引。两条来源支撑不同命题，不能用 B3 替 B4 证明项目规则。
- 日期/范围：B3 是 2026-09-21 的本地一方网页核验记录，B4 是 2026-09-24 标准快照；未存外部网页原文哈希，PAISHU L1–L4 的实战效果仍未验证。权利/隐私：没有原书全文和付费课程复制许可；若 L1 捕捉个人/客户原件，另需权限与最小化审查。
- 七类处置候选：外部概念与内部四层 `coexist`；补负责人场景、例外和反例可 `supplement`。无已证整篇 `replace` 或 `no_retain`，项目操作有效性仍 `unknown`，不把旧版目录口径和新标准都视为当前正确。
- 结论：当前正文的来源分层有可复核基础，**正式修订可限内部条件和示例；激活 hold**。下一证据是 PAISHU 对四层适用的验证、网页来源现时可用性/权利确认、真实 RAG 检索负例。

### 5. `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-QUALITY-REPORT-EEBA7F0FE7FF`

- 当前 MD：`quality-report-eeba7f0fe7ff__20260917.md`，真 SHA-256 `62b6544da13ae2e6653402c362c92464859631324b81f3bd3e70af16ccd07019`；登记 SOURCE B1、B2，真实 SHA 见上表。版本 1.0 仍保存 2026-07-29 的自检快照。
- 代表主张：`自检结果` 把旧 `README.md + metadata.yml + governance.md + source/ + kb/` 结构写“通过”，B2 的 `source_authority` 和来源覆盖只说明当时旧资产结构/摘录，并不包含验收日志或当前 Markdown-first 检查回执。当前项目标准明确新资产用三层 SOURCE/KB/GOV；同表“版权边界通过”仅由 B2 `full_book_text_copied:false` 自述，不能核验外部版权许可。表中 `paishu-global-v2` 也是历史目标。
- 日期/范围：这份质量报告只能做 2026-07-29 当时自检历史证据，不能当作 2026-09-28 当前资产或向量验收。权利/隐私：报告未存长书摘的自述不等于授权；内部流程/源路径也不适合外发。
- 七类处置候选：历史报告可 `coexist` 为旧版质量快照；现时质量结论与新标准构成 `conflict`，应在新跑验收并明示 supersession 后考虑 `replace`，目前精确通过项为 `unknown`。不建议以整篇 `no_retain` 处置，因为它有历史审计价值；但不得作为当前“通过”证书。
- 结论：**现时正式修订需新证据，激活 hold**。最小下一证据是当前 11/资产级验证结果、版权/权限回执、实际检索验证及负责人验收，不复用旧“通过”字样代替。

### 6. `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-RAG-CARDS-097B87BD49AD`

- 当前 MD：`rag-cards-097b87bd49ad__20260917.md`，真 SHA-256 `c5b52337b7436bcb37a4c9340e0d01e9e9a683b52a3ad6271d683be72af7b6f8`；登记 SOURCE B1、B2，真实 SHA 见上表。版本 1.0，十条问答混合外部概念与内部执行规则。
- 代表主张：`BASB-QA-002` 的 CODE 四词可回到 B1 `src-003` 对 Forte Labs 公开概念的范围说明；但 `BASB-QA-005` 指向旧 `source/` 与 `metadata.yml`，`BASB-QA-006` 把 `paishu-global-v2` 写为检索目标。这两答只符合 B2 的 2026-07-29 整理语境，与现行三层布局及 v4 文本投影冲突。单条问答可核，不代表十条可整包激活。
- 日期/范围：外部术语当时的公开摘要和 2026-07-29 PAISHU 问答草稿；书中章节级证据及现时接口规则未逐条绑定。权利/隐私：不应将原书/付费课程长摘录当可自由投影；内容生产问答涉及项目源与个人笔记，需权限过滤。
- 七类处置候选：把 CODE/PARA 等外部术语与 PAISHU 执行答复 `coexist`；Q5/Q6 对当前规则产生 `conflict`，须逐问 `supplement` 或在新版本中明确替代旧答。其他无法由 B1/B2逐问定位者维持 `unknown`；不凭生成 RAG 格式全篇 `replace/active`，也不把整份 `no_retain`。
- 结论：**可做逐问修订计划，激活/检索发布 hold**。下一证据是每问一方出处或项目权威源、十问条件/反例核验和真实问法回源测试。

### 7. `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-TERMINOLOGY-0BD3C39BDE57`

- 当前 MD：`terminology-0bd3c39bde57__20260917.md`，真 SHA-256 `c06cea97b2d412877a84bca2fce0109b22c038e7682e18eb15c5f912312358eb`；登记 SOURCE B1、B2，真实 SHA 见上表。版本 1.0。
- 代表主张：`BASB-T-003` PARA 四类可定位到 B1 `src-004`；`BASB-T-008` 渐进式总结的来源在 B1 `src-005/006` 有范围说明。`BASB-T-009` “中间成果包”是 PAISHU 综合术语，B1/B2 无 Forte 原文支持；后续 B3 C5 亦明确不可归因于作者。`BASB-T-012` 将 `paishu-global-v2` 当投影例子，现已不是活动文本目标。
- 日期/范围：2026-07-29 术语表可保留历史译名与语义，项目专用术语应随当前规则更新。权利/隐私：短概念与解释可内部归因讨论，原书/课程内容许可未证；个人知识组件的例子不得带私有记录外发。
- 七类处置候选：外部术语与 PAISHU 合成术语 `coexist` 并标来源；旧集合名与当前项目合同 `conflict`，可在有版本关系后 `supplement/replace` 该项；作者归属和全篇现时适用为 `unknown`。无整篇 `no_retain` 依据。
- 结论：**可起草逐术语归属和旧投影名修订，激活 hold**。需一方术语出处、PAISHU 术语接受、项目当前目标复核及禁用旧目标负例。

### 8. `KB-72-LIJIGANG-PROMPT-SYSTEM-DOC-E8A85A941F9D`

- 当前 MD：`提示词道与术知识体系-e8a85a941f9d__20260917.md`，真 SHA-256 `a1640c1003729ff83a2523143b58233879ef8acd383bc26544a0ae73fc11357f`；登记 SOURCE L1–L5，五个当前真 SHA 见上表。版本 1.0，正式正文内自署 PAISHU、`2025年11月22日`，但正式 `source_date=null`，五个 SOURCE 没有可核的李继刚一方原稿/采访日期或逐引语 URL。
- 代表主张：正式正文 `1.1 核心思想：压缩与解压` 的“Read In→Compress→Prompt Out→Decompress”四步，在 L4 `**压缩-解压模型**` 段可逐步骤找到；L1 `1.1 压缩技巧` 也有类似项目提炼。这证明**项目内草稿之间的对应**，不能证明四步为李继刚本人发布的标准模型。`2.3 思考七武器` 表的思想来源已标“推测”，五个 SOURCE 未附七本作品与李本人对应的原始引用，不能将推测升格为传记事实。
- 日期/范围：PAISHU 的 2025-11-22 整理稿与 2026-09-17 机械入库，适于内部研究候选；人物思想、作品谱系和技术效果无现时一方核验。权利/隐私：正文含多段直接引语、作品/提示词结构、个人生命观叙述和第三方姓名；摘录、署名、人格/风格模拟与公开复用权利待逐段核。公开传播须避免把推断性心理/生平陈述当事实。
- 七类处置候选：项目分析与作者可核言论应 `coexist` 分层；取得一方材料后逐段 `supplement`。无原引文身份与授权时作者归属为 `unknown`，不得整篇 `replace` 为权威作者体系；疑似未证个人细节可考虑单条 `no_retain` 或降级，但不删除原 SOURCE。当前没有双一方来源足以判定具体 `conflict`。
- 结论：**只可起草去归因/加出处的有界修订，激活与公开引用 hold**。最小下一证据是逐引语原始视频/文章页位和日期、作品版权/许可、人物敏感陈述核验、PAISHU 对推测标签的接受。

### 9. `KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264`

- 当前 MD：`dedup-and-relationships-b8e674fef264__20260917.md`，真 SHA-256 `8b0e8b2449b20fa6bd6a8034b84621d6955d6a1e3ae1e1f4add22a57af828398`；登记 SOURCE Z1–Z4，四个当前真 SHA 见上表。版本 1.0，历史批次日期 2026-08-09。
- 代表主张：`字节级跨归档重复` 声称 D01–D14 具体文件组；Z3 的 `quality_signals.cross_archive_duplicate_markdown_groups=14` 支持**组数声明**，Z1 有 88 个 ZIP 清单、各包/所选主文件摘要，Z4 有 88 条源到方法映射。登记的四源未给 D01 每个 `visual-language.md` 成员的完整 SHA 与两侧实存字节；报告中的截断 `08eba9e83e405e0c…` 无法单独复算，因此 D01 逐成员“字节级相同”本轮**不可核**。Z1 首项还标 `PAISHU-Proprietary-v1.0`、`rights_status=proprietary-license-safe-rewrite-only`，明确不是通用复制许可。
- 日期/范围：仅对 2026-08-09 用户提供的 88 包清单和当次解析有效，不证明今天 installed Skill、当前许可证或现有知识资产关系仍相同。权利/隐私：原包可能含脚本、品牌、账号或第三方专有文本；归纳方法和保留边界可审，包内内容/执行指令不能被本报告当授权输出。
- 七类处置候选：已知 14 组的总量与具体 D01–D14 的逐成员证明分开 `coexist`；取得原 ZIP/成员清单与哈希后逐条 `supplement`。未核成员关系为 `unknown`，不能以汇总数 `replace` 精确去重决策；必要时不保留高风险执行细节属单条 `no_retain` 候选，不等于删除源文件；无逐成员双源冲突可判。
- 结论：**可起草风险与证据分层修订，激活/安装/去重删除 hold**。下一证据是每组两侧原成员的字节 SHA/路径和许可证、当前 PAISHU 资产覆盖及负责人去重处置回执。

### 10. `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17`

- 当前 MD：`02-ai-reading-protocol-38eac8dabd17__20260917.md`，真 SHA-256 `5c3ca015a00a3ea6a84ca9761c0291329e79f6c7083538b3f5f6e20de8b0c2ab`；唯一登记 SOURCE K1，当前真 SHA `6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9`。版本 1.0，2026-07-29 旧读取方案。
- 代表主张：正文 `标准读取顺序` 要读 `metadata.yml`、`governance.md`、`kb/*.md` 与 `source/*`；K1 第 3/4 条确为旧 `README + source + kb + metadata` 与“扁平召回再回源”。“回到证据”的原则可追到 K1，但具体目录/控制字段已与 2026-09-24 项目标准 K3 的 SOURCE/KB/GOV 三层、四索引入口相冲突。K1 本身不是现行规范许可。
- 日期/范围：历史读法可作为旧布局兼容背景；不能对新正式资产继续要求 `metadata.yml`。权利/隐私：项目内部读取协议无外部版权源，但若误读 review/权限字段会放大受限资料；必须保留权限、状态、来源回查。
- 七类处置候选：旧布局读取与新布局读取可对不同资产形态 `coexist`，但把旧布局写为“默认当前顺序”与新标准是 `conflict`。应以当前受治理规范为证据制作同 ID `replace/supplement` 候选，且记录旧布局仅兼容；本轮未写 KB，执行关系仍 `unknown`。无整篇 `no_retain` 依据。
- 结论：**可起草明确新旧分支的正式修订，激活 hold**。最小下一证据是 owner 接受的读序、四索引/旧资产正负例与权限回源测试，确认不把旧字段误当现在必填。

### 11. `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-RAG-CARDS-F616B08FDF48`

- 当前 MD：`rag-cards-f616b08fdf48__20260924.md`，真 SHA-256 `378d4d4c7be48b38bcdd4541fad1f4a3835492f43390fd552250d3e49a242e36`；登记 SOURCE K1、K2、K3，真实 SHA 见上表。版本 1.1，VERSION_INDEX 明列旧版。
- 代表主张：Card 2 的三层与四索引能在 K3 的 `Required Asset Layout`、`Four Required Indexes` 定位；Card 3 的“先四索引、再当前正式 MD 和 SOURCE”能在 K3 `Retrieval And Answering Rules` 定位。Card 4 的源权威/派生投影边界在 K2 `Purpose`、`自有知识资产与同步要求` 可定位；K2 当时列 `paishu-global-v4-siliconflow-qwen3-text06b`，但这只是 2026-09-24 知识根快照，不是本轮服务健康或发布权限证明。K1 仍保留 v2/旧布局，仅历史来源。
- 日期/范围：当前文档 2026-09-24 的项目规范口径与内部门禁候选；当日来源快照支持结构，不自动证明 2026-09-28 的运行时实例、RAG 效果或每条卡片适用。权利/隐私：项目规范为内部资料，向量或客户材料处理仍须原资产权限与脱敏许可。
- 七类处置候选：新版卡与旧版错误字段构成明确版本 `replace` 候选，历史旧布局作为兼容事实 `coexist`；Card 1/5 可凭项目规则继续 `supplement` 明确例外。Card 4 的实时服务状态为 `unknown`，不能由 K2 快照直接激活发布；无整篇 `no_retain` 依据。
- 结论：**可准备 owner 复核后的有界修订，激活 hold**。下一证据是项目当前规范/marker 与真实检索正负例、权限和旧版目标拒绝测试、负责人接受回执。

## 跨项影响与下一步

目前能确认的影响边是各项正式 MD、各资产四索引、对应 SOURCE 和可能的内部检索消费；未盘点所有下游引用，`impact_coverage=unknown`。旧 Matrix 的 `four_indexes_linked` 与本次指纹复算不能代替来源页/段级语义判断。11/11 已获得至少一条具体主张的本地来源定位，或明确说明登记源为何不足以核该条；其中 WAIC 的第三方汇编不是讲者一方，第二大脑部分网页只存本地摘录，李继刚部分缺一方稿，ZK 精确重复组缺逐成员原字节，旧知识库协议与现行标准冲突。这些缺口独立存在，不能合并成“内容覆盖已完成”。

下一安全工作是让相应负责人先审各谱系的**最小证据**：WAIC 一方讲者和汇编许可；第二大脑 PAISHU 适配与当前规范；李继刚逐引语和权利；ZK 原 ZIP 逐成员字节及许可证；知识库协议的新旧分支和检索负例。其后再绑定精确 MD/SOURCE/四索引前哈希及计划处理修订。此次没有正式 KB、SOURCE、索引、r09、Matrix、状态、access、向量、Provider、Portable、Live、Current 或删除动作；检索表现与外部核验为 `not_run`。**11/11 均维持 review/internal/hold。**

<!-- PAISHU_META created_at=2026-09-28T13:54:00+08:00 updated_at=2026-09-28T13:54:00+08:00 last_verified_at=2026-09-28T13:54:00+08:00 authority_scope=project source_hash=sha256:8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1 freshness_status=blocked-review supersedes=none superseded_by=none -->
