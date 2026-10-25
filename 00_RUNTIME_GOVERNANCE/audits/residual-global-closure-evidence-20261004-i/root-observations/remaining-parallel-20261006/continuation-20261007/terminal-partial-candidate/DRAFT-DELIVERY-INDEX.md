# 本阶段交付索引更新草稿 — 2026-10-07

此文件仅为Root定稿草稿；链接基准是本候选目录，移至正式索引目录时须重新计算。
本轮真实六门与terminal最终验收待Root填写。

本阶段可完成内容已整理。以下是现有 Current 六件的直接入口，
没有新增 ZIP 或复制交付包。**仅限已验收的内部使用；不含 Host 记忆恢复，
不代表全局100%通过或公开分发许可。**

## 现有六件

| 文件入口 | 实际用途 |
|---|---|
| [PAISHU-Codex-Current.zip](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.zip) | 内部使用的完整Current交付包：代码、Skills、Custom Agents、Agent Skills及当前runtime prompt；不恢复Host记忆。 |
| [PAISHU-Codex-Current.SHA256.txt](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.SHA256.txt) | ZIP的SHA-256校验侧车，用于核对下载/复制后的包字节。 |
| [PAISHU-Codex-Current.install.sh](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.install.sh) | 新Mac安装入口；解压到临时目录后依次调用restore --dry-run、--apply与verify。现机Live已同步，本次无需运行。 |
| [PAISHU-Codex-Current.install.sh.SHA256.txt](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.install.sh.SHA256.txt) | 安装脚本的SHA-256校验侧车。 |
| [PAISHU-Codex-Current.system-prompt-runtime.txt](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.system-prompt-runtime.txt) | 交付的V7.0 runtime prompt文本，与当前已验收包匹配。 |
| [PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt](../../../../../../../%E8%BE%93%E5%87%BA/%E8%B5%84%E4%BA%A7%E5%8C%85%E5%B7%A5%E4%BD%9C%E5%8C%BA/Current/PAISHU-Codex-Current.system-prompt-runtime.txt.SHA256.txt) | runtime prompt文本的SHA-256校验侧车。 |

本轮ZIP已实际替换：`e874e1449b35f4a58b31c76f78e160d93f7a80ef58dcb71e110bb55f97a84905`。
旧ZIP为`c8952900319354937f6a2809871a591bed0b6b220fa4ed6b0b72aa2928f5d32f`，不保留第二包。
六件完整 SHA-256、大小和实核结果见 [DELIVERY-MANIFEST.json](DRAFT-DELIVERY-MANIFEST.json)。

## 安装入口

现机 Live 已同步，本次交付无需再安装或重启。
安装器用于新 Mac 迁移；在目标环境和精确写入范围已获授权后，
从六件所在目录使用现有入口：

```bash
bash PAISHU-Codex-Current.install.sh
```

脚本默认读取同目录 ZIP，临时解压后依次执行包内
`bash scripts/restore_on_new_mac.sh --dry-run`、
`bash scripts/restore_on_new_mac.sh --apply`、
`bash scripts/verify_restored_runtime.sh`。
实际会写入目标机 `$HOME/.codex` 与 `$HOME/.agents` 的代码运行时，
成功后提示重新打开 Codex；这不是只读检查。
包内真实说明入口为 `PAISHU-Codex-Current/RESTORE_ON_NEW_MAC.md`。
Host `$HOME/.codex/memories` 仅观察，不创建、复制或覆盖；
`memory_restored=false`。目标机的外部服务需要分别重新认证。
本次没有执行安装或重启。

## 已完成并验收的范围

- 修复过期 Root context 的只读 inspect、成功阶段 fresh 同Source续接，
  以及经过独立Root绑定的Source/Current迁移和闲置阶段精确替换；
  保留旧失败、原任务、快照和父epoch历史。
- package-only Host动态观察保持明确且受限的追加规则；
  原始完整清单与raw差异继续报告，原文件修改/删除等仍拒绝。
- 上轮Current构建与固定六门曾按原范围通过。本轮Source7、Live7、derived14
  与新Current构建已由Root真实执行；CRC12140及Source7投影通过。
  completed-epoch-replace实际R224→R225，新attempts为空，旧历史完整保留。
  本轮真实固定六门、终结PARTIAL及独立验收结果：**待Root填写**。
- 18个注册Agent均有真实Host调用与返回；14项fixture通过、4项合同拒绝，
  未将角色调用结果当作后台推理模型或完整业务E2E证明。
- fingerprint、一次repetition记录、只读query、knowledge-only路由与
  handoff SKIPPED已形成独立收尾证据，原native任务状态保持。
- 用户归属声明、两项外部连接认证和既有六件临时包处置按原范围结算；
  未扩大为全部公开版权或全部资源权限。

验收与结算入口：

- [Current实际构建与固定六门独立验收](../../../ROOT-IDLE-20261006-REQUIRED7-INDEPENDENT-ACCEPTANCE.json)
- [Current六件实物、CRC及源码投影](../../../ROOT-IDLE-20261006-CURRENT-PHYSICAL-ACCEPTANCE.json)
- [R224同Source续接独立验收](../../../ROOT-CONTINUE-20261007-R224-INDEPENDENT-ACCEPTANCE.json)
- [18个真实Agent调用独立验收](../../../ROOT-IDLE-20261006-AGENT18-INDEPENDENT-ACCEPTANCE.json)
- [独立同run收尾结果](../../closeout-independent/INDEPENDENT-CLOSEOUT-SUMMARY.json)
- [原始Finding结算](../ORIGINAL-FINDING-RESIDUAL-SETTLEMENT.json)
- [结算的Root独立验收](../ROOT-SETTLEMENT-INDEPENDENT-ACCEPTANCE.json)
- [两项现成外部连接认证元数据](../cio/CONNECTED-ACCOUNT-ACTUAL-METADATA.json)
- [六件临时包既有处置验收](../../../ROOT-REMAINDER-20261006-EXTERNAL6-HISTORICAL-AND-PHYSICAL-ACCEPTANCE.json)
- [Host Memory支持问题单（未发送）](../HOST-MEMORY-SUPPORT-REQUEST.md)

## 剩余以后核对

- **G08原始Host/Portable记忆字节一致仍未解决。** 实际raw233是输出行数，
  含目录折叠；不等于233个缺失文件。历史287个展开差异regular文件
  只属于该固定样本。旧7份摘要精确字节在已查来源内仍未找到，
  不能凭SHA或更新摘要冒充恢复原件。
- 当前未发现受支持的Host精确字节export/restore执行接口。
  支持问题单已准备、未发送；不假设现有UI提供记忆导入入口。
- 后台推理模型/provider元数据、预期账号绑定、全部外部资源权限、
  全局隐私及整个包的公开分发许可，按原证据边界留待核对；
  不为G04新增密码学证明要求，也不将这些边界改报为通过。
- terminal-partial/continue-partial候选已通过限定审查并正式晋级，
  本轮生产六门及终结尚待Root实际结果。不得提前声称PARTIAL事务完成，
  更不得声称Queue COMPLETE或全局100%；原G08残余及正规续接关系继续保留。

本索引与清单只组织现有产物与证据；不授予安装、Host记忆写入、
外部发送、权限变更、发布或新后台任务权限。
