# 全局向量审计合同口径发现

- 审计模式：read-only
- 证据摘要：`sha256:a392a4997667ae9def3c540e31fa949061f5f0e055249df8db6b314284f43139`
- 当前服务实际状态：v4 集合健康，52 份 enabled 已经通过独立全量哈希、元数据和检索验收。
- 旧审计结果：`KG-VECTOR-ENABLED-EXTRA=52`、`missing=0`、`changed=0`、`unknown=0`。
- 根因：`.paishu-knowledge-root.json` 仍将历史 `10_GOVERNANCE/vector-publish/` 的 91 条旧记录作为活动 publish root；审计合同使用 publish-root 相对路径作为 external_id，而当前正式 52 份使用稳定 `knowledge_id.md` external_id。
- 禁止错误修复：不得通过禁用或删除当前 52 份来消除告警。
- 正确修复方向：为 manifest 增加显式 external_id 合同，生成当前 52 份权威发布清单，并在不修改数据库文档的情况下升级审计源口径；该动作属于独立 Runtime/Portable 治理计划，需要另行授权。
- 当前权限：`mutation_authority=false`；本记录没有修改 Runtime、Portable、Live、数据库或向量。

<!-- PAISHU_META updated_at=2026-09-23T01:03:25+08:00 last_verified_at=2026-09-23T01:03:25+08:00 authority_scope=knowledge-governance source_hash=sha256:a392a4997667ae9def3c540e31fa949061f5f0e055249df8db6b314284f43139 freshness_status=current supersedes=none superseded_by=none -->
