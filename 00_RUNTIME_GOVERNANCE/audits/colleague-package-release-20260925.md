# Mac/Win 同事包本机发布回执 — 2026-09-25

## 范围与授权

- 用户在本任务明确确认：本系统的 Skill 可纳入个人包和同事包，并在本机正式交付目录发布；不含互联网公开上传或向收件人发送。
- 本回执只覆盖 `输出/资产包工作区/Mac/` 与 `输出/资产包工作区/Win/` 各六个文件。`Current` 仍由独立的 CEO REMEDIATE Queue 控制。
- 同事包中新增的 `RIGHTS-NOTICE.md` 只为本批 13 个 Skill 的 PAISHU 自有或可许可部分授予收件人内部安装、运行、必要备份和内部适配权限；第三方署名、引用及独立许可证保留。

## 已发布文件

| Surface | ZIP | SHA-256 | 同目录文件 |
|---|---|---|---:|
| Mac | `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip` | `ef4c3c4aff13d1b306411955a785d337af9b30a265f840f0c83048a8bfca6a6c` | 6 |
| Win | `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip` | `1f935843728f4f4ae1e8038b035cb4fca00fed1ecd322335fcf7cc243daac1dd` | 6 |

发布前对 `package-release-plan-20260925-r2.json` 的 18 个正式目录文件前态哈希及 12 个隔离候选文件哈希逐项复核；只替换 Mac/Win 两个目录。初版候选因 `prototype-distiller/LICENSE` 中的退休品牌标识未通过交付面校验，被精确修订版取代。最终包仅删除该许可证中已冻结哈希的历史品牌括号，保留 `Copyright © 2026 by PAISHU` 和其余许可条款。Canonical Portable 与 Live 均未因这项修订而修改。

## 验收

- `python3 -B -m unittest tests.test_asset_pack_profiles`：17/17 通过。
- 隔离构建的基础同事包 profile 与 restore contract 审计通过；Mac/Win 最终 ZIP 的 CRC、13 份本批原始许可证、限定授权说明及退休品牌扫描通过。
- 正式目录 `python3 -B scripts/validate_asset_package_delivery_surfaces.py`：`ok=true`、`errors=[]`。
- 正式 Mac/Win ZIP checksum 与 hygiene 检查均通过；正式 Mac 安装脚本在临时 HOME 中实际安装通过，PAISHU 版权行保留。
- Windows 的 PowerShell 实际安装测试：`manual_check`，本机无 `pwsh`。这不影响已通过的 ZIP 结构、校验和、安装脚本文本及交付面检查。
- `Current` ZIP 哈希仍为 `866b3ba2fe21ce2ec45deb94df45fa71af0a9c877dc689ea684f96afcc7408ce`，尚未重建；不得据本回执宣称 Current 或全运行时发布闭环。

## 变更与后续

- 真实写入：Mac/Win 两个正式交付目录的各六文件、派生包构建/审计脚本、测试、冻结计划及本回执。
- 临时阶段：发布包与隔离候选 ZIP 哈希核对后，精确删除 `/private/tmp/paishu-colleague-rights-review-20260925-01` 至 `-06` 六个本任务临时构建目录；未清理其他路径。
- 回滚：未执行；项目当前交付面实行单版本规则，不留旧包副本。
- 后续：Current 独立通过新鲜 Queue、精确六文件 A2 绑定、包新鲜度、校验和、恢复及发布闸门。
- 发布 closeout：`memory_staging/post-delivery/20260925-164231-123154-Mac-与-Windows-同事包本机发布.md` 仅为 `mutation_authority=false` 提案；残留报告只读，未执行清理。

<!-- PAISHU_META created_at=2026-09-25T16:35:21+08:00 updated_at=2026-09-25T16:43:00+08:00 last_verified_at=2026-09-25T16:43:00+08:00 authority_scope=project source_hash=sha256:f4db639a80f0f26a1111db65c68f8032dfb848100248d47b360f435cad5971b0 freshness_status=current supersedes=none superseded_by=none -->
