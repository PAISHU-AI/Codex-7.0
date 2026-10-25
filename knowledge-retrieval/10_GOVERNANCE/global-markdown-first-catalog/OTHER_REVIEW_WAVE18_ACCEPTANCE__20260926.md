# `review_other` 十八 ID 来源、主张与使用边界集成验收

- 验收日：2026-09-26（Asia/Shanghai）；知识库唯一负责人 PAISHU；CIO 信息治理主责；`mutation_authority=false`。
- 执行绑定：[冻结选择简报](OTHER_REVIEW_WAVE18_COORDINATION_BRIEF__20260926.md)真 SHA-256 `db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2`；r08 JSON 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。本轮只验简报的 18 个不同 `review_other/internal` 当前 ID，每项选择一至数条影响使用的主张；没有做全文逐句、全部外部链接、全部权利或剩余 review 的实质审计。
- 先前 `REVIEW_OTHER_99_SOURCE_TRIAGE_BATCH17.md` 核过路径/指纹，`OTHER_99_FORMAT_TEMPORAL_QA__20260926.md` 核过格式时效，`CURRENT_CLAIM_53_TEMPORAL_REVIEW__20260926.md` 与两份 `CURRENT_CLAIM_TIME_REVIEW_*` 已初筛部分代表句。因此这些 ID **不是“从未看过”**；本批补的是有界逐 SOURCE、实际原页、主张蕴含与下游用途证据。

## 一、报告、指纹和 Primary 接受

| 互斥组 | 唯一治理报告与实算真 SHA-256 | 本组实质边界 |
| --- | --- | --- |
| A：6 ID | [商业/课程/合规](OTHER_REVIEW_WAVE18_A_SOURCE_CLAIM_AUDIT__20260926.md) `3354e37427e48881f32890cf9b6a1e61bd6e25ac4600661d6d4c786ba67db4c3` | 6/6 MD、17 个去重 SOURCE；内部定义、公开公司整理卡与 E0 合成案例、课程计数、部分可读官方合规入口分离。 |
| B：6 ID | [投资图/第二大脑/岗位套件](OTHER_REVIEW_WAVE18_B_SOURCE_CLAIM_AUDIT__20260926.md) `0dc05fa533187814352cafa112350b9c4be3564a5dc07077ec43e62356b2d782` | 6/6 MD、6 个去重 SOURCE；Forte Labs 第一方公开方法原页与 PAISHU 适配分开，缺上游方案、效果测量与再用许可。 |
| C：6 ID | [数据/知识协议/检索](OTHER_REVIEW_WAVE18_C_SOURCE_CLAIM_AUDIT__20260926.md) `1baa79dc32d325f35fa4d9b63a8ab0c30f1cfaf0cefb097cf0c3d7e301876d64` | 6/6 MD、6 个去重 SOURCE；旧读取路径、当前规范快照、实际授权/服务健康和外部 Skill 权利分开。 |

Primary 从磁盘独立重算：三报告逐 ID 各 6，组间完整 ID 交集 0，并集 18；18/18 正式 MD 路径和真 SHA 对冻结简报、r08 一致。51 次 ID–SOURCE 关联按 `asset_path#source_id` 去重为 29 个对象，29/29 真 SHA、路径对资产与全局 SOURCE_INDEX 一致；同名 SOURCE ID 未跨资产误合并。三组共享来源仅发生在各自组内。18 项外层仍为 `review/internal/pending_review/last_verified_at=null`，到期只代表待复核。

验收修订：B 初稿把两项潜在下游误用写得像正式 MD 直接断言；Primary 在原报告中明确“误用命题”身份，并保留对实际文本/第一方原页的窄判定。C 初稿把“集合名匹配且服务健康、卡已发布”的复合命题列 `partial/qualified`，同时承认健康/发布未核；Primary 改为 `partial/hold`，单独允许带限定引用注册集合名。B/C 上表 SHA 是修订后真值，初稿 SHA 不作验收证据。A 报告的 `partial/hold`、`insufficient/hold`、`refuted/exclude` 等判定与用途对齐；三报告没有用结构/文件哈希通过来激活知识。

## 二、逐 ID 可采范围与待补门

下表以冻结简报的 A/B/C 编号指向完整 ID、正式路径、真 SHA 与 C/E 行号。`现存` 指本轮可读的登记材料或另读一方原页；`缺` 指所需上游未取到或未覆盖，不能从未检出直接判虚假。所有 `qualified` 只是本地审阅表达，不授予 `active` 检索或 Provider 外送。

| ID | 原件/来源层级与历史—现时边界 | 权利、敏感性及本轮使用处置 |
| --- | --- | --- |
| A1 | 现存用户定义原文；“业态”定义仅证 PAISHU 2026-08-05 口径，扩展分类条件未有独立测量。 | `internal`；作者方法可带归因 `qualified`，真实企业分类另证。 |
| A2 | 现存 12 条公司披露整理 JSON、12 条 E0 合成教学用例和内部 URL 登记；仅实读一份 Walmart SEC 10-K 窄段，另 11 份原发页未逐读。 | 公司原发内容权利未自动转授；合成用例若充真实案例 `refuted/exclude`，12/12 已验证说法不得沿用。 |
| A3 | 现存健康业态分类整理卡；CVS、Teladoc 原发披露和适用地区规则未读，医疗分类/效果不能从内部 JSON 推成现时事实。 | 涉健康与可识别数据，分类用途 `partial/hold`；保守不处理病历的内部规则 `qualified`，不等于法定合规。 |
| A4 | 现存 914 行清洗课程文本及 manifest；九处具体待补、十处含规则说明的标记是该历史版本计数，今日业务缺口未确认。 | 内部课件 `qualified`；真实案例、课程责任人和旧 `metadata.yml` 路径需重审。 |
| A5 | 现存同一课件；诊断乘法是课程方法，12 张问答缺独立增长/ROI 实测，卡内旧 `active/高置信度` 不覆盖外层 `review`。 | 内部方法可限定引用；整套卡现时效果及激活 `partial/hold`，案例授权待核。 |
| A6 | 现存自有方法原稿与 LICENSE；三份市场监管总局原页及抖音学习首页本轮可读，小红书/蒲公英部分动态入口报错或无正文。2026-07-17 旧“已复核”不等于当次七入口全可读。 | 法律/平台规则高风险；静态词表只能预筛 `qualified`，七入口现时完整性 `partial/hold`；第三方规则版权、具体产品与地区另核。 |
| B1 | 现存派生 `claim-ledger.jsonl`；所指上游三条本机 HTML 路径均缺，本轮未读行业报告原页、试点或回报记录。投资图是内部假设，非已实现资产。 | 健康/投资高风险，九领域等实证命题 `insufficient/hold`；收入、医疗和 ROI 不作事实或销售承诺，权利待补。 |
| B2 | 现存公开来源索引/manifest，另实读 Forte Labs 一方 PARA 原页；四类方法可窄归因作者，Codex/Obsidian/v2/旧目录映射是 PAISHU 历史设计。 | 原书/课程未取得，公开页面不授复制全文权；旧映射若作当前运行态 `misleading/exclude`。 |
| B3 | 现存二次概念核验稿和同字节 Markdown-first 规则快照，另实读 Forte Labs 渐进式总结原页；L1–L4 是 PAISHU 适配，不是作者原版层级。 | 可作限定方法归因；把四层称作者原版 `refuted/exclude`。本版 2026-09-24 生成而旧复审期 2026-09-17，日期安排待修。 |
| B4 | 现存旧质量报告及同资产来源清单；`source/kb/metadata.yml` 的“通过”是历史自检，不能证明当前三层、检索或版权通过。 | 原书完整笔记/权利未核；当时自检可注明历史用途，现时验收命题 `misleading/exclude`。 |
| B5 | 现存旧 RAG 卡，另实读 Forte 公开 CODE/PARA/渐进式总结原页；术语仅部分可归原作，PAISHU 场景是再组织，旧 v2/目录不是现况。 | 原书逐章覆盖及公开复制许可缺；旧当前化说法 `misleading/exclude`，全面覆盖/许可误用 `refuted/exclude`。 |
| B6 | 现存用户提供的《AI岗位提效套件》方案；“列 13 岗”仅证文案内容，`48×`、`5×`、`0遗漏`、续订率等缺分母、样本、测量；旧模型/Skill 名未逐一对当前注册。 | 可能涉及邮箱、合同、薪酬、客户资料，须内部控制；效率结果 `insufficient/hold`，安装、账号或现行能力不可由方案授予；作者许可不明。 |
| C1 | 现存内部 schema 理由；跨平台身份隔离是草案逻辑，真实官方接口、授权、数据样本均缺。 | `internal` 数据设计可限定引用；真实身份拼接/合规处理 `insufficient/hold`，先核同意、平台条款及样本。 |
| C2 | 现存旧 `source-reference.md`；“召回后回正式文件和 SOURCE”原则仍有现行标准佐证，`metadata.yml/source/kb` 是旧布局。 | 原则 `qualified`；旧路径若作新合同 `misleading/exclude`，正式卡仍 `review`。 |
| C3 | 现存项目 README 与 Markdown-first 标准同字节快照；三层/四索引可证当前项目规则，根 marker 只证 v4 目标集合名。 | 规范说明 `qualified`；“服务健康/卡已发布”复合命题 `partial/hold`，在线实际状态未由本批核。 |
| C4 | 现存外部 Skill 摄取 README 指纹清单；两个上游 Skill 原件、固定原发页和相邻 LICENSE 未读，历史哈希不能称本轮实算。 | 抽象提问框架 `qualified`；复制/改编/安装/分发权 `insufficient/hold`，未处理真实账号。 |
| C5 | 现存旧 `source-map.md` 和部分旧入口文件；旧导航可解释当时设计，未逐项映射当前 ID/四索引或核全库业绩。 | 历史导航 `qualified`；今日活动索引/“当前无实店业绩” `insufficient/hold`。 |
| C6 | 现存同一 source-map 与旧问答种子；“缺证不编造”是历史回答范式，旧路由未证明当前全部目标和业务缺口。 | 内部问法线索 `qualified`；当前检索命中/全库无业绩 `insufficient/hold`。 |

## 三、验证与后续边界

- 写前与报告修订后，Markdown-first 验证退出码 0：80 资产、853 SOURCE、782 正式 MD、320 索引、`errors=[]`；知识 Skill 闭环验证 `errors=[]`。它们只证明结构与本地合同。在线 G10、活动 80/80 对账及总控页更新由 Root 另行执行，本报告不预填其结果。
- 写前后 r08 JSON、全局 `SOURCE_INDEX.md`、`KNOWLEDGE_INDEX.md`、`VERSION_INDEX.md`、`TAG_INDEX.md`、根 `.paishu-knowledge-root.json` 真 SHA 分别维持 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、`f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`、`b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf`、`acdfd9d6ef34e086a87445f956aff91433fb6af0301e47786205241cf4e53c53`、`11a076817107de7efe4e00ebd46215914981c1ea6a63853412441c5e9386580f`、`fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`。18/18 正式 MD 与 29/29 登记 SOURCE 真 SHA 维持冻结前态。
- 本批只新增冻结简报、A/B/C 审计和本验收报告；正式 KB、已登记 SOURCE、资产/全局四索引、根 marker、r08、数据库、向量、Provider、Portable、Live、Current、状态及访问级别均未改。18 ID 继续 `review/internal`，无新增 active 或对外发布。
- 下一安全动作：逐组补上游原件与版本、第一方正文、当前适用性、作者/版权、敏感与业务证据；对明确误导的历史读法或旧模型/路径另立精确修订候选。后续正式知识/索引/状态/投影事务须重新冻结当时前态并通过独立授权与平台门。本批审计自身可验收；全库 658 项 review 的治理与发布闭环尚未达成。

<!-- PAISHU_META created_at=2026-09-26T14:16:21+08:00 updated_at=2026-09-26T14:18:04+08:00 last_verified_at=2026-09-26T14:18:04+08:00 authority_scope=project-governance-evidence source_hash=sha256:db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2 freshness_status=current supersedes=none superseded_by=none -->
