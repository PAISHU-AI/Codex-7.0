# 第三方下载站水印：五份健康报告有界交叉核验（Batch 15）

核查日：2026-09-25（Asia/Shanghai）。知识库负责人：PAISHU。范围严格限于 `9FA323BBF710`、`84164174B77C`、`F13A36E2E6D6`、`AF8B905F4891`、`DEA062B80F05` 五个 `KB-71-HEALTH-REPORT-*` 当前知识 ID；`mutation_authority=false`。Batch 14 魔镜 `33EDA56CA7CA`、Batch 13 哈药/益普索 `53462841F2ED`、已命中旧四类 marker 的 AMAC 项均**不在本批计数**。本报告只写水印与索引证据，不下载、登记、激活或发布来源。

## 结论与交叉计数

| 检查项 | 本批实证 | 意义 |
|---|---:|---|
| 当前正式 KB 含 `sgpjbg.com` | 5/5，均在转写的**第 10 页**各一次 | 第三方下载/镜像痕迹；不是第一方出处或版权许可 |
| 对应已登记 SOURCE `.md` 含相同水印 | 5/5，各一次 | 当前 KB 延续了转写痕迹；SOURCE 是历史证据，不原地清洗 |
| 与验证器四个已知资料社群 marker 的交集 | **0/5** | `review_third_party_inserts=74` 仍是另一门的现有统计；本批不改、不把 5 直接加成 79 |
| 当前状态 / 访问级别 | 5/5 `review / pending_review / internal`，`last_verified_at=null` | 维持待复核与 local-only，不进活动向量 |
| 历史 PDF 原字节 | 5/5 在各自原路径不存在 | 旧 PDF 指纹只能按转写中的**历史声明**记录，不能重新实算或视觉核页 |

验证器当前四个 marker 精确为 `每日分享50+`、`全网唯一终身制知识社群`、`扫码加入资料社群`、`添加客服`。本批五份当前 KB 对四词逐项检索均为无，故与现有 74 个唯一 ID 的**已知 marker 集**交集为 0；这不证明没有其他广告，也不把第 10 页下载站水印等同于一张独立广告插页。五份旧转写均有第 10 页的报告原生文本，未对缺失 PDF 做页面视觉验证。水印可以只是页面叠印/文本提取痕迹；是否为独立插页、是否改变图表或数据，仍需第一方原件对照。

## 逐 ID、真实指纹与水印定位

所有下列 SOURCE 为 `SRC-20260917-001/` 下的历史 `.md` **派生转写**，实算指纹与本地 SOURCE_INDEX 完全一致；非原始 PDF。下表旧 PDF SHA 均来自转写 frontmatter 的 `source_sha256`，当前没有原字节可复算。KB/SOURCE 行号均是本批当前文件实读位置；原历史文件名、绝对路径保留在转写中，不作为第一方来源证明。

| 知识 ID / 旧报告题名 | SOURCE 编号及实算 SHA-256 | 当前 KB 实算 SHA-256 | 旧 PDF 声明 SHA-256 | 第 10 页水印位置与形态 |
|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-9FA323BBF710` 库润数据×微博健康 2024 功能食品消费者洞察 | `SRC-20260917-001-0365` `sha256:b3f79106298d0893fcd18467b95d97a5b8dad2a0def7194222451500c5ebc691` | `sha256:2f1c6c86bf67ea3ad39df4cd375a48cd2db03339000a05bdc66856ecd8265162` | `sha256:9fa323bbf710541691b2241a7126f87784f8264dc0c5aedee450cf3e854e5263` | SOURCE 行 266、KB 行 300；`userid/docid/date/sgpjbg.com` 紧接原生转写文字，位于 OCR 段之前 |
| `KB-71-HEALTH-REPORT-84164174B77C` 清渠数据 2023 居家养老空间消费趋势 | `SRC-20260917-001-0409` `sha256:fe68adac3d979549ecdbddd69c1ff1dceeab19f440487a21fa9a40ba0d6c0254` | `sha256:01093cfa9ef7b9fa7e887976c320459deaa03574d07cf9db633de7c6a4654856` | `sha256:84164174b77c630ed251ed9007098cd631427bb4ae04421e74767b6c82471fbb` | SOURCE 行 270、KB 行 304；同类 `userid/docid/date/sgpjbg.com`，在第 10 页 OCR 段之前 |
| `KB-71-HEALTH-REPORT-F13A36E2E6D6` 复旦 2024“精智人群”养老新洞察 | `SRC-20260917-001-0342` `sha256:4ad3bc247b832b378bc0d63aa970ecba82184ff5a577dc5e3d96c021ebd7be1c` | `sha256:ec8385550aaf66c3b62177c27781b3ff0d6cd9fbe9a9851039fa8814f674db4` | `sha256:f13a36e2e6d607cbeb55f7d2d9ab82204f5503eec40fe40868857cf46cd4ec58` | SOURCE 行 234、KB 行 268；中文“来源于三个皮匠报告站/下载信息”行，紧接第 10 页正文之后 |
| `KB-71-HEALTH-REPORT-AF8B905F4891` 魔镜洞察 2023 四大趋势 | `SRC-20260917-001-0558` `sha256:37be429699f471b8167ac4735f18097b619b5448fc2103de9174f1d942b0b172` | `sha256:dcb07527244c026746a0c126c5e0581a028364e13fbc09ec0dc448805b48089a` | `sha256:af8b905f4891723ce92098ae62a155d980d1d6a6629f799be672e7f77fdf6198` | SOURCE 行 576、KB 行 610；`userid/docid/date/sgpjbg.com` 位于第 10 页文本末尾 |
| `KB-71-HEALTH-REPORT-DEA062B80F05` 飞瓜数据 2024 抖音滋补保健洞察 | `SRC-20260917-001-0512` `sha256:92fa80f899532b541a17c886e1c6561b972167340398ed1f0554bcfbc50b2123` | `sha256:95434e78a6c1a61c5c44e50d89a5e81c450e090468278aad83d3d8cb1a58e24c` | `sha256:dea062b80f053cf2afe079eea077fb2c8422213b879aec415d36e71b807a1503` | SOURCE 行 456、KB 行 490；中文“来源于三个皮匠报告站/下载信息”行，位于第 10 页文字末尾 |

以上五份水印均在派生转写/当前 KB 中，无原 PDF 页像可证其在原始文件中如何呈现。下载日期不等于报告发布日期，下载站不等于报告作者。此处不记录完整 `userid`/`docid` 值，以减少无关账号标识传播。

## 风险分流与下一步第一方寻源优先级

1. **先核可明确定位的发布方渠道**：`AF8B905F4891` 的[魔镜域名同题 PDF 线索](https://download2.mktindex.com/pdf/%E3%80%90%E9%AD%94%E9%95%9C%E5%B8%82%E5%9C%BA%E6%83%85%E6%8A%A5%E3%80%91%E5%9B%9B%E5%A4%A7%E8%B6%8B%E5%8A%BF%E7%9C%8B%E8%90%A5%E5%85%BB%E4%BF%9D%E5%81%A5%E5%93%81%E6%9C%AA%E6%9D%A5%E6%B6%88%E8%B4%B9%E6%96%B0%E6%9C%BA%E9%81%87.pdf)可用于下一批独立取原件、核版本/页数/真实 SHA；`DEA062B80F05` 有[飞瓜官方报告详情页](https://www.feigua.cn/StudyReport/Detail?id=106)及其域名下载入口。这些只是寻源线索，本批未下载、未核 PDF 字节或权利。
2. **再核合作发布方**：`F13A36E2E6D6` 有[复旦发展研究院官方报道列表](https://fddi.fudan.edu.cn/_t2515/18985/list52.psp)说明与中宏保险联合发布，需定位可读发布页及完整 PDF；`9FA323BBF710` 有[食品伙伴网研发服务中心的联合制作说明](https://yanfa.foodmate.net/news/show-836.html)，可先核功能食品圈/库润数据/微博健康的责任主体、报告版本与授权，再找完整 PDF。两者的网页能支持狭义“机构声称联合发布”，不能代替旧 PDF、图表和权利审查。
3. **最后核来源关系尚不清的项**：`84164174B77C` 的定向搜索只找到转载与汇编线索；须向清渠数据以及可能的淘宝天猫/智篆 GI 等合作方确认正式发布页、原始文件、题名和授权，不能把第三方下载页当第一方来源。

五份均保持 `review / hold`、local-only。后续如找到第一方 PDF，应在单项批次中临时核完整 HTTPS 字节、真实 SHA/页数、原件与第 10 页/图表对照及权利；取得新来源时另编 SOURCE，旧已登记转写不覆盖、不改名、不删除。只有先生成受限的新 Markdown 版本并通过负责人来源/现时适用性复核，才可能考虑激活；第三方下载站戳不得复制进新的正式知识。当前任何一份不得凭“水印已定位”进入 internal 向量或 Provider。

本批不评价五份报告的整体事实真伪或有效期；也不据 5/5 水印把整页判为广告、把旧 74 计数扩大或更改访问级别。需继续核实的核心是历史 PDF 与发布方版本、图表/日期、第三方水印是否影响正文以及外部处理权利。

只读验收：`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` 退出码 0、`errors=[]`，80 资产、853 登记来源、767 正式 MD、320 索引；验证器四 marker 的 `review_third_party_inserts=74` 未因本批变化。`env -u HTTP_PROXY -u HTTPS_PROXY python3 -B scripts/audit_knowledge_governance.py --project-root . --service-mode required` 退出码 0、0 Finding、`mutations=0`，活动发布清单 80，线上 `missing_documents=0`、`enabled_extras=0`、`unknown_extras=0`。该 G10 结构/投影对账不证明五份报告内容有效。唯一持久写入是本报告。

<!-- PAISHU_META created_at=2026-09-25T14:48:15+08:00 updated_at=2026-09-25T14:50:22+08:00 last_verified_at=2026-09-25T14:50:22+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
