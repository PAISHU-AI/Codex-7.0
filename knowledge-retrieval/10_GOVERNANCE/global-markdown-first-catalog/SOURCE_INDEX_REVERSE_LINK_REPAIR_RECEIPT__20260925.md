# Batch 19 A1｜本地 SOURCE_INDEX 反向链接修复执行收据

- 执行日期：2026-09-25（Asia/Shanghai）；知识库负责人：PAISHU。
- `independent_primary_acceptance=passed`：主线程已独立以当前正式 KB frontmatter 的 `source_ids` 核对 671/671 个已改 source_id 的稳定 ID 集合，并确认 30 行 hold 未变。此字段只适用于本地索引修复，不代表知识内容核验或向量发布。
- 授权解释：依据 PAISHU 对本知识库治理任务连续执行的最新授权，只执行已绑定计划内、无需对外写入的 A1 本地索引修复。绑定计划为 [`SOURCE_INDEX_REVERSE_LINK_REPAIR_PLAN__20260925.md`](SOURCE_INDEX_REVERSE_LINK_REPAIR_PLAN__20260925.md)，执行时实算 SHA-256 `33b1bb95922dc02442d71e95a1108cabdaeaff742186828c941499cf9ef261cb`；此值由主线程确认是当前授权计划。此前计划文字收尾曾使摘要从旧值变化，确认当前摘要和目标/前态不漂移后才继续。
- 结果：**仅 7 份本地 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md` 的 671 个 `linked_knowledge_ids` 单元格已机械回填。** 原 701 行占位中，29 行无正式 KB 对应、1 行仅历史版本对应，共 30 行仍保持原占位；另 6 行原非占位行逐字保持。没有修改 SOURCE 真字节、正式知识 MD、其他三索引、全局四索引、知识状态、访问级别、数据库、向量、Provider、Portable、Live 或 Current。

## 前态门与可恢复备份

写前机器检查：7/7 目标 SHA 与计划一致；每资产 `KNOWLEDGE_INDEX`、`VERSION_INDEX`、`TAG_INDEX` 共 21/21 份参考索引 SHA 一致；7/7 组全部正式 MD 文件集合摘要一致；计划摘要一致；7 份目标路径的平台写权限检查通过。没有用文件名或文本相似度推断链接。随后用 `mktemp -d` 在仓库外创建 `/private/tmp/paishu-source-index-reverse-link.UKaRMm`，**仅备份本次 7 个目标文件**，编号 `01`–`07` 与下表顺序一致，逐份实算 SHA 与目标前态相同；备份目录现存 7 份文件。它是本次临时可恢复副本，不是新的知识来源或仓库内归档。

| 目标资产（路径后接 `20_治理索引_GOVERNANCE/SOURCE_INDEX.md`） | 备份文件名 | 写前 SHA-256 | 写后 SHA-256 | 改动行 |
| --- | --- | --- | --- | ---: |
| `50-方法论与交付层/51-方法论与已验证规律/business-format-strategy-workbench` | `01-business-format-strategy-workbench.SOURCE_INDEX.md` | `7ba51e643fbc37bca7f689dab9e267a5774552ab79f31b64c7bb2d1fc0e4f0d8` | `d5960c66a6bfa414069e5b46eed5556e17377e304eb8b2f0f125145b4128e596` | 12 |
| `50-方法论与交付层/52-课程与交付资料/ai-content-engineering-course` | `02-ai-content-engineering-course.SOURCE_INDEX.md` | `7255a9ba4ecc0bf79a21cec091dd7ef5689dd4f02a8c5bdef9dd0269e906ddae` | `e331b0940bce7521d5af34cb017614d4f7a78c9663a16a45d72f34434e6ab0cf` | 6 |
| `60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus` | `03-ai-self-media-workflow-corpus.SOURCE_INDEX.md` | `92bd2c1103d63aae73a1ae13f45c0d274b090440eed850bffc8f6d18715fc18e` | `f1153564038936bf065f5c53d9618c4b2ed312a6414f065574d86455deddeb81` | 85 |
| `60-AI能力层/65-AI工作流与智能体协作/ecommerce-six-blades` | `04-ecommerce-six-blades.SOURCE_INDEX.md` | `a3ed4aba7882a9905f3ae9f4bcf8946bb74ffe677d9f65555afd3db6a398f8b7` | `abac5cadd77a2967987e685011f9ab97d7d512009f796eae553e61489b16c716` | 2 |
| `70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026` | `05-health-industry-reports-2026.SOURCE_INDEX.md` | `fc01d5df37bdb2bac5c4dfc19caad81073902229f383d9fb9f54290e81cb221f` | `bc5555059f5c8244688514c8b578de5d61b2776b8517e38c8194f1c77bee6052` | 558 |
| `70-外部知识与研究/72-专题研究与百科/zk-skills-methods-20260809` | `06-zk-skills-methods-20260809.SOURCE_INDEX.md` | `a40cffada0ecf6a0fa63e1881fbc91bffbb16dbab58dc61652f178877fc035d6` | `d50f8393603bd066ad3e74f977c5add72b9f1e426fc28c2f24046ceef2439e71` | 4 |
| `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809` | `07-zk-skills-intake-20260809.SOURCE_INDEX.md` | `a40cffada0ecf6a0fa63e1881fbc91bffbb16dbab58dc61652f178877fc035d6` | `5d8bc035649f026f1d6562f9f8be1b1282386bd118ebe8694e3a363549869081` | 4 |
| **合计** | **7 份** | **全部备份 SHA 相等** | **全部写后 SHA 与 dry-run 一致** | **671** |

## 写入与独立验收

1. 写前 dry-run 在内存中复算 `source_id -> current knowledge_id` 精确集合，得到 12/6/85/2/558/4/4 行可改，共 671；多 ID 的 28 行保留完整、排序后的集合。对无 current 关系的 30 行停止，不猜填；写入时再次确认每个目标文件仍等于前态 SHA，并逐文件验证写后 SHA。7/7 写入成功。
2. 独立验收器以仓库外备份为基线逐行比较：**只改变 671 个 `linked_knowledge_ids` 单元格**，同一行其他单元格与非行文本字节不变；30 行占位和 6 行原非占位逐字节不变。对已改行使用 `KNOWLEDGE_INDEX` 的 current `source_ids` 反向再算，671/671 集合一致；所有 707 条 SOURCE 行指向的文件均存在，真字节 SHA 与该行登记值一致。
3. 写后复核 21/21 参考索引和 7/7 组正式 MD 集合摘要未漂移；全局四索引的字节 SHA 保持计划前态。此处仅修复本地反查字段，不能据此把资产级共享来源说成逐主张证明。主线程另做了备份—目标独立逐行复核，结果与本批 671/30/6 对账一致。
4. 全库 Markdown-first 验证命令：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`；结果 `ok=true`、80 资产、853 来源、767 正式 MD、320 索引、`errors=[]`。既有 `review_third_party_inserts=74`、`review_third_party_mirror_watermarks=8`、`review_source_access_mismatches=1` 不因本次变化。
5. 在线 G10 只读命令：`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`；结果 `ok=true`、0 Finding、`source_documents=80`、缺失/启用额外/未知额外均 0、`mutations=0`。这里的 `mutations=0` 是 G10 工具的只读服务审计结果，**不**否认本批对 7 份本地索引的上述文件写入。

## 回退状态与剩余门

执行和验收均通过，**回退未触发（0 次）**；上述 7 份仓库外备份仍在，仅用于本次精确恢复。后续若发现本次修复失败，须先复核备份与本收据写前 SHA、目标与写后 SHA，再只恢复这 7 个精确路径并重跑验证；不得用备份覆盖之后合法的新版本，也不得清理或改动已登记 SOURCE。`/private/tmp` 为临时位置，不能作为长期备份制度。

仍待单独处置的 30 行：AI 自媒体 9 个归档 ZIP 无正式 KB 反向关系，健康报告资产 20 个迁移/删除/归因治理文件无正式 KB 反向关系，`SRC-20260917-001-0050` 只关联友邦旧 v1.0、当前 v1.1 不再引用。它们保持原占位是**有意的 hold**，不是已修复、已激活或已失效。整个 658 份 review 的内容、权利与当前适用性核验，以及其他知识库闭环工作，均不由本索引修复自动完成。

<!-- PAISHU_META created_at=2026-09-25T16:07:36+08:00 updated_at=2026-09-25T16:08:56+08:00 last_verified_at=2026-09-25T16:08:56+08:00 authority_scope=project-governance-evidence source_hash=sha256:33b1bb95922dc02442d71e95a1108cabdaeaff742186828c941499cf9ef261cb freshness_status=current supersedes=none superseded_by=none -->
