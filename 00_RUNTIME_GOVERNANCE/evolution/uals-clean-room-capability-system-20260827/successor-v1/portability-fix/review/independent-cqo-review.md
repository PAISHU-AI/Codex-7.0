# UALS successor-v1 portability-fix 独立 CQO 复核

结论：`pass`。候选满足“仅正式服务目录即可运行、验证器不写正式树、无 sibling evidence/candidate/evolution/portable-runtime 依赖”的 portability 修复目标，可供 CEO 编写一份**新的、非执行型、精确替换计划**。本复核不是替换计划，也不授予替换或变更权限。

## 冻结对象

- 当前正式目标：28 文件，tree `b15e034c8bf7c3dc13140515747bf1b9e8c2f22bf677e553da1c0467432c75d2`；`verify.py` `5a95888520ad4dc704ef547f35ea3ad5f58d762d9f3a02a4158aed1d6402705d`。
- portability 候选：29 文件，tree `3260ad14fa6104dea720eb68179ed37f1c414527bc41b4031ec8b482cee19194`；inventory `9bdf8e0e409c00f4629a508e32c6222d27575d72164dc0d3a51caf45a58bc977`，逐文件吻合。
- 评估包：5 文件，tree `429faefe2efd68cba3e66816d9a856f64357ef4a7bc041b63cb41670820e31f5`。
- 差分：27 个既有文件字节不变；仅 `verify.py` 改变并新增 `tests/test_verify_portability.py`。

## 复验结果

- 原始回归：49/49；新增 portability：1/1；合并：50/50。
- 候选 `verify.py` 直接入口：退出 0，12 项自动检查通过，前后候选树完全一致。
- 隔离探针：临时根中只有 `formal-service`，无 sibling；tree 前后均为 `3260…194`，stderr 为空，网络/Provider 调用均为 0。
- 重点 successor 探针：5/5；CQO 安全 10/10；load/recovery 3/3；基础安全 5/5。
- 黑盒向量 76/76；能力覆盖 38/38；教育范围缺失检查通过。
- denylist 精确哈希命中 0；本地 credential/endpoint contamination 0；无 Skill、Agent、installer、provider-specific、binary、symlink、temp 形态。
- 新验证器只读取正式服务根内文件并输出 stdout JSON；冻结来源只保留 hash metadata，不复制或读取受保护 evidence、source ZIP 或来源归档。

## 保留的人工边界

以下项目正确保留为 `manual_check`，未被伪装成自动通过：Provider cooperative cancellation、远端 idempotency、CAP-021/037/038 adapter subcontract、语义/来源结构 contamination、Canonical Skill Live parity。

非阻塞残余：隔离验证器不能重新读取外部受保护 evidence；其内部测试为避免递归会跳过 portability 自调用测试，但本次已在外层独立运行 1/1，并完成合并 50/50。

`mutation_authority=false`  
`replacement_authority=false`  
`formal_target_modified=false`

下一安全动作：仅由 CEO 基于上述精确 pre-tree/post-tree 编写新的非应用替换计划；仍不得修改 Formal、Portable、Live、Current、Provider、账号、权限或执行 cleanup。
