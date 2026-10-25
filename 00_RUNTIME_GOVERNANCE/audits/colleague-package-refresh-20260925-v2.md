# Mac/Win 同事包二次刷新发布回执 — 2026-09-25

本机正式交付面 `输出/资产包工作区/Mac/`、`Win/` 各六文件已从当前 Canonical Portable 重新构建并替换。原因是全局进度规则将通信偏好升级为 1.9，并向 `yonghu-preferences` 增加进度卡相关文件；此前两包因此失去来源新鲜度。

| 交付面 | ZIP | SHA-256 |
|---|---|---|
| Mac | `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip` | `f8e8eff544d4d928416752e0b21f377c92b18f2081cddb5be749c2d904abf342` |
| Win | `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip` | `a829e4fc76ab1ee435d905b44355fde7af64fcba39446a025b29baedb8c75d5d` |

- 精确计划：`00_RUNTIME_GOVERNANCE/audits/colleague-refresh-plan-20260925-v2.json`，SHA-256 `bb2444e02f86211e51b259a3d8468d8d3b8fbae8b40370d4e73044fcbdd6c22b`。发布前 Portable、personalize、八份构建来源及 12 个正式目标前哈希均匹配；发布后 12/12 后哈希一致。
- 隔离构建的 colleague profile 与 restore contract 通过；17 项 package 测试通过。两个 ZIP 各 3,121 个文件，CRC 正常，13 份本批 LICENSE 与 Canonical Portable 逐字节一致，各有独立 `RIGHTS-NOTICE.md`；通信偏好 1.9 与 COMM-007 均在包内，退休品牌命中 0。
- 两包及 sidecar 校验和、包卫生、正式交付面单版本规则通过。Mac 在临时 HOME 完成实际安装，目标工作区、许可证及可填写个人记忆模板存在。Windows 在本 macOS 主机无 `pwsh`，实际安装仍为 `manual_check`；包结构、校验和及脚本文本已验证。
- 未修改 Current、Portable、Live 或 Host Memory；未上传互联网或发送给收件人。Current 的发布仍受独立 CEO Queue 控制，本回执不证明 Current 或全运行时闭环。
- 发布后再验 12/12 后哈希，删除本任务唯一隔离候选目录 `/private/tmp/paishu-colleague-refresh-20260925-02`。Closeout 仅生成 `memory_staging/post-delivery/20260925-225351-928091-Mac与Windows同事包二次刷新发布.md` 的 `mutation_authority=false` 提案及只读残留报告；未执行残留清理。

<!-- PAISHU_META updated_at=2026-09-25T22:54:23+08:00 last_verified_at=2026-09-25T22:54:23+08:00 authority_scope=project source_hash=sha256:bb2444e02f86211e51b259a3d8468d8d3b8fbae8b40370d4e73044fcbdd6c22b freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/audits/colleague-package-refresh-20260925.md superseded_by=none -->
