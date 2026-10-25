# 健康 559 逐 ID 证据覆盖 r22（2026-09-27）

本文件是同名 [r22 JSON](HEALTH_559_EVIDENCE_COVERAGE__r22__20260927.json) 的人读摘要；知识库唯一负责人 PAISHU，`mutation_authority=false`。JSON 真 SHA-256 为 `f81982e59a23aff85d2bb20d6d9c690f95f4fd096d5502a5b5832485e7e684bd`；[r21 前态](HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json)真 SHA-256 `61f5fb4fc83f4d8f238f452a5e7ad6093550739d8590e87be9fb67b66ffb3b66`，原字节不变。

## 增量、排重与处置

- 唯一有效的 [r02 五项选择](HEALTH_R21_NEXT05_SELECTION__r02__20260927.md)真 SHA `5b97ba00b75e82feca762d926c2315dae3f6d453557f786e236b85b7c4c0d383`。本轮只新增 **5 个**完整 ID 的有界来源/代表主张审计：`36FE4369C504`、`04E31FC3D018`、`0C140EAD54BF`、`21A89477CB99`、`0BC5298DBBEA`（均带 `KB-71-HEALTH-REPORT-` 前缀）；**仅这 5 个 record 改变，另 554 个深度相等**。五项仍为 `review/internal/hold`，正式知识正文、来源、四索引、状态和访问层未改。
- 原 r21 普通候选排除集为 319。全 559 条既有 evidence 复核另发现 [54 项旧专项台账](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.json)真 SHA `cd4dcd1d5518d19e5445eed45ac1672f3cf28914a03fa59b93dd46afbd346b67`、[阅读版](HEALTH_R21_LEGACY_SCOPED_54_RECONCILIATION__20260927.md)真 SHA `b41e04232e4427829583720a05aa74e87d193494826879ee8e7fe6029422266e`：其中 **53 项**有旧有界来源或主张专项，作为“旧证据补发现”只加入未来普通全新审计的派生排重基线，全部旧 record 不变，**不计本轮新审**；另 1 项 `08BCCBECF95A` 仅做过来源搜索，保持单独 hold，不加排除集。派生排除集因此 **319→377**（旧 53 + 新 5），普通全新来源/主张候选剩 **182/559**。377 不是全文可用或已正式激活数；旧专项缺的互补字段仍需另案核验。
- `representative_claim_checked=true` **205→208**，仅 3 个历史窄子主张有直接一方依据；`rights_checked=true` **343→348** 仅表示限制/缺口已审，**不是版权许可**；`first_party_version_checked=true` 仍 **15**，本轮历史 PDF 同版证成 **0/5**。`current_applicability_checked=true` 和 `owner_accepted=true` 仍均为 **0/559**。正式全库状态仍 **93 active / 658 review / 12 deprecated**，现有向量发布投影 **80**，不因本证据自动激活或发布。
- [A](HEALTH_R21_NEXT05_R02_A_SOURCE_CLAIM_AUDIT__20260927.md)、[B](HEALTH_R21_NEXT05_R02_B_SOURCE_CLAIM_AUDIT__20260927.md)、[C](HEALTH_R21_NEXT05_R02_C_SOURCE_CLAIM_AUDIT__20260927.md) 三份新报告真 SHA 依次为 `f9bead96557ffcf3093eda4ff97e945540bc7a6d7b167f266095531f605f3896`、`3cb896296808584979c10c01c84fdcf41ccbfad9fd102ef83a4e029c9003557c`、`d3c3d793d4baa37a5acd4ad9fb0dd854f67d569459e2efd1ff98d453a2e885cf`；[集成验收](HEALTH_R21_NEXT05_R02_INTEGRATED_ACCEPTANCE__20260927.md)真 SHA `47b98bb481daaa6b3b637a50739c5906d20929ad0455659df36b493f348a5c7d`。旧 15 项初选撞上 10 项既有专项，已标失效，其旧 A/B/C 不进入 r22 `input_reports`。

## 窄证据与剩余风险

清华全球产业研究院 2019 年发布、Blackmores FY2018 发行人财务数、国家统计局 2018 年人口比例各仅支持相应**旧时、窄范围**事实，不支持整篇报告正确、今日适用、投资/医疗结论或商业重发。国联 2021 年对 2025 年规模的预测未有原底表证成；西南证券 2018 年兽用疫苗预测不能作人用疗效依据。五份旧 PDF 原件缺失与今日可读的一方网页或 PDF 是两种来源身份；现存 SOURCE 为转写 MD，不可凭文本近似计算或声称旧 PDF 的 SHA、页数同版。部分转写页数与文件名、印刷页数不同，且 Blackmores 转写夹第三方引流页。五项均不授 `usable` 或外发权，精确风险和出处见 A/B/C。

独立读回：5 个目标变化、554 个非目标深度相等，旧 53 项亦深度相等；**559/559 正式 MD、567/567 SOURCE 关联、140/140 `input_reports`** 均以现时真实字节 SHA 对账。Markdown-first **80 资产/782 正式 MD/853 SOURCE/320 索引，0 error**（另有既存 `review_source_access_mismatches=1`，不纳入普通外网批）；知识 Skill **0 error**；在线只读 G10 **0 Finding/0 mutation**、80 发布投影、missing/enabled-extra/changed 均 0。Root 独占总控，本件不改总控、正式 KB、SOURCE、四索引、数据库、向量、集合、Provider、Portable、Live、Current，也不删除或外部发布。

<!-- PAISHU_META created_at=2026-09-27T02:56:16+08:00 updated_at=2026-09-27T02:57:40+08:00 last_verified_at=2026-09-27T02:57:40+08:00 authority_scope=project source_hash=sha256:f81982e59a23aff85d2bb20d6d9c690f95f4fd096d5502a5b5832485e7e684bd freshness_status=blocked-review supersedes=HEALTH_559_EVIDENCE_COVERAGE__r21__20260927.json superseded_by=none -->
