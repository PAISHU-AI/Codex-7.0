# Mac/Win 同事包刷新发布回执 — 2026-09-26

本机正式交付面 `输出/资产包工作区/Mac/` 和 `Win/` 各六个文件已按最新 Canonical Portable 重建并替换。前次交付之后，个人 CEO Agent 的 V11 引擎源提升使完整 Portable 来源指纹改变；本次只更新同事包衍生物，不改动 Portable、Live、Current 或 Host Memory。

| 交付面 | 正式 ZIP | SHA-256 |
|---|---|---|
| Mac | `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip` | `c4cfb5d56571da6a7a12606a050bc5a9cf362cb94ab860c8a2a7ba8bc57a80c0` |
| Win | `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip` | `a3d3296a491ff61e75e0d39c4b84565b136b9e5ab099aac39a1007e3bc678394` |

- 精确计划：`00_RUNTIME_GOVERNANCE/audits/colleague-refresh-plan-20260926-v1.json`，SHA-256 `161f136be79a8056be070c4559a3e386b13c56781ddbd06f65606024cc94ef18`。发布前 Portable、personalize、八份构建来源与 12 个正式文件前哈希全部匹配；发布后 12/12 后哈希一致。
- 隔离构建的 profile/restore contract、17 项 package 测试、两包 ZIP CRC、校验和、包卫生、正式交付面单版本规则通过。每包 3,121 个文件；13 份本批 Skill 的 LICENSE 与 Portable 逐字节一致，各保留独立 `RIGHTS-NOTICE.md`，退休品牌命中 0。
- Mac 安装脚本未因本次个人 Agent 变更而修改；前一发布轮次的临时 HOME 实际安装通过。本轮未重跑该相同安装路径。Windows 实际安装仍为 `manual_check`，本机无 `pwsh`。
- 两包包含 Stop Hook 源文件，但不声称收件人 Host 已信任或激活。未上传互联网，也未发送给收件人。本回执不证明 Current 或全运行时发布闭环。
- 交付收尾脚本已运行：仅建立 `mutation_authority=false` 提案 `memory_staging/post-delivery/20260926-001742-326384-Mac与Windows同事包刷新发布.md`，并只读列出 34 个清理候选；未同步记忆或执行清理。正式 12/12 文件后哈希复核通过后，本次 `/private/tmp/paishu-colleague-refresh-20260926-01` 构建暂存已移除。

<!-- PAISHU_META updated_at=2026-09-26T00:17:57+08:00 last_verified_at=2026-09-26T00:17:57+08:00 authority_scope=project source_hash=sha256:161f136be79a8056be070c4559a3e386b13c56781ddbd06f65606024cc94ef18 freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/audits/colleague-package-refresh-20260925-v3.md superseded_by=none -->
