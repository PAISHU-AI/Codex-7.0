# 统一多模态生成架构判断 Prompt 治理说明

Read When: 修改、调用、发布、向量同步或评估是否把本资产升级为 skill 时。
Owner: PAISHU 知识库负责人 + 规则师。
Update Trigger: 原始 Prompt、事实边界、证据来源、输出契约或 skill 升级判断发生变化。
Validation: 来源原文、原风格技术修正版、系统提示词、扩展分析协议、元数据和研究索引一致；任何对外架构结论都区分事实、观察、推断与假设。

## 资产归类

- 当前属于“研究方法论 + 可执行 Prompt”，权威位置为 `knowledge-retrieval/06_RESEARCH/`。
- 原始材料已经形成独立触发边界、输入/输出协议、失败样例和回归门，并按用户明确指令编译为窄触发 Skill。
- 不得把本领域规则并入职责不匹配的 codebase 架构审查、通用 Prompt 或语义翻译 Skill。

## 来源与执行权威

1. `source/original-prompt.md`：逐字保留的来源证据，仅用于溯源，不再作为当前执行权威。
2. `kb/original-style-corrected-prompt.md`：保持原有语气、段落推进和判断力度的当前语义权威。
3. `kb/technical-judgment-rules.md`：结构化知识与检索口径；与修正版冲突时先核验事实，再同步修正版。
4. `kb/unified-multimodal-architecture-system-prompt.md`：当前默认系统执行入口，把语义权威编译为可持续执行的角色、规则、证据纪律、流程和输出路由。
5. `kb/unified-multimodal-architecture-analysis-prompt.md`：面向深度分析任务的扩展执行协议，是当前语义权威的可选结构化派生版。
6. 任何文章、摘要、社媒改写或解释稿：派生内容，不得反向覆盖当前语义权威。

## 技术校准依据

- Chameleon：支持混合模态早期融合与交错序列，但生成仍按自回归过程展开。
- Transfusion：统一模型可以组合文本语言模型损失与图像扩散损失，不能把统一架构等同于单一交叉熵目标。
- Janus：统一主干可以配合解耦视觉编码，说明共享并非越彻底越好。
- 概率链式法则说明，无损、充分表达的级联分解不必然拥有更低的联合分布表达上限；现实差异主要来自接口、容量、训练与推理条件。

## 调用边界

- 只有输出样本时，只允许报告行为特征、候选机制和验证路径。
- 没有官方资料、源码、可靠内部信息或强受控实验时，不得声称已经识别具体产品的内部架构。
- “算力成本”“条件权重降低”“管线简化”等只能标为假设。
- 若用户要求修订原 Prompt，默认更新 `kb/original-style-corrected-prompt.md`，保持连续论述式 Prompt 形态，不转写成文章或大型分析协议。
- 若用户要求系统级调用，默认使用 `kb/unified-multimodal-architecture-system-prompt.md`；系统提示词不得宣称自身能够改变宿主模型的底层多模态架构。

## Skill 编译与安装状态

当前执行层：

1. Skill 名：`multimodal-architecture-analyst`。
2. 激活：受控双触发；用户点名 `$multimodal-architecture-analyst` 时强制参与但不自动获得主责。未点名时，架构/证据判断本身是中心交付则作为 `PRIMARY` 被动路由；其他主交付含有会实质影响正确性、验收或安全措辞的架构断言时，作为 `SUPPORT` 被动路由。
3. canonical authority：`portable-runtime/.codex/skills/multimodal-architecture-analyst/`。
4. 编译包：`knowledge-retrieval/99_COMPILED_SKILLS/multimodal-architecture-analyst.skill`。
5. 活动路由仍且仅为 `PAISHU Source Route`；`Engineering` 只是平铺目录兼容组。
6. 约 9 条核心判断采用扁平渐进加载，不为满足形式而强建复杂 KG。
7. 编排契约：可逆一主一辅、恰好一个用户可见最终交付所有者；主辅身份由最终制品决定，不由显式调用形式决定。

被动路由采用双门禁：若架构与证据判断定义主交付，则本 Skill 为 `PRIMARY`；若另一领域制品是主交付，但移除架构校准会改变其实质正确性、验收结论或允许措辞，则本 Skill 为 `SUPPORT`。如果移除后制品在内容、正确性、验收和安全措辞上都基本不变，则不得被动加载。孤立出现“AI”“多模态”“图片”“视频”“Prompt”或产品名称不构成触发；普通软件架构、通用 Prompt 润色、媒体生成和没有跨组件问题的产品抱怨仍由原职责 Skill 处理。

可逆主辅协作遵守以下契约：

- 架构审查、比较、诊断、恢复分析或架构依赖型技术修订是最终制品时，本 Skill 主责；写作、Prompt、产品或研究 Skill 只能辅助结构和表达。
- 完整 Prompt、文章、文案、产品文件或研究综合是最终制品时，领域 Skill 主责；本 Skill 只返回包含检查范围、证据标签、允许/禁止措辞、替换文本、未知项和集成约束的校准包。
- 主 Skill 可以调整结构、语气和落点，但不得降低证据等级、删除实质未知项或把假设改写成事实。
- 每个任务阶段只允许一个用户可见最终出口；用户要求“只要 Prompt / 最终版 / 一键复制”时，只输出一个完整代码框，辅助校准包、评分和编译日志保持内部。

任何事实修订先更新本知识库，再重编译 canonical Skill 和 `.skill` 包；不得直接把打包副本提升为新权威。

## 当前边界

- 已编译并进入 portable canonical runtime；live runtime 仅作为验证后的执行镜像。
- 未发布到 PostgreSQL + pgvector 检索投影。
- 未对具体商业产品作内部架构断言。
