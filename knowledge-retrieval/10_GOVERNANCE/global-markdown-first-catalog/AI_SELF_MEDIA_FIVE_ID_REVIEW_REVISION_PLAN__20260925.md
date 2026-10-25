# A1 计划｜五份 AI 自媒体工作流同 ID v1.1 待复核修订

- 冻结时间：2026-09-25 23:21（Asia/Shanghai）；负责人 PAISHU；唯一证据依据 [Batch38 五项核验](AI_SELF_MEDIA_FIVE_ID_ZIP_LINEAGE_REVIEW_BATCH38__20260925.md)。本计划仅对本地知识的来源关系、错误主引用和迁移期治理标注修订，保持五份均 `review/pending_review/internal`，不激活、不改 SOURCE 真字节或历史 v1.0，不写向量、数据库、Provider、Portable、Live 或 Current。
- 唯一资产 `A=knowledge-retrieval/60-AI能力层/65-AI工作流与智能体协作/ai-self-media-workflow-corpus/`；全局目录 `G=knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。前态 r07 JSON 真 SHA `0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207`，当前 763 ID。五新文件在本计划冻结时均为空位，日期后缀只能取执行当日实际业务日期；跨日须重冻空位/路径。

| 稳定知识 ID | 旧 v1.0 真 SHA-256 | 唯一新增 ZIP source_id | v1.1 主来源 |
| --- | --- | --- | --- |
| `KB-65-AIGC-XIAOHONGSHU-PREDICTION-AIGC-E83D3A3ABE7A` | `ad7e682f570cf7dfeb7e78ec0b3dd9ea307be511177b3e6fa814d61510974c1b` | `SRC-20260917-001-0038` | 维持原 MD `0001` |
| `KB-65-CREATIVE-SCRIPT-WRITING-DOC-A799EF7D0CA5` | `999ada73231e3debdd57cee695377aabe59321d2d789129c81735ee58309676e` | `SRC-20260917-001-0043` | 维持原 MD `0066` |
| `KB-65-RESEARCH-INFO-COLLECTION-DOC-8BF98D51C872` | `cd1236869d3a7990a9de3ecd05f08994b71e3c0ab477c4c287c7dc87134fc46a` | `SRC-20260917-001-0045` | 从误指图片 `0070` 修正为登记原 MD `0071` |
| `KB-65-RESEARCH-VIRAL-CONTENT-DOC-0F3358502B2F` | `d49d66f2d88a293e5421ef3680d5c481e21c64750f9b0e575666e46c6a85a71d` | `SRC-20260917-001-0046` | 从误指图片 `0072` 修正为登记原 MD `0080` |
| `KB-65-SOP-WECHAT-VIRAL-ARTICLE-DOC-A8F7D4690B45` | `e99f6d9622ee18692a356ff772a1e238d83624a5aa1645e006b00c064e152518` | `SRC-20260917-001-0039` | 维持原 MD `0081` |

五份新文件须保留全部核心模板正文和原 source_ids 顺序，仅在末尾追加 ZIP ID，版本设 1.1、`generated_at/updated_at` 取执行日、`supersedes` 指同 ID v1.0 路径；`source_date=null`、`last_verified_at=null`、`review_due_at` 不变。Core 中的旧内层 YAML 只作历史编纂说明，不沿用 `active`；五处断链改为未登记当前一方规则来源的待补提示，不虚构 SOURCE。不得以本地 ZIP 字节一致判定作者、版权、平台适用性或效果。

## 精确写集与前态

| 既有写目标 | 前态真 SHA-256 |
| --- | --- |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `9a07cf1cc4a42d39006c412158514c7953dcd8c203dead988ef2af78c7a9f8f9` |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `d4ab987b2cf930659fc6bcea33804cf4b608bdc2d0103bc7b364611d222ea1bf` |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `f3b292c8eaeaf7f2669117469cf6790f5d139d865cf1c2acabfeed9f41570432` |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `159339774a707fdc672668b8e881fa14e9d71ae2567320b7c015c7be6ea61335` |
| `G/KNOWLEDGE_INDEX.md` | `ef3a6c4f4f830f506fee8cf107b8d904b4d547f48d05fd581472985c88bdcee1` |
| `G/VERSION_INDEX.md` | `9982069620025f3bad2d7321fc87f34cf1a55d9b20892d423e07e3cd4c4c075e` |
| `G/catalog.json` | `58fc962314e83caed733582cad9ceabedb4facad5363c7ce2a7deac9b0fdb50a` |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `0ef4993155010ff004f447fa1df15bccbe314fcb23fe79d0595f59f90088a350` |

另有五份新 v1.1 MD 和本批收据，共六个 ABSENT 目标。若 r07、八个既有写目标、五旧 MD、五新空位或业务日期漂移，停止本事务并另立计划。执行前仅对八个既有写目标建仓库外精确备份，逐件比 SHA；无需复制原件。资产 KI/SOURCE/VI/TAG 与五新 MD 必须双向一致；资产 SOURCE_INDEX 仅把 `0038/0039/0043/0045/0046` 五行占位改为各自精确 ID。根 marker 仅排除五旧 v1.0。官方全局目录候选应只改变 G/KI、VI、catalog 三项，G/SOURCE、TAG 与其余投影必须逐字不变；其余 758 个 current 记录及 853 个 SOURCE 对象保持不变。

成功门：Markdown-first 预期 777→782、80 资产/853 SOURCE/320 索引/0 error；G10 0 Finding、80/80；五 ZIP 和五旧 MD 真 SHA 不变。r07 保留历史快照，不覆盖；后续独立刷新 r08，必须在受控脚本中仅容许上述五 ID 的 path/SHA/source_ids/source_ref 变化。若任何门失败，停止事务，在精确备份范围内恢复，不删除 SOURCE 或历史知识。

<!-- PAISHU_META created_at=2026-09-25T23:21:00+08:00 updated_at=2026-09-25T23:21:00+08:00 last_verified_at=2026-09-25T23:21:00+08:00 authority_scope=project-governance-plan source_hash=sha256:0becf737a90d0ba2742c20ae82285b22ab1e7bc3866d094b861ca64c093d7207 freshness_status=current supersedes=none superseded_by=none -->
