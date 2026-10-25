# 公开证据驱动的业态战略工作台

Read When: 需要基于公开证据描绘、比较或验证一种经营业态，或在有内部原始指标时进入受控决策分析。
Owner: PAISHU Knowledge Steward；active dispatch owner 为 `paishu-coo-agent`。
Update Trigger: 模式门禁、证据等级、案例来源、行业边界或 Skill 包变化。
Validation: `python3 -B scripts/validate_asset.py`、Skill Factory folder validator、ZIP 与 SHA-256 检查。

## 定位

本资产把“业态”从概念辨析扩展为证据工程与战略验证工作台，但不取代
`../business-format-and-value-chain-boundary/`。后者继续是定义和“业态不等于产业链上下游”的语义内核；本资产只负责案例结构、证据等级、双模式门禁、条件比较、假设和实验。

## 两种模式

- `PUBLIC_RESEARCH`：只使用 E0-E3。最高只能输出业态画像、条件比较、战略假设和验证实验；不得给出“最佳业态”、盈利承诺、因果结论、医疗建议或法律/政策判断。
- `INTERNAL_DECISION`：必须存在与问题直接相关的 E4 内部原始指标。没有 E4 就返回 `WAITING_E4` 和数据清单，不得伪装成决策建议。

## 六个核心行业

零售、餐饮、电商、文旅、服务业、大健康。大健康进一步区分医疗服务、医药零售/履约、互联网医疗/健康管理；医疗合规结论、医疗建议和个人健康数据均不进入公共案例包。

## 目录

```text
source/source-registry.json        官方来源登记
cases/public-cases.json            12 个 E2 公开案例
cases/synthetic-boundary-cases.json 12 个 E0 合成边界案例
kb/01-workbench-method.md          双模式工作流
kb/02-case-schema-and-evidence.md  案例字段与 E0-E4
kb/03-healthcare-boundary.md       大健康专门边界
governance.md                      权威、禁区与生命周期
governance/evaluation-manifest.json 冻结评估
skill-source/business-format-strategy-workbench/ 未安装 Skill 源
```

## 当前状态

- 知识资产：`active`
- Skill：已提升至 Canonical Portable，并与 Live execution mirror 字节一致；仍为 `explicit-only`
- Vector：内容审核通过后提升为 `active-default-retrieval`，并按 active 状态增量同步至 `paishu-global-v2`
- Fresh host-session discovery：`current-host-session-pass`
- Current：未重建；restore、freshness、checksum 与 final release 均未执行

<!-- PAISHU_META updated_at=2026-08-06T00:46+08:00 last_verified_at=2026-08-06T00:46+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
