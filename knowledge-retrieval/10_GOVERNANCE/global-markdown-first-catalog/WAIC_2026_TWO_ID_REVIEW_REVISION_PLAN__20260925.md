# A1 计划｜WAIC 2026 索引与行业卡同 ID v1.1 待复核修订

- 冻结时间：2026-09-25 19:26（Asia/Shanghai）；知识库唯一负责人：PAISHU；`mutation_authority=false`。本文只提出本地精确事务，尚未修改正式知识、索引、目录或投影。
- 唯一目标：`KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E`（下称 00）和 `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83`（下称 02）。资产根 `A=knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/`；全局目录根 `G=knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。
- 依据已独立验收的 [Batch29 两 ID 来源核验](WAIC_2026_INDEX_INDUSTRY_CARDS_SOURCE_REVIEW_BATCH29.md)，真字节 SHA-256 `696417c5a61bedb397b4be1ccc925d0b072943c552807840fc4171a1057e5486`。230 页 PDF 是华信咨询整理的第三方演讲汇编；Batch29 只做 230/230 页机械文本定位、9/230 页视觉抽查和有界一方交叉，不构成全篇逐句验收、WAIC 官方全文、演讲授权、现时适用性或医学/投资效果证明。

## 版本、空位与不变式

两 ID 在资产 `VERSION_INDEX` 各仅有一条 `version=1.0, is_current=true`，当前正式文件分别为 `A/10_知识文档_KB/00-index-90dd1b44b31e__20260917.md` 和 `A/10_知识文档_KB/02-industry-cards-3268091d5a83__20260917.md`。拟议当日首份新版为 `A/10_知识文档_KB/00-index-90dd1b44b31e__20260925.md` 和 `A/10_知识文档_KB/02-industry-cards-3268091d5a83__20260925.md`，各 `version: "1.1"`；同日未有先行发布，不预填 `__r02__`。本计划、两新版及拟议收据 `G/WAIC_2026_TWO_ID_REVIEW_REVISION_RECEIPT__20260925.md` 冻结时均为 **ABSENT**。任一新路径占位或执行日不再是 2026-09-25，停止并重拟文件名、版本与前态，绝不覆盖。

两新版 `generated_at`、`updated_at` 取执行当日本机 Asia/Shanghai 实际日期；旧 v1.0 原字节保留。新旧 `id/knowledge_id`、题名、`owner: PAISHU`、`status: review`、`freshness_status: pending_review`、`access_tier: internal`、`knowledge_types: [fact, judgment]`、按原顺序的两个 `source_ids`、主 `source_ref`、`source_date: null`、`last_verified_at: null`、`last_reviewed: 2026-07-24`、`review_due_at: 2026-09-17`、`effective_from/effective_until: null` 与标签成员不变。过复核日只表示待复核；不能据 PDF 文件时间或网页报道给源文补一个未经原件明示的 source_date。新版 `supersedes` 指本 ID 的旧相对路径，旧 VERSION 行 `superseded_by` 指新版且非当前，新增行唯一当前；旧正式 MD 不改。

新版虽被资产/全局索引选为 **current version**，仍是不可当作已核验、已生效或可向量发布的 `review`。必须纠正 v1.0 正文中的 “non-current review candidate” 误导句。源文或旧 Core 中的 `confidence`/内部 status 只算历史整理标记，不能覆盖正式 frontmatter 状态。本事务不新增 SOURCE、访问级别或外部引用到正式 `source_ids`；Batch29 的网页交叉仅为本地治理证据，绝不能补成已登记原件或分发权利。

## 候选正文的可复核差异

原则：保留 v1.0 和两登记 SOURCE 作为历史证据；v1.1 在 `Core knowledge` 重新写清用途、归因与限定，不把旧无归因的普遍断言继续当事实检索。原核心主题、五个术语和八张卡的 ID/标签/场景导航保持可识别，不增加实测数据、讲者逐字引语或新事实；若执行时无法逐项复读 PDF 文件页序，停在 `review` 并改计划，不猜页码。所有页码须标为 **PDF 文件页序**；所抽页印刷页码与文件页序相差 8，不可混称。

### 00：五术语与总体句

新版可保留五术语作为 **PAISHU 工作定义**，在每行并列 `PDF 文件页序 / 汇编所署讲者或论坛 / 证据类型 / 限定`：智能体依相关演讲页重新选定可核定位，具身智能 145–149（多位讲者，PAISHU 跨段概括）、世界模型 157–159（汇编归朱军，演讲者路线）、企业 AGI 215（汇编归韩歆毅，论坛标题与企业自述）、端侧 AI 177–180 与 219（高通/面壁/林松涛的终端论述）。逐行不得把工作定义称 WAIC 官方词典，不能从“谈及工具/物理交互/视频/企业数据/终端”推出普遍成熟度、权利或商业效果。智能体对应的精确讲者和文件页序若在执行前仍不能定到可复核段落，须明标 `待补充`，不可用“全大会共同定义”补洞。

旧“WAIC 相关演讲的共同叙事”“行业关键词正在转向”“已进入真实产业闭环竞争阶段”须在 v1.1 主表达中改成“PAISHU 基于本批所核选定演讲作的样本内综合判断”；并列说明未对 230 页全部演讲逐页编码统计，不能代表主办方或全部讲者共识。可引用大会主席声明的宽泛议题作狭窄外部交叉，不能用它确认本第三方汇编的逐句准确性或全部产业阶段判断。`一页定位` 从“判断产业定局”降为内部研究导航；旧无归因句仅在 v1.0 留存，不在 v1.1 作为裸事实复述。

### 02：八卡逐条类型与高风险保留

v1.1 每张卡保留 `WAIC26-C01`—`C08` 稳定卡号、主题和原有导航用途，但将 `核心判断` 明确区分为“汇编所述讲者主张/企业自述/PAISHU 综合/预测”，新增 `PDF 文件页序、汇编署名或场次、非证实边界`。原 `可用场景` 与 `内容角度` 只能标为候选使用建议，不能变成已发生行业结果。对本批未获一方精确演讲日的卡，只写“2026 大会 7 月会期汇编”；不由 PDF 封面月份推断每位讲者日历日。

| 卡 | 候选原件定位与归因 | v1.1 必须保留的限定或 hold |
|---|---|---|
| C01 企业智能化 | PDF 215；汇编归韩歆毅/蚂蚁集团 | 企业数据/流程为讲者论述；“护城河不是购买模型”的因果对比属 PAISHU 综合，未核企业生产力实测。 |
| C02 具身机器人 | PDF 145–149；具身论坛多位讲者 | “可靠、低成本、真实任务拐点”不是本批量化结果；**投资判断 hold**，不得出具投资推荐。 |
| C03 世界模型/视频 | PDF 157–159；汇编归朱军/生数科技；其企业一方页仅窄交叉其本人演讲 | 路线与未来价值属讲者/企业主张及前瞻预测；不能称已实现物理智能效益或 WAIC 官方技术路线。 |
| C04 算力 | PDF 226；汇编归戴国浩/无问芯穹 | “堆卡→优化”归因于该讲者；采购成本/效率优劣须另核实时数据，不当全行业定论。 |
| C05 端侧/个人入口 | PDF 177–180、219；高通/面壁与汇编归林松涛/腾讯 | 端侧形态/端云协同可追；“未来入口不是 App”是预测，**hold**，不能写当前用户行为事实。 |
| C06 医疗 AI | PDF 150、221–222；医疗论坛与汇编归王国鑫/京东健康 | 仅证明企业如此介绍产品；可信推理、辅助诊断/医生收益、评测数字都未获临床独立证明，**医疗效果 hold**，不得用于医疗建议。 |
| C07 招聘/组织 | PDF 223–224；汇编归白岩/智联招聘 | “未来十年筛选→动态匹配”是讲者预测，**hold**，非既成劳动力市场统计。 |
| C08 Robotaxi | PDF 229–230；汇编归韩锋/如祺出行及邻近讲者 | 调度/云控/兜底是运营论述；不证明盈利、安全事故率或现行审批合规。 |

`Evidence and source mapping` 对每条列原登记 `SRC-20260917-001-01` 的文件页序；`SRC-20260917-001-02` 仅说明第三方汇编血缘，不当第二个独立演讲证明。汇编内微信/媒体链接仅是引用线索，未逐条打开的不写成已核一方原稿。`Conflicts, uncertainty...` 与 `Usage boundary` 集中列第三方整理权利、演讲者原话/日期、行业现时性、C02/C05/C06/C07 hold；维持内部待复核与对外转载/课程化权利门。首页索引到“01/02/03/source/”的旧导航如果指向不存在的 legacy 相对路径，执行时仅可用现有已登记 current 文件/真实 SOURCE 相对路径纠正，不能另造来源或改邻近 ID。

## 冻结前态与精确写集

下列值均为计划生成前真字节 SHA-256；执行前逐项机器重算。`A/` 与 `G/` 按首段定义，未列的路径无写权限推定。

| 路径 | 前态 SHA-256 | 角色 |
|---|---|---|
| `A/00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` (`SRC-20260917-001-01`) | `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025` | 230 页第三方汇编，只读原件。 |
| `A/00_知识源文件_SOURCE/SRC-20260917-001/source-note.md` (`SRC-20260917-001-02`) | `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` | 只读血缘说明；报告/计划不复制其中私有绝对路径。 |
| `A/00_知识源文件_SOURCE/SRC-20260921-002/waic-2026-trend-verification.md` | `a5401b8f716d4979c486ce4c463936c1f9b7d5b694dc4d716141a58edaf1713d` | 邻近 01 的历史核验，只读，不给 00/02 代签。 |
| `A/10_知识文档_KB/00-index-90dd1b44b31e__20260917.md` | `03d45660dd5d539db1139f1215bca11d7dc5344f465bf162ac4ceef53bc6cbba` | 旧 00 v1.0 只读。 |
| `A/10_知识文档_KB/02-industry-cards-3268091d5a83__20260917.md` | `21e8bdb88fb97a792501084c929e3b475d59b7033b309c484841e208753fe97c` | 旧 02 v1.0 只读。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `c29a67914c754fbfbaba900f37a620291dadc66d333f0cb917daf375626e3657` | 写：仅两 ID current_version/file。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `1e3da4e6a2b6cd0d249bfd012e6b79fe3767abfe7c4eb2cb7caf3248887949ee` | 写：两旧行非当前+两新行当前，链条双向对应。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `2f2732b7ef88304650ada92f4345dd5d7d4776416640b7b566ff80401ae1ea71` | 写：仅受两 ID 影响的 current_files/updated_at；标签成员不变。 |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` / `G/SOURCE_INDEX.md` | `e9a21eba54d62b9efbffa70b00cc597c9ca7ba64dc68fb5b513aa7af7592ca31` / `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` | 只读，两个登记源 ID/哈希/反向关系不变。 |
| `A/20_治理索引_GOVERNANCE/GOVERNANCE.md` | `ef71dcd9c3e1a471449d1aeb3b52d6ee4f0ea3484735c727b5a3f94099b8479c` | 只读；治理事实由新 MD 自述和执行收据承载。 |
| `G/KNOWLEDGE_INDEX.md` / `G/VERSION_INDEX.md` / `G/catalog.json` | `a2200913641a2aa269976b2b0ef2f4652e3bbb4fdd7ba18bc7d9ec26bc775b82` / `5803924911c6e0a62ba0451f6ec1f6ba8b3a736c34b94df04bc9104555ff623e` / `d7fbe3179775f11cfac8daf1507c9f276974f90ad00af2301e6cfa1984388d17` | 写：只允许两 ID 的路径/版本链及确定性目录 digest 变化。 |
| `G/TAG_INDEX.md` / `G/ASSET_INDEX.md` / `G/REVIEW_QUEUE.md` / `G/README.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` / `a7a303159ae44aed3259a83f67c12e7ce6dd6fd59c2d2fa6fbea36ce6f391de9` / `e16cc58d81290f9c7499511ce7666819383e6e7987985979d26f7a81552ae656` / `2185676116fa431cb5caecc094488bc6f6bc49c8d404b6fe648de479ee4d8964` | 只读；重编译若产生差异停手，不扩写集。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `ac6947beb582f25be09a712093f33c6392e939ed386246cf83d9bcfaecb057ec` | 写：`exclude_globs` 仅增两旧 v1.0 精确路径，保留新版。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json/.md` | `565b9aea9a2b9de86b83db9dd2f055711c49422dad0f250be032a709a3c026c9` / `052fde56a43d8dc46b505065f08fa5d51a3ec0643f210a8e5a3240da967bbd4f` | 只读历史快照，当前记录含两 v1.0 路径/SHA；成功切换后明确过时。 |
| `scripts/build_markdown_first_global_catalog.py` | `aee2c8c5947caa19251adbd3e9c93b13ff4c12c4c8175735c6e2bec917b61ddc` | 只读构建依赖；不得直接让构建器改活动目录。 |

拟执行写集 **10 个精确路径**：两新正式 MD；资产 KI/VI/TAG 三项；全局 KI/VI/catalog 三项；知识根 marker 一项；新执行收据一项。既有写目标恰 7 项；执行前只在仓库外 `/private/tmp` 为这 7 项建 `mktemp -d` 可恢复备份并逐 SHA 核对。旧 v1.0、SOURCE、两级 SOURCE_INDEX、其他四份同资产正式 MD、全局 TAG/ASSET/REVIEW_QUEUE/README、r04、全库控制台、数据库、向量、集合、Provider、Portable、Live、Current 均排除写入。根线程独占全库控制台，本计划不绑定其易变 SHA，也不修改它。

## 执行门、旧台账续接和回退

1. **预检**：重算本计划 digest、Batch29 报告及上述依赖/写目标 SHA；证实两新 MD/收据仍空、当天真实业务日期、平台写权限、PDF 230 页、两 SOURCE_INDEX 条目的登记 SHA 等于源文件真字节、资产与全局 KI/VI/catalog 当前均指向两个 v1.0。任何漂移即停并重拟计划，不能用文件名“较新”绕开版本链。备份仅 7 个既有写目标，逐份哈希相等后才允许写。
2. **本地修订**：用 `apply_patch` 新建两 v1.1；对 5 术语/8 卡逐项复核 PDF 文件页序、汇编署名及证据类型，对无确切讲者/日历日的条目标缺口；保留历史事实的可追踪性但纠正裸的官方/行业普遍化断言。资产 KI 每 ID 仍唯一当前，VI 新旧显式替代，TAG 只切两路径。SOURCE_INDEX 不变；根 marker 只排除两旧 v1.0，不能排除新 review 文档或邻近已 active 的 01/04。
3. **目录编译**：先在仓库外临时输入/输出上运行固定构建器，独立比较候选与活动目录，仅 `G/KNOWLEDGE_INDEX.md`、`G/VERSION_INDEX.md`、`G/catalog.json` 可有预期差异后才精确提交。catalog 仍 763 个唯一当前 ID；两目标只变 current document_path 与版本相关记录，`source_ref/source_ids/status/freshness/access_tier/主分类/tags` 不变；其他 **761 ID** 的 current record 全字段不变。全局 SOURCE/TAG/ASSET/REVIEW_QUEUE/README 任一差异立即停。
4. **r04 续接**：r04 两文件保持原字节，成功后只作 2026-09-25 带 digest 的历史快照；它的两 WAIC current path/SHA 不得再被后续自动续跑当当前前态。执行收据精确记录两新路径、实算 SHA、原 source_ref、r04 原 SHA、前后目录/marker SHA、其余 761 ID 不变、`review_other=99` 与 763 唯一 ID 不变，并提示根线程更新全库控制台指针。后续单独用现有确定性 refresher 为 **这两个 ID 一次性**生成 r05 JSON/MD；不在本事务覆盖 r04 或制造两个伪顺序快照。
5. **验收**：正式 MD 预期 771→773，资产 80、来源 853、索引 320；`validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 必须 0 错，既有 review 风险 74/8/1 不扩大。在线 G10 仅单次命令取消 `HTTP_PROXY/HTTPS_PROXY`，要求 0 Finding/0 mutation、80 清单无缺失；核两旧 MD/两 SOURCE 真字节不变、新版 review 不在 internal 活动向量清单。机器结构通过不等于权利批准、230/230 语义验收或新知识激活。
6. **失败回退**：任何前态、页序/归因、权限、目录差异、validator 或 G10 门失败，仅用已验证的仓库外备份恢复 7 个既有写目标；本事务新增的两 MD/收据只移到同一仓库外可恢复位置，不触及其他作者文件。复核旧 v1.0 仍唯一当前、基线哈希、Markdown/G10；报告失败、回退状态及剩余风险，不扩大写面。

**停手条件**：无法确认某行来源却填确定页码/讲者；把汇编称官方全文/全部讲者共识；将 C02 投资、C05 App 预测、C06 临床效果或 C07 十年预测写成已证事实；新增未登记来源、改 source_date/last_verified/status/tier；同日路径占位；两 ID 外任何当前记录漂移；目录或索引非计划差异；写权限/备份/在线对账失败。本计划不授权激活、外部发送正文、向量写入、版权/再分发许可、医疗/投资建议、Live/Current 或删除原件。

## 计划阶段只读验收

本批仅新增本计划。落盘后运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`、80 资产/853 来源/771 正式 MD/320 索引、0 errors，既有风险 74/8/1。在线 G10 以单次 `env -u HTTP_PROXY -u HTTPS_PROXY` 只读运行：`ok=true`、0 Finding、0 mutation、80 来源投影文档/缺失 0、enabled extras 0。计划阶段结构验收不等于拟议 v1.1、来源权利或知识有效性已通过。

<!-- PAISHU_META created_at=2026-09-25T19:26:29+08:00 updated_at=2026-09-25T19:29:00+08:00 last_verified_at=2026-09-25T19:29:00+08:00 authority_scope=project-governance-plan source_hash=sha256:696417c5a61bedb397b4be1ccc925d0b072943c552807840fc4171a1057e5486 freshness_status=current supersedes=none superseded_by=none -->
