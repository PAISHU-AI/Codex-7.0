# A1 执行收据｜客户素材检索卡片 v1.1 待复核修订

- 执行日期：2026-09-25（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 绑定计划：`CLIENT_MATERIALS_RAG_REVIEW_REVISION_PLAN__20260925.md`，执行前 SHA-256 `35c601539828bca4a7390fcd9a84bd57aedca226b80838dc27753d8e09896703`。本收据仅证明计划内本地 A1 修订与工程验收，不是来源权利、客户同意、知识激活或向量发布凭证。
- 前态门：计划、Batch20 报告、旧 v1.0、两级索引/目录、根 marker、旧全库 ledger 与三份 SOURCE 的真实 SHA 均与计划冻结值一致；2026-09-25 新 MD 和本收据路径执行前不存在，目标目录可写。
- 外部可恢复备份：`/private/tmp/paishu-client-rag-a1.CEj9cx/`，仅对 7 个既有写目标逐文件 `cp -p`；备份 SHA 与各自执行前 SHA 7/7 一致。目录内 `catalog-stage/` 是确定性目录编译的临时验收副本，不是正式 KB 或 SOURCE。**回退次数：0；备份保留供独立验收。**

## 精确写入与前后指纹

`A/` 为 `knowledge-retrieval/20-资产层/25-模板与组件/client-materials-intake/`；`G/` 为 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。共 9 个计划内写目标，含本收据。

| 写目标 | 前态 SHA-256 | 写后 SHA-256 / 精确差异 |
| --- | --- | --- |
| `A/10_知识文档_KB/rag-cards-21df67f3f845__20260925.md` | 不存在 | `e9fc4e896b6a45dca776780dfa93bf3efa2b6572ec318130b52f092024a2c80b`；同 ID v1.1、`review/pending_review/internal`，主要来源指向修订版 DOCX，四卡内嵌 `review` 与卡级位置。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `7640e12ab723f1f11dfd9d6fcffed257f5969e3e474b9020f92527d781ceb038` | `cd31a7c78fd4a514cb2eea92c323093dd64a0acb21f4c71099af892f2e37bf62`；仅目标行 v1.0 → v1.1/current_file。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `a28ef1c44d7fa95889b065be9bd490aeadeb44e89b669d43e61dc2f686fa1dc1` | `50106c2d5bca71455bb631ceb4dae6e7706c2466c4ba4c5a70a8927dbeefc921`；旧行 `false/superseded_by`，新行 `true/supersedes`。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `f005a231d979e3e0a821ec5a647e03bc0d0cdb0b6639f4126a01b06092b0bda5` | `bb147466e67e6470d258c3871a38785a8e8c61be4ade7874fc4e2300bc2f868c`；仅 10 个含目标 ID 的标签行更新 current_file/日期。 |
| `G/KNOWLEDGE_INDEX.md` | `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242` | `94c22044a481d0852333bd747db35b7b39360828c9c9a678c4a6f1c13d4ce3a8`；仅目标 current 路径。 |
| `G/VERSION_INDEX.md` | `c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c` | `9797f710be2c86cfd3500d85cb8891d1eaccca4348104b36b517699a63ac7810`；仅目标旧/新两行。 |
| `G/catalog.json` | `aeabf65a03074e735413c8b23c8a16f351777bf8b1c9b0cdfc5b76fb8159288b` | `817d1497b608acadacba8d07e46573fbd10d9bcecb3a15e117e2cd0b1291946d`；用现有目录构建逻辑在外部暂存重编译，提交字节与暂存相同。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `7ac02b516796f34fc501ef4595354370deee56b41535b990d8ce2716f8227787` | `67ae71840fdbfcda5d8593953df6c5c02c3e010415affda5046736ccf6d81062`；`exclude_globs` 仅插入该 ID 旧 v1.0 的精确相对路径，不排除新版或其他当前知识。 |
| `G/CLIENT_MATERIALS_RAG_REVIEW_REVISION_RECEIPT__20260925.md` | 不存在 | 本收据；最终 SHA-256 由主线程独立复算，不用文内自指纹代替。 |

全局目录重编译得到 **763 个当前 ID、768 个版本、853 个来源**。暂存的 8 个目录文件与原目录逐字节比对，仅 `KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 三份有预期差异；已提交的三份与暂存逐字节相等。`catalog.json` 的 763 个当前知识记录仅本 ID 改 `document_path` 和 `source_ref` 两字段，其他 **762 个 ID** 记录不变；来源数组、标签映射和其他版本记录不变。

## 来源、正文与快照保护

- 旧 v1.0 SHA-256 仍为 `0444446d3a3b82049f4f8440773853c0bc86d77737fadd426e1ba7b0e6d06817`，原字节未改。新旧四卡的 `问法/同义问法/答案` 共 4×3 字段逐字相同；新卡四处 `status: review`、四处 `source_location`。`待审核` 仍保留在旧答案中，但新版明示为 PAISHU 治理标签而非 DOCX 原句；`confidence: 高` 不覆盖 `review`。
- 三份已登记 SOURCE 的写后真实 SHA-256 分别为修订版 DOCX `ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf`、派生 MD `43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192`、原始版 DOCX `5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7`；均与前态及 SOURCE_INDEX 一致。两级 `SOURCE_INDEX` 和全局 `TAG_INDEX` 未改。
- 旧 `G/FULL_CORPUS_DISPOSITION_LEDGER__20260925.json/.md` 分别保持 SHA `c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902` / `374aa12d17d9e2790fe393050fc2cf08da88c0d61e358db9c9187c64f167dbe2`，现在仅为 04:57 历史快照。其该 ID 的旧 `current_document_path=...rag-cards-21df67f3f845__20260917.md`、旧 SHA `sha256:0444446d...`、旧 `source_ref=...客户素材需求清单_原始版.docx` 以及旧全局目录输入哈希**不得再作当前写入前态**。当前值为 `...rag-cards-21df67f3f845__20260925.md`、`sha256:e9fc4e896b6a45dca776780dfa93bf3efa2b6572ec318130b52f092024a2c80b`、`00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_修订完善版.docx`。本 ID 仍属 `review_other`；没有把旧 99 项快照伪称已更新。

## 验收与剩余边界

| 检查 | 实际结果 |
| --- | --- |
| Markdown-first 全库 | `ok=true`、80 资产、853 来源、768 正式 MD、320 索引、0 错误；既有四 marker/水印/来源密级风险 74/8/1 未变。 |
| 本地与全局版本链 | 两级各恰一当前行；旧 v1.0 `is_current=false`、新 v1.1 `true`，互相指向；目标 ID 的状态仍 `review/pending_review`。 |
| 目录与排除 | 763 当前 ID 中仅目标变更；根 marker 只精确排旧版；当前 763 个 ID 没有被排除。 |
| 在线 G10 | 单次命令取消 `HTTP_PROXY/HTTPS_PROXY` 后 `ok=true`、0 Finding、0 mutation；发布清单/活动文档 80/80，缺失 0、额外启用 0。 |
| 排除动作 | 数据库、向量、集合、Provider、正式发布清单、Portable、Live、Current、访问级别及客户资料均未改/未外发。 |

本地 A1 事务已完成，回退 0 次。`FULL_LIBRARY_CLOSURE_CONTROL__20260925.md` 由主线程独立验收后续接当前索引/本收据；在该指针完成前不得依据旧 ledger 的路径或 SHA 启动下一批。客户实际授权、真实填写信息的密级、卡片现时适用性仍需 PAISHU 复核；`last_verified_at=null`，不可激活、发布或送外部模型。

<!-- PAISHU_META created_at=2026-09-25T16:41:24+08:00 updated_at=2026-09-25T16:41:24+08:00 last_verified_at=2026-09-25T16:41:24+08:00 authority_scope=project-governance-execution-receipt source_hash=sha256:35c601539828bca4a7390fcd9a84bd57aedca226b80838dc27753d8e09896703 freshness_status=current supersedes=none superseded_by=none -->
