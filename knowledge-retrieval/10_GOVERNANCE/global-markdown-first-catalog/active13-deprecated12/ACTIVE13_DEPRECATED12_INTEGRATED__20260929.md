# 现行 13 项 confidential 与 12 项 deprecated：互斥治理证据集成

- 核验时间：2026-09-29T15:58:32+08:00；知识库负责人：PAISHU；执行 Owner：CCO；模式：`REVIEW`，生命周期 Skill 为 `AUDIT/proposal-only`；`mutation_authority=false`。
- 本轮不作知识内容有效性、版权清权、隐私放行或删除决定。机密材料只核本机必要元数据/实物哈希，不在本报告复制机密正文、原消息、附件、私有路径或内容摘要。
- 冻结输入：r22 JSON 真 SHA-256 `1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；正式 80 项 internal 向量清单真 SHA-256 `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；Root 独占总控页写前 SHA-256 `ceda19a2f54557387d771b865b3d72397f9f6c778d5b7fc1297e84d35caa53c7`，本批未改总控。

## 精确覆盖与 Primary 独立验收

| 互斥分区 | 完整 ID / 来源关联 | 逐 ID 证据报告真实 SHA-256 | ID 集合 SHA-256（升序逐行 LF，含末尾 LF） |
| --- | ---: | --- | --- |
| [13 份 active/confidential 本机权利边界](ACTIVE13_CONFIDENTIAL_RIGHTS__20260929.md) | 13 / 18 | `16a359f3a602c391e75569535d7b660a17038b7d47ed3f02ca6719cdf124fdf5` | `39040e1a437c06383187e136ef520514d4295efa563505f7ee5a0e57b6deb3f9` |
| [12 份 deprecated 生命周期](DEPRECATED12_LIFECYCLE__20260929.md) | 12 / 45 | `78eef9b22aa3f100b2790c560feea9adf08d348bbf829552ca587fd94c5e1a7d` | `bc57fa1d21e34fbfde67ac1c571871073adefc7d411144b8f50e267add0d6faf` |
| **并集** | **25 / 63** | 两分区逐 ID 表为本集成组成部分，不另抄机密清单 | `73d8575ad38c498b4f59142d011c6b3e747aeb4b3519d2fc3a028827239c0f83` |

主审从两报告提取完整 ID，与 r22 精确筛出的两类集合比较：25/25 唯一、无重漏/额外；其中 **15 confidential**（13 active、2 deprecated）与 **10 internal**（均 deprecated）。主审独立重算 25/25 当前 MD 真 SHA，均与 r22 一致；63 次逐 ID 来源关联归并为 **59** 个 `(资产, source_id)` 登记对象，其真实 SHA 与局部 SOURCE_INDEX 均一致、0 缺失/漂移。13 个 confidential 的 18 次来源关联另与全局 SOURCE_INDEX 路径/指纹/访问级别一致。25/25 完整 ID 均被正式 internal 发布清单排除；这些对账只证明当前登记和投影选择，不证明权利或语义失效。

## 本轮实质发现

1. **13 项 active/confidential 的来源是间接引用链。**其登记 SOURCE 均为资产内引用页或提取包引用页；13 项均指向同一份本机历史导出包，原包不直接属于这 13 个资产已登记的 SOURCE 原件。原包只核顶层文件/ZIP 目录元数据，真 SHA-256 `d4934e221d26659b82dbfb7bec52f75b1a3533a4cab30f10504531eba29401d7`；没有打开消息正文或附件。此前日期批次覆盖其中 11 项；本批把相同来源/权利边界扩到余下 2 项。整包和引用页哈希不能补成逐消息/附件的作者、提交者权限、四用途许可或隐私放行。`owner=PAISHU` 仍仅是知识治理责任。13 项保持原 `active/confidential/local-only`，不进入 internal 向量，也不得由本报告扩大访问。
2. **12 项 deprecated 是不再作为现行知识选用，未证实整篇实质失效。**阶段 3/4/5 的历史处置台账分别记录弃用 **9/2/1** 项；主审独立核该计数。12 项现行前言均 `status/freshness_status=deprecated`，`effective_until=null`、`last_verified_at=null`，`review_due_at=2026-09-17`。逾期复核日不能代替到期或正式撤销文件。仅 2 项有单向 `superseded_by` 元数据，其中 1 项 confidential；它说明替代选择线索，不证明逐命题等效或原知识失效。历史收据保留正文/原件未改声明，不能被理解为 SOURCE 已可处置。
3. **机密与弃用是两条独立坐标。**2 项 `deprecated/confidential` 在子报告只列完整 ID、真哈希及最小受控补证，不开放私有正文或来源路径；`deprecated` 不降低其密级。另 10 项 `deprecated/internal` 的逐 ID 替代/撤销缺口和来源定位见生命周期子报告。未知不是侵权或自动删除依据。

## 只读处置与补证边界

- 13 项 confidential：后续若要评价原作、Provider 处理、改编或对外再用，先由有权负责人在本机隔离环境按精确 ID/引用编号核原始记录、附件（若有）、贡献者、隐私最小化和明示权利范围；未取到前维持 local-only，不把原包或正文送往外部服务。
- 12 项 deprecated：当前状态维持不变并保留历史证据。若要进一步标记“正式失效”或内容替代，须逐 ID 给出具体命题、适用范围、正式撤销/有效期或双向替代与现行来源的证据，不能凭日期最大、文字相似或历史弃用决策推断。没有保留期、legal hold 与处置授权，不提出删除/归档执行。
- 任何正式 KB/SOURCE/四索引、status/tier、数据库/向量/Provider、Portable/Live/Current 或外部发布更改，仍需另核精确目标、即时前态、权利/敏感级别、备份及 A1/A2/平台权限。本批没有实施。

## 写后只读验证

- Markdown-first 全库：`ok=true`，80 资产、853 SOURCE、1148 正式 MD 版本、320 索引、0 error；既有 58 项 review 插页风险信号和 1 项 SOURCE 访问级别差异仍在，不由本批消除。
- 知识 Skill 闭环：`ok=true`、`errors=[]`。这两项结构检查不代替来源权利、语义撤销或隐私核准。
- 在线 G10 只读审计（仅该命令取消本机终端 `HTTP_PROXY`/`HTTPS_PROXY`）：`ok=true`、Finding 0、Repair Plan 0、mutation 0、正式发布记录 80，证据摘要 `sha256:e3047c37f762582393a167e1af1bf676e3c75d1569fa6d6fe6acea622001c85f`。这证明现时登记/投影一致，不证明 25 项各自的权利或失效结论。

本轮只新增本目录三份治理证据。未修改正式知识、已登记源、四索引、访问级别、`last_verified_at`、数据库、向量、集合、Provider、Portable、Live、Current；未联网搜索 confidential 内容或外送本地正文。

<!-- PAISHU_META created_at=2026-09-29T15:58:32+08:00 updated_at=2026-09-29T15:59:27+08:00 last_verified_at=2026-09-29T15:59:27+08:00 authority_scope=project-governance-evidence source_hash=sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688 freshness_status=current supersedes=none superseded_by=none -->
