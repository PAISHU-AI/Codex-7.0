# Batch 35｜三份 AI 自媒体工作流的 ZIP—原件—旧 KB 血缘核验

- 核查时间：2026-09-25 22:22（Asia/Shanghai）；知识库负责人：PAISHU；`mutation_authority=false`。当前导航 [r06](FULL_CORPUS_DISPOSITION_LEDGER__r06__20260925.md) JSON 真 SHA-256 `15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629`。
- 冻结范围仅为 `review_other/internal` 中此前未单项核验的 3 个 ID：`KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D`、`KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E`、`KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B`。三者资产根 `A=knowledge-retrieval/60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus/`。未读取或改动其余 current ID。
- 方法：对 19 个相关已登记原件逐文件重算 SHA-256，和资产 `SOURCE_INDEX` 真值比较；对 4 个 Feishu 导出 ZIP 运行 `unzip -tq`，分别从 ZIP 唯一 Markdown 成员和 15 个唯一图片后缀读取字节，逐一对照已登记 SOURCE 副本；对正式 `Core knowledge` 与遗留 `09_RAG_MATERIALS/ai-self-media/.../kb/` 文本做边界空白标准化比对。ZIP 条目名的中文在 `unzip -Z -1` 中乱码，**未以乱码文件名认定来源身份**。

| 正式知识 / 当前 MD SHA-256 | 关键原件及档案 | 实际核得的血缘 | 仍需保留的缺口 |
| --- | --- | --- | --- |
| 内容分发 `KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D`；`c47f30178dac96ec7b13b8987dc36df1f71fbd5adeac2a08d9f7543895eabd6c` | `SRC-20260917-001-0040` ZIP 真 SHA `1c79aec3e826cd6da9c68021e088fa373dbf5b62bc41775338834ba659da9e19`；`0047` 源 MD 真 SHA `eb96e39c7712c9c5799cb5eba4f33b261576bbb53472c593259ea016af623f64`；`0048–0050` 三 PNG | ZIP 中 1 MD + 3 PNG 与相应已登记 SOURCE 副本 4/4 字节一致；正式 Core 与旧 `kb/分发：内容分发.md` 除边界空白外相同。 | 旧 KB 的 `source_status: active`/`updated_at: 2026-07-15` 是遗留编纂元数据，不是当前正式状态或原件日期；平台现行规则、广告与素材权利未核。 |
| 创意营销 `KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E`；`8eb8c05539e445f3bf84d7ffdd136efa93710baad0310b7bbc00d6bc04888a3d` | `0042` ZIP 真 SHA `71005d8f92ff7398668dac348520be64331d2d42d8e41c55768eede2005e19e5`；`0044` ZIP 真 SHA `cf7ae7bba6bbc6b4ee592d0b9cf3d5c5ea5c66413192f54581f5108ffc46c49b`；主 `0051` MD SHA `7be6804a9e575484dcfe2619760b87325e07b01f6714b598d7ae66a749840778`；另 `0055` MD SHA `006099e6adf1d165cd980646f18ec2c4a6dfa45ba2ff2a0990415a8094c607a7`；其余六 PNG | 两 ZIP 各 1 MD + 3 PNG，8/8 与登记副本一致；两份原 MD 除首行题名外正文相同，图片三对分别同 SHA；正式 Core 与旧合并 KB 除边界空白外相同。 | 去重是编纂决定，不证明产品功效、用户案例、素材肖像/版权或营销发布权利；两 ZIP 尚未作为当前正式 `source_ids` 的 archive 证据显式关联。 |
| 医疗/健康科普 `KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B`；`fc6f3953addd546d2997838dcc4a7e8ed4668b1addb38139502aa12b9a732409` | `0041` ZIP 真 SHA `6149fd289c2ed4adc1b3af9478b95e1d9e44bb1471f786f757476adc6ea3612e`；主 `0059` 源 MD SHA `ddf68d4a1fc1674c926f02c2d965b01e01c7827553fff80926a2731c21898a0c`；`0060–0065` 六 PNG | ZIP 中 1 MD + 6 PNG 与登记副本 7/7 字节一致；正式 Core 与旧 `kb/创作：写科普内容.md` 除边界空白外相同。 | 原件是提示词模板，不是医疗证据、医师资质凭证或临床审稿记录；附图未逐张视觉审读，内容不可作为已审核医疗科普对外发布。 |

总计 **4/4 ZIP 完整性通过、19/19 ZIP 成员与登记副本字节一致、19/19 登记 SOURCE 真 SHA 与资产 SOURCE_INDEX 一致**。对应旧编纂 KB 的真 SHA 分别为 `f8a0cfc0ad5d85191182a55b6cfb0621dcacf7360d613680c099cee6fc6804e6`、`c29269d40bce1481b0cb27aaee6b8a07ba99c7d48c46ab835dcf81a5e2e70f0d`、`14ac4e9c698b69acf77647d0808913f54e820a7f8e3994b25c2fb7a95de6cd31`。上述“相同”只证明本地拷贝血缘，**不证明飞书原页面作者、导出者权限、图片/文案再用权利、事实有效性或当前平台适用性**。ZIP 文件时间和遗留 KB `updated_at` 不得填作 SOURCE 明示 `source_date`；三项正式 `source_date=null` 与 `last_verified_at=null` 均应保留。

## 正式治理语义与外部边界

- 现时三个正式 MD 均为 `review/pending_review/internal`。但其 `Core knowledge` 机械嵌入旧 KB 的内层 frontmatter（`source_status: active`、`updated_at: 2026-07-15`），`Applicable scope` 还写“current selection is not changed”；这些属于**历史编纂元数据**，与当前索引的正式 review/current-version 状态容易混淆。正式检索应以前层 frontmatter、四索引和版本链为准，不能从 Core 内层 `active` 推断可发布。
- 4 个 ZIP 在资产 SOURCE_INDEX 已登记并有真 SHA，却仍把 `linked_knowledge_ids` 写作 `typed in document frontmatter`；三个当前正式 MD 的 `source_ids` 列表未包含 `0040/0041/0042/0044`。本批的 19/19 字节证据提供**精确反向归属候选**，但本报告不单边回填：须在同一版本事务更新正式 `source_ids`、资产/全局 SOURCE_INDEX、四索引及目录，旧版本保留，再作全库对账。
- 创意营销中的健康/养生示例和科普模板不能单靠提示词或历史 `active` 放行。[市场监管总局等三部门《医疗广告认定指南》](https://www.samr.gov.cn/zt/ndzt/2025n/ggf/zyfb/art/2025/art_8daf3ed052d749fcbee6eb3909b29e10.html)列出以健康科普推介具体医疗机构/服务的变相广告情形；这只说明**未来发布必须逐件核查内容、主体与场景**，并不判本三份内部模板本身已经违法，也不证明具体医疗结论。国家卫健委相关页面本次直开返回 412，未把搜索摘要冒充已读全文。
- 旧 Core 中的 `../../current-sources.md` 相对链接沿袭旧 `kb/` 位置，在新正式 `10_知识文档_KB/` 下不能按原目标解析；下一版应删除误导性链接并标明当前渠道/主管部门来源需另核，而不能虚构一个新的登记 SOURCE。

## 处置与下一批事务

本批只落盘治理证据，未改正式 KB、SOURCE、四索引、密级、向量、数据库、Provider、Portable、Live 或 Current。三项仍 `review/hold`；原件可追溯与当前适用性、著作权/肖像权、医疗专业审稿必须分开判定。下一批可执行的 **A1 本地修正** 应绑定现时 r06/资产索引真 SHA，给三 ID 新增同 ID v1.1：剥离 Core 内的历史 YAML 元数据、修正当前/旧状态解释和断链、把四 ZIP 精确加入 source_ids 并同步 SOURCE_INDEX 双向关系；保持原模板主体、`source_date=null`、`last_verified_at=null`、`review` 和 `internal`，排除任何向量或外部发布。执行前先冻结计划、精确写集/目标空位、仓库外备份与目录差异门；若任一条件漂移，停止该事务但继续其他不受影响的核验。

<!-- PAISHU_META created_at=2026-09-25T22:22:10+08:00 updated_at=2026-09-25T22:22:10+08:00 last_verified_at=2026-09-25T22:22:10+08:00 authority_scope=project-governance-evidence source_hash=sha256:15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629 freshness_status=current supersedes=none superseded_by=none -->
