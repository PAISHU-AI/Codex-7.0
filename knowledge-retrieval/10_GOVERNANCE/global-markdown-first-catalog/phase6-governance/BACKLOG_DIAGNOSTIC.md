# 第六阶段全库待复核分流诊断

## 第六阶段本地激活前母集

- 正式知识文档：763 份；本阶段激活前状态为 90 active、661 review、12 deprecated。激活后的当前状态见阶段6交付回执。
- 向量集合 `paishu-global-v4-siliconflow-qwen3-text06b`：78 份 internal 启用，confidential 启用 0。
- 本阶段17份小批次队列绑定摘要：`153be1a33726b48a4b5abf54653c01861feac67d997f447dd79b33cb3074431e`。
- 661份 review 中，559份集中在 `health-industry-reports-2026` 一个资产；其余102份分布在其他资产。17份小批次属于这102份。

## 健康行业报告资产：559份

| 证据项 | 实测结果 |
|---|---:|
| 状态为 `review` / `pending_review` | 559 / 559 |
| `last_verified_at` 为空 | 559 / 559 |
| `source_ref` 指向已登记 Markdown 转写材料 | 551 |
| 这551份转写材料内记录的原PDF绝对路径在本机可用 | 0 |
| `source_ref` 指向已登记 PDF | 8份文档、5个不同PDF路径 |
| 这8份文档内嵌的历史 `source_sha256` 与当前所指PDF真实字节哈希一致 | 0 |
| 正文 `Core knowledge` 长度中位数 | 24931字符 |
| 正文 `Core knowledge` 长度范围 | 1950–363213字符 |

这些条目主要是报告转写或整篇抽取，不能凭 `.md` 扩展名认定已经完成知识整理。已登记PDF的真实哈希与转写材料中记载的旧原件指纹不一致，只能说明两者字节不相同，不能在没有逐份对照的情况下认定内容相同或相异。原PDF绝对路径缺失也不能用转写文本悄悄补充为“已核验原件”。

## 分流决定

1. 559份保持 `review`，不批量激活，不进入 internal 向量；保留现有文件、来源索引和历史证据。
2. 对其中8份指向已登记PDF的条目，先按每份知识ID核对PDF版本、报告日期、页码、权利和转写一致性，再将可复用结论蒸馏为新的标准知识版本。5个PDF路径不等于5个已完成核验的知识源。
3. 对551份仅有已登记Markdown转写材料的条目，先寻找原PDF或可核验的上游发布来源。找不到时，将转写材料如实标为“当前仅存的转写证据”，不得声称已验证原PDF；需要长期保留的结论另做来源与适用性核验。
4. 其他102份按小批次处理。17份候选的来源、时效、权限和重复关系见本阶段 `REVIEW_WORKSET.md`；其余85份暂不改变状态。

这是一份只读诊断；没有改动正式知识、SOURCE、四大索引、数据库或向量。

<!-- PAISHU_META updated_at=2026-09-24 last_verified_at=2026-09-24 authority_scope=project source_hash=153be1a33726b48a4b5abf54653c01861feac67d997f447dd79b33cb3074431e freshness_status=current supersedes=none superseded_by=none -->
