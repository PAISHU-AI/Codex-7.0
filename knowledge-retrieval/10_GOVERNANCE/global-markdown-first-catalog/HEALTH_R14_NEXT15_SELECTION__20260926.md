# 健康 559 r14→r15：15 项互斥来源与代表主张审计选择

- 选择时间：2026-09-26T22:37:22+08:00；负责人：PAISHU；执行主责：CIO；`mutation_authority=false`。
- 输入：`HEALTH_559_EVIDENCE_COVERAGE__r14__20260926.json` 真 SHA-256 `1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d`；`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。
- 15 项均为 `review/internal`，不在 r14 的 191 项完整 ID 排除集内；还扫描了此前逐项来源/一方审计报告，排除了旧专项 ID。按当前字节重算 15/15 正式 MD 与 15/15 登记 SOURCE 转写 SHA，均与 r14 一致。SOURCE 转写不是已缺失的历史 PDF 原件。
- 选择依据：报告发布方或权威管理部门可能提供可定位一方正文，并且旧统计、政策、疗效或投资预测容易被误当 2026 事实；不是为凑覆盖数重做既审 ID。选择不预设结论。

| 组 | 完整 knowledge_id | 正式 MD SHA-256 | 登记 SOURCE ID / SHA-256 | 代表风险与优先一方来源 |
| --- | --- | --- | --- | --- |
| A01 | `KB-71-HEALTH-REPORT-04E31FC3D018` | `bdcd1b5833660369f59373f739678cf27d7dc17a036fc9c6913b5e90c7d108a1` | `SRC-20260917-001-0139` / `0870416e5503220e7fb42c7f417ecf65e88c3acb6447f503957a4a90935b8285` | 2021 保健食品规模/政策预测；国联证券原报告、国家市监总局。 |
| A02 | `KB-71-HEALTH-REPORT-0B7AE5DE49C3` | `f31b636781095ab9c8f29e69e091609ef18d090f26138367921a1ce4066eaff9` | `SRC-20260917-001-0177` / `c6d3d08056e292fb8677ee5aee93397de9a438a43fa415d5c3c9bfdffff8ea13` | 养老数字化技术与地方样本外推；白皮书发布方、民政部。 |
| A03 | `KB-71-HEALTH-REPORT-24E59CF38171` | `38548bcedbbfe29bc2db31a3dede3dd9c5976034aff8b10ca8cabda8ec71ad4d` | `SRC-20260917-001-0207` / `d14abd80388fbf8035c3bfa3fdd1a57b4b516f060d159664d0f2b0c69797f032` | 功能食品营销方法与实测效果区分；微播易原报告/方法。 |
| A04 | `KB-71-HEALTH-REPORT-36FE4369C504` | `ce82d68a3461b7c78409a0f32eacda9177ec053347a66e51febd7cc2a3e3a6fc` | `SRC-20260917-001-0408` / `d9bf68e474684fa1b4c62a6d37176baef7aa4f9c16caa487c6891c90081f2e44` | 2019 医疗行业未来预测与发布身份；清华原发/联合发布方。 |
| A05 | `KB-71-HEALTH-REPORT-410F13B7A1E0` | `8e4fa4b53039c69b010d9b4c50d0eea6cf73f956f730cafde1cc8b33057552fb` | `SRC-20260917-001-0114` / `488946a13874f8dc3369b07357c43c811ddf3251f3c3f901a830d8023cf46828` | 2024 养老财富调查样本/趋势；中信银行原报告及统计方法。 |
| B06 | `KB-71-HEALTH-REPORT-543751973D2C` | `1026b0b7f43931dc82331ab2fbbe65428081096eeb7320322194b1b5b5fef9b1` | `SRC-20260917-001-0484` / `35d1462d3387103487fbb5e2f2a4a15905502e42e9526dfae4dc5f3ef20f4f82` | 挪威养老金投资数据与制度时点；NBIM/挪威官方原表。 |
| B07 | `KB-71-HEALTH-REPORT-559B88C99767` | `082da1d90c908b80948f62fdd766a85625af11e908ac083e94f785f7929baf71` | `SRC-20260917-001-0332` / `74ea8cf33525b21362d04b513d6e0cdbf1768c621fd039370536f97b9234a23a` | 透明质酸食品监管与公司预测混淆；卫健委/市监部门及公司原披露。 |
| B08 | `KB-71-HEALTH-REPORT-7A2DB0A12023` | `23a59d4471d76b75d9b6eb0d22dcf1951a437a9c42d6b87bf2d441c83c82fe05` | `SRC-20260917-001-0446` / `aad300ff9f7fc002c1d7b39fa3979f5f3bae03d34a6c03be60bd4ec7e562fbed` | 2016 动物疫苗市场/审批预测；农业农村部/兽药监管原文。 |
| B09 | `KB-71-HEALTH-REPORT-B463CA4875A9` | `5cc44c86993330d9c1ae3982181955be18d99ed682a820cad7eb8e144afa3d0e` | `SRC-20260917-001-0061` / `8bd9a1e0bdb2c0e70cd8eb837f550cfdd6d0a9d15ca25d2aaf4fae8d74096701` | 2023 第三支柱制度与后续实施混淆；安永原报告/人社部。 |
| B10 | `KB-71-HEALTH-REPORT-BA4E904E2DF2` | `e6cd9eef263f373ab85ef25a25b0ea696ebb6e008bf62ed94bdb77e368d5a6b5` | `SRC-20260917-001-0127` / `8461c762449a44bf73e5a1e8f31220ecfc1b87fb7ba56b344a9ffc38a800d226` | 多肽保健品疗效/企业地位；公司法定披露、批准标签。 |
| C11 | `KB-71-HEALTH-REPORT-C0D68CC0F70E` | `0d423a9ea47ee153a1420a7f0c2f8dc2883eda818b72ee2932148fff7cdd27d4` | `SRC-20260917-001-0064` / `15b2eacbe0d5b91852c0e2f7f9639982978457094aba7b75c8e152f5f1632630` | 2024 个人养老金制度/数据和报告作者身份；发布机构、人社部。 |
| C12 | `KB-71-HEALTH-REPORT-C80D31C5BF53` | `374ad0a1d3077bcf02523ef006ef35af3b8aed4389931074d3d2ea871562a494` | `SRC-20260917-001-0363` / `032af824e912ca042a17d0aec002e7b74a7b496d12726321f2ed63e2ba6d5248` | 片仔癀/阿胶投资推演与医药疗效区分；公司年报/药监资料。 |
| C13 | `KB-71-HEALTH-REPORT-D55EE03FDE74` | `bd9aa14e3fed3df8545afbc1ce0b6d97d122b2b8cd99def207e376f3d92935a8` | `SRC-20260917-001-0259` / `39ac88ea37fa4e7ab304b06e090ea2e8f0058c84ac7ea0e4ada88a3515024556` | 旧证券评级/收益判断不能当现时建议；原券商报告/公司披露。 |
| C14 | `KB-71-HEALTH-REPORT-E209D5109DA6` | `b56af8f8c405cf0964c8fc51d2421dfc6cc46bd334f7854fa8d727792f9df286` | `SRC-20260917-001-0395` / `2b6cdc38e02de9e35fe08e8499cc4cae1d431830fd97f367be51c88d157656f7` | 杭州居家养老样本外推与现时需求；贝壳研究院原报告/杭州民政数据。 |
| C15 | `KB-71-HEALTH-REPORT-FDC6D66DE752` | `a85e7fb73d275670aa861e3e5519d499305997438299ac156d428afb3270a889` | `SRC-20260917-001-0179` / `7715fc6d4164ffd21e1dba911005bc2d0619cda604453820e23c32e8bca04ee8` | 企业零售排名与功能性声称；公司法定披露/监管登记。 |

完整相对路径从 r14 每条 record 的 `path` 与 `source_links[].path` 精确绑定，不凭标题猜文件。A/B/C 各只写各自 `HEALTH_R14_NEXT15_[A-C]_SOURCE_CLAIM_AUDIT__20260926.md`；CIO 只写本选择、集成验收和 r15 JSON/MD，Root 独占总控。各组须逐 ID 复算两种字节指纹、读取实际来源正文/明确访问失败、区分历史原 PDF 缺失与当下新版可得、判原句与拆分子命题、记录权利与当前适用缺口。检索摘要不算正文；高影响事实不授 `usable`，无证据 `insufficient/hold`。

接受门：15 完整 ID 唯一且与 r14 排除集/旧专项零重叠，r15 仅 15 目标 record 改变、其余 544 深度相等；559 正式 MD、567 SOURCE 关联及全部 `input_reports` 真实 SHA 对账；Markdown-first、知识 Skill 和只读 G10。正式知识、SOURCE、四索引、状态/access、数据库、向量、集合、Provider、Portable、Live、Current 均不写。

<!-- PAISHU_META created_at=2026-09-26T22:37:22+08:00 updated_at=2026-09-26T22:37:22+08:00 last_verified_at=2026-09-26T22:37:22+08:00 authority_scope=project source_hash=sha256:1baf8eb8213d9920ed54cbfbebd39e5c52056a8d899b7386d9e252e8c94b4c1d freshness_status=blocked-review supersedes=none superseded_by=none -->
