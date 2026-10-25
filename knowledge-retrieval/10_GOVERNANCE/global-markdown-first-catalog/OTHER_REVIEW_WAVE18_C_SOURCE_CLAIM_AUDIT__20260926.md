# `review_other` Wave18 C1–C6 逐源与主张审计

- 核验日：2026-09-26（Asia/Shanghai）；模式：`verifying-information-sources` 的 `audit`；范围：冻结简报 C1–C6 六个完整 ID；`mutation_authority=false`。
- 冻结简报实算 SHA-256：`db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2`；r08 JSON 在简报中绑定的 SHA-256：`3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`。本报告只判断六卡的证据与下游使用，不改变 r08 的条目、状态或访问级别。
- 六卡均为 `review / pending_review / internal`，`last_verified_at=null`。`SOURCE` 字节和索引匹配仅证明本地材料一致，不能证明材料的上游真实性、版权、平台授权或当前适用性。下文的 `qualified` 仅允许内部审阅带限定的表述，**不代表知识卡已成为可检索的 active 事实**。C1.2、C3.2、C4.2、C5.2、C6.2 是检验可能下游误用的复合命题，不表示正式 MD 原文声称已具备相应权限、健康状态或完整覆盖。

## 读取与字节对账

路径以下均相对 `knowledge-retrieval/`。`MD` 为完整当前 `knowledge_id` 的正式文件；`S` 是本报告来源号，同一资产内的 SOURCE ID 才有唯一性。已读取表内 MD 的正文、相应 SOURCE 全文、资产 SOURCE/VERSION 索引，以及下文明确列出的当前项目规则或旧路径。没有把检索摘要当作原文。

| 冻结组 | 当前完整 ID |
| --- | --- |
| C1 | `KB-91-ECOMMERCE-METRICS-EVENT-SCHEMA-METRICS-EVENT-SCHEMA-2F00DB827210` |
| C2 | `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-02-AI-READING-PROTOCOL-38EAC8DABD17` |
| C3 | `KB-92-KNOWLEDGE-BASE-ARCHITECTURE-RAG-CARDS-F616B08FDF48` |
| C4 | `KB-93-PAI-ZONG-NB-V5-8-INTAKE-CLEAN-ROOM-INTAKE-LESSONS-EB1F5EE26EC4` |
| C5 | `KB-95-ECOMMERCE-OPERATIONS-HUB-KNOWLEDGE-INDEX-5E0FDABD345C` |
| C6 | `KB-95-ECOMMERCE-OPERATIONS-HUB-RAG-QA-SEEDS-5A48D2344189` |

| 组 | 正式 MD（读取行）与实算 SHA-256 | 已登记 SOURCE（读取行）与实算 SHA-256 | 来源性质 |
| --- | --- | --- | --- |
| C1 | `90-技术知识治理与派生系统/91-技术接口与数据契约/ecommerce-metrics-event-schema/10_知识文档_KB/metrics-event-schema-2f00db827210__20260917.md`（1–文末；重点 40–79、107–130、162–179）；`c256130feabeabe7511f688fae76a969c51387e2912c0ba58456861fe10f16ec` | S1 `00_知识源文件_SOURCE/SRC-20260917-001/schema-rationale.md`（1–8）；`7c8a00d05758d4ed84b2a2654ec338abe06a6047f8a92f84ccf7e013fd9dde12` | 项目内部依据说明，指向旧知识路径；不是平台原始 API、账号授权或事件数据。 |
| C2 | `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture/10_知识文档_KB/02-ai-reading-protocol-38eac8dabd17__20260917.md`（1–144）；`5c3ca015a00a3ea6a84ca9761c0291329e79f6c7083538b3f5f6e20de8b0c2ab` | S2 `00_知识源文件_SOURCE/SRC-20260917-001/source-reference.md`（1–31）；`6f947220489139af55a3200ef84e58728442250d3e164c71f2096aef1b2e7ee9` | 项目旧版来源说明，提炼旧本地合同；不是今天的新写入规范。 |
| C3 | `90-技术知识治理与派生系统/92-知识库与RAG治理/knowledge-base-architecture/10_知识文档_KB/rag-cards-f616b08fdf48__20260924.md`（1–74）；`378d4d4c7be48b38bcdd4541fad1f4a3835492f43390fd552250d3e49a242e36` | 共用 S2；S3 `00_知识源文件_SOURCE/SRC-20260924-001/README.md`（1–178）；`13da8d7d8a4507e3df669085ec70bef99fb0cbd5b6e42d7298d94479ce3ac658`；S4 同批 `markdown-first-knowledge-ingestion-standard.md`（1–307）；`ba93246b8ab1c24b8ffc1f4b3d1a84f61729a16f5aa08e63811a10d645b15551` | S3/S4 是已登记的项目规范快照；与本轮读到的 `knowledge-retrieval/README.md`、`docs/knowledge/markdown-first-knowledge-ingestion-standard.md` 分别同 SHA。S2 只作历史语境。 |
| C4 | `90-技术知识治理与派生系统/93-AgentSkill与Prompt治理/pai-zong-nb-v5-8-intake/10_知识文档_KB/clean-room-intake-lessons-eb1f5ee26ec4__20260917.md`（1–84）；`e765e7c6d5689891fcba46431659ce55ee48a585eceed5c3fd8f8505c59a760b` | S5 `00_知识源文件_SOURCE/SRC-20260917-001/README.md`（1–14）；`cff74c79d215aa50a5d40a492eb04d2b8670d5b8137d85fa1975699b61e0aac4` | provenance-only 清单，载有两条外部 Skill 文件哈希；不是原 Skill 正文或权利文件。 |
| C5 | `90-技术知识治理与派生系统/95-检索投影与上下文交付/ecommerce-operations-hub/10_知识文档_KB/knowledge-index-5e0fdabd345c__20260917.md`（1–89）；`6a85e65b1a7bbe4f79a3f64c822a438d87c7ba15f9669c7cc425c3078b46f934` | S6 `00_知识源文件_SOURCE/SRC-20260917-001/source-map.md`（1–33）；`a37b0aaaa6b2e66558beae44bf5cb1d013c940b97f7575350a2b0c59819f3706` | 项目内部导航关系图，列旧语义入口；不是被指向各资产的正文或真实经营数据。 |
| C6 | `90-技术知识治理与派生系统/95-检索投影与上下文交付/ecommerce-operations-hub/10_知识文档_KB/rag-qa-seeds-5a48d2344189__20260917.md`（1–147）；`d60775f2e1b646e92e201d1c2e07732b996c6199fa1b6882a5c2a1eefb67cdd4` | 共用 S6；SHA 同上 | 问法与路由种子；不能替代被指向知识、官方规则或业务样本。 |

每一项实算值与冻结简报、相应资产 `SOURCE_INDEX.md` 一致；六份 MD、八次来源关联、六个去重 `asset_path#source_id` SOURCE 对象（S1–S6）。`S3/S4` 的注册批次不是外部第三方原件；它们的强度在于项目规范内容和本轮同字节核对。C4 的 S5 对上游两个 Skill 的 `d5147f04141c21a0776e19a91ee58ae33745f06762fd0993687c64ebb7bee4f4` 与 `4f648b0ed3157277b98fd3e8366a9de56eacb70582405fb50da7988091cf89ee` 只是清单中的历史指纹；本轮未取得两个上游文件的当前字节、作者证明、相邻许可或固定原发页，不把这两个值称作本轮实算。

## 可核主张、证据和使用策略

| C | 从正式 MD 缩成的待核命题 | E：已读定位与蕴含范围 | 判定 / confidence / `use_policy` |
| --- | --- | --- | --- |
| C1.1 | 该卡定义跨平台身份和归因的**逻辑门槛**，默认平台隔离；在规则、授权及来源数据齐备前不填跨平台路径。 | E1：C1 MD 51–56、123–127、162–167；S1 3–8 明说当前无真实平台账户、API、数据表或埋点来源。它支持“这是一份内部设计约束”，不支持真实接口/授权已经就绪。 | `supported` / high / `qualified`：内部架构约束可引用，并标注草案、`review`。 |
| C1.2 | 此逻辑 schema 已可用于真实用户跨平台身份拼接、订单归因或合规处理。 | E2：C1 MD 169–179 的官方来源、权限与映射项均为【待补充】/`not-configured`；S1 6–8 明示无真实接入。没有用户同意、平台规则和样本。 | `insufficient` / `not_assessed` / `hold`：不能执行真实身份映射或以卡片证明合法性。 |
| C2.1 | “先召回候选，再回到具体知识文件与 SOURCE，不以向量片段定论”是仍适用的读取原则。 | E3：C2 MD 50–56、60–72、108–125；S2 23–29 是其旧来源说明；当前项目标准 S4 259–274 也要求四索引、正式文档和登记来源的回查。 | `supported` / high / `qualified`：仅保留抽象的回源原则。 |
| C2.2 | C2 MD 67–70、90–116 所列 `metadata.yml`、`governance.md`、`kb/*.md`、`source/*` 是**新建知识资产今天的标准读取与写入路径**。 | E4：C2 MD 67–70、90–116 是旧布局；S2 25–27 明列旧合同。S4 56–86、209–274、293–305 规定新合同三层、四索引、frontmatter，并仅把旧布局作为可读历史证据。新卡 C3 MD 39–45、57–63 亦区分旧目录。 | `misleading` / high / `exclude`：该原句若当现行新资产操作协议，会把历史路径误作当前合同；需改写并复核后再用。 |
| C3.1 | 新卡说新建/实质更新资产用 SOURCE/KB/GOV 三层、四索引，事实回答回当前正式 MD 与登记来源。 | E5：C3 MD 35–45；S4 56–86、209–274、276–305；S4 与当前 `docs/knowledge/markdown-first-knowledge-ingestion-standard.md` 同字节。 | `supported` / high / `qualified`：可以作为当前项目规范的定位说明；该卡本身仍待 owner 适用性复核。 |
| C3.2 | 若将新卡的集合名匹配进一步说成服务当前健康、卡已发布。 | E6：C3 MD 47–49 自身区分登记名称和服务状态；S3 10–24 声明项目当前文本投影；本轮根 marker 的 `vector_projections[0]` 登记 `paishu-global-v4-siliconflow-qwen3-text06b`。本轮未查 localhost health、已发布向量清单或服务中实际文档。 | `partial` / medium / `hold`：复合命题不得使用；可单独带限定引用“本地注册的目标集合名”，但“健康/已发布”子主张为 `insufficient/hold`。 |
| C4.1 | 两张卡只提出外部记忆放置判断及新手 UX 摩擦验证的方法问题；假设例子并非指定产品实测。 | E7：C4 MD 43–67；S5 8–13 只登记来源标识/指纹和“abstract method signal only”；MD 52、65 明确是示例。 | `supported` / medium / `qualified`：可作内部待复核提问清单，不宣称产品事实或已经验证的 UX 缺陷。 |
| C4.2 | 已验证两个外部 Skill 的上游身份、许可，可复制其文本/代码、安装或对外打包。 | E8：S5 10–13 反而标注 `adjacent license absent; pinned upstream evidence absent`，并声明未保留正文；本轮无原件读取、上游权利链和许可。C4 MD 54、67 的旧 `source/README.md` 定位也只是历史引用。 | `insufficient` / `not_assessed` / `hold`：不得用本卡授予复制、改编、安装或分发权利。 |
| C5.1 | `knowledge-index` 列出 2026-07/09-17 旧电商语义入口与回答边界，作为历史导航可解释当时设计。 | E9：C5 MD 40–64；S6 18–33 是旧路径源图；`knowledge-retrieval/09_RAG_MATERIALS/ecommerce-operations-hub/` 和被抽查的旧 `kb/knowledge-index.md` 本轮存在。此存在性不证明全部目标已完成新 ID 映射。 | `partial` / medium / `qualified`：仅历史导航和当时设计可带日期引用。 |
| C5.2 | 表中旧相对路径、68–72 行的“已覆盖/当前无实店观测”可作为今日完整的活动检索清单和全库业绩盘点。 | E10：C5 MD 42–72、74–85 自称机械候选、`review`；S6 只列源目录；当前新合同 S4 263–274 要先查四索引和当前文档。未逐一核完 C5 全表目标、真实经营台账或 owner 接受。 | `insufficient` / `not_assessed` / `hold`：旧路径不得直接用于活动发布、完备率或全库无业绩证明。 |
| C6.1 | `rag-qa-seeds` 可把口语问题粗分到旧知识域，并对真实产品/业绩/生命周期给出“缺证时不编造”的历史回答范式。 | E11：C6 MD 38–116、118–130；S6 18–33；旧 `09_RAG_MATERIALS/ecommerce-operations-hub/kb/rag-qa-seeds.md` 本轮存在。 | `partial` / medium / `qualified`：只作内部问法线索与安全措辞；命中后必须另查正式当前知识与原件。 |
| C6.2 | C6 的每条路由今天都指向已接受的当前 ID，且整个电商库现在仍没有真实产品/店铺/业绩。 | E12：C6 MD 40–116 用旧 `02_SOP/`、`06_RESEARCH/`、`08_TECH_INTERFACES/` 等路径；S6 没有新 ID 对照或当前事实盘点。C6 139–143 也说明仍待接受。 | `insufficient` / `not_assessed` / `hold`：不能把旧问法种子当当前检索索引或全库缺证证明。 |

## 冲突、权利与未核范围

1. C1 的敏感层级是 `internal` 的数据契约设计；`user_key`、`order_id`、跨平台路径是字段定义，未见本六卡含真实个人记录。未核平台官方接口、隐私规则、用户授权、具体平台条款及真实事件样本；任何真实映射另需数据/法务/平台权限复核。
2. C2 与 C3 的差异是**版本和适用范围冲突**。C2 的回源原则可留，旧 `metadata.yml` 操作步骤不能被当作新合同；C3 的 S3/S4 是项目规范同字节快照，足以支持规范定位，但 `last_verified_at=null` 不得被快照 SHA 替代。C3 Card 4 的服务健康、向量覆盖未验。
3. C4 的卡没有复制外部 Skill 正文，这是降低复制风险的局部证据；不能反推原作者、许可或改编权已清楚。S5 中两个外部哈希未经本轮原件复算。若拟推广或安装，须取得原文件、上游固定出处、许可证/授权和 clean-room 相似性复核；在此之前维持内部 `hold`。
4. C5/C6 中许多旧路径本轮可见，说明“历史入口”并非纯虚构；本轮没有逐一遍历所有路由目标及其新 ID/四索引/真实数据。`source-map.md` 是关系清单，不能证明被指向资产内容、现时状态或全库不存在案例。C5/C6 的结构性“不编造”提示仍有参考价值，但不能替代当前检索或 owner 决策。
5. 来源独立性：S2/S3/S4 同属项目规范链，不能算三个独立外部证人；S6 与 C5/C6 的旧导航同源；S5 只是第三方来源记录的内部转述。本轮无外部网页原文、平台 API、外部 Skill 原件、真实业务账户或样本输入。未完成全句、全链接、全库或服务运行核验，也未触及其他 A/B/剩余 `review` ID。

## 下一安全动作

- C1：按指定平台与具体处理目的，收集官方接口与规则、授权/同意记录、数据字典和脱敏事件样本，再评估物理字段映射。
- C2/C3：由知识 Owner 审定一份**新合同读取协议**，明确旧卡历史定位和 C3 的当前规范定位；若将来修改正式 MD，须按新的源、ID、版本与四索引事务另行执行。
- C4：先补两个外部 Skill 的上游原件及权利链，再决定能否复用；此前仅保留抽象内部问题框架。
- C5/C6：把旧路由逐项映射到当前四索引的 `knowledge_id/current_file`，核实际目标、证据与当前业务缺口，才可重新写检索入口。本报告不给 `active`、公开/向量发布或整个知识库闭环结论。

<!-- PAISHU_META created_at=2026-09-26 updated_at=2026-09-26 last_verified_at=2026-09-26 authority_scope=project-governance-evidence source_hash=sha256:db036ca2dda7124a212800e7bbf5d624a0f3de9f2943f6c72bccc814375e84e2 freshness_status=current supersedes=none superseded_by=none -->
