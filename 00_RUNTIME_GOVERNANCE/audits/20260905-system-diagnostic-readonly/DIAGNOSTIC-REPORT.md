# 2026-09-05 系统只读诊断

状态：partial。已完成当前文件与独立验证；严格 G01-G15 Queue Audit 因当前队列 lineage 兼容性未解决而受阻。本目录不是七件套审计，也不证明所有域通过。未修改 Portable、Live、Current、既有 Queue 或持久记忆；仅新增本目录诊断证据。

## 当前已证明正常的部分

- Runtime version validator 通过：6.0.4 / compatibility 6.0。
- Canonical internal capability registry 通过：5 families；104-task catalog 通过：15 domain owners。
- Routing controls 通过；这是结构化 signals 和静态 Host discipline 测试，不证明自然语言到 signals 的真实模型路由。
- Portable/Live：337/337 Skills 全内容一致；17 custom Agents、11 Agent Skills 对应层无差异；唯一活动路由仍为 PAISHU Source Route。
- 当前 runtime audit overall=false；敏感名称候选22、内容模式命中0。名称候选不等于泄密证明，内容0也不构成完整独立G13审计。

## Findings

| ID | 优先级 | 当前证据与影响 | 最小修复方向 |
|---|---|---|---|
| G01-QUEUE-LINEAGE-UNRESOLVED | 高 | 有界 queues 目录28个非CANCELLED候选，仅20260823-020000已完成AUDIT当前可验证；其后同Queue ID两个PARTIAL与20260824 release ledger均QUEUE_LEDGER_INVALID；旧RUNNING/WAITING候选catalog漂移。不能绕过后继选择旧前驱或新建并行队列。 | 只读定位当前各错误的具体binding来源，选定唯一治理lineage，经现有合法恢复/新鲜审计路径处理；禁止手改ledger与继承过时approval。 |
| G08-MEMORY-PARITY-DRIFT | 高 | 同canonical diff规则获得107条差异输出：13同路径文件内容不同、94 only-in条目（可能包括目录）；主audit仅显示前50条。Portable/Live计数325/238不能直接相减当作漂移条数。 | 定义include/exclude与来源权威；只提取复用信号，逐项冲突审核与绑定计划，Portable-first；Live动作另走A2。 |
| G15-CURRENT-CANDIDATE-CONTAMINATION | 高 | Current ZIP含2078个remediation成员，其中113个candidate/staging-tree成员；可找到旧AGENT_RUNTIME、runtime-version和runtime prompt副本。current_package_contract.py:88-92仅排queues/audits/evolution，未覆盖这些候选路径。 | 建立源资产白名单与候选排除测试；精确排除已确认staging子树，不盲目删除remediation根或历史证据。经批准重建后检查所有ZIP成员与旧源副本。 |
| G15-CURRENT-INCOMPLETE-FRESHNESS | 中高 | Current缺已安装的i-have-adhd/SKILL.md；canonical-root runtime prompt、CEO AGENT_RUNTIME、runtime-version和llm-whisperer-pro抽样字节相等；已退役两个Skill在包中也不存在。 | 稳定源与release前置门通过后A2重建，再完整freshness/restore/checksum；本轮仅关键成员抽样，不能声称full release。 |
| G01-ACTION-LABEL-CONFLICT | 中 | Canonical CEO AGENT_RUNTIME.md:214-225仍宣称用户侧A0/A1/A2；state/runtime-version.json:15-26只有A1/A2；同文件111-113混用legacy显式批准文字。现有version marker检查依然通过。 | 明确仅用户侧A1/A2，legacy只在内部字段；新增否定语义fixture与审批矩阵回归，保留精确目标/权限门。 |
| G06-AUDIT-OBSERVABILITY-COST | 中 | audit_portable_runtime.py:991截断50却不提供total/truncated；audit_asset_pack_freshness.py:83先sorted(rglob)，88才过滤；knowledge_governance.py:285先全项目rglob，286才排除。深层fixture树会被无意义遍历。 | 保留总量、sample_count、truncated；递归前剪枝，加入大型被排除目录fixture及扫描预算，验证输出语义不变。 |

## Host 补充观察与升级建议

- **入口预算**：本轮读取测量 `.ai_project.md` 为1852行/199554字符，`docs/CURRENT_OPERATING_STATE.md` 为1627行/132814字符，`CURRENT_RUNTIME.md` 为1148行/97961字符；Canonical `INDEX.md` 与 `routing-core.md` 合计62007字符。建议将必读入口收敛为当前决策、风险与按需索引，历史证据留在明确的历史节点；这些是字符数，不是token估计，也不授权删除。
- **自然语言到路由信号**：本轮初次输入已有跨层标记与多个验收门，但遗漏 `g_domains`，得到 NARROW_OWNER；补齐本次全域诊断的G01-G15后才得到CEO AUDIT。`routing_policy.py:295-304` 按设计要求完整域或至少三个域。应补Host信号适配的正负例、缺字段提示和真实会话回执，不能将结构化fixture通过解释为自然语言路由准确率。
- **插件选择边界**：当前会话同时暴露受管 `superpowers-*` 与插件 `superpowers:*` 同类能力；brainstorming、systematic-debugging、writing-plans对应文件均存在且字节不同。插件 `using-superpowers/SKILL.md:11-20` 的1%强制触发与项目被动最小路由存在指令张力。建议增加来源优先级及能力冲突检查；重叠不等于可删除重复，也不表示增加了PAISHU活动路由。
- **平台记忆兼容**：Live `global-memory-capture-style.md:95-99` 对重复纠正/推断偏好给出自动写入规则；当前平台仅允许用户明确要求的记忆更新。应使记忆决策显式接受平台授权与目标路径约束，输出proposal/skip/requested-write；本轮未执行低层规则中的自动持久写入。

以上Host观察用于升级设计，不声称插件已夺取路由或已经发生未经授权的记忆写入。

## 修复阶段

1. 先处理唯一Queue/lineage定位、用户侧等级一致性、审计计数与扫描剪枝，冻结评估，不提升运行时。
2. 再按精确绑定治理memory差异和package源白名单；独立评估语义路由适配、入口预算与历史状态拆分。
3. 所有源更改经独立审查及授权后Portable-first；Live parity、fresh-session discovery、memory settlement，最后批准Current重建与完整验证。

## 本次验证边界

独立验证结果以同目录JSON为准；queue-validation.json是28个候选的当前只读验证结果。未跑含cleanup的final_release_check，未跑全量freshness递归，未访问provider/login，未运行真实向量检索或完整G13独立审计。memory-inventory-counts.json是另一个全regular-file口径，包含主审计忽略资产，不应与canonical diff统计混用。

Closeout仅能作为本次诊断交付收口；规范Queue fingerprint/repetition/iteration/strict closeout未运行，不得伪造completed。Root保留最终验收与交付决定。

实际交付收口：已生成 `memory_staging/post-delivery/20260905-091430-568376-系统提示词规则路由只读诊断.md`，仅待审proposal。随后只读残留报告在 `clean_after_delivery.py:243` 的全项目rglob阶段未及时返回，Root中断本次进程（exit130）；残留报告未完成，无删除、移动或持久记忆同步。这进一步支持扫描前剪枝与时间预算改进；proposal存在不代表完整closeout通过。
