---
schema_version: "paishu/markdown-knowledge-document-v1"
id: "KB-74-AI-JOB-EFFICIENCY-SUITE-INTAKE-ABSORPTION-MATRIX-40032C4FC2FB"
knowledge_id: "KB-74-AI-JOB-EFFICIENCY-SUITE-INTAKE-ABSORPTION-MATRIX-40032C4FC2FB"
title: "AI 岗位提效套件吸收矩阵"
version: "1.2"
status: "review"
freshness_status: "pending_review"
knowledge_types: ["fact", "judgment"]
owner: "PAISHU"
access_tier: "internal"
source_ids: ["SRC-20260917-001-01"]
source_ref: "00_知识源文件_SOURCE/SRC-20260917-001/AI岗位提效套件.md"
source_date: null
effective_from: null
generated_at: "2026-09-30"
updated_at: "2026-09-30"
last_verified_at: null
last_reviewed: null
review_due_at: "2026-09-17"
effective_until: null
tags: ["AI岗位提效", "role-based-suite", "skill-catalog-intake", "enterprise-efficiency", "sales-enablement", "provider-neutral-adaptation", "JD-74", "internal", "待复核"]
supersedes: "10_知识文档_KB/absorption-matrix-40032c4fc2fb__20260928.md"
superseded_by: null
---

# AI 岗位提效套件吸收矩阵

## Applicable scope

- Proposed mapping: `70-外部知识与研究/74-技术与产业趋势/ai-job-efficiency-suite-intake`
- 登记主题：《AI 岗位提效套件吸收矩阵》。本条用于现有访问范围内的资料整理与逐项复核；对象、地区、条件和例外以原文限定为准，未明确的范围不外推。
- 时间口径：来源日期尚未登记；文内可见的年份、数据期间和目标时间保留原有含义，不能用采集、转换或知识文件生成日期补填来源发表日。 `generated_at`、`updated_at` 仅表示知识文件的生成、修改时间。
- 若原文含预测、规划或目标，应按当时表述理解，不能直接改写为已实现结果；历史事实、观点和方法的现时适用性须按具体命题判断。
- 复核期限为 `2026-09-17`；到期表示待复核，不直接判为失效。`last_verified_at=null` 仍表示未登记整文来源与现时适用性的核验。
- 登记 SOURCE、历史原始文件及后补的一方资料按各自证据识别；有库内材料可定位，不自动证明不同载体为同版。原文及既有收据中更窄的停读、限用或待核边界继续适用。

## Core knowledge

# AI 岗位提效套件吸收矩阵

Read When: 评估《AI 岗位提效套件》是否进入 PAISHU 系统、规划岗位提效方案、或决定是否改写为 Skill / workbench / content package 时。
Owner: Rule Governor + Project Assistant + Knowledge Base Architect.
Update Trigger: 来源文档、PAISHU 现有 Skill/Agent owner、provider adapter 能力、或用户对岗位提效产品线的要求变化。
Validation: 只读来源副本和当前 PAISHU owner 边界；不得把本矩阵当作 runtime 安装、Live 同步、Current 重建或 provider 授权证据。

## 总判断

判断: `Study + Selective Adapt`

这份材料有价值，但价值不是“直接安装”。它的真实价值是三层：

1. 岗位场景包装: 13 个岗位的痛点、触发词、自动协同和价值表达，可用于 PAISHU 企业提效产品线。
2. owner 映射: 可把岗位需求归入现有 PAISHU owner，而不是新增几十个同层 Skill。
3. gap 识别: 销售、客服、采购、行政、HR 等方向提示了未来 provider-neutral workbench 的候选边界。

当前不建议:

- 不批量创建 `13 x N` 个 Skill。
- 不安装到 `portable-runtime/.codex/skills/`。
- 不同步 Live，不重建 Current。
- 不把来源量化收益当作已验证事实。
- 不自动触发任何企业账号、OAuth、邮箱、IM、会议、CRM、知识库、财税或法务动作。

## PAISHU 吸收原则

| 原则 | 执行口径 |
|---|---|
| 先 owner 后 Skill | 先找现有 PAISHU owner，只有重复需求证明净新增价值时才考虑新 Skill。 |
| provider-neutral first | 邮箱、企业 IM、CRM、会议、在线文档、电子签等只作为 adapter，不成为通用意图入口。 |
| 高风险分层 | 财税、法务、HR、薪酬、合同、客户数据只做 review 状态素材，必须加合规和事实核验。 |
| 内容可先行 | 市场、产品、UX、CTO、设计主管方向可先沉淀为方案、PPT、SOP 或检查清单。 |
| 量化慎用 | “48x”“0 遗漏”“+50%”等只能作为来源话术，不能作为 PAISHU 已验证承诺。 |

## 岗位吸收矩阵

| 岗位 | 来源核心模块 | PAISHU 现有承接 owner / 能力 | 判断 | 建议动作 | 主要风险 |
|---|---|---|---|---|---|
| 总经理 | 邮件日报、会议纪要、经营分析、异常预警 | `enterprise-collaboration-workbench`、`data-platform-workbench`、`business-strategy-commander`、`paishu-content-file-design` | Study + Adapt | 改写成“管理层日/周/月经营简报”方案模板；不做账号自动化 | 邮箱/会议/IM 需要授权；经营数据口径待定义 |
| 财务负责人 | 账资管理、经营分析、税控合规、风险扫描 | `accounting-bookkeeping`、`invoice-reconciliation`、`cashflow-reporting`、`budget-forecasting`、`financial-statement-analysis`、`enterprise-legal-advisor` | Study | 作为财务运营方案源材；只做本地 CSV/Excel 分析或报告模板 | 财税/税率/发票/合同涉税属于高风险，不能给个性化财税法律结论 |
| 销售总监 | OKR、商机管线、跟进、早晚推送、看板 | `commerce-operations-workbench`、`paishu-commerce-growth-system`、`content-strategy-master`、`data-platform-workbench` | Selective Adapt | 提炼为“销售管线与跟进工作台”候选；先做 provider-neutral 数据合同 | CRM/企业 IM/自动推送需要 provider adapter；非电商 B2B 销售 owner 边界待定 |
| 法务负责人 | 合同搜索、合同审查、法规追踪 | `enterprise-legal-advisor`、`document-records-lifecycle-governor`、`e-signature-workflow-operator`、`policy-drafting-expert` | Study + Guarded Adapt | 合同模板检索、审查清单和法规雷达只做辅助报告，不做法律结论 | 法规时效、司法辖区、律师责任、合同复制/归档权限 |
| 行政主管 | 采购、资产、会务、合规到期 | `enterprise-collaboration-workbench`、`document-records-lifecycle-governor`、`excel-author`、`document-automation-mail-merge` | Study | 可整理成行政运营 SOP / 台账模板；暂不新建行政 Skill | 资产台账、审批流、会议室、合同证照均依赖企业系统 |
| HR负责人 | 简历筛选、薪酬核算、合同、培训 PPT、知识库 | `document-automation-mail-merge`、`e-signature-workflow-operator`、`ai-training-courseware-expert`、`policy-drafting-expert`、`knowledge-base-architect` | Study | 招聘/入职/培训可做模板；薪酬和简历筛选需单独合规审查 | 个人数据、就业歧视、薪酬隐私、劳动法和电子签权限 |
| 采购负责人 | 标准生成、比价、付款验收、历史追踪、看板 | `tender-writing-expert`、`commerce-operations-workbench`、`data-platform-workbench`、`excel-author` | Selective Adapt | 提炼“采购比价决策矩阵”和“验收清单”模板；不自动下单/付款 | 供应商数据真实性、价格有效期、付款权限、招投标合规 |
| 客服主管 | 智能应答、FAQ、VOC、投诉、流失预警 | `knowledge-base-architect`、`product-review-mining`、`content-strategy-master`、`enterprise-collaboration-workbench` | Adapt Candidate | 可做“客服知识库 + VOC + 风险信号”工作台候选 | 客户隐私、会话存档授权、 churn 评分责任、工单系统 adapter |
| 市场总监 | 内容物料、竞品雷达、ROI、协同沉淀 | `content-strategy-master`、`ad-copywriter`、`comps-analysis`、`paishu-content-file-design`、`gpt-image-2-*`、`data-platform-workbench` | Adapt | 可优先改写成“市场活动一键物料包”和“竞品报告包” | 生图必须走 GPT-Image-2；竞品和 ROI 需事实来源 |
| CTO/技术负责人 | 影响分析、回归测试、文档健康、入职、技术债、发布关闸 | `paishu-engineering-delivery-system`、`production-readiness-pro`、`documentation-and-adrs`、`test-driven-development`、`project-assistant` | Adapt | 多数已被现有工程链覆盖；可提炼成 CTO 提效入口文案和检查清单 | 不能用空泛自动化替代真实测试、lint、build 和代码证据 |
| UX 设计 | 需求分析、信息架构、低保真原型、可用性走查、协作交付 | `ui-ux-pro-max`、`prototype-distiller`、`design-review`、`plan-design-review`、`figma-*` | Adapt | 可沉淀为 UX 全链路交付 playbook；适合做 deck/HTML 示例 | Figma/provider 动作需显式授权；原型生成不能跳过真实用户验证 |
| 设计主管 | 排期、方案、AI 生图、评审、归档、版本追溯 | `brand-visual-asset-system`、`design-contract-workbench`、`gpt-image-2-*`、`paishu-social-card-skill`、`paishu-content-file-design` | Adapt | 吸收版本追溯、品牌规范、评审评分；图像只走 GPT-Image-2 | 外部图像模型不可替代 GPT-Image-2；素材版权和品牌资产需确认 |
| 产品总监 | PRD、质量评审、竞品调研、行动项、PPT | `idea-refine`、`planning-and-task-breakdown`、`content-evidence-auditor`、`paishu-ppt-skill-main`、`paishu-content-file-design` | Adapt | 可做“产品总监周报/PRD/PPT 工作流”模板；不直接安装 11 Skill | 竞品事实需来源；企业 IM 推送和在线文档需 adapter |

## 优先级建议

### 第一批: 直接用现有 owner 改写

适合先做为内容方案、SOP、PPT 或 demo 入口，不新增 runtime Skill：

- CTO/技术负责人
- UX 设计
- 产品总监
- 市场总监
- 设计主管

原因: 与现有 PAISHU 工程、内容、PPT、设计和 GPT-Image-2 能力重叠高，能快速转为对外演示和销售方案。

### 第二批: 候选 workbench

适合等用户出现重复需求后，再评估是否新建 provider-neutral workbench：

- 销售总监: `sales-operations-workbench` 候选
- 客服主管: `customer-support-knowledge-workbench` 候选
- 采购负责人: `procurement-operations-workbench` 候选
- 行政主管: `office-admin-operations-workbench` 候选

进入 Skill Factory 前需要至少三个重复任务证据、两个独立场景、明确输入/输出合同和 provider adapter 边界。

### 第三批: 高风险合规审查后再动

只能先保留为 review 材料：

- 财务负责人
- 法务负责人
- HR负责人

原因: 涉及税务、法律、薪酬、劳动关系、候选人隐私、合同风险和法规时效。可以做模板、清单、初步报告，不能做最终专业结论。

## 可复用触发词库

| 类别 | 可复用触发词 |
|---|---|
| 管理简报 | 邮件日报、邮件汇总、整理纪要、会议待办、经营分析、数据汇总 |
| 财务运营 | 银行对账、经营分析、风险扫描、月末结账 |
| 销售运营 | 设目标、报业绩、新增商机、商机盘点、录跟进、待跟进、综合看板、日报 |
| 法务合规 | 查合同、搜合同、审查合同、审合同、法规更新、法规雷达 |
| 行政运营 | 整理采购需求、帮我采购、盘点数据、资产比对、预约会议、合同到期、合规检查 |
| HR | 筛选简历、算工资、起草合同、做PPT、创建文档、搜知识库 |
| 采购 | 采购、招标、标准、比价、对比、报价、付款、验收、发票、记录、查询、统计 |
| 客服 | 帮我回复、生成FAQ、更新知识库、分析反馈、VOC收集、需求分析、流失预警、客户挽留 |
| 市场 | 做营销方案、生成海报、对比竞品、追踪动态、分析ROI、CFO摘要、生成周报、导入纪要 |
| 工程 | 评估变更、影响分析、回归测试、Bug分析、文档检查、健康评分、入职指南、债务扫描、DSI评分、发版检查、关闸 |
| UX/产品/设计 | 对话信号识别、INVEST评分、异常流程提取、原型生成、可用性走查、写PRD、评审PRD、竞品分析、生成PPT |

## 后续落地路径

1. 先把第一批做成 PAISHU 对外方案页或 PPT: 标题、问题、模块、演示流程、可交付物、边界。
2. 对第二批收集重复任务证据: 每个岗位至少 3 次真实需求再考虑 workbench。
3. 对第三批只做合规审查清单和输入模板，等事实来源、授权和专业边界齐备后再扩展。
4. 所有对外材料必须把来源量化收益改为“示例目标 / 预期方向 / 待验证假设”，不能写成已验证结果。
5. 如果未来需要 `.skill`，先走 fixed-snapshot review、license/provenance、owner overlap、lifecycle gate，再 portable-first promotion。

## 当前可交付结论

- 吸收: 岗位地图、触发词库、自动协同链路、第一批五个低风险高重叠场景。
- 暂不吸收: 直接安装、批量 Skill、provider 自动化、合规高风险专业结论、未验证量化承诺。
- 复审条件: 来源文档变化、用户要求做正式方案/Skill、或 PAISHU 现有 owner 能力发生变化。

<!-- PAISHU_META updated_at=2026-08-03T20:15+08:00 last_verified_at=2026-08-03T20:15+08:00 authority_scope=project source_hash=sha256:6dd71574359bde375087e16e33b424a0c7fe1fd5e16c3f89e9096d295fd30cd3 freshness_status=current supersedes=none -->

## Evidence and source mapping

- Legacy KB: `kb/absorption-matrix.md`
- Candidate source: `SRC-20260917-001-01` at `00_知识源文件_SOURCE/SRC-20260917-001/AI岗位提效套件.md`

## Conflicts, uncertainty, and missing information

- This is the current registered document version for this knowledge_id, but its knowledge status remains review/pending_review/internal; source applicability, rights, and owner acceptance are pending.

## Usage boundary

- Use only as an internal review reference. An embedded legacy active label is historical metadata, not the current formal status; do not treat this version as verified or eligible for active retrieval, external publication, or provider/vector/runtime delivery.

## Review record

- Generated mechanically on `2026-09-17`; legacy verification evidence is preserved without refresh.

- 2026-09-28：区分该 ID 的当前登记版本与仍待复核的知识状态；未核定全文来源、权利和现时适用性。

<!-- PAISHU_META updated_at=2026-09-30 last_verified_at=null authority_scope=project-knowledge source_hash=sha256:6dd71574359bde375087e16e33b424a0c7fe1fd5e16c3f89e9096d295fd30cd3 freshness_status=pending_review supersedes=10_知识文档_KB/absorption-matrix-40032c4fc2fb__20260928.md superseded_by=none -->
