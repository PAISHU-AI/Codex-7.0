# OTHER99 剩余 27：ZK Skills Methods C组七卡来源、版本与权利外圈分诊

- 核验业务日：2026-09-27（Asia/Shanghai）；知识库唯一负责人 PAISHU；`mutation_authority=false`。冻结选择 `OTHER99_REMAINING27_SELECTION__20260927.json` 实算 SHA-256 `8d921b49ec0df4fa2df0ae4c6f220e213d6ccd923907b67ad71645fe329bcfaa`，仅取 `group=C` 七个完整 ID。
- 本轮 7/7 正式 MD、4/4 **唯一**登记 SOURCE、4/4 本地治理索引按冻结选择的精确路径实算真 SHA-256 一致；七卡均 `review/internal`。7×4 SOURCE 引用是同四个文件的重复关联，**不是 28 份独立原件**。R08 覆盖台账对七 ID 标 `not_individually_reviewed`，且其 `rights_license_confirmed=null`；本轮仅做外圈分诊，不重复记作旧专项已审或上游已验。
- 只读登记元数据和公开项目名/包名；没有将本地 Skill ZIP 正文、私有字段、配置或方法卡全文发送网页/Provider。未做完整敏感内容扫描，“基本扫描未命中”不能证明安全。

## 四个共享 SOURCE 的身份与不可替代缺口

| 来源 ID | 当前文件身份／真 SHA-256 | 能证明什么／不能证明什么 |
| --- | --- | --- |
| `SRC-20260917-001-0001` | `source-inventory.json`／`26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` | 记录 2026-08-09T02:14+08:00 的 `user-supplied/zk-skills-package-20260809` 清单、88 个 ZIP 名称和历史指纹；**不是 88 个 ZIP 的现存字节**。 |
| `SRC-20260917-001-0002` | `source-index.md`／`83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` | 记录 ZK-001…ZK-088、归档名、分面及处置建议；明确不复制原始正文；**不是上游发布页**。 |
| `SRC-20260917-001-0003` | `parser-quality-report.json`／`a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` | 解析质量、失效模式和许可标签统计；**不是第三方许可证授权链**。 |
| `SRC-20260917-001-0004` | `source-to-method-map.json`／`59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` | 88 个归档到方法卡的派生映射；**不是原 ZIP、原作者同意或现时版本证明**。 |

四索引现时真 SHA-256：`KNOWLEDGE_INDEX.md` `b5f54ce31cde9e011fce09f0948f5870e77ae3ac2e728498c1b877042e22e3be`；`SOURCE_INDEX.md` `d50f8393603bd066ad3e74f977c5add72b9f1e426fc28c2f24046ceef2439e71`；`VERSION_INDEX.md` `332a5c15ef80056f1015b1c2e247fe1c71eeaaed6dd026efba7da37a584621e1`；`TAG_INDEX.md` `599a6afedc3b074fb2a2b841b9dc447e815190a04657e91ca2122d143acd3140`。全数只读，未刷新索引日期或状态。

## 许可、版本与一方页面的可用边界

本地 inventory 的 88 条记录均带一个 `LICENSE` 路径，`license_status=PAISHU-Proprietary-v1.0`、相同的许可指纹 `4498ce6f91126283bb677ae443e964fda358a73baeb475fbdc55814d0b1dbf09`；`rights_status` 全为 `proprietary-license-safe-rewrite-only`。这只证明**用户提供包的登记标签一致**，不能证明 88 项原作者都以 PAISHU 专有许可授权、也不能自动排除其原始开源义务。7 卡没有绑定可复算的上游仓库 URL、提交、标签、发行日与本地 ZIP 成员 SHA 对照；`2026-08-09` 是包清单生成日，**不是上游版次日期**。

仅按公开项目/包名实读以下一方页面，作为待绑定的**候选线索**，不把同名项目冒充已登记 ZIP：

- [Vercel `agent-browser` 官方仓库](https://github.com/vercel-labs/agent-browser)和[官方 LICENSE](https://github.com/vercel-labs/agent-browser/blob/main/LICENSE)现时公开可读，许可证为 Apache-2.0；本地 `agent-browser.zip` 的上游仓库/提交与原始 ZIP 字节未和该页面核同，不能直接把这份许可证写给 ZK-001。
- [Ant Design 官方仓库](https://github.com/ant-design/ant-design)和[官方 LICENSE](https://github.com/ant-design/ant-design/blob/master/LICENSE)现时公开可读，仓库 LICENSE 为 MIT；本地 `ant-design.zip` 是用户提供 Skill 包，不能仅凭包名等同 Ant Design 代码仓库或继承其 MIT 许可。
- [JimLiu `baoyu-skills` 官方仓库](https://github.com/JimLiu/baoyu-skills)、[官方 LICENSE](https://github.com/JimLiu/baoyu-skills/blob/main/LICENSE)及[官方 releases](https://github.com/JimLiu/baoyu-skills/releases)现时公开可读，仓库 LICENSE 为 MIT；官方 v2.0.0 说明 `baoyu-image-cards` 已合并至 `baoyu-xhs-images`。本地清单仍列 `baoyu-image-cards.zip`，因此**名称/版本关系需要实际 ZIP—上游标签的哈希比对**；不能据此宣称本地包过时、同版或已获 MIT 再版许可。其余同名 Skill 亦同理。

上面三个官方仓库只证明各自**当前公开页面**的身份与许可证，不是这 88 个用户提供 ZIP 的集体来源证据。即使某上游许可允许再用，也仍须逐 ZIP 确认来源版本、许可证与 notices、修改/分发义务、商标/素材及脚本资产边界；目前七卡 `rights_license_confirmed=null`、`current_upstream_same_version=null`，均保持 `hold`。

## 机器可读七 ID 分诊

`S1–S4` 分别指上表四个共享 SOURCE；每行 SHA 是该张正式 MD 当前真实字节。所有一方网页访问状态是“候选官网已实读、ZIP 绑定未证”，不是单卡一方内容已核。

| knowledge_id | MD 真 SHA-256 | SOURCE／身份范围 | 版本与许可证／rights | 一方访问状态 | hold 原因 |
| --- | --- | --- | --- | --- | --- |
| KB-72-ZK-SKILLS-METHODS-20260809-00-KNOWLEDGE-MAP-594E159320D7 | `9a4f8239732180466a24eb41d1a6842db0bae9181bbacf038105127a64a6f85e` | S1–S4；全 88 ZIP 的派生知识地图 | 包日 2026-08-09；PAISHU-Proprietary 标签非 88 上游许可；rights=null | 示例官方仓库可读；全量 ZIP 上游绑定未证 | 原 ZIP 不在四 SOURCE；各包原作者/版次/许可未逐一核；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-01-VISUAL-UI-DESIGN-875D7EFA25ED | `8edb4780f016227891f64df00957c8afa7cb3efca033239a065c80512bf6bc5f` | S1–S4；视觉/UI分面26 ZIP | `ant-design.zip` 包名≠MIT仓库字节；上游版次与再版义务未证 | Ant Design 仓库与LICENSE已实读；本地ZIP未绑定 | 26 来源之一仍 `hold-boundary-only`；不得套用单一 MIT；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-02-CONTENT-GROWTH-SEO-8CBD749F9BA5 | `c79d3c5d7bebf183f0e47be1cb47ed376d8e83fa116d49cad6cbae5ed8d2fa7c` | S1–S4；内容/增长/SEO分面22 ZIP | `baoyu-image-cards.zip` 与官方 v2.0.0 命名迁移未绑定；许可仍 null | JimLiu 仓库/LICENSE/releases已实读；本地ZIP未绑定 | 22 来源中4项仅边界保留；版本、上游版权与平台功能需逐包核；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-03-PRODUCT-STRATEGY-ANALYSIS-5AC7E1D7BE47 | `4e2f600f8926464f7544384fc26a67f1d9bd20ebf993703452455b515c12e830` | S1–S4；产品策略分面6 ZIP | 本地方法归纳不等于原包开放许可；上游提交/日期缺 | 本批未绑定对应发行人原仓库 | 六包均需逐包来源、版本、许可及改写边界；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-04-COMMERCE-VISUAL-DELIVERY-CA0907BE8C8A | `4528fa985a801bb9b6e50767a2d1c6b108500b6eeda025a221bd21b292430506` | S1–S4；电商视觉分面7 ZIP | 按渠道/品类方法映射，模板、品牌、图像权不由统一LICENSE授予 | 本批无可绑定的逐ZIP一方原页 | 商业素材/商标与派生渲染权未核；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-05-VIDEO-NARRATIVE-EDITING-0D699772249F | `ebdba2fd22b4fdc74f0ff12d95e06aec417e0fc05d50dcc048cfeebdf3f3fcba` | S1–S4；视频/叙事分面13 ZIP | 13 个归档未逐包锁定上游，脚本/素材/媒体权利不能共用包级标签 | 本批无可绑定的逐ZIP一方原页 | 4项仅边界保留；素材/版权/工具执行边界待核；review/internal/hold |
| KB-72-ZK-SKILLS-METHODS-20260809-08-RETRIEVAL-GUIDE-0EBEB539FC84 | `7bd4c4ee7ca7f8907f947743e1394ee04ae9733764360d4ce78360bd7c21027c` | S1–S4；同一88来源的检索指南，非新来源 | 包日不是今日上游版本；许可与再分发逐包未知 | 三个示例一方仓库可读；其余/本地ZIP未绑定 | 不把指南当源文件或88独立授权；review/internal/hold |

下一安全门：若 PAISHU 选择推进某一具体 ZIP，先取得该 ZIP 的现存原字节及 SHA、上游仓库与精确 commit/tag、原始 LICENSE/NOTICE 和修改记录，再只对该 ZIP 做权利/版次裁决；在此之前七卡均不激活、不外发、不向量化。不得把 `README` 标题、搜索摘要、PAISHU 包级许可或“未发现敏感词”替代原始来源与权限证据。

<!-- PAISHU_META created_at=2026-09-27 updated_at=2026-09-27 last_verified_at=2026-09-27 authority_scope=project source_hash=sha256:8d921b49ec0df4fa2df0ae4c6f220e213d6ccd923907b67ad71645fe329bcfaa freshness_status=review supersedes=none superseded_by=none -->
