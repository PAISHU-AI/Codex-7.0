# G08按用户授权处置收口

决定时间：2026-10-08T04:39:02.421725+05:30。本次整改任务的最后一项G08追索要求，已由Root依据用户对推荐方案的继续执行授权登记为 `closed_by_user_disposition` / `retired_requirement`。

## 当前结果

- 已完成工程修复、内部Current交付、指定现存记忆备份和已冻结清理范围，继续沿用各自实物验收。
- 不再要求本任务把Host生成态记忆与Portable历史副本做全树历史原始字节一致，也不再为同一要求反复扫描、重建或请用户批准。
- 保留所有现存记忆、备份、原会话和业务资料。本次记忆删除0、覆盖0。
- 新鲜有效规则优先，但按照权威来源、实际验证和替代关系判断；没有证明完整替代的旧记忆保留。不得仅凭mtime或字数删旧。
- 七份旧版本此前已明确放弃恢复；此决定另行结束G08本任务追索，未伪造七份原文。

## 真实状态边界

`raw_parity_passed=false`，`memory_settlement_accepted=false`。原生队列仍为R254 PARTIAL/CLOSEOUT，原字节和旧失败记录保留。此处完成的是**本次整改任务按用户决定收口**，不是G08技术修复成功、宿主记忆恢复成功、原生队列COMPLETE或无条件全系统技术全绿。

公开分发、外部账号与后台provider等既有证据范围没有扩大。本次没有修改Canonical、Live、Current、Host数据库或引擎，也没有通过修改检测器掩盖差异。

## 授权解释

用户先提出“如果不能就清理阻塞项”，在助手明确推荐“取消G08历史字节要求、保留现存资料”后，进一步要求“继续干，我授权给你……不要再让我审批”。Root在这一连续上下文中选择并执行已说明的推荐方案；未声称用户点击了选项，也未把用户原话改写为“字节一致性通过”。原话与解释分别记录于[决定原件](G08-USER-DISPOSITION-20261008.json)。

## 验收与历史

- [实际工程及23项处置总表](REMAINDER23-CLOSEOUT-20261008.md)
- [清理独立实物验收](ROOT-REMAINDER-INDEPENDENT-ACCEPTANCE-20261008.json)
- [指定记忆备份验收](MEMORY-BACKUP-ACCEPTANCE-20261008.json)
- 原Queue、两份备份ZIP、Current六文件在决定记录中绑定前态SHA。
- CURRENT_RUNTIME和DELIVERY-INDEX只追加新首节，原字节作为完整后缀保留。
- 独立复核与写后保护检查记录于同目录的验收回执；未经该回执不能把待核记录当已独立验收。

<!-- PAISHU_META updated_at=2026-10-08T04:39:02.421725+05:30 last_verified_at=2026-10-08T04:39:02.421725+05:30 authority_scope=project source_hash=sha256:52e1f625615c2f37a10827713b84df38fe2fce3b23026adeea5c70c95e68391f freshness_status=current supersedes=G08-active-pursuit-only superseded_by=none -->
