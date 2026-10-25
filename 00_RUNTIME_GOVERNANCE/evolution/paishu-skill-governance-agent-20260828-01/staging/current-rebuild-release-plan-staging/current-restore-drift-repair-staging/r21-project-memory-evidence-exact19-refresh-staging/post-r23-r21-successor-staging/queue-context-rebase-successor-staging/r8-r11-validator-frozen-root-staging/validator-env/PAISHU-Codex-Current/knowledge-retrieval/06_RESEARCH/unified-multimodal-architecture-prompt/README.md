# 统一多模态生成架构判断 Prompt

Read When: 分析统一多模态、级联或混合生成架构，判断跨组件贴合度、信息损耗、产品输出变化及恢复路径时。
Owner: PAISHU 知识库负责人 + 规则师。
Update Trigger: 用户修订原始 Prompt、相关架构研究改变核心边界，或本 Prompt 经真实任务验证后准备升级为 skill 时。
Validation: 来源原文完整保留但不作为执行权威；原风格技术修正版保持连续论述式 Prompt 形态；系统提示词可独立放入 System / Developer 栏，并完整执行理论表达能力、生成顺序、训练目标、共享边界、系统占比和产品行为证据边界修正。

## State

- 状态：`active`
- 类型：研究方法论 + 可执行分析 Prompt
- 来源原文（仅溯源）：`source/original-prompt.md`
- 当前语义权威：`kb/original-style-corrected-prompt.md`
- 当前系统执行入口：`kb/unified-multimodal-architecture-system-prompt.md`
- 结构化判断规范：`kb/technical-judgment-rules.md`
- 扩展分析协议：`kb/unified-multimodal-architecture-analysis-prompt.md`
- 文章化改写：不是本资产的权威源，也不作为执行入口
- 已编译为受控双触发、可逆主辅协作的 `multimodal-architecture-analyst`：`$skill` 显式调用保证参与但不强制主责；被动路由既支持架构判断主责，也支持其他成品中的关键架构校准；知识库仍是语义权威
- canonical Skill：`portable-runtime/.codex/skills/multimodal-architecture-analyst/`
- 安装包：`knowledge-retrieval/99_COMPILED_SKILLS/multimodal-architecture-analyst.skill`
- 当前不自动发布到向量数据库

## Purpose

本资产用于保留并修正用户原 Prompt 的判断力度与表达形态，并把修正后的语义编译为可持续约束模型行为的系统提示词；它用于分析多组件或多模态生成中的信息流、跨模态耦合、贴合度来源、架构差异和证据边界，避免把输出观感直接写成产品内部架构事实。

## How To Use

1. 系统级调用：复制 `kb/unified-multimodal-architecture-system-prompt.md` 的完整代码框，放入模型的 System 栏；没有 System 栏时放入 Developer 栏。
2. 原风格复用：只需要保留连续论述式表达时，复制 `kb/original-style-corrected-prompt.md`；它仍是当前语义权威。
3. 工作区调用：说“调用统一多模态生成架构判断系统提示词，分析以下产品/输出/论述：……”；默认读取系统执行入口。
4. 深度分析调用：只有需要固定证据等级、九段输出和完整验证路径时，才使用 `kb/unified-multimodal-architecture-analysis-prompt.md` 的扩展协议。
5. 产品诊断调用：提供固定提示词、输出样本、版本、采样条件和可用官方资料；只允许从行为证据提出候选解释。
6. 知识检索：只需要标准口径而非完整 Prompt 时，读取 `kb/technical-judgment-rules.md`。
7. Skill 显式调用：说“使用 `$multimodal-architecture-analyst` 审查/改写/诊断以下内容：……”，用于强制本 Skill 参与；最终交付物仍决定它是主 Skill 还是辅 Skill。
8. Skill 被动主责：即使不写 `$skill`，当任务的中心交付明确是统一/级联/混合架构比较、跨组件贴合度与信息流诊断、产品行为证据边界或相关技术 Prompt 修正时，自动作为 `PRIMARY`。
9. Skill 被动辅助：当完整 Prompt、文章、文案、产品说明或研究稿是主交付，但其中包含会实质影响正确性或可接受措辞的架构断言时，自动作为 `SUPPORT` 返回校准包，由领域主 Skill 合并。
10. 单一出口：每个任务阶段只允许一个用户可见最终交付所有者；若用户要求“只要 Prompt / 最终版 / 一键复制”，最终只显示一个完整代码框，校准包、审查表和日志不外显。普通软件架构、通用 Prompt 润色、媒体生成及孤立宣传词不触发被动辅助。

## Skill Compilation Boundary

本资产已按用户明确指令编译为独立 Skill。编译采用扁平、渐进加载结构，而非为约 9 条核心判断强建知识图谱：

- `SKILL.md` 负责窄触发、模式选择、流程和交付边界；
- references 负责技术不变量、证据/输出协议、来源和回归样例；
- `agents/openai.yaml` 设置 `allow_implicit_invocation: true`，并由 `SKILL.md` 的主责中心性门禁与关键断言辅助门禁共同约束被动路由；
- 执行时先选 `delivery_role: PRIMARY | SUPPORT`，再选分析模式；显式调用只保证参与，不覆盖最终制品的主责判断；
- `SUPPORT` 只向主 Skill 交付 Architecture Calibration Packet，不产生第二份用户可见成品；
- 不注入通用 Prompt、语义翻译或代码架构 Skill，避免职责污染。

知识库继续作为语义与事实权威；Skill 是可安装执行层，不得反向覆盖母版。
