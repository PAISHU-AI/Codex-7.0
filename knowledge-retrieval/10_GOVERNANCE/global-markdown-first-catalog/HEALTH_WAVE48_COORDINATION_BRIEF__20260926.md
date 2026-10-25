# PAISHU 健康研究 Wave48：12 项当前适用性与权利有界审计

- 业务日：2026-09-26（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 目标：对下面 12 个此前未见逐 ID 实质核验的 `review/internal` 知识，核对当前 Markdown 的高影响主张、日期/版本、可获得的一方更新、使用权利与安全用途。不是恢复历史 PDF 的任务。
- operational Primary：`paishu-cio-agent`；A/B 两个互斥子批各 6 项，分别只写自己的审计报告；Root 仅做最终验收与总控续写。分组不得越界或相互修改文件。
- 已核前态：r08 JSON SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；全局 SOURCE_INDEX SHA-256 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`；本资产 SOURCE_INDEX SHA-256 `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052`；catalog SHA-256 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`；根 marker SHA-256 `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`。
- 路径解析：`M=knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/`；`S=knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/`。每项的精确 `M` 文件名与 `S` 文件名由 r08 当前记录的 `current_document_path` 与其资产相对 `source_ref` 唯一确定，执行前仍需现场复算，不能只信本表。
- 12 项均为 `status=review`、`access_tier=internal`、`last_verified_at=null`、正式 `source_date=null`、`review_due_at=2026-09-17`。Root 独立实算下表 12/12 当前 MD 与 12/12 登记 SOURCE SHA，均匹配；SOURCE 为已登记 Markdown 转写，不等于历史 PDF 已找回。

| 组 | knowledge_id 后缀 | 当前 MD SHA-256 | source_id | 登记 SOURCE SHA-256 | 主张核查重点 |
| --- | --- | --- | --- | --- | --- |
| A | 49627E504A23 | d3e4b7ba2216d8fc3669ef57dc889e53aca740d881b1d3559f8a6455ac75e654 | SRC-20260917-001-0053 | 0c665784b5ee7c662b4c8426724c00b5395e1ea31c69547dd564d1318edf5d80 | 贝壳 2021 居家养老数据与趋势 |
| A | 5E856F4793ED | dfa92cac273d1a55fb10a7357b53b53ef03e17d7c3d0b408e26423173b377a1e | SRC-20260917-001-0206 | 15a6b08ee33d24e4b332fc7ab1f690d6b2459b95c2f2151ba8ce623563162e7b | Future Fund 2019 资产及回报口径 |
| A | 6111ACC30972 | 3127ce5c978d697417a00c29acb5b72c9cb51b9197703d2e59ab611f92cd4a9d | SRC-20260917-001-0162 | 72b999105082d9c29c5ed047914ea563471ea3a46788ca7c55db34aaf9e71d53 | 兴业险企养老社区 2020 运营判断 |
| A | 717340943B3C | 7b2a7491d7aa3d954e3ff1297f296af9e64ce09db3ac61192412a057ade25893 | SRC-20260917-001-0356 | 0cc00a4dd8e734eb3d08ec4883af09822962a512e890ee7be8c4ef4c18c45990 | 人口报告约 96% 居家养老口径 |
| A | 782D26F5AAEF | 5cef4d154a3d1bd38565abe2dd2974ebd86d7a70ef5be165c22aaadbb7f973e4 | SRC-20260917-001-0117 | 0ee7a6ee3adb9d77b1b5d8fc604d2707487ffe361e1db60a2aed8a3c3fb907a6 | 复旦/21世纪 2023 养老分期与适用范围 |
| A | 4234BF9362D5 | cd72ec6fbd22a9dcca4555bb1ab5389fe1216670c11f7f2dbcff5d588a96304a | SRC-20260917-001-0338 | ac70102e38a25b6d5ed412662a1a656c12650d3875a78e15b12e8d66ef29c8ea | 国海 2020 老年人口预测与实绩分离 |
| B | 63B72A2B83D6 | 85546a109225d4432261f799391e5fb9add5ff83acdb219299cbead7812fbd8f | SRC-20260917-001-0419 | 592dc9c70ca39f60a8768c65029f7db17f19060e139d082186c47868409df2a5 | 益普索 2025 功能食品分类、趋势和权利 |
| B | 715AFC403323 | d160ec6c5382edb9469fe67ad0f1e722840167800ad407808ff7146054e2d309 | SRC-20260917-001-0221 | 7f433665de55857eeec2a3c464185e63e1b16ac77262eb8a03fb012275ae91d0 | 中医诊所旧征求意见与正式现行制度 |
| B | 788D5CC18D23 | c03ebce0ded60ba87143433b785482713ab0a1b36cb0c11bf2ac61ff4be66e0b | SRC-20260917-001-0294 | 540307232b0da62702a14f3abc703be0d61ec5cffb22b6cec70b4aa8787dab0d | 2012/2013 基药目录旧版与后续版次 |
| B | 7FEEDA3A7718 | 52c21eaafc9a6e36a7fc416dee737d5dde073f2fbd11d4131332cb9ec9a829b4 | SRC-20260917-001-0220 | 6742509831e4b0cb04050da1b1d8f7aafb8492a83fb657b0d49f4ba7e61f54a9 | 医养结合旧政策及 2020 老龄预测 |
| B | 2CD9A68D404D | 6c275e64b60b69a04442bfa01e881fbfc49c17e482aa5ca657a2259d28fcba67 | SRC-20260917-001-0371 | 23e9c963f62459bfb53c26c021a35aa820fb3b645a95c0b6ad04ed7792c250af | 康复体系、盈利模式与当前政策 |
| B | 750383BC195C | 4c662e1df5447c7230a34c10735f5028d733f49c264821cc538169ecae880453 | SRC-20260917-001-0283 | f48373cd707b6eac6b131f04b2d6f83b34803106a5749e35af0d002c19fde572 | 方正 2017 康复器械供需和投资预测 |

## 去重与操作边界

CIO 从 533 条 `review_health_pdf_missing` 候选出发，扫描当前实质治理报告和人工语义矩阵（含 `HEALTH_FORECAST_118_SEMANTIC_REVIEW__20260926.md`、Wave18/Wave36），再对 12 个后缀反向检索 `docs/knowledge` 与本知识根；命中仅正式文件、登记来源、索引、review/remediation 模板、来源日期通用台账及全资产落盘收据，未见这些 ID 的既有逐项内容核验。此阴性仅限现有可检索文件，不宣称历史上绝无审阅。A/B 互斥，且不与 Wave18/Wave36 两批 ID 重叠。

每组只读联网查询一方权威来源及官方更新；记录实际读到的标题、机构、URL、日期、版次、若实际取得 PDF 才记录页数及真实 SHA。逐项抽取 1–2 个最影响当前使用的主张，区分“旧报告当时说过”与“今天仍成立”；只对已读原文给 `supported/partial/misleading/insufficient` 等判定和 `usable/qualified/hold/exclude` 用途。不得用网页检索摘要、文本相似或新报告代替旧版权/全文适用性核准。未获得外部 PDF 不作为格式审计失败，但未读正文也不可宣称版次/权利已核实。

允许新增：`HEALTH_WAVE48_A_CURRENTNESS_RIGHTS_AUDIT__20260926.md`、`HEALTH_WAVE48_B_CURRENTNESS_RIGHTS_AUDIT__20260926.md`，均位于本目录；CIO 只写集成验收 `HEALTH_WAVE48_ACCEPTANCE__20260926.md`；Root 只续写本目录 `FULL_LIBRARY_CLOSURE_CONTROL__20260926.md`。报告写入前再次检查本简报 SHA 与目标不存在/预态；尾部 `PAISHU_META` 的 `source_hash` 绑定本简报实算 SHA。若前态漂移则停，不能以新文本覆盖旧绑定。

严禁修改已登记 SOURCE、正式知识 MD、四索引、访问级别、状态、`last_verified_at`、r08、catalog、根 marker、数据库、向量、集合、Provider、Portable、Live、Current；不得发送私密全文/个人数据到外部服务，不得删除或改名任何文件。最终检查 12/12 当前 MD/SOURCE 真 SHA、A/B 并集与交集、Markdown-first、知识 Skill 闭环和在线 G10，结论只限代表主张，不自动激活或发布。

<!-- PAISHU_META created_at=2026-09-26T11:52:16+08:00 updated_at=2026-09-26T11:52:16+08:00 last_verified_at=2026-09-26T11:52:16+08:00 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
