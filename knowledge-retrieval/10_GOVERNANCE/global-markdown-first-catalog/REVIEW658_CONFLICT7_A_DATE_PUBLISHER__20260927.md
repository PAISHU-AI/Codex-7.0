# REVIEW658 conflict7 A：2016H1 观察期与 2017.01 发表线索拆分

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；唯一目标 `KB-71-HEALTH-REPORT-6A68B7ABF369`。本报告只新增治理证据，不修改正式知识、SOURCE、索引、状态、访问级别、数据库、向量或发布面。
- 冻结选择 `REVIEW658_CONFLICT7_NEXT3_SELECTION__20260927.md` 实算 SHA-256 `81900a722bd8e65d269a7b0e71580c37ecf774dd0a785de3049de967616b66b8`，与绑定值一致。先按完整 ID 对选择的 MD/SOURCE 作现时实算，未把其他六个 conflict ID 纳入本报告。

## 字节与来源边界

- 正式 MD：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2016上半年保健品行业分析报告-1-6a68b7abf369-b18f75445643__20260917.md`；实算 SHA-256 `b12c2d650de163034bb5d4d09ea8ce83b762be915da7dd9463e7c1b39f69c22f`，`review/internal`、正式 `source_date:null`。
- 登记 SOURCE `SRC-20260917-001-0010`：`knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2016上半年保健品行业分析报告-1-6a68b7abf369.md`；实算 SHA-256 `f3a0c307aba42f73186cdaed524e1a9efbb13d6d65e6bb41c90135039d15fb1d`。这是 40 页 OCR 转写 Markdown 的现存字节，不是历史 PDF。
- SOURCE 第 5–7、51–57 行登记的旧 PDF 哈希为 `6a68b7abf369be0b6149ad9365037e5e5d49158bc02a69ba8d44f731ce5e5bcd`；本轮登记原路径不存在，旧 PDF 哈希无法重算。第 80 行/40 个页标记仅是历史转换页数，不是本轮实际 PDF 页数。当前未下载任何同题 PDF，也就没有当前候选件的实算 SHA-256。
- 旧专项：`HEALTH_R23_REMAINING115_B_IDENTITY_TRIAGE__20260927.md` 第 35 行已记本 ID `conflict/hold`，其现时 SHA-256 `c494f7c625d1f559878610f8473717e3c62a2433f724e78aaa663c3fb779ea77`；r23 的代表主张、一方版次、现时适用与 Owner 接受仍为 null。本轮不是重复新增一次“已经核过的一方版次”。r04 `nearest` 的 `KB-71-HEALTH-REPORT-83B64696352D` 也有同题、40 个转写页标记及封面 `2017.01`，但正文相似和页数一致不能替代两份原 PDF 字节与版次核对，亦不继承其结论。

## 字段裁决，不把两个日期混写

| 字段 | 本轮可见证据 | 裁决 |
|---|---|---|
| 研究/观察期间 | 原文件名和 OCR 首页题名均指向“2016 年上半年” | `observation_period_candidate=2016H1`；这是报告讨论对象的时期，不是报告出版日。 |
| 发表月份 | SOURCE 第 85–94 行的首页 OCR 可见 `2017.01` | `publication_month_candidate=2017-01`，OCR 线索，未获发行方同题原页确认；不应把它改写成 2016 年，也不应擅定 2017-01 的具体日。 |
| SOURCE 元数据 `publication_date` | 第 25 行自动记录 `2016`，但与首页月份字段性质不同 | `2016` 很可能由题名的研究期间误映射，不能作为已核发表日；不改原文件，只在治理证据中标冲突。 |
| 发行者/作者 | SOURCE 第 15–16 行均为“待核验”；OCR 首页仅可见模糊品牌印记 | `publisher_verified=null`；不可由被研究行业、引用站、课程分发站或相近报告推断发行者。 |
| 版本与页数 | 本地 OCR 转写 40 页；旧 PDF 已缺 | `first_party_same_version=null`、`actual_pdf_pages=null`；不能以转写页数代替实际读取的发行版 PDF 页数。 |
| 再用许可 | 未取得此题发行方版权页、开放许可或书面授权 | `reuse_rights_granted=null`（授权状态未知）；既有内部持有和外网相似文本不等于可发布/复制。 |

## 联网书目查证与未决

- 只提交公开题名、机构/日期关键词检索，未上传本地全文、会员资料或个人字段。`2016年上半年保健品行业分析报告` 的外网命中包括[第三方目录题名](https://www.m448.com/wd/3/hy2_14/7.html)，但它不是发行方原页，不能证明出版者、发布日期、页数或授权。
- 中国制造网官方域名可检索到[《2016年上半年药品行业分析报告》](https://service.made-in-china.com/actives/guide/part/111/708064/2016H1_Medicine.pdf)这一**不同题**材料；本轮打开该 PDF 超时，且即使能打开也不能把其发布身份/日期移植到本目标。对本目标未找到并实际读到发行者同题官方页面或 PDF；`official_same_title_access=not_found`。
- 未决项：正式发行者、原发布日/具体日、旧 PDF 是否与同题近似件同版、真实页数、版权/再用许可、关键数据底表与 2026 年现时适用。保健品市场数据与可能的功效描述为高影响内容，维持 `hold`，不授 `usable`；正式 `source_date`、`last_verified_at` 不刷新。

## machine_row

| knowledge_id | md_sha256 | source_id | source_md_sha256 | historical_pdf_present | observation_period_candidate | publication_month_candidate | publisher_verified | official_same_title_access | first_party_same_version | actual_pdf_pages | rights_risk_reviewed | reuse_rights_granted | use_policy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-6A68B7ABF369` | `b12c2d650de163034bb5d4d09ea8ce83b762be915da7dd9463e7c1b39f69c22f` | `SRC-20260917-001-0010` | `f3a0c307aba42f73186cdaed524e1a9efbb13d6d65e6bb41c90135039d15fb1d` | false | 2016H1（题名） | 2017-01（首页 OCR） | null | not_found | null | null | true | null | hold |

本机完成的仅是字段冲突拆分与证据边界核验。非目标不变；后续若取得**发行者同题**原页/PDF，须对实际文件实算 SHA-256、页数，核出版日和版权，并与登记旧 PDF 指纹分别记录，再由 Owner 裁决正式知识；本报告不触发自动改写。

<!-- PAISHU_META updated_at=2026-09-27T07:55:44+08:00 last_verified_at=2026-09-27T07:55:44+08:00 authority_scope=governance-evidence source_hash=81900a722bd8e65d269a7b0e71580c37ecf774dd0a785de3049de967616b66b8 freshness_status=current supersedes=none superseded_by=none -->
