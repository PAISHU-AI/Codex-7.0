# REVIEW658 七项来源身份冲突排重与三代表核验集成

- 业务日：2026-09-27（Asia/Shanghai）；Owner：PAISHU；`mutation_authority=false`。只新增治理证据；Root 独占全库控制页，本报告不回写控制页。
- 精确前态：全库控制页 SHA-256 `bc2a2905aa84dc2125e53672cb3e1a93b6957b9867db08d78ced8123255a1ed0`；健康 r23 `91c64f73e5443bcb6409714083ee655bf834abc1faadf91a0ddb0df686f3c8ed`；家族181 r04 `464b5114834a73647cc257d7ce34240caeb555d22d9ea5eed9b93b8c8460a86c`；上轮四项 delta `e44a183d64d0b90f46052f3e563205f6ce442d69254543aa30cc5928b1c80014`。

## 选择、旧专项和输入

| 新证据或旧专项 | 现时真 SHA-256 | 作用域 |
|---|---|---|
| [`REVIEW658_CONFLICT7_NEXT3_SELECTION__20260927.md`](REVIEW658_CONFLICT7_NEXT3_SELECTION__20260927.md) | `81900a722bd8e65d269a7b0e71580c37ecf774dd0a785de3049de967616b66b8` | 七个完整 ID 的正式 MD/SOURCE 真指纹与安全排重；仅三项进入新窄查。 |
| `HEALTH_WAVE36_A_FIRST_PARTY_AUDIT__20260926.md` | `4f75f09345170b1d22463c4e03cb3b41a3d767a5ebbf2df7784efe140e68affc` | `1DF48C46AF40` 的误归因、分发风险已逐项审，不能重复。 |
| `phase7-health-source-reconciliation/OFFICE_SOURCE_SEARCH_BATCH01.md` | `62cd2e15199047e22ef8ddb094dafec6e37742871b609b86ade40b64aa5bd302` | `C5E4690847F9`、`E6BAAA9C4630` 的原发文本/课程混合归属与 `FDED17DE62CB` 的未定位状态。前两项同一问题不重审。 |
| `phase7-health-source-reconciliation/VISUAL_SOURCE_SEARCH_BATCH01.md` | `cd7f00bb4971c82530d1bffe8c68006bf0a16981b37d560193404aa4a6ec2fe8` | `CFE7CCEF31FE` 仅有图表数据方候选，PNG 图表/截图许可仍未知；同问题不重审。 |
| [`REVIEW658_CONFLICT7_A_DATE_PUBLISHER__20260927.md`](REVIEW658_CONFLICT7_A_DATE_PUBLISHER__20260927.md) | `202300098530cf60edb9575e2acac59fca2029cf85c960747317b8c5838bc7ff` | `6A68B7ABF369` 的观察期/发行期候选拆分。 |
| [`REVIEW658_CONFLICT7_B_ISSUER_ROLE__20260927.md`](REVIEW658_CONFLICT7_B_ISSUER_ROLE__20260927.md) | `750133b7ecea254e0591749390813677596d89b169bae8a1baf894e29d402069` | `D8046FD8FB2C` 的被研究渠道方/券商制作方分离。 |
| [`REVIEW658_CONFLICT7_C_ARTICLE_COURSE__20260927.md`](REVIEW658_CONFLICT7_C_ARTICLE_COURSE__20260927.md) | `7b0ab1bd541d1cb1f6b27bee147d8cbeb98351656843728734deacb046b2e7aa` | `FDED17DE62CB` 的会员课程封装、被引研究方及 DOCX 路径边界。 |
| [`REVIEW658_CONFLICT7_NEXT3_DELTA__20260927.json`](REVIEW658_CONFLICT7_NEXT3_DELTA__20260927.json) | `d2ca3c5ccb15ac2e9d3f41e70800f96237edb2cc0f033eaa52857080e91532be` | 仅三目标的附加治理证据；r04 本体不改，非目标 178/178 深度相等。 |

## 三项新增局部证据与仍缺的门

| 完整 knowledge_id | 本次可复核的局部证据 | 必须保持 `null/hold` 的字段 |
|---|---|---|
| `KB-71-HEALTH-REPORT-6A68B7ABF369` | 题名与 OCR 的“2016 年上半年”只作为研究观察期候选；首页 OCR `2017.01` 只作为可能发表月份，不擅造具体日。自动 `publication_date=2016` 很可能误把观察期当出版日；现存 40 页是历史 OCR 转写页标。 | 旧 PDF 声明路径今日缺失；发行者同题原页、实测原版 PDF 页数、同版、正式来源日期、许可及现时适用均未证。 |
| `KB-71-HEALTH-REPORT-D8046FD8FB2C` | 本地转写显示西王食品 2017Q3 点评、2017-10-20 候选日期；“阿里健康”仅在渠道合作语境，SOURCE 后段显示中信证券制作与未经授权禁止再分发的版权限制。自动将阿里健康记发行方与本地字节冲突。 | 中信证券官网入口可读，但该题 2017 同版一方原页/PDF 未得；原 PDF 声明为已删，转写 4 页不是实测原件页数，许可/预测底表/现时投资适用均未证。 |
| `KB-71-HEALTH-REPORT-FDED17DE62CB` | 登记历史载体为 DOCX，声明的旧路径今日不存在，但无 `source_deleted_at` 等删除记录；现存转写是会员课程封装，德勤只为被引研究机构，不是已核课程作者或原发媒体。 | 旧 DOCX 是否按授权处置未知，不能称已删除；一方原发页、作者、具体日期、同版、引用资料和转载许可均未找到。旧 OFFICE 专项此前也是 `unlocated/hold`，本轮停止等价重复检索。 |

三份新报告只细化**本地真实字节中的角色/时序证据**，不是三份发行者同版验证；`official_same_version_read` 0/3、再用许可确认 0/3、代表主张/现时适用/Owner 接受 0/3。旧专项四项保持原态，不把课程转载方、研究对象、数据引用方或图片版权方误当发行者。所有七项维持 `review/internal/hold`，不刷新正式 `source_date` 或 `last_verified_at`。历史 PDF/DOCX 无法复算与网页当前候选可得严格分列，不以相似文本激活。

最小后续门：对于可能用于正式修订的 A/B，要有真正发行者的本题同版原页或获权原文件、真实 SHA/页数、发行时间和许可；对于 C，需课程权利人或原发媒体明确作者/许可，并定位原 DOCX 去向。上述均需 PAISHU 精确目标/前态接受及平台权限后另立方案。无这些证据，继续批量重搜只会重复负结果；本阶段不把旧专项外的其他 658 review 自动宣称已核。

本轮冻结七项正式 MD/SOURCE 真 SHA 均吻合；健康 r23 559 份正式 MD/567 条 SOURCE 关联与全部五份 delta 输入现时真 SHA 匹配。delta 在内存仅为三目标增加治理记录，家族181 r04 的其他 178/178 记录深度相等。全库正式 KB、SOURCE、四索引、状态/访问级别、数据库、向量、Provider、Portable、Live、Current、删除/外发均零写。

终验实跑：Markdown-first exit 0、80 资产/782 正式 MD/853 SOURCE/320 索引、0 error，既有 `review_source_access_mismatches=1` 保持单列；知识 Skill 闭环 exit 0、0 error。仅对在线 G10 单次命令取消终端 HTTP 代理，结果 exit 0、0 Finding、0 mutation；80 发布投影 missing/enabled-extra/changed 均为 0，1323 条旧 disabled extras 仍不当作当前启用知识。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project-governance-evidence source_hash=sha256:d2ca3c5ccb15ac2e9d3f41e70800f96237edb2cc0f033eaa52857080e91532be freshness_status=current supersedes=none superseded_by=none -->
