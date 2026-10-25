# CHANGELOG

## v1.6.1 · 2026-06(v1.6 复检修复)
- 修 SKILL.md H1 大标题残留 v1.0(frontmatter/版本表早是 v1.6,标题自 v1.0 起从未同步)→ 统一 v1.6.1。
- 修 check_length 的 DEEP_REFS 分类错误:必读的 sag-architecture/traversal-protocol 被误放宽到 12000,按需的 architecture-templates/source-recency 反而没列入;编码规则与 length-discipline 文档规则冲突。改为 DEEP_REFS={kb-methodology, architecture-templates, source-recency-protocol},必读 ref 归 req-ref(≤6000)。
- 复检通过:四脚本编译/运行、schema 合法、打包产出可加载、9 类边各文件一致、9 份 references 齐、无其他版本残留。
## v1.6 · Source & Recency Edition · 2026-06
- 新增 `references/source-recency-protocol.md`:信源三级分级(一手/二手/三手)+ 时效分级(静态/时效敏感)+ freshness 状态机(fresh/aging/stale)+ 信源时效铁律 + 答案信源呈现 + 冲突信源处理。
- 新增 `references/architecture-templates.md`:8 组结构模板(树形/卡片/SOP/Q&A/实体目录/决策矩阵/时序/混合分域)+ genre→模板交叉映射 + 选模板流程;与 kb-genres 分工(genre=领域,模板=形状)。
- `validate_graph.py` 时效可计算:时效敏感节点缺 last_verified 或 >12 月(对今天算龄)→ P1 待复核。
- node-schema 增 source_tier / time_sensitive;E00 升「genre + 模板分组」双选型;E02 挂信源分级+时效;E05 接 freshness 状态机;spec/checklist 全对齐。
## v1.5 · Field-Tested Edition · 2026-06(实测闭环 + 修复)
- 实测:用本构建器 FORGE 出 `rag-knowledge-kb`(14 节点 / 19 边,覆盖 9 类边),三道自检全过、检索走查可复现。
- 修 check_length 下限校准:master 3000→2000、deep-ref 1500→1000——避免对「精简但完整」的产物 SKILL.md 误报偏短(实测产物 master 2836 即完整)。
- 新增 E03「footer 本地化铁律」:产物 reference 的 📍 footer 必须重写为产物本地目标,严禁照搬构建器内部文档(其 footer 指向 engines/eXX 等产物不存在的文件 → 死链)。实测发现。
## v1.4 · Hardened Edition · 2026-06(全局诊断 + 修复)
- 对齐字数铁律口径:**首要约束 = 产物每个 prose 文档**;`graph/` 数据与索引(随库规模线性增长)**豁免字符封顶**,改由节点原子性 + 索引外置约束。
- 修 `check_length.py`:跳过 `graph/`(此前 400 节点 index.md 被误判超长)。
- 补 SQS-KG 评分带空档:新增 **18-21 可交付但建议优化**(原 <18 与 ≥22 之间未定义)。
- 修 Final Check 必读 tier 计数(4 → 实际 6 文件)。
- 反模式表 P1 组按编号升序(AP-06/08 顺序)。
- 产物自检脚本补齐:此前只内置 audit_next_read + check_length,**补 validate_graph**,使产物改动后能自验图谱(断边/孤儿)。

## v1.3 · Methodology & Length Edition · 2026-06
- 新增 `references/kb-methodology.md`:提炼 knowledge-alchemist 蒸馏方法论(双处理模式/蒸馏纯度/自包含通俗化)+ 联网补充 KB/RAG/GraphRAG 工程方法论(分层父子检索、context cliff、元数据治理 5x、GraphRAG 三相、跨 chunk 关系=图边根本理由、双层检索、优雅降级),逐条映射到本技能机制,附近 6-12 月信源。
- 新增第四条交付铁律「字数铁律」`references/length-discipline.md`:各文件角色字符上下限 + 何时多/何时少 + 证据;SKILL.md ≤13,000、必读ref ≤6,000、节点条目 150-1,200、engine ≤4,500 等。
- 新增 `scripts/check_length.py` 执行器,接入 package 打包门 L2.6;E01/E02 接方法论底座;E04 升三脚本门;spec/e03/skeleton/checklist 全对齐;产物内置同款脚本。

## v1.2 · Self-Navigating Edition · 2026-06
- 导航纪律升级:主路由点火 + 链式自导航 + **重锚自判断**(连续跳≥3/失忆 → 自决回主路由 SKILL.md 重新点火),写入主控一级规则,并注入每个 footer。
- 新增 `scripts/audit_next_read.py`:链路自检(死链/不可达文档/缺footer/缺重锚),P0 死链与不可达即冻结;并接入 package_skill 打包门(L2.5)。
- 产物继承三脊(点火+链式+重锚)且必须内置同款 audit 脚本;E03/E04/spec/skeleton/checklist 全部对齐。

## v1.1 · Self-Sufficient Edition · 2026-06
- 重定位为**自足零→壹工厂**:内置「KB 创建肌肉 + Skill 锻造肌肉」双能力,不依赖外部 skill 即可独立产出开箱即用 KG-as-Skill。
- 新增 E00 genre 选型 + `references/kb-genres.md`:10+ 知识库类型谱系(个人/企业/项目/产品/专业技术/研究/客户/合规/教学/案例…),genre 定图拓扑与主力边。
- 信念升级:知识库即 Skill,Skill 即知识库;以锻造 Skill 的视角打造知识库。
- 协作从「依赖」改为「可选互通」(KBA 导入 / skill-forge 终审均可选)。

## v1.0 · Genesis Edition · 2026-06
- 初版。SAG ⊇ RAG 范式落地:图谱即索引、条目即节点载荷,RAG 为 0 跳退化、SAG 为多跳遍历。
- 五引擎(E01 摄入原子化 / E02 图谱构建 / E03 检索协议编译 / E04 检索质量门 / E05 治理)。
- 四模式硬路由(FORGE / GRAPH / CONVERT / DIAGNOSE)。
- 纯原生路线:运行时零外部基建,检索 = 主索引 + 边表 + 遍历协议(模型执行)。
- SQS-KG 六维 30 分检索评分;10 项反模式 Blocker(P0 6 + P1 4)。
- 产物继承 skill-forge v1.3 标准:主索引点火 + 链式自导航。
- 脚本:validate_graph.py(断边/孤儿/伪图谱/巨石/缺溯源)、package_skill.py(ZIP/.skill 双校验)。
