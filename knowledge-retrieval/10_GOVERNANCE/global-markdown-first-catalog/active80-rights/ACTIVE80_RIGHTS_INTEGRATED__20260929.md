# 80 份现行 internal 向量知识：来源权利与 Provider 处理边界集成审计

- 核验日：2026-09-29（Asia/Shanghai）；知识库负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`；`mutation_authority=false`。
- 本报告是权利**证据状态**审计，不是法律意见、历史 Provider 处理追认、版权清权证明或 80 份整文现时有效性批准。
- 冻结 r22：`FULL_CORPUS_DISPOSITION_LEDGER__r22__20260929.json`，真实 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`。
- 冻结正式向量发布清单：`knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json`，真实 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`。
- 冻结总控页仅作上游状态：`FULL_LIBRARY_CLOSURE_CONTROL__20260929.md`，B0 SHA-256 `cd3af6eef3795e2e81ce49291dfc9a9d5aa68f4815a43a174e1d17897444a1d6`；本批未修改它。

## 覆盖与可复核入口

| 分区 | 资产 / 完整 ID | ID 集合 SHA-256（升序、逐行 LF、末尾 LF） | 逐 ID 与逐 SOURCE 证据 |
| --- | ---: | --- | --- |
| [Part 0](ACTIVE80_RIGHTS_PART0__20260929.md) | 13 / 42 | `072ba67af7892c6b351109597499ce7144ff6a52b2c770ed6e8946580e1e71c6` | 报告真实 SHA-256 `cb503bf5dc5499a10acd5a32c2c1f1a02a1f187f2c32808d36b8b1f306894ace`；42 行完整 ID、56 行资产/source_id/真实 SHA。 |
| [Part 1](ACTIVE80_RIGHTS_PART1__20260929.md) | 16 / 38 | `64bb323d3327a6255b893878cfd4978b6dd519de4e39691c3a46a7a1ab15c385` | 报告真实 SHA-256 `a0a390d5f16d473ff90d614338323bd03d4103c4ccbe2fd57a85acd384a4e8e9`；38 行完整 ID、47 行资产/source_id/相对路径/真实 SHA。 |
| 合并 | **29 / 80** | `ba57da1906b5800a897fcb784e2912f3c7735b3334d51db0c3e764787e20f231` | 与 r22 的 `active_internal_published` 及 manifest 完整 ID 集合精确相等：无漏、无重、无额外。 |

两个分区依 `canonical_document` 的资产路径排序后互斥划分；原派工人工预估 41+39，经前态检查纠正为真实 **42+38**，分区边界未改变。逐 ID 结论不在此重复抄成另一份可能漂移的清单；以上两份字节指纹绑定的表格是本集成报告的组成部分。检索任一完整 ID，先在对应分区表定位其正式 MD、资产及 SOURCE 码，再打开同资产 `SOURCE_INDEX.md` 和登记源文件。

主审独立复算：80/80 现行 MD 真实 SHA 同时等于 r22 和 manifest；103/103 个 `(资产路径, source_id)` 登记来源实物 SHA 等于对应局部 SOURCE_INDEX，归并为 **99 个不同字节流**。其中 Part 1 的两个 ZK 资产各登记同四个字节流，不能算八份独立原作。SHA 一致证明字节和登记关系，不证明作者、许可、相似性或当前适用性。未读取 13 份 confidential 或 658 份 review 的正文，未向外部服务发送本地正文或附件。

## 四个独立权利问题

| 问题 | 本批证据结论 | 不能推断的事 |
| --- | --- | --- |
| 文件/作品权属 | 80 份逐 ID 分类见下表及分区报告；`owner=PAISHU` 是知识库治理责任字段。 | 不证明 PAISHU 是每个底层 PDF、图像、课件、方法或 ZIP 表达的权利人。 |
| PAISHU 对本系统向 Provider 传送的操作授权 | 历史对话有分阶段精确向量授权，manifest 记录目前 80 份内部发布；本轮**未**把每项阶段批准、当时内容 SHA、发送回执逐 ID 重新绑定。 | 不能把历史计划或现时 manifest 当成每一份当时字节已获精确批准的完整回执，也不能反过来推定底层第三方许可。 |
| 底层第三方作品的 Provider 处理/改编许可 | 对全篇/全部组件的明确许可链未在本批登记证据中建立；按作品与用途仍为 `unknown`。 | `internal`、已写向量、公开可访问、一份 PAISHU 自述 LICENSE 或来源指纹均不授予第三方处理许可。 |
| 对外再使用/分发许可 | 80 份均无足以对全篇放行的权利范围；本报告对新增外部分发判断一律 `hold`。 | `hold` 是未获本批放行，不是侵权或必须立即删除既有内部投影的认定。 |

| 整篇证据分类 | Part 0 | Part 1 | 合计 | 含义 |
| --- | ---: | ---: | ---: | --- |
| `owner_asserted_only` | 36 | 10 | **46** | 可追溯 PAISHU/用户整理或业务形成链，但独立权属与具体用途许可不足。 |
| `mixed_unknown` | 5 | 24 | **29** | 同一知识关联自作/派生/第三方组件，需拆件映射。 |
| `third_party_permission_unknown` | 1 | 4 | **5** | 第三方作品/作者线索明显，但相应处理、改编和再用许可未证。 |
| `explicit_self_authored` / `explicit_license_scope`（可覆盖整篇及本题用途） | 0 | 0 | **0** | 局部自作声明或局部 LICENSE 不足以整体升级。 |

以上为证据分级，**未知不等于违规**，也不取消已登记内部 active 状态。五项 `third_party_permission_unknown` 分属舒老师方法 1 项、WAIC 汇总 2 项、维特根斯坦讲解 1 项、FDE 原 PDF 1 项；精确 knowledge_id、MD SHA 和来源定位均在两分区逐 ID 表。`mixed_unknown` 中尤应拆查 AI 变现材料 PDF/ZIP 与 WebP、课程 227 页原课件和模块 C、88 ZIP 的派生矩阵、平台/法规网页及案例资料；可公开浏览不等于可复制到第三方 Provider。

## 次级治理导航发现（不改历史记录）

主审逐资产核 README：**27/29** 个入口仍把迁移候选期“review only”或 `not_authorized` 写得像当前选择；另外 2 个（`ecommerce-platform-matrix`、`ecommerce-compliance-reference`）已明确说明候选期记录只是历史。**29/29** 个 `GOVERNANCE.md` 仍保留原候选期 `not_authorized` 记录，这是应保存的历史证据，不应为了消除入口矛盾而覆盖。此发现与许可审计独立：导航旧句既不撤销现行 r22/manifest，也不授予作品权利。

## 精确候选行动，均未执行

1. 先针对五项明显第三方作品及 29 项混合材料建立“作品/组件—权利人—版本—实际使用片段—许可用途—期限地域—证据 SHA”矩阵；优先原 PDF、讲者/图像、原课程材料和 88 ZIP。找不到许可时记录未知与替代的原创重述候选，不修改已登记 SOURCE 原字节，也不凭相似文字直接升级权利状态。
2. 把历史阶段向量计划、PAISHU 批准文字、实际提交回执、当时 MD SHA、目标 Provider 与完整 ID 精确连成执行证据链。该链只核 PAISHU 对系统操作的授权，**不能替第三方权利人补签许可**；本批不追认历史传送。
3. 仅对 27 个未时态化 README 另立绑定路径与前态 SHA 的最小文字计划，说明现行 active 选择与旧候选阶段；保留 29 份历史 GOVERNANCE 原字节。本权利审计没有该文字修订的执行授权。
4. 如拟暂停、禁用、删除、重发或改写任何现行向量文档，或改变正式知识、访问级别、四索引、Provider/集合，须另核精确目标、即时前态、必要备份、A1/A2 与平台权限；本报告不执行这些动作，也不以证据缺口自动推导必须采取其中任何一项。

## 验收及剩余边界

- 两分区写后 Markdown-first 验证均为 80 资产、853 SOURCE、1148 正式 MD 版本、320 索引、`errors=[]`；知识流程闭环校验通过；知识架构 Skill 测试 20/20。主审独立的 80 MD + 103 来源真字节/局部 SOURCE_INDEX 比对为 0 错误。
- 既有 58 项第三方插页 review 风险信号和 1 项 SOURCE 权限差异没有因本批消失；本批没有把它们混进 80 项现行审计。在线 G10、数据库、Provider 处理和检索质量 **本批未重跑**；以前的 80/80 投影健康证据不是本轮权利许可证明。
- 仅新增/修订本目录三份治理证据；未改变正式知识、登记 SOURCE、四索引、status、access tier、`last_verified_at`、向量、数据库、集合、Provider、Portable、Live、Current 或对外发布状态。

<!-- PAISHU_META created_at=2026-09-29T14:50:23+08:00 updated_at=2026-09-29T14:50:23+08:00 last_verified_at=2026-09-29T14:50:23+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
