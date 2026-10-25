# 五份健康政策知识的精确本地切换计划（未执行）

- 冻结时间：2026-09-26 10:53（Asia/Shanghai）；负责人：PAISHU。
- 类型：`A1_candidate_plan`；`mutation_authority=false`；`execution_ready=false`。
- 精确计划摘要：`sha256:2730183658dd467661a0825b4cd49860e946554805f1a81b5890af665534735c`。由 [只读预检脚本](../../../scripts/preflight_health_policy_five_candidates.py)对业务日、五对候选文件、五旧版、五旧 SOURCE、14 项计划前态、三个执行引擎真 SHA、22 个精确变更目标、排除项和预期计数规范序列化后计算。该摘要是**待授权计划标识**，不是授权本身。
- 原计划真 SHA `4a94c10239598e141b46d488b58e57366b6c4a0c5cf32844686808e582996a4f`；[指纹勘误](HEALTH_POLICY_FIVE_ID_PRESTATE_CORRECTION__20260926.md)真 SHA `13d5a6e538775bbda33e51f4e7b8b30d1c52f3846838ef590ad05c3e2ea6a88c`。原计划中全局 `SOURCE_INDEX.md` 少一个 `c8` 的抄录值不得用于执行。
- 候选来源引用与知识草稿的十份真 SHA 见[预发布包清单](health-policy-five-prepublication/README.md)，清单真 SHA `ece6fc286c5230b7665af4ee66a732cdfa12d1e5fbc325311069690aca642dc2`。所有候选编号尚未成为登记 SOURCE。

## 一、目标与前态

资产根固定为 `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/`。拟创建 5 个新 `00_知识源文件_SOURCE/SRC-20260926-001/URL_REFERENCE__<下列后缀>.md` 和 5 个对应 `10_知识文档_KB/<旧版同名基名>__20260926.md`；具体完整文件名及各对旧/新 SHA 在只读预检的 `candidate_pairs` 中。以下五个 `knowledge_id`、预留 `source_id` 与候选字节是封闭集合，不得增减：

| knowledge_id 后缀 | 预留新 source_id | 候选 SOURCE 引用 SHA-256 | 候选知识 MD SHA-256 |
| --- | --- | --- | --- |
| `074FD6402746` | `SRC-20260926-001-0001` | `f47cf7ed7e2ee6ac8fa8bf80fd364769df20eff92323914a89425fd6f74790a7` | `0ae0a269c1ea8611b11825716ffbc01a77b45cccc52fbf77cf1bee30bc885258` |
| `775C81CD57D6` | `SRC-20260926-001-0002` | `7710135f8e79dca6cccbdac840a25467e35b57242146b1c40e2b35f69f146562` | `3e155e85c8eb0965ccebf88bcdbdfa50965edb22b5ec04f98eae6c4545b8b956` |
| `DCB9B5017419` | `SRC-20260926-001-0003` | `43aedf4b56a4453211450960931ec7a12906338ff46c93c2e8ae57feb3ab7c18` | `0e66d5da8e4b8e95045cba0e44ae03204e8304df99769f82291f1703acbba206` |
| `F396C4ADFBDA` | `SRC-20260926-001-0004` | `f0b471b598ffada56cacbbfaf85cc031cb8dba3124e79a33dca5fbcb34d8ba8d` | `0211c92b998ad15551ee188f810f87bbde3648f4a20bd0b62c9e54c49589562c` |
| `F493DE88FB31` | `SRC-20260926-001-0005` | `8374e906fd30c7d4fd380c3415da7ac8c3341713867f01144d8afebbca6a3888` | `0aa0a61a0458c602c0c5e4c3f54d7ab93c8f78f567729ffd3aaaa74a2cf4bd9a` |

既存文件只允许修改以下 **10 个**：资产 `20_治理索引_GOVERNANCE/` 中四个索引；全局 `10_GOVERNANCE/global-markdown-first-catalog/` 中四个同名索引及 `catalog.json`；根标记 `.paishu-knowledge-root.json`。其中根标记只能追加五条旧 MD 的精确排除路径，不能泛化目录 glob。各文件执行前 SHA 由[原计划](HEALTH_POLICY_FIVE_ID_REVISION_READINESS__20260926.md)第三节与[勘误](HEALTH_POLICY_FIVE_ID_PRESTATE_CORRECTION__20260926.md)共同定义；14 项只读预态文件包括这些变更目标、原计划、勘误、r08、全局 `ASSET_INDEX.md`。

另拟创建后继 `FULL_CORPUS_DISPOSITION_LEDGER__r09__20260926.json` 与同名 `.md` **2 个**；r08 原件不覆盖。总计仅 **12 个创建目标 + 10 个修改目标 = 22 个精确目标**。五旧 MD、五旧 SOURCE、全局 `ASSET_INDEX.md`、r08 和所有其余知识文件均只读保护。新版本 `review/pending_review/internal`、`owner=PAISHU`、`last_verified_at=null` 不变；不得激活或送向量。

## 二、仍未闭合的执行门

1. PAISHU 按五份草稿逐篇核对“保留旧报告同题 ID”的适用范围、核心知识保真、官方页身份和短事实再利用权利；旧商业报告的全文转载/对外权利仍未由候选包证明。若任一篇应改为独立政策卡，撤出该 ID、重编整个目标集，不沿用本摘要。
2. 在工作区外建立仅覆盖本计划的可恢复备份并实际验证可读性和恢复清单；该动作需要当时的精确路径与平台权限。不得用已登记 SOURCE 覆盖、删除或原地改写来“回滚”。
3. PAISHU 对这个**完整 22 目标、上述摘要和即时前态**给出精确 A1 授权；旧“继续执行到底”不自动绑定后来生成的文件指纹。执行时再次读取机器当前日期、所有前态、候选 SHA 和空位；任何漂移均先停并重编。
4. 写入顺序、索引原子性和失败补偿按原计划第四节执行；不允许只更新 MD 而漏掉 SOURCE_INDEX、VERSION_INDEX、根 marker 或 r09。若中途失败，先记录残留真 SHA，再编有界前滚/补偿计划，不执行未经证实的递归删除。

## 三、验收和排除

目标验收：Markdown-first 0 error，资产/全局四索引、catalog、根标记和 r09 一致；763 个当前 ID、93 active / 658 review / 12 deprecated、80 个活动向量均不变；登记 SOURCE 预期 853→858、正式 MD 版本 782→787、索引文件 320 不变；五旧 SOURCE 真 SHA 原样保留，其余 758 个当前 ID 逐字段不变。G10 0 Finding、0 mutation，并对活动向量 80/80 只读对账。

排除数据库、向量写入、集合、Provider、Portable、Live、Current、任何访问级别变更、删除、禁用、外部发布或对原报告整篇效力作出推定。此计划通过结构预检**并不**使上述四个执行门自动闭合。

只读复现命令：`python3 -B scripts/preflight_health_policy_five_candidates.py --project-root .`；输出中的 `transaction_plan_digest_sha256` 应与本页一致，并继续显示 `execution_ready=false`，直至另有受控执行收据。

<!-- PAISHU_META created_at=2026-09-26T10:53:07+08:00 updated_at=2026-09-26T10:53:07+08:00 last_verified_at=2026-09-26T10:53:07+08:00 authority_scope=project-governance-exact-plan source_hash=sha256:13d5a6e538775bbda33e51f4e7b8b30d1c52f3846838ef590ad05c3e2ea6a88c freshness_status=current supersedes=none superseded_by=none -->
