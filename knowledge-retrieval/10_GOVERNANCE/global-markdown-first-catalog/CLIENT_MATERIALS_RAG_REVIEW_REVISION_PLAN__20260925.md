# A1 计划｜客户素材检索卡片 v1.1 待复核安全修订

- 冻结时间：2026-09-25 16:29（Asia/Shanghai）；唯一知识库负责人：PAISHU；本计划作者为 CIO/知识治理 Owner。
- 目标仅 `KB-25-CLIENT-MATERIALS-INTAKE-RAG-CARDS-21DF67F3F845`，资产根为 `knowledge-retrieval/20-资产层/25-模板与组件/client-materials-intake/`。本文是**计划而非执行收据**；当前 `mutation_authority=false`。
- 判定：Batch20 的三份已登记 SOURCE 真字节与本地索引一致，足以修复**本地待复核卡片的版本血缘、状态表达和源位置**；空白模板并不证明客户授权、当前项目适用性或外部模型处理许可。因此拟新建同 ID `v1.1 review/pending_review/internal`，不激活、不向量、不刷新 `last_verified_at`。

## 基线、空位与安全先例

本计划路径及拟议新知识文件 `10_知识文档_KB/rag-cards-21df67f3f845__20260925.md` 在冻结时均不存在；同资产仅有该 ID 的 `rag-cards-21df67f3f845__20260917.md` v1.0，`VERSION_INDEX` 仅一条 `is_current=true`，无同日 `r02` 占位。2026-09-25 是本机 Asia/Shanghai 的实际业务日期；此主题当日首发用 `__20260925.md`，只有执行前发现同日新占用才停并重算，**不自动改用 r02**。

同库既有安全先例 `knowledge-base-architecture` 的 RAG 卡从 v1.0 切至 `__20260924.md` v1.1 时，旧 Markdown 保留原字节，新版 `supersedes` 指旧文件、VERSION_INDEX 明确旧非当前/新当前，知识根 marker 精确排除旧文件以免 G10 双计。该先例只给版本链技术模式，不替本资产的来源、权限与适用性背书。

Batch20 证据报告 SHA-256 为 `6794ff6882c9b5d921c44572327b97201a92ebbb58b7383a2a237090644cd77f`。三份 SOURCE 的来源身份与真实 SHA-256，执行前须再验：

| source_id | 证据类型 | 当前 SHA-256 |
| --- | --- | --- |
| `SRC-20260917-001-01` | 修订版 DOCX；四卡主要直接来源 | `ee9ee7e6877bbfb9f2906035f3abe58924629c2ef6d462c9c2af0f8dcb7a4ebf` |
| `SRC-20260917-001-02` | 修订版 MD；DOCX 派生转写，不是独立授权 | `43261cdcc350f365c3250b984f910701594e978bba8e4c5795a67c04f73f1192` |
| `SRC-20260917-001-03` | 原始版 DOCX；历史关系，非四卡的完整直接证据 | `5fe77a3286302c86608caf7316bd41b3cc85b7594268000f3bece6df1ffb68d7` |

以下 SHA-256 均为冻结时实算；路径表中 `A/` 表示上述资产根，`G/` 表示 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。所有目标和只读依赖在执行门重新哈希，任何漂移均**停止本计划**，不得按近似文件名继续。

| 路径 | 前态 SHA-256 | 本计划角色 |
| --- | --- | --- |
| `A/10_知识文档_KB/rag-cards-21df67f3f845__20260917.md` | `0444446d3a3b82049f4f8440773853c0bc86d77737fadd426e1ba7b0e6d06817` | 只读旧版；不改字节 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `7640e12ab723f1f11dfd9d6fcffed257f5969e3e474b9020f92527d781ceb038` | 写：一行 current_file/version |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `a28ef1c44d7fa95889b065be9bd490aeadeb44e89b669d43e61dc2f686fa1dc1` | 写：旧行非当前 + 新行 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `f005a231d979e3e0a821ec5a647e03bc0d0cdb0b6639f4126a01b06092b0bda5` | 写：仅目标 ID 的 current_files 路径及必要 updated_at |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `9f003c0ff2cbae19c86f0fb4bd522e871625caa611bfac22dd7d4094d53a07af` | 只读；三 source_ids 和反向知识 ID 不变 |
| `G/KNOWLEDGE_INDEX.md` | `dc925f144f0d000e11fa4e1a7d92142cbeba70d954dec5d999d25e0d3bd4b242` | 写：该 ID 的当前文档路径 |
| `G/VERSION_INDEX.md` | `c7e6b198cd8138c7d17809c2fdd90fe35cf9c943032bcd39c216f5a49f85bb2c` | 写：对应旧/新两行 |
| `G/catalog.json` | `aeabf65a03074e735413c8b23c8a16f351777bf8b1c9b0cdfc5b76fb8159288b` | 写：重编译当前记录/版本/目录摘要 |
| `G/SOURCE_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` | 只读；来源未变 |
| `G/TAG_INDEX.md` | `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 只读；标签与 ID 成员未变 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `7ac02b516796f34fc501ef4595354370deee56b41535b990d8ce2716f8227787` | 写：仅在 `exclude_globs` 加旧 v1.0 的**精确相对路径** |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__20260925.json` | `c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902` | 旧 763-ID 快照，只读历史基线 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__20260925.md` | `374aa12d17d9e2790fe393050fc2cf08da88c0d61e358db9c9187c64f167dbe2` | 旧快照说明，只读历史基线 |

## 候选知识内容与精确差异

新文件沿用稳定 `id/knowledge_id`、标题、owner `PAISHU`、`access_tier: internal`、`source_ids` 三项原有顺序、`source_date: null`、`effective_from/effective_until: null`、`last_verified_at: null`、`last_reviewed: 2026-07-12`、`review_due_at: 2026-09-17`、原 tags 和 `knowledge_types: [judgment]`。只设 `version: "1.1"`、`generated_at/updated_at: "2026-09-25"`、`status: review`、`freshness_status: pending_review`、`supersedes: "10_知识文档_KB/rag-cards-21df67f3f845__20260917.md"`、`superseded_by: null`。主要 `source_ref` 改为 `00_知识源文件_SOURCE/SRC-20260917-001/客户素材需求清单_修订完善版.docx`。不是重新核验有效性，故不改 `last_verified_at`，也不把过期复核日判为失效。

四张卡的 `问法`、`同义问法`、`答案` 逐字保留；仅每张内嵌元数据的 `status: active` 改 `status: review`，`source_ref` 明示 `SRC-20260917-001-01` 的修订 DOCX，并增加卡片级 `source_location`。旧 `confidence: 高` 仅代表原整理者的对应信心，不能覆盖外层 review 或授予权利；新版在 Usage boundary 明确这一点。候选定位如下：

| 卡 ID | 修订 DOCX 定位 | 新增证据说明，不改原答案 |
| --- | --- | --- |
| `RAG-CLIENT-MATERIALS-001` | `T2R2–R9` | 基本信息来自修订版；原始版无此独立表。联系方式只是未填字段。 |
| `RAG-CLIENT-MATERIALS-002` | `T8R2–R9`，授权另见 `T5R10`、`T10R3–R6` | 视频条目和授权条件分开引用；“AI 输入”不等于客户允许上传第三方模型。 |
| `RAG-CLIENT-MATERIALS-003` | `T1R1`、`T5R8–R10`、`T8R3–R9`、`T9R3/R5/R10`、`T10R2–R8`、`P29–P30` | 是跨段综合判断；`待审核` 在修订 DOCX 中未检得字面出现，是 **PAISHU 知识治理标签**，不是客户模板原话或已获客户审核。 |
| `RAG-CLIENT-MATERIALS-004` | `T11R2–R8`、`T10R8`、`P31–P32` | 验收与发布前最终审核来自修订版；原始版无独立交付验收部分。 |

新版 `Evidence and source mapping` 必须逐卡写出上述 `source_id + T/P` 地址，并解释 `SRC-20260917-001-03` 是原始历史版、`SRC-20260917-001-02` 是修订 DOCX 的派生转写；不能把三者说成三份独立权利证明。`Conflicts` 必须记 wrapper/内嵌旧状态与来源差异、未取得实际客户授权和当前适用性核验。`Usage boundary` 限空白模板的本地内部参考；遇到已填联系人、电话、地址、身份证等真实数据必须重新判密级/脱敏；`T10R6` 四个 AI 授权选项未勾选，不能向外部 Provider 发送。正文不新增客户事实、商业声明或授权结论。

## 最小写集与旧快照失效门

待执行 A1 的原子写集上限：**1 个新正式 MD + 3 份资产索引 + 2 份全局索引 + `catalog.json` + 根 marker + 1 份执行收据**，共 9 个精确路径。收据命名 `G/CLIENT_MATERIALS_RAG_REVIEW_REVISION_RECEIPT__20260925.md`，冻结时不存在，执行前重查。旧 `G/FULL_CORPUS_DISPOSITION_LEDGER__20260925.json/.md` 保留为 04:57 的历史快照，**不原地改、不在本批重建 839 KB 级 ledger**。旧 JSON 的该 ID `current_document_path=...__20260917.md`、`current_document_sha256=sha256:0444446d...`、`source_ref=...原始版.docx` 及其 `source_inputs_sha256` 在切换后均不再代表当前前态。收据必须精确记录该 ID 新路径/实算 SHA/修订 DOCX source_ref、旧两份 ledger 的 SHA、全局目录前后 SHA，并独立断言其他 **762 个当前 ID** 的目录记录不变；不能把旧 99 项 `review_other` 集合作为下一批的文件前态。分类仍是 `review_other`，不是激活或处置重分类。

`G/FULL_LIBRARY_CLOSURE_CONTROL__20260925.md` 由主线程单独负责，在接收本批独立验收后追加“旧 ledger 仅历史证据；本 ID 的新当前路径/SHA/source_ref 取本批收据及当前 `KNOWLEDGE_INDEX`、`VERSION_INDEX`、`catalog.json`，后续批次重新冻结前态”的明确指针。该控制台不在本 CIO 写集；若指针未完成，禁止以旧 ledger 的路径/SHA 启动新执行批。将来若要重建全库 ledger，另做精确派生任务及 digest 验收，本批不承诺全库快照已刷新。

不写：两级 `SOURCE_INDEX`、全局 `TAG_INDEX`、三份 SOURCE、旧 v1.0、同资产结构化清单、资产 `README/GOVERNANCE/LANDING_RECEIPT`、全局 `README/ASSET_INDEX/REVIEW_QUEUE` 以及历史诊断/复核队列。前六个目录/队列文件的历史候选语句不是本次当前状态权威，当前选择只由四索引和新 MD 确定；若确定性目录构建显示它们有意外字节差异，本计划停下复核，不扩写集。外部数据库、向量、集合、Provider、Portable、Live、Current、访问级别与发布清单完全排除。

## 交易门、验收与回退

1. 执行前重新验证计划 SHA、上表目标及只读依赖 SHA、三源真实字节、新正式文件/收据空位、现行时区日期、平台写权限。任何目标/前态/日期/源身份漂移立即停止，不以本计划旧哈希硬写。先在仓库外 `/private/tmp` 用 `mktemp -d` 建精确目标的可恢复备份，逐份复算与上表一致；新文件只用不存在的目标路径。
2. 以 `apply_patch` 建新知识并精确改资产索引/marker；由现有全局目录构建逻辑只读重编译到外部暂存，对比旧全局目录，要求**只有** `KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 有预期差异，再提交精确三文件。`SOURCE_INDEX`、`TAG_INDEX`、`ASSET_INDEX`、`REVIEW_QUEUE`、`README` 若有非预期差异则停。旧 ledger 字节保持不变。
3. 验收：旧版与三 SOURCE SHA 不变；目标 ID 在两级 `KNOWLEDGE_INDEX` 各恰一当前行；两级 `VERSION_INDEX` 旧 v1.0 非当前、新 v1.1 当前且互相指向；资产 `TAG_INDEX` 的十个标签仅换该 ID 的 current_file；三 source_ids 与两级 SOURCE_INDEX 无变；新旧四卡问法/同义问法/答案逐字段相等，四处内嵌 `review`；根 marker 只新增一条旧版精确排除且不排除新版/其他当前 MD；当前目录 763 个唯一 ID 中只有目标记录变更，另 762 条不变；旧 ledger 两文件原 SHA 不变且在收据中明示“非当前前态”。
4. 跑 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`，预期 80 资产、853 来源、**768 正式 MD**、320 索引、0 错；已知 74/8/1 风险计数不因本次扩大。在线 G10 用单次命令 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required`，要求 0 Finding、0 mutation、80/80 活动投影对账。G10 通过不等于四卡已核验有效、客户授权或允许向量化。
5. 任一中途失败：只针对本计划精确目标，从已验 `/private/tmp` 备份恢复；新建 MD、收据如未通过则移入该外部可恢复目录，不清理广域路径；复算全部旧 SHA、确认旧版仍为唯一当前且 G10/Markdown 回到基线。成功后写执行收据列前后 SHA、备份路径、差异、验证、回退次数和旧 ledger 失效范围；主线程独立验收后才更新控制台指针。

**停止条件**：修订 DOCX 指纹不符、旧版或索引漂移、新版同日文件占用、卡片核心答案无法逐字保持、source_ref 与 source_ids 无法一致、根 marker 不能精确排旧、目录输出超出预期、旧 ledger 被误当当前前态、Markdown/G10 不通过、平台拒绝写入或敏感/授权信息被要求外发。本计划没有任何向量、Provider 或状态激活权限。

本轮**只写本计划**。写后只读验收已完成：全库 Markdown-first `ok=true`，80 资产/853 来源/767 正式 MD/320 索引、`errors=[]`、既有风险 74/8/1；在线 G10 `ok=true`、0 Finding、80/80 活动对账、0 mutation。此为执行前基线，不是拟议 v1.1 的验收。

<!-- PAISHU_META created_at=2026-09-25T16:29:13+08:00 updated_at=2026-09-25T16:33:12+08:00 last_verified_at=2026-09-25T16:33:12+08:00 authority_scope=project-governance-plan source_hash=sha256:6794ff6882c9b5d921c44572327b97201a92ebbb58b7383a2a237090644cd77f freshness_status=current supersedes=none superseded_by=none -->
