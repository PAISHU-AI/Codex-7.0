# 健康 559 r23：剩余 115 项来源身份分流集成验收

- 业务日：2026-09-27（Asia/Shanghai）；知识库唯一负责人：PAISHU；`mutation_authority=false`。
- 本报告只集成已冻结的 115 个完整 ID 的本地来源身份、载体、发行期候选与权利风险分流；不做主张正确性、第一方原版同一性、医学/金融适用性或外发许可验收。正式 KB、登记 SOURCE、四索引、状态、访问级别、数据库、向量、集合、Provider、Portable、Live、Current 均未修改。
- 冻结选择：`HEALTH_R23_REMAINING115_SELECTION__20260927.json` SHA-256 `788111b2834c191dc6998622656b18208494213a980e8787d81e88c547a00168`；健康 r23 前态 SHA-256 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r02 前态 SHA-256 `72d960f11876b91e86be19abf30e8aae328b3fbed06f47fb5c1a1e6806bfe640`；OTHER99 SHA-256 `5f671b437c7c072c2f9c2d80841055255ac07937a7061192e5a95f09128bfaac`。

## 输入报告与机器首验

| 互斥组 | ID | 当前报告 | 实算 SHA-256 | 来源判定 |
| --- | ---: | --- | --- | --- |
| A | 39 | `HEALTH_R23_REMAINING115_A_IDENTITY_TRIAGE__20260927.md` | `50be3736cb97096468a99b5a8fd70483e812962a0ad08faf1ba3b7eef461b29e` | 敏感停读 26、仅元数据 9、不可辨 2、封面候选 2 |
| B | 38 | `HEALTH_R23_REMAINING115_B_IDENTITY_TRIAGE__20260927.md` | `c494f7c625d1f559878610f8473717e3c62a2433f724e78aaa663c3fb779ea77` | 敏感停读 4、仅元数据 17、冲突 4、不可辨 4、封面候选 9 |
| C | 38 | `HEALTH_R23_REMAINING115_C_IDENTITY_TRIAGE__20260927.md` | `21eeac8e73f33c7359d5a657dcc6e8da6ff01b47352d377eeb4c51adcee9b2bc` | 敏感停读 1、仅元数据 1、冲突 3、不可辨 6、封面候选 27 |

三表均与冻结组完整 ID 集合相等，39+38+38=115，彼此零交集；当前正式 MD 115/115、登记 SOURCE link 118/118 真 SHA 与选择吻合。首验时 B/C 两份新报告未带项目 `PAISHU_META` 尾戳，Primary 已补修并重新实算上述新 SHA；原子 Agent 首报 SHA 不再作为集成输入。表中封面候选只是转写首屏或域名线索，**没有一个因此被标为第一方已核、同版已核、可用或有转载许可**。

## 审计结果与边界

| 分流状态 | 项数 | 后续边界 |
| --- | ---: | --- |
| `publisher_cover_candidate` | 38 | 只允许非敏感书目信息定点找发行原页；不得据封面声称同版/当前适用。 |
| `metadata_only` | 27 | 文件名、目录、旧 YAML/转写说明不足以认证发行者或发表日。 |
| `conflict` | 7 | 发行者、被研究公司、引用数据方、载体或事件期存在错配；须逐 ID 核原件。 |
| `unreadable` | 12 | 首屏 OCR/原图不足，禁止凭相近标题补齐身份。 |
| `sensitive_stop` | 31 | 本批停读、停外送，`local-only` 是审计处理边界，**不是**正式 access_tier 修改。 |
| 合计 | 115 | 全部维持 `review/internal/hold`；未激活、未发向量。 |

1. **敏感与权利的已见冲突**：`BEDEB0CAF4A7` 旧元数据将商务部当发行者，而登记文本末尾明示安信国际证券编写、收件人完全机密与禁止再分发；`9E98947FE6BF`、`30185F13A8C9`、`ADDCD8585EEF` 有保密标记待核；`9BAF3CE7CFCD` 有社交账户线索；`27DB3D59413F` 只有疑似证件数字模式启发式，不能称已证实身份证号。A 组另外 25 项按联系人/项目/劳动者风险或自动提示保守停读；自动提示不等于已证实个人数据。以上均未复述私有原值，也未修改正式权限。
2. **责任身份错配**：`C5E4690847F9`、`FDED17DE62CB`、`E6BAAA9C4630` 是“猫眼会员课程”载体，不可把正文引用的京东到家、德勤或政府数据方当原文发行者；`CFE7CCEF31FE` 图中数据方不是图片版权方；`1DF48C46AF40`、`D8046FD8FB2C` 将被研究公司误作券商发行者候选。上述只记冲突，不直接改正式知识或来源索引。
3. **现存原件与历史原件分列**：冻结选择有 104 项 `.pdf`、5 `.jpg`、4 `.docx`、1 `.png`，另 `047A28960710` 自动解析成 `unknown`；本机实见它登记的 `bluebook2021.pdf` 为 PDF 1.5、42 页、SHA-256 `8e122d7b2fa08736609e6f58f3c4f0c4aa5b35549c7e85272e1e870c94d71b18`，因此实际历史/现时类型计数应为 PDF 105、JPG 5、DOCX 4、PNG 1。另有 `55300EC7432F` 与 `74E0B9706D57` 共同关联现存 23 页 PDF，`4798E4272FF3` 另关联后补 75 页 PDF；现存/后补 PDF 的今日 SHA 与已删历史 PDF 绝不等同。`047A` 的 AIA2021 一方版次在旧专项已处理，本批不重复计数。
4. **排重**：115 ID 与健康 r23 已审排除集、OTHER99、家族 r02 的 U7/L12 目标集均无交集；同题双卡、同公司不同期、后补 PDF 或旧逐项专项只产生排重线索，不把一个 ID 的主张、权利或时效审核继承给另一 ID。
5. **无另冻事实审计**：本批没有同时具备可确认的独立来源谱系、合法可读第一方正文、代表主张原表与再用权利的候选。故不为达到上限 18 凑一波外网审计，115 项均维持 hold。下一安全动作是先本机处理 31 项敏感/密级风险与 7 项归属冲突，并对 38 个封面候选只以非敏感书目信息定位公开原版；每份正式激活或外发仍需现时原页、精确目标与授权。

**验收边界**：派生 `HEALTH_R23_FAMILY181_SOURCE_TRIAGE__r03__20260927.json` 应仅对以上 115 个 record 新增 `source_triage`，其余 66 个 record 深度相等；旧 r23、家族 r02、OTHER99 与正式资产原字节不变。三项检验（Markdown-first、Knowledge Skill、在线只读 G10）另在派生台账生成后实跑并记录结果，不用本文预称通过。

<!-- PAISHU_META created_at=2026-09-27T04:14:29+0800 updated_at=2026-09-27T04:14:29+0800 last_verified_at=null authority_scope=project source_hash=sha256:72d960f11876b91e86be19abf30e8aae328b3fbed06f47fb5c1a1e6806bfe640 freshness_status=blocked-review supersedes=none superseded_by=none -->
