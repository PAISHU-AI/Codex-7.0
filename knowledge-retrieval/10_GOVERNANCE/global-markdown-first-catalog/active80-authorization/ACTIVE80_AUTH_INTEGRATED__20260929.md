# 80 份现行 internal 向量知识：历史授权—本地写入证据链集成审计

- 审计日期：2026-09-29（Asia/Shanghai）；知识库负责人：PAISHU；执行 Owner：CCO；`mutation_authority=false`。
- 本报告追溯**PAISHU 对系统操作的历史授权、计划、内部修订/事件、现时启用**。它不重新批准旧动作，不是 SiliconFlow 独立接收回执，也不是底层作品的版权或第三方处理许可。
- 冻结全库 r22 真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；当前 80 发布清单真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；历史初始 43 清单真实 SHA-256 `f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4`。

## 精确覆盖与证据入口

| 证据 | 覆盖 | 真实文件 SHA-256 | 可证明的范围 |
| --- | ---: | --- | --- |
| [初始 43 逐 ID 表](ACTIVE80_AUTH_INITIAL43__20260929.md) | 43/43 | `bb5335e69e726425f0f23d8c7da661bb7b8b6dffdabaa99599e12a15e715beda` | 11 份本地激活回执、阶段发布汇总、43 项最终投影 SHA；初始 43 ID 集合 SHA `16c0f13a7201215708e109477b469f6bab9e69daf7b7da0d69b613611d4bc253`。 |
| [后续 37 逐 ID 表](ACTIVE80_AUTH_LATER37__20260929.md) | 37/37 | `4a3476ef69d52027e29ceaad5396613a8f6ec933064b0c1618f3b0f07eb5419e` | 阶段 2–6 的 9+8+9+9+2 个互斥目标、计划 SHA、阶段回执及 3 份 revision 2；后续 37 ID 集合 SHA `81864889e74a60204bf4ab6c41b5df7ef7cc878206c52088b29a5fbb023e9e35`。 |
| [本机 PostgreSQL 只读历史](../../../../docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md) | 80/80 | `62339e74c0fb9c07b94fafbb345a8e77de96af3849aac36efcc93058b861fb61` | 精确 80 external_id 的当前元数据、125 条 revision SHA/时间与同 document+revision 的 125 条 `document.ingested`/`document.revised` 内部审计事件，1:1、0 缺。只读事务后 `ROLLBACK`；未取正文、embedding 或凭据。 |

主审独立解析两份逐 ID 表：**43+37=80** 个完整 ID，0 重复、0 漏项、0 额外；全集升序逐行 LF、末尾 LF 的 SHA-256 为 `ba57da1906b5800a897fcb784e2912f3c7735b3334d51db0c3e764787e20f231`，与当前 manifest 及 r22 的 `active_internal_published` 完全相等。主审还独立逐行核：初始 43 的证据字典 24 文件真 SHA 全匹配，11 份本地激活回执合并 43/43 无重漏；后续 37 的证据字典 21 文件真 SHA 全匹配、计划首次 SHA 和当前 SHA 均与逐 ID 表相符。DB 历史对两分区分别为 **85** 与 **40** 条 revision/event：43 项中 22 项一版、21 项三版；37 项中 34 项一版、3 项两版。DB 当前 80/80 `active/internal/enabled`、当前 content_hash 与现行 manifest SHA 相同。

## 授权与发布证据判读

| 证据层 | 已核实 | 仍不可推断 |
| --- | --- | --- |
| PAISHU 历史操作批准 | 对话中可见初始发布/重建及阶段 2–6 精确授权原话；2026-09-21 04:56 的本地 A1 范围授权文件可定位，但发生在初始 36 项之后。阶段 2、4、5、6 的用户批准 digest 与现存目标计划 digest 对齐。 | 没有独立签署文件为初始 43 逐 ID 绑定当时 SHA；后发 A1 不能追认更早的 36 项。批准系统操作不等于第三方版权许可。 |
| 冻结计划 | 后续 37 的阶段目标完整 ID 集合与当前差集精确相等；其中 3 项阶段 2 从首次计划 SHA → 修正后 SHA → DB `r2` → 当前 manifest 可连通。 | 初始 43 未定位逐 ID 冻结向量计划 digest。阶段 3 候选计划 digest `0c14d65647cea3f74e0836ac1f87ade6350b4453fe63213685937c3b47fa386c`，而用户批准/执行回执为 `ee3ef099df70dd55bbe20352e866e5f74701ef1ef0017f95e33394d595cc89f4`；虽然 8 ID 与 SHA 一致，现存候选不能冒充同 digest 的完整获批计划。 |
| 本地服务历史写入 | DB 只读核出 80 条 `document.ingested`、45 条 `document.revised`；125/125 revision SHA/时间与内部事件逐行对应。早期初始 21 项有三版记录；后续阶段 2 的 3 项治理文字修正有两版记录。 | 内部数据库事件不能证明 SiliconFlow 独立收到每次完整正文、生成 embedding 的外部交易或同意底层第三方作品处理；早期 `r1/r2` SHA 也不能无旧 MD 文件证据就称为原件字节。 |
| 现时状态 | 当前 80/80 DB `active/internal/enabled`、content_hash=正式 manifest；本轮在线只读 G10 为 0 Finding/0 mutation、`publish_records=80`。 | 现时健康不是历史批准或外部 Provider 接收证明。 |

早期 43 份清单 `provider_called=false/vector_changed=false`，阶段 2 首轮和修正后的发布清单也只是准备/治理文件；**它们不是写入回执**。后续阶段 3–6 的 `VECTOR_PUBLISH_RECEIPT.json` 是阶段计数、备份和对账收据：Root 的 DBH 才补足本地逐 ID 修订/事件；二者仍不能越层变成外部 Provider 回执。初始 43、后续 37 两份分区报告中的 `partial` 现只指独立批准绑定、阶段 3 digest 或外部 Provider/作品权利等相应缺口，**不再表示本地逐 ID 事件缺失**。

## 服务能力门与剩余最小问题

本机实际部署的 `paishu-kb` CLI 只有 health/search/context/ingest/stale；服务 API 的 GET 路由没有逐 external_id revision/audit 导出。部署包 `cli.py`、`main.py`、`db.py` 与项目源码三文件真实 SHA 分别一致为 `b01217218d5c81839da208ab31c6ce80d6b75f91a6b87a4745e7f80a6ecf9325`、`4706859840607e282da71a9622ecb9cf77bc4fb3909a0c4d5c48009608e65840`、`67c4c0eabf4b9f6e4d9833abbc7653a245a0a6a26f1cc8da14b7d0cc99e8d412`。因此 CLI/API 层本来未暴露这项导出，但 Root 用单次 PostgreSQL **只读事务**取得了有界的内部历史；不能再报告“本地历史收据不可得”。也不应为追求不存在的外部回执而重复扫描或重发向量。

剩余只需按目的区分处理：

1. 若需要证明 SiliconFlow 对每次 embedding 请求的独立接收，寻找合法保留且不含正文/密钥的 Provider 交易回执；若未保存，明确 `external_provider_receipt_not_available`，不要从 DBH 推断或补造。
2. 若需要完全复原初始 43 的授权前态，寻找当时逐 ID 冻结计划/批准绑定；若没有，维持 `partial`。阶段 3 查找 `ee3e…` 同 digest 完整获批计划，找不到就保留具体缺口，不改写旧候选或回执。
3. 作品级权属、Provider 处理、改编、对外再用许可须另按 [80 项权利审计](../active80-rights/ACTIVE80_RIGHTS_INTEGRATED__20260929.md) 的逐作品缺口处理；PAISHU 的系统操作批准不构成第三方许可。未知不是侵权结论，也不自动授权停用或删除现有向量。

## 验收与未触碰范围

- 本批写后 Markdown-first：80 资产、853 登记 SOURCE、1148 正式 Markdown 版本、320 索引、`errors=[]`；知识 Skill 闭环 `ok=true`，知识架构 Skill 测试 20/20。既有 58 项第三方插页 review 信号与 1 项来源密级差异未消失。
- 在线 G10 只读 `ok=true`、Finding 0、Repair Plan 0、mutation 0、publish_records 80；证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。本批无外部 Provider 调用或任何向量重写。
- 仅新增并修订本目录内三份治理证据；Root 独立生成 DBH。未改正式 KB、SOURCE、四索引、README、status、access tier、`last_verified_at`、数据库内容、向量、集合、Provider、Portable、Live 或 Current。Root 的 27 份 README 导航文字修正属于互斥写面，非本报告的授权链动作。

<!-- PAISHU_META created_at=2026-09-29T15:12:48+08:00 updated_at=2026-09-29T15:12:48+08:00 last_verified_at=2026-09-29T15:12:48+08:00 authority_scope=project-governance-evidence source_hash=sha256:178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90 freshness_status=current supersedes=none superseded_by=none -->
