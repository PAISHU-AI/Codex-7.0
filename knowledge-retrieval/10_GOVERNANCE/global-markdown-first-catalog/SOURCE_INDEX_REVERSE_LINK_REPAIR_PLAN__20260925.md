# Batch 19｜本地 SOURCE_INDEX 反向知识链接修复计划（只读）

- 核查日期：2026-09-25（Asia/Shanghai）；知识库负责人：PAISHU。
- 本报告前态：文件不存在。唯一持久写面为本计划；**没有修改任何 SOURCE_INDEX、正式 KB、其他索引、状态、访问级别、数据库或向量**。
- 冻结范围：`knowledge-retrieval/` 内恰好 7 份本地 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 的 `linked_knowledge_ids` 字面值为 `typed in document frontmatter` 的 **701 行**。这不是 `review_other=99` 的 179 次关联子集，亦不是全局 SOURCE_INDEX 的行数。
- 结论：701 行中 **644 行只关联 1 个稳定 knowledge_id**，**28 行明确关联多个稳定 ID**（共享来源，集合可确定但不是“一源一知识”），**29 行在所属资产的全部正式 KB（含历史版本）无 source_id 对应**；跨四索引及正式 KB 当前/历史版本的结构冲突 **0**。有对应的 672 行里，**671 行含当前版本关联，1 行仅有历史版本关联**。这些是可计算的反向引用关系，不代表被关联知识的正文、版权或适用性已核验。

## 可复算方法与质量信号

本批使用确定性解析，不用 LLM 补齐空白：按资产路径读取本地四索引、`10_知识文档_KB` 下全部 UTF-8 `.md` frontmatter（包括非当前版本），以 `(asset_path, source_id)` 为键。`VERSION_INDEX.is_current=true` 与 `KNOWLEDGE_INDEX.current_file` 两者一致时才把该版本标为 current；`TAG_INDEX` 只交叉检查当前知识 ID 覆盖，**不**用标签推断来源关系。

```text
for each asset and SOURCE_INDEX row with exact placeholder:
  all_ids     = sorted(unique(document.knowledge_id for all formal versions
                              if row.source_id in document.source_ids))
  current_ids = sorted(unique(document.knowledge_id for current versions
                              if row.source_id in document.source_ids))
  if all_ids is empty: no_corresponding_knowledge; do not infer by filename
  elif len(all_ids) == 1: deterministic_single
  else: deterministic_multi_id_set; never collapse to one ID
  if all_ids and current_ids is empty: historical_only; do not label current
  verify each document path/version/source_ids with VERSION_INDEX and
  KNOWLEDGE_INDEX; verify every current ID occurs in TAG_INDEX; verify source
  path and real SHA against SOURCE_INDEX; report all parser exceptions
```

本次解析：7 份索引均为稳定 Markdown 表头/列数，701/701 占位行被解析；对 600 份正式 MD（599 份当前、1 份历史）检查 frontmatter，全部被 VERSION_INDEX 定位；KNOWLEDGE_INDEX 当前路径、版本、状态、`source_ids` 与 current MD 一致；TAG_INDEX 的当前 ID 集合与 KNOWLEDGE_INDEX 一致；701 个对应 SOURCE 文件存在且实算 SHA 与本地 SOURCE_INDEX 相同。**解析拒绝 0、索引交叉冲突 0**。这是结构验收，不是来源内容或授权验收。

## 分资产结果与目标前态

表中路径均相对 `knowledge-retrieval/`，后接 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`；SHA-256 为该**精确目标文件**当前真字节。`单 ID`、`多 ID`、`无对应` 三列互斥；`仅历史` 包含于单 ID 内。

| 资产路径 | SOURCE_INDEX SHA-256 | 正式 MD（当前/历史） | 占位行 | 单 ID | 多 ID | 无对应 | 仅历史 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `7ba51e643fbc37bca7f689dab9e267a5774552ab79f31b64c7bb2d1fc0e4f0d8` | 3 / 0 | 12 | 0 | 12 | 0 | 0 |
| `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `7255a9ba4ecc0bf79a21cec091dd7ef5689dd4f02a8c5bdef9dd0269e906ddae` | 12 / 0 | 6 | 0 | 6 | 0 | 0 |
| `60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus` | `92bd2c1103d63aae73a1ae13f45c0d274b090440eed850bffc8f6d18715fc18e` | 8 / 0 | 94 | 85 | 0 | 9 | 0 |
| `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | `a3ed4aba7882a9905f3ae9f4bcf8946bb74ffe677d9f65555afd3db6a398f8b7` | 4 / 0 | 2 | 0 | 2 | 0 | 0 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026` | `fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f` | 559 / 1 | 579 | 559 | 0 | 20 | 1 |
| `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `a40cffada0ecf6a0fa63e1881fbc91bffbb16dbab58dc61652f178877fc035d6` | 10 / 0 | 4 | 0 | 4 | 0 | 0 |
| `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `a40cffada0ecf6a0fa63e1881fbc91bffbb16dbab58dc61652f178877fc035d6` | 3 / 0 | 4 | 0 | 4 | 0 | 0 |
| **合计** | 7 个路径（末两份字节 SHA 相同但资产身份不同） | **599 / 1** | **701** | **644** | **28** | **29** | **1** |

7 份目标 SOURCE_INDEX 合计 707 行，另 6 行不是该字面占位，拟保持逐字节不变。多 ID 的 28 行都是**确定的集合**：business-format 12 行各映射同资产 3 ID、course 6 行各映射 12 ID、ecommerce-six-blades 2 行各映射 4 ID、zk-skills-methods 4 行各映射 10 ID、zk-skills-intake 4 行各映射 3 ID。它们目前是资产级来源链接，不应被下游误读为每个知识主张均获每份来源逐条支持。

## 不能自动回填的 30 行

| 类别 | 精确范围 | 本次判断及下一步 |
| --- | --- | --- |
| 无正式知识对应：AI 自媒体归档 ZIP | `ai-self-media-workflow-corpus` 的 `SRC-20260917-001-0038` 至 `SRC-20260917-001-0046`，9 行 | 这些是 9 份登记的归档 ZIP；8 份当前正式知识只引用拆出的文本/图片来源 ID，未引用这 9 个 ZIP ID。文件名相似不证明可给任一 KB 反向链接。先核 ZIP 内容清单与原件—衍生关系，再由 PAISHU 定其是资产级证据还是某知识的来源；本计划不猜。 |
| 无正式知识对应：健康报告迁移治理资料 | `health-industry-reports-2026` 的 `SRC-20260917-001-0560` 至 `SRC-20260917-001-0579`，20 行 | 这些是转换清单 CSV、去重/异常/删除/归因 JSON 或 MD 等治理证据；559 个当前正式知识及 1 个历史版本的 frontmatter 均未挂这些 source_id。它们可能是资产级批量处理证据，不可仅按目录把 20 行绑给全部健康报告。保留待单独治理归属决定。 |
| 仅历史版本关联 | `health-industry-reports-2026` 的 `SRC-20260917-001-0050`，对应 `KB-71-HEALTH-REPORT-047A28960710` 的 v1.0 | v1.0 的 `source_ids` 含此 ID；VERSION_INDEX 明确 v1.0 非当前，当前 v1.1 的唯一来源是 `SRC-20260925-001-01`。若将稳定 ID 直接填回而不标历史边界，可能误导为当前 v1.1 仍依该旧转写。此行单列 hold，须另定 `historical_version_only` 的可表达方式和精确修改范围。 |

29 行“无对应”是**本资产正式 KB/四索引内无反向关系**，不是来源文件不存在；701 行真实来源文件及索引指纹检查均无异常。当前无跨索引冲突，但这些 30 行的关系或时间语义不可由文本相似度自动补足。

## 绑定的后续执行计划（未授权、未执行）

1. **冻结门**：重新核上述 7 份目标文件 SHA、每资产三份参考索引 SHA、正式 MD 文件清单及字节摘要；若任一前态变化，重新生成映射并冻结新计划。全局目录与全局 SOURCE_INDEX 只读对账，不列为写目标。当前正式 MD 集合摘要算法为 `SHA-256(按资产相对路径排序的“path<TAB>file_sha256<LF>”串接)`，其前态见下表。
2. **备份/权限门**：若未来批准修复，先确定平台允许的、仓库外的精确 7 文件可恢复备份目的地，逐文件验证备份与前态 SHA 相同；未满足时不编辑。当前报告不是写入授权、平台许可或自动回退能力。
3. **A1 候选写集**：只把 671 行 `current_ids` 非空且 `all_ids=current_ids` 的占位值替换为按稳定 `knowledge_id` 排序、逗号空格分隔的精确 ID 集合；28 行多 ID 保留完整集合，不简化为单 ID。每行仅改 `linked_knowledge_ids` 单元格；其余 30 行（29 无对应、1 历史专属）及 6 行原非占位行不动。保持 SOURCE 原文件、正式 KB、其余三索引、全局索引、状态、访问级别和向量原样。
4. **人工分流**：29 行未对应来源和 1 行历史专属不混入 A1 自动回填；如要修其归属/时间标记，另冻结逐行目标、关系依据与可表达 schema 后单独审定。不能把旧 v1.0 的来源悄悄说成当前 v1.1 来源。
5. **验收与回退门**：执行后重算全部 701 行，期望 671 行精准反向 current 链接、30 行保持 hold；7 份索引仅计划中 671 个单元格变化，其他字节语义不变。验证 SOURCE 真字节、所有当前/历史 VERSION 关系、KNOWLEDGE/TAG 当前集合、全库 Markdown validator、在线 G10（0 Finding、活动 80/80 不变）。任一失败即停止发布，用**已验证的精确外部备份**恢复 7 个目标文件并重新验算恢复 SHA；不得凭记忆逆向编辑或动用 SOURCE/数据库/向量。只有全部成功才关闭此计划。

### 参考输入前态（每行同上资产顺序）

以下分别是 `KNOWLEDGE_INDEX / VERSION_INDEX / TAG_INDEX` 的真字节 SHA-256，以及按上述算法得到的全部正式 MD 集合摘要；用于发现计划执行前的关系输入漂移，**不是本计划写目标**。

| 资产简称 | KNOWLEDGE_INDEX | VERSION_INDEX | TAG_INDEX | 正式 MD 集合摘要 |
| --- | --- | --- | --- | --- |
| business-format-strategy-workbench | `e0b06774816b412bc3fa609657652b4a7d18f0e1af8a585cd8b5a336cd6d46d7` | `16a73633dc2c0b3666465f6a70b05308afaa14fdee24c445523a240a8c281846` | `086380ccd42d4a37ea95f130f906b0cf7dbc8c6764c1981e36146496e9ccbf4d` | `75c0c94d018e6b2e44f471a1dd31b51b3972aa303466f74fb77138ee7f3f8a7f` |
| ai-content-engineering-course | `4af57fccd631ab3410292d7871158d4fd730c47ef0632174a48831e541bab64b` | `21d19680cf6cc3dd5781d5d5e188caa5673f7d61485c1178ae7d10e3e4735d5c` | `3b8aa6a4cf2f48522182f21d03db947604a974383e438fc461b4204ac1ea4edf` | `62d937e81daea3e18a06f30bab4b10a4662669720efa234cecfaee8051126f51` |
| ai-self-media-workflow-corpus | `547ba6121e49a500684600ef31e343b86a0282a38d00be776e4afbee866ff6bf` | `507b64d903a31c3377fa900e9f464fbe5a456656d928208b1cccfe4edefd7d23` | `b351991321c019a59df758e8f926164764b3ac5253a8568eae5546b2b71fe5bd` | `57e01a0b0de9fec050c202763416a663706f756fa5ba6b58168461281b36aa26` |
| ecommerce-six-blades | `a9011107ef6bd8a007facca902bb6ad3552b8f26cef6711c4e605cba05a4420b` | `b49d5318e8e7020b96a423a645aa839c73e83750a9ec2b176ca491e9093859fb` | `f8e47aa9c7655c0d2b8002bfa94a6bece83f34b34cb4f329a93386a67dd678c7` | `19d20307d94768678702b49bfd76a5def6a7558f94ff134faa8ecdf357266c52` |
| health-industry-reports-2026 | `d7ce5eabe656b839052173288faad0ffda6ba67056a7ed281fd071df391e3b3d` | `a952229736ff76c054d2fccc4cbdf409448064b33d048d5c85f17d2a0ef38d2f` | `7c04679fc02f6fca456c4c5ad87571e9a7247f72054df23ef2a35607f64d771d` | `6c44ad5995e60de9fd2b277c70e1f84c85ae21de233488491d3d1e536f322320` |
| zk-skills-methods-20260809 | `b5f54ce31cde9e011fce09f0948f5870e77ae3ac2e728498c1b877042e22e3be` | `332a5c15ef80056f1015b1c2e247fe1c71eeaaed6dd026efba7da37a584621e1` | `599a6afedc3b074fb2a2b841b9dc447e815190a04657e91ca2122d143acd3140` | `a42bf94191918d702d8dd1fec60ecf1195b6ab5d0a9e5e6c24d06f810359e3ea` |
| zk-skills-intake-20260809 | `cf3ec58828a35a7d82a01ac3483441637ef72c352d40223f85801685e7fea22e` | `fcf004e805b7d45063163e3ec2a9485852dcf65ff4a90bbe7421693484b19e9d` | `a5d7d47bce75d403e7960ecf24696290de313db4de3d987b32bb0f52eff379fe` | `77fcc13f8d2741494ba12c7680e98edfc0f781615aebd71014028a6a404b0080` |

本批全局四索引也仅作只读参照：`SOURCE_INDEX` SHA-256 `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067`、`KNOWLEDGE_INDEX` `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242`、`VERSION_INDEX` `c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c`、`TAG_INDEX` `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`。这些值是本次机器快照；实际修复前须重查。

## 本报告验收边界

本计划收尾后运行 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`、80 资产、853 来源、767 正式 MD、320 索引、0 错误；74 份旧 marker、8 份下载站水印、1 份来源密级不符仍为待复核计数。运行 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`：只读、`ok=true`、0 Finding、80/80 活动向量对账一致、0 mutation。即使均 0 错误，也**不能**把占位问题说成已修好：本报告只建立可审、可重算的修复计划；701 行仍保持原状。

<!-- PAISHU_META created_at=2026-09-25T15:42:50+08:00 updated_at=2026-09-25T15:47:14+08:00 last_verified_at=2026-09-25T15:47:14+08:00 authority_scope=project-governance-evidence source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
