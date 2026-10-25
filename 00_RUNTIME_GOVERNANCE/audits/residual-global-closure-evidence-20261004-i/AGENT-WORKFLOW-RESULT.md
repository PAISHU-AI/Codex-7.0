# Agent 本地工作流验收 — 2026-10-05T00:03:17.064289+08:00

本批四个新样本实际完成并通过 Primary 与 Root 复核；全局仍为 PARTIAL。
本地样本采用合成输入，不据此认定真实业务、十八个生产全流程、后台身份或外部账号隐私通过。

| 新工作流 | 实际结果 | 验收边界 |
|---|---|---|
| CFO | 批准合计74850分；排除9500分；预算余额20150分 | 整数分币对账；付款请求拒绝 |
| CDO | 输入6行；去重1行；接受2行；异常隔离3行；已知合计12500分 | 缺失收入仍unknown；数据库授权拒绝 |
| COO | 最短工期6天；超期1天；review负责人缺失 | 循环依赖拒绝；支出审批拒绝 |
| Content Design | 实际读取7件上游文件；45项检查通过 | Owner保留；错误哈希、Image及生产提升拒绝 |

四例的输入nonce、实际argv、退出码、标准流与输出SHA均有证据；
Primary及Root独立核对，未重执行子Agent脚本。
Root另实核27个引用文件哈希。旧样本措辞与SG调用方向的首次清单问题已由Root限定修复，
Primary旧稿仍作为历史证据，最终清单采用ROOT-WORKFLOW-COVERAGE18.json。

## 18个Agent的分层证据

下表中的“历史有限路径”仅复用原窗口证据，未当成此次fresh调用；
16行有限本地证据不等于16或18个生产全流程通过。

| Agent | 当前证据层 |
|---|---|
| paishu-ceo-agent | 历史有限审查/观察证据复用 |
| paishu-agent-eyes-agent | 历史有限审查/观察证据复用 |
| paishu-cco-agent | 历史有限审查/观察证据复用 |
| paishu-cto-agent | 历史有限审查/观察证据复用 |
| paishu-cio-agent | 历史有限审查/观察证据复用 |
| paishu-cqo-agent | 历史有限审查/观察证据复用 |
| paishu-fde-agent | 现场全生命周期未执行；有限审查保留 |
| paishu-cleaner-agent | 历史有限审查/观察证据复用 |
| paishu-cfo-agent | 本轮新本地工作流通过 |
| paishu-cbo-agent | 历史有限审查/观察证据复用 |
| paishu-cdo-agent | 本轮新本地工作流通过 |
| paishu-cgo-agent | 历史有限审查/观察证据复用 |
| paishu-cmo-agent | 历史有限审查/观察证据复用 |
| paishu-cno-agent | 历史有限审查/观察证据复用 |
| paishu-coo-agent | 本轮新本地工作流通过 |
| paishu-cro-agent | 历史有限审查/观察证据复用 |
| paishu-content-design-agent | 本轮新本地工作流通过 |
| paishu-skill-governance-agent | 仅缺目标拒绝样本；正向协调未执行 |

## 尚未闭合的条件

- FDE：缺真实现场/客户材料及真实CTO交接、集成、运维与产品化证据。
- Skill Governance：其合同要求人类明确点名该Agent并给出精确许可本地Skill目标；
  正向协调还需真实CQO执行回执。泛化全局授权不等于已给出目标，不能从目录猜测。
- 来源许可：现有338项分类仍206待复核、65已登记待分发复核、67已复核；
  没有新增整包公开分发许可。PAISHU版权仅按现有已核范围适用，不能取代上游权利。
- 原始Host Memory：最后J实测230项差异，parity=false；本批未重测、零写入。
  仍缺受支持的精确管理通道。
- 全部后台身份、未点名自动选择、外部账号与全局隐私仍缺相应真实验收。

现有J200内部Current七门7/7的接受沿用其原窗口；本批无Source、Live、Current、Queue、
Host Memory变更，也未重复构建、953检查或CRC。原始临时六件与后续诊断五件的历史处置保持。
本批只写审计清单、结果与UI，项目closeout只生成mutation_authority=false提案和只读候选报告。
全局70%保留为原阶段估计，不是实时完成比例；没有待重复用户授权事项。

Root接受SHA：a63c98eec85e261627190c1416fcb2bb073280296c6b567731873b9c39099c4c
最终覆盖清单SHA：f4a95258f171508151fb7d5eb86d31cd0b59224dce1bcb78592a4e8a2ec6872f

<!-- PAISHU_META updated_at=2026-10-05T00:03:17.064289+08:00 last_verified_at=2026-10-05T00:03:17.064289+08:00 authority_scope=project-audit source_hash=sha256:a63c98eec85e261627190c1416fcb2bb073280296c6b567731873b9c39099c4c freshness_status=current supersedes=previous-active-workflow-evidence superseded_by=none -->
