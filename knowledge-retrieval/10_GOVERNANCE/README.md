# 10 GOVERNANCE

Read When: Maintaining metadata schema, lifecycle rules, review logs, quality reports, or index policy for local knowledge bases.
Owner: PAISHU — sole accountable knowledge-base owner.
Update Trigger: Metadata fields, status taxonomy, review cadence, access level, or quality gate changes.
Validation: Governance rules remain aligned with `knowledge-retrieval/README.md` and project memory.

## Knowledge Items

| Path | Purpose | Read When |
|---|---|---|
| `paishu-content-execution-standards/` | PAISHU content production execution standards knowledge base, covering visual/file design rules and writing-style rules extracted from the two supplied AI instruction files. | Read before PAISHU Office / Creative content production, design rendering, content file QA, or future compilation into an installable knowledge skill. |
| `ai-skills-public-narrative-review/` | AI Skills 公众叙事审查资产，覆盖 Skill 系统文章、路由叙事、个人品牌事实边界与 public-facing 风险。 | 撰写或复用 PAISHU Skill/Skills Router 公众文章、演讲或内容稿前读取；不得作为 runtime 修改依据。 |
| `agent-and-skill-prompt-governance-review/` | Agent 与 Skill Prompt 治理审查资产，覆盖提示词压缩、多 Agent 团队、写作 Skill 转化和 Skills Matrix 融合边界。 | 设计或吸收 Agent/Skill prompt 系统前读取；不得直接创建 Agent、安装 Skill 或修改 Runtime。 |
| `audio-music-performance-prompt-review/` | 音频、音乐与表演类 Prompt 审查资产，覆盖 Stable Audio、主题曲、表演角色与直播主持 prompt 的平台事实和版权边界。 | 复用音频/音乐/表演类 prompt 前读取；不得直接生成音乐或复用歌词/声音素材。 |
| `high-stakes-anti-hallucination-prompt-review/` | 高风险领域防幻觉 Prompt 审查资产，覆盖金融、股票、法律、医疗等高责任输出的事实核验、免责声明和拒答边界。 | 设计高风险分析 prompt 前读取；不得替代专业意见或实时事实核验。 |
| `legal-tender-and-contract-prompt-boundary-review/` | 合同、投标与高风险写作 Prompt 边界审查资产，覆盖法律、投标、合同和高责任内容的事实/权限/人工复核门禁。 | 复用合同、投标或高风险文档 prompt 前读取；不得作为法律意见或正式投标事实来源。 |
| `prompt-optimization-methodology-review/` | Prompt 优化方法治理审查资产，覆盖 Prompt 药剂师、神经编译器、压缩、评估、升级和外部能力复现边界。 | 复用 prompt 优化/压缩/评估系统前读取；不得把旧 prompt 当成当前 Agent 或 Skill。 |
| `commercial-multimedia-skill-system-review/` | 商业内容与多媒体 Skill 系统审查资产，覆盖内容链路、Skill 边界、provider 适配和生成类能力待核验原则。 | 审查商业内容、海报、视频、课程包或多媒体 Skill 体系前读取；不得直接安装或覆盖现有 Skill。 |
| `knowledge-base-architecture/` | 知识库架构专题资产，覆盖分类存储、扁平召回、AI 读取协议、元数据治理、RAG/向量边界和 `.skill` 编译触发条件；已批准为 active 并作为 ID 83 进入默认检索。 | 判断知识库资料放哪、目录应扁平还是分层、AI 应如何读取、源资产与向量投影如何分权时读取；不得直接触发后续向量同步或 runtime 修改。 |
| `skill-architecture-patterns-review/` | Skill 架构模式审查资产，覆盖主控制器、参考附件、多文件结构、打包形态与 Portable-first 审查边界。 | 设计、审查或吸收外部 Skill 架构方法前读取；不得直接作为 runtime 修改依据。 |
| `skill-factory-lifecycle-review/` | Skill 工厂化生命周期审查资产，覆盖 intake、范围冻结、架构选择、验证门禁、交付边界与 promotion 前置条件。 | 创建、升级、吸收或审查 Skill 工厂化流程前读取；Runtime 修改必须另走 Portable-first 审批。 |
| `visual-generation-prompt-frameworks-review/` | 视觉生成 Prompt 框架治理审查资产，覆盖漫画分镜、视频转场、艺术风格引用、电影感绘画和小说转漫画工作流。 | 吸收视觉生成 prompt 系统、分镜系统或视频转场框架前读取；生成执行仍需当前图片/视频治理路径。 |
| `video-generation-prompt-platform-review/` | 视频生成 Prompt 平台审查资产，覆盖 Sora、Seedance、音乐视频、广告视频、首帧、双语 prompt 和平台事实核验。 | 复用视频生成 prompt 平台材料前读取；不得把旧平台能力声明当成当前事实。 |
| `../02_SOP/client-materials-intake/` | 客户素材与资料需求清单的结构化采集知识库，含 Word 来源、字段 schema、RAG 问答卡片和 SQLite 调用层。 | 新建客户素材需求、检查素材缺口、生成采集表或调用素材字段时。 |

<!-- PAISHU_META updated_at=2026-09-17T22:16:41+08:00 last_verified_at=unknown authority_scope=project source_hash=unknown freshness_status=current supersedes=none superseded_by=none -->
