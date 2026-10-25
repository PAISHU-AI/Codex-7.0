# 阶段 3：知识审计契约 A1 冻结计划

负责人：`PAISHU`

状态：候选补丁与负向测试已完成，等待精确计划授权；尚未修改 Canonical Portable、知识根标记或正式审计清单。

计划摘要：`896fbd070ea12d87ee2cf6089a997adc3b2083b720ff251bae51a6f4485e6a5a`

## 问题与修复边界

当前 52 份启用向量文档本身对账正确，但旧 G10 审计仍用历史发布目录路径作为 `external_id`，从而把 52 份有效文档误报为 enabled extras。候选修复新增可选的显式审计清单，按稳定 `knowledge_id.md` 与正式 Markdown 原始字节 SHA-256 对账；旧 `publish_root` 和 YAML `manifest` 完整保留，未配置新字段的知识根继续走旧逻辑。

## 精确目标

共 5 个目标：CEO Agent 审计脚本、对应测试、知识治理契约、知识根标记，以及新增的 52 文档当前审计清单。Live、Current、数据库、向量集合、Provider、模型、维度、Schema 及文档启停/删除全部排除。

## 隔离验证

- 单元测试：28/28 PASS，覆盖正向、重复 external_id、路径越界、软链接/缺失、原始 SHA 漂移及旧 YAML 回退。
- 清单唯一性：52 external_id / 52 knowledge_id / 52 canonical paths。
- 真实只读服务对账：source 52，database 1375，missing 0，changed 0，enabled extras 0，disabled extras 1323，unknown 0。
- G10 结果：`synced_with_disabled_extras`，findings 0，repair plan 0。

正式计划摘要、前后哈希、输入哈希和授权文字以同目录 `AUDIT_CONTRACT_A1_PLAN.json` 为准。
