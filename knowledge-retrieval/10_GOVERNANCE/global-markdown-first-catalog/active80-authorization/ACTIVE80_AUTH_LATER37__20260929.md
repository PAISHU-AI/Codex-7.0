# 现行 internal 后续 37 份向量历史授权链证据审计

- 创建时间：2026-09-29T15:01:38+08:00；审计日期：2026-09-29（Asia/Shanghai）；责任身份：PAISHU；执行者：CCO 有界审计分区。
- 范围：当前 80 份 internal 清单减 2026-09-21 初始 43 份历史清单，且只读阶段 2–6 的计划、发布汇总、对账与收口证据。集合为 `paishu-global-v4-siliconflow-qwen3-text06b`，Provider 为 SiliconFlow，模型 `Qwen/Qwen3-Embedding-0.6B`，维度 768；这仅是记录中的发布配置，不是本轮新调用 Provider。
- 冻结前态：r22 全库台账 `sha256:1330fa477161ffe2d753200082136a917a2dbc1b62b272017525129818ad2688`；当前 80 清单 `sha256:178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90`；初始 43 清单 `sha256:f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4`。
- 集合核验：差集 37 个完整 knowledge_id，升序、LF 末尾换行 SHA-256 `81864889e74a60204bf4ab6c41b5df7ef7cc878206c52088b29a5fbb023e9e35`；阶段目标 9+8+9+9+2=37，互斥且与差集精确相等。阶段 3 机器回执中 8 个 target ID 与候选计划 8 个 target ID 的集合 SHA 均为 `7b5d7faf36de10f3e1d754444b905b077a6cb9794732870aae5fe74a17fe483b`。
- 现时 MD：按当前清单列明的 80 个 canonical_document 实际重算文件 SHA-256，80/80 与清单一致；本报告的 37 项是其子集。本轮不读取 confidential/review 正文，不外送本地文件。

## 审计尺度

`C2`–`C6` 是本会话历史中可见的 PAISHU 批准原话的**有限摘录**；项目目录内未找到同等独立、可哈希的签署批准文件，因此“批准人身份独立验证”均为 `partial`，不是本审计重新批准。阶段计划的 `plan_digest` 是治理绑定值，不能当成该 JSON 文件自身的 SHA-256。下表中的 `P`、`M`、`R`、`A`、`D` 均指下节列出的精确路径与真实文件 SHA-256。每行 ID 在对应计划/清单中是逐 ID 行；`R3` 有 ID 列表但无每 ID 提交 SHA，`R4`–`R6` 只有阶段汇总。下文 DBH 已独立补足本地数据库逐 ID revision SHA、时间和内部审计事件；阶段回执本身仍非逐 ID 交易行。现时清单 `M80` 的字节等值不倒推早期版本。

### 历史批准摘录与绑定

| 代号 | 本会话历史可见的 PAISHU 原话摘录 | 绑定 digest | 独立批准文件 |
|---|---|---|---|
| C2 | “授权执行向量计划…精确新增并启用计划内 9 份 internal 知识文档” | `7f85a4d9c84bd1dc1aa453754e01645219b00760f5c82e1150e437716ff3106a` | missing；只有对话可见 |
| C2r | “授权执行治理文字修正计划…更新同一 3 份文档的新 revision” | `6056ede1ec9ec862a46f319fc55e0ece7f0029e9529b1dc89adf87529373902e` | missing；只有对话可见 |
| C3 | “授权执行阶段 3 向量计划…精确新增并启用计划内 8 份 internal 知识文档” | `ee3ef099df70dd55bbe20352e866e5f74701ef1ef0017f95e33394d595cc89f4` | missing；只有对话可见 |
| C4 | “授权执行阶段 4 向量计划…精确新增并启用计划内 9 份 internal 知识文档” | `728ff291bce65e916270382fd73e38e51944d05e985d4f9ca0f66e8fd3c05f90` | missing；只有对话可见 |
| C5 | “授权执行阶段 5 向量计划…精确新增并启用计划内 9 份 internal 知识文档” | `7b6603f735378ad6a9a345d486d6e230de0f570b4b696a14fabae1a3ab5c257d` | missing；只有对话可见 |
| C6 | “批准执行阶段 6 向量计划…允许将计划内 2 份 internal 知识文档…发送至 SiliconFlow…精确新增” | `27eead5d0fd305f1a050dea29244ed90cce8835d2fe99cdf7c36c7f9f560fffa` | missing；只有对话可见 |

### 文件证据字典

路径均相对项目根；`G/` 展开为 `knowledge-retrieval/10_GOVERNANCE/global-markdown-first-catalog/`。文件 SHA-256 均为实际字节计算值，不是计划摘要。

| 代号 | 路径 | 文件 SHA-256 | 证据性质 |
|---|---|---|---|
| M80 | `knowledge-retrieval/10_GOVERNANCE/vector-publish-current-manifest.json` | `178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90` | 现时 80 个 ID、MD SHA、状态及集合清单；不证历史逐次提交 |
| M43 | `knowledge-retrieval/10_GOVERNANCE/vector-publish-markdown-first-kq4-manifest.json` | `f33fd0debdd7ce0c7f39226d73a5224aee01a4b920b815d5c7738f429c3da4e4` | 初始 43 个 ID |
| DBH | `docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md` | `62339e74c0fb9c07b94fafbb345a8e77de96af3849aac36efcc93058b861fb61` | 80 项本地数据库逐 ID revision SHA、时间及内部审计事件；非 SiliconFlow 回执 |
| P2 | `G/phase2-high-value-candidates/VECTOR_AUTHORIZATION_PLAN.json` | `b9f1baec96107b00555bab0e57e4ef7a7b3aaefc40e062cffc21cf59491693a2` | 9 个逐 ID 目标与首次 MD SHA，digest=C2 |
| M2 | `G/phase2-high-value-candidates/VECTOR_PUBLISH_MANIFEST.json` | `76f75b4deba8f770befb6a446373631c366f57aac0a14a777fa35977387f88ec` | 第一轮清单；字段 `provider_called=false`、`vector_changed=false`，**不是写入回执** |
| P2r | `G/phase2-high-value-candidates/VECTOR_GOVERNANCE_REPAIR_PLAN.json` | `367de97bd9d88f90a698d64bf5d30c511e4a97aa79bffb23e7a2d26f58ac7f6d` | 3 份治理文字修正计划 |
| R2r | `G/phase2-high-value-candidates/VECTOR_GOVERNANCE_REPAIR_RECEIPT.json` | `415be302ea37e6795fc6746b8c59845b31652b8d29480c14ea4f2439f2daee6a` | 3 个 ID 的修正后 SHA；`provider_called=false`、`vector_changed=false`，非向量逐 ID 提交日志 |
| M2r | `G/phase2-high-value-candidates/VECTOR_PUBLISH_MANIFEST_R02.json` | `ad6aa8ddaf19b30b09b27c03e749d20793835476a91a7c99de5eb9fc24dc9c45` | 9 个修正后最终 MD SHA，绑定 C2/C2r |
| A2 | `G/phase2-high-value-candidates/VECTOR_PARITY_AUDIT_R02.json` | `400dc71f8e6096e57fe2e84e8ee68a2b37809df6201f759d9de641f2642ecbe4` | 52/52 阶段全量对账、9/9 本阶段 present，非逐 ID 提交日志 |
| D2 | `docs/knowledge/evidence/phase2-vector-publish-closeout__20260923.md` | `70aeb8d89f7a06796aa9b89add3baa8a4210a476fa4407e3b89f8af9b769b0ba` | 9/9 发布与 3 份 revision 2 的历史收口叙述 |
| P3 | `G/phase3-governance/VECTOR_CANDIDATE_PLAN.json` | `37020facf65ab79a31096a18f912754094a964fa31d34ca1b63a35cda5f51cc5` | 8 个逐 ID SHA；其自身 digest 是 `0c14d65647cea3f74e0836ac1f87ade6350b4453fe63213685937c3b47fa386c`，**不等于 C3** |
| R3 | `G/phase3-governance/VECTOR_PUBLISH_RECEIPT.json` | `2b43ca3d9536fb419b4c582881fe4e27e77b1ca2e2619c6fc507d2e0e60ddb5b` | `approved_plan_digest=C3`、8 个 target ID、52→60 和零差异汇总；无逐 ID 提交 SHA |
| D3 | `docs/knowledge/evidence/phase3-vector-publish-closeout__20260923.md` | `978636db38f8ffc29f3b5a474792dbd46b5612d0277c85e913d9132b049fa92e` | C3 digest 与 8 个 revision 1 收口叙述；未见 C3 同 digest 的完整冻结计划文件 |
| P4 | `G/phase4-governance/VECTOR_AUTHORIZATION_PLAN.json` | `75b2343bf70978510ee4b022b5a94c1393970c53153818ed64626275cfacd17e` | 9 个逐 ID SHA，digest=C4 |
| R4 | `G/phase4-governance/VECTOR_PUBLISH_RECEIPT.json` | `a758948ad4a02b3ed76450ec143554a1c0b25f1f376b33bb4fac136652b4d46d` | `approved_plan_digest=C4`、60→69、零差异阶段汇总；无逐 ID target/提交 SHA |
| D4 | `docs/knowledge/evidence/phase4-vector-publish-closeout__20260923.md` | `c53198adf5e72b11424db13edc0d73d1cb37bc26192fd8eef82a3533f824d838` | 9 个 revision 1 收口叙述 |
| P5 | `G/phase5-governance/VECTOR_AUTHORIZATION_PLAN.json` | `8e3a966f7789d245e473165b3d9fbbfae7d7d1dc900dda5736cec6a4b87bca89` | 9 个逐 ID SHA，digest=C5 |
| R5 | `G/phase5-governance/VECTOR_PUBLISH_RECEIPT.json` | `48185eb87b4678a40c68f59686a33d513e56ea9f3e50461cdb95a144c4152afc` | `approved_plan_digest=C5`、69→78、零差异阶段汇总；无逐 ID target/提交 SHA |
| D5 | `docs/knowledge/evidence/phase5-vector-publish-closeout__20260924.md` | `600a1a012d4b281575d66a1aab4527907ed69ab2ac76fb8d01e8b8a93251d0a2` | 9 个 revision 1 收口叙述 |
| P6 | `G/phase6-governance/VECTOR_AUTHORIZATION_PLAN.json` | `1c67813d37bc59ab98722883ace31ce604b7d218930635975078a62a65190543` | 2 个逐 ID SHA，digest=C6 |
| R6 | `G/phase6-governance/VECTOR_PUBLISH_RECEIPT.json` | `2125e29a260ad8deccac739e5843cb86ffe8d2c6d6d51cd0469df503452c803b` | `approved_plan_digest=C6`、78→80、零差异阶段汇总；无逐 ID target/提交 SHA |
| D6 | `docs/knowledge/evidence/phase6-vector-publish-closeout__20260924.md` | `1f71bc8255b2a3d459aa93c351e3baa2989c4475618ce2088b8342f53cb0dc62` | 2 个 revision 1 收口叙述 |

### 37 项逐 ID 对账

下表“首次 SHA”来自对应 `P` 中该完整 ID 的目标行；“当前 SHA”来自 `M80` 中该 ID 的现时行且已对实际 MD 字节重算。各行另可按完整 ID 在 DBH 查到本地实际首次/后续 revision SHA 与时间。Provider/集合的阶段配置来自 `R`、`D`，现时 `internal/active/enabled` 已由 DBH 核定；本分区未登录 Provider 或自行查库。最后一列 `partial` 仅指独立批准签署文件、阶段 3 同 digest 冻结计划及 SiliconFlow 外部接收回执等未补缺口，不再表示本地数据库逐 ID 事件缺失。

| 完整 knowledge_id | 阶段批准/计划 | 首次计划 MD SHA-256 | 当时执行/启用证据 | 当前 MD SHA-256 与差异 | 逐 ID 授权链 |
|---|---|---|---|---|---|
| `KB-21-ACQUISITION-COPY-SCRIPT-COMPLETE-DOC-C102A68DC9B6` | C2 / P2 | `sha256:8f42e9d40c2e961cdd89a02a19c36376e42e888dc56331a0f91d135a4700ad2d` | D2+A2（9/9 汇总；M2 非回执） | `sha256:8f42e9d40c2e961cdd89a02a19c36376e42e888dc56331a0f91d135a4700ad2d`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-25-CLIENT-MATERIALS-INTAKE-CHECKLIST-SCHEMA-DE9060083FBF` | C2 / P2 | `sha256:aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9` | D2+A2（9/9 汇总；M2 非回执） | `sha256:aa1c5f2e4fb011e7af0233cfb33d70425001fef976f8f40d9e797bb0b789b7b9`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-00-METHODOLOGY-MAP-B8A61F79E146` | C4 / P4 | `sha256:24d4523f5df15c8ae2bf7c7de1a47346fdf656549c378a0a2b53b51a486ba5b9` | R4+D4（阶段汇总） | `sha256:24d4523f5df15c8ae2bf7c7de1a47346fdf656549c378a0a2b53b51a486ba5b9`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-01-CORE-CONCEPTS-FC4DDF6A0266` | C4 / P4 | `sha256:0377080cce014caeb317e918c47d1c555a3378090a7a14478d829a604adf7f7b` | R4+D4（阶段汇总） | `sha256:0377080cce014caeb317e918c47d1c555a3378090a7a14478d829a604adf7f7b`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-03-TOOLS-RESOURCE-CARD-SERVICE-SHEET-64B6B3186F22` | C5 / P5 | `sha256:5f009198a86344bc769a1eb180251b3565e008a5ab8e563828fdd0cc0b2722ea` | R5+D5（阶段汇总） | `sha256:5f009198a86344bc769a1eb180251b3565e008a5ab8e563828fdd0cc0b2722ea`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-AI-MONETIZATION-MINIMUM-LOOP-04-CONTENT-SALES-DIALOGUE-C37140100349` | C5 / P5 | `sha256:e6f87779826b13f49ce9953ec41954cd14614e5450482996604e43d783e3d731` | R5+D5（阶段汇总） | `sha256:e6f87779826b13f49ce9953ec41954cd14614e5450482996604e43d783e3d731`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-01-DEFINITION-AND-BOUNDARIES-0B03103FC7F1` | C3 / P3 | `sha256:3c5cbc5421c6440b2d6fb967f0e396093b5694a98fdd94b13e33078d9e7d6b21` | R3+D3（ID 集合+阶段汇总） | `sha256:3c5cbc5421c6440b2d6fb967f0e396093b5694a98fdd94b13e33078d9e7d6b21`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-02-ELEMENTS-AND-INDUSTRY-EXAMPLES-8A40283E3448` | C6 / P6 | `sha256:45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3` | R6+D6（阶段汇总） | `sha256:45396c707b9f63bff40f7c0dea29821b96ad9beef2e6fddfec2ff64b0fad86f3`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-BUSINESS-FORMAT-AND-VALUE-CHAIN-BOUNDARY-03-EVOLUTION-AND-NEW-FORMATS-B020F289412C` | C5 / P5 | `sha256:3ec160fe375ec08d2caeae0b9bf44ebf0ffbf6d4b1bc12dfc5af2ad62ff8d9b9` | R5+D5（阶段汇总） | `sha256:3ec160fe375ec08d2caeae0b9bf44ebf0ffbf6d4b1bc12dfc5af2ad62ff8d9b9`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-BUSINESS-FORMAT-STRATEGY-WORKBENCH-01-WORKBENCH-METHOD-25C7F0690F68` | C2 / P2 | `sha256:9266a1f09c8e700ebde96812d75f2da87becc4c84830e5f393a160b5436e0b96` | D2+A2（9/9 汇总；M2 非回执） | `sha256:159f163aff7e507b75cff47b34b18c4207a7936c7ab843ff149232ee483d564c`（M2r+R2r+M80；C2r，revision 2） | partial：首次+修正链可对，外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-01-PHILOSOPHY-OPERATION-9E005BDB5DC9` | C2 / P2 | `sha256:039e2215446b650674c09a9a0c82fa70f01889d5ad0a0b3420e49635a51f4b0a` | D2+A2（9/9 汇总；M2 非回执） | `sha256:039e2215446b650674c09a9a0c82fa70f01889d5ad0a0b3420e49635a51f4b0a`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-51-PAISHU-BUSINESS-METHODOLOGY-05-APPLICATION-PLAYBOOK-60262F8160E2` | C2 / P2 | `sha256:d85e6a15010c4efeb63a801bd2ade652ec1501f50b2e2031778434e840b69736` | D2+A2（9/9 汇总；M2 非回执） | `sha256:d85e6a15010c4efeb63a801bd2ade652ec1501f50b2e2031778434e840b69736`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-ARCHITECTURE-470A359B9597` | C3 / P3 | `sha256:c3a5d59d8c9dc1191dcb8be93cd4a676f248d5cebd0d4172417029f8bbd24bb6` | R3+D3（ID 集合+阶段汇总） | `sha256:c3a5d59d8c9dc1191dcb8be93cd4a676f248d5cebd0d4172417029f8bbd24bb6`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-COURSE-KNOWLEDGE-E93DA061578A` | C4 / P4 | `sha256:26836bdc890a5f124b0c34d32644fea774d770329b81ed4a94cb748b99b1ce3d` | R4+D4（阶段汇总） | `sha256:26836bdc890a5f124b0c34d32644fea774d770329b81ed4a94cb748b99b1ce3d`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-EXECUTION-PLAYBOOK-D60FAEE4BC54` | C2 / P2 | `sha256:aebe6df0cebadd18ca5ed66faf8d1ea08cc91167627a2505423ffb1b5b73389b` | D2+A2（9/9 汇总；M2 非回执） | `sha256:567754eaef4d8c9046cb13c4ae2da342a753f112f59b44cfa73f8d6dabf387a7`（M2r+R2r+M80；C2r，revision 2） | partial：首次+修正链可对，外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-GLOSSARY-D8389F43D982` | C5 / P5 | `sha256:68075c2459f8c5d1ea1535088708cbd45c52eb4beeafd7e8f83b5b5452598cc2` | R5+D5（阶段汇总） | `sha256:68075c2459f8c5d1ea1535088708cbd45c52eb4beeafd7e8f83b5b5452598cc2`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-KNOWLEDGE-MAP-278B745875F2` | C4 / P4 | `sha256:b91b224f8db8b934d4deed40027d4e1dbc425b3227e27e4f96d144208731ee6c` | R4+D4（阶段汇总） | `sha256:b91b224f8db8b934d4deed40027d4e1dbc425b3227e27e4f96d144208731ee6c`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-AI-CONTENT-ENGINEERING-COURSE-MODULE-C-AI-KNOWLEDGE-BASE-A20D204027D0` | C5 / P5 | `sha256:9d18d4e5d906f0b3cb2e235a113391749c2c2a10945d9f71f5b98a8079555176` | R5+D5（阶段汇总） | `sha256:9d18d4e5d906f0b3cb2e235a113391749c2c2a10945d9f71f5b98a8079555176`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-ECOMMERCE-SIMULATION-CASE-LIBRARY-CASE-LIBRARY-5335061A6696` | C3 / P3 | `sha256:6367c9fa2a235f0fb1ed4767d0d607e2924014fd9c8800efd382a77aa2b8ffa6` | R3+D3（ID 集合+阶段汇总） | `sha256:6367c9fa2a235f0fb1ed4767d0d607e2924014fd9c8800efd382a77aa2b8ffa6`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-52-PERSONAL-OPERATING-GROWTH-COURSE-KNOWLEDGE-MAP-97437483D02C` | C3 / P3 | `sha256:384f267b2aa0d53f0c7c67005932c192ba45ab50ebb5bb03921f8df763d3348a` | R3+D3（ID 集合+阶段汇总） | `sha256:384f267b2aa0d53f0c7c67005932c192ba45ab50ebb5bb03921f8df763d3348a`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-65-AIGC-VISUAL-PRODUCTION-TROUBLESHOOTING-B8C8AAABA7B0` | C2 / P2 | `sha256:df5b9005fc4161e1c059e22f7ea0f1c948d025b4a4b614117d4b0ec5fc042675` | D2+A2（9/9 汇总；M2 非回执） | `sha256:df5b9005fc4161e1c059e22f7ea0f1c948d025b4a4b614117d4b0ec5fc042675`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-65-AIGC-VISUAL-PRODUCTION-WORKFLOW-F5E64927E56A` | C2 / P2 | `sha256:98908d3b68a32e81e1defb8f3c56293ac30e1cf82a23d6f6abfb1e97a15a9c3a` | D2+A2（9/9 汇总；M2 非回执） | `sha256:98908d3b68a32e81e1defb8f3c56293ac30e1cf82a23d6f6abfb1e97a15a9c3a`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-65-ECOMMERCE-SIX-BLADES-ECOMMERCE-SIX-BLADES-SPEC-40B4F9577FA6` | C2 / P2 | `sha256:0ceb9d22c08168a8076a18be832a1207a2078f63f4f8ed0681889ad97e31e39f` | D2+A2（9/9 汇总；M2 非回执） | `sha256:2a00046454dd47541bccb6644854a12133c40793cb2bd50b1f83d98c6d8aa2ec`（M2r+R2r+M80；C2r，revision 2） | partial：首次+修正链可对，外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-65-ECOMMERCE-SIX-BLADES-PIPELINE-CONTRACT-52A96378AFEA` | C4 / P4 | `sha256:41232a00e0a41affd93c9bebdc910e1777d49894cb2b74f65ec8c1cb62b2f479` | R4+D4（阶段汇总） | `sha256:41232a00e0a41affd93c9bebdc910e1777d49894cb2b74f65ec8c1cb62b2f479`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-65-ECOMMERCE-SIX-BLADES-SOURCE-ATTRIBUTION-AB50F3ADFBE1` | C3 / P3 | `sha256:ea10c7e8f46e32b70d6fe03c804ed5b94c2ca3ec05dd0a643acb8dd759a703b6` | R3+D3（ID 集合+阶段汇总） | `sha256:ea10c7e8f46e32b70d6fe03c804ed5b94c2ca3ec05dd0a643acb8dd759a703b6`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-71-DAHHEALTH-BUSINESS-FORMAT-AI-CAPABILITY-MAP-20260809-DOC-C8342E1A1AC9` | C4 / P4 | `sha256:94fb12c5744c43c8a482f04c270c9567c16cd4f44c1f42d1a9a2b5d8c312f891` | R4+D4（阶段汇总） | `sha256:94fb12c5744c43c8a482f04c270c9567c16cd4f44c1f42d1a9a2b5d8c312f891`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-71-ECOMMERCE-PLATFORM-MATRIX-03-CROSS-PLATFORM-OPERATING-MODEL-15BCDB3FA28E` | C4 / P4 | `sha256:a4f1894fff0221fef0cb062112eb38e3482c29522261d38ba7b5978872ec9174` | R4+D4（阶段汇总） | `sha256:a4f1894fff0221fef0cb062112eb38e3482c29522261d38ba7b5978872ec9174`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-71-WAIC-2026-AI-INDUSTRY-TRENDS-04-VERIFICATION-CHECKLIST-4E504FEF7276` | C6 / P6 | `sha256:38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c` | R6+D6（阶段汇总） | `sha256:38b1272ef36c35625d38473d5f3ec430fb6da4bfb197b3b43fe1f5e8d7a9054c`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-00-METHODOLOGY-MAP-5BCBEA376373` | C5 / P5 | `sha256:f1bf21c184267420f6936fcc1907661805011fcd6ee465cc48ad47f74acdebd3` | R5+D5（阶段汇总） | `sha256:f1bf21c184267420f6936fcc1907661805011fcd6ee465cc48ad47f74acdebd3`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-BUILDING-SECOND-BRAIN-METHODOLOGY-02-CODE-WORKFLOW-SOP-52758F7CE847` | C3 / P3 | `sha256:ff9ec996edd697828b8d8018aa35de2fd072c26683d62215d53cbb4b29dfbcb7` | R3+D3（ID 集合+阶段汇总） | `sha256:ff9ec996edd697828b8d8018aa35de2fd072c26683d62215d53cbb4b29dfbcb7`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-WITTGENSTEIN-WRITING-APPLICATION-METHOD-MAP-79EDA5A12F9E` | C5 / P5 | `sha256:39f39267a660ced5a7753544c172d89bb87e3f7af78c025ceed658484fb2cbc9` | R5+D5（阶段汇总） | `sha256:39f39267a660ced5a7753544c172d89bb87e3f7af78c025ceed658484fb2cbc9`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-ZK-SKILLS-METHODS-20260809-06-TOOLS-INTEGRATION-BOUNDARIES-0FA6C4B0147D` | C5 / P5 | `sha256:875f0c25875cc31e5be820b8646051b4d83bbc822e67b11c856f4915219e9b17` | R5+D5（阶段汇总） | `sha256:875f0c25875cc31e5be820b8646051b4d83bbc822e67b11c856f4915219e9b17`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-ZK-SKILLS-METHODS-20260809-07-AGENT-WORKFLOW-META-CA1DD022C071` | C3 / P3 | `sha256:7057f7d20bb9624cb8a0135a4cded52db7235108c0dd3dd1d867a53a776926f4` | R3+D3（ID 集合+阶段汇总） | `sha256:7057f7d20bb9624cb8a0135a4cded52db7235108c0dd3dd1d867a53a776926f4`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-72-ZK-SKILLS-METHODS-20260809-09-SAFETY-BOUNDARIES-BF08A1C91491` | C4 / P4 | `sha256:2a586a0554c326f1ab0c8b5ff27d35a0347b69922aa7310a0d250ce7d6d54ca1` | R4+D4（阶段汇总） | `sha256:2a586a0554c326f1ab0c8b5ff27d35a0347b69922aa7310a0d250ce7d6d54ca1`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-74-FDE-INDUSTRY-OBSERVATION-PRACTICE-2026-DOC-AF120C13B611` | C4 / P4 | `sha256:2b18d7e66097ded23d53ad3895b5daa00de9de3face61a5c8a63bace70cd48be` | R4+D4（阶段汇总） | `sha256:2b18d7e66097ded23d53ad3895b5daa00de9de3face61a5c8a63bace70cd48be`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-83-ZK-SKILLS-INTAKE-20260809-LICENSE-AND-RIGHTS-MATRIX-2EB533286B68` | C3 / P3 | `sha256:7690ed708b849af504d16bdded914b0ad4175dd5359646b9ac774de1b1d5160d` | R3+D3（ID 集合+阶段汇总） | `sha256:7690ed708b849af504d16bdded914b0ad4175dd5359646b9ac774de1b1d5160d`（M80；同首次） | partial：授权 digest 与 P3 不同；外部 Provider 接收回执缺；DBH 内部事件已证 |
| `KB-83-ZK-SKILLS-INTAKE-20260809-RISK-AND-DISPOSITION-MATRIX-25768AEF04E2` | C5 / P5 | `sha256:ce7b6e8ce714ea73b83ee423c2e57be527c000e3c4712219ce3434aab4f29144` | R5+D5（阶段汇总） | `sha256:ce7b6e8ce714ea73b83ee423c2e57be527c000e3c4712219ce3434aab4f29144`（M80；同首次） | partial：外部 Provider 接收回执缺；DBH 内部事件已证 |

## DBH 补充：本地逐 ID 修订/事件已核

[Root 只读 DBH 证据](../../../../docs/knowledge/evidence/ACTIVE80_DB_HISTORY_READONLY__20260929.md) 真 SHA-256 `62339e74c0fb9c07b94fafbb345a8e77de96af3849aac36efcc93058b861fb61`。Root 在 PostgreSQL `SET TRANSACTION READ ONLY` 下只查限定 80 项元数据，随后 `ROLLBACK`；未取正文、embedding、凭据。本分区 **37/37** 完整 ID 在 DBH 均有 `document.ingested` 与匹配 revision，合计 **40** 条内部 revision/event（34 项一版、3 项两版）；三项两版正是阶段 2 治理文字修正。DBH 的首次/修正 SHA 与本表 P2/M2r 逐 ID 可对；其余 34 项 DB 当前 SHA 与计划、M80 相等。故原表“逐 ID 向量提交缺”现限定为**SiliconFlow 外部接收回执未见**，不再声称本地逐 ID 事件缺失。DBH 不是签署批准、第三方许可或外部 Provider 接收记录。

## 结论与不可跨越的缺口

1. 37/37 项被互斥阶段目标覆盖，计划首发 SHA 与当前 MD 相同 34 项；其余 3 项恰是阶段 2 治理说明 revision 2，`P2` 首发 SHA → `R2r/M2r` 修正 SHA → `M80` 当前 SHA 可连通，不能把这 3 项报成无解释漂移。
2. 阶段 2 的 `M2` 是准备清单（`provider_called=false`）；`D2+A2`、阶段 3 的 `R3` 与阶段 4–6 的 `R4–R6` 均不是逐 ID 外部 Provider 回执。DBH 独立补足 37/37 本地数据库修订和内部审计事件；**汇总收据、本地 DB 事件与 SiliconFlow 独立接收回执是三个不同证据层**。
3. 阶段 3 的 `P3.plan_digest=0c14...`，而 `C3/R3/D3` 绑定 `ee3e...`。尽管 8 个 ID 集合完全相同、`P3` SHA 与 `M80` 一致，在当前项目文件内未定位 `ee3e...` 的完整逐目标冻结计划，故阶段 3 的计划绑定仍是 `partial`，不得把候选 digest 直接改写成批准 digest。
4. `M80` 能证明现时本地清单与 MD 字节一致；DBH 进一步证明现时数据库 37/37 `active/internal/enabled`、当前 content_hash 对清单一致及内部历史版本。两者均不能单独证明 SiliconFlow 实收每份完整正文或原始作品权利链。
5. 最小后续动作：如需外部处理级审计，寻找独立 Provider 请求/接收证据并按完整 ID、DBH 版本 SHA/时间、原用户批准及计划 digest 对齐；另定位阶段 3 `ee3e...` 完整冻结计划或保留其缺口。若外部系统未保存回执，明确标外部证据不可得，**不重发向量、不改写旧回执**。逐作品权利范围另核；本报告不授予发布或清权。
6. 本报告为有界只读治理证据，`mutation_authority=false`。未改正式 KB、登记 SOURCE、四索引、状态、访问级别、向量、数据库、Provider、Portable、Live 或 Current。

<!-- PAISHU_META updated_at=2026-09-29T15:11:38+08:00 last_verified_at=2026-09-29T15:11:38+08:00 authority_scope=project-evidence source_hash=sha256:178ec10227e211b16d566eef11669d03af81b4b4271a7a264a728d9419f09c90 freshness_status=current supersedes=none superseded_by=none -->
