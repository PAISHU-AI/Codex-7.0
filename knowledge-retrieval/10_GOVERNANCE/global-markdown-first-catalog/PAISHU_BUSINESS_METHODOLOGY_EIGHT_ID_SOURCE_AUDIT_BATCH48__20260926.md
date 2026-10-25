# PAISHU 商学方法论 8 ID 来源审计（Batch48）

- 核验日：2026-09-26（Asia/Shanghai）
- 范围：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 中 `paishu-business-methodology` 的 8 个 `internal/review` ID；资产内另两份 `active` 文档不在本批结论范围。
- 方法：读取 8 份正式 MD、局部和全局 `SOURCE_INDEX`、10 份登记 SOURCE 实物、来源清单与段落样本；实算 SHA-256。另读取华为 2025 年报官方页面中的有限数字。没有取得 29 份上游 HTML/PDF 原件，也没有对其历史 SHA、权利或全文作独立复核。
- 结论：8/8 正式 MD 与 r08 字节指纹一致，10/10 登记 SOURCE 与局部及全局 `SOURCE_INDEX` 一致；这只证明当前登记链的字节一致。8 ID 均维持 `review / pending_review / internal`，使用策略为 `hold`，不构成知识激活、公开引用或发布许可。

## 冻结定位与字节校验

资产根：`knowledge-retrieval/50-方法论与交付层/51-方法论与已验证规律/paishu-business-methodology/`。r08 JSON 实算 SHA-256：`3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。下表为正式 MD 的实算值，逐项等于 r08 的 `current_document_sha256`；ID 前缀均为 `KB-51-PAISHU-BUSINESS-METHODOLOGY-`，路径均在资产根的 `10_知识文档_KB/`。

| ID 后缀 | 正式 MD 文件 | 实算 SHA-256 | 审计结论 |
| --- | --- | --- | --- |
| `00-METHODOLOGY-MAP-FB6E8F948941` | `00-methodology-map-fb6e8f948941__20260917.md` | `88e7f243953742670ff6db7c6f42c23b371459fb8cb81c9a3e264680025d7ea9` | `hold`：三层总图是 PAISHU 汇编判断，未建立逐条原件与权利链。 |
| `02-GLOBAL-OPERATION-8AE07DDBAE22` | `02-global-operation-8ae07ddbae22__20260917.md` | `5a53d845d3fc38d169bd23c71cac27fadc589c85e0ead109e7e1ba4e71808fd2` | `hold`：PBM-201–207 是方法判断；GLOB 来源段落可定位，普遍因果和当前适用性未独立验证。 |
| `03-STRATEGIC-OPERATION-30C2E5C702A9` | `03-strategic-operation-30c2e5c702a9__20260917.md` | `9120741b077ad70ef050fb776d4f1a8145a019e1c39acbbab5d25cd66dc51cf8` | `hold`：PBM-301–307 可作待审框架；第 46 行指向旧 `business-format.../kb/` 的相对路径在当前位置失效。 |
| `04-COGNITION-AND-CASES-370780FFCF0C` | `04-cognition-and-cases-370780ffcf0c__20260917.md` | `01d1c5451bbe0510777d380dcfbf474c57b6ac110e63207ca702c8956770ec7c` | `hold`：PBM-401–404 的旧 `source_ref` 发生明确题名错配，案例与数字另需一方证据。 |
| `06-PARAGRAPH-EVIDENCE-INDEX-FF501D657F42` | `06-paragraph-evidence-index-ff501d657f42__20260924.md` | `6a30b59085fe9afa0e6b5ddd8ec109f2f61ba7e372493d4324fc3dcc02856cec` | `hold`：940 行及 153/301/183/303 分组可重复计算，不能推出 940 条事实有效。 |
| `QUALITY-REPORT-71EC87B6ED69` | `quality-report-71ec87b6ed69__20260917.md` | `87e267da04cbf2c1d96606e2d44b09057ed6a95bfc1617b08226de479578f1eb` | `hold`：正文继承旧“active、可内部检索”结论，与正式 `review` 和 r08 不同；报告未复核原件。 |
| `RAG-CARDS-AF986A69B9F1` | `rag-cards-af986a69b9f1__20260917.md` | `7fb5ab42c4e739c653dc19303ca6acb72c303f3ca319adf4fcaa3e53b57f188d` | `hold`：Q001–Q006 继承 PBM 判断及旧 `active` 元数据；Q007 的旧相对引用路径失效。 |
| `TERMINOLOGY-34CEB5D68C5A` | `terminology-34ceb5d68c5a__20260917.md` | `601a6c9cd0402ec10954ae36d5c960d84cb7d2be9b961c6038d385b5dd28a71c` | `hold`：术语属编纂定义；内嵌旧 `active` 元数据和 `business-format.../kb/` 路径不可作为当前证据。 |

8 份正式 frontmatter 均写 `status: review`、`freshness_status: pending_review`、`last_verified_at: null`、`review_due_at: 2026-09-17`。正文中的旧 `status: active`、`last_reviewed: 2026-07-22/08-05` 和 `PAISHU_META freshness_status=current` 是被机械迁入的历史文字，不能覆盖正式状态。第 06 份的现行版本是 `20260924`，旧 `20260917` 版不在本批 r08 当前路径。

登记 SOURCE 的实际文件及实算 SHA-256 如下。`SRC-20260917-001-*` 均位于资产根 `00_知识源文件_SOURCE/SRC-20260917-001/`；末项位于 `SRC-20260924-001/`。每个值均与局部、全局 `SOURCE_INDEX` 相同。前九项在 8 个 ID 上采用资产级共挂；第十项只关联第 06 ID。

| SOURCE ID 后缀 | 登记文件 | 实算 SHA-256 |
| --- | --- | --- |
| `001-01` | `extraction-summary.md` | `5aad76c34f100ae45a64630fd878c096bfbd9d030c0039fb83de5224a7fc9c98` |
| `001-02` | `paragraph-evidence/global.jsonl` | `68b23fc26df6bc140ac3700819a710432872c10bd3bc5c80dab2ffb07a433967` |
| `001-03` | `paragraph-evidence/paragraph-evidence-manifest.yml` | `f805375eb6c73033241a03364be19127c6f9ec72516673941e8fdc3ef4247f58` |
| `001-04` | `paragraph-evidence/paragraphs.jsonl` | `886413f6d1d25a1e31edfe230a50552639850c111daea0618e6bd0d2c18720d7` |
| `001-05` | `paragraph-evidence/philosophy.jsonl` | `7ae4bde242bb79b8deee115a9c8a8e9a12ed888cb4214d2fcc6b68831a7e05ad` |
| `001-06` | `paragraph-evidence/rejected-spans-summary.yml` | `7cf48acafc4e1910dd21a13454ef628f4e4987e950f139658e65593d7a0c3de5` |
| `001-07` | `paragraph-evidence/strategy.jsonl` | `821837bd0034ac1b4ba799b4605a2ec4d3f446232a2af9ce49ffef4fb2d21c22` |
| `001-08` | `paragraph-evidence/supplement.jsonl` | `6c3fc174fc55ecb960d35711fe917f8a558c27bee65e5337d1cb0e179ca3809d` |
| `001-09` | `source-manifest.yml` | `70834aa62fb4144c377fed1de5da3452f47e38e41a96b2a20cca3ba1faaabb28` |
| `20260924-001-01` | `SRC-20260924-001/README.md` | `13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658` |

## 来源、事实与权利判定

1. `source-manifest.yml` 写明 `raw_source_copied: false`，列出 29 个上游 HTML/PDF 的旧 `source_sha256`、脱敏题名和抽取字符数；`extraction-summary.md` 也称原始课程全文未复制。登记 SOURCE 实物是 PAISHU 的抽取、段落与清单，不是那 29 份原件。本轮没有可读取的上游原件字节，故不能重算那 29 个旧 SHA，不能确认同版、原作者、授权或原文完整性。29 条中的 3 个 PDF 在逐段清单为 0 段；其旧摘要不能代替 PDF 页面核验。
2. 文档性质是 PAISHU 品牌下的框架化汇编与再表达。品牌、`owner: PAISHU`、旧“PAISHU Knowledge Steward”及脱敏处理，只能说明资产管理或编辑归属，不能单独证明全部概念原创或拥有上游课程、案例、引文的再用权。GLOB/PHIL/STRAT 段落与旧课程材料相连；SUPP 既有 PAISHU 品牌分析，也有对华为、星期六/遥望、马斯克等第三方事实或说法的二手表达。公开课、销售页、完整文本复用及可识别案例需分别审事实和权利。
3. 第 04 ID 的 `PBM-401` 标 `SRC-SUPP-01`，清单该项却是“华为的商业模式”，与该条“认知即命运”主题更接近的清单项为 `SRC-SUPP-05`；`PBM-402` 标 `SRC-SUPP-02`，该项实际是星期六/遥望 PDF，三棱镜主题在 `SRC-SUPP-04`；`PBM-403/404` 标 `SRC-SUPP-05`，它是认知文章，案例诊断的候选线索在 `SRC-SUPP-02`。这是题名与段落层的 `citation_mismatch`，候选线索尚未等同于已修复的引用。
4. 第 03、RAG、术语文档中指向 `../business-format-and-value-chain-boundary/kb/01-definition-and-boundaries.md` 的旧相对引用，在现行位置不能解析。当前另有 legacy `06_RESEARCH/.../kb/` 与已登记的 `51-方法论与已验证规律/.../10_知识文档_KB/` 版本；需按当前四索引和版本关系选定证据，不可把碰到的同题文件直接替换进去。
5. 第 06 ID 的 `paragraphs.jsonl` 经 JSON 解析为 940 行，分组文件 153+301+183+303=940，且 `source_id:paragraph_index` 未发现重复。这证明内部定位结构一致。JSONL 自身仍含旧 `status: active`、`sanitized-active-internal` 和未经独立核验的公司数字、结论，不能继承为正式 `review` 文档的采信状态。`SRC-20260924-001-01` 是知识根 README 快照，不是课程原件。
6. 有界一方交叉核验：`SRC-SUPP-01` 段落 2 中“华为 2025 年营收 8,809 亿元、研发占比 21.8%、KPMG 审计”与[华为 2026-03-31 官方公告](https://www.huawei.com/cn/news/2026/3/annual-report-2025)一致；[华为 2025 年报页面](https://www.huawei.com/en/annual-report/2025)给出收入 880,941 百万元、研发 192.3 十亿元和分业务/地区口径。这只支持所列数字的该年该口径，不证明 `SRC-SUPP-01` 其余“股权致胜”“制裁后变宽”等因果判断，也不解决上游文件身份和权利。星期六/遥望 PDF 中“近四年亏损超 30 亿”等数字本轮未逐项核对对应公司一方原始披露，维持待核。

## 处理边界与下一安全动作

本批是来源审计记录，`mutation_authority=false`。对 8 ID 的统一处置为 `review/hold`；其中第 06 ID 的行数命题可在当前登记文件范围内记为结构性 `supported`，华为个别 2025 年报数字可作有归因的 `qualified` 命题，均不改变整份知识的状态。

由知识负责人先定位 29 份上游原件或获授权的同版副本，核对原作者、日期、版本与再用许可；随后按条修复 PBM-401–404 的证据映射、失效的业态交叉引用、旧 `active` 口径，并为可识别企业案例和数字建立一方证据。完成来源与现时适用性审查后，再单独决定任何状态、索引或投影变更。

<!-- PAISHU_META updated_at=2026-09-26 last_verified_at=null authority_scope=project source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=review supersedes=none superseded_by=none -->
