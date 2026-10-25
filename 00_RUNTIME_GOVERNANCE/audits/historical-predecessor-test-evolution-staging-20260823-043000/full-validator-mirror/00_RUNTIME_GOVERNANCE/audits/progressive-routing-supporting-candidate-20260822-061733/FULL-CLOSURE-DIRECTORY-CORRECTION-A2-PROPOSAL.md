# PRINT-IMAGE-DIRECTORY-CORRECTION A2

状态：`partial_requires_handler_evolution`；`mutation_authority=false`。

## 结论

当前 executor 可以 hash 文件或目录，但不能在 rev111 的一个现行 A3 approval 中合法表达“先创建 root，再创建 agents/references，再写八文件”的有序多父目录事务：approval 预检要求当前父目录可解析，而两个嵌套目录的父目录目前不存在。三个独立 slice 也必须逐 slice fresh 绑定，不能预先共用当前 approval。

因此选择最安全策略：提出一个独立、精确的 tree-promotion handler，不修改当前 engine/catalog，不批准 rev111。该 handler 必须绑定 absent root、三个目录顺序和完整八文件 manifest，在同父 staging 中拒绝 symlink/额外文件，以 no-overwrite 方式发布完整树；通过独立测试后重新 fresh Audit、Queue rebind 和 apply authorization。

## 新增目录 targets

1. `portable-runtime/.codex/skills/print-image-reconstruction`：absent，`pre_mode=null`，父目录已存在。
2. `.../print-image-reconstruction/agents`：absent，`pre_mode=null`，顺序在 root 后。
3. `.../print-image-reconstruction/references`：absent，`pre_mode=null`，顺序在 root 后。

三个目标均要求 no-symlink、no-overwrite、no-delete。

## Digests

- 原 99-target digest：`9693e2fe51f656a3c47abf28d24a7af3123b7e99fb14ef5f96b518a42d967f78`
- 新 102-target digest：`8954c2d2e311d057c5e54e1d29138aee4a691bd56015b183de27d8f2be7474e6`
- Directory-correction plan digest：`3b339da3db9c28def69eb4b452acdcb48496d9fa022ef44a43d46159e1758ffe`
- JSON proposal SHA-256：`b8901aad684b95360fda28eeecef5b342549fe46e99a222fb3f93afdda7581ee`

Queue 保持 rev111 / WAITING_APPROVAL / SHA-256 `a541a3284b4033cbd794175b37dc1da5c43ffaa13269c540962fc77110fddd5e`，无 lease。Fresh Audit artifact-set 为 `de4260d4613bf668e8fade2d71a5b39548ad796046492f853578a9472ad02281`；post-audit path 继续使用修正后的 `PAISHU-Codex-Global-Audit-20260822-163000`。

## 唯一推荐授权句

> 我批准 PRINT-IMAGE-DIRECTORY-CORRECTION 的安全前置事务：绑定 Queue rev111 SHA-256 a541a3284b4033cbd794175b37dc1da5c43ffaa13269c540962fc77110fddd5e、fresh Audit artifact-set de4260d4613bf668e8fade2d71a5b39548ad796046492f853578a9472ad02281、修正后的102-target digest 8954c2d2e311d057c5e54e1d29138aee4a691bd56015b183de27d8f2be7474e6 和 plan digest 3b339da3db9c28def69eb4b452acdcb48496d9fa022ef44a43d46159e1758ffe；仅实现并验证 proposal 所述 exact tree-promotion handler，使其对 absent print-image-reconstruction root、agents、references 与完整8文件树执行 fail-closed no-overwrite staging/atomic publish；不得在本事务 approve rev111、创建目录、提升 Skill、写 Live/Current、删除、安装、调用 provider、发布、改权限或执行 restore apply；handler通过独立测试后必须 fresh Audit、Queue rebind 与新的 apply authorization。

本轮未 approve、apply、创建目录、请求平台权限或写 Portable/Live/Current。
