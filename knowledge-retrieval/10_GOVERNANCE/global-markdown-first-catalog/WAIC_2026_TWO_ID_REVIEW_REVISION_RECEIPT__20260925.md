# A1 执行收据｜WAIC 2026 两份待复核知识 v1.1

- 执行时间：2026-09-25 19:30–19:38（Asia/Shanghai）；知识库唯一负责人：PAISHU；执行范围仅已接受的本地 A1 计划 [WAIC_2026_TWO_ID_REVIEW_REVISION_PLAN__20260925.md](WAIC_2026_TWO_ID_REVIEW_REVISION_PLAN__20260925.md)，执行前真 SHA-256 `4fbb0bd8b4af4dd02a22b7e13af8254965a4466b9eb9e9bb53d5f11e753d4a75`。
- 结果：两稳定 ID 的 v1.1 已成为资产/全局索引选中的当前版本，均保持 `review/pending_review/internal`、`source_date:null`、`last_verified_at:null`；未激活，未向量写入，未改 SOURCE、其他 ID、数据库、集合、Provider、Portable、Live 或 Current。旧 v1.0 字节保留。**回退次数 0**，仓库外可恢复备份保留。
- 写前门：本机日期 2026-09-25 +08:00；计划/Batch29 报告和表中依赖 SHA 全部一致；PDF 真 SHA `7018b08c3db01ddfa39173844e4c43650b584caa6a971c40e26b03ddde906025`、`pdfinfo` 实测 230 页/A4/未加密；`source-note.md` 真 SHA `0037a0458ecd42bb601065718ad88abf0cd928a1582a79aec06cbba4b3dcc48c`，两 SOURCE_INDEX 与真字节相符。两新 MD/本收据先为 ABSENT，10/10 精确目标写权限门通过。PDF 文件页序 p219、p223–224 及 145/157/177/180/215/221–222/226/229–230 定向复读与 Batch29 的归因一致；未把此复读冒充 230/230 全文语义验收。
- 仓库外备份：`/private/tmp/paishu-waic-batch30.pfJKkb/`，**仅**保存 7 个既有写目标，各备份 SHA-256 与下表前态 7/7 相同。目录编译外部暂存：`/private/tmp/paishu-waic-catalog-batch30.dtQn9I/`，是派生验收副本，不是新知识来源；本收据不授权清理原件或备份。

## 精确差异与指纹

`A/` = `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/waic-2026-ai-industry-trends/`；`G/` = `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。SHA-256 均由当前真字节重算；新增路径此前不存在。

| 计划内目标 | 前态 SHA-256 | 后态 SHA-256 与作用 |
|---|---|---|
| `A/10_知识文档_KB/00-index-90dd1b44b31e__20260925.md` | ABSENT | `e23640bc3129af4a10296d1baab9c8b23bea534340f6acf8f9ce6fbc977c35d9`；五术语定位/类型、样本内总判断、非官方/权利边界。 |
| `A/10_知识文档_KB/02-industry-cards-3268091d5a83__20260925.md` | ABSENT | `9d32c30dcdb01dfe8b82a3889204aa3df3a62c95aeff60917268eb3e1bd2e279`；C01–C08 逐卡页序/归因/类型，C02 投资、C05 App、C06 医疗、C07 十年预测明确 hold。 |
| `A/20_治理索引_GOVERNANCE/KNOWLEDGE_INDEX.md` | `c29a67914c754fbfbaba900f37a620291dadc66d333f0cb917daf375626e3657` | `458ecf67227d56c61ed09f16d1ac6047b907a9c1e8e5b744657fd83828f053f4`；仅两 ID 的 current_version/file。 |
| `A/20_治理索引_GOVERNANCE/VERSION_INDEX.md` | `1e3da4e6a2b6cd0d249bfd012e6b79fe3767abfe7c4eb2cb7caf3248887949ee` | `978343057ec87cc512acebb9dec6c4deca7376c14b4de8b5ccb0e7b6e0c9d533`；两旧 v1.0 非当前、两新 v1.1 当前，显式替代链。 |
| `A/20_治理索引_GOVERNANCE/TAG_INDEX.md` | `2f2732b7ef88304650ada92f4345dd5d7d4776416640b7b566ff80401ae1ea71` | `1957363faca424b594df2ad72f321d8de6de6cf78429589662ef444d89b0e70c`；仅两路径在相关 tag 行切换，标签成员不变。 |
| `G/KNOWLEDGE_INDEX.md` | `a2200913641a2aa269976b2b0ef2f4652e3bbb4fdd7ba18bc7d9ec26bc775b82` | `93e561a0752c5c31046d10ac30c488a29151d55fc275243b779abbe530a5e250`；两当前路径切换。 |
| `G/VERSION_INDEX.md` | `5803924911c6e0a62ba0451f6ec1f6ba8b3a736c34b94df04bc9104555ff623e` | `30657756617d2a517f75f2ee519794251e733c259093b418a6a87b9e69cbc4f5`；两 ID 的版本链。 |
| `G/catalog.json` | `d7fbe3179775f11cfac8daf1507c9f276974f90ad00af2301e6cfa1984388d17` | `205485f9eaa9863c229f08655bcb7d8a805d28bc985de35e34c971aa95db83a2`；两 document_path、四版本项和目录 digest。 |
| `knowledge-retrieval/.paishu-knowledge-root.json` | `ac6947beb582f25be09a712093f33c6392e939ed386246cf83d9bcfaecb057ec` | `80614c4c591aee87810368f3f51842397dba663e1bda0b1f02f4464a3af36c42`；`exclude_globs` 精确新增两旧 v1.0 路径，新版未排除。 |
| `G/WAIC_2026_TWO_ID_REVIEW_REVISION_RECEIPT__20260925.md` | ABSENT | 本收据；自身最终 SHA 在文外实算，不自指。 |

两旧正式 MD 真 SHA 仍分别为 `03d45660dd5d539db1139f1215bca11d7dc5344f465bf162ac4ceef53bc6cbba` 与 `21e8bdb88fb97a792501084c929e3b475d59b7033b309c484841e208753fe97c`；登记 PDF 与 source-note 原 SHA 不变。资产 `SOURCE_INDEX.md` SHA `e9a21eba54d62b9efbffa70b00cc597c9ca7ba64dc68fb5b513aa7af7592ca31`，全局 SOURCE_INDEX SHA `4bbb5cf961f860ef60a453407227c299c85cfcc659a40d7ddd977c3421b75067`，均未写。全局 TAG/ASSET/REVIEW_QUEUE/README 与暂存逐字相同，未提交；其 SHA 分别为 `11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`、`a7a303159ae44aed3259a83f67c12e7ce6dd6fd59c2d2fa6fbea36ce6f391de9`、`e16cc58d81290f9c7499511ce7666819383e6e7987985979d26f7a81552ae656`、`2185676116fa431cb5caecc094488bc6f6bc49c8d404b6fe648de479ee4d8964`。

## 目录、台账与验收

- 固定构建器 `build_markdown_first_global_catalog.py` 先在仓库外暂存重编译，连续两次 `build_records` 相等，得到 80 资产、**763 个唯一当前 ID**、853 来源、773 个版本。8 个目录文件只 3 个计划目标与活动版不同，提交后 3/3 与外部候选逐字相同。catalog 的 763 当前记录仅本批两 ID 的 `document_path` 改变；其 `source_ref/source_ids/status/freshness/access_tier/分类/tags` 不变，其他 **761 ID 全字段**、sources/tags 和其余版本记录相同。
- `FULL_CORPUS_DISPOSITION_LEDGER__r04__20260925.json/.md` 原 SHA `565b9aea9a2b9de86b83db9dd2f055711c49422dad0f250be032a709a3c026c9` / `052fde56a43d8dc46b505065f08fa5d51a3ec0643f210a8e5a3240da967bbd4f`，本批未改；它的两 WAIC v1.0 current_path/SHA 已是**历史快照**，不能再用作当前执行前态。两新路径/SHA 见上表，source_ref 均仍为登记 PDF。其他 761 个当前知识记录不变，基线 `review_other=99`、763 唯一 ID 与 80 internal 活动投影未变。后续另做一次性两 ID r05 派生快照，并由根线程续接全库控制台，不在本事务偷改旧台账。
- 全库 `python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json`：`ok=true`，80 资产、853 来源、**773 正式 MD**、320 索引、0 errors，既有 review 风险计数 74/8/1 未扩大。在线 G10 只在该单次 CLI 用 `env -u HTTP_PROXY -u HTTPS_PROXY`：read_only `ok=true`、0 Finding、0 mutation、80 来源投影文档/缺失 0、enabled extras 0。未启用、禁用、删除或更新任一向量文档。
- 本地内容仍有权利与现时适用性 hold。两新版的来源页序/证据类型是内部可复核定位，不证明汇编已获转载许可、每位讲者已签发原稿、技术/临床/投资/未来趋势已独立验证；`last_verified_at` 因此仍为 null。正式激活或外部发布须另过对应门。

**状态**：本地 A1 同 ID 待复核修订完成，回退 0 次；`independent_primary_acceptance=accepted_local_a1`（2026-09-25 19:40 +08:00）。根线程独立对仓库外备份和现时 catalog 逐 ID 比较，确认仅两目标的 `document_path` 改、其他 761 条完整当前记录及 sources/tags 不变；根 marker 仅增两条旧版精确排除。根线程抽读两新版的五术语/八卡、C02/C05/C06/C07 hold，并复跑 Markdown-first 773 MD/0 错及在线 G10 0 Finding/80 清单无缺失。本接受不签署权利、现时适用性或发布资格。旧 r04 台账续接尚未完成，不能宣称全库快照已更新。

<!-- PAISHU_META created_at=2026-09-25T19:38:21+08:00 updated_at=2026-09-25T19:40:53+08:00 last_verified_at=2026-09-25T19:40:53+08:00 authority_scope=project-governance-execution-receipt source_hash=sha256:4fbb0bd8b4af4dd02a22b7e13af8254965a4466b9eb9e9bb53d5f11e753d4a75 freshness_status=current supersedes=none superseded_by=none -->
