# PAISHU商学方法论

## Read When

分析企业经营理念、全局经营、事业战略、市场定位、组织体制、经营诊断、企业长期主义或商业方法论时。

## Owner

Knowledge Base Architect + Content Expert + PAISHU Knowledge Steward.

## Update Trigger

新增商学课程材料、方法论定义发生变化、外部案例需要公开引用、或后续要编译为可安装 skill / 向量检索投影时。

## Validation

检查 `metadata.yml`、`governance.md`、`source/source-manifest.yml`、`kb/` 条目与禁用词扫描；公开使用前对案例、数字、公司事实另行核验。

## Scope

这是一套清洗后的经营方法论知识资产，最终命名为《PAISHU商学方法论》。它吸收原课程资料中的经营哲学、全局经营、战略经营、认知升级和案例诊断框架，但不保存原机构品牌、课程批次、内部人员、参与者反馈或可识别个人信息。

## Structure

- `kb/00-methodology-map.md`：总图、层级和使用路线。
- `kb/01-philosophy-operation.md`：经营哲学与企业底层定义。
- `kb/02-global-operation.md`：全局经营、体制、政策和社会性。
- `kb/03-strategic-operation.md`：事业定义、市场定位和战略路径。
- `kb/04-cognition-and-cases.md`：认知升级、案例诊断和反模式。
- `kb/05-application-playbook.md`：可执行诊断 SOP。
- `kb/terminology.md`：统一术语表。
- `kb/rag-cards.md`：检索友好问答卡。
- `source/source-manifest.yml`：仅保存源文件哈希、清洗状态和抽取摘要，不复制原文。
- `source/paragraph-evidence/`：逐段证据 JSONL、证据 manifest 与拒收摘要。
- `kb/06-paragraph-evidence-index.md`：逐段证据层的人类入口。
- `knowledge-retrieval/10_GOVERNANCE/vector-publish/30_PAISHU商学方法论_逐段证据级知识库.md`：派生向量发布入口。

## Related Skill

- `business-strategy-commander`：经营诊断、战略决策、商业案例解析、方法论教学和年度战略规划时优先配合使用。

配合规则：`business-strategy-commander` 负责组织诊断路径、情报/哲学/战略作战框架和交付分级；《PAISHU商学方法论》负责提供本地可追溯 grounding、术语口径和逐段证据。向量检索结果只作为指针，最终判断仍需回读本资产或对应 `source_uri`。

## Boundary

- 当前资产是本地源知识库，并已生成 `paishu-global-v2` 派生向量发布入口；向量库仍不是事实权威。
- `status: active` 仅表示内部检索可用；对外发布文本、案例、数字和公司事实仍需单独核验。
- 本库不构成法律、财务、投资或管理咨询承诺；所有外部公司案例和数字公开使用前需单独核验。
