# 业态战略工作台治理

Read When: 新增案例、改证据等级、修改模式门禁、编译或考虑安装本 Skill 时。
Owner: PAISHU Knowledge Steward + Rule Governor；active dispatch owner 为 `paishu-coo-agent`。
Update Trigger: 源披露、案例状态、行业范围、安全边界或包哈希变化。
Validation: source registry、case schema、evaluation、结构、导航、长度、ZIP 与 checksum 全部通过。

## 1. 权威链

1. `../business-format-and-value-chain-boundary/` 是业态定义与产业链边界的语义内核。
2. 本目录的 source registry 和 case corpus 是工作台源知识权威。
3. `skill-source/` 是项目源候选；`.skill` 是分发派生物，不能反向修改源知识。
4. 当前候选已按计划提升至 Canonical Portable 并镜像到 Live；Current 仍未重建，Portable/Live 均不能反向改写本知识源。

## 2. Asset decision

现有概念 Skill 只做定义、辨析、分类和术语纠错；它明确不决定商业可行性。本工作台增加证据等级、案例工程、双模式和实验设计，触发与输出契约不同，故为 `new-skill`，不是把概念内核膨胀为万能 Skill。

## 3. 双模式硬门禁

- `PUBLIC_RESEARCH` 只接受 E0-E3；输出类型白名单为画像、条件比较、战略假设、验证实验、未知与冲突。
- `INTERNAL_DECISION` 对决策问题必须有 E4。E4 缺失、口径不一致、时间窗不齐或不可合法使用时，一律 `WAITING_E4`。
- E4 只可使用获授权、去标识或聚合的内部经营指标；个人健康数据、患者病历和可识别医疗信息不进入工作台语料。

## 4. 禁止推断

不得输出盈利承诺、自动“最佳业态”推荐、医疗建议、法律/政策判断、从相关性到因果的跳跃、从单一公司到行业规律的外推，或把公司自述当作独立效果验证。E2 只能证明公司在特定地区与期间正式披露了某种经营形态。

## 5. 公开案例治理

每案必须绑定公司、业务线、地区、期间、来源类型、URL、发布日期、观察日期、证据等级、允许用途、禁止推断、冲突与未知。来源更新后先标记 stale，再复核；不允许静默沿用旧披露。

大健康公开案例只保留经营形态事实。医疗服务、药房零售/履约、PBM、虚拟医疗、健康管理可以分类；诊断、疗效、安全性、合规结论、处方建议和个人健康数据不可进入案例包。

## 6. 生命周期边界

- 资格路径：经验证的 `user-sponsored-direct`；不伪造 3 次/2 独立运行证据。
- 候选默认 `explicit-only`、code-light、stdlib-only validator、无外部依赖、无认证、无远程写入。
- 当前授权已完成 Portable promotion、Live sync/install、fresh host-session discovery、内容审核与 `review -> active` 检索提升。Current rebuild、删除、provider 写入仍被禁止。

<!-- PAISHU_META updated_at=2026-08-06T00:46+08:00 last_verified_at=2026-08-06T00:46+08:00 authority_scope=project source_hash=unknown freshness_status=current supersedes=none -->
