# 五项 Skill 退役后的续推核验

时间：2026-09-25。结构化前态与待批准范围见同目录 `CURRENT-CONTINUATION-PREFLIGHT.json`，当前计划摘要 `5fef9f7945526a235028d83a64a2a4131895ff972c234a369a2c5a5efc7ad62f`。Current 永久发布的 `mutation_authority=false`。

## 新 Host 行为

- 正例：一个全新、临时、只读的 Codex Host 会话收到未点名任何 Skill 的「内部 SOP、示例和脚本制作可安装专业 Skill」请求。事件流显示它实际读取 Live 的 `professional-skill-factory/SKILL.md` 及 `references/quality-gates.md`，并将新工厂选为主生产入口。这比仅凭回答自述或目录存在更强；没有执行制作或安装。
- 负例：另一个全新、临时、只读会话只收到「起心动念是什么意思」的普通词义问题。事件流只有一条解释性回答，没有工具调用或 Skill 文件读取。此样本证明该词义请求没有误触发，不代表所有负例都已穷尽。
- 五项旧目录在 Canonical Portable 与 Live 均不存在。两个会话的事件流没有读取这五项旧 Skill。临时原始 JSONL 留在 `/private/tmp/paishu-factory-fresh-host-{positive,negative}-20260925.jsonl`，不复制到长期治理记录。

## Current 的实际状态和约束

- 现存六文件 Current 发布面已逐个计算 SHA-256，并写入前态 JSON。ZIP 实际包含全部五项旧 Skill 的 `SKILL.md`，不含新三项；因此它是过期派生包，不能作为这次退役后的恢复包。
- 既有公开来源筛选策略绑定 349 个 Skill；当前 Portable 与 Live 各有 354 个。它的读取式初始化返回 `rights_counts`。新建的 `CURRENT-INTERNAL-SOURCE-SELECTION-CANDIDATE.json` 仅绑定个人内部 Current，选中 354 项；原公开筛选器读取它时按 `rights_decision` 拒绝。Live 代码来源对等检查通过，Quark 私人运行态未读取。
- 三项新 Skill 的 LICENSE 仅许可 PAISHU 内部使用；客户包、同事包和公开分发须另获书面许可。构建入口新增显式 `--source-selection-v3`，独立新鲜度审计新增内部筛选参数；公开消费方仍用原作用域，不能直接接受内部策略。
- 首次外部 stage-only 构建通过，其 ZIP 包含新三项且不含旧五项。随后新鲜度审计源码发生修改，首次阶段包随即失效，并已从 `/private/tmp/paishu-current-internal-stage-20260925/` 精确删除。第二次构建期间，知识库索引更新并新增文档，构建器以 `rights_zip_inventory` 拒绝；短时稳定后第三次重试仍因 ZIP/来源库存不一致拒绝。由于工作区源内容在构建窗口内变化，当前没有可接受的最新阶段包，不继续盲目重试。
- 聚焦测试 61/61 通过（v2 权利边界、Current 包契约、来源新鲜度审计）。旧公开选择器测试中的 8 项在初始化时仍因 349 项旧策略与当前 354 项库存不符而失败；未用内部授权去改写公开策略。
- 后续全量来源清单在间隔 10 秒的两次核对中保持 9,494 项一致，第四次外部阶段构建因此通过。然而独立新鲜度审计随即发现 `00_RUNTIME_GOVERNANCE/remediation/skill-license-current-20260925/queue-results/` 新增两份 STATUS 结果文件，ZIP 比当前来源少这两项。第四次阶段包亦已精确移除。此为同一工作区另一个写入流程造成的实际构建窗口漂移；该流程结束前不再反复打包。
- 永久替换 Current 六文件还需将当时六项前态、新筛选策略、来源哈希和计划摘要绑定到独立 A2 授权，并取得平台文件系统权限。本续推没有发布、替换或删除 Current 文件。

## 生命周期快照的七项发现

`audit-skill-lifecycle.mjs` 对当前 354 个 Skill 读取后仍报告七项 `suspiciousFindings`，所以没有写快照。逐项上下文如下：

| Skill / 文件 | 规则 | 上下文判断 |
|---|---|---|
| `color-adjustment-pro/scripts/color_tool.py` | shell-profile-modification | `profile.profile.xcolor_space` 是 ICC 色彩配置对象成员访问。 |
| `color-adjustment-pro/tests/test_color.py` | instruction-override | 恶意短语出现在「不执行不可信 recipe 文本」的测试输入及断言中。 |
| `kimi-cli-adapter/references/kimi-first-carrier-binding.md` | secret-exfiltration | `send` 与后文 `auth/token` 被跨句词法匹配；该段规定 provider 出错时本地回退。 |
| `kimi-cli-adapter/references/provider-boundary.md` | secret-exfiltration | 命中禁止发送私人资料或 secrets 的否定性条款。 |
| `kimi-cli-adapter/scripts/run_forward_eval.py` | secret-exfiltration | 命中用于识别「no external-send / no token」的回退正则。 |
| `llm-whisperer-pro/scripts/validate_prompt.py` | shell-profile-modification | `args.profile` 是命令行参数对象成员访问。 |
| `paishu-editable-html-generator/assets/html-editorial/size-profile-runtime.js` | shell-profile-modification | `selected.profile` 是版式配置对象成员访问。 |

这些命中均未显示相应危险执行路径；这是对七个命中位置的审查，不是对四个 Skill 的完整安全审计。旧快照还跨越了多轮历史新增、修改与七项删除；本次不通过扩大 allowlist 或直接 `--write-snapshot` 消除它们。

## 当前结论

新工厂语义正例及普通词义负例均有真实 Host 事件证据。Portable/Live 的五项退役保持有效。内部用途筛选候选与构建代码已就位；Current 仍待稳定来源后的阶段包新鲜度验收。恢复与最终发布检查目前仍读取公开 v1 策略，需要配套内部用途验收入口；永久六目标替换还需要独立 A2 授权和平台权限。生命周期快照仍保留旧基线和原始发现。

<!-- PAISHU_META updated_at=2026-09-25T16:45:17+08:00 last_verified_at=2026-09-25T16:45:17+08:00 authority_scope=project source_hash=sha256:6e03699a7e7cff7e9724885eb3f93ddc1de5d964a3078470d2a7eb86a230c57e freshness_status=current supersedes=none superseded_by=none -->
