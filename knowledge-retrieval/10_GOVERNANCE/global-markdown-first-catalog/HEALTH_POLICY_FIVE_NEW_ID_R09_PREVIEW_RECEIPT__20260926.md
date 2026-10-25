# 五份独立政策卡新 ID 的 r09 只读预演收据

- 验收时间：2026-09-26 13:46（Asia/Shanghai）；知识库唯一负责人：PAISHU。
- 上游：[五卡新增目录差异审计](HEALTH_POLICY_FIVE_ADD_ONLY_CATALOG_AUDIT_RECEIPT__20260926.md)。本收据只证明**后继台账内存构造与拒绝门**，不是正式 r09 文件、知识入库、A1 批准、来源权利或向量发布。

## 已实现与实测

- [只读 r09 预演器](../../../scripts/preview_independent_policy_r09.py)真 SHA-256 `4c729588d95b6fdc0b68273abdcf8625c34b9e2b315e2802361bdfe3573ff3f3`；[五项新测试](../../../tests/test_preview_independent_policy_r09.py)真 SHA-256 `932c347c08feb9734faf00a87fdb4bd67926a7aa15983e5a6fb254bb10c49bdd`。
- 预演器先检查 r08 真 SHA、旧全局目录真 SHA、业务时区日期、已有五卡目录差异审计，再把五条新的 `review/pending_review/internal` 记录**仅在内存中**附到旧台账。旧 763 行逐字段保持，新卡须有真实文件/来源字节、标准目录与四索引、全局八文件一致，并拒绝第三方插页或来源访问级别不一致。输出只有预演摘要和规范 digest；无 `--apply`、不写 r09 JSON/MD。
- 五项新测试覆盖五条 review 成功追加且旧行不变、受保护的向量清单输入漂移、业务日期错配、第三方插页标记、旧台账篡改。与前一轮目录审计及既有目录/旧五 ID 台账测试合跑 **40/40 通过**。
- 在当前五卡未正式落盘的现场，CLI 返回 `document_identity_delta`、`mutation_authority=false`，符合预期；不能将单元测试中的合成五卡算作本机入库。

## 现时边界

全库 Markdown-first 仍为 80 资产、853 登记 SOURCE、782 正式 MD、320 索引、0 error；知识 Skill 0 error；在线 G10 0 Finding、0 mutation、活动向量 80/80。全局 `catalog.json`、r08 JSON 与根 marker 真 SHA 分别保持 `99bf2b59a153ede35456f18bece93ad9da3ff5f631bc0c9692eee3577d6c907f`、`3844dafd3fac01d24e196d228d7f9ed57c02e5fdd5a32a339fcfdb95a360f609`、`fc3c661babc8a79900f906ea732aa01a9a61b80dc0de0d570b310b88efd69413`。

尚缺正式五卡真实 SOURCE/权利与逐句归因、JD 号位/ID 的正式登记、全局目录八文件的受控原子更新，以及 r09 双文件的**有授权写入与失败恢复事务**。本预演器不会替这些门作决定；旧五份报告维持原 ID 和 review，当前 80 份向量保持不变。

<!-- PAISHU_META created_at=2026-09-26T13:46:28+08:00 updated_at=2026-09-26T13:46:28+08:00 last_verified_at=2026-09-26T13:46:28+08:00 authority_scope=project-governance-evidence source_hash=sha256:4c729588d95b6fdc0b68273abdcf8625c34b9e2b315e2802361bdfe3573ff3f3 freshness_status=current supersedes=none superseded_by=none -->
