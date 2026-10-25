# 李继刚提示词体系：四份主来源定位修订计划（A1，尚未执行）

- 计划时间：2026-09-26 01:49（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 模式：`PLAN`；`mutation_authority=false`。本文件只冻结一个可能的本地、review-only 修订事务，不是批准书、执行收据、知识有效性核验或向量发布计划。
- 目标资产根（以下表内相对路径均以此为基准）：`knowledge-retrieval/70-外部知识与研究/72-专题研究与百科/lijigang-prompt-system/`。
- 缺陷：五份当前知识的 `source_ids` 均列五份登记 MD；其中四份的主 `source_ref` 和文末 `Candidate source` 路径却一律指向《提示词道与术知识体系.md》。各自同题的已登记来源确实存在且真 SHA 与 SOURCE_INDEX 一致。第五份《提示词道与术知识体系》主引用正确，作为明确排除项。

## 冻结前态与目标

四份旧知识均为 `version=1.0`、`review/pending_review/internal`、`owner=PAISHU`、`source_date=null`、`last_verified_at=null`、`effective_until=null`。旧 MD 字节保留为历史版本，稳定 `knowledge_id` 不变。下列 SHA-256 是本次对真实文件字节的计算值，不是由 ID 或文件名推断。四个 2026-09-26 新版本目标在计划时均不存在；仅在**当天**执行且再次确认为空位时使用。若业务日或空位改变，停止并重编计划，不强占 `r02`。

| knowledge_id 后缀 | 旧正式 MD（`10_知识文档_KB/`）及真 SHA-256 | 当前错误主引用 | 拟改主引用（`00_知识源文件_SOURCE/`） | 当天新版本空位（`10_知识文档_KB/`） |
| --- | --- | --- | --- | --- |
| `5EF663C21DC9` | `提示词技巧深度剖析-5ef663c21dc9__20260917.md` · `4e693ce81fe9fde735a3c952d50214e1b39f125264cb739d70c64bd5c61ced5f` | `SRC-20260917-001-04/提示词道与术知识体系.md` | `SRC-20260917-001-01/提示词技巧深度剖析.md` | `提示词技巧深度剖析-5ef663c21dc9__20260926.md` · 空 |
| `FD2F4CF6301E` | `提示词知识体系框架-fd2f4cf6301e__20260917.md` · `80d122e361c91b4ece18b31a1d601a2c87b32ee1500ec4db772ff2accf8aabd8` | 同上 | `SRC-20260917-001-02/提示词知识体系框架.md` | `提示词知识体系框架-fd2f4cf6301e__20260926.md` · 空 |
| `F3948AF2438A` | `提示词逻辑体系剖析-f3948af2438a__20260917.md` · `2079234127da872bb4b085ad6f25e312ab9f82959a779caa92fa16a710571e0f` | 同上 | `SRC-20260917-001-03/提示词逻辑体系剖析.md` | `提示词逻辑体系剖析-f3948af2438a__20260926.md` · 空 |
| `7714118C7616` | `提示词风格分析-7714118c7616__20260917.md` · `bb5964d469661d478782f1a9a7f0a1f194dd6a92b9df417dfda8b427fbb679d3` | 同上 | `SRC-20260917-001-05/提示词风格分析.md` | `提示词风格分析-7714118c7616__20260926.md` · 空 |

表内 `SRC-…-NN/文件名` 是身份简写，真实完整相对路径统一为 `00_知识源文件_SOURCE/SRC-20260917-001/文件名`；`NN` 对应资产 SOURCE_INDEX 中的 source_id，**不是**真实文件夹层级。执行时必须写入这个完整路径，不能把表中简写原样放进 frontmatter。

| 登记 source_id | SOURCE 文件名（`00_知识源文件_SOURCE/SRC-20260917-001/`） | 实算 SHA-256 = 资产/全局 SOURCE_INDEX |
| --- | --- | --- |
| `SRC-20260917-001-01` | `提示词技巧深度剖析.md` | `b1d3399aa8ab5245935b555434b67ce7c21fd190b51819f418bc15d0fc64f759` |
| `SRC-20260917-001-02` | `提示词知识体系框架.md` | `ad75054c02cb7418cbb598220ddfddee7cfa8321f6a636ad406c8f2389946c81` |
| `SRC-20260917-001-03` | `提示词逻辑体系剖析.md` | `2cd3e770ff074a5b8b03d83e59999a22fb63daa71393854733ca7c8c4b91ae35` |
| `SRC-20260917-001-04` | `提示词道与术知识体系.md` | `20e6829c9536291d4dcb51d8e174113b1ce05ddd294e9ae7ccd32645826e005d` |
| `SRC-20260917-001-05` | `提示词风格分析.md` | `e868c4e07a3ad5b7a4be18550fc27d2595081b42c5fd0eacc623a1838e478aa2` |

保留的第五个知识 `KB-72-LIJIGANG-PROMPT-SYSTEM-DOC-E8A85A941F9D` 的当前 MD 为 `提示词道与术知识体系-e8a85a941f9d__20260917.md`，真 SHA `a1640c1003729ff83a2523143b58233879ef8acd383bc26544a0ae73fc11357f`；它的主 `source_ref` 正确，不能混入四份修订。SOURCE 是 PAISHU 对李继刚提示词的整理/分析材料，不能据文件标题推定李继刚本人著作、原作版次、授权或当前模型效果。

## 索引、目录与根标记的前态指纹

以下均为本次真实 SHA-256。任何一项在执行前漂移，先停并重审受影响范围；不能把旧值当成现时批准。`SOURCE_INDEX` 是只读保护对象。根标记当前 `metadata_globs` 包含 `**/10_知识文档_KB/**/*.md`，若保留四旧版又新增四新版却不做精确排旧，G10 会双读同一稳定 ID；因此根标记是本事务的**精确写目标**，不是只读项。

| 对象（相对工作区） | SHA-256 | 预期处置 |
| --- | --- | --- |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413` | 写：仅在 `exclude_globs` 增四条旧版精确相对路径；保留全部现有排除，新版仍可被 `metadata_globs` 纳入 |
| `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` | `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609` | 不覆盖，后继另建 |
| 资产 `20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `da06113e12dc88d8dac2bf9499717dd3b128ebdf558e57bd5f6d0fa175e078f2` | 四行 current_file/version 定点改 |
| 资产 `20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `ab0770ae05360c10025eac9312407516f676dcb8115c55e6d0986170ff6e7430` | 四条旧版置非当前、四条新版显式接续 |
| 资产 `20_治理索引_GOVERNANCE/TAG_INDEX.md` | `3ecdfa4d99f34ce4eeb8c255f7090112fee809235ccfdf4f1e3bd747507e741b` | 同一五 ID 的四个 current_files 路径定点换新，标签/ID 不变 |
| 资产 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `c0a2ef448edc798b6cdf47a56c43f527f5ff1fc4a87c3600673886ea91f01d63` | 不变，source_ids/已有多对多关联不改 |
| 资产 `20_治理索引_GOVERNANCE/GOVERNANCE.md` | `55c94544cd481c726dc8219fb5bd527c687f634b8135ff12f9b0578e7f8afcb4` | 不变 |
| 全局 `catalog.json` | `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f` | 四 current document_path/source_ref 及版本记录随本地权威重编译 |
| 全局 `KNOWLEDGE_INDEX.md` | `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf` | 四行路径重编译 |
| 全局 `VERSION_INDEX.md` | `acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53` | 版本链重编译 |
| 全局 `SOURCE_INDEX.md` | `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e` | 理应逐字节不变 |
| 全局 `TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 标签/ID 不变，理应逐字节不变 |

全局 `ASSET_INDEX.md`、`REVIEW_QUEUE.md` 和 `README.md` 的语义行也应不变；若确定性重编译改变这些文件，必须查明原因，不直接覆盖。全局目录是本地索引的派生导航，不能反向改 SOURCE。r08 的 763 个当前 ID、93 active / 658 review / 12 deprecated、80 个 enabled 向量是此计划的前态，不是本次验收后可自动宣称的新在线状态。

## 未来 A1 执行事务（本计划不执行）

1. 再核业务日期、四个旧 MD、五份 SOURCE、资产三份拟改索引、全局目录、根标记和 r08 指纹；检查四个新文件名仍空、无其他人在同面写入。记录精确执行计划摘要及 PAISHU 对该摘要的 A1 授权和独立平台写权限。若任何前态变化，停止；不得扩大到整个 Li 资产或整个 658 份 review。
2. 在工作区之外建立仅含精确目标旧字节、根标记与索引的受控临时备份，逐一计算并复核 SHA；备份位置、清单和可恢复测试记录在执行收据。不得把备份、临时对照、SOURCE 副本放回知识库，也不得修改已登记 SOURCE。备份失败不写正式 MD。
3. 四份新 UTF-8 MD 以各自旧版为基底，保持 `knowledge_id`、标题/适用范围、`source_ids` 五项、owner、access tier、status、freshness、source_date、effective_from/until、review_due_at、`last_verified_at=null` 和核心知识正文不变；只把 frontmatter 主 `source_ref` 与文末 `Candidate source` 路径换成各自同题登记文件，并记录版本/生成日期/更新日期/`supersedes`。拟用版本 `1.1`、当天 `generated_at=updated_at=2026-09-26`；旧版留存，不能原地覆盖。若执行发生在别日，这些日期和空位无效，重编计划。仅修正指针**不**证明原文内容或李继刚原作权利有效，因此不得刷新 `last_verified_at` 或转 `active`。
4. 同一事务定点更新资产 KNOWLEDGE/VERSION/TAG 三索引；在根标记 `exclude_globs` **仅追加**以下四条相对 `knowledge-retrieval/` 的旧版精确路径，不删除或泛化已有规则，也不排除新版本：

   - `70-外部知识与研究/72-专题研究与百科/lijigang-prompt-system/10_知识文档_KB/提示词技巧深度剖析-5ef663c21dc9__20260917.md`
   - `70-外部知识与研究/72-专题研究与百科/lijigang-prompt-system/10_知识文档_KB/提示词知识体系框架-fd2f4cf6301e__20260917.md`
   - `70-外部知识与研究/72-专题研究与百科/lijigang-prompt-system/10_知识文档_KB/提示词逻辑体系剖析-f3948af2438a__20260917.md`
   - `70-外部知识与研究/72-专题研究与百科/lijigang-prompt-system/10_知识文档_KB/提示词风格分析-7714118c7616__20260917.md`

   然后由已核验的确定性全局目录构建逻辑生成派生结果。全局 `KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 应随四个当前路径与 `source_ref` 改变；`catalog.json` 的 `business_date` 也应从已核的 `2026-09-25` 升到实际执行日，不能把这一派生日期变化误报为第五个知识改动。全局 SOURCE/TAG 及无关目录应字节不变。SOURCE_INDEX、第五份知识与所有其他当前知识完全不动。新旧 VERSION_INDEX 必须明确一对一替代、恰一当前；预期当前 ID 仍 763、登记 SOURCE 仍 853、索引仍 320，历史正式 MD / 版本行从 782 增至 786；根标记与新 MD 真 SHA 写入执行收据。
5. r08 不原地改。**现有** `scripts/refresh_full_corpus_disposition_ledger.py` 的固定允许集合只支持 1/2/3/5 个指定目标，且要求同一业务日期；它不能安全处理本次跨日四 ID。正式切换前必须另行审定只允许这四 ID 的后继 ledger 生成/验证路径，绑定旧 r08 摘要、四个新 SHA 和全部 759 个非目标逐字段不变，创建新文件并让控制页指向它。不得绕开该门把旧 r08 留作“当前”却宣称目录全量一致；新 ledger 路径、摘要及签核须写执行收据。
6. 原子切换后运行全库 Markdown-first 验证、四索引/全局目录确定性对账、五 SOURCE 真实 SHA、五 ID 状态/权限/日期对账、非目标零漂移、在线 G10 与 80 个既有 enabled 文档对账；另以根标记实际发现结果证明四旧版均排除、四新版均纳入、第五份原样纳入，没有重复稳定 ID 或新增无关排除。`review` 文档不可检索；本修订不做向量写入。只有这些检查全过才可把本地指针修订标为完成；不得称知识有效性或版权已闭环。

## 失败与回退

- 四份新 MD 应先在知识库外的受控临时目录成稿并验真；在其进入正式 KB 之前失败，可直接停止，旧文件/索引/根标记保持当前前态。不删除旧版或 SOURCE。
- 一旦任何新 MD 已进入正式 KB，**不能**仅恢复旧索引或撤销根标记四条旧版排除：那会留下未索引的新文件，并使 G10 双读。此时先停写、记录所有精确路径与真 SHA，转 `manual_check`；后续补偿须另以当时前态绑定一项完整方案：要么把新文件作为非当前历史完整登记且在根标记精确排除四新版、重新纳入四旧版，并生成相应后继全局目录/ledger；要么经单独授权将新文件可恢复地移至经指纹验证的工作区外保全位置，再从备份恢复原索引和根标记并复验。未证明单一当前、无未索引文件、G10 无重复之前，不称回退成功；不以删除新 MD 或 SOURCE 为默认措施。
- 所有正式知识继续 `review/hold`。本计划不包含李继刚一方作品鉴定、转载/商用授权、逐条论断复核或模型现时适用性；SOURCE 标题一致只支持主引用定位，不能支持这些结论。

## 明确排除

不修改第五份 `E8A85A941F9D`、任何 SOURCE 原文件及其文件名/索引关系、核心知识正文、source_ids、knowledge_id、owner PAISHU、access tier、数据库、向量、集合、Provider、Portable、Live、Current；根标记除上述四条精确旧版排除外不改；不激活、不废弃、不删除、不重建集合。本 A1 计划也不授权后继 ledger 脚本改造、备份执行、正式切换或对外发布；这些须按当时精确前态另行通过执行门。

<!-- PAISHU_META created_at=2026-09-26T01:49:00+08:00 updated_at=2026-09-26T01:49:00+08:00 last_verified_at=2026-09-26T01:49:00+08:00 authority_scope=project-governance-plan source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
