# A1 执行收据｜电商 AI 视频提示词主来源指针纠偏

- 执行日期：2026-09-25（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 绑定计划：`ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_PLAN__20260925.md`，执行前 SHA-256 `d94a32db20a77db62c022c1e2363239d83e6deadb32f77e781c6ff684702a854`。仅执行同一知识 ID 的本地 `review` 血缘修复；本回执不证明 Seedance/即梦现时能力、效果数值、权利或客户授权。
- 前置门：计划、Batch23 报告、三份 SOURCE、旧电商/短剧 MD、资产/全局索引、目录、根 marker 与 r02 ledger 的真实 SHA 均同计划冻结值；新 v1.1 和收据路径执行前不存在，日期及平台写权限通过。
- 外部可恢复备份：`/private/tmp/paishu-ecommerce-video-a1.lmlOIf/`，7 个既有写目标逐份 `cp -p` 并复算，7/7 与计划前态 SHA 相同；其中 `catalog-stage/` 仅为仓库外目录重编译临时验收副本。回退 `0` 次，备份保留供主线程独立核对。

## 九个精确写目标

`A/` 为 `knowledge-retrieval/60-AI能力层/61-提示词资产/aigc-video-prompt-templates/`，`G/` 为 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。

| 写目标 | 前态 SHA-256 | 写后 SHA-256 / 精确差异 |
| --- | --- | --- |
| `A/10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md` | 不存在 | `e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c`；同 ID v1.1、`review/pending_review/internal`，主要 `source_ref` 改为登记电商 DOCX `SRC-20260917-001-02`。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `bc565bb7ce76e7ea64617a5ebde67d122893b07b9a08b4511ef0416ebee4a965` | `3cb76e88be65010cddaf776694221118c3078586fb3efa57e6409cab0b32b64c`；仅电商行 v1.1/current_file。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `a6a0da3c251c6206d1222cce0b5bbb4b12a3331db1a9e8cc82bb7cb32d1e09bd` | `1ec525efb75aace9edf248005a4a2d35398645c2a29054e32aab9b09599b8650`；电商旧 v1.0 非当前、新 v1.1 当前且互相指向。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `79f1d572b30d77a9370f7229a3edb2ce87b945ed1086efe684360d9fb25d085c` | `4ecfc7e68fcd8fdd7b27c0b80d38fb676414efdd329700d36726caf4b28fc79a`；仅三个含电商 ID 标签行的电商当前路径/日期变，短剧路径不变。 |
| `G/KNOWLEDGE_INDEX.md` | `94c22044a481d0852333bd747db35b7b39360828c9c9a678c4a6f1c13d4ce3a8` | `b4a3e21d5a38d6743eba41476b3dc185f42fb1f9f959c0a70afb233f7a479789`；仅电商目标当前路径。 |
| `G/VERSION_INDEX.md` | `9797f710be2c86cfd3500d85cb8891d1eaccca4348104b36b517699a63ac7810` | `a08597b63c257050101b0682fc3cbd3204a43a13b7f86336fb7fbef7bdf46de8`；仅电商目标旧/新版本行。 |
| `G/catalog.json` | `817d1497b608acadacba8d07e46573fbd10d9bcecb3a15e117e2cd0b1291946d` | `a002975a68775af5679b23ced01a26c7557588b46e55f39baae56e6faa412417`；确定性重编译并与外部暂存逐字相等。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `67ae71840fdbfcda5d8593953df6c5c02c3e010415affda5046736ccf6d81062` | `81e2db6e3d16ad80626f82a39e2706043e05c1fdf53a89c47bba1e91f579b850`；`exclude_globs` 仅新增电商旧 v1.0 的精确相对路径，已有排除不动。 |
| `G/ECOMMERCE_VIDEO_PROMPT_SOURCE_REF_REVISION_RECEIPT__20260925.md` | 不存在 | 本收据；自身最终 SHA 由外部实算，不在文内作自指纹。 |

## 独立一致性与保护

- 旧/新电商 MD 的 `## Core knowledge` 段逐字节相同；新 frontmatter 保持稳定 `knowledge_id`、`review/pending_review/internal`、三 `source_ids`、`source_date:null`、`last_verified_at:null`。旧电商 MD SHA `ebe13cc5d7c22b624d2b026e4e5096439e947ecb8d62301c8b574505f0158fd2` 与短剧 MD SHA `fe308cb67355984ce382562f23873350a3a968120e157fb6ed1cf6791c0d22af` 均未变。未对模型规格、效果或权限作新背书。
- 三份 SOURCE 实算 SHA 保持 `8fd0ad50f10ec0de6cf2cac5d4163f711abb821dc3cbbd9cd074ecf4800ebeda`、`512e084f7827c7d610d67ca0fca795e862317400ee763d4410647f216814d1b0`、`9c1341ad8ef999b10922fe84780cd030606a524f3afa813ac902b6516322540e`；资产与全局 `SOURCE_INDEX`、全局 `TAG_INDEX` 均保持原字节。
- 全局目录外部重编译得到 763 个当前 ID、769 个正式版本、853 个来源。其 8 个文件逐字节比对仅 `KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`catalog.json` 有预期差异；新旧 `catalog.json` 的 763 个当前记录仅电商 ID 的 `document_path/source_ref` 两字段变化，其余 762 ID、sources/tags/其他版本记录不变。根 marker 排除旧版且不排除 763 份当前知识。`independent_primary_acceptance=passed`（主线程只读验收，仅限本次 A1 血缘修复）。
- r02 全库 ledger 的 JSON/MD SHA 仍为 `6900eabf13733f3276a801935b4b31bab363f94514a26afddf7d244218408963` / `9dbf78ac6613239dade20a33047fe514fedd08639148be16e9eec6c4c06ab78e`，**现仅作本次切换前的历史快照**。其中该 ID 的旧路径 `...ecommerce-ai-video-prompt-template-d28f81edec4a__20260917.md`、旧 SHA `sha256:ebe13cc5...` 和短剧 DOCX 主来源不可再作写入前态。当前值为 `60-AI能力层/61-提示词资产/aigc-video-prompt-templates/10_知识文档_KB/ecommerce-ai-video-prompt-template-d28f81edec4a__20260925.md`、`sha256:e7223f29df3a1d522789af292139198615f34c298be7c6a843c83e3adc7fd73c`、`00_知识源文件_SOURCE/SRC-20260917-001/ecommerce-ai-video-prompt-template.docx`。该 ID 仍为 `review_other`；本批不把 r02 伪称已刷新，r03 另做派生任务。

## 验收与边界

| 检查 | 结果 |
| --- | --- |
| Markdown-first 全库 | `ok=true`、80 资产、853 来源、769 正式 MD、320 索引、0 错；既有四 marker/水印/来源密级风险 74/8/1 不变。 |
| 在线 G10 | 单次命令取消 `HTTP_PROXY/HTTPS_PROXY` 后 `ok=true`、0 Finding、0 mutation；活动发布清单/文档 80/80、缺失 0、额外启用 0。 |
| 排除动作 | 未修改数据库、向量、集合、Provider、发布清单、Portable、Live、Current、访问级别或客户材料；未激活两份视频模板。 |

本地 A1 事务完成、回退 0 次。主线程须在独立验收后于 `FULL_LIBRARY_CLOSURE_CONTROL__20260925.md` 续接本收据与当前全局索引，并显式声明 r02 ledger 不再是该 ID 的当前路径/指纹来源；在此前不得以 r02 的该 ID 前态启动下一批。两模板的当前模型适配、权利与效果仍待负责人核对，`last_verified_at:null`。

<!-- PAISHU_META created_at=2026-09-25T17:22:00+08:00 updated_at=2026-09-25T17:22:00+08:00 last_verified_at=2026-09-25T17:22:00+08:00 authority_scope=project-governance-execution-receipt source_hash=sha256:d94a32db20a77db62c022c1e2363239d83e6deadb32f77e781c6ff684702a854 freshness_status=current supersedes=none superseded_by=none -->
