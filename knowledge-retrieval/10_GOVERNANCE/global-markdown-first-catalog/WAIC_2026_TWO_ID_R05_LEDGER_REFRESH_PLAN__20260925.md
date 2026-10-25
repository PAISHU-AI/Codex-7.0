# A1 计划｜WAIC 两 ID 的全库处置台账 r04 → r05 确定性续接

- 冻结时间：2026-09-25 19:45（Asia/Shanghai）；知识库唯一负责人：PAISHU；本文件 `PLAN/mutation_authority=false`。本批**仅新增本计划**，不改脚本/测试，也不生成 r05。
- 精确目标：`KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-00-INDEX-90DD1B44B31E`（00）与 `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-02-INDUSTRY-CARDS-3268091D5A83`（02）。Batch30 的本地 A1 已由根线程独立接受，执行收据当前 SHA-256 `4f1dd9a717959029470c628db893df31401af8fda9da024c3676ea033a2e69b0`。两目标正式当前版本已切至 2026-09-25 v1.1，但 r04 仍记录 2026-09-17 v1.0 路径/SHA；不能把这个历史快照误作当前前态。
- `G=knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。本计划和拟议 `G/FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json/.md` 冻结时均为 **ABSENT**。r05 必须从精确 r04 JSON/MD **一次性**派生，不生成两个伪顺序单 ID 快照，不覆盖、改名或删除 base/r02/r03/r04。

## 冻结前态与输入闭合

下表均为现时实算 SHA-256；执行前须逐项重算，任何漂移使本计划失效。旧 r04 JSON 真 SHA `565b9aea9a2b9de86b83db9dd2f055711c49422dad0f250be032a709a3c026c9`，MD 真 SHA `052fde56a43d8dc46b505065f08fa5d51a3ec0643f210a8e5a3240da967bbd4f`；JSON 规范 `ledger_digest=sha256:c7f0ff717a53c36f00979e8a09eab19a0828c77c1f5ddbc622c86194308e3a98` 已按 canonical JSON 真字节重算通过，MD 包含同一旧 digest。

| 精确路径或输入 | SHA-256 | 角色 |
|---|---|---|
| `scripts/refresh_full_corpus_disposition_ledger.py` | `c34df18b5ba0cdcb90298e640d7337195561815a3d046554554133157d0865d4` | 后续唯一代码写目标。当前 `BATCH28_TWO_TARGETS` 是唯一双 ID 集合，WAIC 尚会被 `two_target_scope` 拒绝。 |
| `tests/test_refresh_full_corpus_disposition_ledger.py` | `b5036ecc4f7254a3e6b09f5c66d810744554e38e9bcaf9b706845a9a01e46a1f` | 后续唯一测试写目标；现有 26/26 通过。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json/.md` | `565b9aea9a2b9de86b83db9dd2f055711c49422dad0f250be032a709a3c026c9` / `052fde56a43d8dc46b505065f08fa5d51a3ec0643f210a8e5a3240da967bbd4f` | 只读直接前版，规范 digest 如上。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r02__20260925.json/.md` | `6900eabf13733f3276a801935b4b31bab363f94514a26afddf7d244218408963` / `9dbf78ac6613239dade20a33047fe514fedd08639148be16e9eec6c4c06ab78e` | 只读历史兼容基线。 |
| `G/FULL_CORPUS_DISPOSITION_LEDGER__r03__20260925.json/.md` | `bf57ed0064aa56be2557211bc9d0680d2271b4475b24aa528613a24bcd2f3f6d` / `0dee272898f0c2baf8401b421421e8c53cf9224920c38e2fbff259ebddec5d89` | 只读历史兼容基线。 |
| `G/KNOWLEDGE_INDEX.md` | `93e561a0752c5c31046d10ac30c488a29151d55fc275243b779abbe530a5e250` | r04 以后允许变化的目录输入 1。 |
| `G/VERSION_INDEX.md` | `30657756617d2a517f75f2ee519794251e733c259093b418a6a87b9e69cbc4f5` | 允许变化的目录输入 2。 |
| `G/catalog.json` | `205485f9eaa9863c229f08655bcb7d8a805d28bc985de35e34c971aa95db83a2` | 允许变化的目录输入 3；规范 `catalog_digest=sha256:0c85a9e629efbe2da21a3192ce9fe68ee2ec2e578b3e4a1838e6101f974bb094`。 |
| `G/SOURCE_INDEX.md` / `G/TAG_INDEX.md` | `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067` / `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f` | r04 七输入中两项未变；只读。 |
| `G/phase7-health-source-reconciliation/INVENTORY_V2.json` / `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` | `d90b294434f1653b0a4dad474b29125cf1c0a1d5ae00124581b21c705a030917` / `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` | r04 七输入中另两项未变；活动发布清单 80 份，只读。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `80614c4c591aee87810368f3f51842397dba663e1bda0b1f02f4464a3af36c42` | 已精确排旧 v1.0 的当前根标记，只读。 |
| `A/10_知识文档_KB/00-index-90dd1b44b31e__20260925.md` | `e23640bc3129af4a10296d1baab9c8b23bea534340f6acf8f9ce6fbc977c35d9` | 当前 00 review v1.1，只读。 |
| `A/10_知识文档_KB/02-industry-cards-3268091d5a83__20260925.md` | `9d32c30dcdb01dfe8b82a3889204aa3df3a62c95aeff60917268eb3e1bd2e279` | 当前 02 review v1.1，只读。 |
| `A/20_治理索引_GOVERNANCE/SOURCE_INDEX.md` | `e9a21eba54d62b9efbffa70b00cc597c9ca7ba64dc68fb5b513aa7af7592ca31` | 两个登记 SOURCE 及反向链接只读。 |
| `A/00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf` / `source-note.md` | `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025` / `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c` | 原 SOURCE 真字节，只读；PDF 是第三方汇编，权利未因此闭合。 |

`A=knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/`。r04 的七项 `source_inputs_sha256` 与当前真值比较，**恰好** `G/KNOWLEDGE_INDEX.md`、`G/VERSION_INDEX.md`、`G/catalog.json` 三项变化，另四项一致；当前 `verify_current_catalog` 确定性重编译得到 763 个唯一当前 ID/853 来源。当前刷新器按老 r04 真 digest 验签正常，但以这组 WAIC 双 ID 进入会因仅允许 Batch28 而拒绝，这是受控代码边界，不是来源缺失。

## 两记录唯一允许变化

r04 记录中的 `disposition=review_other`、`status=review`、`freshness_status=pending_review`、`access_tier=internal`、`flags={third_party_insert:false, source_access_mismatch:false}`、`published_external_id=null`、`current_registered_pdf=true`、`phase7_historical_disposition=null`。当前 catalog 两记录均 `owner=PAISHU`、`last_verified_at="null"`、`source_date="null"`；主 `source_ref` 是已登记 PDF，原次序 `source_ids=[SRC-20260917-001-01, SRC-20260917-001-02]`。这不是对原 PDF 再处理权、演讲者原稿或现时适用性的签字。

| ID | r04 旧 current_document_path；SHA-256 | 当前唯一目标 path；真 SHA-256 | 主要 `source_ref` |
|---|---|---|---|
| 00 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/10_知识文档_KB/00-index-90dd1b44b31e__20260917.md`；`sha256:03d45660dd5d539db1139f1215bca11d7dc5344f465bf162ac4ceef53bc6cbba` | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/10_知识文档_KB/00-index-90dd1b44b31e__20260925.md`；`sha256:e23640bc3129af4a10296d1baab9c8b23bea534340f6acf8f9ce6fbc977c35d9` | 新旧皆 `00_知识源文件_SOURCE/SRC-20260917-001/2026世界人工智能大会暨人工智能全球治理高级别会议全量演讲稿汇总.pdf`。 |
| 02 | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/10_知识文档_KB/02-industry-cards-3268091d5a83__20260917.md`；`sha256:21e8bdb88fb97a792501084c929e3b475d59b7033b309c484841e208753fe97c` | `70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/10_知识文档_KB/02-industry-cards-3268091d5a83__20260925.md`；`sha256:9d32c30dcdb01dfe8b82a3889204aa3df3a62c95aeff60917268eb3e1bd2e279` | 新旧皆同一登记 PDF 相对路径。 |

因此 r05 仅允许这两条的 `current_document_path/current_document_sha256` 变化；**不允许**本 WAIC 分支的 `source_ref` 变化，虽旧 Batch28 分支允许其 RAG 卡主源切换。两条 `source_ids` 顺序、状态/密级、风险 flags、`review_other` 分类和非发布身份保持；其他 **761** 条当前记录须逐字段相同。汇总保持 763 ID、93 active/658 review/12 deprecated、80 internal published、13 confidential local-only、`review_other=99`、已知风险标记 74/1；第三方汇编的权利/适用性缺口不得因 r05 消失。

## 最小代码/测试方案与拒绝门

后续执行写面**仅四个路径**：`scripts/refresh_full_corpus_disposition_ledger.py`、`tests/test_refresh_full_corpus_disposition_ledger.py`、全新 `G/FULL_CORPUS_DISPOSITION_LEDGER__r05__20260925.json` 与 `.md`。这不是修改 SOURCE、KB、四索引、catalog、marker、旧快照、全库控制台、数据库/向量或 Provider 的授权。

1. 保留现有 1-ID 路径和 `BATCH28_TWO_TARGETS` 语义；将双 ID 门扩成**仅两套互斥冻结集合**（Batch28 已授权集合、上文 WAIC 集合），0/3/重复或其它双 ID 仍拒绝。不要实现“任意两个 review ID”通道，也不改变 763-ID、七输入、SOURCE 登记、status/tier/flags、非目标漂移原有门。将当前 `verify_batch28_exact_lineage` 的调用分流为基于精确 allowed set 的两个冻结校验：原 Batch28 保留旧 r03 digest 与已录两份当前 path/SHA/source_ref；WAIC **只在旧 r04 digest `sha256:c7f0ff717a53c36f00979e8a09eab19a0828c77c1f5ddbc622c86194308e3a98` 精确命中**时接受，逐 ID 比当前 catalog 的上述 path、MD 真 SHA、原登记 PDF `source_ref`，并核 r04 记录确为旧 path/SHA/ref。任何其它旧快照或新字节，即便文本相似也拒绝。
2. `reconcile_records` 对 WAIC 双 ID 继续要求两者 `review/pending_review/internal/PAISHU/null`、非发布、来源 ID 原顺序相同、`source_ref` 属于其已登记 SOURCE 相对路径、真 `current_registered_pdf` 与 flags 不变；再由 WAIC 冻结校验要求 **source_ref 新旧相同**。允许字段的全局上限仍是 `current_document_path/current_document_sha256/source_ref`，但 WAIC 分支实际上只准前两项。非目标 761 条逐字段完全相同，changed set 必须精确等于 WAIC 两 ID；拒绝计数/错误原因明确，`fallback_count=0`、无 LLM。
3. 双 ID Markdown 模板只把 `BATCH28_TWO_TARGETS` 的固定集合判断替换为上述受控双集合门，仍按 ID UTF-8 字节序排序；对于同一入参，既有 r04（r03→r04）应逐字重建。1-ID 的 base→r02 与 r02→r03 Markdown 亦逐字重建；不为新批次重排历史段落、修改历史摘要或变更 canonical JSON 规则。r05 标题、旧/新文件名、规范 digest、旧/新 path/SHA/source_ref 从确定性参数生成，显示“仅两 ID、其余 761 不变”；哪怕 WAIC source_ref 未变也不得虚构它变化。`verify_version_transition` 必须 r04→r05 且旧新日均为执行当日本机 Asia/Shanghai 的 20260925，跨日直接停并重新冻结。
4. 新测试：WAIC 集合 dry-run/reconcile 成功且两个输入参数顺序互换产出相同 JSON/MD hash；错旧 digest、任一目标 path/SHA/ref 或 SOURCE 真字节漂移、换 source_ids、已登记但未经授权的主源切换、风险 flags 变化、status/密级/last_verified/date 漂移均拒绝；0/3/重复/混搭 Batch28+WAIC/其它双 ID 拒绝；只有一目标变化、非目标任意一字段变化、输出占位、跳号/错日期、canonical digest tamper、半成品失败清理仍拒绝。历史 r02/r03/r04 三份 MD 用现存 JSON 对重建并逐字比较，新增 r05 双行排序与其 JSON 两记录一致。不能以扩大允许集合或弱化校验硬凑通过。

## 执行顺序、备份、验证、回退

1. 根线程独立接受本计划**当前 SHA**后，重新核所有冻结路径、r04 canonical digest、当前日期、两个 r05 空位、四个目标的平台写权限、两 SOURCE 真哈希及本地 SOURCE_INDEX、七输入恰三漂移、当前 catalog 8 文件确定性重编译一致、763 ID/853 来源与两条 exact lineage；任一漂移停手，不从文件名或时间最大值猜下一版。
2. 在仓库外 `/private/tmp` 用 `mktemp -d` 精确备份脚本/测试两个既有写目标及只读 r04 JSON/MD 四文件，逐份与本计划 SHA 相同；r04 永不写。用 `apply_patch` 最小改脚本/测试，先跑聚焦测试与 r02/r03/r04 字节兼容门，再考虑新快照。根 marker、SOURCE、正式 MD、索引与 catalog 均只读。
3. 执行前固定一个真实的带 `+08:00` `generated_at`；用相同参数两次 dry-run，要求 `changed_ids` 精确排序双 ID、763/2/761、`rejected_records=0`、`fallback_count=0`、规范 digest/JSON/MD SHA 完全一致，再用 `xb` 独占创建 **一对** r05。写后以相同时间/参数 `--verify-existing` 作逐字对账；核 r05 canonical digest、MD 中 JSON 文件 SHA、七输入现值与新台账一致，并重算 base/r02/r03/r04 原字节不变。任何半成品只可精确清理本调用成功打开的路径，预存文件不得碰。
4. 跑全库 Markdown-first validator（基线 80 资产/853 SOURCE/773 正式 MD/320 索引/0 error，风险 74/8/1 不扩大）和在线只读 G10（单次命令取消终端 `HTTP_PROXY/HTTPS_PROXY`，0 Finding/0 mutation，80 活动发布清单无缺失）；r05 刷新不更改任何向量文档。比较 r04→r05 的 763 记录，只有两目标 path/SHA，来源、类别、状态/密级、flags、summary、其他 761 全部不变。
5. 任一门失败，使用已核备份只恢复脚本/测试两个既有写目标；只将本批生成且未被接受的 r05 文件移入同一仓库外可恢复目录（或由半成品函数精确清理），不删改其它作者或历史快照。复跑旧测试、Markdown/G10 并报告失败点/回退状态。成功后根线程独立验收并更新全库控制台当前台账指针；控制台不是四路径写集。

**停手条件**：r04 digest/任一输入或 SOURCE 不符；新文档权利/密级变化；两个 WAIC 新版任一字节漂移；`review_other`/风险/80 清单变化；任意第三 ID/混搭双 ID 被接受；历史 MD 无法逐字重建；输出路径占用、日期跨日、写权限不足、dry-run/apply/verify-existing 不一致、Markdown/G10 失败。台账续接只是派生导航，不激活两份 review，不刷新 `last_verified_at`，不替 PAISHU 签署第三方汇编版权、现时产业结论或医学/投资主张。

## 计划阶段只读验收

本批仅新增本计划；现有聚焦测试 `26/26 OK`，r04 canonical digest 验签、七输入恰三漂移、当前目录确定性重编译 763 ID/853 来源均为只读通过。落盘后全库 Markdown-first 返回 `ok=true`、80 资产/853 SOURCE/773 正式 MD/320 索引/0 errors，既有风险 74/8/1；在线 G10 单次取消终端 HTTP 代理只读返回 `ok=true`、0 Finding、0 mutation、80 来源投影文档/缺失 0、enabled extras 0。这不代表代码已改、r05 已生成或已获权利/适用性验收。

<!-- PAISHU_META created_at=2026-09-25T19:45:05+08:00 updated_at=2026-09-25T19:47:56+08:00 last_verified_at=2026-09-25T19:47:56+08:00 authority_scope=project-governance-plan source_hash=sha256:c7f0ff717a53c36f00979e8a09eab19a0828c77c1f5ddbc622c86194308e3a98 freshness_status=current supersedes=none superseded_by=none -->
