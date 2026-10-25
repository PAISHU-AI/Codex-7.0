# 2 项待复核知识题名与机构自述窄修订回执

- 执行日期：2026-09-28（Asia/Shanghai）；负责人：PAISHU。
- 接续 `REVIEW_REVISION_BATCH5_RECEIPT__20260928.md`，本次另处理完整 ID `KB-71-HEALTH-REPORT-36FE4369C504`、`KB-71-HEALTH-REPORT-43C4C2B01D13`，两者不在前批冻结范围内，不算前批返工。
- 前态清单：`REVIEW_REVISION_BATCH2_PRESTATE__20260928.json`，SHA-256 `3abdf0a51248e91557b6cecd96283f9d1fe8341aeb808e34bc20882214105e5d`，精确覆盖 19 个路径。
- 批量事务：`ok=true`；2 项、1 个资产、7 个索引/根标记路径变更。目录摘要从 `sha256:329ced7d932bb19dcc6c1b0d5d36505ee343f0e6cd01ae02a4e56759ec8ebac4` 变为 `sha256:b6936fa90a99c708fcc4432ea9845bbd6dc36bd55d756e1feff797bbabfb17f5`。

## 证据与界限

1. `36FE4369C504` 的登记 SOURCE `SRC-20260917-001-0408` 第 1–2 页转写出现《双轨拉锯：开启中国医疗健康产业的未来》和“2019 年 4 月”。现行文件名中的“清华”“123页”只作历史定位，不升级为已核发行机构或正式页数。
2. `43C4C2B01D13` 的登记 SOURCE `SRC-20260917-001-0526` 第 12 页转写“重要声明”自述由东北证券股份有限公司制作且仅向客户发布；这不是原 PDF 同版确认，更不验证题名所指企业事件。
3. 两份新现行版为有界范围卡；完整转写仍在旧版和登记 SOURCE 中。旧版及 SOURCE 的 4 个目标文件按前态 SHA-256 复算均未变化，两个新版本权限均为 `0600`。
4. 两项仍为 `review/internal`，`last_verified_at=null`。历史 PDF 缺失、页数差异、第三方插页与版权/再用权、现时适用性尚待解决；未激活、外发或向量发布。

## 复验

- Markdown-first：`ok=true`，80 个资产、853 份来源、790 个正式 Markdown 版本，0 错误。
- 知识 Skill 闭环：`ok=true`。
- 本地向量健康：目标集合 enabled 80，未改数据库或 Provider。
- G10 只读：0 Finding、0 mutation、80/80 发布记录同步，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。
- 全库现行仍为 763 个 knowledge_id：93 active、658 review、12 deprecated。另有既存 1 项 `review_source_access_mismatches`，未在本批更改其访问级别。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-knowledge-governance source_hash=sha256:3abdf0a51248e91557b6cecd96283f9d1fe8341aeb808e34bc20882214105e5d freshness_status=current supersedes=none superseded_by=none -->
