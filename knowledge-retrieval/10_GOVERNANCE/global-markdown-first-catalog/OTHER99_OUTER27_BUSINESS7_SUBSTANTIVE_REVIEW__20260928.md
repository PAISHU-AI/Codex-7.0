# OTHER99 outer27：商学方法论 7 ID 实质审查

- 审查日：2026-09-28（Asia/Shanghai）；Owner：CIO／信息治理；知识负责人：PAISHU；模式：`REVIEW`；`mutation_authority=false`。
- 精确范围：`OTHER99_OUTER27_SUBSTANTIVE_SELECTION__20260928.json` 中 `asset=paishu-business-methodology` 的完整 7 个 `knowledge_id`。其他三张同资产正式卡不是本报告的逐卡结论。
- 冻结输入实算 SHA-256：selection `fd370decfc6174d4b59a825fc4f43e83cf7dfeb8d81d78eaf5d51ba55ea10792`；r09 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 `REVIEW658_UNIFIED_CLOSURE_MATRIX__20260927.json` `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。检查前目标文件不存在。
- 检索边界：先读本资产四索引与全局四索引的对应行，再读 r09／旧 Matrix、7 份现行 MD、登记 SOURCE 及相关旧来源说明。本机只读，无联网、外发或派生投影。索引检索查询为 7 个完整 ID、资产 slug、`SRC-20260917-001-*` 及 `SRC-20260924-001-01`；未把 WORKSPACE／ARCHIVE／EXPORT 或历史向量投影算作现行知识。

## 字节、版本及索引对账

下表所有 SHA-256 均由本轮对真实文件字节重算，并与 selection、r09 的现行 MD 指纹一致。`S1–S9` 是七卡共享的**登记派生 SOURCE**，不是九份独立原始课程；`S10` 只用于 06 卡。

| 完整 knowledge_id | 当前版本／MD 文件名 | 当前 MD SHA-256 | 本 ID 登记 SOURCE 实算集合 |
| --- | --- | --- | --- |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-02-GLOBAL-OPERATION-8AE07DDBAE22` | 1.0／`02-global-operation-8ae07ddbae22__20260917.md` | `5a53d845d3fc38d169bd23c71cac27fadc589c85e0ead109e7e1ba4e71808fd2` | S1–S9，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-03-STRATEGIC-OPERATION-30C2E5C702A9` | 1.0／`03-strategic-operation-30c2e5c702a9__20260917.md` | `9120741b077ad70ef050fb776d4f1a8145a019e1c39acbbab5d25cd66dc51cf8` | S1–S9，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-04-COGNITION-AND-CASES-370780FFCF0C` | 1.0／`04-cognition-and-cases-370780ffcf0c__20260917.md` | `01d1c5451bbe0510777d380dcfbf474c57b6ac110e63207ca702c8956770ec7c` | S1–S9，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42` | 1.1／`06-paragraph-evidence-index-ff501d657f42__20260924.md` | `6a30b59085fe9afa0e6b5ddd8ec109f2f61ba7e372493d4324fc3dcc02856cec` | S1–S10，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-QUALITY-REPORT-71EC87B6ED69` | 1.0／`quality-report-71ec87b6ed69__20260917.md` | `87e267da04cbf2c1d96606e2d44b09057ed6a95bfc1617b08226de479578f1eb` | S1–S9，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-RAG-CARDS-AF986A69B9F1` | 1.0／`rag-cards-af986a69b9f1__20260917.md` | `7fb5ab42c4e739c653dc19303ca6acb72c303f3ca319adf4fcaa3e53b57f188d` | S1–S9，均实算匹配 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-TERMINOLOGY-34CEB5D68C5A` | 1.0／`terminology-34ceb5d68c5a__20260917.md` | `601a6c9cd0402ec10954ae36d5c960d84cb7d2be9b961c6038d385b5dd28a71c` | S1–S9，均实算匹配 |

SOURCE 基址：`knowledge-retrieval/50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology/00_知识源文件_SOURCE/`。下表路径均相对该基址，指纹全部与本地 `SOURCE_INDEX.md` 第 5–14 行、全局 `SOURCE_INDEX.md` 第 75–84 行一致。

| 代号／source_id | 相对路径 | 实算 SHA-256 |
| --- | --- | --- |
| S1／`SRC-20260917-001-01` | `SRC-20260917-001/extraction-summary.md` | `5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98` |
| S2／`SRC-20260917-001-02` | `SRC-20260917-001/paragraph-evidence/global.jsonl` | `68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967` |
| S3／`SRC-20260917-001-03` | `SRC-20260917-001/paragraph-evidence/paragraph-evidence-manifest.yml` | `f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58` |
| S4／`SRC-20260917-001-04` | `SRC-20260917-001/paragraph-evidence/paragraphs.jsonl` | `886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7` |
| S5／`SRC-20260917-001-05` | `SRC-20260917-001/paragraph-evidence/philosophy.jsonl` | `7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad` |
| S6／`SRC-20260917-001-06` | `SRC-20260917-001/paragraph-evidence/rejected-spans-summary.yml` | `7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5` |
| S7／`SRC-20260917-001-07` | `SRC-20260917-001/paragraph-evidence/strategy.jsonl` | `821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22` |
| S8／`SRC-20260917-001-08` | `SRC-20260917-001/paragraph-evidence/supplement.jsonl` | `6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d` |
| S9／`SRC-20260917-001-09` | `SRC-20260917-001/source-manifest.yml` | `70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` |
| S10／`SRC-20260924-001-01` | `SRC-20260924-001/README.md` | `13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658` |

本地四索引（KNOWLEDGE／SOURCE／VERSION／TAG）实算 SHA-256 分别为 `129aa5e20e07e00d9d5488e0ee05feeeb3129a2952ba05bf2920a77ff3e30aac`／`cf54e54367df14287175de67ae5e29cf31ed1dbc6b298fbfb588acdeffc4469c`／`e58a4dc6f5b490f6764632f2cb32f4f39af9dfca67c03a3dd3cfab6085c29b9f`／`a1811d9319a75d24ff878e67eac01f8a5e2dab6e6da901f18bfd8826d48997b4`。全局四索引同序实算为 `3e899dab62d36d7e38c4de6ca0f031fb4462d0357b6973d23cd930c91b2f433c`／`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`／`fa39bcb90c2a43629a40c6e7fbb861ca68a3b78b21fd637e249ccaa7f11d17af`／`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。两级知识索引的这 7 行均为 `review / pending_review`；06 的两级版本索引明确 v1.0→v1.1，现行路径是 2026-09-24 版。全局索引的总哈希与旧 Matrix 快照可能不同，故本报告只声明本轮实际读到的**对应行**，不把旧 Matrix 的索引指纹当作当前指纹。

## 来源身份、版次、时间与权利共性

历史清单称 29 件材料（25 HTML、4 PDF），但 `extraction-summary.md` 第 3–12 行明确只保留清洗摘要；登记 SOURCE 内没有 `.html` 或 `.pdf` 原件。本轮不能重算历史原件哈希、验证原发行者／课程版次、原文页码或再用许可。S9 虽有可算字节哈希，Ruby/Psych `YAML.load_file` 对其报 `Psych::SyntaxError`（第 1 行）；不能当作已解析并独立校验的 29 条原件登记。S3 可读，写有 2026-07-22 的派生生成时间、29 个 source record 和 940 个段落；其中四件 PDF 的段落数为 95／0／0／0，历史 `06_RESEARCH/.../governance.md` 第 36 行“三个 PDF 已抽取逐段证据”与此覆盖口径冲突。S6 第 84–89 行记录拒收 43 个 `sensitive_or_people` 片段、`raw_rejected_text_stored: false`；这是清洗记录，不是逐条隐私核验或版权许可。

除 06 卡外，7 卡正式正文均于 2026-09-17 机械生成；06 的 v1.1 于 2026-09-24 修订的是索引和状态口径。全部 `source_date=null`、`effective_from=null`、`effective_until=null`、`last_verified_at=null`、`review_due_at=2026-09-17`。旧内嵌条目显示 2026-07-22 `last_reviewed` 或 2026-08-05 尾注，不能替代当前负责人对原件和适用性的复核。复审日已过表示待复核，不能推出内容失效。对外商业材料、公开案例、可识别人物／企业、课程再创作和向量发布需要单独核原件、权利、隐私与当期适用范围。

## 逐 ID 主张审查及处置候选

七类候选采用 `add` 新增、`supplement` 补充、`replace` 替代、`coexist` 并存、`conflict` 冲突、`no_retain` 不保留、`unknown` 未知。以下是**本次证据所支持的候选**，并非正式状态变更；其余动作在同一范围未获证据。每卡的 SOURCE／MD 实算绑定见上表。

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-02-GLOBAL-OPERATION-8AE07DDBAE22`

- 代表主张：MD 第 46–52 行 PBM-202 称“企业体制决定经营体制”；S2 `global.jsonl` 第 48、51 行，`PBM-EVID-SRC-GLOB-02-0003/0006` 确有对应派生表述。只能确认**清洗转写支持这个内部判断的存在**，不能由缺失的原始 HTML 验证课程原话、适用所有企业的因果性。S2 第 53–54 行还含国企概括和“根本原因”式主张，权利及事实风险高于一般术语。
- 来源身份／版次：S3 第 57–64 行的 `SRC-GLOB-02` 为标作 HTML 的历史记录，原件缺失，历史 `source_sha256` 未重算；MD v1.0。`source_date` 与生效范围未知，仅供内部待审经营诊断。
- 隐私／权利：清洗标记不能证明所引用企业案例、课程表达已获再传播许可；避免对企业体制类型作未限定事实结论。候选 `unknown`（来源权威、因果范围与权利未定）；可在补原件和按命题标注适用条件后考虑 `supplement`，目前 `replace/coexist/conflict` 无同范围可裁证据。**正式修订：仅可准备候选计划；激活：否。**缺口是原件／版本、逐命题定位、授权及 PAISHU 当前适用性回执。

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-03-STRATEGIC-OPERATION-30C2E5C702A9`

- 代表主张：MD 第 38–46 行 PBM-301 的“事业＝顾客特性×业态特性×商品力特性”；S7 `strategy.jsonl` 第 1、4 行 `PBM-EVID-SRC-STRAT-01-0001/0004` 有局部同义转写。第 46 行额外给“业态”的窄化说明并指向同级另一旧布局知识库；该解释不是 S7 这两段单独证明的完整定义。MD 第 60 行“市场生命周期通常呈 S 曲线”亦需按行业、时段验证，不得把类比当普适预测。
- 来源身份／版次：S3 的 `SRC-STRAT-01` 为历史 HTML 记录，原件缺失、历史哈希未复算；MD v1.0，`source_date`／有效期未知。
- 隐私／权利：课程表达与跨资产术语定义的归属、再用许可和适用范围未核。候选 `unknown`；对窄化定义与来源映射可提出 `supplement` 草案，但需先核跨资产权威。当前无明确新旧替代或同范围冲突证据。**正式修订：条件不足；激活：否。**缺原件、跨资产定义证据、条件化案例和权利回执。

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-04-COGNITION-AND-CASES-370780FFCF0C`

- 代表主张：MD 第 54–60 行 PBM-403 把转型失败归因于“核心层缺失”；S8 `supplement.jsonl` 第 34 行 `PBM-EVID-SRC-SUPP-02-0005` 有关于“星期六→遥望科技”的同向诊断，S3 第 33–40 行把 `SRC-SUPP-02` 标作 PDF、95 段、`stored_raw_text=false`。这只能定位到已清洗的案例转写，不能证明企业真实经营原因或原 PDF 页码。MD 第 66–75 行的六项反模式也未见逐项对原件的映射。
- 来源身份／版次：案例 PDF 原件未存于登记 SOURCE，历史指纹未本轮重算；MD v1.0。企业实际经营时点、数据截止日、方法适用行业均未知。
- 隐私／权利：具名公司、诊断结论和可能涉及的人员／财务信息须独立核实及确认引用权。候选 `unknown`；若案例证据与权限不能取得，可对**具体外部事实句**提出 `no_retain` 候选，保留来源和独特方法判断，不直接删文件。**正式修订：需逐项事实和权利证据；激活：否。**

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42`

- 代表主张：MD 第 35–37 行记 940 段及 153／301／183／303 分家族数量；本轮 `wc -l` 对 S4、S2／S5／S7／S8 重算得到相同数值，S3 第 17–23 行同列这些数。**这是结构统计实证**，不是 940 条语义、版权或隐私验收。MD 第 41、45、55、59 行已明确原件／活动投影边界。
- 来源身份／版次：S4 与分家族 JSONL 为 2026-07-22 派生转写；S10 是 2026-09-24 当前知识根说明快照；MD v1.1 明示取代 v1.0，只修正历史 `active` 和旧 v2 投影说法。原 HTML/PDF 版次未知。
- 隐私／权利：S6 清洗拒收记录不能覆盖保留下来的 940 段；S3 的 `review_state=sanitized-active-internal` 是历史处理状态。候选 `supplement` **仅限将来增加逐段原件映射／覆盖缺口**；本轮结构数无需 `replace`，语义有效性仍 `unknown`。**正式修订：结构性修订可另立精确计划；激活：否。**缺原件、PDF 零段原因、每段权利／隐私复核。

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-QUALITY-REPORT-71EC87B6ED69`

- 代表主张：MD 第 58–61 行称“原始全文复制：否”“源文件仅保存哈希／摘要”“当前状态 active，可内部检索”。S1 第 3–12 行支持未复制原始课程正文、保存清洗摘要；但 S4 存 940 段实际转写，不宜把“仅保存哈希、摘要”理解为**登记 SOURCE 中没有正文片段**。更关键的是正式 frontmatter 第 7–8 行、两级 KNOWLEDGE_INDEX 与 r09 都为 `review / pending_review`，故第 61 行旧 `active` 不可用于当前放行。旧 `governance.md` 的三 PDF 说法与 S3 的 95／0／0／0 亦不一致。
- 来源身份／版次：质量报告是历史内部处理结论的机械转入，MD v1.0；没有原件版次或当期复核日期。
- 隐私／权利：第 60、73 行的“已排除”只表示清洗过程记录，不能证明保留片段无个人信息或具名企业使用权。候选 `conflict`（同一资产、同一当前使用语境的旧 active／当前 review 口径及 PDF 覆盖口径）；待审核人核清历史与当前后，可提出**精确 `replace` 旧状态语句**的修订方案，不能据本报告直接改卡。**正式修订：需冲突回执；激活：否。**

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-RAG-CARDS-AF986A69B9F1`

- 代表主张：MD 第 68–76 行 Q004 答“事业＝顾客×业态×商品力”，旧 `source_ref=PBM-301` 指向同资产旧条目；S7 第 1 行 `PBM-EVID-SRC-STRAT-01-0001` 可定位局部转写。它是**二级问答派生**，不是独立来源。第 98–106 行 Q007 的业态／上下游定义依赖同级另一资产旧布局路径，当前九个登记 SOURCE 不独立证明该定义；此外 Q001–Q006 中的“通常”“必须”“小企业通常”等条件词需逐问审查。
- 来源身份／版次：MD v1.0；旧问答条目 `active` 内嵌标记是 2026-07-22／08-05 历史文本，正式 frontmatter 仍 `review`。历史 HTML 原件缺失，跨资产来源身份与版次未在本范围完成。
- 隐私／权利：问答可被检索直接复述，公开和活动投影误用风险高。候选 `unknown`，待每问绑定现行知识 ID、直接段落或原件及适用条件后才考虑 `supplement`；Q007 的跨资产边界可能需 `coexist`，但此处无充分范围对照。**正式修订：条件不足；激活：否。**缺七问逐条来源、Q007 跨资产权威、权利及检索负例。

### `KB-51-PAISHU-BUSINESS-METHODOLOGY-TERMINOLOGY-34CEB5D68C5A`

- 代表主张：MD 第 45–46 行定义“事业”“业态”。“事业”有 S7 第 1、4 行相邻转写；“业态”完整定义的旧 `source_ref` 在 MD 第 38 行指向同级另一旧布局资产，S7 第 1、4 行只含乘法式，**不足以证明**供给、服务、渠道等全部定义维度。术语表第 40–52 行 11 个术语不应因表格完整就整体视为已核。
- 来源身份／版次：MD v1.0，正文内嵌术语元数据称 v1.1／2026-08-05，不能覆盖正式版本索引 v1.0；原课程和跨资产定义的源版次未核，`source_date=null`。
- 隐私／权利：术语本身低个人信息风险，但课程独特表达、跨资产改写权与下游复述范围仍需核。候选 `unknown`；若跨资产定义经证实，可 `supplement` 来源及范围说明；不能仅凭相似性 `replace` 旧术语。**正式修订：需跨资产证据；激活：否。**缺逐术语源位置、版本解释及负责人认可。

## 决策、影响与验证边界

7/7 已完成当前 MD 与登记 SOURCE 字节核对、正式状态／版本定位和至少一条代表主张的派生来源定位或不可核原因。共同处置为维持 `review / pending_review / internal`；**0/7 可进入正式激活**。本报告可供下一轮有界修订立案，但不构成写库、状态切换、公开引用或向量发布授权。旧原件缺失与现存清洗转写分别成立：不能把原件缺失写成没有任何文本证据，也不能把转写存在写成原件、权利和事实已核。

下一安全动作：由 PAISHU／来源责任人确认 29 件原始材料的可得性、发行者和版本、内部／商业再用权；对 02/03/04 的代表主张、RAG 七问及术语逐命题核原件或明确改作“PAISHU 待审判断”；对质量报告的 `active` 与 PDF 覆盖冲突作回执；对保留的具名案例和 940 段抽检隐私／权利；然后为拟修订的精确 MD、SOURCE 新批次与四索引另建前态哈希和影响清单。已知下游包括同资产其他三卡、RAG 问答、术语消费、两级四索引及可重建检索投影；未声明引用边与外部使用范围为 `unknown`，不是零影响。本轮全文检索表现、Provider、向量与正式知识验证器为 `not_run`，因为没有修改正式资产。

<!-- PAISHU_META created_at=2026-09-28T13:11:52+08:00 updated_at=2026-09-28T13:11:52+08:00 last_verified_at=2026-09-28T13:11:52+08:00 authority_scope=project source_hash=sha256:fd370decfc6174d4b59a825fc4f43e83cf7dfeb8d81d78eaf5d51ba55ea10792 freshness_status=blocked-review supersedes=none superseded_by=none -->
