# 失败后独立验收接口 — 实施回执

Read When: 复验 q178 的独立验收、继续本接口推广或检查原生失败保留边界。
Owner: Root Rule Governor；CEO/CTO负责隔离实现。
Update Trigger: 候选代码、绑定、证据、回执或推广器能力变化。
Validation: 安装状态以 promoter-create-only-evolution/ROOT-INSTALL-CLOSEOUT-VERIFICATION.json 及当前目标哈希复验；原绑定仅保留历史证据，不证明修改后源码。

已实现 inspect、accept、validate。开放测试13/13及独立holdout22/22通过；实际12依赖、Current六文件、6531项source snapshot及六处已审harness差异验证通过。Root实际执行三条CLI均exit0，已生成唯一INDEPENDENT-ACCEPTANCE.json并复验。代码只创建该独立审计回执，旧q178/FAILED结果未改，未修改Source/Live/Current/Hostmemory，未调用provider。

状态为accepted_with_residuals，原生队列PARTIAL、原发布FAILED及八项残留强制保留。Root批准绑定与attestation提供本地审阅信任，不是密码学身份认证，不单凭自报exit0认定执行。回执记录实际接受时间；绑定到期或任一受检源变化后，不能继续宣称当前有效，须重新审阅绑定。

2026-09-08 后续状态：上述候选阶段的推广限制已解决。Root 独立冻结并验证 create-only 新资产发布契约，正式更新项目 promoter，以 missing 前态和无覆盖发布安装三个 Agent 资产；Portable 与 Live 均已安装，三个文件逐字节一致，两份 Agent manifests 已更新。新 promoter 开放测试23/23、独立36/36，原兼容测试72/72；安装接口 Portable/Live 各13/13。最新合并复验为36/36。无伪造旧 R3/R4 记录、无空目标占位。

原 INDEPENDENT-ACCEPTANCE.json 仍是历史执行证据；其 ROOT-APPROVED-BINDING.json 的源码快照已因后续正式安装发生变化，不能再用作当前源或新包的有效验收。Current 尚未包含新安装资产。发布检查发现另一已完成 Portable 安装的 three-design-skills-intake-20260907 事务带来340/337差异及来源审核依赖；不得以本轮安装测试代替完整发布验收。旧 q178 及旧 Current ZIP 均保持原字节。

当前安装证据入口：promoter-create-only-evolution/ROOT-INSTALL-CLOSEOUT-VERIFICATION.json、ROOT-INSTALL-RECEIPT.json、ROOT-LIVE-INSTALL-RECEIPT.json、AGENT-MANIFEST-REFRESH-RECEIPT.json。

关键证据：ROOT-FROZEN-EVALUATION-SPEC.json、ROOT-INDEPENDENT-HOLDOUT-PLAN.json、ROOT-HOLDOUT-RESULT.txt、ROOT-REAL-INTEGRATION-RESULT.json、INDEPENDENT-ACCEPTANCE.json、PROMOTER-READINESS-BLOCKER.json。

<!-- PAISHU_META updated_at=2026-09-08T13:47:41.251545+00:00 last_verified_at=2026-09-08T13:47:41.251545+00:00 authority_scope=project source_hash=sha256:d380a9ec21758b126495cd697c284b002f6e46e387378ede15c5f9654ea8ad86 freshness_status=current supersedes=candidate-only-status -->
