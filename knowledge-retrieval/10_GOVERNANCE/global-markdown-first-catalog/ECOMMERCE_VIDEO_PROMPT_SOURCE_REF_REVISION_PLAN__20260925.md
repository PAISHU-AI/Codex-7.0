# A1 计划｜电商 AI 视频提示词主来源指针纠偏

- 冻结时间：2026-09-25 17:12（Asia/Shanghai）；知识库唯一负责人：PAISHU；计划模式 `mutation_authority=false`。
- 唯一目标：`KB-61-AIGC-VIDEO-PROMPT-TEMPLATES-ECOMMERCE-AI-VIDEO-PROMPT-TEMPLATE-D28F81EDEC4A`，资产根 `knowledge-retrieval/60-AI能力层/61-提示词资产/aigc-video-prompt-templates/`。本文件只是精确执行计划，不是修订完成或知识有效性核验回执。
- 依据：[Batch23 两 DOCX 保真证据](VIDEO_PROMPT_TWO_DOCX_FIDELITY_BATCH23.md)，SHA-256 `7386bc8c9cdd2de5c76b7ec71bc09268d448fe5656177e8c701c93b92e19e3b7`。该 ID 的当前外层 `source_ref` 错指短剧 DOCX；电商 DOCX `SRC-20260917-001-02` 的标题、64/64 个长度不少于 8 字的段落和 138/138 个长单元格文本可映射到电商正式正文。此保真不证明模型规格、效果数值、权利或现时适用性。

## 版本链、日期与空位

当前电商 ID 仅有 `ecommerce-ai-video-prompt-template-d28f81edec4a__20260917.md` v1.0，资产 `VERSION_INDEX` 仅一条该 ID 的 `is_current=true`；同资产短剧 ID 是独立知识，不并版。拟议 `10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md` 与本计划路径、拟议收据 `ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_RECEIPT__20260925.md` 在冻结时均不存在。2026-09-25 为本机 Asia/Shanghai 的实际日期，此主题当日首份新版本用 `__20260925.md`，执行前若出现占位须停，不自动换 `r02`。

新正式 MD 版本号 `1.1`，稳定 `id/knowledge_id` 不变；`generated_at/updated_at=2026-09-25`，`supersedes` 指旧 v1.0。保持 `status: review`、`freshness_status: pending_review`、`access_tier: internal`、`owner: PAISHU`、三项 `source_ids` 原顺序、`source_date:null`、`last_verified_at:null`、`last_reviewed:2026-07-30`、`review_due_at:2026-09-17`、`effective_from/effective_until:null`、知识类型和 tags。**仅把外层主要 `source_ref` 改为** `00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx`；`## Core knowledge` 到 `## Evidence and source mapping` 之间全部提示词、模型/效果主张及内嵌旧头逐字节语义保留。新 wrapper 的 `Applicable scope/Evidence/Conflicts/Usage boundary/Review record` 可补“本次只纠血缘，现时模型/权利仍待核”说明，不得把 `allowed_use` 自述当许可证。`source_date` 虽有文内日期候选，本批不顺带改；过复核日只意味待复核。

## 冻结输入 SHA-256 与精确目标

表中 `A/` 为上述资产根，`G/` 为 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。执行前必须逐项重算；任何漂移本计划失效。

| 文件 | 前态 SHA-256 | 角色与预期差异 |
| --- | --- | --- |
| `A/00_知识源文件_SOURCE/SRC-20260917-001/ai-short-drama-comic-premium-video-prompt-template.docx` (`SRC-...-01`) | `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda` | 只读；短剧原件不支持电商主来源。 |
| `A/00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx` (`SRC-...-02`) | `512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0` | 只读；拟议新主来源，须与 SOURCE_INDEX 的 ID/相对路径/SHA 一致。 |
| `A/00_知识源文件_SOURCE/SRC-20260917-001/validation-summary.json` (`SRC-...-03`) | `9c1341ad8ef999b10922fe84780cd030606a524f3afa813ac902b6516322540e` | 只读派生验收记录，不是独立权利或现时能力证据。 |
| `A/10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260917.md` | `ebe13cc5d7c22b624d2b026e4e5096439e947ecb8d62301c8b574505f0158fd2` | 旧 v1.0 只读保留，不改任何字节。 |
| `A/10_知识文档_KB/ai-short-drama-comic-premium-video-prompt-template-3d71eb879a73__20260917.md` | `fe308cb67355984ce382562f23873350a3a968120e157fb6ed1cf6791c0d22af` | 独立短剧 ID 只读，不顺带修订。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `bc565bb7ce76e7ea64617a5ebde67d122893b07b9a08b4511ef0416ebee4a965` | 写：仅电商 ID 一行 v1.1/current_file，状态仍 review。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `a6a0da3c251c6206d1222cce0b5bbb4b12a3331db1a9e8cc82bb7cb32d1e09bd` | 写：电商 v1.0 `false/superseded_by`，增 v1.1 `true/supersedes`。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `79f1d572b30d77a9370f7229a3edb2ce87b945ed1086efe684360d9fb25d085c` | 写：仅含电商 ID 的当前文件路径；短剧 ID/路径保留。 |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `0382b8b07662532a08c8e9559030dd8ff59c42a0317fa30c7ec9e7715834a0c3` | 只读；三 source_ids 及两知识 ID 反向关系不变。 |
| `G/KNOWLEDGE_INDEX.md` | `94c22044a481d0852333bd747db35b7b39360828c9c9a678c4a6f1c13d4ce3a8` | 写：仅电商 ID 当前路径。 |
| `G/VERSION_INDEX.md` | `9797f710be2c86cfd3500d85cb8891d1eaccca4348104b36b517699a63ac7810` | 写：仅电商旧/新两行。 |
| `G/catalog.json` | `817d1497b608acadacba8d07e46573fbd10d9bcecb3a15e117e2cd0b1291946d` | 写：确定性重编译当前记录、版本与 digest。 |
| `G/SOURCE_INDEX.md` / `G/TAG_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` / `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | 两者只读，source_id 与 tag 成员不变。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `67ae71840fdbfcda5d8593953df6c5c02c3e010415affda5046736ccf6d81062` | 写：仅在 `exclude_globs` 新增电商 v1.0 的精确相对路径；不删已有排除、不排除新版。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json/.md` | `6900eabf13733f3276a801935b4b31bab363f94514a26afddf7d244218408963` / `9dbf78ac6613239dade20a33047fe514fedd08639148be16e9eec6c4c06ab78e` | 只读当前批前态；本批切换后须标为历史，不在本批覆盖或生成 r03。 |

## A1 最小事务、快照续接与验收门

待执行写集仅 **9 个精确路径**：一个新 v1.1 MD、资产 KI/VI/TAG 三份、全局 KI/VI 两份与 `catalog.json`、知识根 marker，以及新 `G/ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_RECEIPT__20260925.md`。两级 SOURCE_INDEX、全局 TAG/ASSET/REVIEW_QUEUE/README、已登记 SOURCE、两份旧知识 MD 与 r02 ledger 均不写。`G/FULL_LIBRARY_CLOSURE_CONTROL__20260925.md` 由主线程在独立验收后续接，不在 CIO 写面；若执行时其他目录派生文件有意外差异则停，不扩写集。

1. 执行门：重算计划 digest、上表全部 SHA、注册根/日期、版本链和两个新文件空位；检查平台对 9 精确目标的写权限。仓库外 `/private/tmp` 用 `mktemp -d` 备份 7 个既有写目标（资产三索引、全局两索引/`catalog.json`、根 marker），逐份复算与前态一致。无一通过不得开始。
2. 用 `apply_patch` 创建新 MD 和本地索引/marker；对新旧 `Core knowledge` 做逐字节比较，要求所有提示词正文及原有模型/效果主张不变。资产标签只换电商当前文件，短剧行/关系不变。以现有目录构建逻辑在外部临时重编译，8 个全局目录文件逐字节比较，要求**只有** `KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 变化后再精确提交。旧 v1.0 由 marker 精确排除运行元数据扫描，当前新版不能被排除。
3. 验收 763 当前 ID 中仅电商 ID 的 `document_path/source_ref` 及新 MD SHA 改，其他 762 ID 记录不变；状态/密级/三 `source_ids`/主分类 `review_other` 与 80 份活动发布清单不变。两级 KNOWLEDGE_INDEX 各一当前行、两级 VERSION_INDEX 旧非当前/新当前相互指向；SOURCE_INDEX、三原件与短剧正式 MD 字节不变。Markdown-first 预期 80 资产、853 来源、**769 正式 MD**、320 索引、0 错，已有风险 74/8/1 不扩大；在线 G10 单次 `env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 要求 0 Finding、0 mutation、80/80 对账。
4. r02 ledger 当前该 ID 仍记录旧 `...__20260917.md`、`sha256:ebe13cc5...` 和短剧 DOCX 主来源。成功收据必须写明新路径/实算 SHA/电商 DOCX 主来源、r02 两文件前态 SHA、其余 762 ID 不变，并明确 **r02 不得继续充当新批文件前态**；主线程随后在全库控制台指向收据和当前全局 KNOWLEDGE/VERSION_INDEX。r03 全库台账刷新另做有界派生任务，不在本 A1 事务内。知识仍 `review/hold`，不发向量或外部模型。
5. 任一目标/来源/目录/状态/权限/测试漂移或写入失败，仅从经哈希确认的仓库外备份恢复本计划 7 个既有写目标；新建 MD/收据移入外部可恢复目录，验证旧版重新为唯一当前且 Markdown/G10 回基线，报告回退。不得使用广域清理或改动 SOURCE/数据库/向量/Provider/Portable/Live/Current。

**停手条件**：主要电商 DOCX 的登记身份或指纹不符，旧核心正文不能逐字保持，同日路径占位，短剧 ID/访问级别/状态被牵连，目录重编译超出预期，旧版不能精准排除，r02 误用为新前态，或 G10/Markdown 不通过。本计划没有知识激活、现时模型事实确认、客户材料外传、数据库/向量/集合变更权限。

## 计划阶段只读验收

本轮只写本计划。落盘后全库 Markdown-first `ok=true`，80 资产/853 来源/768 正式 MD/320 索引、`errors=[]`、既有风险 74/8/1；在线 G10 `ok=true`、0 Finding、80/80 活动对账、0 mutation。此为执行前基线，**不是**拟议 v1.1 的验收。

<!-- PAISHU_META created_at=2026-09-25T17:12:47+08:00 updated_at=2026-09-25T17:14:31+08:00 last_verified_at=2026-09-25T17:14:31+08:00 authority_scope=project-governance-plan source_hash=sha256:7386bc8c9cdd2de5c76b7ec71bc09268d448fe5656177e8c701c93b92e19e3b7 freshness_status=current supersedes=none superseded_by=none -->
