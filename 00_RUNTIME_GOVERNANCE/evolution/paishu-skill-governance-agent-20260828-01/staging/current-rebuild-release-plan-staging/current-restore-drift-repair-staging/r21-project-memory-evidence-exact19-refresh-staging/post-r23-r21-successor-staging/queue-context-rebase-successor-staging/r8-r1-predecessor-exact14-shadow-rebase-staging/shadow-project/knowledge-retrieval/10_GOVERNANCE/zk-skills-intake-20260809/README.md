# 站酷 Skills 外部来源治理包

## Read When

当要检查来源权利、风险、结构异常、去重、方法去向或向量投影边界时读取。

## Owner

PAISHU CDO + Knowledge Base Architect + Rule Governor。

## Update Trigger

外部 ZIP、许可证线索、风险审查、方法去重关系或投影状态改变。

## Validation

所有 88 个来源有明确哈希、权利状态、风险状态、处置和目标方法卡；重跑本次结构化解析和知识治理审计。

## Contents

- `source/source-to-method-map.json`：88 条来源与最终方法卡的机器可读映射。
- `source/parser-quality-report.json`：确定性解析的字段覆盖、异常和去重质量信号。
- `kb/license-and-rights-matrix.md`：许可证发现与内部使用边界。
- `kb/risk-and-disposition-matrix.md`：来源处置、脚本/权限风险与不采用项。
- `kb/dedup-and-relationships.md`：字节级重复、方法层合并及现有资产关联。

本资产为 `review`，不进入默认检索；主知识资产的安全重述方法才可被向量投影。

<!-- PAISHU_META updated_at=2026-08-09T02:14+08:00 last_verified_at=2026-08-09T02:14+08:00 authority_scope=project source_hash=sha256:abbcc4eaf4dc3fa3b61551bbf5ab3cddccad535811ed3ede82733dbf45087a1c freshness_status=current supersedes=none -->
