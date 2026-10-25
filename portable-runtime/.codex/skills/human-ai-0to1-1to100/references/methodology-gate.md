# Methodology Gate v2
“达到1”不等于真理成立，而是达到声明范围内的可控发布条件。

## 三轴门槛
### Logical Readiness
问题、目标函数、变量、假设、规则、分支、边界、失败条件和反馈能驱动行动；核心规则至少经历反例/替代解释检查。
### Evidence Readiness
关键事实/因果规则有 Evidence Ledger；证据强度、局限、冲突和适用范围明确；关键假设进入 Assumption Register。
### Operational Readiness
风险、可逆性、停止条件、人工升级点、监控指标明确。高风险/不可逆任务关键证据不足则阻塞；低风险可逆任务可标记 experimental 后受控执行。

## 发布结果
- blocked：不能进入1→100；
- experimental：逻辑可执行但证据有限，只允许受控试验；
- operational：当前范围和风险下可规模执行；
- validated-in-scope：在声明范围内有较强重复证据，但不得外推为普遍真理。

发布必须附：版本、范围、成熟度、关键证据、未决假设、已知失效条件、监控指标。

## Next-Read 发布交接契约

向工厂交接时，保持上述四级发布结果，不把它映射为起念四态。methodology_release产物至少携带：实际方法内容/可读位置、独立方法版本、范围、目标与非目标、变量/规则/分支、证据账本、关键假设与反例、失败/停止条件、三轴门槛判断、成熟度和必要人类裁决来源。Skill套件3.0.0不等于用户的Methodology V1必须升级成3.0。

H_TO_FACTORY只接收experimental/operational/validated-in-scope，且用户确需Skill、必要发布裁决已确认、允许本地写入/打包；experimental必须保留受控试验范围。未满足时留候选/awaiting_decision，或H_RETURN_BLOCKED回报原工厂。只读审查用H_RETURN_REVIEW，不需要假装门已通过。已有有效裁决不重复询问。
