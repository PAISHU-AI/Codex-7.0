# A1 计划｜全库处置台账 r03 → 单份 r04 双 ID 确定性刷新

- 冻结日：2026-09-25（Asia/Shanghai）；唯一知识库负责人：PAISHU；当前模式 `PLAN`、`mutation_authority=false`。本文件只是执行计划，不是 r04 生成或台账发布收据。
- 背景：Batch27 已在同一资产内将两份 `review/pending_review/internal` 知识换为同 ID v1.1；现时四索引和全局 catalog 已选新文件，但 r03 的这两条仍指旧路径/SHA。当前刷新器将 `allowed_ids` 限死为 1，直接传入两 ID 会报 `single_target_required`。不能为绕过该门而伪造中间单目标快照；本计划提议一次生成一对 r04 JSON/MD。
- 精确目标 ID：`KB-51-AI-MONETIZATION-MINIMUM-LOOP-QUALITY-REPORT-A01796FE0909` 与 `KB-51-AI-MONETIZATION-MINIMUM-LOOP-RAG-CARDS-1645C2198F61`。两者之外 761 个当前 ID 不动；不改 SOURCE、正式 KB、四索引、根 marker、vector-publish、数据库、向量、Provider、Portable、Live 或 Current。

## 当前真前态与空位

计划文件 `G/FULL_CORPUS_DISPOSITION_LEDGER_TWO_ID_REFRESH_PLAN__20260925.md`、拟议 `G/FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json/.md` 冻结时均不存在；`G/` 为 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。r03 JSON/MD 的当前 SHA 分别为 `bf57ed0064aa56be2557211bc9d0680d2271b4475b24aa528613a24bcd2f3f6d` / `0dee272898f0c2baf8401b421421e8c53cf9224920c38e2fbff259ebddec5d89`，其规范 `ledger_digest=sha256:592fe97ce45166c592d0e0098a9ce980356a09505f1f6bdf6bc127f0539d2126`。旧 r03、r02 与 base 均保留原字节，不覆盖、不改名、不删除。

| 执行期文件或输入 | 冻结 SHA-256 | 角色 |
|---|---|---|
| `scripts/refresh_full_corpus_disposition_ledger.py` | `130f078dcce69c3d3b1d9264f35f074ff2bce122434631ee72c1ce1dc3b8030e` | 待有界修复；当前仅支持 1 ID。 |
| `tests/test_refresh_full_corpus_disposition_ledger.py` | `0264d67a181bfefd3783cceb8fe5898311a78973a58e37b1143c682e818614cd` | 待加拒绝与兼容测试；现有 15 项通过。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json/.md` | `bf57ed0064aa56be2557211bc9d0680d2271b4475b24aa528613a24bcd2f3f6d` / `0dee272898f0c2baf8401b421421e8c53cf9224920c38e2fbff259ebddec5d89` | 只读直接前版；r04 必须且只能从该对生成。 |
| `G/catalog.json` | `d7fbe3179775f11cfac8daf1507c9f276974f90ad00af2301e6cfa1984388d17` | 当前 763 ID / 853 SOURCE；确定性重编译通过，digest `sha256:bb055c2105068f0aec5a125d2037d014d6718267e3912a62ef48e6b650851fb7`。 |
| `G/KNOWLEDGE_INDEX.md` / `G/VERSION_INDEX.md` | `a2200913641a2aa269976b2b0ef2f4652e3bbb4fdd7ba18bc7d9ec26bc775b82` / `5803924911c6e0a62ba0451f6ec1f6ba8b3a736c34b94df04bc9104555ff623e` | r03 之后合法变化的另两项全局输入。 |
| `G/SOURCE_INDEX.md` / `G/TAG_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` / `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | r03 输入不变；只读。 |
| `G/phase7-health-source-reconciliation/INVENTORY_V2.json` / `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` | `d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917` / `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` | r03 输入不变；80 份活动发布清单只读。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `ac6947beb582f25be09a712093f33c6392e939ed386246cf83d9bcfaecb057ec` | 新旧 KB 精确排除的当前根标记；只读。 |
| `A/10_知识文档_KB/quality-report-a01796fe0909__20260925.md` | `d83c62db03aa18fac0a8b63a03d44afa31485abfe8c459c53cb70b7bb2d2f131` | 当前 quality v1.1，只读。 |
| `A/10_知识文档_KB/rag-cards-1645c2198f61__20260925.md` | `27a142a1b8ec56b0089c9696d3c6d2c38701650ac58f52e3ff5426fe1003d320` | 当前 RAG v1.1，只读。 |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `83de738982d3fffef60f82d16d974ac1a3c473e35e3134d6b6fff693d090ca45` | 30 项来源登记；只读。 |

`A/` 为 `knowledge-retrieval/50-方法论与交付层/51-方法论与已验证规律/ai-monetization-minimum-loop/`。旧 base JSON/MD 的 SHA 为 `c38b0300cec1c00974707fe0934ec3be26635c95e4908ffd013de90bb8dfe902` / `374aa12d17d9e2790fe393050fc2cf08da88c0d61e358db9c9187c64f167dbe2`；r02 JSON/MD 为 `6900eabf13733f3276a801935b4b31bab363f94514a26afddf7d244218408963` / `9dbf78ac6613239dade20a33047fe514fedd08639148be16e9eec6c4c06ab78e`。这些仅用于 1-ID Markdown 逐字兼容测试，不作为本次直接刷新前版。

从 r03 JSON 声明的七项 `source_inputs_sha256` 逐项实算，**恰好** `G/KNOWLEDGE_INDEX.md`、`G/VERSION_INDEX.md`、`G/catalog.json` 三项变化；另四项完全相同。现有刷新器的 `verify_source_inputs` 与 `verify_current_catalog` 只读门均已通过。现有 `reconcile_records` 传入上述两个 ID 则精确拒绝 `single_target_required`，这是本批待修功能边界，不是数据错误。

## 两条记录的唯一允许差异

按 r03 与当前 catalog/正式 MD 真字节对照，`quality-report` 只需更新 `current_document_path/current_document_sha256`；`rag-cards` 只需更新这两字段及主要 `source_ref`。当前 quality 的主来源仍为登记 `SRC-20260917-001-29` `source-manifest.yml`（真 SHA `ad26c8fb778a0bb32ae7452908623ad73f5154bb636a7c6edaef436784f50b7c`），RAG 主来源改为登记 `SRC-20260917-001-25` `original-qixin-dongnian.zip`（真 SHA `93e4582bd45dd7bea1beda3c1e4a8cc7ba91efad4dc69b076b7866efde982f28`）；两 `source_ref` 均须精确命中本资产 SOURCE_INDEX 中其既有 30 `source_ids` 之一。ZIP、PDF、转写和 manifest 是同一分享材料血缘，不是多个独立权利或营收证明。

两 ID 的 `status=review`、`freshness_status=pending_review`、`access_tier=internal`、`owner=PAISHU`、`last_verified_at=null`，旧/新 30 `source_ids` 顺序相同；`flags={third_party_insert:false, source_access_mismatch:false}`、`current_registered_pdf`、`review_other` 分类和非发布身份均不变。真实来源字节/登记 SHA、访问级别与正文内敏感字段必须重新验证。作者/讲者及图文再使用权、真实收入/案例、PAISHU 现时适用性仍是 hold；台账刷新只是路径血缘续接，不能刷新 `last_verified_at`、隐含权利确认、激活知识或外传内容。其他 761 条完整记录须逐字段相同，且当前 763 唯一 ID、类别汇总（93 active / 658 review / 12 deprecated）、80 internal 活动投影与 13 confidential local-only 保持。

## 最小代码方案与拒绝测试

后续待批准执行写面仅 **4 个精确路径**：上述刷新器、对应测试、全新 `G/FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json` 与 `.md`。本计划本身是本轮唯一写入；不能顺带修改旧 r03、知识、SOURCE、索引、catalog、marker、全库控制台或向量/Provider。

1. 将 `reconcile_records`、`refresh`、`build_markdown` 的数量门限定为 **1 或 2 个互异 allowed ID**；0、3 个及 CLI 重复 ID 直接拒绝，缺失目标/目标未真正变化仍由原 `id_set_changed/allowed_id_missing/target_change_set_mismatch` 关闭。保留 763-ID、来源注册、PDF 范围、状态/密级/风险标记/汇总及非目标漂移原门；双目标时额外严格核两个当前文档均为 PAISHU 的 `review/pending_review/internal`、`last_verified_at=null`，禁止 published target 和 confidential 进入该批。
2. `reconcile_records` 仍按旧 ledger 顺序更新记录，但返回的 `changed_ids` 必须按知识 ID 的 UTF-8 字节序排序以消除调用/源顺序偶然性；每个目标仅允许 `current_document_path/current_document_sha256/source_ref` 三字段变化，`source_ids` 不变，且 `source_ref` 精确等于已登记来源的 `relative_path`。其他字段、其他 761 记录、总表类别和 flags 不能借 2-ID 入口重分类。拒绝计数/错误原因显式输出，`fallback_count=0`，不用 LLM 补值。
3. `build_markdown` 为 **1 ID 保留原模板字节逻辑**，以固定 base→r02、r02→r03 两份历史 MD 的重建逐字相等为回归门；只有 2 ID 才使用新的 r04 段落/紧凑对照表，按排序顺序逐项展示旧/新 path、真 SHA、source_ref，写“仅两 ID、其余 761 不变”。标题、`supersedes`、JSON 文件名、规范 digest 与本机生成时间由参数确定，不从文件名最大值、运行环境或 LLM 猜测。`verify_version_transition` 继续强制 r03→r04、日期同为真实 20260925；生成时间在 dry-run 前固定为一个本机 Asia/Shanghai 带时区时间串，apply/verify-existing 原样复用。
4. 测试至少覆盖：2 ID 成功及 CLI 两个 `--allowed-knowledge-id` 参数次序互换仍得到相同 JSON/Markdown digest；0/3/重复 ID 拒绝；仅 1 个目标变化拒绝；非目标 path/source/status/密级漂移拒绝；任一目标 source_ids 换组、source_ref 指存在但未登记文件、来源 SHA 漂移、风险标记漂移拒绝；r02/r03 一目标 Markdown 逐字兼容；r04 错版号/错日期/输出占位拒绝；JSON digest tamper 与部分写入清理仍有效。不得为通过测试放宽 r03 的七项输入或 763-ID 门。

## 执行预检、备份、提交与回退

1. 主线程独立接受本计划 digest 后，重查本机业务日期仍为 2026-09-25、r04 两空位、脚本/测试/r03/七项输入/catalog/marker/两新 MD/SOURCE_INDEX/主 SOURCE 真字节与本表 SHA 一致，确认平台对代码/测试及两个新目标的精确写权限。若跨日、前态漂移、来源权利或密级不明引起写面变化，停手重做计划；不生成错误日期或覆盖旧快照。
2. 在仓库外 `/private/tmp` 用 `mktemp -d` 对两个既有写目标（脚本/测试）及 r03 JSON/MD 建精确可恢复备份，逐文件实算与冻结 SHA 一致；r03 即使备份也始终只读。先用 `apply_patch` 最小修改代码/测试，跑聚焦测试和独立 baseline/r02/r03 字节兼容测试，任何失败不创建 r04。
3. 固定 `generated_at` 后以 **相同参数**运行两 ID 的只读 dry-run 两次，要求 byte-stable digest 与 763/2/761、source_ref、summary/flags 结果一致；再 exclusive-create r04 JSON/MD。写入函数只允许清理本次成功打开的精确半成品，不碰预存文件。执行后 `--verify-existing` 精确比较 r04 两文件字节；重算 r03/Base/r02 真 SHA 不变，并跑全库 Markdown validator、在线只读 G10（单次命令取消 HTTP 代理），要求 80 活动对账、0 Finding/0 mutation。r04 JSON 的 canonical `ledger_digest`、文件 SHA 与 MD 所载 JSON SHA 必须一致；双 ID 表必须排序且与 JSON 两记录一致。r04 预期状态/风险汇总不变；输出具体 digest/哈希只能由执行时真实计算，不能在计划阶段编造。
4. 若代码/测试或任一输出门失败，从已校验外部备份**仅恢复脚本/测试**；r03 全字节保留，新生成但未被接受的 r04 文件移入同一外部可恢复目录（或在写入期间由半成品函数精确清理），不得删除/覆盖其他文件；复跑旧测试、Markdown/G10，报告回退。成功后保留可追溯收据由根线程更新全库控制台的 r04 指针；控制台不在此 4 文件写集。r03 仍是历史证据，后续执行必须以新 r04 及当时现时四索引重新冻结。

**停手条件**：r03 摘要/前态或任一七输入不符；当前 catalog 无法确定性重编译；两目标以外任何记录变化；来源登记、真 SHA、review/internal 权限、非发布状态或 flags 改变；0/3/重复目标被接受；1-ID 历史 MD 不能逐字重建；r04 日期/序号错、输出占位、平台写权限不足、dry-run/apply/verify-existing 不一致、Markdown/G10 失败。通过台账门不等于知识内容、权利、收益或现时适用性获核验。

## 计划阶段验收

本轮只生成此计划，不改脚本、测试或 r04。基线聚焦测试 `15/15 passed`；当前双 ID 接口按既有设计返回 `RefreshError single_target_required`。计划落盘后全库 Markdown-first 只读 `ok=true`、80 资产/853 来源/771 正式 MD/320 索引、0 errors，既有风险 74/8/1；在线 G10 只读 `ok=true`、0 Finding、80/80 活动投影对账、0 mutation。这证明计划写入未改知识和活动投影，不是 r04 的执行验收。

<!-- PAISHU_META created_at=2026-09-25T18:54:00+08:00 updated_at=2026-09-25T18:54:57+08:00 last_verified_at=2026-09-25T18:54:57+08:00 authority_scope=project-governance-plan source_hash=sha256:592fe97ce45166c592d0e0098a9ce980356a09505f1f6bdf6bc127f0539d2126 freshness_status=current supersedes=none superseded_by=none -->
