# REVIEW658 conflict 七项排重与三代表选择

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。仅限只读、非敏感书目与现存文件指纹核验，不上传本地全文/联系人/会员课程材料。
- 前态真SHA：总控 `bc2a2905aa84dc2125e53672cb3e1a93b6957b9867db08d78ced8123255a1ed0`；健康r23 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r04 `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；上轮四项delta `e44a183d64d0b90f46052f3e563205f6ce442d69254543aa30cc5928b1c80014`。
- 七个完整 ID 均来自 r04 `source_triage.identity_status=conflict`；旧专项范围排重后仅三项可做新的窄书目尝试。未选四项不改原证据、不继承其他 ID 的结论。`source_date`、许可、现时适用及PAISHU接受均不因此刷新。

| 完整 knowledge_id | 现时正式 MD SHA-256 | 登记 SOURCE ID / 现时 SHA-256 | 历史载体声明 | 本轮处置 |
|---|---|---|---|---|
| `KB-71-HEALTH-REPORT-1DF48C46AF40` | `6d580291f11a83baf815eabbffad96a5bf8cbfe2ebb5ead2e22f917bd6710ea6` | `SRC-20260917-001-0198` `ade0f37f4b2a8cb0816512a2212cfbd9c3514d8fdaf428b5f7e5726fe1e7a845` | .pdf; 删除记录=true | 旧 Wave36-A 已逐项指出发行方误归因及“请勿外传”风险；本轮不重复 |
| `KB-71-HEALTH-REPORT-6A68B7ABF369` | `b12c2d650de163034bb5d4d09ea8ce83b762be915da7dd9463e7c1b39f69c22f` | `SRC-20260917-001-0010` `f3a0c307aba42f73186cdaed524e1a9efbb13d6d65e6bb41c90135039d15fb1d` | .pdf; 删除记录=true | 选 A：发行期2016H1与2017-01冲突，只核非敏感公开书目 |
| `KB-71-HEALTH-REPORT-C5E4690847F9` | `1c0cdb7eeebc95ef529a377037f6d8510980f0de33cebea56ac757fa6e63c1ed` | `SRC-20260917-001-0001` `7fe79e986f6207d04f64e9cec36c9f6f73c6024b5b07f1a57672c177638eadce` | .docx; 删除记录=false | 旧 OFFICE_SOURCE_SEARCH 已核央广原发与课程封装混合；本轮不重复 |
| `KB-71-HEALTH-REPORT-CFE7CCEF31FE` | `c4cc6fd330d124670ac829b3fc95337e6a1b47d34f1f9fff32932623382441ba` | `SRC-20260917-001-0073` `6e7f208cdf3fc9acce1675e6e5d0c563c80f25d94917f31c102295ccd7526fbf` | .png; 删除记录=false | 旧 VISUAL_SOURCE_SEARCH 已核图表数据源候选/版权未定；本轮不重复 |
| `KB-71-HEALTH-REPORT-D8046FD8FB2C` | `9b73ae53d5e578dc741c876bd5d957f14bbb04f6ff779ecef74bd1c388bc3dae` | `SRC-20260917-001-0465` `d8b76aa556ef15bd55c27e0d4149ceaf2ff40bb6e0447469f4c5620bf88153ea` | .pdf; 删除记录=true | 选 B：被研究渠道方与券商发行者冲突，核同题原页 |
| `KB-71-HEALTH-REPORT-E6BAAA9C4630` | `9a2f4d16646980c9938f3447797fc9f1edfdd4c3dbdf05f8b84b62a86fa93c46` | `SRC-20260917-001-0074` `04d113ff29719b67cbd45b2c25cc2aa4decc2bf1fe96bf18db15dd6fbd4fba76` | .docx; 删除记录=false | 旧 OFFICE_SOURCE_SEARCH 已核前瞻原发与课程封装、统计局仅引用；本轮不重复 |
| `KB-71-HEALTH-REPORT-FDED17DE62CB` | `93187750835c8ff10d7711b0bf2381a60e80e21b1ba549cb9f73d0631b9dcf29` | `SRC-20260917-001-0071` `187cc65fafbcbf3d5819a410874a9005cfb08d0afca81d0cfcac65433835d6f3` | .docx; 删除记录=false | 选 C：旧 OFFICE 搜索未定位原文，只尝试新的一方原发身份；无新证即hold |

## 三组独占输入与停止边界

- A 组 `KB-71-HEALTH-REPORT-6A68B7ABF369`：正式MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/2016上半年保健品行业分析报告-1-6a68b7abf369-b18f75445643__20260917.md`；登记SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/2016上半年保健品行业分析报告-1-6a68b7abf369.md`。只读核现存真实SHA、历史原载体声明/是否真实可得、发行者/被研究者/引用方/课程转载方分离；公开网页只搜非敏感书目词。
- B 组 `KB-71-HEALTH-REPORT-D8046FD8FB2C`：正式MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/西王食品-000639-食用油收入微增-保健品有待发力-三季度点评-d8046fd8fb2c-e484e386fc45__20260917.md`；登记SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/西王食品-000639-食用油收入微增-保健品有待发力-三季度点评-d8046fd8fb2c.md`。只读核现存真实SHA、历史原载体声明/是否真实可得、发行者/被研究者/引用方/课程转载方分离；公开网页只搜非敏感书目词。
- C 组 `KB-71-HEALTH-REPORT-FDED17DE62CB`：正式MD `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/10_知识文档_KB/212-社区养老真的不会盈利吗-fded17de62cb-e6e8cb09c6b3__20260917.md`；登记SOURCE `knowledge-retrieval/70-外部知识与研究/71-行业与市场研究/health-industry-reports-2026/00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/health-industry-reports-2026/kb/reports/212-社区养老真的不会盈利吗-fded17de62cb.md`。只读核现存真实SHA、历史原载体声明/是否真实可得、发行者/被研究者/引用方/课程转载方分离；公开网页只搜非敏感书目词。

旧专项绑定：`HEALTH_WAVE36_A_FIRST_PARTY_AUDIT__20260926.md` 真SHA `4f75f09345170b1d22463c4e03cb3b41a3d767a5ebbf2df7784efe140e68affc`；`phase7-health-source-reconciliation/OFFICE_SOURCE_SEARCH_BATCH01.md` 真SHA `62cd2e15199047e22ef8ddb094dafec6e37742871b609b86ade40b64aa5bd302`；`phase7-health-source-reconciliation/VISUAL_SOURCE_SEARCH_BATCH01.md` 真SHA `cd7f00bb4971c82530d1bffe8c68006bf0a16981b37d560193404aa4a6ec2fe8`。这些只在各自窄范围生效，不能当整文权利或知识有效性。

停手条件：网页摘要/非发行者转载/相似文字不授同版或出版日；会员课程、图表截图与第三方数据的著作/发行主体不能混写；高影响金融/医疗/政策结论继续hold。三组各独占一份新治理报告，CIO独占集成与派生写面，Root独占总控。正式KB、SOURCE、四索引、status/access、DB、向量、Provider、Portable、Live、Current、删除或外发均零写。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project-governance-evidence source_hash=sha256:464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c freshness_status=current supersedes=none superseded_by=none -->

