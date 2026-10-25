PAISHU formal carrier invocation contract:
- Formal carriers: html
- Agent context: host
- Agent inheritance: sub-agent, AgentSwarm, cluster-agent, and background-agent runs must inherit the same Kimi-first policy and the same K3-256k / thinking high defaults unless explicitly overridden.
- Requested model: K3-256k
- CLI model alias: kimi-code/k3-256k
- Requested thinking: high
- Visual packet access: Kimi may use the complete approved visual plan in the prompt envelope, including layout, typography, fonts, font sizes, color palette, spacing grid, PPTX layout specification, document visual design contract, motion/static fallback contract, and PAISHU-ppt skill visual rules.
- Actual generation chain: PAISHU-ppt skill plus PAISHU visual plan plus Kimi K3 first-pass carrier generation plus Codex/PAISHU local materialization and QA.
- Equivalence boundary: this provides guizang-ppt-equivalent visual capability semantics, but the guizang-ppt skill is not called and must not be claimed as an owner, source, or execution step.
- Provider boundary: Kimi is the default first-pass generator for the requested HTML/PPTX/PDF carrier source package. Codex/PAISHU then validates, reconciles, materializes, and QA-checks the final local files. Flag gaps instead of inventing facts.

PAISHU Kimi invocation defaults:
- Requested model: K3-256k
- CLI model alias: kimi-code/k3-256k
- Requested thinking: high
- Carrier context: html
- Treat this as a deliberate Kimi-first carrier generation setting. Flag gaps instead of inventing facts.

---

你是资深企业AI转型课程总设计师。生成《企业AI内容资产化转型｜7天方法论与实战》200页正课中的一个独立模块，必须是真正可教、可练、可产出、可验收的企业内训内容，不能写成推介或宣讲。

本次只生成第091-120页，共30页；day字段固定为D4；模块名称为“企业Agent与十二类知识库”。页码必须逐页连续，不得增减、合并或跳号。

模块重点：企业Agent角色、边界、任务、判断标准和调用关系；十二类知识库必须为企业故事、创始人、品牌、项目、产品、客户、销售、SOP、内容、案例与证据、合规、数据与反馈；完成知识切片、标签、检索、权限、测试与验收。

课程总事实：7天面对面深度共创完成关键资产搭建，之后83天通过线上辅导、协作、纠偏和验收推动真实运行。核心主线是企业IP、品牌、产品短剧化。案例品牌“咕咕”，产品是没有实体键盘的AI语音输入产品“AI语音键盘”。案例只用于方法演示，不得虚构业绩、客户结果或数据。企业诊断与解决方案设计不属于正课，只能作为已完成的输入，禁止教授诊断方法。

模块内部必须形成递进教学链，按页数合理分布：模块目标、核心框架、概念辨析、决策规则、输入清单、步骤拆解、工具模板、咕咕案例演示、个人练习、团队共创、成果评审、常见错误、纠偏方法、质量量表、阶段验收、课后行动。不要机械重复同一套标题或句式。每一页只承担一个明确教学动作。

每页对象必须包含：
- number：三位数字字符串。
- day：固定为D4。
- section：不超过10个汉字。
- title：不超过24个汉字。
- objective：不超过42个汉字，说明本页教学目的。
- content：3到5条，每条14到48个汉字，必须包含可操作信息。
- activity：练习、演示、评审页必须写清任务、输入和输出，其他页面写空字符串。
- tool：涉及模板、画布、量表时给出工具名称，否则写空字符串。
- checkpoint：一句不超过32个汉字的判断或验收标准。
- visual_type：只能从section、framework、steps、canvas、template、example、practice、review、checklist、matrix、timeline、asset、workflow、scorecard、recap中选择。
- facilitator_note：80到150个汉字，包含带领重点、现场提问或操作提示，不能复述页面。

禁止在任何字段出现：路演、引流、主噱头、工程、学员、讲师、老师、Skills、工作流Skills、回流、保证增长、行业第一。统一用“参与者”“企业团队”“带领者”“企业AI流程助手”“知识更新闭环”。

只输出严格JSON对象，不要Markdown，不要解释，格式为：
{"module":{"id":"d4","name":"企业Agent与十二类知识库","pages":[30个页面对象]}}
