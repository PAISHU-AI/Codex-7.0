# 五份独立政策卡新增目录差异审计收据

- 验收时间：2026-09-26 13:38（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 上游：[五卡正式入库预检](HEALTH_POLICY_FIVE_INDEPENDENT_LANDING_PREFLIGHT__20260926.md)。本收据只覆盖**新 ID 的全局目录差异审计能力**，不代表来源/权利核准、正式 SOURCE 登记、JD 条目分配、r09 台账能力、A1 授权或向量发布。

## 新增能力与反例

- [只读审计器](../../../scripts/audit_independent_policy_catalog_delta.py)真 SHA-256 `4ffdffcaab2258681d0c48b7efd71999ab8ce489556dddcc9945f35b9d361e5f`；[六项测试](../../../tests/test_audit_independent_policy_catalog_delta.py)真 SHA-256 `882206b48907eb4def1187bc5e25df3f7fdb1be76b94e563749b4e29e076bef5`。
- 审计器先锁定当前 `catalog.json` 真实前态 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`，再从**实际知识根**只读重建待验目录；没有 `--apply`、复制、替换、索引更新或数据库接口。
- 只接受指定五个新 `KB-81-*` ID 对应五个新 81 类资产、五个实际来源字节 SHA 和五条 1.0 首版；原 763 个目录条目、全部旧 SOURCE/版本/标签成员必须保持相同。五卡限 `review/pending_review/internal`、`owner=PAISHU`、`last_verified_at=null`，不接受擅自 `active`。
- 六项测试覆盖正例、旧文档漂移、旧标签被更改、SOURCE 字节不符、擅自激活、第六 ID 混入及版本链漂移；与既有目录/旧五 ID 台账测试合跑 **35/35 通过**。本机当前正式五卡尚未创建，直接运行审计器按预期返回 `document_identity_delta` 与 `mutation_authority=false`，而不是伪报通过。

## 当前验收与剩余门

全库 Markdown-first 仍为 80 资产、853 来源、782 正式 MD、320 索引、0 error；知识 Skill 验证 0 error；在线 G10 0 Finding、0 mutation，活动向量 80/80，`changed_documents=missing_documents=enabled_extras=0`。r08 JSON 真 SHA `3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`，根 marker 真 SHA `fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`，均未改。

此审计器**不是**新 ID 目录生成/原子替换器，也不生成 r09；当前工作区的既有目录生成器只写新目录，旧五 ID 台账引擎只处理版本替换。还需单独实现、测试和批准新资产四索引＋全局八件目录＋r09 的完整事务及备份/失败恢复。今日网页复读仅有 Portland 两条市条例与发改委规划通知成功；中央基药页仍 403，上海规划、药占比页面超时，工信部 PDF 在该工具不可访问。既有候选中的先前可读证据保留为历史核验，不能把本次访问失败改写成事实失效，也不能把旧来源身份冲突当作已解决。

<!-- PAISHU_META created_at=2026-09-26T13:38:57+08:00 updated_at=2026-09-26T13:38:57+08:00 last_verified_at=2026-09-26T13:38:57+08:00 authority_scope=project-governance-evidence source_hash=sha256:4ffdffcaab2258681d0c48b7efd71999ab8ce489556dddcc9945f35b9d361e5f freshness_status=current supersedes=none superseded_by=none -->
