# 5 项待复核知识窄修订批次执行回执

- 执行日期：2026-09-28（Asia/Shanghai）
- 负责人：PAISHU
- 范围：5 个完整 knowledge_id、2 个知识资产；只新增各 1 份 UTF-8 Markdown v1.1，并切换四大索引中的受影响现行版本指向。
- 前态绑定：`REVIEW_REVISION_BATCH5_PRESTATE__20260928.json`，SHA-256 `6172e9368bf69296526870958255730552bb861a2e5278f8c2f53b1968ad3b64`，覆盖 32 个精确路径。
- 执行结果：批量事务 `ok=true`，5 项、2 资产、10 个索引/根标记路径变更；目录摘要由 `sha256:9ccf0e45bc69c686fbc174be643a5f4eaf0f95f396cebf964ca849832532c5bb` 变为 `sha256:329ced7d932bb19dcc6c1b0d5d36505ee343f0e6cd01ae02a4e56759ec8ebac4`。

## 窄修订对象

| knowledge_id | 修订边界 | 当前状态 |
|---|---|---|
| `KB-71-HEALTH-REPORT-7A2DB0A12023` | 区分策略标题年份与转录封面日期，不能把封面日擅定为原始正式发布日期 | `review / internal` |
| `KB-71-HEALTH-REPORT-BC627B5B2825` | 按登记转录件界定发布机构、日期及阿里渠道数据范围，不能泛化为全国市场 | `review / internal` |
| `KB-71-HEALTH-REPORT-CCF2642C9C0C` | 同上，限定 6 月线上渠道数据与来源身份 | `review / internal` |
| `KB-71-HEALTH-REPORT-EE4CFD7EBF7A` | 明示转录件为疫苗行业研究、OCR 有损，不当作整个医疗保健行业结论 | `review / internal` |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-RAG-CARDS-A3AE97A6D779` | 回到 PAISHU 登记原定义，移除未登记 BF 编号及超出原件的断言，衍生判断保留为待核 | `review / internal` |

4 份健康报告的新现行版是压缩后的可证实范围卡，不再把未校核的整篇 OCR 当作当前知识正文；完整转录仍在旧版和登记 SOURCE 中，没有删除。已登记 SOURCE 原字节、名称及 SHA-256 未变。4 份健康报告的历史 PDF 原件仍缺失，现存登记来源为转录 Markdown；这与当前网络可找到新版来源是不同事实，不能互相替代。此次未作整篇当前适用性、第三方权利或完整来源复核，`last_verified_at` 未刷新，未将任何项激活或送入 Provider。

## 验收与剩余边界

- `tests/test_apply_markdown_review_revision_batch.py`：4/4 通过。
- Markdown-first 全库验证：`ok=true`，80 个资产、853 份来源、788 个正式 Markdown 版本，0 错误。
- 知识 Skill 闭环验证：`ok=true`。
- 10 个本批旧版及 SOURCE 文件按前态指纹复算，均字节不变；5 个新版本权限为 `0600`。
- 在线服务健康：`status=ok`，目标集合 enabled 80；没有向量写入。
- G10 只读对账：0 Finding、0 mutation、80/80 发布记录同步，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。
- 全库当前仍为 763 个知识 ID：93 active、658 review、12 deprecated。该批只修正 5 份待复核知识的有界表述，不等于 658 份全部复核通过。
- 另有 1 项既存 `review_source_access_mismatches` 未触及；访问级别、正式激活和向量发布各自需要绑定当前前态的独立处置门。

<!-- PAISHU_META updated_at=2026-09-28 last_verified_at=2026-09-28 authority_scope=project-knowledge-governance source_hash=sha256:6172e9368bf69296526870958255730552bb861a2e5278f8c2f53b1968ad3b64 freshness_status=current supersedes=none superseded_by=none -->
