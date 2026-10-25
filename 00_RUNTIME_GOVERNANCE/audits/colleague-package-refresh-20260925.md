# Mac/Win 同事包刷新发布回执 — 2026-09-25

- 范围：仅本机 `输出/资产包工作区/Mac/` 与 `Win/`，各六个既有目标文件；未触碰 Current、Canonical Portable、Live、Host Memory，也未向互联网上传或向收件人发送。
- 原因：此前两包仍含旧版 `communication-style.md`；当前 Canonical Portable 已是 1.8，并包含 COMM-007。
- 精确计划：`00_RUNTIME_GOVERNANCE/audits/colleague-refresh-plan-20260925-v1.json`，SHA-256 `9ef2e2cecbdc2b95f23426006d5e73c59b5ad991820beba58014c5a1f591cf2c`。发布前，Portable、personalize 与八份构建来源指纹、12 个正式文件前哈希、12 个阶段文件哈希全部匹配；发布后 12/12 后哈希匹配。

| 交付面 | 正式 ZIP | SHA-256 |
|---|---|---|
| Mac | `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip` | `5a8530eaefba528cd95a2595b48de1edd8301226f6d83265ba437cecf969edae` |
| Win | `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip` | `073cd583654e6f004999ca7c34f0914f48f228756d6712da783817923325f96e` |

## 验收

- 隔离构建的基础同事包 profile 与 restore contract 均通过；17 项 package profile 测试通过。
- 两个 ZIP 各 3,115 个文件，CRC 正常，含本批 13 个 Skill 的 LICENSE、独立 `RIGHTS-NOTICE.md`、通信偏好 1.8 与 COMM-007；退休品牌标识命中 0。
- 两包及各自安装脚本、外置运行时提示词的校验和 sidecar 逐项通过；正式交付面规则 `ok=true`、`errors=[]`，Mac/Win 均只保留一套六文件。
- Mac 安装脚本在临时 HOME 完成实际安装，目标工作区、本批许可证和可填写个人记忆模板均存在。Windows ZIP、校验和、脚本文本与交付面通过；本机无 `pwsh`，Windows 实际安装仍为 `manual_check`。

Current 个人包的正式发布由独立的 CEO Queue 控制，本回执不证明 Current 新鲜度或全运行时发布闭环。未执行回滚或清理 Canonical 来源。发布后核对 12/12 目标后哈希，再删除本任务唯一临时候选目录 `/private/tmp/paishu-colleague-refresh-20260925-01`；closeout 仅生成 `mutation_authority=false` 提案与只读残留报告，未执行残留清理。

<!-- PAISHU_META updated_at=2026-09-25T20:15:00+08:00 last_verified_at=2026-09-25T20:15:00+08:00 authority_scope=project source_hash=sha256:9ef2e2cecbdc2b95f23426006d5e73c59b5ad991820beba58014c5a1f591cf2c freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/audits/colleague-package-release-20260925.md superseded_by=none -->
