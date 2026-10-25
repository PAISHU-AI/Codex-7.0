# OTHER72 Next36：课程与商学方法四项逐 ID 实质审查

- 审查日：2026-09-28（Asia/Shanghai）；CIO / Data Governance Owner 在 `knowledge-base-architect` v3.0 增量治理协议下执行；`mutation_authority=false`。本报告只覆盖选择文件 `group=course` 的 4 个完整 ID。
- 冻结输入：`OTHER72_NEXT36_SELECTION__20260928.json` 实算 SHA-256 `8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1`；现行 r09 实算 `a6aa285aa761b18d9d997f1628f660319a0a8d5841fe006c534ba03dec7e71b1`；旧 658 矩阵实算 `2c071004cb98cc0955f7caed00171d224c0ed80984a1e68dd572df45e5326a3c`。本组四项均为现行 `review/internal/pending_review`；旧内嵌 `active` 只作历史文本，不覆盖外层状态。
- 检索顺序：本组三资产的 KNOWLEDGE/SOURCE/VERSION/TAG 四索引对应行 → r09 与选择文件 → 正式 MD → 登记 SOURCE 段落/ACE 页位/课程源行。旧专项只作排重背景；以下每项均由本轮重新读到具体主张和源位置。排除 WORKSPACE、ARCHIVE、EXPORT、旧 `kb/` 副本、向量投影及未选 ID；没有联网或外发内部内容。

## 当前版本与字节回执

所有 4 份正式 MD 和 17 个唯一登记 SOURCE 的 SHA-256 均是本轮对真实字节实算，等于冻结选择。共享 SOURCE 只表示关联，不等于每个 ID 的每条主张均经核实。下表的路径相对各资产根目录的 `10_知识文档_KB/`。

| 完整 knowledge_id | 资产 / 正式 MD | 当前 MD 真 SHA-256 | 本 ID 登记 SOURCE |
| --- | --- | --- | --- |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941` | `paishu-business-methodology/00-methodology-map-fb6e8f948941__20260917.md` | `88e7f243953742670ff6db7c6f42c23b371459fb8cb81c9a3e264680025d7ea9` | B1–B9 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0` | `ai-content-engineering-course/tool-platform-register-e2f788eaefe0__20260917.md` | `594c481801e553942332879064b22c0eb1225811bef7353a2016240e24d5a3d1` | C1–C6 |
| `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-GAPS-REGISTER-0DA0ECC27866` | `personal-operating-growth-course/gaps-register-0da0ecc27866__20260917.md` | `e819f60a33952a5ea88d0f4d3c7fb19c9328854a30c98f2033b565c61b1495fa` | P1–P2 |
| `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-RAG-CARDS-462A04BC743D` | `personal-operating-growth-course/rag-cards-462a04bc743d__20260917.md` | `1abdd43a53a73fb3d09d1c0c7c5d5af770fe9551b131ce9a405fb784ba4af5f2` | P1–P2 |

登记 SOURCE 路径均在对应资产的 `00_知识源文件_SOURCE/` 下。B 资产基址为 `50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology/`，C 与 P 基址分别为 `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course/` 和 `.../personal-operating-growth-course/`；三者均以前缀 `knowledge-retrieval/` 开始。以下每个代号带精确 source ID、相对路径和真 SHA，供逐 ID 回溯。

| 代号 / SOURCE ID | 来源相对 `00_知识源文件_SOURCE/` 路径 | 真 SHA-256 |
| --- | --- | --- |
| B1 / `SRC-20260917-001-01` | `SRC-20260917-001/extraction-summary.md` | `5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98` |
| B2 / `SRC-20260917-001-02` | `SRC-20260917-001/paragraph-evidence/global.jsonl` | `68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967` |
| B3 / `SRC-20260917-001-03` | `SRC-20260917-001/paragraph-evidence/paragraph-evidence-manifest.yml` | `f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58` |
| B4 / `SRC-20260917-001-04` | `SRC-20260917-001/paragraph-evidence/paragraphs.jsonl` | `886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7` |
| B5 / `SRC-20260917-001-05` | `SRC-20260917-001/paragraph-evidence/philosophy.jsonl` | `7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad` |
| B6 / `SRC-20260917-001-06` | `SRC-20260917-001/paragraph-evidence/rejected-spans-summary.yml` | `7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5` |
| B7 / `SRC-20260917-001-07` | `SRC-20260917-001/paragraph-evidence/strategy.jsonl` | `821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22` |
| B8 / `SRC-20260917-001-08` | `SRC-20260917-001/paragraph-evidence/supplement.jsonl` | `6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d` |
| B9 / `SRC-20260917-001-09` | `SRC-20260917-001/source-manifest.yml` | `70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` |
| C1 / `SRC-20260917-001-0001` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/kb/evidence-register.yml` | `61c8c3866f61445056dea0883f50a146647a1e5ed0fae0ad1b0ff36a6efc0020` |
| C2 / `SRC-20260917-001-0002` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-current-20260729.json` | `254b95bdbb84a0db4de6e898d5df717927f35c82148e4aa0ffee3a1806e8dc7b` |
| C3 / `SRC-20260917-001-0003` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/course-material-text.json` | `536bc931c3cd53ab63488be9fc337e35dfe98349247db241738876c904b40cf2` |
| C4 / `SRC-20260917-001-0004` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/current-source-manifest.yml` | `2bdf88fff1fd400597dd6bf88839119fb4e347cf3d71142c50ac45dff9c041b0` |
| C5 / `SRC-20260917-001-0005` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/module-c-owner-authored-20260729.md` | `55a0f25f20cf2ef35ebe3fef4a56bf25a5968cbd25af77615872b5fa1c112931` |
| C6 / `SRC-20260917-001-0006` | `SRC-20260917-001/09_RAG_MATERIALS/ai-content-engineering-course/source/source-note.md` | `9a9742a670c438bc3ea8fa23ea186f87036603a332536c86494a0e8016d69f57` |
| P1 / `SRC-20260917-001-01` | `SRC-20260917-001/source-manifest.yml` | `7425228b4a9b92a084862c09688257077135cc7a841a00ca5179b22624748549` |
| P2 / `SRC-20260917-001-02` | `SRC-20260917-001/从能力到增长系统-整合课件全文-v1.0.md` | `67e46ebffdd776af33afc2b3f3a983149ffc62670a789bbe1988156dee5f0ca2` |

三资产本地四索引均逐个实算并查了对应 ID 行；按 KNOWLEDGE/SOURCE/VERSION/TAG 顺序：

| 资产 | K/S/V/T 索引真 SHA-256 |
| --- | --- |
| B 商学 | `129aa5e20e07e00d9d5488e0ee05feeeb3129a2952ba05bf2920a77ff3e30aac` / `cf54e54367df14287175de67ae5e29cf31ed1dbc6b298fbfb588acdeffc4469c` / `e58a4dc6f5b490f6764632f2cb32f4f39af9dfca67c03a3dd3cfab6085c29b9f` / `a1811d9319a75d24ff878e67eac01f8a5e2dab6e6da901f18bfd8826d48997b4` |
| C AI 内容工坊 | `4af57fccd631ab3410292d7871158d4fd730c47ef0632174a48831e541bab64b` / `e331b0940bce7521d5af34cb017614d4f7a78c9663a16a45d72f34434e6ab0cf` / `21d19680cf6cc3dd5781d5d5e188caa5673f7d61485c1178ae7d10e3e4735d5c` / `3b8aa6a4cf2f48522182f21d03db947604a974383e438fc461b4204ac1ea4edf` |
| P 个人经营课 | `69f25763352591da934a21f2d53294265135c9f16acafd760202db9a4eeaff64` / `123d12a341213ca0638aeab4b2d3122bfe2f828a02534ff14df9a5143a2ad219` / `7ed5616358945c396a7ca6de3d43d3224ae92f54b17be4a2813c797beb7e4482` / `25d5621d50cdf0daa580830154021b84c5500eee8318f76b3cf8e4474928e917` |

## 本机隐私预筛与逐 ID 命题对照

文本文件只做本机常见邮箱、私钥/API key、十一位数字模式预筛；B 资产 JSONL 的若干数字候选经十六进制边界过滤为 0 个独立手机号形态，未见邮箱或 key 形态。模式未命中不等于全篇隐私放行；B 清洗规则声称排除人物/学员材料，仍需对保留段落抽查。C 的课件步骤提议把用户差评原话发送给第三方模型，涉及真实消费者数据处理和平台/Provider 权限；本轮没有发送任何数据。P 是内部课程，若后续填客户案例、账号和学员资料须先确认来源及可用范围。未做外网查询。

### 1. `KB-51-PAISHU-BUSINESS-METHODOLOGY-00-METHODOLOGY-MAP-FB6E8F948941`

- 代表主张：正式 MD 第 47–54 行把“起心动念 → 经营理念 → 人与组织 → 事业定义 → 市场定位 → 战略选择 → 长期成长”列为核心链。现存 B2 `global.jsonl` 第 151 行、`chunk_id=PBM-EVID-SRC-GLOB-07-0012` 把起心动念、现代经营、政策与体制、事业结构串作全局经营链；B5 `philosophy.jsonl` 中 `PBM-EVID-SRC-PHIL-01-0019/0022` 支持“经营理念、资金、人和 Know-how”的关系。它们是**经过清洗的派生段落**，只支持链路局部构件，不证明完整七步顺序来自同一原始课程页或经过 2026-09-28 负责人正式接受。
- 来源身份/版次：B1 说明原始课件/HTML/PDF 文本未复制入项目，保留的是 2026-07-22 清洗概览、段落 JSONL 与 B9 的原件哈希记录；原始 29 件材料的现存字节、作者/版次与再用许可未在九 SOURCE 内逐件复核。正式 MD v1.0 于 2026-09-17 机械生成，`source_date/effective_from/last_verified_at=null`，`review_due_at=2026-09-17`。正文内旧元数据 `status: active` 不能覆盖外层 `review`。
- 适用/权利/隐私：可作为 PAISHU 内部经营诊断框架候选；不可当作企业普遍因果定律或商业业绩事实。源段落涉及外部企业、课程概念和第三方方法，原文再用权与独特案例许可未证；清洗标签不能证明保留 940 段全无敏感信息。
- 七类处置主候选 `unknown`：若取得原课页位、PAISHU 方法定义及许可，可逐命题 `supplement` 证据和适用条件；无明示同范围替代证据，不能 `replace`。**正式修订 hold、激活 hold**。最小下一证据为一份可重算的原始课程/出版物版本及其七步结构页、各分支出处、权限和负责人对现行框架的回执。

### 2. `KB-52-AI-CONTENT-ENGINEERING-COURSE-TOOL-PLATFORM-REGISTER-E2F788EAEFE0`

- 代表主张：正式 MD 第 44–60 行把 Claude 用于差评聚类并要求按任务替代。C2 `course-material-current-20260729.json` 的 `ACE-067`（课件源 slide 65）确有“把差评原话给 Claude 分析、人工核查 Top10/Top3”的旧课程步骤；`ACE-048`（源 slide 46）要求巨量算数核选词。它们证明**2026-07-29 投影中的教学引用**，不能证明任一供应商在 2026-09-28 的版本/价格/权限、结果准确率或当下可用性。正式登记的“当前静态图只走 GPT-Image 治理链”是 PAISHU 后加运行边界，不能归因于旧课件。
- 来源身份/版次：C4 记当时 227 页 PPTX、同版 PDF、2026-07-29 投影 C2；C3 为 2026-07-08 的 229 项历史投影。桌面 PPTX 当前本机 SHA-256 为 `785abff131861653fc937b7701173b28ea42f251878bb1b5f458f68d9f0ae9df`，与 C4 登记的 `a30038766febbc7a9b19e3a69f60c4e39268e266c59ebda1bc028bfb80ccdb2f` 不同；同路径 PDF 当前 `a906f6f20a80654392dd4517bdc63f6a3f358412265c677832ed28a37fe36356` 与登记一致。六个登记 SOURCE 本身均未漂移；它们并不证明已变化 PPTX 与 C2 投影仍同版。正式 MD v1.0 `source_date/last_verified_at=null`，旧内嵌 `active` 不生效。
- 适用/权利/隐私：此表可内部查“历史课程提到什么工具”，不能执行账号登录、原话上传、模型购买或平台爬取。C2 的差评原话、竞品记录和客户材料涉及消费者/平台数据与第三方服务条款；课件和第三方品牌/素材的商业再用权未逐项核。平台功能变化快，需按具体任务当日官方来源和授权验证。
- 七类处置主候选 `unknown`：历史工具引用与现行供应商中立任务框架可在明确时间/作用域后 `coexist`；隐私、权限和平台日期可作为 `supplement` 候选，不可将任一旧工具名单 `replace` 当前路由。**正式修订 hold、激活 hold**。最小下一证据是 PPTX 版次回执、按工具/任务核当前官方能力和条款、用户原话处理许可及 PAISHU 对该版课程表的接受。

### 3. `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-GAPS-REGISTER-0DA0ECC27866`

- 代表主张：正式 MD 第 42–58 行称具体待补字段 9 处、说明性标记 1 处、总方括号标记 10 次。本轮从 P2 清洗整合课件逐行重查：第 41 行是说明性 `[待补充]`；第 184、257、490、522、568、602、674、686、729 行各有一处具体待补字段，合计 9。P1 `gap_accounting` 的 9/1/10 与真实 P2 行位相符。此结论限**当前 P2 v1.0 文本**，不表示九项已经由真实业务证据填妥。
- 来源身份/版次：P1 记 P2 为 914 行、2026-08-10 清洗定稿的 v1.0 源，并标本地历史 QA receipt 的旧哈希与现行源不一致；P2 真 SHA 已表列。P1 指向的旧输出路径 `output/personal-operating-growth-course-20260810/从能力到增长系统-整合课件全文-v1.0.md` 本轮 `test -f` 不存在，因此不能独立复算当时交付文件或追认未保留版次。正式 MD `source_date=null`、`last_verified_at=null`，旧内嵌 `active` 不是正式状态。
- 适用/权利/隐私：这九项多数直接涉及讲师经历、账号后台、薪酬/分润、顾问话术、客户案例和知识资产权限；报告只记录**缺口**，不补造数据或发布承诺。P2 为 PAISHU 内部课程源，外部教学/商业转售和具体学员资料许可仍需对应回执。
- 七类处置：具体缺口和说明性标记应 `coexist` 并保持区分；若取得真实业务资料，按字段 `supplement`，但本轮九项仍待补，整篇当前适用关系为 `unknown`。没有来源证明应 `replace` 原课或整篇 `no_retain`。**正式修订 hold、激活 hold**。下一证据是九字段各自的真实输入、负责人确认、可公开/内部范围及复审日。

### 4. `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-RAG-CARDS-462A04BC743D`

- 代表主张：正式 MD 的 `POG-QA-002`（第 45–50 行）用两段乘法描述触达和有效线索；P2 第 78–86 行有相同两段表达，并明确“不是精确统计公式”“不是财务预测”。因此可核为**课程内诊断比喻**，不能把乘数当可测量的客观因果系数、收入预测或平台保证。其余 11 张问答卡未因本条定位而获得全篇核验。
- 来源身份/版次：同 P1/P2 的 2026-08-10 清洗 v1.0 课程源；现行 P2 可读且 SHA 相符，原 output 同名文件本轮缺失，正式 MD 2026-09-17 机械生成、`source_date/effective_from/last_verified_at=null`。每张卡虽带 `source_ref` 章节，但旧内嵌 `active` 和“confidence 高”不能代替来源与现实业务验收。
- 适用/权利/隐私：限内部课程方法与检索候选。若公开问答涉及客户评价、真实服务结果、账号后台或私域成交，应取得本人/客户材料权限并排除敏感信息；当前四索引关联不能自动给 RAG 对外复述许可。2026 年的平台分发、投放或转化表现也未由 P2 当前实测证明。
- 七类处置主候选 `unknown`，对已定位的课程历史问答可考虑逐问 `supplement` 源行和“诊断比喻”标签；缺口与旧课程并存，不构成 `replace`。**正式修订 hold、激活/向量 hold**。下一证据为 12 问逐条来源/例外表、真实业务样本、访问范围与负责人对具体版本的接受，再跑真实检索问法及权限负例。

## 阶段结论和影响

4/4 ID 的代表主张已由本轮新查到的 JSONL chunk、课件 ACE slide 或清洗课程具体行位确认**局部来源关系**；原始商学 29 件未保留、AI 工坊桌面 PPTX 与登记版漂移、个人经营旧 output 源不在原路径，均使版本/权利/现时适用不能一并审结。主候选 `unknown=3`（商学总图、工具平台表、RAG 问答）和含 `coexist/supplement` 的待补字段记录 `1`；没有确定 `add/replace/conflict/no_retain`。上述类目是当前命题级建议，不改变 `review/internal`。

**可直接正式修订 0/4、正式激活 0/4、向量/外发 0/4。**修订候选可先写有界计划，但必须逐 ID 冻结新证据与具体目标、SOURCE 批次、MD/四索引前态、独特知识保留和影响范围。已知消费者包括本资产索引、课程问答与将来的 RAG/内容制作；跨资产引用闭包未知，正式验证器及真实检索负例未运行。本次仅新增本报告；KB、SOURCE、四索引、r09、矩阵、控制页、状态、访问级别、数据库、向量、Provider、Portable、Live、Current 均未改。

<!-- PAISHU_META created_at=2026-09-28 updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-governance-evidence source_hash=sha256:8af582577e5628a95e8fe865609131e71aaf1e105a37f804972a71a3e7edc8f1 freshness_status=review supersedes=none superseded_by=none -->
