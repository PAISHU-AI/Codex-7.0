# 历史报告算术勘误：正式 review 版本切换回执

- 执行时间：2026-09-28 12:00（Asia/Shanghai）。唯一知识库负责人：PAISHU。
- 唯一知识身份：`KB-71-HEALTH-REPORT-CA061C585F1C`；范围仅为 2019 年周报转写中 `71,003`、`97,746` 与声称 `31.13%` 的内部算术冲突。
- 精确前态：[执行绑定](ARITHMETIC_REVIEW_REVISION_PRESTATE__20260928.json)真 SHA-256 `6b3f86d06c645c114dc6c3c3c47b88991df54484d544c5289fa08f66866f39a6`；旧当前知识真 SHA `dcb3ddf3922a947de9a568f4316e757342f40aa3166f633055744ed824cbc068`，登记 SOURCE 真 SHA `68ba098398860c38405d6a849e85acc523158f59a297993d8527701dc44aff3f`。

## 已执行的最小修正

新[正式知识版本 1.1](../../70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/食品饮料行业2019年10月第1期周报-关注快速发展的保健品子版块-ca061c585f1c-e83e643fe9ec__20260928.md)真 SHA `c775bba120b4e854bdd8492aa42ffcdc6730b1f2833027ec77091dd5f4490239`。它将同句两数的计算列为 `26,743 ÷ 71,003 = 37.6646…%`，说明 `31.13%` 与两数不一致；**没有**把 `37.66%` 推成已核实的行业增长率。原始 PDF 与统计底表仍缺，来源日期和 `last_verified_at` 不凭转写补填。

旧 1.0 版仍保留原字节，VERSION_INDEX 显式列为非当前；新 1.1 为唯一当前。资产级 KNOWLEDGE_INDEX、VERSION_INDEX、TAG_INDEX 只做该 ID 的版本路径与标签当前文件切换；资产 SOURCE_INDEX 不变。全局 KNOWLEDGE_INDEX、VERSION_INDEX、`catalog.json` 按同一目标重建，其他 ID 的 document/source/tag 语义不变，全局未选中五文件逐字节一致。`catalog.json` 真 SHA 从 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f` 变为 `9ccf0e45bc69c686fbc174be643a5f4eaf0f95f396cebf964ca849832532c5bb`，当前摘要 `sha256:a76bf87e1f5b57f79ed226afad050cafa72db993f6facee25ed2bfc42e688191`。

G10 首验把同一 ID 的历史版和当前版一并扫描，报 `KG-METADATA-DUPLICATE-ID`；Markdown-first 的版本规则则要求历史版仍在 KB。为使两个验收口径同时成立，只在知识根 `.paishu-knowledge-root.json` 的 `exclude_globs` 增加**旧 1.0 精确路径**，让 G10 元数据扫描忽略历史版；不移走、不改写、不删除历史版，其 SOURCE、VERSION_INDEX 和 Markdown-first 验证仍覆盖它。知识根 marker 真 SHA 从 `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413` 变为 `8f7f955fcfc31fa9f933f3cb1759b062d289c7c3684fcefc257bf0c14acd7f1f`。这是一项当前 G10 对多版本尚未原生识别的局部兼容处理，不推广成全库排除规则。

## 读回与边界

- 定向事务脚本测试 `7 passed`；真实前态预演通过，限定六个索引/目录写目标；执行返回 `mode=applied`、`files_changed=6`、`source_changed=false`、`vector_changed=false`。
- Markdown-first：80 资产、853 SOURCE、783 份含历史版本的正式 MD、320 索引、0 error；唯一既有 `review_source_access_mismatches=1` 未因本次改变。知识 Skill 校验 `ok=true`。
- 在线只读 G10：854/854 元数据完整、0 Finding、0 mutation；80 份当前正式向量投影仍一致，missing/changed/enabled-extra 均 0，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。
- 全局当前知识身份仍为 763：93 active、658 review、12 deprecated；本次只新增一个历史/当前版本文件，总版本数变为 783。目标继续 `review/internal`、`last_verified_at=null`，未写数据库、向量、Provider、Portable、Live、Current。

旧 [r08 处置台账](FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.md)是 2026-09-25 的历史快照，目标旧路径不能再当当前导航；当前版本以四大索引及 `catalog.json` 为准。旧[访问级别 A2 候选](ACCESS_TIER_REFREEZE_A2_CANDIDATE__20260926.md)绑定了知识根 marker 的旧指纹，现已漂移，后续若处理该独立敏感对象须重新冻结前态，不能沿用旧批准。

<!-- PAISHU_META created_at=2026-09-28T12:00:22+08:00 updated_at=2026-09-28T12:00:22+08:00 last_verified_at=2026-09-28T12:00:22+08:00 authority_scope=project-governance-evidence source_hash=sha256:68ba098398860c38405d6a849e85acc523158f59a297993d8527701dc44aff3f freshness_status=current supersedes=none superseded_by=none -->
