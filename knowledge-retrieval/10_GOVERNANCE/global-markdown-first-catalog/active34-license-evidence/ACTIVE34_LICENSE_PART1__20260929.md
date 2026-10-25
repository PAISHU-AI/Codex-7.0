# 现行 34 项作品权利证据增量｜Part 1（18 ID）

- 核验日：2026-09-29（Asia/Shanghai）；知识库负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 边界：只审下表 18 份 active/internal 知识关联的作品组件及明示许可。不是法律意见，不追认既有 SiliconFlow 处理，不批准新的改编、上传或对外分发；未知不等于侵权，也不触发自动停用。
- 冻结 r22 `FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json` SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 `vector-publish-current-manifest.json` SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；既有权利集成报告 SHA-256 `0e7bd92afcf3463bf4c827666ac2e87259bbe757137f503cf086f1d30f53dc9b`。逐来源路径、source_id 和完整指纹复用字节冻结的 [旧 Part 1](../active80-rights/ACTIVE80_RIGHTS_PART1__20260929.md)（SHA-256 `a0a390d5f16d473ff90d614338323bd03d4103c4ccbe2fd57a85acd384a4e8e9`），本报告不复制成第二份可能漂移的 SOURCE 清单。
- 下表 18 个完整 ID 的升序、逐行 LF、末尾 LF 集合 SHA-256：`e14922dad3976a7e1e89bff50c406cb3abb1f6ab13b98ebd53b1963fa6aa7a08`。已实算 18/18 现行 MD SHA 与 r22、manifest 的路径/状态/权限/指纹一致；23/23 个 `(资产路径, source_id)` 登记 SOURCE 的真实 SHA 与局部 `SOURCE_INDEX.md` 一致，合为 19 个不同字节流。字节一致不证明权属或许可。

## 作品组件与四种用途

资产码 `A09–A16`、来源码 `S25–S47` 与旧 Part 1 精确相同；下表 `C` 是本轮作品组件，不是新的知识 ID。`U` 表示本轮未见覆盖该**具体作品与用途**的许可；`H` 表示仅有历史 PAISHU 系统操作批准/发布记录线索，不能代替底层权利人许可。内部检索现状与“权利已清”分开记录。

| 组件 | 涉及资产 / 作品与可确认主体 | SOURCE 原作或派生边界 | 本地内部检索 | SiliconFlow 处理 | 改编/处理 | 对外分发 | 最小补证 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | A09 电商平台矩阵；多家平台官方页面，各页发布主体不同 | S25–S28 是 PAISHU 的页面核验记录，非各平台原网页许可或完整原作 | 已登记内部知识；逐平台作品权利 U | H；底层页面外送许可 U | 页面表达 U；事实重述另作范围核对 | U/hold | 按实际复用的页面/图片/段落定位发布主体、版本及许可，不用一个平台条款覆盖九家平台。 |
| C2 | A10 WAIC 2026 演讲整理 PDF；多位讲者和整理者，精确汇编权利主体未证 | S29 是 230 页第三方汇编 PDF，S30/S31 是来源说明及后续事实核验；不等于 WAIC 官方完整实录 | 现有内部提炼；汇编/讲稿权利 U | H；PDF/节选处理许可 U | 汇编表达、讲者原话、图表 U | U/hold | 取得汇编出品/作者、每个实际使用演讲或图表的权利范围、许可书及 PDF 精确版次/哈希；若仅引用会议事实，回到第一方逐条核验。 |
| C3 | A11 `Building a Second Brain`、CODE/PARA；Tiago Forte / Forte Labs，书籍出版方 Simon & Schuster | S32/S33 是公开资料索引/书目信息，S34 是概念核验；并非原书或博客许可副本 | PAISHU 方法摘要可保留事实定位；受保护表达 U | H；博客/书籍表达外送许可 U | Forte 文本、课程、图像 U | U/hold | 指定被复用的原书/博客版本与片段，取得其权利人对该用途的许可；只保留独立原创重述则需逐段比对与标源。 |
| C4 | A12 维特根斯坦写作应用；原作者、译者/编者、解说长文作者须分开 | S35 是中文讲解与引述型长文；未标可核译本、译者及引文定位 | 内部研究来源已登记；长文作者/引述权利 U | H；全文或引述处理许可 U | 中文译注/解说表达 U | U/hold | 逐引文绑定原作版本、译者、出版方、页码及许可或适用例外；确定 S35 作者/创作链。 |
| C5 | A13 `zk-skills-methods` 06/07/09；分别映射 ZK-001/034/036/051、ZK-013/018/032/039/054/065/067/070/071/075 及安全边界样本 | S36–S39 是 88 ZIP 的派生登记/方法映射，不是原 ZIP 的逐包上游授权；06/07 有明确 ZK 子集，09 是风险边界归纳 | 安全方法与来源指针已登记；各包权利 U | H；不能把 PAISHU 重署名 LICENSE 当第三方 Provider 许可 | 逐包文本/代码/脚本 U；原创安全原则须与复制表达分开 | U/hold | 对所用 ZK 编号逐一绑定原始上游仓库/作者/版本/许可证、ZIP 真哈希、实际借用片段；无精确版本时不借同名网上许可证放行。 |
| C6 | A14 FDE 报告；本地 PDF 首页标“腾讯研究院出品”，腾讯云社区公开摘要亦这样署名 | S41 是 83 页 PDF，S40 为逐页提取；PDF 内另有访谈/公开资料等组件，官方社区摘要不证明与本地 PDF 字节同版 | 本地研究现状已登记；授权链 U | H；整份 PDF 发往第三方的许可 U | PDF/图表/访谈表达 U | U/hold | 腾讯研究院或确切权利主体对 PDF 版本、节选、第三方处理、改编及再用的明示范围；核对 83 页本地版与公开版身份。 |
| C7 | A15 电商合规参考；官方法规文本与平台自制规则/页面分属不同主体 | S42/S43 是法规和平台规则的入口/核验记录，不是所有网页的统一授权；法规事实与平台表达须拆开 | 事实定位可供复核；网页/规则复制权利 U | H；网页/图文处理许可 U | 平台自制内容 U；法规文本的适用例外需另行专业判断 | U/hold | 精确列出实际借用条文/页面/图表、当前版本和发布者；拟复制平台表达时核其条款或取得许可。 |
| C8 | A16 88 ZIP 许可证/处置矩阵；原 ZIP 上游作者逐包不同 | S44–S47 与 C5 为**同四个字节流**的跨资产登记；本地矩阵中的 `PAISHU-Proprietary-v1.0` 是治理/重署名记录，不是逐包上游许可 | 风险矩阵内部可读，不能反推 88 包已清权 | H；原 ZIP 或派生表达 Provider 许可 U | 原 ZIP 改编/安装/商用 U | U/hold | 建立 88×作品版本×原作者×上游许可×实际引入范围矩阵；用户再授权声明与上游作品许可分别留证。 |

## 18 个完整 ID 对账

下表 SHA 是本轮从现行 MD 真字节实算，并与 r22 和 manifest 双向核符；`S` 来源码可到上述旧 Part 1 的来源表定位真实 source_id、相对路径与真 SHA。每行仍需通过对应 `C` 的作品/用途门，不能因为这张表为 active 就认定许可已清。

| 完整 knowledge_id | 组件 | MD SHA-256 | 登记来源码 | 权利结论 |
| --- | --- | --- | --- | --- |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-00-PLATFORM-MATRIX-8C30F2DCC120` | C1 | `10fc8f6bf53e2fbb903dfea70edc4c90d8ac84a444398accb560392f3ee008a3` | S25,S26,S27 | 多平台网页表达 U |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-01-WEIXIN-SHOP-VS-MICROCOMMERCE-CE466662D1B1` | C1 | `1958e7fbf2202958c180e38953e3f8adee453a4449a9f234e8ba3071d7bc2cf7` | S25,S28 | 微信小店资料表达 U |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-02-PLATFORM-ROLE-SCORECARD-3CDEAAB232ED` | C1 | `47fa74337ce67271a845667a0f1dffffed0d92608737b7ccc02a0c77cc558401` | S25,S26,S27 | 多平台网页表达 U |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E` | C1 | `a4f1894fff0221fef0cb062112eb38e3482c29522261d38ba7b5978872ec9174` | S25 | 平台事实与独立建模须分界 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-01-TREND-MAP-B1BF3C531F67` | C2 | `8b160b3c8b8dc7fc114fc979c8f73640d187c9c596e1e3d91dc0dde3a88e97b0` | S29,S30,S31 | 汇编/演讲 U |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276` | C2 | `38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c` | S29,S30 | 汇编/演讲 U |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373` | C3 | `f1bf21c184267420f6936fcc1907661805011fcd6ee465cc48ad47f74acdebd3` | S32,S33 | 方法事实与表达拆查 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-01-CORE-CONCEPTS-1BCCFF0BF261` | C3 | `77081550020a3f5c3c9ead3c917f4b4290299b853b849ecb9c4411e2dd8abd3d` | S32,S33,S34 | 方法事实与表达拆查 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847` | C3 | `ff9ec996edd697828b8d8018aa35de2fd072c26683d62215d53cbb4b29dfbcb7` | S32,S33 | 方法事实与表达拆查 |
| `KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E` | C4 | `39f39267a660ced5a7753544c172d89bb87e3f7af78c025ceed658484fb2cbc9` | S35 | 译注/讲解 U |
| `KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D` | C5 | `875f0c25875cc31e5be820b8646051b4d83bbc822e67b11c856f4915219e9b17` | S36,S37,S38,S39 | 4 包逐版 U |
| `KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071` | C5 | `7057f7d20bb9624cb8a0135a4cded52db7235108c0dd3dd1d867a53a776926f4` | S36,S37,S38,S39 | 10 包逐版 U |
| `KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491` | C5 | `2a586a0554c326f1ab0c8b5ff27d35a0347b69922aa7310a0d250ce7d6d54ca1` | S36,S37,S38,S39 | 风险样本逐版 U |
| `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611` | C6 | `2b18d7e66097ded23d53ad3895b5daa00de9de3face61a5c8a63bace70cd48be` | S40,S41 | PDF/访谈 U |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-COMPLIANCE-BOUNDARY-F16F22D2DDAE` | C7 | `70ca8dcf8cc594a3831cb9310033e611c509071c099962b8da3a8562a0c3e47c` | S42,S43 | 法规/平台表达分界 U |
| `KB-81-ECOMMERCE-COMPLIANCE-REFERENCE-PLATFORM-RULE-ENTRY-MAP-F1D496B77091` | C7 | `595ee0130282a0e6c6a07a6911c3eaf6e3ed4891b577f43e57ffe3b20c036227` | S42,S43 | 平台网页表达 U |
| `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` | C8 | `7690ed708b849af504d16bdded914b0ad4175dd5359646b9ac774de1b1d5160d` | S44,S45,S46,S47 | 88 包上游许可 U |
| `KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2` | C8 | `ce7b6e8ce714ea73b83ee423c2e57be527c000e3c4712219ce3434aab4f29144` | S44,S45,S46,S47 | 88 包上游许可 U |

## 新查第一方文本：只取能改变用途判断的窄证据

检索仅用公开标题/机构词；没有上传本地 PDF、ZIP、正式 MD 或 confidential 材料。`checked_at=2026-09-29`。下表网页是真实读取的第一方文本；它们能说明一般边界，**不自动证明某一登记 PDF/ZIP 与网页同版，也不是 PAISHU 已获许可的回执**。

| 证据 | 第一方 URL / 真实位置 | 明示内容及允许用途的窄结论 | 对本批的限制 |
| --- | --- | --- | --- |
| E1 | [Forte Labs Terms of Service](https://fortelabs.com/terms-of-service/)，`Intellectual Property`、`Authorized Use`；网页自标 2019-12-13 更新 | Forte Labs 保留其内容权利，服务访问不转移额外内容权利；条款还限制未经授权的内容自动抓取。**未见**授予 PAISHU 向 SiliconFlow 传送、复制原文、改编或分发的明确许可。 | 对 C3 仅把“公开方法页面可读”降为事实定位；不能把 CODE/PARA 概念写成原书/博客表达的授权。页面条款自身时间较早，正式交易/版权授权仍应向权利人核实。 |
| E2 | [Simon & Schuster 官方书页](https://www.simonandschuster.com/books/Building-a-Second-Brain/Tiago-Forte/9781982167387)，`About the Book`、`Product Details` | 指明 Tiago Forte 为作者、Simon Element/Simon Acumen 为出版方，2022-06-14、ISBN 9781982167387；书页有试读，不见本题四用途许可。 | C3 的作者/版本身份可定位；不等于本地知识文本取自该印次或已清权。 |
| E3 | [腾讯云开发者社区版权协议及知识产权说明](https://developer.cloud.tencent.com/developer/article/1006435)，第 1–6 条，页面修改于 2022-09-09 | 原创内容权利原则上归原作者；第 4 条只在**非商业、显著署名和原链、不改写**条件下描述社区外转载；改写/商业使用须另获作者授权，第 5 条另有禁止转载例外。这是有条件转载规则，不是 PDF、Provider 处理或改编的概括许可。 | 对 C6、C1 的腾讯社区内容，只能逐篇检查是否原创、是否禁止转载及真正作者；FDE 文章自称转载，不可把第 4 条直接外推到本地 PDF。 |
| E4 | [腾讯云 FDE 报告介绍](https://cloud.tencent.com/developer/article/2721424)，标题、报告介绍与文末转载说明；本轮可读页面显示“修改于 2026-09-24”，原发布日期未独立核定 | 官方社区页面把《前线共创，双向赋能：FDE 模式行业观察与实践》归于腾讯研究院，且写明“研究和客户交流参考”；这是报告身份线索，不是授予第三方模型处理/再分发的授权。 | 本地 S41 PDF 的第 1 页亦署腾讯研究院、实测 83 页，但官方介绍称 12 章而本地目录可见 10 章及附录；章节计数/版本关系未核成字节级同版，不能冒称官方 PDF 同一版本。 |
| E5 | [腾讯云账号协议](https://cloud.tencent.com/document/product/301/91174)，第 6.1 条，页面标更新/生效 2025-12-23 | 腾讯云网站技术文档等内容的知识产权未因浏览、登录或使用转移；该条要求复制、修改、传播等取得事先明确授权。 | 适用于协议覆盖的腾讯云网页/文档，不把它扩展成所有腾讯研究院报告、所有平台或全部法规文本的统一许可判断。 |
| E6 | [Penguin Classics 官方书页](https://www.penguinrandomhouse.com/books/803573/tractatus-logico-philosophicus-by-ludwig-wittgenstein-translated-by-alexander-booth-introduction-by-jan-zwicky/9780241484173/)，`Product Details` | 同一《逻辑哲学论》有 2025 年 Alexander Booth 译本和 Jan Zwicky 导言，说明原作、翻译、导言是不同可识别组件；此页不授本地中文长文使用许可。 | C4 未绑定此英译本，也不能由此确定 S35 引文实际所据译者。 |

WAIC 第一方大会渠道的公开会议报道只支持会议事实，未在本轮有界检索取得与本地 230 页汇编**同一字节/版次**的主办方授权。若外部搜索结果将同题 PDF 归给不同整理者，只算身份线索冲突，不把搜索摘要或二次转载当作者证明。88 ZIP 的名字可找到同名网络项目，但在原始上游 URL/commit/ZIP 哈希没有一一绑定前，不套用同名项目的许可证。以上均保留 `unknown`，不是否定权利存在。

## 下一安全动作与验收

1. 先由作品权利主体或可核合同/许可证明具体**版本、被许可人、地域期限、内部检索、第三方 Provider 处理、改编与外部分发**；C1/C7 逐平台，C2 逐汇编/讲者，C5/C8 逐 ZIP，不能按资产标签批量放行。合法例外需另由合格专业人员按具体片段和用途判断，本报告不作结论。
2. 本报告不改 18 份现行状态或历史投影；若后续拟改变 KB、SOURCE 登记、四索引、向量或 access tier，重新冻结精确目标/前态与计划，经过相应授权、备份和平台权限门。未补证前，仅对**新增对外用途**保持 `hold`。
3. 写后只读核验：18/18 MD+r22+manifest 对账、23/23 SOURCE 真字节+局部索引对账，0 不一致。`python3 -B scripts/validate_markdown_first_knowledge_assets.py --root knowledge-retrieval --format json` exit 0：80 资产、853 SOURCE、1148 正式 MD 版本、320 索引、`errors=[]`；既有 58 个第三方插页 review 信号与 1 个 SOURCE 权限差异仍在。`python3 -B scripts/validate_knowledge_skill_closed_loop.py` exit 0、`errors=[]`。本分区未执行数据库、Provider、在线 G10 或外部分发。

<!-- PAISHU_META created_at=2026-09-29T15:24:08+08:00 updated_at=2026-09-29T15:27:24+08:00 last_verified_at=2026-09-29T15:27:24+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
