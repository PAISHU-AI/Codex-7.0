# A1 计划｜三份 AI 自媒体工作流同 ID v1.1 待复核修订

- 冻结时间：2026-09-25 22:25（Asia/Shanghai）；负责人 PAISHU；依据 [Batch35 ZIP 血缘核验](AI_SELF_MEDIA_THREE_ID_ZIP_LINEAGE_REVIEW_BATCH35__20260925.md)。本计划仅为本地 review 版本/来源反向关系修正，不激活、不改访问级别、不改 SOURCE 真字节，不写数据库、向量、Provider、Portable、Live 或 Current。
- 唯一资产 `A=knowledge-retrieval/60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus/`；全局目录 `G=knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。当前 r06 JSON SHA `15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629`，目录与 763 个 current ID 为执行前基线。

| 知识 ID | 旧 v1.0 真 SHA-256（只读） | 计划新增 v1.1（现为 ABSENT） | 新关联的已登记 ZIP source_id |
| --- | --- | --- | --- |
| `KB-65-CONTENT-DISTRIBUTION-DOC-9F64CD1F077D` | `c47f30178dac96ec7b13b8987dc36df1f71fbd5adeac2a08d9f7543895eabd6c` | `A/10_知识文档_KB/分发：内容分发-9f64cd1f077d__20260925.md` | `SRC-20260917-001-0040`；ZIP SHA `1c79aec3e826cd6da9c68021e088fa373dbf5b62bc41775338834ba659da9e19` |
| `KB-65-CREATIVE-MARKETING-TEXT-ASSETS-DOC-C9CF0BEC811E` | `8eb8c05539e445f3bf84d7ffdd136efa93710baad0310b7bbc00d6bc04888a3d` | `A/10_知识文档_KB/创作：创意营销文本与生成创意营销素材-c9cf0bec811e__20260925.md` | `SRC-20260917-001-0042` 与 `0044`；ZIP SHA 分别 `71005d8f92ff7398668dac348520be64331d2d42d8e41c55768eede2005e19e5`、`cf7ae7bba6bbc6b4ee592d0b9cf3d5c5ea5c66413192f54581f5108ffc46c49b` |
| `KB-65-CREATIVE-SCIENCE-CONTENT-DOC-613D9E05083B` | `fc6f3953addd546d2997838dcc4a7e8ed4668b1addb38139502aa12b9a732409` | `A/10_知识文档_KB/创作：写科普内容-613d9e05083b__20260925.md` | `SRC-20260917-001-0041`；ZIP SHA `6149fd289c2ed4adc1b3af9478b95e1d9e44bb1471f786f757476adc6ea3612e` |

三旧 MD 文件及 4 ZIP 均只读。三新 MD 保留稳定 `knowledge_id`、题名、`owner=PAISHU`、`status=review`、`freshness_status=pending_review`、`access_tier=internal`、原主 `source_ref`、原有 `source_ids` 顺序、`source_date=null`、`last_verified_at=null`、标签、知识类型和模板主体文字；版本 `1.1`，`generated_at=updated_at` 取真实执行日，旧版继续保留。新增 ZIP ID 仅附于现有 source_ids 末尾，`supersedes` 指同 ID 旧路径。仅将误嵌于 Core 的旧 KB 内层 YAML 元数据转记为历史编纂说明，修复“current selection not changed”与已作为当前 review 版本的矛盾，以及三份目标文档各一处旧相对链接断链；不得把遗留 `source_status: active`、ZIP 文件时间或 `2026-07-15` 填成正式有效性或 SOURCE 日期。医疗科普、营销效果、作者/版权、平台时效均保留 `hold`。另五份同资产知识也有该旧相对链接，但不在本计划写集，留下一批。

## 精确写集与前态

| 写目标 | 前态 SHA-256 / 空位 |
| --- | --- |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `547ba6121e49a500684600ef31e343b86a0282a38d00be776e4afbee866ff6bf` |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `f1153564038936bf065f5c53d9618c4b2ed312a6414f065574d86455deddeb81` |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `507b64d903a31c3377fa900e9f464fbe5a456656d928208b1cccfe4edefd7d23` |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `b351991321c019a59df758e8f926164764b3ac5253a8568eae5546b2b71fe5bd` |
| `G/KNOWLEDGE_INDEX.md` | `aafa7085856e28320e2d9e7f2f81f0094b26fd0a4bcc8e75f26f0965dc7988f6` |
| `G/VERSION_INDEX.md` | `999f6bba5cdfa50b98405426adf6d2ac7379a32c6839e7f31eea2a80fcff93c0` |
| `G/catalog.json` | `21fd7f3810472c365f7603694ecbff292c95fbcb303bf1807c8563ba9ba9b595` |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `e9de5fc1423fa1b5f88fae416c1c0f882fb86a72afce9f712e0bd0190367e91e` |
| 三新 v1.1 MD + `G/AI_SELF_MEDIA_THREE_ID_REVIEW_REVISION_RECEIPT__20260925.md` | 四路径均 ABSENT |

已有写目标恰 8 个；执行前逐 SHA 核对并在仓库外 `/private/tmp` 建精确备份，逐份复算相同后才动笔。`G/SOURCE_INDEX.md`、`G/TAG_INDEX.md`、其他目录投影、r06 和构建器（SHA `aee2c8c5947caa19251adbd3e9c93b13ff4c12c4c8175735c6e2bec917b61ddc`）只读：全局 SOURCE 投影不含 `linked_knowledge_ids`，四 ZIP 已登记的路径/SHA/date/tier 不变。若官方候选目录使这些排除文件发生字节变化，停手，不扩大写集。

执行后资产 KI 的三 current 行指向 v1.1 且 source_ids 与新 frontmatter 同步；资产 SOURCE_INDEX 仅把 `0040→分发 ID`、`0041→科普 ID`、`0042/0044→营销 ID` 的 `linked_knowledge_ids` 从占位改成精确 ID。资产 VI 对三旧行加非当前/后继，并新增三条唯一当前 v1.1；TAG 只切三 ID 当前路径与更新日。根 marker 只新增三旧 MD 精确排除，不能排除新 review 版本。官方目录候选构建后，要求仅 G/KI、VI、catalog 三项有预期差异；其他 **760 个** current document 及全部 853 source 对象逐字段不变。全库 Markdown-first 预期 774→777、80 资产/853 来源/320 索引、0 error；G10 0 Finding/80 清单无缺失；四 ZIP、三旧 MD 真 SHA 不变。r06 此后三条 current 路径成为历史前态，需另立精确 r07 派生计划，不得覆盖 r06。

失败或漂移：备份、日期、空位、来源内容、四索引/目录差异门、权限、validator、G10 任一失败即停止；仅恢复本计划 8 个既有写目标，新建文件移到仓库外保留可恢复证据，不删除旧 MD/SOURCE，不扩到向量或邻近 ID。

<!-- PAISHU_META created_at=2026-09-25T22:25:00+08:00 updated_at=2026-09-25T22:25:00+08:00 last_verified_at=2026-09-25T22:25:00+08:00 authority_scope=project-governance-plan source_hash=sha256:15bd9fee2c28a32235b242efb4a07a71c0d5024c0c00499c6a6c00fe198c3629 freshness_status=current supersedes=none superseded_by=none -->
