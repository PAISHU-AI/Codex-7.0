# Mac/Win 同事包三次刷新发布回执 — 2026-09-25

本机 `输出/资产包工作区/Mac/`、`Win/` 各六个正式文件已按最新 Canonical Portable 再次替换。前次发布后，独立任务更新了 `portable-runtime/.codex/hooks/` 中的 Stop Hook 源文件，导致同事包来源指纹变化；本次只重建交付衍生包，不改动源 Runtime。

| 交付面 | ZIP | SHA-256 |
|---|---|---|
| Mac | `输出/资产包工作区/Mac/Codex-HONE-Colleague-Mac.zip` | `ff495eb94c627db114fe12cdf1437f3f9604e656655b231479edad1f26dd8e5a` |
| Win | `输出/资产包工作区/Win/Codex-HONE-Colleague-Windows.zip` | `c33aec74ac84a64bb45676701891946256e98b4b3ac965c3a975e474dcdafc2c` |

- 精确计划：`00_RUNTIME_GOVERNANCE/audits/colleague-refresh-plan-20260925-v3.json`，SHA-256 `16960c7c39e72771c48d52b7a564d4361f9936972682f0d4aa264821e036ab5f`。发布前 Portable、personalize、构建来源及 12 个正式目标前哈希匹配；发布后 12/12 后哈希一致。
- 两包各有 3,121 个文件；profile/restore contract、17 项 package 测试、ZIP CRC、校验和、包卫生及正式交付面单版本校验通过。13 份本批 Skill 的 LICENSE 与 Portable 逐字节一致，各包保留独立 `RIGHTS-NOTICE.md`；通信偏好 1.9 与 COMM-007 存在，退休品牌命中 0。
- 每包包含两份 Stop Hook 源文件；本验收不声称它们已在收件人 Host 被信任或自动激活。Mac 在临时 HOME 实际安装成功，目标工作区、许可证和 Hook 源副本存在。Windows 实际安装仍为 `manual_check`（本机无 `pwsh`）。
- 未修改 Current、Portable、Live、Host Memory，未上传互联网或向收件人发送。本回执不证明 Current 或全运行时发布闭环。
- 发布后再次核对 12/12 后哈希，再删除本任务隔离候选目录 `/private/tmp/paishu-colleague-refresh-20260925-03`。Closeout 只生成 `memory_staging/post-delivery/20260925-233805-298786-Mac与Windows同事包三次刷新发布.md` 的 `mutation_authority=false` 提案和只读残留报告；未清理其他路径。

<!-- PAISHU_META updated_at=2026-09-25T23:38:34+08:00 last_verified_at=2026-09-25T23:38:34+08:00 authority_scope=project source_hash=sha256:16960c7c39e72771c48d52b7a564d4361f9936972682f0d4aa264821e036ab5f freshness_status=current supersedes=00_RUNTIME_GOVERNANCE/audits/colleague-package-refresh-20260925-v2.md superseded_by=none -->
