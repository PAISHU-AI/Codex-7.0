# HEALTH48：来源书目复用后的现时性与安全门集成审查

- 核验日：2026-09-29（Asia/Shanghai）；知识库唯一负责人：PAISHU；`mutation_authority=false`。本件只记录安全分流及有限历史命题，不是正式知识修订、权利许可或发布回执。
- 唯一前态：r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；r07 `REVIEW658_SINGLE_PASS_TASK_QUEUE__r07__20260929.json` 真 SHA-256 `a2e79d11b2d190ee2cf967c71a94adb94dfbbc77b3056b3f2eda5b4be9cd736a`。未改控制页或这两个冻结输入。
- 精确选择：r22 `review_health_pdf_missing` 与 r07 `local_next_action=reuse_prior_bibliography_then_review_claim_rights_currentness` 交集 **48 个完整 ID**。风险并集排除 **21**：第三方插页 16、`u7_l12_local_recheck` 8、已知 local-only 风险 5；其中 u7 与插页重叠 3，5 个已知 local-only 风险均在 u7 内。安全可审 **27**，按完整 ID 升序 0-based 偶数 14、奇数 13 互斥分区。不能将 21 个风险项也算作来源正文已核。
- 互斥证据：[安全偶数 14 项](HEALTH48_SAFE_PART0__20260929.md) SHA-256 `2ae1b688a0360a66a8b266cc8dfc2ec08932b9509c0c5933403dfa35106ab25f`；[安全奇数 13 项](HEALTH48_SAFE_PART1__20260929.md) SHA-256 `4622faebadb0d3db92669ba165b01b9b2f7464e66d078eac322fbfcb9bc2a211`；[风险排除 21 项](HEALTH48_SAFETY_EXCLUSIONS__20260929.md) SHA-256 `16d6a952f5fab96edb6b1d5c236e98bc0c0f7108bada3cb4044b76e87edd5d51`。逐 ID 现行 MD/登记转写 SOURCE 的真 SHA、SOURCE ID/行位、第一方实际访问 URL 或 `access_failed/none`、资料期、有限判定与待核项在相应子证据；不重复版权长文或联系人。

## 当前可接受的结论

| 范围 | ID | 狭义命题 `qualified` | 原命题证据不足/非事实判断 | 正式知识状态 |
| --- | ---: | ---: | --- | --- |
| 安全偶数 | 14 | 4 | 8 `insufficient`；2 `not_factual/not_applicable` | 14/14 `review/hold` |
| 安全奇数 | 13 | 2 | 11 项原报告命题继续 `hold` | 13/13 `review/hold` |
| 风险排除 | 21 | 0 | 原正文未读、未公开搜索；只做本机指纹/风险元数据核对 | 21/21 `review/hold` |
| 合计 | **48** | **6** | 仅可作为 review 新版的有限证据候选 | **48/48 不可激活、不可入向量** |

我独立从 r22/r07 重建 48 ID 母集，复核 14+13+21 三集合无交叉、无遗漏，且从本机真实字节重算 48 份现行 MD 与 48 份登记转写 SOURCE，共 **96 条文件关联**，均与 r07 相符。对于 27 个安全项，子报告逐一核查历史原 PDF 记录路径 **27/27 不存在**；转写中的历史 `source_sha256` 不是本轮可实算 PDF 指纹。21 风险项未读正文，不能将“旧原 PDF 缺失 27/27”偷换为对全部 48 的新文件系统验收。三个证据报告的邮箱/手机号形态值检查均为 0；这不等于整文隐私放行。

我独立打开[华润三九 2017 年董事会决议公告](https://static.cninfo.com.cn/finalpage/2017-09-13/1203967720.PDF)，确认为物理 1 页，能支持 2017-09-12 审议收购 65% 股权这一狭义历史事件；也独立打开 [IBM 官方同题医疗数字化报告](https://www.ibm.com/downloads/cas/KJAWDJDE)，网页可读物理 20 页，支持该官方文档存在与题名。两者都不是已缺失的历史券商/IBM 原 PDF 的字节同版证明。其他较新政策、公司年报和监管公告只用于各自明确资料期的有限背景；`opened` 不等于批准外部复用，`access_failed` 不等于反证。

整篇报告的数值图表/OCR、旧版身份和物理页数、商业转发或外部模型处理权利、个人信息、投资/医疗/养老金现时适用性、PAISHU 对当前知识版本的接受，均未闭合。不更新 `last_verified_at`，不以 2026 年政策或较新公司公告倒推旧研报预测正确，也不按报告标题给投资建议。下一步若要产生新 review 版本，仅可对这 6 条可定位的狭义历史命题作精确源/知识 ID/现时 SHA 绑定的候选；其余保留 hold，不再重复无结果的同题检索。21 个风险项先走本机有权的隐私、插页、原件与使用权审查，不能借安全27的第一方页面越门。

本波只新增上述三份子证据与本集成证据。正式 KB、SOURCE、四索引、控制页、访问级别、数据库、向量、集合、Provider、Portable、Live、Current 均未修改。

<!-- PAISHU_META updated_at=2026-09-29 last_verified_at=null authority_scope=local-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=partial supersedes=none superseded_by=none -->
