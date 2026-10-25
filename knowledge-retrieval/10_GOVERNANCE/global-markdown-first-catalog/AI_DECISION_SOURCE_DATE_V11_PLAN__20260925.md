# A1 冻结计划｜AI 企业决策知识的原件日期补录

- 冻结时间：2026-09-25 20:12（Asia/Shanghai）；负责人 PAISHU；唯一知识 ID `KB-51-AI-ENTERPRISE-DECISION-COGNITION-DOC-AA38AB8352F4`。
- 前置证据：[Batch32 三份来源审查](BUSINESS_METHODS_THREE_ID_SOURCE_REVIEW_BATCH32__20260925.md)。此计划仅做本地同 ID `review` 版本/日期修正，**不激活知识、不改写核心正文、不改密级、不发布向量**。
- 路径缩写：`A=knowledge-retrieval/50-方法论与交付层/51-方法论与已验证规律/ai-enterprise-decision-cognition`；`G=knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog`。源文 `A/00_知识源文件_SOURCE/SRC-20260917-001/AI时代的企业决策与认知升级.MD` 第 5 行明示 `2025年10月30日`，真 SHA-256 `0b6d03b6b33acb8157e00bcc38cd56fca9d77d0ce34ec7d9762e37174d2ae29d`，只读。

## 精确前态、空位和写集

| 精确路径 | 冻结前态 SHA-256 | 计划操作 |
| --- | --- | --- |
| `A/10_知识文档_KB/AI时代的企业决策与认知升级-aa38ab8352f4__20260917.md` | `f2d9eda41250782fb5f1d405ab53083cca2569c18418be81404f61d132e35c43` | 旧 v1.0 只读、保留原字节。 |
| `A/10_知识文档_KB/AI时代的企业决策与认知升级-aa38ab8352f4__20260925.md` | **ABSENT** | 新建 v1.1，`source_date: 2025-10-30`；Core knowledge 原字节不变。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `0c500020c4c054de593ed8ed420e03406864c2da48d704978e44ece6164d915b` | 仅本 ID 当前版本与路径。 |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `5a4508295c825edeada751abeb56c6c8b0e9a0b08c21330bd9b563585433b18b` | 仅 `SRC-20260917-001-01` 日期 `null→2025-10-30`，路径/SHA/tier 不变。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `6091badfcf64a88a65eb67d335bf522e99dd1c684875bb60089cd72cb58b0163` | 旧行非当前并反向指新版；新增唯一当前 v1.1。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `7a81a6044269b003700f79c0020d78fd8ecc24738793e0be3c43f9fc7c3134c6` | 仅当前路径及更新日，标签成员不变。 |
| `G/KNOWLEDGE_INDEX.md` | `93e561a0752c5c31046d10ac30c488a29151d55fc275243b779abbe530a5e250` | 构建器仅本 ID 路径变化。 |
| `G/SOURCE_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` | 仅 `A#SRC-20260917-001-01` 日期变化。 |
| `G/VERSION_INDEX.md` | `30657756617d2a517f75f2ee519794251e733c259093b418a6a87b9e69cbc4f5` | 仅本 ID 的新旧两行。 |
| `G/catalog.json` | `205485f9eaa9863c229f08655bcb7d8a805d28bc985de35e34c971aa95db83a2` | 确定性编译，其他 762 个当前 ID 全字段不变。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `80614c4c591aee87810368f3f51842397dba663e1bda0b1f02f4464a3af36c42` | 仅精确排除旧 v1.0 运行扫描，新版不排除。 |
| `G/AI_DECISION_SOURCE_DATE_V11_RECEIPT__20260925.md` | **ABSENT** | 成功后新建执行收据。 |

已有写目标恰 9 个：资产四索引、全局 KI/SOURCE/VI/catalog、根 marker；执行前为其在仓库外 `/private/tmp` 建精确备份并逐 SHA 复核。两个新目标必须仍不存在，执行当日本机业务时区必须仍为 2026-09-25。上述任何一个前态漂移、目标占位、来源哈希变化、平台权限失败均停止并重拟，不覆盖或扩大写集。

## 内容与验收

新 MD 保持 `id/knowledge_id/title/knowledge_types/owner/internal/source_ids/source_ref/status=review/freshness=pending_review/review_due_at/effective_until/last_verified_at=null/tags` 不变；版本 1.1，`generated_at=updated_at=2026-09-25`，`supersedes` 指旧路径。仅补原件明示日期，并将旧 v1.0 治理说明中自相矛盾的 “non-current review candidate” 改为“当前版本仍待复核；不可作为已核验事实或发布到外部 Provider”。第一方 DOE 与微软网页仅保留在 Batch32 治理证据，不加入正式 `source_ids`、不暗示整篇事实验收或权利许可。

修改资产索引及 marker 后，先在知识根内创建**唯一临时候选目录**供官方目录构建器输出，逐文件比对：预期全局只改 KI、SOURCE、VI、catalog；`README/ASSET_INDEX/TAG_INDEX/REVIEW_QUEUE` 必须逐字节不变。候选比对通过后仅用 `apply_patch` 精确更新上述四文件，并把候选目录移至仓库外留作失败证据；不得从临时目录推定额外写权。验收要求：763 唯一当前 ID、正式 MD 773→774、来源 853、资产 80、索引 320，Markdown-first 0 错；在线 G10 0 Finding、80/80；旧 SOURCE 与 v1.0 SHA 不变；新 v1.1 仍不在向量发布清单。r05 原字节保留为本事务前态快照，控制台注明其单 ID 路径已过时；如需 r06，另按真实当前目录冻结派生计划。

失败时仅按仓库外已验备份恢复计划内 9 个既有写目标；本事务新建的 MD/收据移出知识根并留可恢复路径；复核 validator/G10 和前态，再报告剩余风险。不得删除旧正式知识、任何 SOURCE、其他 ID 或数据库/向量记录。本计划不授权 Provider、集合、Portable、Live、Current、版权放行或状态激活。

<!-- PAISHU_META created_at=2026-09-25T20:12:05+08:00 updated_at=2026-09-25T20:12:05+08:00 last_verified_at=2026-09-25T20:12:05+08:00 authority_scope=project-governance-plan source_hash=sha256:14361893a76bc66ff35e1c02376dff067b2efd978b37e7e82db0e629a37a4c4e freshness_status=current supersedes=none superseded_by=none -->
