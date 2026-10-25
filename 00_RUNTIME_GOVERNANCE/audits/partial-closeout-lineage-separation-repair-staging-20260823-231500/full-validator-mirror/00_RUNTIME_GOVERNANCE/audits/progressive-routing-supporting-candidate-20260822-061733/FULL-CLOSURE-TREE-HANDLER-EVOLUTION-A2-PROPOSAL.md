# FULL-CLOSURE Tree Handler Evolution A2

状态：`waiting_hash_bound_rule_governor`；设计与冻结评估完成，未实施。

## 架构决策

最小非重复位置是现有 `ceo-skill-factory` capability 下的新 standalone handler，而不是 `task_queue.py`、104-task catalog 或 Memory 专用脚本：

- 新 contract：`contracts/portable-skill-tree-promotion.md`
- 新 handler：`scripts/promote_portable_skill_tree.py`
- 新 focused tests：`tests/test_promote_portable_skill_tree.py`
- 最小更新：`contracts/internal-capability-registry.json` 仅增加上述 contract/script pointer，避免孤儿资源。

无需修改 `task_queue.py`、executable catalog 或 `runtime-version.json`。Agent resource tree 和 registry hash 会变化，因此未来 promotion 后仍需 Portable/Live Agent parity、manifest refresh 与 fresh-session discovery。

## Handler 硬契约

绑定 absent root、`.`→`agents`/`references` 三目录顺序、完整八文件 manifest 和 tree digest `b52572a683065161a9284931f74fc2b1cc3c290a9244b91cbbc4d544df1be012`；same-parent staging；拒绝 symlink、extra/missing/traversal/duplicate/case-conflicting entry；no-overwrite；file/directory fsync；atomic no-replace publish；pre-publish failure 只清理本次 staging；绝不删除预存目标；发布后复核 tree digest 与八文件 parity；只允许个人 Portable，禁止 public/colleague redistribution。

## Frozen evaluation

- `TREE-HANDLER-FROZEN-EVAL.jsonl`：3 positive、6 negative、5 adversarial、2 held-out。
- SHA-256：`1e4c9aa8e94ba2fd81608b6836291bd541fc192f6164ac28bac7cb7f30983455`
- Shadow candidate：`TREE-HANDLER-SHADOW-CANDIDATE.md`
- SHA-256：`2baca987320485db231da864deab9207aa72872bfa95ca025aa60fa0b408b11c`

## Frozen targets

四个 exact targets：一个 registry 现有文件和三个新文件。Registry prehash 为 `73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71`，其余三个为 `missing/pre_mode=null`。

- Target-set digest：`a123f353ba3bf953bb055e2f74399df898f910a24bdd709ec0c1fad216550b08`
- Plan digest：`007d81226c3756f1c473896792c8c22d176fa76178bd76524e84ac46e087ee01`
- JSON proposal SHA-256：`5c1eab1dce86d409b887d3b1b253c180be21f95cd29716b7cd96e25af1c03762`

## 接回完整闭环的合法顺序

1. 独立 Rule Governor 以后续事务实施并测试四文件 Agent candidate。
2. Portable-first promotion，随后独立 A2 同步 Agent resources 到 Live 并 fresh-session discovery。
3. 在当前 global Queue 外，用新的 foreground A1 exact authorization 执行一次 tree promotion。
4. Portable Skill tree 变化后，rev111 Queue 必须作为 stale lineage supersede，不能恢复原 approval。
5. 创建 fresh GLOBAL_CONTROL_PLANE Audit/REMEDIATE Queue，重新绑定剩余目标，再继续 Manifest、Live Runtime/Memory、post-audit、settlement、Current 与 release gates。

## 唯一推荐授权句

> 我批准独立 CEO_EVOLUTION 的 tree-promotion handler 安全前置：绑定4-target digest a123f353ba3bf953bb055e2f74399df898f910a24bdd709ec0c1fad216550b08、plan digest 007d81226c3756f1c473896792c8c22d176fa76178bd76524e84ac46e087ee01、registry prehash 73fd39009a4cd0ed556d4ddfaf375c225549f85b92c9905a7134e51f0608fe71、catalog 021de2a6bab32c20f82152464a8691e6126f0a56e7843659485394633f8d8d32 和 engine 22a44e0d2d7d8ae7ebdecc57b37d0c8afeb6692f718922e1ce52b69e0c23ecd0；仅允许在隔离 staging 实现/测试 proposal 中的 contract、standalone handler、focused tests 与最小 registry pointer，禁止修改 task_queue/catalog/当前global Queue、禁止提升 Portable/同步 Live/创建 Skill目录/apply/删除/安装/provider/发布/改权限/restore apply；候选通过 frozen+held-out gates 后停在新的 hash-bound Rule Governor approval。

Global Queue 保持 rev111 / WAITING_APPROVAL / SHA-256 `a541a3284b4033cbd794175b37dc1da5c43ffaa13269c540962fc77110fddd5e`，无 lease。
