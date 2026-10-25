# `review_other` 下一组逐源审计：三 ID 冻结选择简报

- 核对日：2026-09-26（Asia/Shanghai）；Owner：`paishu-cio-agent`；状态：待 Root 独立核收；`mutation_authority=false`。文件名中的 `Wave36` 是后续批次导航名，不表示本次找到了 18 个新 ID，也不表示已有 36 项已激活。
- 冻结导航：`FULL_CORPUS_DISPOSITION_LEDGER__r08__20260925.json` 真 SHA-256 `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`；当前全局 `KNOWLEDGE_INDEX.md` 真 SHA-256 `b3dd439a799c6b0648177c2465d50b8b3632e78850c81e60b346533e55c285bf`，`SOURCE_INDEX.md` 真 SHA-256 `f5dfc0e8a77d764768a790fe8dfcabda56a6888bed0839c8c8c22588c1240a1e`。三者只作当前路径/状态/登记来源导航，不授权激活或外送。
- r08 的 `review_other` 共 99 个 ID：73 `internal`、25 `confidential`、1 `public`。从 73 个 `internal` 中排除前一 [OTHER_REVIEW_WAVE18](OTHER_REVIEW_WAVE18_ACCEPTANCE__20260926.md) 的 18 个，再按完整 ID 和资产所属专项排除已有逐源/原件/版权审计 52 个，剩余 **3 个**。未以未审满 18 为由补入已审 ID。三项在 r08 与全局 KNOWLEDGE_INDEX 都是 `review/pending_review/internal`，正式 `last_verified_at=null`。
- [52 项精确排重映射](OTHER_REVIEW_WAVE36_EXCLUSION_MAPPING__20260926.json)实算 SHA-256 `8ccacf1290fb7db9453bc40966e05dbf37652d9b7ebd371de718a950232bb2f4`，逐项列完整 ID、当前 MD 路径/SHA、唯一主专项报告/真 SHA、审计类别与当前字节关联证据，并机器核互斥。52 项中 30 项主报告直接含当前 MD SHA，15 项由源审报告加后续 review 修订收据衔接，1 项有候选审定记录，6 项的主报告逐完整 ID 绑定 r08 当前范围但未在正文打印当前 MD SHA；这 6 项的字节绑定质量低于前两类，后续复核不得把它们表述成“报告已直接复算当前 MD SHA”。52 份主报告均是有界来源/血缘/版次/权利核验，不是格式或代表句初筛；也都不等于全文事实和现时适用性通过。

## 逐 ID 冻结前态与待核主张

下表路径相对 `knowledge-retrieval/`；SHA-256 均从现存正式 MD 真字节实算，并与 r08 `current_document_sha256` 相同。每项目前只有审计候选身份，不代表其正文可靠或可发布。

| 编号 | 完整 `knowledge_id` | 当前正式 MD 路径 | 真 SHA-256 | 既有证据与本次待核主张 |
| --- | --- | --- | --- | --- |
| W36-1 | `KB-53-ECOMMERCE-OPERATIONS-FAQ` | `50-方法论与交付层/53-服务FAQ与学员支持/ecommerce-operations-faq/10_知识文档_KB/电商经营FAQ__20260917.md` | `8764b0c6fb7ea8b3c5810ada63731f02961ae0a5fe1c715a0e0d3c0bbdd8a57a` | `CURRENT_CLAIM_53`/商业时效矩阵已对七日无理由的代表句读过监管原页，不能称此 ID 从未核过；尚无本 FAQ 的逐 SOURCE 内容/版本/权利审计。优先核 `source-register.md` 对 Q1–Q17 的承载范围、真实商品与教学推演边界、Q11 指标口径及 Q14 七日无理由的适用条件。法律/平台规则高风险，不能仅因已有单句支持就放行整份 FAQ。 |
| W36-2 | `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-TERMINOLOGY-0BD3C39BDE57` | `70-外部知识与研究/72-专题研究与百科/building-second-brain-methodology/10_知识文档_KB/terminology-0bd3c39bde57__20260917.md` | `c06cea97b2d412877a84bca2fce0109b22c038e7682e18eb15c5f912312358eb` | `CURRENT_CLAIM_53`/AI 时效矩阵已指出 `paishu-global-v2` 是旧投影例子；前一 Wave18 的 B2–B5 审过同资产其它四 ID、Forte 一方概念原页与来源层级，但**未审本术语 ID**。核 CODE/PARA/渐进式总结与 PAISHU 自定义术语逐条归属，旧投影名不作为现时命令。 |
| W36-3 | `KB-83-ZK-SKILLS-INTAKE-20260809-DEDUP-AND-RELATIONSHIPS-B8E674FEF264` | `80-政策风险权利与敏感边界/83-版权许可隐私与授权/zk-skills-intake-20260809/10_知识文档_KB/dedup-and-relationships-b8e674fef264__20260917.md` | `8b0e8b2449b20fa6bd6a8034b84621d6955d6a1e3ae1e1f4add22a57af828398` | `ZK_SKILLS_SEVEN_ID_SOURCE_RIGHTS_AUDIT_BATCH49` 明确只审另一个 `zk-skills-methods-20260809` 资产内七个方法 ID；它复核了同一上游 88 ZIP 的来源/权利链，需作为邻接证据复用，但未逐项判本 83 号去重关系账本。核 D01… 字节级重复是否由所列 ZIP 成员真字节支持、`merge/delta/hold` 是当前结论还是历史建议；不得重复把 88 ZIP 的登记指纹当上游作者或许可证明。 |

## 七个登记 SOURCE 的真字节对账

三份正式 MD 共 7 次 ID–SOURCE 关联，按 `asset_path#source_id` 去重仍为 7 个不同登记对象。7/7 文件存在，实际 SHA 与各资产和全局 `SOURCE_INDEX.md` 的相对路径/指纹一致。以下来源路径相对各自资产根；登记对象不自动等于原发全文。

| ID | 资产内 SOURCE ID | 登记 SOURCE 相对路径 | 实算 SHA-256 | 材料性质 |
| --- | --- | --- | --- | --- |
| W36-1 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/source-register.md` | `f0c2ad04dcf556e40b0793205727fe279656b161acbfc0b17181388dd4329c72` | 内部来源登记/范围说明，不是全部监管、平台或真实经营原件。 |
| W36-2 | `SRC-20260917-001-01` | `00_知识源文件_SOURCE/SRC-20260917-001/public-source-index.md` | `b4fa5ddf0246e8972063fdbe1f6a06ef2ef757909e2a0efe0105d93addacb300` | Forte 公开链接索引和历史摘述，不是原书或网页正文。 |
| W36-2 | `SRC-20260917-001-02` | `00_知识源文件_SOURCE/SRC-20260917-001/source-manifest.yml` | `728edc993b5d63ce691b5784ebe75447ac34de5deddae3cdbd5d9009ea036c12` | 内部来源清单；与前一 Wave18 B2–B5 共用资产证据，不得重复算独立原发。 |
| W36-3 | `SRC-20260917-001-0001` | `00_知识源文件_SOURCE/SRC-20260917-001/00_INBOX/zk-skills-20260809/source-inventory.json` | `26ce43d2dd54078123871c7efd14f66a1246ff591a7200989b0c30997a82ac55` | 88 ZIP 派生登记表，非原 ZIP。 |
| W36-3 | `SRC-20260917-001-0002` | `00_知识源文件_SOURCE/SRC-20260917-001/06_RESEARCH/zk-skills-methods-20260809/source/source-index.md` | `83b5acdf86e2efe5d5f0d8b9ac926e77e48fd789f1c8ffbdb9d19a7c081583ef` | 方法方向的 PAISHU 二次整理。 |
| W36-3 | `SRC-20260917-001-0003` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/parser-quality-report.json` | `a2e06ed2727ebcc3c6f98572fcd6fbf995a684b525c4d1e09e8e62636409fc55` | 解析质量记录，不能单独证明成员字节重复。 |
| W36-3 | `SRC-20260917-001-0004` | `00_知识源文件_SOURCE/SRC-20260917-001/10_GOVERNANCE/zk-skills-intake-20260809/source/source-to-method-map.json` | `59ac8bd776bed2bc88c95144f99dafd59448a1dcf97c3bbc02c40e1a6ed49ae1` | 派生映射；需与具体 ZIP 成员真字节及权利链分开。 |

## 排重方法与暂停点

以 r08 的完整 `knowledge_id` 集合作为分母，逐个对当前全局 KNOWLEDGE_INDEX 的完整 ID、路径、`review/pending_review` 行；把前一 Wave18 的 18 个 ID 精确排除。对剩余 55 个按资产和完整 ID 查 `ACQUISITION_COPY_SCREENSHOT_FIDELITY_BATCH18`、`CLIENT_MATERIALS_DOCX_FIDELITY_BATCH20`、`VIDEO_PROMPT_TWO_DOCX_FIDELITY_BATCH23`、Batch26/29/32/35/38/39/40/45/46/47/48/49 与 Phase7 选题专项：对应已审 52 个 ID（1+1+1+4+3+3+8+6+2+1+8+2+5+7）。Wave18/36/48 健康组均属健康处置类，不在本 `review_other/internal` 分母；25 confidential 与 1 public 也不在本批。总数核算 `73 - 18 - 52 = 3`。

上述排重是**已有逐源专项的 ID 范围**排重，不抹去已有初筛/邻接证据。尤其 W36-1 的代表法规句和 W36-2 的旧 v2 例子此前已审；W36-3 与 Batch49 共享上游 ZIP 主题，故后续审计必须继承其版本/许可缺口，不重复宣称首次发现。三项都有当前登记 SOURCE，但其原发正文或完整权利链仍待具体主张核实。

Root 核收本简报前不派发、不生成逐项审计报告。若放行，三项可由单一 Owner 顺序核验或给互斥执行者各自唯一治理报告路径；所有执行者共用工作区，须保留其他人的编辑。后续也只允许新治理证据与只读来源核查；不改正式 KB、已登记 SOURCE、四索引、根 marker、r08、数据库、向量、Provider、Portable、Live、Current、状态、访问级别或删除文件。

<!-- PAISHU_META created_at=2026-09-26T14:23:03+08:00 updated_at=2026-09-26T14:28:16+08:00 last_verified_at=2026-09-26T14:28:16+08:00 authority_scope=project-governance-evidence source_hash=sha256:3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609 freshness_status=current supersedes=none superseded_by=none -->
