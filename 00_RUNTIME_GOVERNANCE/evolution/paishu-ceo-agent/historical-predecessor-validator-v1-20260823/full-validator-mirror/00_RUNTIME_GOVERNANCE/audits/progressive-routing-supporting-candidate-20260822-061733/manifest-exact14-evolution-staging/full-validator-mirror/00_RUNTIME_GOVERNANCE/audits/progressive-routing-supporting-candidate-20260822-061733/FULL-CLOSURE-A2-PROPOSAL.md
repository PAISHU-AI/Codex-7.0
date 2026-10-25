# PAISHU 渐进式路由完整闭环 A2 提案（只读冻结）

状态：`partial_manual_check`  
Mutation authority：`false`  
机器提案：`FULL-CLOSURE-A2-PROPOSAL.json`

## 结论

当前还不能形成可执行的“完整闭环 A2”。运行时、Manifest、Current 和 release gates 已精确盘点，但 55 项 Memory 差异中仍有 6 项必须人工裁决；此外，Live-only Skill `print-image-reconstruction` 必须先决定是否经 Portable-first 提升。未知目标不能由“授权完整闭环”倒推为 A2。

## 已冻结的已知边界

- Queue：`queue-6b1f72a1c5752c433a764046`，Run `run-20260822-071658-progressive-routing-g06-successor`，rev172，`PARTIAL/CLOSEOUT`，SHA-256 `8eb7b8ddaf886aad29f4dd5e5a36b0b5383fd41f7e593a4c7c6c0f1a5a289b29`，无 lease。
- Post-audit：`audit-20260822-121805`，0 finding，strict seven-artifact set SHA-256 `1c2e7eff90f5e7e5501cbd40b5b758f5b98b7d6dd57c48adcd4fa877cbfd167e`。
- Portable → Live：10 个候选目标；G06 六个 Live 目标缺失，G12 四个 Live scanner 仍为旧 SHA-256 `2f30cd...26f19`，Portable 源为 `17496b...d9254`。
- Manifest：14 个精确目标及当前 prehash 已记录；`installed-by-route` 必须继续 absent，否则停止并另取删除授权。
- Current：六个唯一交付面及当前 prehash 已记录；未授权替换。
- `runtime-version.json`：SHA-256 `f18cff...43f`，不修改。Shadow Registry 不是直接生产 Runtime dependency。
- 已知非 Memory 30 目标 digest：`f6e71982e697c822500049355b63f724f01d36979bfcc182d64536b90717e8be`。它不是最终完整闭环 target-set digest。
- Proposal plan digest：`a90cf0f3639b3e2025fdcad46eba9cb9bc7dd43a240a285b328ac8b5b79ee364`。

## Memory 手工裁决

完整结构化证据见 `FULL-CLOSURE-MEMORY-DRIFT-REVIEW.json`，SHA-256 `5aa5c721e18fd78feae7cadc5ef965458866d6c71fb998320a6753c68aa7cf47`。55 项分类为：49 个 Portable-only 条件 A4 候选、3 个 Live-only promotion 候选、3 个同路径冲突；privacy rejected 为 0。

必须裁决的 6 项：

1. `MEMORY.md`：同路径冲突，Portable/Live 均有独有内容。
2. `memory_summary.md`：同路径冲突，Portable/Live 均有独有内容。
3. `raw_memories.md`：同路径冲突，Portable/Live 均有独有内容。
4. `rollout_summaries/2026-08-21T05-08-37-MGov-global_runtime_memory_root_fix_fusion_and_release_2026_08_22.md`：Live-only，需决定是否提炼为 Portable candidate。
5. `rollout_summaries/2026-08-21T14-31-12-bgCl-explain_agent_memory_hub_architecture_value.md`：Live-only，需决定是否提炼为 Portable candidate。
6. `rollout_summaries/2026-08-21T19-59-18-BbgC-readonly_prompt_slimming_comparison_and_routing_safety_matri.md`：Live-only，需决定是否提炼为 Portable candidate。

在上述裁决完成并重新审计完整 55 项前，`exact_union_targets=[]`，不得强制 union、不得把 Live raw bytes 反向复制进 Portable。

## Live-only Skill 裁决

`/Users/hinchamtsang/.codex/skills/print-image-reconstruction` 有 8 个已哈希文件，但 Live 不是权威源。合法选项只有：

1. 保留：形成单独的 Portable-first A1 提升计划，验证后再纳入后续 Live parity。
2. 拒绝：本阶段保持 Live 不变；任何后续删除仍需独立精确授权与平台权限。

不能自动向 Portable 反向复制，也不能在本提案中删除。

## 后续合法顺序

完成手工裁决后，应重新复验 prehash 与 source hash，重算完整 target-set digest 和 plan digest；随后对 rev172 做 hash-bound supersede，并用同一 Queue ID 创建恰好一个 fresh REMEDIATE successor。该 successor 必须从 fresh STATUS / strict G01-G15 AUDIT 开始，再按 Portable-first promotion（如有）→完整 Memory allowlist→Manifest refresh→Live exact sync→focused parity→独立 post-audit→fresh-session Registry discovery→fresh Memory settlement→Current 六面重建→Runtime parity→restore dry-run→freshness→checksum→full release→closeout 推进。

## 唯一推荐授权句

> 我批准只进入 FULL-CLOSURE 手工裁决事务：对 Live-only Skill `/Users/hinchamtsang/.codex/skills/print-image-reconstruction` 选择保留并形成单独 Portable-first 提升计划，或拒绝且暂不处理；逐项裁决三份 Live-only rollout summary 是否提炼为 Canonical Portable candidate，并裁决 `MEMORY.md`、`memory_summary.md`、`raw_memories.md` 三个 same-path conflict 的权威内容；本句 mutation_authority=false，不授权 Live sync、memory union、manifest refresh、Current rebuild、删除、安装、provider、发布、权限变更或 restore apply。

本提案没有同步 Live、合并 Memory、刷新 Manifest、重建 Current、执行 restore、创建 Queue lease，或进行 provider、删除、安装、发布和权限变更。
